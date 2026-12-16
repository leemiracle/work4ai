<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · page 2 System Architecture · fetched 2026-11-22 -->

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

