<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the tiny-training repository, a system designed to enable on-device training of deep neural networks (DNNs) under severe memory constraints (specifically 256KB). The system achieves this through innovative algorithm and system co-design techniques that drastically reduce memory usage while maintaining accuracy comparable to full-precision training.

For detailed information about specific components, see [System Architecture](#2) and its subsections for implementation details.

## Purpose and Challenge

Traditional DNN training requires gigabytes of memory, making it impractical for resource-constrained edge devices like microcontrollers. The tiny-training system addresses this challenge, enabling training with less than 1/1000 of the memory used by frameworks like PyTorch while matching the accuracy for applications such as visual wake words.

```mermaid
flowchart TD
    A["Memory Challenge"] --> B["50,000x smaller than GPUs 
    (256KB vs. 12-24GB)"]
    B --> C["System-Algorithm Co-design"]
    C --> D1["Algorithm Optimizations"]
    C --> D2["System Optimizations"]
    D1 --> E1["Quantization-aware Scaling (QAS)"]
    D1 --> E2["Sparse Update"]
    D2 --> F1["Compile-time Autodiff"]
    D2 --> F2["Graph Pruning"]
    D2 --> F3["Optimized Codegen"]
    E1 --> G["On-device Training 
    Under 256KB Memory"]
    E2 --> G
    F1 --> G
    F2 --> G
    F3 --> G
```

Sources: [README.md:18-24](), [README.md:25-32]()

## System Architecture Overview

The tiny-training system consists of three main components working together to enable efficient on-device training:

1. **Algorithm Layer**: Implements Quantization-aware Scaling (QAS) and Sparse Update techniques
2. **Compilation Layer**: Performs compile-time autodiff and provides system support for sparse update
3. **Runtime Layer**: Provides TinyEngine backend with optimized kernels for microcontroller execution

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Algorithm Layer"]
    B --> B1["QAS: Automatic gradient scaling 
    for quantized training"]
    B --> B2["Sparse Update: Skip updates 
    for less important parameters"]
    B1 --> C["Compilation Layer"]
    B2 --> C
    C --> C1["Compile-time Autodiff: 
    Offload differentiation overhead"]
    C --> C2["Graph Pruning: 
    Optimize sparse update patterns"]
    C --> C3["IR Translation: 
    Create system representation"]
    C1 --> D["Runtime Layer (TinyEngine)"]
    C2 --> D
    C3 --> D
    D --> D1["Optimized Kernels"]
    D --> D2["Memory Management"]
    D --> D3["MCU Deployment"]
    D1 --> E["On-device Training"]
    D2 --> E
    D3 --> E
```

Sources: [README.md:28-33](), [README.md:51-57]()

## Key Innovations

### 1. Quantization-aware Scaling (QAS)

Conventional training frameworks use "fake quantization" where computations happen in full precision and only simulate the quantization effect. QAS enables "real quantization" where forward and backward passes operate with actual quantized values while automatically scaling gradients to stabilize training.

```mermaid
flowchart LR
    A["Neural Network Training"] --> B{"Quantization Approach"}
    B -->|"Traditional"| C["Fake Quantization"]
    B -->|"tiny-training"| D["Real Quantization + QAS"]
    
    C --> C1["FP32 Forward/Backward"]
    C --> C2["Quantization Simulated"]
    C1 --> C3["High Memory Usage"]
    C2 --> C4["Accuracy Gap Between 
    Training and Deployment"]
    
    D --> D1["INT8 Forward/Backward"]
    D --> D2["Automatic Gradient Scaling"]
    D1 --> D3["Low Memory Footprint"]
    D2 --> D4["Stable Training"]
    
    D3 --> E["Training Under 256KB Memory"]
    D4 --> F["FP32-comparable Accuracy"]
```

Sources: [README.md:35-43]()

### 2. Sparse Update

This technique reduces memory usage by selectively updating only the most important parts of the neural network, implementing:

- **Layer-level sparsity**: Skip gradient computation for less important layers
- **Tensor-level sparsity**: Update only important sub-tensors within layers

The system automatically determines the optimal sparsity based on contribution analysis to maintain accuracy while meeting memory constraints.

```mermaid
flowchart TD
    A["Memory Budget Constraint"] --> B["Sparse Update"]
    B --> C1["Layer-level Sparsity"]
    B --> C2["Tensor-level Sparsity"]
    C1 --> D1["Skip updating 
    less critical layers"]
    C2 --> D2["Update only important 
    sub-tensors within layers"]
    D1 --> E["Contribution Analysis"]
    D2 --> E
    E --> F["Automated Selection of
    Optimal Sparsity Pattern"]
    F --> G1["Reduced Memory Usage"]
    F --> G2["Maintained Accuracy"]
```

Sources: [README.md:44-47]()

### 3. Compile-time Autodiff

A key system optimization that moves automatic differentiation from run-time to compile-time, significantly reducing runtime overhead:

```mermaid
flowchart LR
    subgraph "Traditional Approach"
        A1["Forward Pass"] --> B1["Store Activations"]
        B1 --> C1["Run-time Autodiff"] 
        C1 --> D1["High Memory Usage"]
    end
    
    subgraph "tiny-training Approach"
        A2["Forward Pass"] --> B2["Compile-time Generated
        Backward Pass"]
        B2 --> C2["Minimal Activation Storage"]
        C2 --> D2["Low Memory Usage"]
    end
```

Sources: [README.md:51-57]()

## Workflow Process

The end-to-end workflow from model definition to on-device training involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant Algo as "Algorithm Layer"
    participant Comp as "Compilation"
    participant TTE as "Tiny Training Engine"
    participant MCU as "Microcontroller"
    
    User->>Algo: Define/Import PyTorch model
    User->>Algo: Configure QAS parameters
    User->>Algo: Define sparse update pattern
    Algo->>Comp: Translate model to IR
    Comp->>Comp: Perform compile-time autodiff
    Comp->>Comp: Apply graph pruning for sparse update
    Comp->>TTE: Generate JSON representation
    TTE->>TTE: Codegen with memory optimization
    TTE->>MCU: Deploy for on-device training
    MCU->>User: Return trained model/predictions
```

Sources: [README.md:33-34](), [README.md:57-61]()

## Repository Structure

The repository is organized into several key components:

```mermaid
flowchart TD
    A["tiny-training Repository"] --> B["algorithm/"]
    A --> C["compilation/"]
    A --> D["third_party/tvm-hack"]
    
    B --> B1["QAS Implementation"]
    B --> B2["Sparse Update Implementation"]
    B --> B3["Pre-trained Models"]
    B --> B4["Evaluation Scripts"]
    
    C --> C1["Autodiff Implementation"]
    C --> C2["IR Translation"]
    C --> C3["Graph Pruning"]
    C --> C4["JSON Generator"]
    
    D --> D1["Modified TVM Fork"]
    D1 --> D2["Backend Optimizations"]
```

This repository implements the algorithm and compilation aspects while the runtime aspect is provided by the TinyEngine repository referenced in the documentation.

Sources: [README.md:49-50](), [README.md:57-61]()

## Performance Results

The system achieves remarkable memory efficiency while maintaining accuracy:

| System | Memory Usage | Accuracy |
|--------|--------------|----------|
| PyTorch | ~200-500MB | Reference |
| tiny-training | <256KB | Comparable to PyTorch |

The optimized kernels and co-designs not only enable training under severe memory constraints but also achieve faster speeds than conventional implementations like TF-Lite.

Sources: [README.md:24-26](), [README.md:61-63]()

## Getting Started

To use the tiny-training system:

1. Explore the algorithm components in the [algorithm/](algorithm/) directory to understand QAS and Sparse Update
2. Use the compilation tools in the [compilation/](compilation/) directory to generate training graphs
3. Follow the tutorial in the TinyEngine repository to deploy models to microcontrollers

For more detailed instructions, see [Usage Guide](#5) and its subsections.

Sources: [README.md:49-50](), [README.md:57-61]()

---

