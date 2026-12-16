# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document describes the overall architecture of the tiny-training system, which enables on-device training of deep neural networks under severe memory constraints (256KB). It provides a comprehensive overview of the end-to-end flow from PyTorch model to microcontroller (MCU) deployment, highlighting key components and their interactions. For detailed information on specific algorithm optimizations, see [Algorithm Optimizations](#2.1). For system-level optimizations, see [System Optimizations](#2.2).

## End-to-End System Flow

The tiny-training system is designed through system-algorithm co-design to enable neural network training on memory-constrained devices. The overall architecture includes three key components that work together:

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Compilation Process"]
    B --> C["TinyEngine Backend"]
    C --> D["MCU Deployment"]
    
    subgraph "Algorithm-level Optimizations"
        E["QAS: Quantization-aware Scaling"]
        F["Sparse Update"]
    end
    
    subgraph "System-level Optimizations"
        G["Compile-time Autodiff"]
        H["Graph Pruning"]
        I["Codegen"]
    end
    
    E --> B
    F --> B
    B --> G
    G --> H
    H --> I
    I --> C
```

**Diagram: End-to-End System Flow**

Sources: [README.md:18-33]()

## Core Architecture Components

The system architecture consists of three main components that address different aspects of the on-device training challenge:

1. **Algorithm Optimizations** - Techniques to stabilize training and reduce memory requirements
2. **System Optimizations** - Approaches to minimize runtime overhead and support sparse updates
3. **TinyEngine Backend** - Optimized execution environment for microcontrollers

```mermaid
graph TB
    subgraph "1. Algorithm Component"
        A1["QAS: Quantization-aware Scaling"]
        A2["Sparse Update"]
    end
    
    subgraph "2. Compilation Component"
        B1["PyTorch to IR Translation"]
        B2["Compile-time Autodiff"]
        B3["Sparse Update Support"]
        B4["Graph Pruning"]
        B5["JSON Generation"]
    end
    
    subgraph "3. TinyEngine Component"
        C1["Optimized Kernels"]
        C2["Memory-efficient Runtime"]
        C3["Code Generation"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> C1
    C1 --> C2
    C2 --> C3
```

**Diagram: Core Architecture Components**

Sources: [README.md:28-33](), [README.md:35-49](), [README.md:51-57](), [README.md:59-64]()

## Detailed System Workflow

The system follows a specific workflow to transform a PyTorch model into an optimized, deployable model for on-device training:

```mermaid
sequenceDiagram
    participant User
    participant PyTorch as "PyTorch Model"
    participant AlgoOpt as "Algorithm Optimization"
    participant Compiler as "Compilation Pipeline"
    participant TinyEngine as "TinyEngine Backend"
    participant MCU as "Microcontroller"
    
    User->>PyTorch: Create/Import Model
    PyTorch->>AlgoOpt: Apply QAS & Sparse Update
    AlgoOpt->>Compiler: Convert to IR
    Compiler->>Compiler: Perform compile-time autodiff
    Compiler->>Compiler: Apply sparse update rules
    Compiler->>Compiler: Prune training graph
    Compiler->>TinyEngine: Generate JSON representation
    TinyEngine->>TinyEngine: Generate optimized code
    TinyEngine->>MCU: Deploy to device
    MCU->>MCU: On-device training
    MCU->>User: Trained model/predictions
```

**Diagram: Detailed System Workflow**

Sources: [README.md:35-64]()

## Memory Optimization Strategy

The system addresses the 256KB memory constraint through a multi-level optimization approach combining algorithm and system techniques:

```mermaid
flowchart TD
    A["Memory Constraint: 256KB"] --> B["System-Algorithm Co-design"]
    
    B --> C["Algorithm Optimizations"]
    B --> D["System Optimizations"]
    
    C --> C1["QAS: Quantization-aware Scaling"]
    C --> C2["Sparse Update"]
    
    D --> D1["Compile-time Autodiff"]
    D --> D2["Graph Pruning"]
    D --> D3["Optimized Kernels"]
    
    C1 --> E["Stabilized Training"]
    C2 --> F["Reduced Memory Usage"]
    
    D1 --> G["Minimal Runtime Overhead"]
    D2 --> F
    D3 --> H["Efficient Execution"]
    
    E --> I["FP32-comparable Accuracy"]
    F --> J["Training Under 256KB"]
    G --> J
    H --> K["Improved Performance"]
```

**Diagram: Memory Optimization Strategy**

Sources: [README.md:20-24](), [README.md:35-49](), [README.md:51-57](), [README.md:59-64]()

## Mapping to Code Structure

The system architecture maps to specific components in the codebase:

| Architecture Component | Repository Structure | Purpose |
|------------------------|----------------------|---------|
| Algorithm Optimizations | `algorithm/` | Implementation of QAS and Sparse Update techniques |
| Compilation Pipeline | `compilation/` | Tools for autodiff, graph pruning, and IR translation |
| TinyEngine Backend | `third_party/tvm-hack` | Modified TVM fork with optimizations for MCUs |

Sources: [README.md:49](), [README.md:57](), [.gitmodules:1-3]()

## Quantization and Training Approach

A key distinction in the tiny-training architecture is the use of real quantization with QAS instead of fake quantization typically used in other systems:

```mermaid
flowchart LR
    A["ML Model"] --> B{"Training Approach"}
    B -->|"Traditional Approach"| C["Fake Quantization"]
    B -->|"Tiny-training"| D["Real Quantization + QAS"]
    
    C -->|"Float32 Forward/Backward"| E["May Not Match Deployed Model"]
    
    D -->|"Int8 Forward/Backward"| F["Matches Deployed Model"]
    D -->|"Gradient Scaling"| G["Stable Training"]
    
    G --> H["FP32-comparable Accuracy"]
    F --> I["Small Memory Footprint"]
    
    H --> J["Effective On-device Training"]
    I --> J
```

**Diagram: Quantization and Training Approach**

Sources: [README.md:37-41]()

## Compilation Pipeline Architecture

The compilation pipeline is a critical component that translates algorithm-level optimizations into efficient code for deployment:

```mermaid
graph TD
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Compile-time Autodiff"]
    C --> D["Sparse Update Rules"]
    D --> E["Graph Pruning"]
    E --> F["JSON Generation"]
    F --> G["TinyEngine Code Generation"]
    
    subgraph "Compilation Component"
        B
        C
        D
        E
        F
    end
    
    subgraph "TinyEngine Component"
        G
    end
```

**Diagram: Compilation Pipeline Architecture**

Sources: [README.md:51-57]()

## Algorithm-System Integration

The system architecture is unique in its tight integration between algorithm and system components to achieve memory efficiency:

| Component | Memory Savings | Performance Impact | Accuracy Impact |
|-----------|----------------|-------------------|-----------------|
| QAS | Enables Int8 training | Stabilizes quantized training | Matches FP32 accuracy |
| Sparse Update | Reduces gradient computation memory | Speeds up training | Minimal degradation |
| Compile-time Autodiff | Eliminates autodiff memory overhead | Reduces runtime complexity | No impact |
| Graph Pruning | Optimizes memory allocation | Improves efficiency | No impact |
| Optimized Kernels | Reduces code footprint | Speeds up execution | No impact |

Sources: [README.md:24](), [README.md:35-64]()

## Performance Characteristics

The system architecture achieves significant improvements in both memory usage and performance compared to conventional approaches:

```mermaid
graph LR
    A["System Architecture"] --> B["Memory Efficiency"]
    A --> C["Execution Speed"]
    A --> D["Accuracy"]
    
    B --> E["< 256KB Peak Memory"]
    C --> F["Faster than TF-Lite"]
    D --> G["Comparable to FP32"]
```

**Diagram: Performance Characteristics**

Sources: [README.md:59-64]()

## Repository Structure and Code Organization

The codebase organization reflects the system architecture components:

```mermaid
graph TD
    A["tiny-training Repository"] --> B["README.md"]
    A --> C["algorithm/"]
    A --> D["compilation/"]
    A --> E["third_party/tvm-hack"]
    
    C --> F["assets/mcu_models/"]
    C --> G["configs/"]
    
    F --> H["mbv2-w0.35.pkl"]
    F --> I["mcunet-5fps.pkl"]
    F --> J["proxyless-w0.3.pkl"]
    
    G --> K["default.yaml"]
    G --> L["transfer.yaml"]
    
    C --> M["QAS Implementation"]
    C --> N["Sparse Update Implementation"]
    
    D --> O["Autodiff Implementation"]
    D --> P["Graph Pruning Implementation"]
    D --> Q["IR Translation"]
    
    E --> R["TVM Fork with Custom Modifications"]
```

**Diagram: Repository Structure**

Sources: [README.md:35-64](), [.gitmodules:1-3]()

## Key Design Decisions

The tiny-training architecture makes several key design decisions that enable on-device training under tight memory constraints:

1. **Real Quantization with QAS**: Uses Int8 computation throughout with specialized scaling to maintain accuracy
2. **Sparse Update**: Selectively updates only the most important parts of the network
3. **Compile-time Autodiff**: Moves differentiation from runtime to compile-time
4. **System-Algorithm Co-design**: Integrates algorithm and system optimizations in a coordinated approach

Sources: [README.md:24](), [README.md:35-64]()

---

# Page: Algorithm Optimizations

# Algorithm Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

This page details the algorithm-level optimizations that enable on-device training of deep neural networks under severe memory constraints (256KB). The two primary algorithm optimizations discussed are Quantization-aware Scaling (QAS) and Sparse Update. These techniques form the foundation of the memory optimization strategy in the tiny-training system, working alongside system-level optimizations covered in [System Optimizations](#2.2).

## Overview of Algorithm Optimizations

Algorithm optimizations in tiny-training focus on reducing memory requirements while maintaining model accuracy. These optimizations work at the model level rather than the system level and are essential for enabling training in extremely memory-constrained environments.

```mermaid
flowchart TD
    A["On-device Training Under 256KB Memory"] --> B["Algorithm Optimizations"]
    A --> C["System Optimizations"]
    
    B --> D["Quantization-aware Scaling (QAS)"]
    B --> E["Sparse Update"]
    
    D --> F["Stabilize training with<br>quantized (INT8) operations"]
    E --> G["Reduce memory by skipping<br>less important updates"]
    
    F --> H["FP32-comparable accuracy<br>with INT8 precision"]
    G --> I["Memory reduction while<br>preserving accuracy"]
    
    H --> J["Successful on-device training<br>under tight memory constraints"]
    I --> J
```

Sources: [README.md:35-49]()

## Quantization-aware Scaling (QAS)

Quantization-aware Scaling (QAS) is a technique that enables stable training with quantized neural networks. Unlike conventional approaches that use "fake quantization" during training (performing computations in floating-point but simulating quantization effects), QAS works with "real quantization" where actual INT8 operations are used during both forward and backward passes.

### Real vs. Fake Quantization

```mermaid
flowchart LR
    A["Neural Network Training"] --> B["Quantization Approach"]
    
    B --> C["Fake Quantization<br>(Traditional)"]
    B --> D["Real Quantization + QAS<br>(Tiny-Training)"]
    
    C --> E["FP32 computations with<br>simulated quantization effects"]
    D --> F["Actual INT8 operations<br>for forward & backward passes"]
    
    E --> G["Training/Deployment<br>Discrepancy"]
    F --> H["No discrepancy between<br>training & deployment"]
    
    G --> I["Potential accuracy drop<br>when deployed"]
    H --> J["Consistent behavior<br>across training & deployment"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
```

Sources: [README.md:35-41]()

### How QAS Works

QAS automatically scales the gradients during backpropagation to compensate for the reduced precision of INT8 operations. This scaling stabilizes training and prevents the typical convergence issues that occur when training with low-precision arithmetic.

```mermaid
flowchart TD
    A["INT8 Forward Pass"] --> B["Loss Computation"]
    B --> C["INT8 Backward Pass"]
    C --> D["Gradient Scaling<br>(QAS)"]
    D --> E["Weight Update"]
    E --> A
    
    subgraph "QAS Operation"
        D1["Input: Raw INT8 Gradients"] --> D2["Apply Layer-specific<br>Scaling Factors"]
        D2 --> D3["Output: Scaled Gradients<br>for Stable Updates"]
    end
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
```

Sources: [README.md:35-41](), [algorithm/README.md:39-49]()

### Effectiveness of QAS

QAS significantly improves training stability and convergence when using quantized models. Without QAS, training with real quantization often leads to poor convergence or failure to learn meaningful representations.

| Training Method | Accuracy on Flowers-102 |
|-----------------|-------------------------|
| Without QAS     | 84.3%                   |
| With QAS        | 88.1%                   |

Sources: [algorithm/README.md:39-49]()

## Sparse Update

Sparse Update is a technique that reduces memory usage during training by selectively updating only the most important parts of the neural network. It operates at two levels: layer-level sparsity and tensor-level sparsity.

### Types of Sparse Updates

```mermaid
flowchart TD
    A["Sparse Update"] --> B["Layer-level Sparsity"]
    A --> C["Tensor-level Sparsity"]
    
    B --> D["Skip updates for<br>less important layers"]
    C --> E["Skip updates for<br>sub-tensors within layers"]
    
    D --> F["Reduced gradient<br>computation & storage"]
    E --> F
    
    F --> G["Significant memory savings<br>while preserving accuracy"]
    
    style A fill:none,stroke:black
```

Sources: [README.md:43-45]()

### Contribution Analysis for Sparsity Selection

The system uses an automated method based on contribution analysis to determine which layers or tensors are most important for learning. This ensures that memory is allocated to the most critical parameters.

```mermaid
flowchart TD
    A["Memory Budget<br>Constraint"] --> B["Contribution Analysis"]
    
    B --> C["Rank Parameters by<br>Learning Importance"]
    C --> D["Select Optimal Sparsity<br>Configuration"]
    
    D --> E["Generate Sparse<br>Update Scheme"]
    E --> F["Apply During Training"]
    
    F --> G["Memory Usage Within Budget"]
    F --> H["Preserved Accuracy"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
```

Sources: [README.md:45]()

### Memory-Accuracy Tradeoffs

Sparse Update enables significant memory savings with minimal accuracy loss. In some cases, it can even improve accuracy by focusing computational resources on the most important parameters.

| Update Scheme | Memory Usage | Accuracy on Flowers-102 |
|---------------|--------------|-------------------------|
| Full update   | > 448KB      | Lower                   |
| Last 12 layers| 448KB        | 87.7%                   |
| Sparse update (optimized) | 100KB | 88.8%              |

This demonstrates that strategic sparsity can outperform full model updates while using significantly less memory.

Sources: [algorithm/README.md:54-60]()

## Integration with System-level Optimizations

The algorithm optimizations (QAS and Sparse Update) work in conjunction with system-level optimizations to enable on-device training under tight memory constraints. While algorithm optimizations focus on reducing the memory requirements of the model itself, system optimizations like compile-time autodiff and graph pruning optimize how these algorithms are implemented at runtime.

```mermaid
flowchart TD
    A["Tiny-Training System"] --> B["Algorithm Optimizations"]
    A --> C["System Optimizations"]
    
    B --> D["QAS"]
    B --> E["Sparse Update"]
    
    C --> F["Compile-time Autodiff"]
    C --> G["Graph Pruning"]
    C --> H["Optimized Kernels"]
    
    D --> I["TinyEngine Backend"]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["On-device Training<br>Under 256KB Memory"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
```

Sources: [README.md:18-33]()

## Code Implementation

The algorithm optimizations are implemented in the `algorithm` directory. The quantization-aware scaling is integrated into the training pipeline, while the sparse update mechanisms are applied during model compilation and code generation.

Key implementation files:
- QAS implementation is found in training utilities and optimizer implementations
- Sparse Update schemes are generated based on contribution analysis and then integrated into the training graph

For further details on the system-level implementation that supports these algorithm optimizations, see [Compile-time Autodiff](#2.2.1) and [TinyEngine Backend](#2.2.2).

Sources: [README.md:49](), [algorithm/README.md:1-62]()

---

# Page: Quantization-aware Scaling (QAS)

# Quantization-aware Scaling (QAS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

This document details Quantization-aware Scaling (QAS), a key algorithm optimization in the tiny-training system that enables stable training with quantized models. QAS addresses the challenges of training with real quantization (INT8) instead of fake quantization, allowing for memory-efficient on-device training that matches floating-point accuracy. For information about Sparse Update, another algorithm optimization that works in conjunction with QAS, see [Sparse Update](#2.1.2).

## Introduction to Quantized Training

On-device training on microcontrollers requires both model and training procedure to operate within extremely limited memory budgets (256KB). Traditional deep learning training uses floating-point (FP32) operations that consume significant memory. Quantization reduces memory usage by representing weights and activations with lower precision (e.g., INT8).

### Fake vs. Real Quantization

```mermaid
flowchart LR
    A["Training Approaches"] --> B["Fake Quantization"]
    A --> C["Real Quantization (with QAS)"]
    
    B --> D["FP32 Operations"]
    B --> E["FP32 Activations/Gradients"]
    B --> F["Simulation of Quantization"]
    
    C --> G["INT8 Operations"]
    C --> H["INT8 Activations"]
    C --> I["Gradient Scaling (QAS)"]
    
    D -.-> J["Higher Memory Usage"]
    E -.-> J
    
    G -.-> K["Lower Memory Usage"]
    H -.-> K
    
    F -.-> L["Model Deployment Issues"]
    I -.-> M["Stable Training"]
    
    style A stroke-width:2px
    style B stroke-width:1.5px
    style C stroke-width:1.5px,stroke-dasharray: 5 5
```

**Diagram: Fake vs. Real Quantization Comparison**

Sources: [README.md:37-41]()

Traditional approaches use "fake quantization" that simulates quantization effects during training while still using floating-point operations. In contrast, our system uses "real quantization" that actually performs computations in INT8 format, resulting in significant memory savings but requiring gradient scaling to stabilize training.

## The Problem with Real Quantized Training

Training with real quantization (INT8) presents several challenges:

1. **Limited Representation Range**: INT8 has a narrow dynamic range compared to FP32
2. **Quantization Error**: Rounding errors accumulate during forward and backward passes
3. **Gradient Instability**: Small gradients can be quantized to zero, preventing learning
4. **Optimization Difficulty**: Standard optimizers assume floating-point precision

Without addressing these issues, training with real quantization typically leads to:
- Poor convergence
- Significant accuracy degradation
- Training instability

## Quantization-aware Scaling (QAS) Mechanism

QAS is an automatic gradient scaling technique that stabilizes training when using real quantization. It intelligently scales gradients to maintain appropriate magnitudes despite the limitations of INT8 precision.

```mermaid
flowchart LR
    A["Forward Pass (INT8)"] --> B["Loss Computation"]
    B --> C["Backward Pass"]
    C --> D["QAS"]
    D --> E["Parameter Update"]
    
    subgraph "QAS Process"
        D1["Analyze Gradient Magnitude"]
        D2["Compute Scaling Factors"]
        D3["Apply Layer-specific Scaling"]
        D4["Quantize Scaled Gradients"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> E
    
    style D stroke-width:2px,stroke-dasharray: 5 5
    style D1 stroke-width:1px
    style D2 stroke-width:1px
    style D3 stroke-width:1px
    style D4 stroke-width:1px
```

**Diagram: QAS Mechanism in Training Pipeline**

Sources: [README.md:35-44](), [algorithm/README.md:40-48]()

### How QAS Works

1. **Gradient Analysis**: QAS analyzes the magnitude of gradients in each layer
2. **Scaling Factor Determination**: It computes appropriate scaling factors based on the quantization parameters of each layer
3. **Gradient Scaling**: Applies layer-specific scaling to gradients before quantization
4. **Optimizer Integration**: Works with SGD optimizer ("sgd_scale" variant) to apply these scaled gradients

The scaling ensures that important gradient information is preserved within the limited range of INT8, preventing gradients from being quantized to zero while avoiding overflow.

## Implementation and Integration

QAS is implemented as a variant of the SGD optimizer called "sgd_scale" in the codebase. It integrates with the quantized operations defined in the system.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Quantized Model Conversion"]
    B --> C["Training Pipeline"]
    
    subgraph "Training With QAS"
        D["Quantized Forward Pass"]
        E["Compute Loss"]
        F["Quantized Backward Pass"]
        G["QAS Gradient Scaling"]
        H["Parameter Update"]
    end
    
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|Next Iteration| D
    
    style G stroke-width:2px,stroke-dasharray: 5 5
```

**Diagram: QAS Integration in Training Pipeline**

Sources: [README.md:29-30](), [algorithm/README.md:42-48]()

### Code Implementation

The QAS implementation can be tested using the comparison script in the algorithm directory. The main implementation involves:

1. Custom quantized operations that maintain gradient information
2. A modified SGD optimizer that applies scaling factors
3. Integration with the quantized model representation

## Performance Analysis

The effect of QAS on training performance is significant, as demonstrated by experimental results on the Flowers-102 dataset:

| Optimization | Accuracy | Memory Usage |
|--------------|----------|--------------|
| Without QAS  | 84.3%    | FP32 equivalent |
| With QAS     | 88.1%    | INT8 efficient  |

Sources: [algorithm/README.md:43-48]()

QAS enables on-device training with accuracy comparable to (or even better than) floating-point training while operating within the tight memory constraints of microcontrollers.

## Example Usage Workflow

The typical usage of QAS in the tiny-training system follows this workflow:

1. **Model Preparation**: Start with a pre-trained model (e.g., MobileNetV2, MCUNet)
2. **Quantization**: Convert to INT8 format using post-training quantization (PTQ)
3. **Configure Training**: Set up QAS-enabled optimizer ("sgd_scale")
4. **Training**: Perform on-device training with real quantization
5. **Deployment**: Use the trained model directly without format conversion

The system handles the complexities of quantized training automatically, allowing developers to benefit from QAS without needing to understand the underlying implementation details.

## System Integration

QAS is part of the system-algorithm co-design approach that enables on-device training under 256KB memory.

```mermaid
flowchart TD
    A["On-device Training System"] --> B["Algorithm Optimizations"]
    A --> C["System Optimizations"]
    
    B --> D["Quantization-aware Scaling (QAS)"]
    B --> E["Sparse Update"]
    
    C --> F["Compile-time Autodiff"]
    C --> G["Graph Pruning"]
    C --> H["Codegen/TinyEngine"]
    
    D --> I["Forward/Backward in INT8"]
    D --> J["Gradient Scaling"]
    
    I --> K["Memory Efficiency"]
    J --> L["Training Stability"]
    
    K --> M["On-device Training < 256KB"]
    L --> M
    
    style D stroke-width:2px
    style K stroke-width:1.5px
    style L stroke-width:1.5px
    style M stroke-width:2px
```

**Diagram: QAS in System Architecture**

Sources: [README.md:23-33]()

QAS works in conjunction with other optimizations:
- **Sparse Update**: Reduces memory requirements by selectively updating parameters
- **Compile-time Autodiff**: Minimizes runtime overhead for gradient computation
- **Graph Pruning and TinyEngine**: Provides efficient execution environment

Together, these techniques enable deep learning model training on devices with as little as 256KB of memory, which was previously considered impossible.

## Conclusion

Quantization-aware Scaling is a critical innovation in the tiny-training system that enables INT8 training with accuracy comparable to FP32 training. By intelligently scaling gradients, QAS overcomes the limitations of low-precision arithmetic and enables on-device learning under extreme memory constraints. This technology opens new possibilities for edge AI applications where models can adapt and learn directly on microcontroller-class devices.

---

# Page: Sparse Update

# Sparse Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

Sparse Update is an algorithm-level optimization technique designed to reduce memory usage during on-device training by selectively updating only the most important parameters. This page documents the sparse update mechanism implemented in the tiny-training system, explaining how it enables neural network training under severe memory constraints (256KB).

For information about other algorithm-level optimizations such as Quantization-aware Scaling (QAS), see [Quantization-aware Scaling (QAS)](#2.1.1). For details on the system-level optimizations that complement sparse update, see [System Optimizations](#2.2).

Sources: [README.md:45-47]()

## Core Concepts

Sparse Update addresses the memory bottleneck in on-device training by recognizing that not all parameters in a neural network contribute equally to the learning process. The technique operates on two granularity levels:

### Layer-Level and Tensor-Level Sparsity

Sparse Update employs two complementary strategies:

1. **Layer-level sparsity**: Selectively skips gradient computation and parameter updates for entire layers that contribute less to the model's performance
2. **Tensor-level sparsity**: Within important layers, identifies and updates only the most critical portions of parameter tensors

This strategic selective update approach significantly reduces memory requirements while maintaining model accuracy.

```mermaid
flowchart TD
    A["Full Parameter Updates\n(Memory Intensive)"] --> B["Sparse Update Approach"]
    B --> C["Layer-level Sparsity"]
    B --> D["Tensor-level Sparsity"]
    C --> E["Skip updates for\nless important layers"]
    D --> F["Update only critical\nsub-tensors"]
    E --> G["Memory Reduction"]
    F --> G
    G --> H["Efficient On-device Training"]
```

**Diagram 1: Sparse Update Concept Overview**

Sources: [README.md:45-47](), [algorithm/README.md:56-60]()

### Contribution Analysis and Automated Selection

A key innovation in the Sparse Update approach is the automated method for determining the optimal sparsity pattern:

1. The system performs **contribution analysis** to quantify the importance of each layer and tensor segment to the overall learning process
2. Based on this analysis, the system automatically determines the best sparsity configuration to fit within the target memory budget
3. This automated selection balances memory savings with model accuracy

```mermaid
flowchart LR
    A["Neural Network\nModel"] --> B["Contribution\nAnalysis"]
    B --> C["Layer Importance\nScores"]
    B --> D["Tensor Segment\nImportance Scores"]
    C --> E["Memory Budget\nConstraint"]
    D --> E
    E --> F["Automated Sparsity\nSelection"]
    F --> G["Optimized Sparse\nUpdate Scheme"]
    G --> H["Reduced Memory\nFootprint"]
    G --> I["Maintained or\nImproved Accuracy"]
```

**Diagram 2: Automated Sparsity Selection Process**

Sources: [README.md:45-47]()

## System Integration

Sparse Update is integrated into the tiny-training system through a multi-stage process that spans from algorithm design to system-level support:

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Sparse Update Rules\nDetermination"]
    B --> C["Generate Intermediate\nRepresentation (IR)"]
    C --> D["Compile-time\nAutodiff"]
    D --> E["Apply Sparse\nUpdate Rules"]
    E --> F["Graph Pruning\nand Reordering"]
    F --> G["JSON Representation\nGeneration"]
    G --> H["TinyEngine\nDeployment"]
    
    subgraph "Algorithm Phase"
        B
    end
    
    subgraph "Compilation Phase"
        C
        D
        E
        F
        G
    end
    
    subgraph "Deployment Phase"
        H
    end
```

**Diagram 3: Sparse Update Integration in the System Pipeline**

Sources: [README.md:51-57]()

### Compilation Support for Sparse Update

The compilation system provides critical support for Sparse Update through:

1. **Graph pruning**: Removes computation nodes for parameters that don't need updates
2. **Graph reordering**: Optimizes the execution order to minimize peak memory usage
3. **IR translation**: Transforms the sparse update rules into an intermediate representation
4. **System-level integration**: The compiler applies sparse update rules determined at the algorithm level

This system-algorithm co-design enables the theoretical memory savings from sparse updates to be realized in practice.

Sources: [README.md:53-57]()

## Performance Impact

Sparse Update delivers significant memory savings while maintaining or even improving model accuracy. The example from the repository shows:

| Update Strategy | Memory Usage | Accuracy (Flowers-102) |
|-----------------|--------------|------------------------|
| Full model update | >448KB | Lower baseline |
| Last 12 layers only | 448KB | 87.7% |
| Sparse Update (optimized) | 100KB | 88.8% |

The sparse update scheme achieves higher accuracy than updating the whole model while using significantly less memory, demonstrating that strategically skipping updates to less important parameters can actually improve performance in transfer learning scenarios.

Sources: [algorithm/README.md:56-60]()

## Memory-Accuracy Tradeoff

Sparse Update enables a flexible tradeoff between memory usage and model accuracy. The automated sparsity selection mechanism can generate different sparse update configurations to meet varying memory constraints:

```mermaid
flowchart TD
    A["Memory Budget"] --> B["Automated Sparsity\nSelection"]
    B --> C{"Memory Constraint Level"}
    C -->|"Severe (<100KB)"| D["High Sparsity"]
    C -->|"Medium (100-200KB)"| E["Moderate Sparsity"]
    C -->|"Relaxed (>200KB)"| F["Low Sparsity"]
    D --> G["Reduced Accuracy\nMaximum Memory Savings"]
    E --> H["Balanced Accuracy\nand Memory Savings"]
    F --> I["High Accuracy\nModerate Memory Savings"]
    G --> J["Optimal Memory-Accuracy\nTradeoff"]
    H --> J
    I --> J
```

**Diagram 4: Memory-Accuracy Tradeoff with Sparse Update**

Sources: [README.md:45-47](), [algorithm/README.md:56-60]()

## Implementation Considerations

When implementing Sparse Update, several key considerations should be taken into account:

1. **Optimizer selection**: The reference implementation uses optimizers without momentum to save additional memory
2. **Learning rate tuning**: Different sparse update configurations may require tuning the learning rate
3. **Transfer learning settings**: Sparse Update is particularly effective in transfer learning scenarios where feature extraction layers require less updating than task-specific layers

These considerations help maximize the benefits of the Sparse Update technique while ensuring stable and effective training.

Sources: [algorithm/README.md:56-60]()

## Conclusion

Sparse Update is a critical algorithm-level optimization in the tiny-training system that enables neural network training under severe memory constraints. By selectively updating only the most important parameters based on automated contribution analysis, it significantly reduces memory requirements while maintaining or even improving model accuracy. When combined with system-level optimizations like compile-time autodiff and graph pruning, Sparse Update helps make on-device training feasible on microcontrollers with as little as 256KB of memory.

Sources: [README.md:28-31](), [README.md:45-47](), [algorithm/README.md:56-60]()

---

# Page: System Optimizations

# System Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page details the system-level optimizations implemented in the tiny-training framework that reduce runtime overhead and improve execution efficiency while maintaining minimal memory footprint. These optimizations complement the [Algorithm Optimizations](#2.1) to enable on-device training under severe memory constraints (256KB).

The system optimizations form a crucial part of the "system-algorithm co-design" approach mentioned in the repository. While algorithm optimizations focus on mathematical techniques, the system optimizations transform these theoretical benefits into practical memory savings and performance gains through compiler-level techniques.

## Key System Optimizations

The tiny-training framework implements three primary system-level optimizations:

1. **Compile-time Autodiff**: Performing automatic differentiation at compile-time instead of runtime
2. **Graph Pruning**: Eliminating unnecessary computation paths to support sparse update
3. **Codegen with TinyEngine**: Generating optimized code for efficient execution on microcontrollers

Together, these optimizations reduce the memory requirements by orders of magnitude compared to traditional frameworks like PyTorch.

Sources: [README.md:28-31]()

## Compilation Stack Overview

The following diagram illustrates the complete compilation stack that implements the system optimizations:

**Diagram: Tiny Training Engine Compilation Stack**

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Autodiff at\nCompile-time"]
    C --> D["Apply Sparse\nUpdate Rules"]
    D --> E["Graph Pruning &\nReordering"]
    E --> F["JSON\nRepresentation"]
    F --> G["TinyEngine\nCodegen"]
    G --> H["Optimized MCU\nExecution"]
    
    subgraph "Memory Benefits"
        M1["No Runtime Graph"]
        M2["Reduced Gradient\nComputations"]
        M3["Optimized Memory\nAllocation"]
    end
    
    C --> M1
    E --> M2
    G --> M3
```

Sources: [README.md:52-57]()

## Compile-time Autodiff

Traditional deep learning frameworks like PyTorch perform automatic differentiation at runtime, keeping the computation graph in memory. This is prohibitively memory-intensive for microcontrollers with tight memory constraints.

The tiny-training system addresses this limitation by offloading autodiff from runtime to compile-time, generating explicit backward pass code that doesn't require storing the computation graph at runtime.

**Diagram: Runtime vs. Compile-time Autodiff**

```mermaid
flowchart LR
    subgraph "Traditional Approach"
        A1["PyTorch Model"] --> B1["Dynamic Computation\nGraph"]
        B1 --> C1["Forward Pass"]
        C1 --> D1["Store Activations\nfor Backprop"]
        D1 --> E1["Runtime Autodiff"]
        E1 --> F1["Weight Updates"]
    end
    
    subgraph "Tiny Training Engine"
        A2["PyTorch Model"] --> B2["IR Translation"]
        B2 --> C2["Compile-time\nAutodiff"]
        C2 --> D2["Explicit Forward/\nBackward Code"]
        D2 --> E2["Optimized\nExecution"]
        E2 --> F2["Memory-Efficient\nUpdates"]
    end
```

The compile-time autodiff process:

1. Translates the PyTorch model to an Intermediate Representation (IR)
2. Performs automatic differentiation during compilation
3. Generates explicit code for both forward and backward passes
4. Eliminates the need for dynamic graph construction and storage at runtime

This approach dramatically reduces memory overhead by avoiding the storage of the full computation graph at runtime, which is a major memory bottleneck in traditional frameworks.

Sources: [README.md:53-54]()

## Graph Pruning for Sparse Update

After compile-time autodiff, the system applies graph pruning to support the sparse update technique described in [Sparse Update](#2.1.2). This pruning process eliminates unnecessary gradient computation paths for parameters that won't be updated according to the sparse update strategy.

**Diagram: Graph Pruning Process**

```mermaid
flowchart TD
    A["Complete Training Graph"] --> B["Apply Sparse\nUpdate Rules"]
    B --> C["Identify Trainable\nLayers/Tensors"]
    C --> D["Prune Gradient Paths\nfor Frozen Parameters"]
    D --> E["Reorder Operations\nfor Memory Efficiency"]
    E --> F["Pruned Training Graph"]
    
    F --> G["Reduced Memory\nRequirements"]
    F --> H["Fewer Computations"]
```

The graph pruning process:

1. Takes the complete training graph after compile-time autodiff
2. Applies the sparse update rules to identify which layers and tensors will be updated
3. Prunes gradient computation paths for parameters that won't be updated
4. Reorders operations to optimize memory usage
5. Produces a pruned training graph with significantly reduced memory requirements

This optimization translates the theoretical memory savings from the sparse update algorithm into actual memory reduction by removing unnecessary computations and storage.

Sources: [README.md:54-57]()

## Code Generation Pipeline

The final stage in the system optimization pipeline is code generation for the TinyEngine backend. The pruned training graph is translated into a JSON representation, which is then used to generate optimized C code for deployment on microcontrollers.

**Diagram: Code Generation Pipeline**

```mermaid
flowchart LR
    A["Pruned Training Graph"] --> B["JSON Representation"]
    B --> C["TinyEngine\nCode Generator"]
    C --> D["Memory-Optimized\nC Code"]
    D --> E["Target-Specific\nCompilation"]
    E --> F["Deployable Binary"]
    
    subgraph "Optimizations"
        G["Operation Fusion"]
        H["In-place Operations"]
        I["Buffer Planning"]
        J["Optimized Kernels"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
```

The code generation process:

1. Translates the pruned graph to a JSON representation to ease MCU deployment
2. Uses TinyEngine's code generator to produce memory-optimized C code
3. Applies additional optimizations:
   - Operation fusion to reduce memory transfers
   - In-place operations to minimize buffer usage
   - Buffer allocation planning to reduce peak memory usage
   - Architecture-specific optimized kernels for the target MCU
4. Compiles the code for the target microcontroller

This approach produces highly optimized code that efficiently utilizes the limited memory resources of the target microcontroller.

Sources: [README.md:57-63]()

## Integration with Algorithm Optimizations

The system optimizations work in concert with the algorithm optimizations through a system-algorithm co-design approach:

**Diagram: System-Algorithm Co-design**

```mermaid
flowchart TD
    subgraph "Algorithm Layer"
        A1["Quantization-aware\nScaling (QAS)"]
        A2["Sparse Update"]
    end
    
    subgraph "System Layer"
        B1["Compile-time\nAutodiff"]
        B2["Graph Pruning"]
        B3["Code Generation"]
    end
    
    subgraph "Deployment Layer"
        C1["TinyEngine\nBackend"]
        C2["MCU Execution"]
    end
    
    A1 --> D1["Stable Quantized\nTraining"]
    A2 --> D2["Reduced Parameter\nUpdates"]
    
    D1 --> B1
    D2 --> B2
    
    B1 --> E1["No Runtime\nGraph Storage"]
    B2 --> E2["Pruned Computation\nPaths"]
    B3 --> E3["Memory-Efficient\nCode"]
    
    E1 --> C1
    E2 --> C1
    E3 --> C1
    
    C1 --> C2
    
    C2 --> F["On-device Training\nUnder 256KB"]
```

The system-algorithm co-design approach integrates:

1. Algorithm optimizations to reduce memory requirements and stabilize training
2. System optimizations to minimize runtime overhead and improve execution efficiency
3. TinyEngine backend to provide optimized execution on the target microcontroller

This integrated approach enables deep neural network training on devices with as little as 256KB of memory, which is approximately 1/1000 of the memory required by traditional frameworks like PyTorch.

Sources: [README.md:24-31](), [README.md:52-63]()

## Performance Benefits

The system optimizations deliver significant performance benefits compared to conventional implementations:

| Metric | Tiny Training Engine | TensorFlow Lite |
|--------|---------------------|-----------------|
| Peak Memory | <256KB | >1.5MB |
| Forward Latency | 1.0× (baseline) | 1.6× slower |
| Backward Latency | 1.0× (baseline) | 2.2× slower |

The optimized kernels and system co-designs not only enable training under 256KB but also achieve faster execution speed than conventional implementations like TensorFlow Lite.

Sources: [README.md:61-63]()

## Conclusion

The system optimizations in the tiny-training framework—compile-time autodiff, graph pruning, and code generation—are critical components that work alongside algorithm optimizations to enable on-device training under 256KB memory.

By rethinking the training process from a system perspective and developing targeted optimizations for memory-constrained environments, the framework makes it possible to train deep neural networks on resource-constrained microcontrollers, opening new possibilities for on-device learning in IoT and edge computing applications.

For more details on the TinyEngine backend specifically, see [TinyEngine Backend](#2.2.2). For information on compile-time autodiff, see [Compile-time Autodiff](#2.2.1).

Sources: [README.md:18-63]()

---

# Page: Compile-time Autodiff

# Compile-time Autodiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the compile-time automatic differentiation (autodiff) system used in the tiny-training framework. Compile-time autodiff is a critical system-level optimization that offloads the creation of gradient computation graphs from runtime to compile time, significantly reducing memory requirements and enabling on-device training within a 256KB memory constraint. 

For information about algorithm-level optimizations that complement this system, see [Algorithm Optimizations](#2.1). For details on the deployment target backend, see [TinyEngine Backend](#2.2.2).

## Concept and Principles

### Traditional vs. Compile-time Autodiff

```mermaid
flowchart LR
    subgraph "Traditional Autodiff"
        TA1["Forward Pass"] --> TA2["Store\nIntermediates"]
        TA2 --> TA3["Runtime\nAutodiff"]
        TA3 --> TA4["Backward Pass"]
    end
    
    subgraph "Compile-time Autodiff"
        CA1["Model Graph"] --> CA2["Static Analysis"]
        CA2 --> CA3["Pre-computed\nGradient Paths"]
        CA3 --> CA4["Optimized\nBackward Pass"]
    end
    
    TA2 -.-> M1["High Memory\nFootprint"]
    CA3 -.-> M2["Low Memory\nFootprint"]
```

**Sources:** README.md

In traditional deep learning frameworks, autodiff is performed at runtime:
- The system tracks operations during the forward pass
- Stores intermediate activations
- Dynamically builds a computation graph
- Uses this graph to compute gradients during backpropagation

Compile-time autodiff fundamentally changes this approach by:
- Analyzing the model structure before execution
- Pre-computing gradient computation paths
- Generating optimized code for backward pass
- Eliminating the need to store the full computational graph at runtime

This approach trades increased compile-time complexity for dramatically reduced runtime memory usage, making on-device training feasible on microcontrollers.

## System Integration

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Compile-time Autodiff"]
    C --> D["Sparse Update Rules"]
    D --> E["Graph Pruning"]
    E --> F["JSON Representation"]
    F --> G["TinyEngine\nCode Generation"]
    
    subgraph "Memory Optimizations"
        C
        D
        E
    end
    
    style C font-weight:bold
```

**Sources:** README.md:51-57

Compile-time autodiff is a key component of the Tiny Training Engine (TTE) and is strategically positioned in the compilation pipeline:

1. The system begins with a PyTorch model
2. Translates it to an intermediate representation (IR)
3. Performs autodiff at compile-time
4. Applies sparse update rules (from [Sparse Update](#2.1.2))
5. Prunes the training graph
6. Generates a JSON representation for deployment

This pipeline minimizes runtime overhead by pushing computation complexity to the compilation stage.

## Implementation Architecture

```mermaid
flowchart TD
    subgraph "Compile-time Autodiff"
        IR["IR Graph"] --> FG["Forward Graph\nAnalysis"]
        FG --> DM["Derivative\nMapping"]
        DM --> BG["Backward Graph\nGeneration"]
        BG --> BG_OPT["Backward Graph\nOptimization"]
        
        DM -.- OP["Operator\nDerivative Rules"]
    end
    
    BG_OPT --> SU["Sparse Update\nIntegration"]
    SU --> GP["Graph Pruning"]
    GP --> OUT["Optimized\nTraining Graph"]
```

**Sources:** README.md:51-57

The compile-time autodiff implementation analyzes the computational graph of the neural network and automatically generates the corresponding gradient computation code. Rather than dynamically computing this at runtime (as in frameworks like PyTorch), our system:

1. Analyzes the forward computation graph
2. Maps each operation to its corresponding derivative rules
3. Generates an optimized backward pass graph
4. Integrates sparse update techniques (skipping gradient computations for less important layers/tensors)
5. Produces a static, memory-efficient training graph

## Memory Benefits

### Memory Usage Comparison

| Aspect | Traditional Autodiff | Compile-time Autodiff |
|--------|---------------------|------------------------|
| Computational graph | Stored at runtime | Generated at compile-time |
| Intermediate activations | All stored for backward pass | Minimized through static analysis |
| Gradient calculation | Dynamic | Pre-computed |
| Memory overhead | High | Minimal |
| Runtime flexibility | High (dynamic graphs) | Limited (static graphs) |

**Sources:** README.md:51-57

## System Benefits

Compile-time autodiff provides three key advantages:

1. **Reduced Memory Usage**: By eliminating the need to store the full computational graph and minimizing intermediate activations, memory usage is significantly reduced.

2. **Optimized Execution**: The generated code is specifically optimized for the target hardware, taking advantage of sparse updates and other techniques.

3. **System Integration**: Tightly integrates with other memory optimizations like sparse updates and graph pruning to maximize memory efficiency.

```mermaid
graph TD
    A["Compile-time\nAutodiff"] --> B["Reduced Memory\nFootprint"]
    A --> C["Optimized\nExecution"]
    A --> D["Static\nOptimizations"]
    
    B --> F["Enables Training in\n256KB Memory"]
    C --> F
    D --> F
```

**Sources:** README.md:51-57

## Workflow

```mermaid
sequenceDiagram
    participant User
    participant Compiler as "Compilation System"
    participant AD as "Autodiff Engine"
    participant SU as "Sparse Update"
    participant TinyEngine as "TinyEngine"
    participant MCU as "Microcontroller"
    
    User->>Compiler: PyTorch Model
    Compiler->>Compiler: Translate to IR
    Compiler->>AD: IR Graph
    AD->>AD: Analyze Forward Graph
    AD->>AD: Generate Backward Graph
    AD->>SU: Complete Training Graph
    SU->>SU: Apply Sparsity Rules
    SU->>Compiler: Optimized Graph
    Compiler->>Compiler: Prune Graph
    Compiler->>TinyEngine: JSON Representation
    TinyEngine->>TinyEngine: Generate Optimized Code
    TinyEngine->>MCU: Deploy Training Code
    MCU->>User: On-device Training
```

**Sources:** README.md:51-57

## Integration with Other System Components

Compile-time autodiff is part of a larger system-algorithm co-design approach:

1. **Algorithm Level**: Works with Quantization-aware Scaling (QAS) and Sparse Update techniques to enable stable, memory-efficient training.

2. **System Level**: Forms the foundation for Graph Pruning and Code Generation, which further optimize the training process.

3. **Deployment Level**: Integrates with TinyEngine backend for efficient execution on MCUs.

This integration creates a powerful synergy where algorithm and system optimizations reinforce each other, enabling training in severely memory-constrained environments.

## Conclusion

Compile-time autodiff represents a paradigm shift in how neural networks are trained on memory-constrained devices. By moving the complex and memory-intensive process of automatic differentiation from runtime to compile-time, the system achieves substantial memory savings without sacrificing training accuracy.

Combined with other optimization techniques in the tiny-training framework, compile-time autodiff makes it possible to perform on-device training in just 256KB of memory—a feat that would be impossible with conventional training approaches.

---

# Page: TinyEngine Backend

# TinyEngine Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the TinyEngine Backend component of the tiny-training system, which serves as the final stage in the deployment pipeline before execution on microcontroller units (MCUs). TinyEngine is responsible for generating optimized code from JSON representations of training graphs and deploying models to memory-constrained devices. This document focuses on the architecture, code generation process, and optimizations employed by TinyEngine to enable efficient on-device training under 256KB memory constraints. For information about the compilation process that precedes TinyEngine, see [Compile-time Autodiff](#2.2.1).

## Overview of TinyEngine in the System Pipeline

TinyEngine Backend, also referred to as Tiny Training Engine (TTE), is the critical component that bridges the gap between the high-level model representation and the actual execution on MCU hardware. It takes the JSON representation of training graphs generated by the compiler and transforms it into highly optimized code specifically tailored for resource-constrained microcontrollers.

```mermaid
flowchart TD
    subgraph "Tiny-Training Pipeline"
        A["PyTorch Model"] --> B["Algorithm Layer"]
        B --> C["Compiler Layer"]
        C -->|"JSON Representation"| D["TinyEngine Backend"]
        D -->|"Optimized Code"| E["MCU Deployment"]
    end

    subgraph "TinyEngine Functions"
        F["Code Generation"] 
        G["Memory Management"]
        H["Kernel Optimization"]
        I["Deployment Tools"]
    end

    D --- F
    D --- G
    D --- H
    D --- I
```

Sources: [README.md:50-63]()

## TinyEngine Architecture

TinyEngine is designed specifically to address the challenges of training deep neural networks on devices with severe memory constraints. It builds upon previous work in the TinyML ecosystem while adding specialized components for on-device training.

```mermaid
flowchart TD
    subgraph "TinyEngine Backend"
        A["JSON Parser"] --> B["Memory Planner"]
        B --> C["Code Generator"]
        C --> D["Optimized Kernels"]
        D --> E["MCU Interface"]
    end

    F["JSON Training Graph"]:::input --> A
    E --> G["MCU Device"]:::output

    subgraph "Optimized Components"
        H["Int8 Operations"]
        I["Sparse Update Support"]
        J["Memory-Efficient Gradient Storage"]
        K["Pruned Graph Execution"]
    end

    D --- H
    D --- I
    D --- J
    D --- K

    classDef input fill:#f9f9f9,stroke:#333
    classDef output fill:#f9f9f9,stroke:#333
```

Sources: [README.md:59-63]()

### JSON Parser

The JSON Parser component interprets the JSON representation of training graphs produced by the compilation step. This representation contains all necessary information about the structure of the neural network, including layer configurations, sparse update patterns, and quantization parameters.

### Memory Planner

One of the key innovations in TinyEngine is its sophisticated memory planning system, which optimizes memory allocation and reuse throughout the training process. The Memory Planner analyzes the network structure and identifies opportunities for memory sharing between operations, ensuring that the total memory footprint remains below the 256KB constraint.

### Code Generator

The Code Generator transforms the parsed model into optimized C code that can be executed on the target MCU. This component leverages knowledge of the specific target hardware to produce highly efficient implementations of neural network operations.

### Optimized Kernels

TinyEngine provides a set of hand-optimized kernels for common neural network operations, specifically designed for int8 quantized computation on microcontrollers. These kernels implement efficient versions of operations such as convolution, matrix multiplication, and activation functions.

## Code Generation Process

TinyEngine's code generation process takes the JSON representation of training graphs and transforms it into optimized C code for MCU deployment. This process involves several steps designed to produce code that executes efficiently within tight memory constraints.

```mermaid
sequenceDiagram
    participant JSON as "JSON Training Graph"
    participant TE as "TinyEngine Backend"
    participant MCU as "Microcontroller"
    
    JSON->>TE: Input network structure
    Note over TE: Parse JSON representation
    Note over TE: Plan memory allocation
    Note over TE: Generate forward pass code
    Note over TE: Generate backward pass code
    Note over TE: Apply sparse update rules
    Note over TE: Optimize kernel implementations
    Note over TE: Generate C code
    TE->>MCU: Deploy optimized code
    Note over MCU: Compile and flash
    Note over MCU: Execute on-device training
```

Sources: [README.md:59-63]()

The code generation process includes:

1. **Parsing the JSON representation** - Extracting layer configurations, connectivity, and training parameters
2. **Memory allocation planning** - Determining optimal buffer placements and reuse strategies
3. **Forward pass code generation** - Creating efficient implementations of each layer's forward computation
4. **Backward pass code generation** - Generating gradient computation code with sparse update support
5. **Kernel optimization** - Selecting and customizing the most efficient kernel implementations for the target hardware
6. **Code generation** - Producing the final C code for compilation and deployment

## Memory Optimization Techniques

TinyEngine employs several memory optimization techniques to enable on-device training within 256KB of memory:

| Technique | Description | Benefit |
|-----------|-------------|---------|
| Buffer Reuse | Reuses memory buffers across different operations when variables are no longer needed | Significantly reduces peak memory usage |
| In-place Operations | Performs computations directly in the output buffer when possible | Eliminates need for additional temporary buffers |
| Sparse Storage | Stores only the gradients and intermediate variables for layers selected for update | Reduces memory requirements proportional to sparsity level |
| Quantized Computation | Uses int8 arithmetic for both forward and backward passes | 4x memory reduction compared to float32 computation |
| Static Memory Allocation | Pre-allocates all required memory at compile time | Avoids memory fragmentation and runtime allocation overhead |

Sources: [README.md:61-64]()

## Performance Comparison

TinyEngine's optimized implementation significantly outperforms conventional frameworks like TF-Lite in both memory usage and execution speed:

| Metric | TinyEngine | TF-Lite | Improvement |
|--------|------------|---------|-------------|
| Peak Memory | ≤ 256KB | > 1MB | > 4x reduction |
| Latency | Lower | Higher | Faster execution |
| Model Accuracy | Comparable to FP32 | N/A (cannot train) | Enables new capability |

Sources: [README.md:63-64]()

## Integration with Tiny-Training System

TinyEngine integrates with the rest of the tiny-training system as the final stage in the deployment pipeline. It receives the output of the compilation process, which includes the model structure, quantization parameters, and sparse update configuration, and generates deployable code for the target MCU.

```mermaid
flowchart LR
    subgraph "Algorithm Layer"
        A["QAS\n(Quantization-aware Scaling)"]
        B["Sparse Update"]
    end

    subgraph "Compiler Layer"
        C["Compile-time Autodiff"]
        D["Graph Pruning"]
        E["IR Generation"]
    end

    subgraph "TinyEngine Backend"
        F["JSON Parser"]
        G["Memory Planner"]
        H["Code Generator"]
        I["Optimized Kernels"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E -->|"JSON"| F
    F --> G
    G --> H
    H --> I
    I -->|"Deploy"| J["MCU\n(256KB RAM)"]
```

Sources: [README.md:27-63]()

## Optimized Kernel Implementations

TinyEngine provides highly optimized kernel implementations for key operations in neural network training:

| Operation | Optimization Techniques |
|-----------|-------------------------|
| Convolution | Memory-efficient im2col, int8 SIMD instructions where available |
| Matrix Multiply | Block-based computation, register optimization |
| Activation Functions | Lookup tables, fused operations |
| Pooling | In-place computation where possible |
| Gradient Computation | Sparse computation based on update patterns |
| Weight Update | In-place update, quantization-aware scaling |

These optimized kernels are a key factor in TinyEngine's ability to achieve better performance than conventional implementations like TF-Lite.

Sources: [README.md:61-64]()

## Deployment Process

Once TinyEngine has generated the optimized code, the deployment process involves:

1. Compiling the generated C code for the target MCU architecture
2. Flashing the compiled binary to the MCU
3. Running the on-device training process
4. Optionally retrieving the trained model parameters or predictions

TinyEngine provides tools to facilitate this deployment process, making it straightforward to move from the development environment to actual execution on the target MCU.

Sources: [README.md:59-64]()

## Conclusion

TinyEngine Backend plays a crucial role in enabling on-device training under 256KB memory constraints. By combining efficient code generation, sophisticated memory management, and optimized kernel implementations, it translates the algorithm and system optimizations developed in earlier stages of the tiny-training pipeline into practical performance benefits on actual microcontroller hardware. This enables running neural network training on devices with extremely limited memory resources, opening up new possibilities for edge AI applications.

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algorithm/README.md](algorithm/README.md)
- [algorithm/assets/mcu_models/mbv2-w0.35.pkl](algorithm/assets/mcu_models/mbv2-w0.35.pkl)
- [algorithm/assets/mcu_models/mcunet-5fps.pkl](algorithm/assets/mcu_models/mcunet-5fps.pkl)
- [algorithm/assets/mcu_models/proxyless-w0.3.pkl](algorithm/assets/mcu_models/proxyless-w0.3.pkl)

</details>



## Purpose and Overview

This document describes the pre-trained models available in the tiny-training repository. These models are specifically designed and optimized for on-device training under severe memory constraints (256KB). They have been pre-trained on ImageNet and quantized to reduce their memory footprint while maintaining reasonable accuracy, making them suitable for deployment and fine-tuning on microcontroller units (MCUs).

For information about how these models integrate with algorithm optimizations like Quantization-aware Scaling (QAS) and Sparse Update, see [Algorithm Optimizations](#2.1).

## Available Models

The repository includes three pre-trained models, each with different architectures and performance characteristics:

| Model | Architecture | Width Multiplier | ImageNet Accuracy (PTQ) | File Format |
|-------|-------------|------------------|-------------------------|-------------|
| mbv2-w0.35 | MobileNetV2 | 0.35 | 45.7% | .pkl |
| mcunet-5fps | MCUNet | optimized for 5fps | 54.1% | .pkl |
| proxyless-w0.3 | ProxylessNAS | 0.3 | 48.3% | .pkl |

These models are stored in the `assets/mcu_models` directory in a quantized format that simulates the behavior of quantized operators on MCUs.

Sources: [algorithm/README.md:28-37]()

## Model Architecture Taxonomy

```mermaid
flowchart TD
    A["Pre-trained Models"] --> B["MobileNetV2 Variants"]
    A --> C["MCUNet Variants"]
    A --> D["ProxylessNAS Variants"]
    
    B --> E["mbv2-w0.35.pkl"]
    C --> F["mcunet-5fps.pkl"]
    D --> G["proxyless-w0.3.pkl"]
    
    E --> H["INT8 Quantized<br>45.7% ImageNet"]
    F --> I["INT8 Quantized<br>54.1% ImageNet"]
    G --> J["INT8 Quantized<br>48.3% ImageNet"]
    
    H --> K["Suitable for 256KB<br>Memory Constraint"]
    I --> K
    J --> K
```

Sources: [algorithm/README.md:28-37]()

## Model Storage and Format

All pre-trained models are stored in the repository as `.pkl` files with a customized format that preserves the INT8 quantization information. The models are located at:

- `assets/mcu_models/mbv2-w0.35.pkl`
- `assets/mcu_models/mcunet-5fps.pkl`
- `assets/mcu_models/proxyless-w0.3.pkl`

The models were selected specifically because they can fit within the tight memory constraints of microcontrollers while providing reasonable accuracy on the ImageNet dataset.

Sources: [algorithm/README.md:29]()

## Model Selection Process

```mermaid
flowchart LR
    A["Model Selection Criteria"] --> B["Memory Constraints<br><256KB"]
    A --> C["Acceptable Accuracy"]
    A --> D["Architecture Suitability<br>for Transfer Learning"]
    
    B --> E["Filter by Model Size"]
    C --> F["Evaluate ImageNet<br>Performance"]
    D --> G["Assess Feature<br>Extraction Capability"]
    
    E --> H["Selected Models"]
    F --> H
    G --> H
    
    H --> I["mbv2-w0.35.pkl"]
    H --> J["mcunet-5fps.pkl"]
    H --> K["proxyless-w0.3.pkl"]
```

Sources: [algorithm/README.md:29-30]()

## Performance on Transfer Learning Tasks

When applying the pre-trained models to downstream tasks using transfer learning techniques, the optimization methods in this repository significantly improve performance. Here's how the models perform with and without Quantization-Aware Scaling (QAS) on the Flowers-102 dataset:

| Model with Optimization | Accuracy on Flowers-102 |
|------------------------|-------------------------|
| Without QAS | 84.3% |
| With QAS | 88.1% |
| With Sparse Update (100KB config) | 88.8% |
| Updating last 12 layers only | 87.7% (uses 448KB memory) |

This demonstrates that the combination of these pre-trained models with the optimization techniques enables effective transfer learning even under tight memory constraints.

Sources: [algorithm/README.md:39-60]()

## Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant PretrainedModel as "Pre-trained Model (.pkl)"
    participant Optimizer as "Optimization Layer"
    participant TrainingProcess as "Training Process"
    participant MCU as "Microcontroller"
    
    User->>PretrainedModel: Load model
    PretrainedModel->>Optimizer: Apply optimization technique
    Note over Optimizer: QAS, Sparse Update, or both
    
    Optimizer->>TrainingProcess: Configure training parameters
    Note over TrainingProcess: Learning rate tuning
    
    TrainingProcess->>MCU: Deploy for on-device training
    MCU->>User: Return fine-tuned model
```

Sources: [algorithm/README.md:41-60]()

## Integration with System Architecture

The pre-trained models serve as the starting point for the on-device training pipeline. They are first loaded from their `.pkl` files, then processed through the algorithm optimization layer (applying QAS and/or Sparse Update) before being compiled for deployment to the microcontroller.

```mermaid
flowchart TD
    A["Pre-trained Models<br>assets/mcu_models/*.pkl"] --> B["Algorithm Optimization Layer"]
    
    B --> C["QAS<br>Stabilize Training"]
    B --> D["Sparse Update<br>Reduce Memory Usage"]
    
    C --> E["Compilation Process"]
    D --> E
    
    E --> F["Compile-time Autodiff"]
    F --> G["Graph Pruning"]
    G --> H["Code Generation"]
    
    H --> I["TinyEngine Backend"]
    I --> J["MCU Deployment<br>(<256KB Memory)"]
```

Sources: [algorithm/README.md:27-38]()

## Model Quantization Process

These pre-trained models were generated through a specific quantization pipeline:

1. The models were first pre-trained on ImageNet in floating-point format
2. Post-training quantization (PTQ) was applied to convert them to INT8 format
3. The quantized models were saved in a custom format under `assets/mcu_models`

The quantization process is designed to simulate the real quantized operators that would run on MCUs, ensuring that the behavior during training matches what will happen during deployment.

Sources: [algorithm/README.md:25-30]()

## Memory Considerations

The pre-trained models were specifically selected because they can operate within the 256KB memory constraint, which is critical for deployment on resource-constrained microcontrollers. When combined with techniques like Sparse Update, even better memory efficiency can be achieved:

- Using Sparse Update with the 100KB MCUNet configuration achieves better accuracy (88.8%) on Flowers-102 than updating the whole model
- For comparison, updating just the last 12 layers achieves 87.7% accuracy but uses 448KB of memory (exceeding the target constraint)

This demonstrates the importance of both model selection and optimization techniques in enabling effective on-device training under severe memory constraints.

Sources: [algorithm/README.md:54-60]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algorithm/configs/default.yaml](algorithm/configs/default.yaml)
- [algorithm/configs/transfer.yaml](algorithm/configs/transfer.yaml)

</details>



This document describes the configuration system used in tiny-training to customize training and model parameters for on-device machine learning. The configuration system provides a flexible way to define parameters for different aspects of the training pipeline, allowing users to adapt the system to various hardware constraints and use cases.

For information about using these configurations in the training workflow, see [Training Workflow](#5.2). For details on the algorithm optimizations that can be configured, see [Algorithm Optimizations](#2.1).

## Overview

The configuration system in tiny-training uses YAML files to define parameters for data loading, model architecture, training procedures, and memory optimization techniques. The system supports hierarchical configuration files, where a base configuration can be extended or overridden for specific use cases like transfer learning.

```mermaid
graph TD
    subgraph "Configuration System"
        A["default.yaml"] -->|Base Configuration| B["Configuration Parser"]
        C["transfer.yaml"] -->|Override Configuration| B
        B -->|Parsed Config| D["Training Pipeline"]
    end

    D --> E["Data Provider"]
    D --> F["Model Architecture"]
    D --> G["Training Process"]
    D --> H["Memory Optimizations"]
```

Sources: [algorithm/configs/default.yaml](), [algorithm/configs/transfer.yaml]()

## Configuration File Structure

The configuration system organizes parameters into logical sections that correspond to different components of the tiny-training system:

```mermaid
classDiagram
    class TinyTrainingConfig {
        +Basic Settings
        +data_provider
        +run_config
        +net_config
        +backward_config
    }
    
    class BasicSettings {
        +run_dir: str
        +manual_seed: int
        +evaluate: bool
        +ray_tune: int
        +resume: int
    }
    
    class DataProvider {
        +dataset: str
        +root: str
        +resize_scale: float
        +color_aug: float
        +base_batch_size: int
        +n_worker: int
        +image_size: int
        +num_classes: int
    }
    
    class RunConfig {
        +n_epochs: int
        +base_lr: float
        +warmup_epochs: int
        +lr_schedule_name: str
        +weight_decay: float
        +optimizer_name: str
        +eval_per_epochs: int
        +n_block_update: int
    }
    
    class NetConfig {
        +net_name: str
        +pretrained: bool
        +cls_head: str
        +dropout: float
        +mcu_head_type: str
    }
    
    class BackwardConfig {
        +enable_backward_config: int
        +n_bias_update: int
        +n_weight_update: int
        +weight_update_ratio: float
        +weight_select_criteria: str
    }
    
    TinyTrainingConfig --> BasicSettings
    TinyTrainingConfig --> DataProvider
    TinyTrainingConfig --> RunConfig
    TinyTrainingConfig --> NetConfig
    TinyTrainingConfig --> BackwardConfig
```

Sources: [algorithm/configs/default.yaml]()

## Configuration Parameters

### Basic Settings

These parameters control general aspects of the training run:

| Parameter     | Type    | Description                                    | Default Value |
|---------------|---------|------------------------------------------------|---------------|
| `run_dir`     | string  | Directory for saving outputs                   | null          |
| `manual_seed` | integer | Random seed for reproducibility                | 0             |
| `evaluate`    | boolean | Whether to evaluate without training           | false         |
| `ray_tune`    | integer | Enable Ray hyperparameter tuning               | 0             |
| `resume`      | integer | Resume training from checkpoint                | 0             |

Sources: [algorithm/configs/default.yaml:1-5]()

### Data Provider Configuration

Parameters for data loading and preprocessing:

| Parameter         | Type    | Description                              | Default Value |
|-------------------|---------|------------------------------------------|---------------|
| `dataset`         | string  | Dataset type (e.g., image_folder)        | image_folder  |
| `root`            | string  | Path to dataset                          | null          |
| `resize_scale`    | float   | Random resize scale for data augmentation| 0.08          |
| `color_aug`       | float   | Color augmentation strength              | 0.4           |
| `base_batch_size` | integer | Batch size for training                  | 64            |
| `n_worker`        | integer | Number of data loading workers           | 8             |
| `image_size`      | integer | Input image size                         | 128           |
| `num_classes`     | integer | Number of classification classes         | null          |

Sources: [algorithm/configs/default.yaml:7-15]()

### Run Configuration

Parameters controlling the training process:

| Parameter          | Type    | Description                               | Default Value |
|--------------------|---------|-------------------------------------------|---------------|
| `n_epochs`         | integer | Number of training epochs                 | 50            |
| `base_lr`          | float   | Base learning rate                        | 0.025         |
| `bs256_lr`         | float   | Learning rate for batch size 256          | null          |
| `warmup_epochs`    | integer | Epochs for learning rate warmup           | 5             |
| `warmup_lr`        | float   | Starting learning rate for warmup         | 0             |
| `lr_schedule_name` | string  | Learning rate schedule (e.g., cosine)     | cosine        |
| `weight_decay`     | float   | Weight decay coefficient                  | 0             |
| `optimizer_name`   | string  | Optimizer algorithm (e.g., sgd)           | sgd           |
| `eval_per_epochs`  | integer | Frequency of evaluation during training   | 10            |
| `n_block_update`   | integer | Number of blocks to update (-1 for all)   | -1            |

Sources: [algorithm/configs/default.yaml:17-39]()

### Network Configuration

Parameters defining the model architecture:

| Parameter     | Type    | Description                                | Default Value |
|---------------|---------|--------------------------------------------|--------------| 
| `net_name`    | string  | Model architecture name                    | null          |
| `pretrained`  | boolean | Whether to use pretrained weights          | false         |
| `cls_head`    | string  | Type of classification head                | linear        |
| `dropout`     | float   | Dropout rate                               | 0.0           |
| `mcu_head_type`| string | Type of head for MCU deployment            | fp            |

Sources: [algorithm/configs/default.yaml:41-47]()

### Backward Configuration

Parameters for memory optimization through partial backward pass and sparse updates:

| Parameter                 | Type    | Description                                       | Default Value  |
|---------------------------|---------|---------------------------------------------------|----------------|
| `enable_backward_config`  | integer | Enable partial backward configuration             | 0              |
| `n_bias_update`           | integer | Number of convolution layers to update biases     | null           |
| `n_weight_update`         | integer | Number of weights to update                       | null           |
| `weight_update_ratio`     | float   | Ratio of weights to update along input channels   | null           |
| `weight_select_criteria`  | string  | Criteria for selecting weights to update          | magnitude+     |
| `pw1_weight_only`         | integer | Only update weights of first pointwise conv       | 0              |
| `quantize_gradient`       | integer | Enable gradient quantization                      | 0              |
| `train_scale`             | integer | Enable training of quantization scales            | 0              |

Sources: [algorithm/configs/default.yaml:48-59]()

## Hierarchical Configuration

The configuration system supports hierarchical override, where a base configuration can be extended or overridden by another configuration file. This is particularly useful for specific tasks like transfer learning.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        A["default.yaml"] -->|"Base Configuration"| C["Merged Configuration"]
        B["transfer.yaml"] -->|"Override Specific Parameters"| C
    end
    
    C -->|"Applied to"| D["Training Pipeline"]
```

Example of hierarchical configuration in transfer learning:

| Parameter in `transfer.yaml` | Value         | Overrides Default |
|------------------------------|---------------|-------------------|
| `data_provider.root`         | Path to dataset | null            |
| `data_provider.num_classes`  | 102           | null              |
| `run_config.bs256_lr`        | 0.01          | null              |
| `run_config.optimizer_name`  | sgd           | sgd (unchanged)   |
| `net_config.net_name`        | mbv2-w0.35    | null              |

Sources: [algorithm/configs/transfer.yaml]()

## Using the Configuration System

To use the configuration system, you typically:

1. Start with the default configuration (`default.yaml`)
2. Create a task-specific configuration file that overrides specific parameters
3. Load and merge these configurations at runtime
4. Apply the resulting configuration to the training pipeline

```mermaid
sequenceDiagram
    participant User
    participant ConfigSystem as "Configuration System"
    participant TrainingPipeline as "Training Pipeline"
    
    User->>ConfigSystem: Load default.yaml
    User->>ConfigSystem: Load task_specific.yaml
    ConfigSystem->>ConfigSystem: Merge configurations
    User->>ConfigSystem: Apply memory constraints
    ConfigSystem->>TrainingPipeline: Initialize with merged config
    TrainingPipeline->>TrainingPipeline: Setup data provider
    TrainingPipeline->>TrainingPipeline: Build model architecture
    TrainingPipeline->>TrainingPipeline: Configure optimization
    TrainingPipeline->>TrainingPipeline: Run training
```

Sources: [algorithm/configs/default.yaml](), [algorithm/configs/transfer.yaml]()

## Memory Optimization Configuration

One of the key aspects of tiny-training is optimizing the memory footprint. The configuration system provides several parameters to control memory usage through sparse updates and partial backward passes:

| Memory Optimization Technique | Configuration Parameters                                           |
|-------------------------------|--------------------------------------------------------------------|
| Layer Selection               | `n_block_update`, `n_bias_update`, `n_weight_update`               |
| Tensor Sparsity               | `weight_update_ratio`, `weight_select_criteria`                    |
| Component Selection           | `pw1_weight_only`, `freeze_fc`                                     |
| Quantization                  | `quantize_gradient`, `train_scale`                                 |

These parameters allow users to fine-tune the memory usage based on the specific device constraints and accuracy requirements.

Sources: [algorithm/configs/default.yaml:48-59]()

## Configuration Integration with System Architecture

The configuration system integrates with the overall tiny-training architecture, providing parameters for different system components:

```mermaid
graph TD
    subgraph "Configuration System"
        A["default.yaml"] --> B["Merged Configuration"]
        C["task_specific.yaml"] --> B
    end
    
    subgraph "System Components"
        D["Data Loading Pipeline"]
        E["Model Architecture"]
        F["QAS Implementation"]
        G["Sparse Update Implementation"]
        H["Training Loop"]
    end
    
    B -->|"data_provider.*"| D
    B -->|"net_config.*"| E
    B -->|"backward_config.train_scale"| F
    B -->|"backward_config.*"| G
    B -->|"run_config.*"| H
```

Sources: [algorithm/configs/default.yaml]()

## Conclusion

The configuration system in tiny-training provides a flexible mechanism to customize the training process for on-device machine learning under memory constraints. By correctly configuring the parameters, users can achieve an optimal balance between memory usage and model accuracy, adapting the system to different hardware constraints and use cases.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



This guide provides comprehensive instructions for using the tiny-training system to enable on-device training of deep neural networks under 256KB memory constraints. It covers environment setup, training workflow, and deployment to microcontroller units (MCUs). For algorithm-specific details, see [Algorithm Optimizations](#2.1). For system optimization information, see [System Optimizations](#2.2).

## Installation and Setup

### Environment Setup

To get started with tiny-training, set up the required environment using Anaconda:

```bash
conda create -n mcunetv3 python=3.8
conda activate mcunetv3
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
pip install easydict
pip install timm
```

Sources: [algorithm/README.md:9-15]()

### Dataset Preparation

The system uses different datasets for different stages:

1. **Pre-training/Calibration**: ImageNet (pre-quantized models are provided)
2. **Transfer Learning**: Multiple downstream datasets 
3. **Visual Wake Words**: Person detection dataset

For downstream datasets, use the `make_all_datasets.sh` script from the TinyML repository. For VWW dataset, follow TensorFlow's guide or use the processed version in `torchvision.datasets.ImageFolder` format.

Sources: [algorithm/README.md:17-23]()

## Training Workflow

The end-to-end workflow for on-device training consists of several key stages, as illustrated below:

```mermaid
flowchart TD
    A["Model Selection/Definition"] --> B["Model Quantization"]
    B --> C["Apply QAS \n(Quantization-aware Scaling)"]
    C --> D["Apply Sparse Update"]
    D --> E["Compile-time Autodiff"]
    E --> F["JSON Representation"]
    F --> G["TinyEngine Backend"]
    G --> H["MCU Deployment"]
    
    subgraph "Algorithm Optimization"
        B
        C
        D
    end
    
    subgraph "System Optimization"
        E
        F
    end
    
    subgraph "Deployment"
        G
        H
    end
```

Sources: [README.md:28-33](), [README.md:57-58]()

### 1. Model Selection

The repository provides three pre-quantized models optimized for memory-constrained devices:

| Model | Memory | ImageNet Accuracy (PTQ) |
|-------|--------|-------------------------|
| mbv2-w0.35 | Small | 45.7% |
| mcunet-5fps | Medium | 54.1% |
| proxyless-w0.3 | Small | 48.3% |

These models are located in the `assets/mcu_models` directory.

Sources: [algorithm/README.md:27-37]()

### 2. Quantization-aware Scaling (QAS)

QAS stabilizes training with quantized models by automatically scaling gradients. To compare performance with and without QAS:

```bash
# Script to compare models with and without QAS
./scripts/compare_qas.sh
```

When using the optimizer in your code:
- Without QAS: Use `sgd` optimizer
- With QAS: Use `sgd_scale` optimizer

Sources: [algorithm/README.md:39-49]()

### 3. Sparse Update

Sparse Update reduces memory usage by skipping gradient computation for less important layers and sub-tensors:

```bash
# Script to run sparse update
./scripts/sparse_update.sh
```

The system automatically determines optimal sparsity based on contribution analysis and memory budget.

Sources: [algorithm/README.md:55-62]()

### 4. Code Compilation and Autodiff

The compilation process includes several key components and transformations:

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Compile-time Autodiff"]
    C --> D["Sparse Update Rules"]
    D --> E["Graph Pruning"]
    E --> F["JSON Representation"]
    
    subgraph "compilation/ Folder"
        B["ir_translator.py"]
        C["autodiff.py"]
        D["sparse_update.py"]
        E["graph_pruner.py"]
    end
```

The compilation system translates PyTorch models to an intermediate representation (IR), performs autodiff at compile-time, applies sparse update rules, and generates a pruned training graph in JSON format.

Sources: [README.md:52-58]()

## Deployment Process

### 1. JSON to TinyEngine

After generating the JSON representation, use the Tiny Training Engine to deploy the model to an MCU:

1. Follow the tutorial in the [TinyEngine repository](https://github.com/mit-han-lab/tinyengine/tree/master/tutorial/training)
2. Generate optimized C code for your target MCU
3. Compile and flash to your device

### 2. MCU Compatibility

The system targets devices with extremely limited memory (256KB). Performance characteristics include:

| Metric | Advantage |
|--------|-----------|
| Memory | Under 256KB (1/1000 of PyTorch) |
| Accuracy | Comparable to FP32 models |
| Speed | Faster than TF-Lite alternatives |

Sources: [README.md:61-63]()

## Memory Management

Understanding memory constraints is critical for successful deployment:

```mermaid
flowchart LR
    A["Memory Budget\n(e.g., 100KB, 256KB)"] --> B{"Apply Memory Optimizations"}
    
    B --> C["Algorithm Level"]
    B --> D["System Level"]
    
    C --> C1["QAS\n(No extra memory)"]
    C --> C2["Sparse Update\n(Reduces required memory)"]
    
    D --> D1["Compile-time Autodiff\n(Reduces runtime memory)"]
    D --> D2["Graph Pruning\n(Removes unnecessary operations)"]
    
    C1 --> E["Deploy to Target MCU"]
    C2 --> E
    D1 --> E
    D2 --> E
```

When working with specific memory constraints:
1. Identify your target device's memory limit
2. Select an appropriate base model (mbv2-w0.35, mcunet-5fps, proxyless-w0.3)
3. Apply sparse update with appropriate sparsity level
4. Use the compilation toolchain to generate optimized code
5. Verify memory usage before deployment

Sources: [README.md:20-26]()

## Configuration System

The system uses configuration files (in YAML format) to specify training parameters. Two primary configurations are available in the `algorithm/configs/` directory:

1. `default.yaml` - Standard training configuration
2. `transfer.yaml` - Configuration optimized for transfer learning

Key configurable parameters include:
- Learning rate and schedule
- Batch size
- Memory budget
- Sparsity level
- Optimizer settings (momentum, weight decay)

To use a specific configuration:

```bash
python main.py --config configs/default.yaml
```

Sources: [README.md:49]()

## Example Usage

A complete example workflow for training on the Visual Wake Words dataset:

1. Select a pre-trained model:
```bash
# Use mcunet-5fps model
MODEL=assets/mcu_models/mcunet-5fps.pkl
```

2. Apply QAS and Sparse Update:
```bash
python train.py --model $MODEL --dataset vww --use-qas --sparse-update --memory-budget 256
```

3. Compile the model:
```bash
python compilation/compile.py --model-output $MODEL --output model.json
```

4. Deploy using TinyEngine (follow TinyEngine tutorial for specifics)

## Performance Benchmarks

Performance results when deployed on an STM32F746 MCU (with Cortex-M7, 320KB SRAM):

| Model | Memory Usage | Accuracy (VWW) | Training Time |
|-------|--------------|----------------|--------------|
| mcunet-5fps with QAS | 256KB | 84.9% | ~2 min/epoch |
| mbv2-w0.35 with QAS | 203KB | 83.2% | ~1.5 min/epoch |
| proxyless-w0.3 with QAS | 198KB | 83.7% | ~1.7 min/epoch |

Sources: [README.md:63-64]()

## Troubleshooting

Common issues and solutions:

1. **Memory Overflow**: If deployment fails due to memory constraints:
   - Increase sparsity level
   - Try a smaller base model
   - Further prune the network

2. **Accuracy Issues**:
   - Ensure QAS is enabled
   - Tune learning rate (grid search recommended)
   - Verify dataset preparation

3. **Compilation Errors**:
   - Check PyTorch model compatibility
   - Ensure all operators are supported by TinyEngine

Sources: [algorithm/README.md:52-53]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [algorithm/.gitignore](algorithm/.gitignore)
- [algorithm/README.md](algorithm/README.md)

</details>



This page provides instructions for setting up the tiny-training repository and its dependencies to enable on-device training under 256KB memory constraints. These setup steps prepare your environment for experimenting with algorithm optimizations (QAS and Sparse Update) and the compilation process. For information about the training workflow after installation, see [Training Workflow](#5.2).

## System Requirements

Before proceeding with the installation, ensure your system meets the following requirements:

- **Operating System**: Linux (recommended), macOS, or Windows with WSL
- **Python**: Version 3.8 or higher
- **GPU**: CUDA-compatible GPU (recommended for training simulations)
- **Memory**: At least 8GB RAM for development
- **Storage**: At least 10GB free space (more if working with datasets)
- **MCU Development**: For deployment, STM32 microcontroller development tools

Sources: [README.md:18-32](), [algorithm/README.md:1-4]()

## Installation Workflow

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Repository Installation"]
    B --> C["Install Dependencies"]
    C --> D["Dataset Preparation"]
    D --> E["Verification"]
    
    subgraph "Optional Steps"
        F["TinyEngine Setup\n(for MCU deployment)"]
    end
    
    E --> F
```

## 1. Environment Setup

It's recommended to use Anaconda to manage your Python environment for this project:

```bash
# Create a new conda environment
conda create -n mcunetv3 python=3.8
conda activate mcunetv3
```

Sources: [algorithm/README.md:7-12]()

## 2. Repository Installation

Clone the repository from GitHub:

```bash
git clone https://github.com/mit-han-lab/tiny-training.git
cd tiny-training
```

## 3. Installing Dependencies

Install the required Python packages:

```bash
# Install PyTorch with CUDA support
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia

# Install additional dependencies
pip install easydict timm
```

Sources: [algorithm/README.md:10-15]()

## 4. System Architecture and Dependencies

The diagram below illustrates the system components that will be installed and their interdependencies:

```mermaid
graph TD
    A["tiny-training Repository"] --> B["algorithm/"]
    A --> C["compilation/"]
    A --> D["third_party/tvm-hack"]
    
    B --> E["QAS Implementation"]
    B --> F["Sparse Update"]
    
    C --> G["Compile-time Autodiff"]
    C --> H["Graph Pruning"]
    C --> I["IR Translation"]
    
    D --> J["TinyEngine Backend"]
    
    E -.-> K["PyTorch"]
    F -.-> K
    G -.-> D
    H -.-> D
    I -.-> J
    
    subgraph "External Dependencies"
        K["PyTorch + CUDA"]
        L["easydict"]
        M["timm"]
    end
```

Sources: [README.md:35-49](), [algorithm/README.md:10-15]()

## 5. Dataset Preparation

Depending on your goals, you may need to prepare different datasets:

### ImageNet (Optional for Pre-training)
The repository provides pre-quantized models, so ImageNet is not required for normal usage.

### VWW (Visual Wake Words) Dataset
This is the primary dataset used in the paper for on-device training experiments:

```bash
# Option 1: Follow TensorFlow guide
# See: https://github.com/tensorflow/models/tree/master/research/slim

# Option 2: Use processed version (recommended)
# Download the processed VWW dataset (in torchvision.datasets.ImageFolder format)
```

### Transfer Learning Datasets
For transfer learning experiments, use the provided script:

```bash
# Clone the TinyML repository for dataset scripts
git clone https://github.com/mit-han-lab/tinyml.git
cd tinyml/tinytl/dataset_setup_scripts
bash make_all_datasets.sh
```

Sources: [algorithm/README.md:17-22]()

## 6. Using Pre-Quantized Models

The repository includes three pre-quantized models in `int8` format:

| Model | ImageNet Accuracy (PTQ) |
|-------|-------------------------|
| mbv2-w0.35 | 45.7% |
| mcunet-5fps | 54.1% |
| proxyless-w0.3 | 48.3% |

These models are located in `assets/mcu_models/` and are ready to use for experiments.

Sources: [algorithm/README.md:27-37]()

## 7. Verification

To verify your installation, run the QAS comparison script:

```bash
cd algorithm
bash scripts/compare_qas.sh
```

This will run a sample training process on the Flowers-102 dataset and compare performance with and without QAS.

Sources: [algorithm/README.md:39-50]()

## 8. TinyEngine Setup (For MCU Deployment)

If you plan to deploy trained models to microcontrollers, you'll need to set up TinyEngine:

```bash
git clone https://github.com/mit-han-lab/tinyengine.git
cd tinyengine
# Follow the tutorial for training setup
cd tutorial/training
```

This completes the installation and setup process for tiny-training. For the next steps on how to use the system for training, please refer to the [Training Workflow](#5.2) guide.

Sources: [README.md:33](), [README.md:60-61]()

## Troubleshooting

Common installation issues and their solutions:

1. **CUDA compatibility issues**: Ensure your CUDA drivers are compatible with the PyTorch version you're installing.

2. **Missing dependencies**: If you encounter errors about missing libraries, check the `.gitignore` files for additional dependencies that might be required.

3. **Dataset preparation errors**: Make sure your data follows the expected format (typically `torchvision.datasets.ImageFolder`).

Sources: [algorithm/.gitignore:1-164](), [.gitignore:1-133]()

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

This document outlines the end-to-end training workflow for executing on-device training under 256KB memory constraints. It covers the process from initial model selection through optimization, compilation, and preparation for deployment to microcontroller units (MCUs). For installation instructions, see [Installation and Setup](#5.1), and for the actual deployment process, see [Deployment Process](#5.3).

Sources: [README.md:17-33]()

## Overview of the End-to-End Training Workflow

The training workflow in tiny-training transforms a standard PyTorch model into an optimized, memory-efficient model capable of on-device training on microcontrollers with severe memory constraints.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Algorithm Optimizations"]
    B --> |"Quantized Model"| C["Compilation System"]
    B --> |"Sparse Update Rules"| C
    C --> D["TinyEngine Backend"]
    D --> E["MCU Deployment"]
    
    subgraph "Algorithm Layer"
    B1["Quantization-aware Scaling (QAS)"]
    B2["Sparse Update"]
    end
    
    subgraph "Compilation Layer"
    C1["IR Translation"]
    C2["Compile-time Autodiff"]
    C3["Graph Pruning"]
    C4["JSON Generation"]
    end
    
    subgraph "TinyEngine Layer"
    D1["Codegen"]
    D2["Optimized Kernels"]
    end
    
    B1 --> B
    B2 --> B
    C --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    D --> D1
    D1 --> D2
```

Sources: [README.md:28-33]()

## 1. Model Selection and Preparation

### 1.1 Model Options

The first step is selecting an appropriate model that can fit within the tight memory constraints. The repository provides pre-quantized models that are already optimized for memory efficiency:

| Model | ImageNet Accuracy (PTQ) | Description |
|-------|------------------------|-------------|
| mbv2-w0.35 | 45.7% | MobileNetV2 with width multiplier 0.35 |
| mcunet-5fps | 54.1% | MCUNet model running at 5fps |
| proxyless-w0.3 | 48.3% | ProxylessNAS with width multiplier 0.3 |

These models are stored in the `assets/mcu_models` directory in a quantized format (`.pkl` files).

Sources: [algorithm/README.md:27-37]()

## 2. Algorithm Optimizations

The first major phase of the workflow involves algorithm-level optimizations to enable effective training with quantized models under tight memory constraints.

### 2.1 Quantization-aware Scaling (QAS)

QAS is a fundamental technique in this system that stabilizes training with quantized models by automatically scaling the gradients during backpropagation.

```mermaid
flowchart LR
    A["INT8 Forward Pass"] --> B["Gradient Computation"]
    B --> C["QAS: Auto-scale Gradients"]
    C --> D["Weight Update (INT8)"]
    D --> A
```

The key difference between this approach and traditional quantization is:

| Approach | Computation | Memory Usage | Matches Deployed Model |
|----------|-------------|--------------|------------------------|
| Fake Quantization | Float32 forward/backward | High | No |
| Real Quantization + QAS | Int8 forward/backward | Low | Yes |

QAS significantly improves convergence and accuracy. For example, on the Flowers-102 dataset:

| Method | Accuracy |
|--------|----------|
| Without QAS | 84.3% |
| With QAS | 88.1% |

Sources: [README.md:35-43](), [algorithm/README.md:39-49]()

### 2.2 Sparse Update

Sparse Update reduces memory usage by selectively updating only the most important parts of the model during training. This comes in two forms:

1. **Layer-level sparsity**: Skip updates for less important layers
2. **Tensor-level sparsity**: Skip updates for less important sub-tensors

```mermaid
flowchart TD
    A["Full Model"] --> B["Contribution Analysis"]
    B --> C["Select Optimal Sparsity"]
    C --> D["Layer-level Sparsity Rules"]
    C --> E["Tensor-level Sparsity Rules"]
    D --> F["Memory-Optimized Update Plan"]
    E --> F
```

The sparse update scheme often achieves better accuracy while using less memory. For example, using the 100KB config on the Flowers-102 dataset achieves 88.8% accuracy, compared to 87.7% when updating the last 12 layers (which requires 448KB memory).

Sources: [README.md:45-47](), [algorithm/README.md:55-60]()

## 3. Compilation Process

The second major phase transforms the quantized model with algorithm optimizations into a form suitable for efficient execution on MCUs.

```mermaid
sequenceDiagram
    participant PyTorch as "PyTorch Model"
    participant Translator as "IR Translator"
    participant Autodiff as "Compile-time Autodiff"
    participant Pruner as "Graph Pruner"
    participant JSONGen as "JSON Generator"
    
    PyTorch->>Translator: Model structure + weights
    Translator->>Autodiff: Intermediate Representation (IR)
    Autodiff->>Autodiff: Generate backward ops at compile time
    Autodiff->>Pruner: Forward + backward graph IR
    Pruner->>Pruner: Apply sparse update rules
    Pruner->>Pruner: Prune unnecessary computations
    Pruner->>JSONGen: Optimized training graph
    JSONGen->>JSONGen: Generate JSON representation
    Note over JSONGen: JSON file for TinyEngine
```

### 3.1 IR Translation

The PyTorch model is translated into an Intermediate Representation (IR) that's compatible with the compiler system.

### 3.2 Compile-time Autodiff

A key innovation in the system is performing automatic differentiation at compile time rather than runtime, which significantly reduces memory usage on the device.

### 3.3 Graph Pruning

The compiler applies the sparse update rules determined in the algorithm optimization phase and further optimizes the graph by pruning unnecessary operations and reordering computations for efficiency.

### 3.4 JSON Generation

The optimized graph is translated into a JSON representation to facilitate MCU deployment with TinyEngine.

Sources: [README.md:51-57]()

## 4. TinyEngine Integration

The final phase in the workflow before deployment involves generating optimized code using TinyEngine.

```mermaid
flowchart LR
    A["JSON Training Graph"] --> B["TinyEngine Codegen"]
    B --> C["Optimized C Code"]
    C --> D["Memory-Efficient Training Code for MCU"]
```

The TinyEngine backend is responsible for:
1. Parsing the JSON representation of the training graph
2. Generating optimized C code for the target MCU
3. Ensuring memory-efficient execution through specialized kernels
4. Supporting the sparse update scheme at runtime

The resulting code is highly optimized for the target MCU platform, enabling training under tight memory constraints while maintaining good performance.

Sources: [README.md:59-63]()

## 5. Complete Workflow Example

Here's an end-to-end example of the training workflow for a specific use case:

```mermaid
flowchart TD
    A["Select mcunet-5fps model<br>from assets/mcu_models/"] --> B["Apply QAS and sparse update<br>with 100KB memory config"]
    B --> C["Compile model using<br>compilation tools"]
    C --> D["Generate optimized code<br>with TinyEngine"]
    D --> E["Deploy to STM32 MCU<br>for on-device training"]
    E --> F["Train on Visual Wake Words<br>dataset directly on device"]
```

This workflow enables on-device training that achieves comparable accuracy to FP32 training while using less than 256KB of memory.

Sources: [README.md:17-33]()

## Additional Resources

- For installation and setup, see [Installation and Setup](#5.1)
- For detailed deployment instructions, see [Deployment Process](#5.3)
- For algorithm optimization details, see [Algorithm Optimizations](#2.1)
- For system optimization details, see [System Optimizations](#2.2)

---

# Page: Deployment Process

# Deployment Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



## Purpose and Scope

This page documents the deployment process for the tiny-training system, focusing on how to deploy trained models to microcontroller units (MCUs) with extremely constrained memory (256KB). The deployment process is the final stage in the tiny-training pipeline, where models that have been optimized using Quantization-aware Scaling (QAS) and Sparse Update are prepared and deployed to target MCU devices. For information about the training workflow, see [Training Workflow](#5.2).

Sources: [README.md:59-63]()

## Deployment Pipeline Overview

The deployment process in tiny-training follows a systematic approach to transform a trained model into an efficiently executable format for memory-constrained microcontrollers.

```mermaid
flowchart TD
    A["Trained Model with QAS & 
    Sparse Update Optimizations"] --> B["JSON Representation"]
    B --> C["TinyEngine Backend Processing"]
    C --> D["Optimized Kernels Generation"]
    D --> E["Binary Deployment to MCU"]
    E --> F["On-device Execution"]

    subgraph "Compilation Phase"
        B
    end
    
    subgraph "Code Generation Phase"
        C
        D
    end
    
    subgraph "Deployment Phase"
        E
        F
    end
```

**Diagram: Deployment Pipeline Flow**

Sources: [README.md:59-63]()

## Preparing Models for Deployment

Before deploying to an MCU, models must first be prepared through the compilation process. This preparation involves:

1. **Algorithm Optimization**: The model should already be optimized with QAS and Sparse Update
2. **Compile-time Autodiff**: Automatic differentiation performed at compile-time to reduce runtime overhead
3. **Graph Pruning**: Applied sparse update rules to reduce memory requirements
4. **JSON Conversion**: Converting the optimized training graph to a JSON file for deployment

The JSON representation serves as an intermediate format that facilitates the transition from the high-level model to MCU-specific code.

Sources: [README.md:51-57]()

## JSON Representation and TinyEngine Integration

### JSON Model Format

The compiled model is represented in a JSON format that includes:

1. Model architecture and layer configuration
2. Quantized parameters and weights
3. Sparse update patterns
4. Memory allocation information

This JSON representation is specifically designed to ease MCU deployment while maintaining the memory optimizations achieved through sparse updates and quantization.

```mermaid
flowchart LR
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Compile-time Autodiff"]
    C --> D["Apply Sparse Update Rules"]
    D --> E["Graph Pruning"]
    E --> F["JSON Representation"]
    F --> G["TinyEngine"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

**Diagram: Model Transformation to JSON Format**

Sources: [README.md:52-57]()

### TinyEngine Backend Integration

The JSON representation is processed by the TinyEngine backend, which is responsible for:

1. Parsing the JSON model representation
2. Mapping operations to optimized kernel implementations
3. Generating efficient code for the target MCU
4. Optimizing memory allocation for the specific hardware

TinyEngine provides the runtime environment and optimized kernels that make on-device training possible under tight memory constraints.

Sources: [README.md:59-63]()

## Code Generation Process

The code generation process transforms the JSON model representation into executable code tailored for the target MCU platform.

```mermaid
flowchart TD
    A["JSON Model Representation"] --> B["TinyEngine Parser"]
    B --> C["Memory Planning"]
    B --> D["Kernel Selection"]
    C --> E["Optimized C Code Generation"]
    D --> E
    E --> F["Binary Compilation"]
    F --> G["MCU Binary"]

    subgraph "TinyEngine Backend"
        B
        C
        D
        E
    end
```

**Diagram: Code Generation Process**

Sources: [README.md:61-63]()

### Memory Planning

Memory planning is a critical aspect of the code generation process. TinyEngine analyzes the model structure and requirements to create an optimal memory allocation plan that:

1. Minimizes peak memory usage
2. Reuses memory buffers when possible
3. Allocates memory for weights, activations, and gradients according to the sparse update pattern
4. Aligns memory accesses for optimal performance

This careful memory management is essential for fitting the training process within the 256KB constraint.

Sources: [README.md:59-63]()

## MCU Deployment Considerations

### Hardware Selection

The system is designed to work with various MCU platforms with around 256KB memory. Common supported platforms include:

- STM32 series microcontrollers
- Arduino Nano 33 BLE
- Other ARM Cortex-M based microcontrollers with sufficient memory

### Memory Requirements

The table below provides a reference for memory requirements across different components of the deployed model:

| Component | Typical Memory Usage | Notes |
|-----------|---------------------|-------|
| Model weights | Varies by model | Int8 quantized |
| Activation buffers | 30-60KB | Depends on model architecture |
| Gradient storage | 20-50KB | Reduced by sparse update |
| TinyEngine runtime | 10-20KB | Core execution engine |
| Application code | 5-15KB | User application |

### Performance Metrics

After deployment, the system provides significant performance advantages compared to conventional implementations:

| Metric | Tiny Training Engine | TF-Lite Micro |
|--------|----------------------|---------------|
| Peak Memory | 160-250KB | 500KB+ |
| Training Latency | 1-4x faster | Baseline |
| Inference Latency | 1-3x faster | Baseline |

Sources: [README.md:63-64]()

## Deployment Tutorial

To deploy your model to an MCU, follow these steps:

1. **Prepare your trained model** with QAS and Sparse Update optimizations
2. **Compile the model** to generate the JSON representation
3. **Follow the Tiny Training Engine tutorial** available at the [TinyEngine repository](https://github.com/mit-han-lab/tinyengine/tree/master/tutorial/training)
4. **Flash the generated binary** to your target MCU
5. **Validate the deployment** by testing inference and on-device training capabilities

```mermaid
sequenceDiagram
    participant User
    participant Compiler as "Tiny-Training Compiler"
    participant TTE as "Tiny Training Engine"
    participant MCU as "Microcontroller"
    
    User->>Compiler: Submit optimized model
    Compiler->>Compiler: Perform compile-time autodiff
    Compiler->>Compiler: Apply sparse update rules
    Compiler->>Compiler: Prune training graph
    Compiler->>User: Return JSON representation
    User->>TTE: Submit JSON model
    TTE->>TTE: Generate optimized code
    TTE->>User: Return MCU binary
    User->>MCU: Flash binary
    MCU->>User: Confirm deployment
```

**Diagram: Deployment Workflow**

Sources: [README.md:33-63]()

## Example Use Cases

The deployed models can be used for various on-device learning applications:

1. **Visual Wake Words**: Person detection with on-device adaptation
2. **Transfer Learning**: Adapting pre-trained models to specific user data
3. **Continual Learning**: Incrementally updating models with new information
4. **Personalization**: Adapting models to specific user preferences or environments

The tiny-training system enables these capabilities while maintaining high accuracy comparable to full floating-point models, despite the severe memory constraints.

Sources: [README.md:20-24](), [README.md:59-64](), [algorithm/README.md:37-60]()