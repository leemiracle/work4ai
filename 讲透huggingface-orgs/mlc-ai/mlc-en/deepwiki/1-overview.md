<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [chapter_introduction/index.md](chapter_introduction/index.md)
- [index.md](index.md)
- [serve_local.sh](serve_local.sh)

</details>



## Purpose and Scope

This document provides an overview of the Machine Learning Compiler (MLC) system, a comprehensive framework for transforming machine learning models from their development form to optimized deployment form. MLC addresses the fundamental challenge of deploying AI models across diverse production environments while maintaining performance, minimizing dependencies, and leveraging hardware-specific optimizations.

The MLC system encompasses multiple layers of abstraction and optimization, from high-level computational graph transformations to low-level tensor program scheduling. For detailed information about specific subsystems, see [TensorIR System](#2) for low-level tensor optimizations, [End-to-End Compilation](#3) for the complete pipeline, [Optimization Systems](#4) for acceleration techniques, and [Framework Integration](#5) for importing models from external frameworks.

Sources: [index.md:1-31](), [chapter_introduction/index.md:17-23]()

## Development vs Deployment Forms

MLC fundamentally transforms machine learning applications between two distinct forms:

**Development Form** refers to the elements used during model development, typically including:
- Model descriptions in frameworks like PyTorch, TensorFlow, or JAX
- Associated model weights and parameters
- High-level computational graphs with standard operations

**Deployment Form** refers to the optimized elements needed for production execution:
- Generated code supporting each model operation
- Resource management routines for memory and computation
- Environment-specific interfaces (e.g., Java APIs for Android)

```mermaid
flowchart LR
    subgraph DevForm["Development Form"]
        PyTorchModel["PyTorch nn.Module"]
        Weights["Model Weights"]
        HighLevelOps["Standard Operations<br/>(linear, conv, relu)"]
    end
    
    subgraph MLCProcess["MLC Transformation"]
        GraphImport["FX Graph Import"]
        RelaxIR["Relax IR Construction"]
        TensorIRLower["TensorIR Lowering"]
        Optimization["Multi-layer Optimization"]
    end
    
    subgraph DeployForm["Deployment Form"]
        OptimizedCode["Hardware-Specific Code"]
        ResourceMgmt["Memory Management"]
        RuntimeAPI["Target Runtime APIs"]
    end
    
    DevForm --> MLCProcess
    MLCProcess --> DeployForm
    
    PyTorchModel --> GraphImport
    Weights --> RelaxIR
    HighLevelOps --> TensorIRLower
```

**MLC Development to Deployment Transformation**

This transformation process does not necessarily involve traditional code generation - it can also translate development forms into optimized library function calls or hardware-specific instruction sequences.

Sources: [chapter_introduction/index.md:19-33]()

## Core System Architecture

The MLC system implements a layered compilation architecture with distinct intermediate representations and optimization stages:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        FXGraph["torch.fx.GraphModule"]
        ModelWeights["Pre-trained Parameters"]
    end
    
    subgraph HighLevel["High-Level IR"]
        BlockBuilder["relax.BlockBuilder"]
        RelaxFunction["relax.Function"]
        IRModule["tvm.IRModule"]
    end
    
    subgraph LowLevel["Low-Level IR"]
        PrimFunc["tvm.tir.PrimFunc"]
        TensorIRAST["TensorIR AST"]
        Schedule["tvm.tir.Schedule"]
    end
    
    subgraph Execution["Execution Layer"]
        VirtualMachine["relax.VirtualMachine"]
        CodeGen["Target Code Generation"]
        Runtime["Hardware Runtime"]
    end
    
    subgraph OptSystems["Optimization Systems"]
        GraphOpt["Graph-Level Transforms"]
        TIRSchedule["TensorIR Scheduling"]
        MetaSchedule["Auto-Optimization Search"]
    end
    
    FXGraph --> BlockBuilder
    ModelWeights --> RelaxFunction
    BlockBuilder --> IRModule
    RelaxFunction --> IRModule
    
    IRModule --> PrimFunc
    PrimFunc --> TensorIRAST
    TensorIRAST --> Schedule
    
    Schedule --> VirtualMachine
    VirtualMachine --> CodeGen
    CodeGen --> Runtime
    
    GraphOpt --> IRModule
    TIRSchedule --> Schedule
    MetaSchedule --> TIRSchedule
```

**MLC System Architecture with Code Entities**

The system operates through several key abstractions:

| Layer | Code Entity | Purpose |
|-------|-------------|---------|
| Input Import | `torch.fx.GraphModule` | Symbolic execution trace of PyTorch models |
| High-Level IR | `relax.BlockBuilder` | Constructs computational graphs |
| High-Level IR | `tvm.IRModule` | Container for functions across IRs |
| Low-Level IR | `tvm.tir.PrimFunc` | Primitive tensor functions |
| Optimization | `tvm.tir.Schedule` | Program transformation interface |
| Execution | `relax.VirtualMachine` | Runtime execution engine |

Sources: [index.md:19-30](), [chapter_introduction/index.md:61-77]()

## Core Goals

MLC pursues three primary objectives in the transformation process:

### Integration and Dependency Minimization
The compilation process assembles only necessary elements for deployment, excluding unused components. For example, a mobile flower classification app would include only image classification operations, not unrelated NLP embedding lookups. This selective assembly reduces deployment size and broadens environment compatibility.

### Hardware Native Acceleration  
Each deployment environment provides specific acceleration capabilities. MLC leverages these through:
- Invocation of native acceleration libraries
- Code generation targeting specialized instructions (e.g., TensorCore)
- Memory hierarchy optimization for specific hardware architectures

### General Optimization
MLC applies multiple optimization strategies to equivalent execution paths:
- Memory usage minimization
- Execution efficiency improvements  
- Resource utilization optimization

These goals often overlap - hardware acceleration and integration can be viewed as specialized forms of general optimization.

Sources: [chapter_introduction/index.md:34-42]()

## Key Elements

### Tensors and Tensor Functions

**Tensors** represent the fundamental data structure - multidimensional arrays containing inputs, outputs, and intermediate results of neural network execution.

**Tensor Functions** encode the computational knowledge of neural networks, taking tensors as input and producing tensor outputs. These functions can represent:
- Individual operations (e.g., matrix multiplication, activation functions)
- Fused operation sequences (e.g., `linear_relu` combining linear transformation and activation)
- Complete end-to-end model execution

### Abstraction and Implementation Hierarchy

```mermaid
graph TD
    subgraph Abstractions["Abstraction Levels"]
        HighGraph["Computational Graph<br/>relax.Function"]
        MidTensor["Tensor Operations<br/>tvm.tir.PrimFunc"]
        LowLoop["Loop Nests<br/>TensorIR AST"]
        CodeImpl["Generated Code<br/>LLVM/CUDA"]
    end
    
    subgraph Transformations["Transformation Operations"]
        GraphFusion["Graph Fusion"]
        SchedulePrim["Schedule Primitives"]
        CodeOpt["Code Optimization"]
    end
    
    HighGraph --> MidTensor
    MidTensor --> LowLoop  
    LowLoop --> CodeImpl
    
    GraphFusion --> HighGraph
    SchedulePrim --> LowLoop
    CodeOpt --> CodeImpl
```

**Abstraction and Implementation Layers**

MLC operates by transforming tensor functions across different abstraction levels. Each abstraction specifies "what" to compute while leaving implementation details ("how" to compute) to lower levels. The system provides transformation operations at each level to optimize for specific deployment requirements.

Sources: [chapter_introduction/index.md:65-91]()

## Educational Framework Integration

The MLC system includes a comprehensive educational component built using the `d2lbook` system. The documentation structure mirrors the technical architecture:

| Chapter | Technical Focus | Documentation Path |
|---------|----------------|-------------------|
| Introduction | Core concepts and motivation | `chapter_introduction/` |
| Tensor Program | TensorIR fundamentals | `chapter_tensor_program/` |
| End-to-End | Complete compilation pipeline | `chapter_end_to_end/` |
| Auto Optimization | MetaSchedule system | `chapter_auto_program_optimization/` |
| Integration | Framework import mechanisms | `chapter_integration/` |
| GPU Acceleration | Hardware specialization | `chapter_gpu_acceleration/` |
| Graph Optimization | High-level transformations | `chapter_graph_optimization/` |

The documentation system automatically builds and deploys educational content that explains the complex compilation process through structured learning materials.

Sources: [index.md:19-30](), [serve_local.sh:1-4]()

---

