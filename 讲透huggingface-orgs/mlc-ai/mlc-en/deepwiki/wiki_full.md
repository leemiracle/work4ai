# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_end_to_end/e2e-assignment.md](chapter_end_to_end/e2e-assignment.md)
- [img/dev-deploy-form.png](img/dev-deploy-form.png)
- [img/integration_block_builder.png](img/integration_block_builder.png)
- [img/intro-gap.png](img/intro-gap.png)
- [img/mlc-abstraction-impl.png](img/mlc-abstraction-impl.png)
- [img/mlc-elem-transform.png](img/mlc-elem-transform.png)
- [img/mlc-elements.png](img/mlc-elements.png)
- [setup.py](setup.py)

</details>



This page provides a hands-on introduction to MLC (Machine Learning Compiler) with setup instructions and a complete end-to-end example demonstrating the compilation pipeline. You'll learn to transform ML models from development form to optimized deployment using MLC's core APIs and abstractions.

For detailed information about MLC's overall architecture, see [Architecture Overview](#1.2). For comprehensive coverage of TensorIR fundamentals, see [TensorIR System](#2). For framework integration details, see [Framework Integration](#5).

## Installation and Setup

MLC requires Python 3.7 or higher and can be installed through multiple channels.

### Package Installation

The core MLC package includes essential dependencies for compilation and optimization:

```bash
# Install MLC nightly build
python3 -m pip install mlc-ai-nightly -f https://mlc.ai/wheels

# Install PyTorch for framework integration
python3 -m pip install torch torchvision torchaudio torchsummary --extra-index-url https://download.pytorch.org/whl/cpu
```

### Core Dependencies

MLC's compilation system requires several key packages that are automatically installed:

| Package | Purpose |
|---------|---------|
| `numpy` | Tensor operations and data handling |
| `torch` | PyTorch model import and integration |
| `matplotlib` | Visualization and debugging |
| `jupyter` | Interactive development environment |

Sources: [setup.py:4-16](), [chapter_end_to_end/e2e-assignment.md:24-27]()

## MLC System Architecture

MLC operates as a multi-layered compilation framework that transforms ML models through different intermediate representations before generating optimized code.

### Core Components Overview

```mermaid
graph TB
    subgraph "Input Layer"
        PyTorchModel["PyTorch nn.Module"]
        Weights["Pre-trained Weights"]
    end
    
    subgraph "MLC Compilation Pipeline"
        BlockBuilder["relax.BlockBuilder"]
        IRModule["IRModule Container"]
        RelaxFunc["Relax Functions"]
        TensorIRFunc["TensorIR Functions"]
        Schedule["tvm.tir.Schedule"]
    end
    
    subgraph "Execution Layer"
        VM["relax.VirtualMachine"]
        Results["Optimized Results"]
    end
    
    PyTorchModel --> BlockBuilder
    Weights --> BlockBuilder
    BlockBuilder --> IRModule
    IRModule --> RelaxFunc
    IRModule --> TensorIRFunc
    TensorIRFunc --> Schedule
    Schedule --> VM
    VM --> Results
    
    RelaxFunc -.->|"call_tir"| TensorIRFunc
```

### Key Abstractions and APIs

MLC provides several essential abstractions for model compilation:

```mermaid
graph LR
    subgraph "High-Level APIs"
        BB["BlockBuilder"]
        EmitTE["emit_te()"]
        EmitOutput["emit_output()"]
    end
    
    subgraph "Intermediate Representations"
        RelaxIR["Relax IR"]
        TensorIR["TensorIR"]
        CallTIR["call_tir operations"]
    end
    
    subgraph "Execution Runtime"
        Build["relax.vm.build()"]
        VM2["VirtualMachine"]
        Execute["vm[\"main\"]()"]
    end
    
    BB --> EmitTE
    EmitTE --> TensorIR
    EmitTE --> CallTIR
    CallTIR --> RelaxIR
    RelaxIR --> Build
    Build --> VM2
    VM2 --> Execute
```

Sources: [chapter_end_to_end/e2e-assignment.md:145-156](), [chapter_end_to_end/e2e-assignment.md:213-218]()

## First Example: Building a Simple Model

### Model Construction with BlockBuilder

The `relax.BlockBuilder` is the primary API for constructing MLC models. It creates an `IRModule` containing both high-level Relax functions and low-level TensorIR implementations.

```mermaid
graph TD
    subgraph "BlockBuilder Construction Process"
        Start["bb = relax.BlockBuilder()"]
        DefineInput["x = relax.Var(name, shape, dtype)"]
        FuncContext["with bb.function(name, [inputs]):"]
        DataflowBlock["with bb.dataflow():"]
        EmitOp["lv = bb.emit_te(op_func, *inputs)"]
        EmitOut["gv = bb.emit_output(lv)"]
        FuncOut["bb.emit_func_output(gv)"]
        GetModule["mod = bb.get()"]
    end
    
    Start --> DefineInput
    DefineInput --> FuncContext
    FuncContext --> DataflowBlock
    DataflowBlock --> EmitOp
    EmitOp --> EmitOut
    EmitOut --> FuncOut
    FuncOut --> GetModule
```

### Tensor Expression Integration

The `emit_te` API converts Tensor Expression descriptions into optimized TensorIR functions:

```python
def relu_te(A):
    B = te.compute(shape=(128, 128), 
                   fcompute=lambda i, j: te.max(A[i, j], 0), 
                   name="B")
    return B

# Inside BlockBuilder context
lv0 = bb.emit_te(relu_te, input_tensor)
```

This generates:
- A TensorIR function implementing the ReLU operation
- A `call_tir` operation in the Relax function referencing the TensorIR implementation

Sources: [chapter_end_to_end/e2e-assignment.md:158-173](), [chapter_end_to_end/e2e-assignment.md:147-150]()

## End-to-End Compilation Workflow

### PyTorch Model Import and Transformation

MLC can import PyTorch models and transform them through its compilation pipeline:

```mermaid
graph LR
    subgraph "PyTorch Model"
        Conv2d["nn.Conv2d"]
        ReLU["nn.ReLU"]
        MaxPool["nn.MaxPool2d"]
        Linear["nn.Linear"]
    end
    
    subgraph "MLC Representation"
        ConvTE["conv2d_te()"]
        ReluTE["relu_te()"]
        PoolTE["maxpool_te()"]
        LinearTE["linear_te()"]
    end
    
    subgraph "Generated IRModule"
        ConvTIR["conv2d TensorIR"]
        ReluTIR["relu TensorIR"]
        PoolTIR["maxpool TensorIR"]
        LinearTIR["linear TensorIR"]
        MainFunc["main Relax function"]
    end
    
    Conv2d --> ConvTE
    ReLU --> ReluTE
    MaxPool --> PoolTE
    Linear --> LinearTE
    
    ConvTE --> ConvTIR
    ReluTE --> ReluTIR
    PoolTE --> PoolTIR
    LinearTE --> LinearTIR
    
    ConvTIR -.->|"call_tir"| MainFunc
    ReluTIR -.->|"call_tir"| MainFunc
    PoolTIR -.->|"call_tir"| MainFunc
    LinearTIR -.->|"call_tir"| MainFunc
```

### Compilation and Execution Pipeline

The complete workflow from model definition to execution involves several key steps:

```mermaid
graph TD
    subgraph "Model Definition"
        ModelDef["PyTorch Model Definition"]
        WeightMap["weight_map Parameters"]
    end
    
    subgraph "IRModule Construction"
        BB2["relax.BlockBuilder()"]
        Constants["relax.const() for weights"]
        EmitOps["emit_te() for operations"]
        IRMod["Complete IRModule"]
    end
    
    subgraph "Optional Optimization"
        Schedule2["tvm.tir.Schedule(mod)"]
        Transform["Schedule Transformations"]
        OptMod["Optimized IRModule"]
    end
    
    subgraph "Runtime Execution"
        Build2["relax.vm.build(mod, target)"]
        CreateVM["relax.VirtualMachine(exec, dev)"]
        Execute2["vm[\"main\"](inputs)"]
    end
    
    ModelDef --> BB2
    WeightMap --> Constants
    BB2 --> Constants
    Constants --> EmitOps
    EmitOps --> IRMod
    
    IRMod --> Schedule2
    Schedule2 --> Transform
    Transform --> OptMod
    OptMod --> Build2
    
    IRMod --> Build2
    Build2 --> CreateVM
    CreateVM --> Execute2
```

Sources: [chapter_end_to_end/e2e-assignment.md:193-244](), [chapter_end_to_end/e2e-assignment.md:213-229]()

## Key APIs and Development Workflow

### BlockBuilder Core Methods

The `relax.BlockBuilder` class provides the primary interface for constructing MLC models:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `bb.function(name, inputs)` | Define function scope | Top-level context manager |
| `bb.dataflow()` | Create dataflow block | Within function context |
| `bb.emit_te(func, *args)` | Emit TensorIR operation | Within dataflow block |
| `bb.emit_output(var)` | Mark dataflow output | End of dataflow block |
| `bb.emit_func_output(var)` | Set function return | End of function definition |
| `bb.get()` | Retrieve IRModule | After construction complete |

### TensorIR Schedule Transformations

For performance optimization, MLC provides schedule transformations through `tvm.tir.Schedule`:

```python
# Create schedule for IRModule
sch = tvm.tir.Schedule(mod)

# Get specific blocks and functions
block = sch.get_block(name="block_name", func_name="function_name")

# Apply transformations
loops = sch.get_loops(block)
sch.split(loops[0], factors=[2, 4])
sch.parallel(loops[1])
sch.vectorize(loops[2])
```

### Runtime Execution

Model execution uses the Relax Virtual Machine:

```python
# Build executable
exec = relax.vm.build(mod, target="llvm")
dev = tvm.cpu()
vm = relax.VirtualMachine(exec, dev)

# Execute main function
result = vm["main"](input_data)
```

Sources: [chapter_end_to_end/e2e-assignment.md:164-172](), [chapter_end_to_end/e2e-assignment.md:418-436](), [chapter_end_to_end/e2e-assignment.md:213-218]()

## External Library Integration

### Runtime Function Registration

MLC supports integration with external libraries through runtime function registration:

```python
@tvm.register_func("env.custom_op", override=True)
def custom_operation(x: tvm.nd.NDArray, out: tvm.nd.NDArray):
    # Implementation using external libraries
    x_torch = torch.from_dlpack(x)
    result = torch.custom_func(x_torch)
    torch.ops.aten.copy_(torch.from_dlpack(out), result)
```

This registered function can be called within IRModule using `call_tir` operations, enabling seamless integration with PyTorch, NumPy, or other external backends.

Sources: [chapter_end_to_end/e2e-assignment.md:254-279](), [chapter_end_to_end/e2e-assignment.md:282-313]()

## Next Steps

After completing this introduction, you can explore more advanced topics:

- **TensorIR Fundamentals**: Learn about low-level tensor program representation and optimization primitives in [TensorIR System](#2)
- **End-to-End Compilation**: Understand the complete compilation flow and IRModule management in [End-to-End Compilation](#3)
- **GPU Acceleration**: Explore hardware-specific optimizations in [GPU Acceleration](#4.1)
- **Framework Integration**: Learn detailed PyTorch integration patterns in [PyTorch Integration](#5.1)

The MLC system provides a flexible foundation for ML model compilation and optimization, with abstractions that bridge high-level model definitions to low-level optimized implementations.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_end_to_end/e2e-assignment.md](chapter_end_to_end/e2e-assignment.md)
- [img/e2e_compare_to_lnumpy.png](img/e2e_compare_to_lnumpy.png)
- [img/e2e_computational_graph_call_tir.png](img/e2e_computational_graph_call_tir.png)
- [img/e2e_computational_graph_numpy.png](img/e2e_computational_graph_numpy.png)
- [img/e2e_fashionmnist_mlp_model.png](img/e2e_fashionmnist_mlp_model.png)
- [img/integration_block_builder.png](img/integration_block_builder.png)
- [img/tensor_func_linear_relu.png](img/tensor_func_linear_relu.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the MLC (Machine Learning Compiler) system architecture, detailing how different components work together to transform machine learning models from development frameworks into optimized executable forms. MLC implements a multi-layered compilation approach that bridges high-level model descriptions to hardware-specific optimized code.

For hands-on examples of using MLC, see [Getting Started](#1.1). For detailed information about the low-level tensor optimization engine, see [TensorIR System](#2). For complete compilation workflows, see [End-to-End Compilation](#3).

## System Architecture Overview

MLC consists of several interconnected subsystems that work together to provide end-to-end machine learning model compilation capabilities.

### Core Architecture Components

```mermaid
graph TB
    subgraph "MLC Compilation Framework"
        subgraph "Input Layer"
            PyTorchModels["PyTorch Models<br/>(nn.Module)"]
            PretrainedWeights["Pre-trained Weights<br/>(Parameters)"]
        end
        
        subgraph "Construction Layer"
            BlockBuilder["relax.BlockBuilder<br/>(IR Construction)"]
            EmitTE["emit_te API<br/>(TE to TensorIR)"]
        end
        
        subgraph "Intermediate Representations"
            RelaxIR["Relax IR<br/>(High-level Graph)"]
            TensorIR["TensorIR<br/>(Low-level Programs)"]
            IRModule["IRModule<br/>(Function Container)"]
        end
        
        subgraph "Optimization Engine"
            Schedule["tvm.tir.Schedule<br/>(Transformation API)"]
            MetaSchedule["MetaSchedule<br/>(Auto Optimization)"]
            TOPI["TOPI Library<br/>(Operator Inventory)"]
        end
        
        subgraph "Execution Runtime"
            VirtualMachine["relax.VirtualMachine<br/>(Runtime Executor)"]
            ExternalFuncs["External Functions<br/>(tvm.register_func)"]
        end
    end
    
    PyTorchModels --> BlockBuilder
    PretrainedWeights --> BlockBuilder
    BlockBuilder --> EmitTE
    EmitTE --> RelaxIR
    RelaxIR --> IRModule
    IRModule --> TensorIR
    TensorIR --> Schedule
    Schedule --> MetaSchedule
    TOPI --> EmitTE
    IRModule --> VirtualMachine
    ExternalFuncs --> VirtualMachine
```

**Sources:** [setup.py:18-29](), [chapter_end_to_end/e2e-assignment.md:144-156]()

### Multi-Layer Compilation Flow

The MLC system implements a progressive compilation approach that transforms models through multiple abstraction levels:

```mermaid
flowchart LR
    subgraph "Framework Integration"
        FXTrace["FX Symbolic Trace<br/>(Graph Extraction)"]
        WeightLoad["Weight Loading<br/>(Parameter Import)"]
    end
    
    subgraph "High-Level Construction"
        BBFunction["bb.function()<br/>(Function Definition)"]
        DataflowBlock["bb.dataflow()<br/>(Block Construction)"]
        EmitOps["bb.emit_te()<br/>(Operator Emission)"]
    end
    
    subgraph "IR Generation"
        RelaxFunc["Relax Function<br/>(call_tir operations)"]
        TIRFuncs["TensorIR Functions<br/>(Primitive Operations)"]
        ModuleGen["IRModule Generation<br/>(Complete Program)"]
    end
    
    subgraph "Optimization Phase"
        GetBlocks["sch.get_block()<br/>(Block Access)"]
        Transform["Schedule Primitives<br/>(split, fuse, parallel)"]
        CodeGen["Code Generation<br/>(Target Compilation)"]
    end
    
    subgraph "Runtime Execution"
        BuildMod["relax.vm.build()<br/>(Module Build)"]
        VMExec["vm[\"main\"]()<br/>(Function Execution)"]
        Results["Optimized Results<br/>(Performance Output)"]
    end
    
    FXTrace --> BBFunction
    WeightLoad --> DataflowBlock
    BBFunction --> DataflowBlock
    DataflowBlock --> EmitOps
    EmitOps --> RelaxFunc
    RelaxFunc --> TIRFuncs
    TIRFuncs --> ModuleGen
    ModuleGen --> GetBlocks
    GetBlocks --> Transform
    Transform --> CodeGen
    CodeGen --> BuildMod
    BuildMod --> VMExec
    VMExec --> Results
```

**Sources:** [chapter_end_to_end/e2e-assignment.md:164-172](), [chapter_end_to_end/e2e-assignment.md:213-217]()

## Key Intermediate Representations

### IRModule Structure

The `IRModule` serves as the central container for all functions in MLC's compilation pipeline:

| Component | Purpose | Code Entity |
|-----------|---------|-------------|
| **Relax Functions** | High-level computational graphs with dataflow blocks | `@R.function` decorators |
| **TensorIR Functions** | Low-level tensor computations with explicit loops | `@T.prim_func` decorators |
| **External Functions** | Integration points for external libraries | `tvm.register_func` registrations |

### Relax IR Features

Relax IR provides the high-level abstraction for neural network computations:

- **Dataflow Blocks**: Structured computation regions using `bb.dataflow()` context
- **Call Operations**: `call_tir` operations linking to TensorIR implementations  
- **Variable Management**: Tensor variables with shape and dtype information
- **Output Management**: `bb.emit_output()` and `bb.emit_func_output()` for result handling

### TensorIR Characteristics

TensorIR represents low-level tensor computations with:

- **Loop Structures**: Explicit iteration patterns for tensor operations
- **Memory Management**: Buffer allocations and memory scoping
- **Axis Semantics**: Spatial (`S`) and reduction (`R`) axis classifications
- **Scheduling Interface**: Transformation primitives through `tvm.tir.Schedule`

**Sources:** [chapter_end_to_end/e2e-assignment.md:145-156](), [chapter_end_to_end/e2e-assignment.md:416-417]()

## Integration and Extension Mechanisms

### External Library Integration

MLC supports integration with external computational libraries through a registration mechanism:

```mermaid
graph TD
    subgraph "Integration Pattern"
        Register["@tvm.register_func()<br/>(Function Registration)"]
        ExternalImpl["External Implementation<br/>(PyTorch/NumPy)"]
        CallTIR["call_tir Operation<br/>(IR Integration)"]
        DLPack["DLPack Protocol<br/>(Memory Bridge)"]
    end
    
    subgraph "Usage Flow"
        RelaxCode["Relax Function Code"]
        ExternalCall["External Function Call"]
        RuntimeExec["Runtime Execution"]
    end
    
    Register --> ExternalImpl
    ExternalImpl --> DLPack
    CallTIR --> Register
    RelaxCode --> CallTIR
    CallTIR --> ExternalCall
    ExternalCall --> RuntimeExec
```

### BlockBuilder Construction API

The `relax.BlockBuilder` provides the primary construction interface:

| Method | Purpose | Context Usage |
|--------|---------|---------------|
| `bb.function(name, params)` | Define function signature | Top-level function creation |
| `bb.dataflow()` | Create computation block | Structured operation grouping |  
| `bb.emit_te(func, *inputs)` | Convert TE to TensorIR | Operator implementation |
| `bb.emit(operation)` | Add direct operation | External function calls |
| `bb.emit_output(var)` | Mark block output | Dataflow block termination |

**Sources:** [chapter_end_to_end/e2e-assignment.md:254-266](), [chapter_end_to_end/e2e-assignment.md:284-285]()

## Optimization Infrastructure

### Schedule-Based Transformations

The optimization system centers around `tvm.tir.Schedule` for TensorIR transformations:

```mermaid
graph LR
    subgraph "Schedule Operations"
        GetBlock["sch.get_block()<br/>(Block Access)"]
        GetLoops["sch.get_loops()<br/>(Loop Access)"]
        Split["sch.split()<br/>(Loop Division)"]
        Fuse["sch.fuse()<br/>(Loop Combination)"]
        Parallel["sch.parallel()<br/>(Parallelization)"]
        Vectorize["sch.vectorize()<br/>(SIMD Operations)"]
    end
    
    subgraph "Transformation Flow"
        OriginalIR["Original TensorIR"]
        ScheduleOps["Schedule Operations"]
        OptimizedIR["Optimized TensorIR"]
        TargetCode["Target Code"]
    end
    
    OriginalIR --> GetBlock
    GetBlock --> GetLoops
    GetLoops --> Split
    Split --> Fuse
    Fuse --> Parallel
    Parallel --> Vectorize
    ScheduleOps --> OptimizedIR
    OptimizedIR --> TargetCode
```

### Automatic Optimization

The MetaSchedule system provides automated optimization search capabilities, working alongside manual scheduling approaches to find optimal transformations for different hardware targets.

**Sources:** [chapter_end_to_end/e2e-assignment.md:321-324](), [chapter_end_to_end/e2e-assignment.md:418-443]()

## Documentation and Development Infrastructure

### Educational Framework Integration

MLC includes a comprehensive documentation system built around d2lbook that mirrors the technical architecture:

| System Component | Documentation Coverage | Integration Purpose |
|------------------|----------------------|-------------------|
| **TensorIR System** | Fundamental concepts and transformations | Low-level optimization education |
| **End-to-End Pipeline** | Complete compilation workflows | System integration understanding |
| **Framework Integration** | PyTorch and external library usage | Practical application guidance |
| **Optimization Systems** | Manual and automatic optimization | Performance engineering education |

The documentation system uses the same code entities and examples as the implementation, ensuring consistency between educational content and actual system usage.

**Sources:** [setup.py:1-29](), [chapter_end_to_end/e2e-assignment.md:15-446]()

---

# Page: TensorIR System

# TensorIR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tensor_program/case_study.md](chapter_tensor_program/case_study.md)
- [chapter_tensor_program/index.md](chapter_tensor_program/index.md)

</details>



TensorIR is the low-level tensor program representation that forms the optimization engine of the MLC (Machine Learning Compiler) system. It provides abstractions for representing tensor computations as loops, blocks, and memory operations, along with a transformation system for hardware-specific optimization. TensorIR operates at the primitive tensor function level, handling the final stages of compilation before code generation.

For information about high-level graph representations, see [End-to-End Compilation](#3). For automatic optimization strategies, see [Optimization Systems](#4).

## System Architecture

TensorIR operates as the low-level compilation layer in MLC, transforming high-level tensor operations into optimized hardware-specific code.

**TensorIR System Architecture**

```mermaid
graph TB
    subgraph "TensorIR Core System"
        IRModule["IRModule<br/>Function Container"]
        PrimFunc["T.prim_func<br/>Primitive Functions"]
        
        subgraph "Program Representation"
            TensorAST["TensorIR AST<br/>Loops & Blocks"]
            BufferSystem["T.Buffer<br/>Memory Management"]
            BlockSystem["T.block<br/>Computation Units"]
        end
        
        subgraph "Transformation Engine" 
            Schedule["tvm.tir.Schedule<br/>Transformation API"]
            Primitives["Schedule Primitives<br/>split, fuse, reorder, parallel"]
        end
        
        subgraph "Code Generation"
            BuildSystem["tvm.build<br/>Target Compilation"]
            RuntimeModule["runtime.Module<br/>Executable Functions"]
        end
    end
    
    subgraph "Input Sources"
        TVMScript["TVMScript<br/>Direct Implementation"]
        TensorExpr["te.create_prim_func<br/>Generated from TE"]
        Transformations["Graph Transformations<br/>From Relax IR"]
    end
    
    subgraph "Hardware Targets"
        LLVM["LLVM Target<br/>CPU Backend"]
        CUDA["CUDA Target<br/>GPU Backend"] 
        ROCm["ROCm Target<br/>AMD GPU"]
    end
    
    TVMScript --> IRModule
    TensorExpr --> IRModule  
    Transformations --> IRModule
    
    IRModule --> PrimFunc
    PrimFunc --> TensorAST
    PrimFunc --> BufferSystem
    TensorAST --> BlockSystem
    
    BlockSystem --> Schedule
    Schedule --> Primitives
    Schedule --> BuildSystem
    
    BuildSystem --> LLVM
    BuildSystem --> CUDA
    BuildSystem --> ROCm
    BuildSystem --> RuntimeModule
```

*Sources: [chapter_tensor_program/case_study.md:22-341]()*

## Program Representation

TensorIR represents tensor computations through several key abstractions that capture both the computation pattern and optimization opportunities.

### IRModule and Primitive Functions

The `IRModule` serves as the container for tensor functions, while `T.prim_func` defines individual primitive operations.

**TensorIR Function Structure**

```mermaid
graph TB
    subgraph "IRModule Structure"
        IRMod["@tvm.script.ir_module<br/>class MyModule"]
        
        subgraph "Function Definition"
            PrimFunc["@T.prim_func<br/>def mm_relu"]
            FuncAttr["T.func_attr<br/>global_symbol, tir.noalias"]
            
            subgraph "Parameters"
                BufferA["A: T.Buffer((128, 128), 'float32')"]
                BufferB["B: T.Buffer((128, 128), 'float32')"]
                BufferC["C: T.Buffer((128, 128), 'float32')"]
            end
            
            subgraph "Memory Allocation"
                AllocBuffer["Y = T.alloc_buffer((128, 128), dtype='float32')"]
            end
            
            subgraph "Computation"
                LoopNest["for i, j, k in T.grid(128, 128, 128)"]
                Block["with T.block('Y')"]
                BlockAxes["vi, vj, vk = T.axis.remap('SSR', [i, j, k])"]
            end
        end
    end
    
    IRMod --> PrimFunc
    PrimFunc --> FuncAttr
    PrimFunc --> BufferA
    PrimFunc --> BufferB  
    PrimFunc --> BufferC
    PrimFunc --> AllocBuffer
    PrimFunc --> LoopNest
    LoopNest --> Block
    Block --> BlockAxes
```

*Sources: [chapter_tensor_program/case_study.md:97-119](), [chapter_tensor_program/case_study.md:127-151]()*

### Blocks and Axis Properties

TensorIR blocks are the fundamental computation units, containing axis declarations that describe iteration properties and dependencies.

| Axis Type | Property | Description | Code Example |
|-----------|----------|-------------|--------------|
| Spatial | `T.axis.spatial` | Independent computation points | `vi = T.axis.spatial(128, i)` |
| Reduce | `T.axis.reduce` | Reduction over specified dimension | `vk = T.axis.reduce(128, k)` |
| Remap | `T.axis.remap` | Shorthand for multiple axes | `vi, vj, vk = T.axis.remap("SSR", [i, j, k])` |

**Block Axis Properties and Dependencies**

```mermaid
graph LR
    subgraph "Block Y Computation"
        BlockY["T.block('Y')"]
        
        subgraph "Axis Declarations"
            SpatialI["vi = T.axis.spatial(128, i)<br/>Independent Row"]
            SpatialJ["vj = T.axis.spatial(128, j)<br/>Independent Column"] 
            ReduceK["vk = T.axis.reduce(128, k)<br/>Reduction Dimension"]
        end
        
        subgraph "Memory Access Pattern"
            ReadA["A[vi, vk]<br/>Row Access"]
            ReadB["B[vk, vj]<br/>Column Access"]
            WriteY["Y[vi, vj]<br/>Output Point"]
        end
        
        subgraph "Computation"
            Init["T.init(): Y[vi, vj] = 0"]
            Update["Y[vi, vj] += A[vi, vk] * B[vk, vj]"]
        end
    end
    
    BlockY --> SpatialI
    BlockY --> SpatialJ
    BlockY --> ReduceK
    
    SpatialI --> ReadA
    ReduceK --> ReadA
    ReduceK --> ReadB
    SpatialJ --> ReadB
    SpatialI --> WriteY
    SpatialJ --> WriteY
    
    ReadA --> Update
    ReadB --> Update
    Init --> Update
    Update --> WriteY
```

*Sources: [chapter_tensor_program/case_study.md:167-238](), [chapter_tensor_program/case_study.md:240-253]()*

## Transformation System

TensorIR provides a programmatic transformation system through the `tvm.tir.Schedule` API, enabling automated code optimization without manual rewriting.

### Schedule API Operations

The transformation system operates through schedule primitives that modify loop structure and computation ordering:

```mermaid
graph TB
    subgraph "Schedule Transformation Flow"
        OriginalModule["Original IRModule"]
        Schedule["sch = tvm.tir.Schedule(module)"]
        
        subgraph "Block and Loop Access"
            GetBlock["block_Y = sch.get_block('Y', func_name='mm_relu')"]
            GetLoops["i, j, k = sch.get_loops(block_Y)"]
        end
        
        subgraph "Transformation Primitives"
            Split["j0, j1 = sch.split(j, factors=[None, 4])"]
            Reorder["sch.reorder(j0, k, j1)"]
            ComputeAt["sch.reverse_compute_at(block_C, j0)"]
            Decompose["sch.decompose_reduction(block_Y, k)"]
        end
        
        subgraph "Result"
            TransformedModule["sch.mod<br/>Transformed IRModule"]
        end
    end
    
    OriginalModule --> Schedule
    Schedule --> GetBlock
    GetBlock --> GetLoops
    GetLoops --> Split
    Split --> Reorder
    Reorder --> ComputeAt
    ComputeAt --> Decompose
    Decompose --> TransformedModule
```

*Sources: [chapter_tensor_program/case_study.md:384-436]()*

### Transformation Examples

Key transformation primitives available in the Schedule API:

| Primitive | Function | Effect |
|-----------|----------|--------|
| `split` | `sch.split(loop, factors)` | Divides loop into multiple nested loops |
| `reorder` | `sch.reorder(loop1, loop2, ...)` | Changes loop execution order |
| `reverse_compute_at` | `sch.reverse_compute_at(block, loop)` | Moves computation into specified loop scope |
| `decompose_reduction` | `sch.decompose_reduction(block, axis)` | Separates initialization from reduction update |
| `parallel` | `sch.parallel(loop)` | Marks loop for parallel execution |
| `fuse` | `sch.fuse(loop1, loop2)` | Combines multiple loops into single loop |

*Sources: [chapter_tensor_program/case_study.md:398-436]()*

## Code Generation and Execution

TensorIR programs are compiled to executable code through the `tvm.build` system, which generates hardware-specific implementations.

**Build and Execution Pipeline**

```mermaid
graph TB
    subgraph "TensorIR to Executable"
        IRModule["IRModule<br/>TensorIR Program"]
        BuildTarget["tvm.build(module, target)"]
        
        subgraph "Target Specifications"
            LLVMTarget["target='llvm'<br/>CPU Native"]
            CUDATarget["target='cuda'<br/>NVIDIA GPU"]
            ROCmTarget["target='rocm'<br/>AMD GPU"]
        end
        
        subgraph "Runtime System"
            RuntimeLib["runtime.Module<br/>Compiled Functions"]
            NDArrays["tvm.nd.array<br/>Input/Output Tensors"]
            Execution["func_mm_relu(a_nd, b_nd, c_nd)"]
        end
        
        subgraph "Performance Analysis"
            TimeEvaluator["rt_lib.time_evaluator<br/>Benchmarking"]
            Results["Performance Metrics"]
        end
    end
    
    IRModule --> BuildTarget
    BuildTarget --> LLVMTarget
    BuildTarget --> CUDATarget
    BuildTarget --> ROCmTarget
    
    LLVMTarget --> RuntimeLib
    CUDATarget --> RuntimeLib
    ROCmTarget --> RuntimeLib
    
    RuntimeLib --> NDArrays
    NDArrays --> Execution
    Execution --> TimeEvaluator
    TimeEvaluator --> Results
```

*Sources: [chapter_tensor_program/case_study.md:474-515]()*

## Integration with MLC Pipeline

TensorIR serves as the optimization backend in the MLC compilation pipeline, receiving input from multiple sources and generating optimized code for various hardware targets.

**TensorIR Integration in MLC**

```mermaid
graph TB
    subgraph "Input Sources"
        TVMScriptInput["TVMScript Direct<br/>Manual Implementation"]
        TEGeneration["Tensor Expression<br/>te.create_prim_func"]
        RelaxLowering["Relax IR Lowering<br/>Graph to TensorIR"]
        ExternalFrameworks["Framework Integration<br/>PyTorch, TensorFlow"]
    end
    
    subgraph "TensorIR Processing"
        IRModuleContainer["IRModule<br/>Function Container"]
        ScheduleTransforms["tvm.tir.Schedule<br/>Optimization Transforms"]
        
        subgraph "Optimization Layers"
            ManualScheduling["Manual Scheduling<br/>Expert Knowledge"]
            AutoScheduling["MetaSchedule<br/>Automated Search"]
            GPUOptimization["GPU Acceleration<br/>Tensorization & Memory"]
        end
    end
    
    subgraph "Output Targets"
        CPUCodegen["LLVM Backend<br/>CPU Optimization"]
        GPUCodegen["CUDA/ROCm Backend<br/>GPU Optimization"]
        RuntimeExecution["Runtime.Module<br/>Executable Functions"]
    end
    
    TVMScriptInput --> IRModuleContainer
    TEGeneration --> IRModuleContainer
    RelaxLowering --> IRModuleContainer
    ExternalFrameworks --> RelaxLowering
    
    IRModuleContainer --> ScheduleTransforms
    ScheduleTransforms --> ManualScheduling
    ScheduleTransforms --> AutoScheduling
    ScheduleTransforms --> GPUOptimization
    
    ManualScheduling --> CPUCodegen
    AutoScheduling --> CPUCodegen
    GPUOptimization --> GPUCodegen
    
    CPUCodegen --> RuntimeExecution
    GPUCodegen --> RuntimeExecution
```

*Sources: [chapter_tensor_program/case_study.md:567-612](), [chapter_tensor_program/case_study.md:614-630]()*

## Creation Methods

TensorIR functions can be created through multiple approaches depending on the use case and abstraction level:

### TVMScript Direct Implementation
Direct writing of TensorIR using the TVMScript domain-specific language embedded in Python AST.

### Tensor Expression Generation
Higher-level tensor expression API that generates TensorIR through `te.create_prim_func()`.

### Transformation Results
TensorIR functions created as results of graph-level transformations and lowering from Relax IR.

*Sources: [chapter_tensor_program/case_study.md:567-612]()*

---

# Page: TensorIR Fundamentals

# TensorIR Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tensor_program/case_study.md](chapter_tensor_program/case_study.md)
- [img/primitive_tensor_func.png](img/primitive_tensor_func.png)
- [img/tensor_func_elements.png](img/tensor_func_elements.png)

</details>



## Purpose and Scope

This document explains TensorIR, the low-level tensor program representation that forms the core optimization engine of the MLC (Machine Learning Compiler) system. TensorIR provides a structured abstraction for representing loops, memory access patterns, and hardware acceleration choices in tensor computations.

TensorIR serves as the foundation for program transformations and hardware-specific optimizations in MLC. For information about high-level graph representations, see [IRModule and Relax](#3.2). For details on applying transformations to optimize programs, see [Program Transformations](#2.2).

## TensorIR Program Structure

TensorIR programs are organized as collections of primitive tensor functions within `IRModule` containers. Each function describes tensor computations using explicit loop structures, memory buffers, and computational blocks.

### Core TensorIR Program Architecture

```mermaid
graph TD
    IRModule[IRModule<br/>"@tvm.script.ir_module"]
    PrimFunc[T.prim_func<br/>"Primitive Functions"]
    
    subgraph "Function Components"
        Buffer[T.Buffer<br/>"Memory Buffers"]
        Grid[T.grid<br/>"Loop Iterations"] 
        Block[T.block<br/>"Computational Units"]
        AllocBuffer[T.alloc_buffer<br/>"Intermediate Storage"]
    end
    
    subgraph "Block Elements"
        BlockAxis[T.axis<br/>"Block Axes"]
        Spatial[T.axis.spatial<br/>"Spatial Dimensions"]
        Reduce[T.axis.reduce<br/>"Reduction Dimensions"]
        Init[T.init<br/>"Initialization"]
    end
    
    IRModule --> PrimFunc
    PrimFunc --> Buffer
    PrimFunc --> Grid
    PrimFunc --> Block
    PrimFunc --> AllocBuffer
    
    Block --> BlockAxis
    BlockAxis --> Spatial
    BlockAxis --> Reduce
    Block --> Init
```

**TensorIR Program Structure**

Sources: [chapter_tensor_program/case_study.md:98-119](), [chapter_tensor_program/case_study.md:292-301]()

### Function Parameters and Memory Management

TensorIR functions use typed buffer parameters that specify shape and data type information. This enables the compilation system to generate specialized code for specific tensor dimensions and data types.

| Component | Purpose | Example |
|-----------|---------|---------|
| `T.Buffer` | Typed memory buffers with shape/dtype | `A: T.Buffer((128, 128), "float32")` |
| `T.alloc_buffer` | Intermediate storage allocation | `Y = T.alloc_buffer((128, 128), dtype="float32")` |
| `T.grid` | Multi-dimensional loop iteration | `for i, j, k in T.grid(128, 128, 128)` |

Sources: [chapter_tensor_program/case_study.md:127-150]()

## Computational Blocks and Axes

The central abstraction in TensorIR is the computational block (`T.block`), which encapsulates the computation requirements and iteration properties for a specific operation.

### Block Axis Properties and Data Flow

```mermaid
graph LR
    subgraph "Input Buffers"
        BufferA[A<br/>"Input Matrix"]
        BufferB[B<br/>"Input Matrix"]
    end
    
    subgraph "Block Computation"
        BlockY["T.block('Y')<br/>Matrix Multiply"]
        
        subgraph "Block Axes"
            SpatialVi["vi = T.axis.spatial<br/>Row Index"]
            SpatialVj["vj = T.axis.spatial<br/>Column Index"] 
            ReduceVk["vk = T.axis.reduce<br/>Reduction Axis"]
        end
    end
    
    subgraph "Output Buffer"
        BufferY[Y<br/>"Output Matrix"]
    end
    
    BufferA --> BlockY
    BufferB --> BlockY
    SpatialVi --> BlockY
    SpatialVj --> BlockY
    ReduceVk --> BlockY
    BlockY --> BufferY
```

**Block Axis Properties and Computation Flow**

### Block Axis Types

Block axes define the iteration space and access patterns for tensor computations:

- **Spatial axes** (`T.axis.spatial`): Correspond to independent output locations that can be computed in parallel
- **Reduce axes** (`T.axis.reduce`): Represent reduction dimensions where values are accumulated across the iteration space

Sources: [chapter_tensor_program/case_study.md:210-220](), [chapter_tensor_program/case_study.md:188-209]()

### Block Axis Declaration Syntax

The block axis declaration follows this pattern:
```
[block_axis] = T.axis.[axis_type]([axis_range], [mapped_value])
```

For convenience, `T.axis.remap` provides a shorthand syntax:
- `vi, vj, vk = T.axis.remap("SSR", [i, j, k])` where "SSR" indicates "spatial", "spatial", "reduce"

Sources: [chapter_tensor_program/case_study.md:242-254]()

## Program Transformations Using Schedule

TensorIR programs can be transformed using the `tvm.tir.Schedule` API, which provides primitives for modifying loop structures, memory access patterns, and computation ordering.

### Schedule Transformation Workflow

```mermaid
graph TD
    OriginalModule[MyModule<br/>"Original IRModule"]
    Schedule[tvm.tir.Schedule<br/>"Transformation API"]
    
    subgraph "Transformation Operations"
        GetBlock[sch.get_block<br/>"Block Reference"]
        GetLoops[sch.get_loops<br/>"Loop References"]
        Split[sch.split<br/>"Loop Splitting"]
        Reorder[sch.reorder<br/>"Loop Reordering"]
        ReverseComputeAt[sch.reverse_compute_at<br/>"Block Movement"]
    end
    
    TransformedModule[sch.mod<br/>"Transformed IRModule"]
    
    OriginalModule --> Schedule
    Schedule --> GetBlock
    Schedule --> GetLoops
    GetBlock --> Split
    GetLoops --> Split
    Split --> Reorder
    Reorder --> ReverseComputeAt
    ReverseComputeAt --> TransformedModule
```

**Schedule-based Program Transformation Flow**

### Key Transformation Primitives

| Primitive | Purpose | Example Usage |
|-----------|---------|---------------|
| `get_block` | Obtain reference to computational block | `block_Y = sch.get_block("Y", func_name="mm_relu")` |
| `get_loops` | Get loop iterator references | `i, j, k = sch.get_loops(block_Y)` |
| `split` | Split loop into multiple nested loops | `j0, j1 = sch.split(j, factors=[None, 4])` |
| `reorder` | Change loop nesting order | `sch.reorder(j0, k, j1)` |
| `reverse_compute_at` | Move block computation location | `sch.reverse_compute_at(block_C, j0)` |

Sources: [chapter_tensor_program/case_study.md:384-426]()

## Code Generation and Execution

TensorIR programs are compiled into executable functions through the `tvm.build` process, which targets specific hardware platforms.

### Build and Execution Pipeline

```mermaid
graph LR
    subgraph "Input"
        IRModule[IRModule<br/>"TensorIR Program"]
        Target[target="llvm"<br/>"Hardware Target"]
    end
    
    subgraph "Compilation"
        Build[tvm.build<br/>"Code Generation"]
        RuntimeModule[runtime.Module<br/>"Executable Functions"]
    end
    
    subgraph "Execution"
        NDArray[tvm.nd.array<br/>"Input/Output Arrays"]
        Function[func_mm_relu<br/>"Compiled Function"]
        Results[Results<br/>"Computation Output"]
    end
    
    IRModule --> Build
    Target --> Build
    Build --> RuntimeModule
    RuntimeModule --> Function
    NDArray --> Function
    Function --> Results
```

**TensorIR Build and Execution Flow**

### Compilation Process

The compilation process transforms TensorIR programs into executable code:

1. **Build**: `tvm.build(MyModule, target="llvm")` compiles the IRModule for the specified target platform
2. **Array Creation**: `tvm.nd.array()` creates TVM-compatible arrays for inputs and outputs  
3. **Function Execution**: The compiled function accepts TVM arrays and performs the computation

Sources: [chapter_tensor_program/case_study.md:474-506]()

## TensorIR Creation Methods

### TVMScript Direct Authoring

TensorIR programs can be written directly using TVMScript, which provides a Python-embedded domain-specific language for tensor program specification.

Sources: [chapter_tensor_program/case_study.md:571-576]()

### Tensor Expression (TE) Generation  

The `tvm.te` API provides a higher-level abstraction for generating TensorIR code programmatically:

- `te.placeholder`: Define input tensors
- `te.compute`: Specify computation with lambda expressions  
- `te.create_prim_func`: Generate TensorIR function from tensor expressions

Sources: [chapter_tensor_program/case_study.md:577-607]()

## Summary

TensorIR provides the foundational abstraction for low-level tensor program optimization in MLC. Key concepts include:

- **IRModule containers** that hold collections of primitive tensor functions
- **Computational blocks** with typed axes that specify iteration properties
- **Schedule transformations** that enable programmatic code variant generation
- **Build and execution** pipeline for compiling to target hardware platforms

TensorIR enables both manual optimization through expert knowledge and automated optimization through systematic transformations, forming the basis for MLC's multi-layered compilation approach.

Sources: [chapter_tensor_program/case_study.md:631-639]()

---

# Page: Program Transformations

# Program Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tensor_program/tensorir_exercises.md](chapter_tensor_program/tensorir_exercises.md)
- [img/tensor_func_seq_transform.png](img/tensor_func_seq_transform.png)
- [img/tensor_func_transformation.png](img/tensor_func_transformation.png)

</details>



## Purpose and Scope

This document covers TensorIR program transformations using the `tvm.tir.Schedule` API, which enables systematic optimization of tensor programs through loop transformations, memory access patterns, and execution strategies. Program transformations form the core of TensorIR's optimization capabilities, allowing developers to systematically transform initial tensor programs into high-performance implementations.

For foundational TensorIR concepts including primitive functions and blocks, see [TensorIR Fundamentals](#2.1). For practical examples and detailed case studies of transformation workflows, see [Case Studies and Examples](#2.2).

## Schedule API Architecture

The TensorIR transformation system centers on the `tvm.tir.Schedule` class, which provides a programmatic interface for applying optimizations to tensor programs. The schedule operates on IRModules containing primitive functions and manipulates their loop structure, memory access patterns, and execution semantics.

### Schedule API Core Components

```mermaid
graph TD
    IRModule["IRModule<br/>Container for functions"] --> Schedule["tvm.tir.Schedule<br/>Transformation Controller"]
    
    Schedule --> BlockAPI["Block Operations<br/>get_block, get_loops"]
    Schedule --> LoopPrims["Loop Primitives<br/>split, fuse, reorder"]
    Schedule --> ExecPrims["Execution Primitives<br/>parallel, vectorize, unroll"]
    Schedule --> MemPrims["Memory Primitives<br/>compute_at, cache_read"]
    Schedule --> AdvPrims["Advanced Primitives<br/>decompose_reduction, tensorize"]
    
    BlockAPI --> Blocks["T.block structures<br/>Computation units"]
    LoopPrims --> Loops["T.grid, T.serial loops<br/>Iteration spaces"]
    ExecPrims --> Threading["Execution strategies<br/>CPU/GPU optimization"]
    MemPrims --> Memory["Buffer management<br/>T.alloc_buffer"]
    AdvPrims --> Patterns["Complex transformations<br/>Reduction decomposition"]
```

Sources: [chapter_tensor_program/tensorir_exercises.md:177-184]()

The Schedule API provides a systematic approach to program transformation through method chaining and iterative refinement. Each transformation primitive modifies the program structure while maintaining semantic equivalence.

## Basic Transformation Primitives

### Loop Structure Transformations

The fundamental transformations operate on loop iterators and their organization patterns:

| Primitive | Purpose | Usage Pattern |
|-----------|---------|---------------|
| `split` | Divide loop into inner/outer loops | `sch.split(loop, factors=[outer, inner])` |
| `fuse` | Combine multiple loops into single loop | `sch.fuse(loop1, loop2)` |
| `reorder` | Change loop nesting order | `sch.reorder(loop1, loop2, loop3)` |
| `tile` | Create 2D tiling pattern | `sch.tile(loop_i, loop_j, factors=[ti, tj])` |

### Execution Strategy Primitives

Execution primitives modify how loops execute on target hardware:

```mermaid
graph LR
    Loop["for i in range(N)"] --> ParallelChoice{"Execution Strategy"}
    
    ParallelChoice --> Serial["T.serial(N)<br/>Sequential execution"]
    ParallelChoice --> Parallel["T.parallel(N)<br/>Multi-core execution"] 
    ParallelChoice --> Vectorize["T.vectorized(N)<br/>SIMD execution"]
    ParallelChoice --> Unroll["T.unroll(N)<br/>Loop unrolling"]
    
    Serial --> CPUSeq["CPU Sequential<br/>Default behavior"]
    Parallel --> CPUPar["CPU Parallel<br/>OpenMP threads"]
    Vectorize --> SIMDOpt["SIMD Optimization<br/>Vector instructions"]
    Unroll --> StaticOpt["Static Optimization<br/>Reduced loop overhead"]
```

Sources: [chapter_tensor_program/tensorir_exercises.md:160-184]()

### Transformation Workflow Pattern

Program transformations follow a systematic workflow pattern:

1. **Block Identification**: `sch.get_block("block_name", func_name="function_name")`
2. **Loop Extraction**: `sch.get_loops(block)` to obtain loop iterators
3. **Structure Modification**: Apply loop transformations (`split`, `reorder`, etc.)
4. **Execution Strategy**: Apply execution primitives (`parallel`, `vectorize`, etc.)
5. **Validation**: Verify transformed program maintains correctness

## Advanced Transformation Patterns

### Memory Access Optimization

Advanced transformations focus on optimizing memory access patterns and computational locality:

```mermaid
graph TD
    OriginalComp["Original Computation<br/>Simple nested loops"] --> MemOpt{"Memory Optimization"}
    
    MemOpt --> ComputeAt["compute_at<br/>Move computation closer"]
    MemOpt --> CacheRead["cache_read<br/>Create local buffer"]
    MemOpt --> CacheWrite["cache_write<br/>Stage output buffer"]
    
    ComputeAt --> Locality["Improved Locality<br/>Reduced memory traffic"]
    CacheRead --> TempBuffer["Temporary Buffers<br/>T.alloc_buffer"]
    CacheWrite --> Pipeline["Computation Pipeline<br/>Overlapped execution"]
    
    Locality --> Performance["Performance Gain<br/>Cache efficiency"]
    TempBuffer --> Performance
    Pipeline --> Performance
```

Sources: [chapter_tensor_program/tensorir_exercises.md:277-278]()

### Reduction Decomposition

The `decompose_reduction` primitive transforms reduction operations by separating initialization from update computations:

- **Original**: Single block performs initialization and reduction
- **Decomposed**: Separate `init` block for initialization, `update` block for accumulation
- **Benefit**: Enables independent optimization of initialization and computation phases

## Transformation Case Study: Matrix Multiplication

The transformation of batch matrix multiplication (`bmm_relu`) demonstrates the complete transformation pipeline:

### Initial Program Structure
- Nested loops: batch (`n`), output rows (`i`), output columns (`j`), reduction (`k`)
- Single computation block performing matrix multiplication and ReLU activation

### Target Optimization Strategy
1. **Loop Tiling**: Split `j` loop for vectorization: `j -> j_outer, j_inner`
2. **Reduction Tiling**: Split `k` loop for cache optimization: `k -> k_outer, k_inner`
3. **Computation Staging**: Separate matrix multiplication from activation using `decompose_reduction`
4. **Execution Strategies**: Apply `parallel` to batch dimension, `vectorize` to innermost dimension, `unroll` to reduction inner loop

### Transformation Sequence

```mermaid
flowchart TD
    Original["Original bmm_relu<br/>4 nested loops"] --> GetBlocks["sch.get_block('Y')<br/>Extract computation blocks"]
    
    GetBlocks --> GetLoops["b, i, j, k = sch.get_loops(Y)<br/>Extract loop iterators"]
    
    GetLoops --> SplitTile["Split Operations<br/>j0, j1 = sch.split(j, factors=[16, 8])<br/>k0, k1 = sch.split(k, factors=[32, 4])"]
    
    SplitTile --> Reorder["sch.reorder(b, i, j0, k0, k1, j1)<br/>Optimize loop nesting"]
    
    Reorder --> Decompose["Y_init = sch.decompose_reduction(Y, k0)<br/>Separate init from update"]
    
    Decompose --> ExecStrategy["Execution Strategy<br/>sch.parallel(b)<br/>sch.vectorize(j1)<br/>sch.unroll(k1)"]
    
    ExecStrategy --> Optimized["Optimized Program<br/>Vectorized, parallel execution"]
```

Sources: [chapter_tensor_program/tensorir_exercises.md:258-297]()

This transformation pattern demonstrates how systematic application of primitives transforms a simple nested loop into an optimized implementation targeting specific hardware characteristics.

## Schedule Primitive Reference

### Core Loop Operations
- **`split(loop, factors)`**: Divides loop into multiple nested loops with specified iteration counts
- **`fuse(*loops)`**: Combines consecutive loops into single iterator
- **`reorder(*loops)`**: Reorganizes loop nesting order for cache optimization
- **`tile(loop_i, loop_j, factors)`**: Creates 2D tiling pattern for spatial locality

### Memory and Computation Staging
- **`compute_at(block, loop)`**: Moves computation to specified loop level
- **`reverse_compute_at(block, loop)`**: Moves computation backwards in loop hierarchy  
- **`cache_read(block, read_buffer_index)`**: Creates cached read buffer
- **`cache_write(block, write_buffer_index)`**: Creates staged write buffer

### Advanced Transformations
- **`decompose_reduction(block, loop)`**: Separates reduction initialization from accumulation
- **`tensorize(block, tensor_intrin)`**: Maps computation to tensor intrinsics
- **`bind(loop, thread_axis)`**: Binds loop to GPU thread hierarchy

Sources: [chapter_tensor_program/tensorir_exercises.md:275-288]()

The systematic application of these primitives enables transformation of initial tensor programs into highly optimized implementations that exploit target hardware characteristics while maintaining program correctness through TensorIR's semantic preservation guarantees.

---

# Page: Case Studies and Examples

# Case Studies and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_tensor_program/case_study.md](chapter_tensor_program/case_study.md)
- [img/tensor_func_abstractions.png](img/tensor_func_abstractions.png)
- [img/tensor_func_iteration.png](img/tensor_func_iteration.png)

</details>



This page provides detailed case studies demonstrating TensorIR in practice, showing how theoretical concepts from TensorIR fundamentals translate into concrete implementations. The examples illustrate the complete workflow from program specification through optimization transformations to execution. For foundational TensorIR concepts, see [TensorIR Fundamentals](#2.1). For details on transformation primitives, see [Program Transformations](#2.2).

## Matrix Multiplication with ReLU Activation

The primary case study demonstrates implementing a fused matrix multiplication followed by ReLU activation using TensorIR. This represents a common pattern in neural networks where primitive operations are combined for efficiency.

### Problem Specification

The operation computes two sequential steps for 128x128 matrices:
- $Y_{i,j} = \sum_k A_{i,k} \times B_{k,j}$ (matrix multiplication)  
- $C_{i,j} = \mathbb{max}(Y_{i,j}, 0)$ (ReLU activation)

### TensorIR Implementation Structure

```mermaid
graph TB
    subgraph "IRModule Container"
        MM["@tvm.script.ir_module<br/>MyModule"]
        
        subgraph "Function Definition"
            PF["@T.prim_func<br/>mm_relu"]
            
            subgraph "Buffer Declarations"
                BA["A: T.Buffer((128, 128), 'float32')"]
                BB["B: T.Buffer((128, 128), 'float32')"] 
                BC["C: T.Buffer((128, 128), 'float32')"]
                BY["Y = T.alloc_buffer((128, 128), dtype='float32')"]
            end
            
            subgraph "Computation Blocks"
                BLK1["T.block('Y')<br/>Matrix Multiplication"]
                BLK2["T.block('C')<br/>ReLU Activation"]
                
                subgraph "Block Y Details"
                    GRID1["T.grid(128, 128, 128)"]
                    AXES1["vi = T.axis.spatial(128, i)<br/>vj = T.axis.spatial(128, j)<br/>vk = T.axis.reduce(128, k)"]
                    INIT1["T.init(): Y[vi, vj] = T.float32(0)"]
                    COMP1["Y[vi, vj] = Y[vi, vj] + A[vi, vk] * B[vk, vj]"]
                end
            end
        end
    end
    
    MM --> PF
    PF --> BA
    PF --> BB  
    PF --> BC
    PF --> BY
    PF --> BLK1
    PF --> BLK2
    BLK1 --> GRID1
    BLK1 --> AXES1
    BLK1 --> INIT1
    BLK1 --> COMP1
```

**Sources:** [chapter_tensor_program/case_study.md:97-119]()

### Block Axis Properties and Iteration Space

The TensorIR block system uses axis properties to specify iteration behavior:

| Axis Type | Purpose | Example | Range |
|-----------|---------|---------|-------|
| `T.axis.spatial` | Independent spatial dimensions | `vi`, `vj` | Can be parallelized |
| `T.axis.reduce` | Reduction dimensions | `vk` | Requires sequential accumulation |

```mermaid
graph LR
    subgraph "Block Y Iteration Space"
        subgraph "Spatial Axes"
            VI["vi: spatial(128, i)"]  
            VJ["vj: spatial(128, j)"]
        end
        
        subgraph "Reduce Axis"
            VK["vk: reduce(128, k)"]
        end
        
        subgraph "Memory Access Pattern"
            READ_A["Read: A[vi, vk]"]
            READ_B["Read: B[vk, vj]"] 
            WRITE_Y["Write: Y[vi, vj]"]
        end
    end
    
    VI --> READ_A
    VJ --> READ_B
    VK --> READ_A
    VK --> READ_B
    VI --> WRITE_Y
    VJ --> WRITE_Y
```

**Sources:** [chapter_tensor_program/case_study.md:188-219]()

## Schedule Transformation Workflow

TensorIR enables systematic program transformation through the `tvm.tir.Schedule` interface. The following shows a complete transformation sequence.

### Loop Splitting and Reordering

```mermaid
graph TD
    subgraph "Original Program"
        ORIG["for i, j, k in T.grid(128, 128, 128):<br/>  with T.block('Y'):<br/>    Y[i,j] += A[i,k] * B[k,j]"]
    end
    
    subgraph "Schedule Operations"
        SCH["sch = tvm.tir.Schedule(MyModule)"]
        GETBLOCK["block_Y = sch.get_block('Y', func_name='mm_relu')"]
        GETLOOPS["i, j, k = sch.get_loops(block_Y)"]
        
        subgraph "Transformations"
            SPLIT["sch.split(j, factors=[None, 4])<br/>→ j0, j1 = sch.split(j, factors=[None, 4])"]
            REORDER["sch.reorder(j0, k, j1)"]
            COMPUTE_AT["sch.reverse_compute_at(block_C, j0)"]
        end
    end
    
    subgraph "Transformed Program"
        TRANS["for i in range(128):<br/>  for j0 in range(32):<br/>    for k in range(128):<br/>      for j1 in range(4):<br/>        j = j0 * 4 + j1<br/>        Y[i,j] += A[i,k] * B[k,j]"]
    end
    
    ORIG --> SCH
    SCH --> GETBLOCK
    GETBLOCK --> GETLOOPS
    GETLOOPS --> SPLIT
    SPLIT --> REORDER
    REORDER --> COMPUTE_AT
    COMPUTE_AT --> TRANS
```

**Sources:** [chapter_tensor_program/case_study.md:384-427]()

### Memory Access Pattern Optimization

The transformation improves cache locality by changing memory access patterns:

```mermaid
graph LR
    subgraph "Original Access Pattern"
        ORIG_B["B[k, j] access<br/>Random memory pattern"]
    end
    
    subgraph "Optimized Access Pattern"  
        OPT_B["B[k, j0*4+j1] access<br/>j1 iteration: continuous access<br/>Better cache utilization"]
    end
    
    subgraph "Cache Behavior"
        CACHE["CPU Cache Line<br/>Fetches adjacent elements<br/>j1 loop accesses consecutive B elements"]
    end
    
    ORIG_B --> OPT_B
    OPT_B --> CACHE
```

**Sources:** [chapter_tensor_program/case_study.md:535-542]()

## Build and Execution Pipeline

The complete workflow from TensorIR specification to executable code follows a systematic build process:

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        IR["IRModule<br/>(TensorIR Specification)"]
        BUILD["tvm.build(MyModule, target='llvm')"]
        RTLIB["runtime.Module<br/>(Compiled Functions)"]
        
        subgraph "Runtime Preparation"
            ARRAYS["tvm.nd.array()<br/>Input/Output Tensors"]
            FUNC["rt_lib['mm_relu']<br/>Executable Function"]
        end
        
        subgraph "Execution"
            CALL["func_mm_relu(a_nd, b_nd, c_nd)"]
            RESULT["Computed Results"]
        end
    end
    
    IR --> BUILD
    BUILD --> RTLIB
    RTLIB --> ARRAYS
    RTLIB --> FUNC
    ARRAYS --> CALL
    FUNC --> CALL
    CALL --> RESULT
```

**Sources:** [chapter_tensor_program/case_study.md:474-506]()

### Performance Measurement

TensorIR provides built-in benchmarking through `time_evaluator`:

| Component | Function Call | Purpose |
|-----------|---------------|---------|
| Timer Creation | `rt_lib.time_evaluator("mm_relu", tvm.cpu())` | Creates benchmarking function |
| Execution | `f_timer_before(a_nd, b_nd, c_nd).mean` | Measures average execution time |
| Comparison | Compare original vs transformed | Quantify optimization impact |

**Sources:** [chapter_tensor_program/case_study.md:510-515]()

## Alternative Program Generation Methods

Beyond direct TVMScript authoring, TensorIR programs can be generated programmatically:

### Tensor Expression (TE) API

```mermaid
graph TD
    subgraph "High-Level TE Specification"
        PLACEHOLDER["te.placeholder((128, 128), 'float32', name='A')<br/>te.placeholder((128, 128), 'float32', name='B')"]
        REDUCE_AXIS["k = te.reduce_axis((0, 128), 'k')"]
        COMPUTE["Y = te.compute((128, 128),<br/>  lambda i, j: te.sum(A[i, k] * B[k, j], axis=k))"]
        RELU["C = te.compute((128, 128),<br/>  lambda i, j: te.max(Y[i, j], 0))"]
    end
    
    subgraph "TensorIR Generation"
        CREATE_FUNC["te.create_prim_func([A, B, C])"]
        IRMODULE["tvm.IRModule({'mm_relu': te_func})"]
    end
    
    PLACEHOLDER --> COMPUTE
    REDUCE_AXIS --> COMPUTE
    COMPUTE --> RELU
    RELU --> CREATE_FUNC
    CREATE_FUNC --> IRMODULE
```

**Sources:** [chapter_tensor_program/case_study.md:583-604]()

## Parameterized Transformation Study

The case study demonstrates systematic exploration of optimization parameters:

```mermaid
graph LR
    subgraph "Transform Function"
        PARAM["def transform(mod, jfactor)"]
        SCHEDULE["sch = tvm.tir.Schedule(mod)"]
        SPLIT_PARAM["sch.split(j, factors=[None, jfactor])"]
        APPLY_TRANSFORMS["Apply reorder, reverse_compute_at"]
        RETURN["return sch.mod"]
    end
    
    subgraph "Evaluation Loop"
        FACTORS["jfactor ∈ {2, 4, 8, 16, ...}"]
        BUILD_TEST["rt_lib = tvm.build(transformed_mod, 'llvm')"]
        BENCHMARK["time_evaluator measurement"]
        COMPARE["Performance comparison"]
    end
    
    PARAM --> SCHEDULE
    SCHEDULE --> SPLIT_PARAM
    SPLIT_PARAM --> APPLY_TRANSFORMS
    APPLY_TRANSFORMS --> RETURN
    RETURN --> FACTORS
    FACTORS --> BUILD_TEST
    BUILD_TEST --> BENCHMARK
    BENCHMARK --> COMPARE
```

**Sources:** [chapter_tensor_program/case_study.md:547-565]()

This systematic approach enables exploration of the optimization space to find optimal configurations for specific hardware targets and problem sizes.

---

# Page: End-to-End Compilation

# End-to-End Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_end_to_end/index.md](chapter_end_to_end/index.md)

</details>



## Purpose and Scope

This document explains MLC's end-to-end compilation system, which transforms machine learning models from high-level frameworks into optimized executable code. The system bridges computational graph abstractions with low-level tensor optimizations through a unified intermediate representation called IRModule.

For detailed tensor-level optimizations, see [TensorIR System](#2). For framework-specific model import processes, see [Framework Integration](#5). For graph-level optimization techniques, see [Graph Optimization](#4.3).

## System Architecture Overview

The end-to-end compilation system consists of multiple abstraction layers that work together to transform models from high-level descriptions to optimized implementations:

```mermaid
graph TB
    subgraph "Input Layer"
        PyTorchModel["PyTorch nn.Module"]
        ModelWeights["Pre-trained Parameters"]
    end
    
    subgraph "IRModule Container"
        IRModuleBox["IRModule"]
        subgraph "Function Types"
            RelaxFunc["R.function (Relax)"]
            TensorIRFunc["T.prim_func (TensorIR)"]
        end
        subgraph "Runtime Integration"
            ExternCalls["External Library Calls"]
            RegisteredFuncs["Registered Runtime Functions"]
        end
    end
    
    subgraph "Compilation Pipeline"
        RelaxBuild["relax.build()"]
        Executable["Compiled Executable"]
        VirtualMachine["relax.VirtualMachine"]
    end
    
    subgraph "Execution Environment"
        CPUTarget["CPU (LLVM)"]
        GPUTarget["GPU (CUDA/ROCm)"]
    end
    
    PyTorchModel --> IRModuleBox
    ModelWeights --> IRModuleBox
    RelaxFunc --> TensorIRFunc
    RelaxFunc --> ExternCalls
    ExternCalls --> RegisteredFuncs
    
    IRModuleBox --> RelaxBuild
    RelaxBuild --> Executable
    Executable --> VirtualMachine
    VirtualMachine --> CPUTarget
    VirtualMachine --> GPUTarget
```

**Sources:** [chapter_end_to_end/index.md:166-218](), [chapter_end_to_end/index.md:370-415]()

## IRModule Structure

The `IRModule` serves as the central container for all functions in the compilation system. It supports two primary function types that work together to represent complete model execution:

| Function Type | Purpose | Calling Convention | Example Usage |
|---------------|---------|-------------------|---------------|
| `R.function` (Relax) | High-level computational graph | Pure functional | Model orchestration |
| `T.prim_func` (TensorIR) | Low-level tensor operations | Destination passing | Optimized kernels |

### Relax Functions

Relax functions represent the computational graph structure of neural networks using pure functional semantics. They orchestrate the execution flow through `call_dps_packed` operations:

```mermaid
graph LR
    subgraph "Relax Function Structure"
        MainFunc["main()"]
        DataflowBlock["R.dataflow()"]
        subgraph "Operations"
            CallDPS1["R.call_dps_packed('linear0')"]
            CallDPS2["R.call_dps_packed('relu0')"]  
            CallDPS3["R.call_dps_packed('linear0')"]
        end
        OutputStmt["R.output()"]
    end
    
    MainFunc --> DataflowBlock
    DataflowBlock --> CallDPS1
    CallDPS1 --> CallDPS2
    CallDPS2 --> CallDPS3
    CallDPS3 --> OutputStmt
```

**Sources:** [chapter_end_to_end/index.md:205-217](), [chapter_end_to_end/index.md:322-358]()

### TensorIR Primitive Functions

TensorIR functions implement the low-level computational kernels using destination-passing style, where output buffers are explicitly allocated and passed as parameters:

```mermaid
graph TD
    subgraph "TensorIR Function Structure"
        PrimFunc["T.prim_func"]
        subgraph "Buffer Management"
            MatchBuffer["T.match_buffer()"]
            AllocBuffer["T.alloc_buffer()"]
        end
        subgraph "Computation"
            GridLoop["T.grid()"]
            Block["T.block()"]
            AxisRemap["T.axis.remap()"]
        end
    end
    
    PrimFunc --> MatchBuffer
    PrimFunc --> AllocBuffer
    MatchBuffer --> GridLoop
    AllocBuffer --> GridLoop
    GridLoop --> Block
    Block --> AxisRemap
```

**Sources:** [chapter_end_to_end/index.md:173-204](), [chapter_end_to_end/index.md:506-525]()

## Compilation Pipeline Flow

The compilation process transforms models through multiple stages, each operating at different abstraction levels:

### Build Process

```mermaid
flowchart LR
    subgraph "Source Representations"
        IRModuleInput["IRModule with R.function + T.prim_func"]
        Parameters["Model Parameters (NDArray)"]
    end
    
    subgraph "Compilation Stages"
        RelaxBuild["relax.build(module, target)"]
        TargetCompilation["Target-specific Compilation"]
        CodeGeneration["Code Generation"]
    end
    
    subgraph "Runtime Execution"
        ExecutableOutput["Compiled Executable"]
        VMCreation["relax.VirtualMachine(executable, device)"]
        FunctionExecution["vm['main'](inputs)"]
    end
    
    IRModuleInput --> RelaxBuild
    Parameters --> VMCreation
    RelaxBuild --> TargetCompilation
    TargetCompilation --> CodeGeneration
    CodeGeneration --> ExecutableOutput
    ExecutableOutput --> VMCreation
    VMCreation --> FunctionExecution
```

**Sources:** [chapter_end_to_end/index.md:378-415](), [chapter_end_to_end/index.md:484-496]()

### Key Build Components

The build process involves several critical components:

- **`relax.build()`**: Main compilation entry point that transforms IRModule to executable
- **Target specification**: Determines hardware backend (LLVM for CPU, CUDA for GPU)
- **`relax.VirtualMachine`**: Runtime executor for compiled functions
- **Device context**: Specifies execution device (`tvm.cpu()`, `tvm.gpu()`)

**Sources:** [chapter_end_to_end/index.md:381-389]()

## Key Abstractions

### Call DPS Packed Construct

The `R.call_dps_packed` construct bridges high-level computational graphs with low-level primitive functions by encapsulating the destination-passing calling convention:

```python
# Conceptual equivalent
def call_dps_packed_equivalent(prim_func, inputs, output_shape, dtype):
    output_buffer = allocate_buffer(output_shape, dtype)
    prim_func(*inputs, output_buffer)  # Destination-passing style
    return output_buffer
```

This abstraction enables:
- **Pure functional semantics** in computational graphs
- **Flexible backend selection** (TensorIR vs external libraries)
- **Memory management abstraction** for higher-level optimizations

**Sources:** [chapter_end_to_end/index.md:238-266](), [chapter_end_to_end/index.md:294-321]()

### Dataflow Blocks

`R.dataflow()` blocks delineate computational graph regions where all operations must be side-effect free, enabling graph-level optimizations:

```python
with R.dataflow():
    # All operations here are pure and can be reordered
    lv0 = R.call_dps_packed("linear0", (x, w0, b0), output_spec)
    lv1 = R.call_dps_packed("relu0", (lv0,), output_spec)
    R.output(lv1)
```

**Sources:** [chapter_end_to_end/index.md:322-358]()

## External Library Integration

The system supports seamless integration with external libraries through runtime function registration:

### Registration Mechanism

```mermaid
graph TD
    subgraph "Registration Process"
        RegisterFunc["@tvm.register_func('env.linear')"]
        RuntimeFunc["Python/C++ Implementation"]
        DLPackConversion["DLPack Memory Sharing"]
    end
    
    subgraph "Execution Flow"
        RelaxCall["R.call_dps_packed('env.linear')"]
        RuntimeDispatch["Runtime Function Dispatch"]
        ExternalExec["External Library Execution"]
    end
    
    RegisterFunc --> RuntimeFunc
    RuntimeFunc --> DLPackConversion
    RelaxCall --> RuntimeDispatch
    RuntimeDispatch --> ExternalExec
    DLPackConversion --> ExternalExec
```

### Integration Patterns

The system supports multiple integration approaches:

| Pattern | Description | Use Case |
|---------|-------------|----------|
| **Pure TensorIR** | All operations implemented as `T.prim_func` | Custom optimization requirements |
| **Pure External** | All operations dispatch to libraries | Leveraging existing optimized libraries |
| **Mixed** | Combination of TensorIR and external calls | Selective optimization |

**Sources:** [chapter_end_to_end/index.md:422-496](), [chapter_end_to_end/index.md:498-556]()

### Runtime Function Registration

External functions are registered using the `@tvm.register_func` decorator:

```python
@tvm.register_func("env.linear", override=True)
def torch_linear(x: tvm.nd.NDArray, w: tvm.nd.NDArray, 
                b: tvm.nd.NDArray, out: tvm.nd.NDArray):
    # DLPack zero-copy conversion
    x_torch = torch.from_dlpack(x)
    # Implementation using external library
```

**Sources:** [chapter_end_to_end/index.md:454-472]()

## Parameter Management

The compilation system provides flexible parameter management through binding transformations:

### Parameter Binding Process

```mermaid
graph LR
    subgraph "Parameter Binding"
        OriginalModule["Original IRModule"]
        ParamDict["Parameter Dictionary"]
        BindTransform["relax.transform.BindParams()"]
        BoundModule["Module with Bound Parameters"]
    end
    
    subgraph "Execution Simplification"
        OriginalCall["vm['main'](data, w0, b0, w1, b1)"]
        SimplifiedCall["vm['main'](data)"]
    end
    
    OriginalModule --> BindTransform
    ParamDict --> BindTransform
    BindTransform --> BoundModule
    BoundModule --> SimplifiedCall
```

The `relax.transform.BindParams` transformation embeds parameters as constants within the IRModule, reducing runtime parameter passing overhead.

**Sources:** [chapter_end_to_end/index.md:558-577]()

## Summary

The end-to-end compilation system provides a unified framework for transforming machine learning models through multiple abstraction levels. The IRModule serves as the central container, supporting both high-level Relax functions for computational graph representation and low-level TensorIR functions for optimized kernel implementation. This multi-layered approach enables flexible optimization strategies while maintaining clean abstractions for different compilation stages.

**Sources:** [chapter_end_to_end/index.md:596-602]()

---

# Page: Compilation Flow

# Compilation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_end_to_end/e2e-assignment.md](chapter_end_to_end/e2e-assignment.md)
- [chapter_end_to_end/index.md](chapter_end_to_end/index.md)
- [img/integration_block_builder.png](img/integration_block_builder.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the step-by-step compilation process in MLC, detailing how models are transformed from high-level representations through multiple intermediate representations (IRs) to optimized executable code. The compilation flow encompasses the journey from input models to the final runtime execution, including the key transformation stages and build processes.

For information about the TensorIR system that handles low-level optimizations, see [TensorIR System](#2). For details about specific optimization strategies, see [Optimization Systems](#4). For framework integration patterns, see [Framework Integration](#5).

## Compilation Pipeline Overview

The MLC compilation process transforms models through a multi-stage pipeline where each stage operates on different levels of abstraction. The core flow moves from high-level computational graphs to low-level optimized implementations.

### End-to-End Compilation Flow

```mermaid
flowchart TD
    subgraph "Input Stage"
        PyTorchModel["PyTorch Model<br/>nn.Module"]
        Parameters["Model Parameters<br/>Pre-trained Weights"]
    end
    
    subgraph "IR Construction"
        FXTrace["FX Symbolic Trace<br/>Graph Extraction"]
        BlockBuilder["relax.BlockBuilder<br/>IR Construction"]
        IRModuleConstruct["IRModule Construction<br/>Function Container"]
    end
    
    subgraph "High-Level IR"
        RelaxFunction["R.function<br/>Computational Graph"]
        DataflowBlocks["R.dataflow()<br/>Side-Effect Free Regions"]
        CallDPS["R.call_dps_packed<br/>Primitive Function Calls"]
    end
    
    subgraph "Low-Level IR"  
        TensorIRFunc["T.prim_func<br/>Primitive Tensor Functions"]
        ScheduleOpt["tvm.tir.Schedule<br/>Transformations"]
        HWSpecific["Hardware-Specific<br/>Optimizations"]
    end
    
    subgraph "Execution"
        BuildProcess["relax.build()<br/>Compilation"]
        VirtualMachine["relax.VirtualMachine<br/>Runtime Execution"]
        Results["Optimized Results<br/>Model Output"]
    end
    
    PyTorchModel --> FXTrace
    Parameters --> BlockBuilder
    FXTrace --> BlockBuilder
    BlockBuilder --> IRModuleConstruct
    IRModuleConstruct --> RelaxFunction
    RelaxFunction --> DataflowBlocks
    DataflowBlocks --> CallDPS
    CallDPS --> TensorIRFunc
    TensorIRFunc --> ScheduleOpt
    ScheduleOpt --> HWSpecific
    HWSpecific --> BuildProcess
    BuildProcess --> VirtualMachine
    VirtualMachine --> Results
```

**Sources:** [chapter_end_to_end/index.md:1-30](), [chapter_end_to_end/index.md:166-218]()

## IRModule Structure and Components

The `IRModule` serves as the central container that holds all function definitions in the compilation process. It contains both high-level Relax functions and low-level TensorIR primitive functions.

### IRModule Component Architecture

```mermaid
graph TD
    subgraph "IRModule Container"
        IRMod["tvm.ir.module.IRModule<br/>Function Container"]
        
        subgraph "Relax Functions"
            MainFunc["main: R.function<br/>Entry Point"]
            DataflowBlock["R.dataflow()<br/>Computational Graph"]
            CallOps["R.call_dps_packed<br/>Function Invocations"]
        end
        
        subgraph "TensorIR Functions" 
            Linear0["linear0: T.prim_func<br/>Matrix Multiplication"]
            Relu0["relu0: T.prim_func<br/>Element-wise Operations"]
            Conv2d["conv2d: T.prim_func<br/>Convolution Operations"]
        end
        
        subgraph "External Functions"
            EnvLinear["env.linear<br/>Library Function"]
            EnvRelu["env.relu<br/>Library Function"]
            RegisteredFuncs["tvm.register_func<br/>Runtime Registration"]
        end
    end
    
    IRMod --> MainFunc
    MainFunc --> DataflowBlock
    DataflowBlock --> CallOps
    CallOps --> Linear0
    CallOps --> Relu0
    CallOps --> Conv2d
    CallOps --> EnvLinear
    CallOps --> EnvRelu
    EnvLinear --> RegisteredFuncs
    EnvRelu --> RegisteredFuncs
```

**Sources:** [chapter_end_to_end/index.md:171-218](), [chapter_end_to_end/index.md:423-439]()

## Key Transformation Stages

### Relax Function Construction

The high-level computational graph is represented using Relax functions, which contain dataflow blocks that ensure side-effect free operations. The `R.call_dps_packed` construct serves as the bridge between high-level graphs and low-level implementations.

The destination-passing style convention is fundamental to MLC's design:

```python
def low_level_prim_func(in0, in1, ..., out):
    # implementations
```

This convention allows explicit memory management and enables computational graph transformations while maintaining referential transparency.

**Sources:** [chapter_end_to_end/index.md:238-298](), [chapter_end_to_end/index.md:259-266]()

### Dataflow Block Organization

Dataflow blocks (`R.dataflow()`) mark computational graph regions where all operations must be side-effect free. This design enables graph-level optimizations while allowing side-effect operations outside these blocks when necessary.

**Sources:** [chapter_end_to_end/index.md:322-358]()

### Primitive Function Integration

The compilation flow supports three types of primitive function implementations:

1. **TensorIR Functions** - Custom implementations written in TVMScript
2. **Library Functions** - External library calls registered via `tvm.register_func`  
3. **Mixed Implementations** - Combinations of both approaches

**Sources:** [chapter_end_to_end/index.md:498-556]()

## Build and Execution Process

The compilation flow culminates in the build and execution stages, which transform the IRModule into executable code and provide runtime execution capabilities.

### Build and Runtime Flow

```mermaid
flowchart LR
    subgraph "Build Stage"
        IRModuleInput["IRModule<br/>Input"]
        RelaxBuild["relax.build()<br/>Compilation"]
        TargetSpec["target='llvm'<br/>Backend Selection"]
        Executable["Executable<br/>Compiled Code"]
    end
    
    subgraph "Runtime Stage"
        VMInit["relax.VirtualMachine<br/>Runtime Initialization"]
        DeviceCtx["tvm.cpu()<br/>Device Context"]
        NDArrays["tvm.nd.array<br/>Input Tensors"]
        FuncCall["vm['main']()<br/>Function Execution"]
        Results["NDArray Results<br/>Output Tensors"]
    end
    
    subgraph "Parameter Management"
        ParamBinding["relax.transform.BindParams<br/>Parameter Binding"]
        ConstantStorage["meta[relay.Constant]<br/>Constant Storage"]
    end
    
    IRModuleInput --> RelaxBuild
    TargetSpec --> RelaxBuild
    RelaxBuild --> Executable
    Executable --> VMInit
    DeviceCtx --> VMInit
    VMInit --> FuncCall
    NDArrays --> FuncCall
    FuncCall --> Results
    
    IRModuleInput --> ParamBinding
    ParamBinding --> ConstantStorage
    ConstantStorage --> RelaxBuild
```

**Sources:** [chapter_end_to_end/index.md:370-414](), [chapter_end_to_end/index.md:558-577]()

### Runtime Function Registration

External library integration requires runtime function registration using the `tvm.register_func` decorator. This enables seamless integration with frameworks like PyTorch through zero-copy tensor sharing via DLPack:

```python
@tvm.register_func("env.linear", override=True)
def torch_linear(x: tvm.nd.NDArray, w: tvm.nd.NDArray, b: tvm.nd.NDArray, out: tvm.nd.NDArray):
    # Implementation using torch.from_dlpack for zero-copy conversion
```

**Sources:** [chapter_end_to_end/index.md:449-478]()

## Integration Patterns

The compilation flow supports flexible integration patterns that allow mixing different implementation approaches within a single IRModule:

1. **Pure TensorIR** - All operations implemented as TensorIR functions
2. **Pure Library** - All operations delegated to external libraries  
3. **Hybrid** - Mixed implementations combining TensorIR and library functions

Parameter binding can be applied via `relax.transform.BindParams` to embed model weights directly into the IRModule, simplifying deployment and execution.

**Sources:** [chapter_end_to_end/index.md:498-556](), [chapter_end_to_end/index.md:558-577]()

The compilation flow embodies MLC's core principle of progressive lowering through multiple abstraction levels, enabling both high-level optimizations on computational graphs and low-level hardware-specific optimizations on individual operations.

---

# Page: IRModule and Relax

# IRModule and Relax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_end_to_end/index.md](chapter_end_to_end/index.md)
- [chapter_graph_optimization/index.md](chapter_graph_optimization/index.md)
- [img/relax_func_data_structure.png](img/relax_func_data_structure.png)

</details>



## Purpose and Scope

This document explains IRModule and Relax, which form the foundation of MLC's high-level intermediate representation system. IRModule serves as a container for functions in the compilation pipeline, while Relax provides the abstraction for representing neural network computational graphs. This material focuses on the data structures, composition patterns, and relationship between high-level graph representation and low-level tensor programs.

For information about the overall compilation pipeline flow, see [Compilation Flow](#3.1). For details about TensorIR primitive functions that Relax calls into, see [TensorIR Fundamentals](#2.1).

## IRModule Container System

IRModule acts as the primary container for all functions in an MLC program, housing both high-level Relax functions and low-level TensorIR primitive functions within a single compilation unit.

### IRModule Structure

```mermaid
graph TB
    subgraph IRModule["IRModule Container"]
        Functions["functions: Dict[str, Function]"]
        
        subgraph RelaxFunctions["Relax Functions"]
            MainFunc["main: relax.Function"]
            HelperFunc["helper_functions: relax.Function[]"]
        end
        
        subgraph TensorIRFunctions["TensorIR Functions"] 
            Linear["linear0: T.prim_func"]
            ReLU["relu0: T.prim_func"]
            MatMul["matmul: T.prim_func"]
        end
    end
    
    Functions --> RelaxFunctions
    Functions --> TensorIRFunctions
    
    MainFunc --> Linear
    MainFunc --> ReLU
    HelperFunc --> MatMul
```

**IRModule Function Container Structure**

The IRModule maintains a unified namespace where Relax functions can reference TensorIR functions by name, enabling the composition of high-level computational graphs with optimized low-level implementations.

Sources: [chapter_end_to_end/index.md:171-218]()

### Function Types and Composition

IRModule supports two primary function types that work together in the compilation pipeline:

| Function Type | Decorator | Purpose | Calling Convention |
|---------------|-----------|---------|-------------------|
| `relax.Function` | `@R.function` | High-level neural network execution | Functional, returns values |
| `T.prim_func` | `@T.prim_func` | Low-level tensor operations | Destination-passing style |

The composition allows Relax functions to orchestrate calls to TensorIR functions while maintaining a clean separation between high-level graph operations and low-level tensor computations.

Sources: [chapter_end_to_end/index.md:171-218](), [chapter_end_to_end/index.md:220-225]()

## Relax Function Architecture

Relax functions (`relax.Function`) provide the high-level abstraction for representing neural network computational graphs, managing the flow of tensors through sequences of operations.

### Relax Function Components

```mermaid
graph TD
    subgraph RelaxFunction["relax.Function"]
        Params["params: List[relax.Var]"]
        Body["body: relax.expr.SeqExpr"]
        
        subgraph SeqExpr["SeqExpr Structure"]
            Blocks["blocks: List[relax.BindingBlock]"]
            BodyExpr["body: relax.Expr"]
        end
        
        subgraph DataflowBlock["relax.DataflowBlock"]
            Bindings["bindings: List[relax.VarBinding]"]
            Output["output: relax.Var"]
        end
        
        subgraph VarBinding["relax.VarBinding"]
            Var["var: relax.Var"]
            Value["value: relax.Call"]
        end
    end
    
    Body --> SeqExpr
    Blocks --> DataflowBlock  
    Bindings --> VarBinding
    Value --> CallNode["relax.Call Node"]
```

**Relax Function AST Structure**

This hierarchical structure enables pattern matching, transformation, and optimization at multiple levels of granularity, from individual operations to entire computational subgraphs.

Sources: [chapter_graph_optimization/index.md:44-106]()

### Dataflow Blocks and Side Effects

Relax uses `R.dataflow()` blocks to explicitly delineate computational graph regions where all operations must be side-effect free, enabling graph-level optimizations and transformations.

```mermaid
graph LR
    subgraph DataflowRegion["R.dataflow() Scope"]
        Op1["lv0 = relax.op.matmul(x, w)"]
        Op2["lv1 = relax.op.add(lv0, b)"] 
        Op3["gv0 = relax.op.relu(lv1)"]
        OutputStmt["R.output(gv0)"]
    end
    
    subgraph SideEffectRegion["Outside Dataflow"]
        SideEffect["Print statements, file I/O, etc."]
    end
    
    Op1 --> Op2
    Op2 --> Op3
    Op3 --> OutputStmt
```

**Dataflow Block Isolation**

Within dataflow blocks, operations are guaranteed to be pure functions that only read inputs and produce outputs without modifying external state, enabling aggressive optimization and reordering.

Sources: [chapter_end_to_end/index.md:322-358]()

## Computational Graph Representation

Relax represents neural networks as computational graphs where nodes correspond to operations and edges represent tensor data flow between operations.

### Graph Node Types and Operations

```mermaid
graph TD
    subgraph ComputationalGraph["Computational Graph View"]
        Input["x: R.Tensor"]
        
        subgraph Operations["Operation Nodes"]
            MatMul["R.call_dps_packed('linear0')"]
            Add["R.call_dps_packed('relu0')"] 
            ReLU["R.call_dps_packed('linear0')"]
        end
        
        Output["out: R.Tensor"]
        
        subgraph Parameters["Parameter Tensors"]
            W0["w0: R.Tensor"]
            B0["b0: R.Tensor"] 
            W1["w1: R.Tensor"]
            B1["b1: R.Tensor"]
        end
    end
    
    Input --> MatMul
    W0 --> MatMul
    B0 --> Add
    MatMul --> Add
    Add --> ReLU
    W1 --> ReLU
    B1 --> ReLU
    ReLU --> Output
```

**Neural Network Computational Graph**

Each operation node encapsulates a call to a primitive function, while edges carry tensor data with explicit shape and dtype information tracked through the type system.

Sources: [chapter_end_to_end/index.md:226-236]()

### Call Patterns and Function Invocation

The `call_dps_packed` construct bridges the gap between functional computational graph representation and destination-passing style primitive functions:

| Graph Operation | Low-Level Implementation | Memory Management |
|-----------------|-------------------------|------------------|
| `lv0 = R.call_dps_packed("linear0", (x, w, b), shape)` | `linear0(x, w, b, output_buffer)` | Automatic allocation |
| `lv1 = R.call_dps_packed("relu0", (lv0,), shape)` | `relu0(lv0, output_buffer)` | Reuse intermediate buffers |

This design allows the high-level graph to remain purely functional while enabling efficient memory management and calling conventions at the implementation level.

Sources: [chapter_end_to_end/index.md:238-280]()

## Function Call Mechanisms

Relax provides multiple mechanisms for invoking operations, from direct TensorIR calls to external library integration, enabling flexible composition of optimized implementations.

### Direct TensorIR Integration

```mermaid
graph TB
    subgraph RelaxLayer["Relax Function Layer"]
        CallDPS["R.call_dps_packed('linear0', args, output_type)"]
    end
    
    subgraph TensorIRLayer["TensorIR Implementation Layer"] 
        Linear0["linear0: T.prim_func"]
        Buffer["T.match_buffer allocation"]
        Loops["T.grid loops with T.blocks"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        Allocation["Memory allocation"]
        Computation["Loop execution"]
        Result["Result population"]
    end
    
    CallDPS --> Linear0
    Linear0 --> Buffer
    Buffer --> Loops
    Loops --> Allocation
    Allocation --> Computation
    Computation --> Result
```

**Direct TensorIR Function Calls**

When calling TensorIR functions directly, the Relax runtime handles memory allocation and passes both inputs and pre-allocated output buffers to the destination-passing style primitive functions.

Sources: [chapter_end_to_end/index.md:240-266]()

### External Library Integration

Relax supports integration with external libraries through string-based function registration, enabling hybrid execution with optimized library implementations:

```mermaid
graph TB
    subgraph RelaxCall["Relax Call Site"]
        ExtCall["R.call_dps_packed('env.linear', args, output_type)"]
    end
    
    subgraph RuntimeRegistry["Runtime Function Registry"]
        Register["@tvm.register_func('env.linear')"]
        Implementation["torch_linear(x, w, b, out)"]
    end
    
    subgraph ExternalLibrary["External Library (PyTorch)"]
        DLPack["torch.from_dlpack(tvm_array)"]
        TorchOp["torch.mm(x_torch, w_torch.T)"]
        ZeroCopy["Zero-copy tensor sharing"]
    end
    
    ExtCall --> Register
    Register --> Implementation
    Implementation --> DLPack
    DLPack --> TorchOp
    TorchOp --> ZeroCopy
```

**External Library Call Chain**

The registration mechanism allows seamless integration with external frameworks while maintaining zero-copy tensor sharing through DLPack standard.

Sources: [chapter_end_to_end/index.md:449-478]()

## AST Structure and Transformation

Relax functions are represented as Abstract Syntax Trees (AST) that can be traversed, analyzed, and transformed using visitor patterns for optimization and code generation.

### AST Node Hierarchy

```mermaid
graph TD
    subgraph ASTStructure["Relax AST Node Types"]
        Function["relax.expr.Function"]
        SeqExpr["relax.expr.SeqExpr"] 
        DataflowBlock["relax.DataflowBlock"]
        VarBinding["relax.VarBinding"]
        Call["relax.Call"]
        Var["relax.Var"]
        Op["tvm.ir.Op"]
        
        subgraph CallComponents["relax.Call Components"]
            CallOp["op: tvm.ir.Op"]
            Args["args: List[relax.Expr]"]
            Attrs["attrs: Optional[Attrs]"]
            TypeArgs["type_args: Optional[List]"]
        end
    end
    
    Function --> SeqExpr
    SeqExpr --> DataflowBlock
    DataflowBlock --> VarBinding
    VarBinding --> Var
    VarBinding --> Call
    Call --> CallComponents
```

**Relax AST Node Type Hierarchy**

This structured representation enables systematic transformation through visitor patterns, allowing optimization passes to traverse and modify specific node types while preserving program semantics.

Sources: [chapter_graph_optimization/index.md:44-106]()

### Pattern Matching and Rewriting

The AST structure supports sophisticated pattern matching for fusion and optimization through the `relax.PyExprMutator` visitor pattern:

| Transformation Phase | Target Pattern | Transformation Result |
|---------------------|----------------|----------------------|
| `EwiseFMARewriter` | `add(multiply(a, b), c)` | `ewise_fma(a, b, c)` |
| `MatmulAddFusor` | `add(matmul(x, w), b)` | `fused_matmul_add(x, w, b)` |
| `LowerToTensorIR` | High-level ops | `call_te(topi.function, args)` |

These transformations operate on the AST level, enabling composition of multiple optimization passes while maintaining correctness through type checking and validation.

Sources: [chapter_graph_optimization/index.md:111-134](), [chapter_graph_optimization/index.md:189-256](), [chapter_graph_optimization/index.md:279-304]()

---

# Page: Optimization Systems

# Optimization Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_auto_program_optimization/index.md](chapter_auto_program_optimization/index.md)
- [chapter_gpu_acceleration/index.md](chapter_gpu_acceleration/index.md)
- [chapter_graph_optimization/index.md](chapter_graph_optimization/index.md)
- [img/hardware_specialization.png](img/hardware_specialization.png)
- [img/hardware_specialization_abc.png](img/hardware_specialization_abc.png)
- [img/relax_func_data_structure.png](img/relax_func_data_structure.png)

</details>



This document covers MLC's multi-layered optimization architecture, which transforms ML models through progressive optimization stages from high-level computational graphs to hardware-specific implementations. The optimization system operates at three primary levels: graph-level transformations using Relax IR, automatic tensor program optimization using MetaSchedule, and hardware-specific acceleration techniques.

For information about the underlying TensorIR representations that these optimizations operate on, see [TensorIR System](#2). For details about integrating optimized modules into end-to-end workflows, see [End-to-End Compilation](#3).

## Multi-Layered Optimization Architecture

MLC employs a hierarchical optimization strategy that applies transformations at different abstraction levels, allowing specialized optimizations at each stage while maintaining composability across the entire compilation pipeline.

**MLC Optimization Layers**

```mermaid
graph TD
    subgraph "High-Level Graph Optimization"
        RelaxIR["`relax.Function`<br/>Computational Graph"]
        PatternMatch["`relax.PyExprMutator`<br/>Pattern Matching"]
        GraphFusion["`MatmulAddFusor`<br/>Operator Fusion"]
    end
    
    subgraph "Tensor Program Optimization"
        TensorIR["`T.prim_func`<br/>Primitive Functions"]
        Schedule["`tvm.tir.Schedule`<br/>Transformation API"]
        MetaSchedule["`ms.tune_tir`<br/>Auto Optimization"]
    end
    
    subgraph "Hardware Specialization"
        CodeGen["`tvm.build`<br/>Code Generation"]
        GPUKernels["GPU Kernels<br/>CUDA/ROCm"]
        Tensorization["Tensorization<br/>Hardware Units"]
    end
    
    RelaxIR --> PatternMatch
    PatternMatch --> GraphFusion
    GraphFusion --> TensorIR
    TensorIR --> Schedule
    Schedule --> MetaSchedule
    MetaSchedule --> CodeGen
    CodeGen --> GPUKernels
    CodeGen --> Tensorization
    
    style RelaxIR fill:#f9f9f9
    style Schedule fill:#f9f9f9
    style CodeGen fill:#f9f9f9
```

The optimization pipeline processes `IRModule` containers that hold both high-level `relax.Function` definitions and low-level `T.prim_func` implementations, allowing transformations to operate across abstraction boundaries.

Sources: [chapter_graph_optimization/index.md:5-15](), [chapter_auto_program_optimization/index.md:5-15]()

## Automatic Program Optimization

MLC's automatic optimization system uses MetaSchedule to search through transformation spaces defined by stochastic schedule transformations, eliminating the need for manual performance tuning.

**MetaSchedule Workflow**

```mermaid
graph LR
    subgraph "Stochastic Transformations"
        OriginalFunc["`MyModule`<br/>Original TensorIR"]
        SampleOps["`sch.sample_perfect_tile`<br/>Random Sampling"]
        TransformOps["`sch.split`, `sch.reorder`<br/>Schedule Operations"]
    end
    
    subgraph "Search Process"
        TuneAPI["`ms.tune_tir`<br/>Search Controller"]
        SpaceGen["`ms.space_generator.ScheduleFn`<br/>Space Definition"]
        Database["`database`<br/>Tuning Results"]
    end
    
    subgraph "Compilation"
        OptimizedSch["`ms.tir_integration.compile_tir`<br/>Best Schedule"]
        BuildTarget["`tvm.build`<br/>Target Code"]
    end
    
    OriginalFunc --> SampleOps
    SampleOps --> TransformOps
    TransformOps --> TuneAPI
    SpaceGen --> TuneAPI
    TuneAPI --> Database
    Database --> OptimizedSch
    OptimizedSch --> BuildTarget
```

The system uses `tvm.tir.Schedule` objects to apply transformations, with sampling operations like `sample_perfect_tile` creating decision variables that define the search space. The `tune_tir` API coordinates parallel search across multiple processes and uses cost models to guide exploration.

**Key Optimization Patterns:**

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| Loop Tiling | `sch.split(loop, factors)` | Cache optimization |
| Loop Reordering | `sch.reorder(i, j_0, k, j_1)` | Memory access patterns |
| Reduction Decomposition | `sch.decompose_reduction` | Parallelization |
| Vectorization | Auto-applied by MetaSchedule | SIMD utilization |
| Parallelization | Auto-applied by MetaSchedule | Multi-core execution |

Sources: [chapter_auto_program_optimization/index.md:129-292](), [chapter_auto_program_optimization/index.md:513-558]()

## Graph-Level Optimization

High-level computational graph optimizations operate on `relax.Function` representations using the visitor pattern to identify and transform operator patterns.

**Graph Transformation Pipeline**

```mermaid
graph TB
    subgraph "Pattern Matching System"
        InputGraph["`MyModule['main']`<br/>Original Relax Function"]
        Mutator["`relax.PyExprMutator`<br/>Base Transformation"]
        FMARewriter["`EwiseFMARewriter`<br/>Specific Pattern"]
        FusorClass["`MatmulAddFusor`<br/>Fusion Logic"]
    end
    
    subgraph "Transformation Operations"
        CallVisitor["`visit_call_`<br/>Node Visitor"]
        PatternCheck["`match_call(node, op)`<br/>Pattern Detection"]
        BindingLookup["`lookup_binding`<br/>Value Resolution"]
        NewCall["`relax.Call`<br/>Replacement Node"]
    end
    
    subgraph "Lowering Process"
        LowerTIR["`LowerToTensorIR`<br/>High to Low Level"]
        OpMapping["`op_map`<br/>Operator Dictionary"]
        CallTE["`bb.call_te(topi.nn.matmul)`<br/>TensorIR Generation"]
        FuseTIR["`relax.transform.FuseTIR`<br/>Final Fusion"]
    end
    
    InputGraph --> Mutator
    Mutator --> FMARewriter
    Mutator --> FusorClass
    FMARewriter --> CallVisitor
    FusorClass --> CallVisitor
    CallVisitor --> PatternCheck
    PatternCheck --> BindingLookup
    BindingLookup --> NewCall
    NewCall --> LowerTIR
    LowerTIR --> OpMapping
    OpMapping --> CallTE
    CallTE --> FuseTIR
```

The transformation process uses `relax.PyExprMutator` subclasses to traverse AST nodes. Pattern matchers like `EwiseFMARewriter` identify sequences such as multiply-add operations and replace them with fused equivalents. The `MatmulAddFusor` demonstrates creating sub-functions for complex fusion patterns.

**Common Graph Optimizations:**

- **Operator Fusion**: Combining adjacent operations (multiply + add → fused_multiply_add)
- **Pattern Replacement**: Converting operation sequences to optimized primitives
- **Constant Folding**: Evaluating constant expressions at compile time
- **Dead Code Elimination**: Removing unused computations via `relax.analysis.remove_all_unused`

Sources: [chapter_graph_optimization/index.md:22-275](), [chapter_graph_optimization/index.md:340-342]()

## Hardware Specialization

The optimization system provides hardware-specific transformations for different target architectures, with particular emphasis on GPU acceleration and tensorization for specialized hardware units.

**Hardware Optimization Architecture**

```mermaid
graph TD
    subgraph "Target Selection"
        CPUTarget["`target='llvm'`<br/>CPU Backend"]
        GPUTarget["`target='cuda'`<br/>GPU Backend"]  
        SpecializedTarget["`target='tensorrt'`<br/>Specialized Hardware"]
    end
    
    subgraph "GPU-Specific Optimizations"
        MemoryHierarchy["Memory Hierarchy<br/>Shared/Global Memory"]
        BlockThreading["Block/Thread Mapping<br/>CUDA Grid Layout"]
        Tensorization["Tensorization<br/>Tensor Cores"]
    end
    
    subgraph "Optimization Techniques"
        TileConfig["Tile Size Optimization<br/>Cache-Aware Blocking"]
        MemoryCoalescing["Memory Coalescing<br/>Access Patterns"]
        WarpOptimization["Warp-Level Optimization<br/>SIMT Efficiency"]
    end
    
    CPUTarget --> TileConfig
    GPUTarget --> MemoryHierarchy
    GPUTarget --> BlockThreading
    SpecializedTarget --> Tensorization
    MemoryHierarchy --> MemoryCoalescing
    BlockThreading --> WarpOptimization
    Tensorization --> WarpOptimization
```

GPU acceleration leverages CUDA-specific scheduling primitives and memory hierarchy optimizations, while tensorization enables efficient use of specialized hardware units like Tensor Cores. The `target` parameter in `tvm.build` determines which hardware-specific optimizations are applied.

Sources: [chapter_gpu_acceleration/index.md:1-9](), [chapter_auto_program_optimization/index.md:296-306]()

## Integration and Workflow

The optimization systems integrate through a modular transformation pipeline that allows selective application of optimizations while maintaining end-to-end compilation compatibility.

**Complete Optimization Workflow**

```mermaid
graph LR
    subgraph "Input Processing"
        SourceModel["`IRModule`<br/>Input Model"]
        GraphOpt["`FuseDenseAddPass`<br/>Graph Optimization"]
        LoweredIR["`LowerToTensorIRPass`<br/>IR Lowering"]
    end
    
    subgraph "Optimization Selection"
        AutoOpt["`ms.tune_tir`<br/>Auto Optimization"]
        ManualOpt["`tvm.tir.Schedule`<br/>Manual Scheduling"]
        HWOpt["Hardware Optimization<br/>Target-Specific"]
    end
    
    subgraph "Final Compilation"
        FinalModule["`relax.transform.FuseTIR`<br/>Fused Module"]
        BuildStep["`relax.build`<br/>Executable"]
        VMExecution["`relax.VirtualMachine`<br/>Runtime"]
    end
    
    SourceModel --> GraphOpt
    GraphOpt --> LoweredIR
    LoweredIR --> AutoOpt
    LoweredIR --> ManualOpt
    AutoOpt --> HWOpt
    ManualOpt --> HWOpt
    HWOpt --> FinalModule
    FinalModule --> BuildStep
    BuildStep --> VMExecution
```

The workflow supports both automatic optimization through MetaSchedule and manual scheduling for specialized cases. Optimizations compose naturally due to the IRModule container format, allowing mix-and-match of different optimization strategies within a single compilation pipeline.

**Integration Points:**

- **Module Replacement**: Using `update_func` to replace optimized functions in `IRModule`
- **Pass Composition**: Chaining optimization passes using `@tvm.ir.transform.module_pass`
- **Target Compatibility**: Ensuring optimizations match target hardware capabilities
- **Performance Validation**: Benchmarking optimized modules using `time_evaluator`

Sources: [chapter_auto_program_optimization/index.md:530-558](), [chapter_graph_optimization/index.md:257-266](), [chapter_graph_optimization/index.md:327-332]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_gpu_acceleration/index.md](chapter_gpu_acceleration/index.md)
- [chapter_gpu_acceleration/part1.md](chapter_gpu_acceleration/part1.md)
- [chapter_gpu_acceleration/part2.md](chapter_gpu_acceleration/part2.md)
- [img/gpu_arch.png](img/gpu_arch.png)
- [img/gpu_local_blocking.png](img/gpu_local_blocking.png)
- [img/gpu_shared_blocking.png](img/gpu_shared_blocking.png)
- [img/hardware_specialization.png](img/hardware_specialization.png)
- [img/hardware_specialization_abc.png](img/hardware_specialization_abc.png)

</details>



## Purpose and Scope

This page covers MLC's GPU acceleration system, which transforms TensorIR programs for efficient execution on GPU hardware. The system handles GPU-specific optimizations including memory hierarchy utilization, thread scheduling, and hardware specialization through tensorization. For high-level graph optimizations that occur before GPU acceleration, see [Graph Optimization](#4.3). For automatic optimization strategies that work alongside GPU acceleration, see [Automatic Program Optimization](#4.2).

## GPU Programming Model

### Architecture Overview

MLC's GPU acceleration operates on a hierarchical threading model where computations are mapped to GPU stream multiprocessors and cores.

```mermaid
graph TD
    subgraph "GPU Hardware Architecture"
        GPU["GPU Device"]
        SM1["Stream Multiprocessor 1"]
        SM2["Stream Multiprocessor 2"]
        Core1["Core 1"]
        Core2["Core 2"]
        Core3["Core N"]
        
        GPU --> SM1
        GPU --> SM2
        SM1 --> Core1
        SM1 --> Core2
        SM2 --> Core3
    end
    
    subgraph "MLC Thread Mapping"
        TensorIR["TensorIR Program"]
        Schedule["tvm.tir.Schedule"]
        ThreadBlocks["Thread Blocks"]
        Threads["Individual Threads"]
        
        TensorIR --> Schedule
        Schedule --> ThreadBlocks
        ThreadBlocks --> Threads
    end
    
    ThreadBlocks -.-> SM1
    ThreadBlocks -.-> SM2
    Threads -.-> Core1
    Threads -.-> Core2
```

**GPU Thread Hierarchy in MLC**

MLC maps TensorIR loops to GPU's two-level thread hierarchy using the `tvm.tir.Schedule` API:

```mermaid
flowchart LR
    subgraph "TensorIR Loop Structure"
        Loop["for i in T.grid(1024)"]
        Split["sch.split(i, [None, 128])"]
        OuterLoop["i0: 8 iterations"]
        InnerLoop["i1: 128 iterations"]
    end
    
    subgraph "GPU Thread Binding"
        BlockIdx["blockIdx.x"]
        ThreadIdx["threadIdx.x"]
    end
    
    Loop --> Split
    Split --> OuterLoop
    Split --> InnerLoop
    OuterLoop --> BlockIdx
    InnerLoop --> ThreadIdx
```

Sources: [chapter_gpu_acceleration/part1.md:63-73]()

### Basic GPU Program Transformation

The transformation process involves splitting loops and binding them to GPU thread hierarchies:

| TensorIR Operation | GPU Mapping | Code Entity |
|-------------------|-------------|-------------|
| `sch.split(i, [None, 128])` | Split loop into blocks and threads | `tvm.tir.Schedule.split` |
| `sch.bind(i0, "blockIdx.x")` | Map outer loop to thread blocks | `tvm.tir.Schedule.bind` |
| `sch.bind(i1, "threadIdx.x")` | Map inner loop to threads | `tvm.tir.Schedule.bind` |

Sources: [chapter_gpu_acceleration/part1.md:55-73]()

## Memory Hierarchy and Optimization

### GPU Memory Hierarchy

MLC leverages GPU's multi-level memory hierarchy through strategic data placement and caching:

```mermaid
graph TB
    subgraph "GPU Memory Hierarchy"
        GlobalMem["Global Memory<br/>(DRAM)"]
        SharedMem["Shared Memory<br/>(On-chip)"]
        LocalMem["Local Memory<br/>(Registers)"]
    end
    
    subgraph "MLC Memory Scopes"
        CacheRead["sch.cache_read(block, 0, 'shared')"]
        CacheWrite["sch.cache_write(block, 0, 'local')"]
        CoopFetch["Cooperative Fetching"]
    end
    
    subgraph "TensorIR Memory Operations"
        AShared["A_shared"]
        BShared["B_shared"] 
        CLocal["C_local"]
    end
    
    GlobalMem --> CacheRead
    CacheRead --> SharedMem
    SharedMem --> CacheWrite
    CacheWrite --> LocalMem
    
    CacheRead -.-> AShared
    CacheRead -.-> BShared
    CacheWrite -.-> CLocal
```

Sources: [chapter_gpu_acceleration/part1.md:128-143]()

### Shared Memory Optimization

The window sum example demonstrates shared memory usage for data reuse across threads within a block:

```mermaid
sequenceDiagram
    participant Threads as "Thread Block"
    participant SharedMem as "Shared Memory"
    participant GlobalMem as "Global Memory"
    
    Note over Threads,GlobalMem: Cooperative Fetching
    Threads->>SharedMem: cache_read with storage_scope="shared"
    SharedMem->>GlobalMem: Load data segments
    Note over Threads: All threads in block can access shared data
    Threads->>SharedMem: Read cached values for computation
```

Key operations:
- `A_shared = sch.cache_read(block_C, read_buffer_index=0, storage_scope="shared")`
- `sch.compute_at(A_shared, i1)` - Stage shared memory loading
- `sch.split(ax, [None, nthread])` - Split for cooperative fetching

Sources: [chapter_gpu_acceleration/part1.md:130-143]()

### Matrix Multiplication Optimizations

MLC implements two key optimization strategies for matrix multiplication:

#### Local Blocking
Creates local tiles to reduce memory pressure by increasing data reuse:

```mermaid
graph LR
    subgraph "Local Blocking Strategy"
        InputA["Matrix A<br/>Stripes"]
        InputB["Matrix B<br/>Stripes"]
        LocalTile["V × V<br/>Local Tile"]
        Output["Output<br/>Accumulation"]
    end
    
    subgraph "MLC Implementation"
        CacheWrite["C_local = sch.cache_write(block_C, 0, 'local')"]
        Tiling["sch.split with tile factors"]
        Reorder["sch.reorder(i0, j0, i1, j1, k0, k1, i2, j2)"]
    end
    
    InputA --> LocalTile
    InputB --> LocalTile
    LocalTile --> Output
    
    CacheWrite -.-> LocalTile
```

#### Shared Memory Blocking
Optimizes data sharing across threads in the same block:

| Optimization | TensorIR Operation | Memory Scope |
|-------------|-------------------|--------------|
| A matrix caching | `cache_read_and_coop_fetch(sch, block_C, nthread, 0, k0)` | `shared` |
| B matrix caching | `cache_read_and_coop_fetch(sch, block_C, nthread, 1, k0)` | `shared` |
| Cooperative fetch | `sch.split(inner, [None, nthread, 4])` + `sch.vectorize(vec)` | Vector loads |

Sources: [chapter_gpu_acceleration/part1.md:188-297]()

## Tensorization for Specialized Hardware

### Hardware Specialization Model

MLC supports specialized hardware through tensorized computation blocks that operate on tensor subregions rather than scalar elements:

```mermaid
graph TB
    subgraph "Traditional Scalar Computation"
        ScalarLoop["for i, j, k in T.grid(1024, 1024, 1024)"]
        ScalarBlock["C[vi, vj] += A[vi, vk] * B[vk, vj]"]
    end
    
    subgraph "Tensorized Computation"
        TensorLoop["for i0, j0, k0 in T.grid(64, 64, 64)"]
        TensorBlock["tmm-16x16 block<br/>16×16×16 matrix multiply"]
    end
    
    subgraph "Hardware Mapping"
        SpecHW["Specialized Hardware<br/>Matrix Units"]
        CallExtern["T.call_extern('tmm16', ...)"]
    end
    
    ScalarLoop --> TensorLoop
    ScalarBlock --> TensorBlock
    TensorBlock --> CallExtern
    CallExtern --> SpecHW
```

Sources: [chapter_gpu_acceleration/part2.md:84-108]()

### Memory Scope Specialization

Specialized hardware requires different memory regions for optimal performance:

```mermaid
flowchart TD
    subgraph "Memory Scope Transformation"
        IRModule["IRModule<br/>Standard Buffers"]
        CacheRead["sch.cache_read(block_mm, 0, 'global.A_reg')"]
        CacheWrite["sch.cache_write(block_mm, 0, 'global.accumulator')"]
    end
    
    subgraph "Specialized Memory Scopes"
        AReg["global.A_reg<br/>Input Register"]
        BReg["global.B_reg<br/>Input Register"] 
        Accum["global.accumulator<br/>Accumulator Memory"]
    end
    
    IRModule --> CacheRead
    CacheRead --> AReg
    CacheRead --> BReg
    CacheWrite --> Accum
```

The memory scope format `global.A_reg` contains:
- `global`: Memory accessibility (all threads can access)
- `A_reg`: Scope tag for hardware mapping

Sources: [chapter_gpu_acceleration/part2.md:197-211]()

### Tensorization Process

The tensorization process maps tensorized blocks to hardware-specific implementations:

```mermaid
sequenceDiagram
    participant TIR as "TensorIR Program"
    participant Intrin as "TensorIntrin"
    participant Sched as "tvm.tir.Schedule"
    participant HW as "Hardware Implementation"
    
    TIR->>Intrin: Register tensor intrinsic
    Note over Intrin: tmm16_desc + tmm16_impl
    TIR->>Sched: sch.decompose_reduction(block_mm, k)
    Sched->>Sched: sch.tensorize(block_mm, "tmm16")
    Sched->>HW: T.call_extern("tmm16", ...)
    Note over HW: Maps to specialized instruction
```

Key components:
- `tmm16_desc`: Computation description for pattern matching
- `tmm16_impl`: Hardware-specific implementation 
- `tvm.tir.TensorIntrin.register("tmm16", tmm16_desc, tmm16_impl)`: Registration
- `sch.tensorize(block_mm, "tmm16")`: Application to target block

Sources: [chapter_gpu_acceleration/part2.md:221-275]()

## Integration with MLC Pipeline

### GPU Acceleration in MLC Flow

GPU acceleration integrates into the broader MLC compilation pipeline:

```mermaid
flowchart LR
    subgraph "MLC Compilation Pipeline"
        RelaxIR["Relax IR<br/>High-level Graph"]
        TensorIR["TensorIR<br/>Tensor Programs"]
        GPUOpt["GPU Acceleration"]
        CodeGen["Code Generation"]
    end
    
    subgraph "GPU Optimization Components"
        MemHier["Memory Hierarchy<br/>Optimization"]
        ThreadMap["Thread Mapping"]
        Tensorize["Tensorization"]
        AutoTune["MetaSchedule<br/>Auto-tuning"]
    end
    
    RelaxIR --> TensorIR
    TensorIR --> GPUOpt
    GPUOpt --> CodeGen
    
    GPUOpt --> MemHier
    GPUOpt --> ThreadMap
    GPUOpt --> Tensorize
    GPUOpt --> AutoTune
```

### Automatic Optimization Integration

MLC provides automatic GPU optimization through the `meta_schedule` system:

| Component | API | Purpose |
|-----------|-----|---------|
| Database creation | `ms.tune_tir(mod=MyModuleMatmul, target="nvidia/tesla-p100")` | Search optimal schedules |
| Schedule compilation | `ms.tir_integration.compile_tir(database, MyModuleMatmul, target)` | Apply best found schedule |
| Performance evaluation | `rt_mod.time_evaluator("main", dev, number=10)` | Measure GFLOPS |

The automatic system can discover optimizations comparable to manually written schedules while requiring minimal human intervention.

Sources: [chapter_gpu_acceleration/part1.md:309-332]()

### Target Hardware Support

MLC's GPU acceleration supports multiple hardware platforms through target-specific code generation:

- **CUDA**: `tvm.build(sch.mod, target="cuda")`
- **Metal**: `tvm.build(sch.mod, target="metal")` 
- **Specialized**: Custom tensor intrinsics for domain-specific accelerators

The system automatically handles platform-specific optimizations and kernel generation while maintaining a unified TensorIR programming interface.

Sources: [chapter_gpu_acceleration/part1.md:159-167]()

---

# Page: Automatic Program Optimization

# Automatic Program Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_auto_program_optimization/index.md](chapter_auto_program_optimization/index.md)
- [img/auto_prog_optim_optim_flow.png](img/auto_prog_optim_optim_flow.png)
- [img/auto_prog_optim_stoch_sch_transformation.png](img/auto_prog_optim_stoch_sch_transformation.png)
- [img/auto_prog_optim_transformation_search.png](img/auto_prog_optim_transformation_search.png)

</details>



This document covers MLC's automatic program optimization system, which provides mechanisms to search for optimal transformations of TensorIR primitive functions through stochastic scheduling and the MetaSchedule framework. The system enables automated discovery of high-performance program transformations without requiring manual optimization expertise.

For information about manual TensorIR transformations, see [Program Transformations](#2.2). For GPU-specific optimizations, see [GPU Acceleration](#4.1). For high-level graph optimizations, see [Graph Optimization](#4.3).

## Core Transformation Framework

The automatic optimization system builds upon TensorIR's deterministic transformation capabilities by introducing stochastic elements that define search spaces rather than fixed transformations.

### Deterministic vs Stochastic Transformations

```mermaid
flowchart TD
    PrimFunc["T.prim_func"] --> Schedule["tvm.tir.Schedule"]
    Schedule --> DetTrans["Deterministic Transformations"]
    Schedule --> StochTrans["Stochastic Transformations"]
    
    DetTrans --> Split1["sch.split(factors=[4])"]
    DetTrans --> Reorder1["sch.reorder(i, j_0, k, j_1)"]
    
    StochTrans --> Sample["sch.sample_perfect_tile(n=2)"]
    StochTrans --> Split2["sch.split(factors=j_factors)"]
    
    Sample --> Decisions["decision=[8, 16]"]
    Split2 --> OptimizedFunc["Optimized Function"]
    Split1 --> OptimizedFunc
    Reorder1 --> OptimizedFunc
```

**Deterministic Schedule Transformations**
The system starts with manual scheduling functions that specify exact transformation parameters. The `schedule_mm` function demonstrates this approach by explicitly setting split factors and reordering loops with predetermined values.

**Stochastic Schedule Transformations** 
Stochastic transformations replace fixed parameters with sampling operations. The `stochastic_schedule_mm` function uses `sch.sample_perfect_tile()` to generate valid split factors randomly, creating a search space of possible transformations rather than a single fixed transformation.

**Sources:** [chapter_auto_program_optimization/index.md:86-146]()

## Stochastic Transformation System

The stochastic transformation system introduces randomness into the scheduling process through sampling operations and symbolic variables.

### Sampling Operations and Trace System

```mermaid
flowchart LR
    subgraph "Stochastic Scheduling"
        SampleOp["sch.sample_perfect_tile(loop=j, n=2)"]
        SymVars["Symbolic Variables"]
        ScheduleOps["Schedule Operations"]
    end
    
    subgraph "Trace Recording"
        TraceField["sch.trace"]
        Decisions["decisions=[8, 16]"]
        Actions["Transformation Actions"]
    end
    
    SampleOp --> SymVars
    SymVars --> ScheduleOps
    ScheduleOps --> TraceField
    TraceField --> Decisions
    TraceField --> Actions
    
    subgraph "Search Space"
        Config1["[2, 64] split"]
        Config2["[8, 16] split"] 
        Config3["[32, 4] split"]
    end
    
    Decisions --> Config1
    Decisions --> Config2
    Decisions --> Config3
```

**Sampling Operations**
The `sample_perfect_tile` operation generates symbolic variables that represent valid factorizations of loop bounds. These variables are not concrete integers but placeholders that get resolved during the search process.

**Trace Recording**
The `tvm.tir.Schedule` maintains a trace field that records all transformation decisions and actions. This trace provides complete reproducibility - the original program plus the trace can regenerate the final optimized program.

**Symbolic Variable Resolution**
When sampling operations execute, they create symbolic variables that are later resolved to concrete values stored in the trace's `decisions` field. Subsequent transformation operations use these resolved values.

**Sources:** [chapter_auto_program_optimization/index.md:137-241]()

## MetaSchedule Search Framework

MetaSchedule provides the core search infrastructure for exploring the space of stochastic transformations and finding optimal configurations.

### Search Architecture

```mermaid
flowchart TD
    subgraph "Input"
        IRMod["tvm.IRModule"]
        StochSched["Stochastic Schedule Function"]
        Target["Target Hardware"]
    end
    
    subgraph "MetaSchedule Framework"
        TuneTIR["ms.tune_tir()"]
        Database["ms.Database"]
        SpaceGen["ms.space_generator.ScheduleFn"]
        Compile["ms.tir_integration.compile_tir()"]
    end
    
    subgraph "Search Process"
        Trials["max_trials_global"]
        Parallel["Parallel Benchmarking"]
        CostModel["Cost Models"]
        Evolution["Evolutionary Search"]
    end
    
    subgraph "Output"
        OptSchedule["Optimized Schedule"]
        OptTrace["Optimization Trace"]
        OptModule["Optimized IRModule"]
    end
    
    IRMod --> TuneTIR
    StochSched --> SpaceGen
    Target --> TuneTIR
    SpaceGen --> TuneTIR
    
    TuneTIR --> Trials
    TuneTIR --> Parallel
    TuneTIR --> CostModel
    TuneTIR --> Evolution
    
    Trials --> Database
    Database --> Compile
    Compile --> OptSchedule
    OptSchedule --> OptTrace
    OptSchedule --> OptModule
```

**Search Space Generation**
The `ms.space_generator.ScheduleFn` wrapper converts stochastic schedule functions into searchable spaces. It captures the random variables and their valid ranges for systematic exploration.

**Trial Management**  
MetaSchedule manages search trials through parameters like `max_trials_global` and `num_trials_per_iter`, controlling the breadth and depth of the search process.

**Advanced Search Strategies**
Beyond random search, MetaSchedule implements sophisticated algorithms including parallel benchmarking across processes, cost models to avoid redundant benchmarking, and evolutionary search that improves upon promising traces.

**Sources:** [chapter_auto_program_optimization/index.md:283-344]()

### Default Auto-Scheduling

```mermaid
flowchart LR
    subgraph "Built-in Analysis"
        CodeAnalysis["Code Pattern Analysis"]
        DataAccess["Data Access Patterns"]
        LoopStructure["Loop Structure Analysis"]
    end
    
    subgraph "Generic Transformations"
        TileGeneration["Automatic Tiling"]
        Vectorization["Vector Instructions"]
        Parallelization["Thread Parallelism"]
        Unrolling["Loop Unrolling"]
    end
    
    subgraph "MetaSchedule API"
        TuneTIRDefault["ms.tune_tir(mod, target)"]
        NoSpaceGen["No space parameter"]
        BuiltinSpace["Built-in Search Space"]
    end
    
    CodeAnalysis --> TileGeneration
    DataAccess --> Vectorization
    LoopStructure --> Parallelization
    LoopStructure --> Unrolling
    
    TileGeneration --> BuiltinSpace
    Vectorization --> BuiltinSpace
    Parallelization --> BuiltinSpace
    Unrolling --> BuiltinSpace
    
    TuneTIRDefault --> BuiltinSpace
```

**Built-in Search Space**
When no custom space is provided, MetaSchedule analyzes the TensorIR code and automatically generates a comprehensive search space. This includes multiple levels of loop tiling, vectorization opportunities, parallelization strategies, and unrolling decisions.

**Generic Transformation Rules**
The system includes pre-defined transformation rules that work across a broad range of TensorIR computations. These rules analyze block data access patterns and loop structures to propose relevant optimizations.

**Sources:** [chapter_auto_program_optimization/index.md:324-359]()

## End-to-End Integration Workflow

The automatic optimization system integrates seamlessly with the broader MLC compilation pipeline through function replacement mechanisms.

### Integration Architecture

```mermaid
flowchart TD
    subgraph "Original Module"
        OrigMod["MyModuleMixture"]
        OrigLinear["linear0 function"]
        OrigRelax["R.function main"]
    end
    
    subgraph "Optimization Process"
        ExtractFunc["IRModule.from_expr()"]
        TuneProcess["ms.tune_tir()"]
        OptFunc["Optimized Function"]
    end
    
    subgraph "Function Replacement"
        GetGlobalVar["get_global_var('linear0')"]
        UpdateFunc["update_func(gv, new_func)"]
        NewModule["Updated Module"]
    end
    
    subgraph "Execution"
        RelaxBuild["relax.build()"]
        VirtualMachine["relax.VirtualMachine"]
        Performance["Improved Performance"]
    end
    
    OrigMod --> OrigLinear
    OrigLinear --> ExtractFunc
    ExtractFunc --> TuneProcess
    TuneProcess --> OptFunc
    
    OptFunc --> UpdateFunc
    OrigMod --> GetGlobalVar
    GetGlobalVar --> UpdateFunc
    UpdateFunc --> NewModule
    
    NewModule --> RelaxBuild
    RelaxBuild --> VirtualMachine
    VirtualMachine --> Performance
```

**Function Extraction and Optimization**
Since `ms.tune_tir` requires an IRModule with a single `main` function, individual primitive functions are extracted using `IRModule.from_expr()` with updated global symbols. The extracted function undergoes optimization independently.

**Function Replacement Mechanism**  
The optimized function replaces the original using the `get_global_var()` and `update_func()` pattern. This approach maintains the module structure while swapping in the optimized implementation.

**Seamless Integration**
The replacement process is transparent to the rest of the compilation pipeline. The Relax execution engine and virtual machine automatically use the optimized function without requiring changes to the high-level computation graph.

**Sources:** [chapter_auto_program_optimization/index.md:514-558]()

## Key APIs and Usage Patterns

### Core MetaSchedule APIs

| API | Purpose | Key Parameters |
|-----|---------|----------------|
| `ms.tune_tir()` | Primary search interface | `mod`, `target`, `max_trials_global`, `space` |
| `ms.tir_integration.compile_tir()` | Extract optimized schedule | `database`, `mod`, `target` |
| `ms.space_generator.ScheduleFn()` | Wrap stochastic schedule function | `schedule_fn` |
| `sch.sample_perfect_tile()` | Generate valid factorizations | `loop`, `n` (number of factors) |

### Transformation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Schedule as "tvm.tir.Schedule"
    participant MetaSched as "MetaSchedule"
    participant Database
    
    User->>Schedule: Create stochastic_schedule_fn
    User->>MetaSched: ms.tune_tir(mod, target, space=fn)
    
    loop Search Process
        MetaSched->>Schedule: Execute stochastic transformations
        Schedule->>Schedule: Sample random variables
        Schedule->>Schedule: Apply transformations
        MetaSched->>MetaSched: Benchmark performance
        MetaSched->>Database: Store results
    end
    
    MetaSched->>Database: Find best configuration
    User->>Database: ms.tir_integration.compile_tir()
    Database->>User: Return optimized schedule
```

**Search Process Flow**
The search begins with a stochastic schedule function and target specification. MetaSchedule repeatedly executes the function with different random seeds, benchmarks each resulting program, and maintains a database of results.

**Result Compilation**
The `compile_tir` function extracts the best-performing configuration from the search database and returns it as a schedule object with a complete transformation trace.

**Sources:** [chapter_auto_program_optimization/index.md:293-338]()

## Performance Optimization Patterns

### Search Space Design Principles

The effectiveness of automatic optimization depends heavily on well-designed search spaces that capture the most impactful transformation decisions while remaining computationally tractable.

**Hierarchical Sampling**
Effective stochastic schedules often use hierarchical sampling where high-level decisions (like tiling strategies) are made first, followed by lower-level parameters (like tile sizes). This reduces the search space while maintaining coverage of important configurations.

**Hardware-Aware Constraints**
Sampling operations should respect hardware constraints. For example, `sample_perfect_tile` ensures that tile sizes are valid divisors of loop bounds, preventing invalid transformations that would cause runtime errors.

**Composition with Manual Optimizations**
The automatic system works best when combined with domain expertise. Critical transformations that are well-understood can be fixed, while uncertain parameters are left to the search process.

**Sources:** [chapter_auto_program_optimization/index.md:129-291]()

---

# Page: Graph Optimization

# Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_graph_optimization/index.md](chapter_graph_optimization/index.md)
- [img/relax_func_data_structure.png](img/relax_func_data_structure.png)

</details>



Graph optimization in MLC focuses on high-level transformations of computational graphs using the Relax intermediate representation. This system performs pattern matching, operator fusion, and lowering transformations to optimize neural network models before they reach the TensorIR level.

For low-level tensor program optimizations, see [TensorIR System](#2). For automatic optimization strategies, see [Automatic Program Optimization](#4.2). For GPU-specific optimizations, see [GPU Acceleration](#4.1).

## System Architecture

The graph optimization system operates on Relax IR through a multi-stage transformation pipeline that manipulates abstract syntax trees (ASTs) using the visitor pattern.

### Graph Transformation Pipeline

```mermaid
flowchart TD
    subgraph "Input"
        RelaxIR["Relax IR Module"]
        AST["AST Structure"]
    end
    
    subgraph "Transformation Stages"
        PatternMatch["Pattern Matching"]
        Rewrite["AST Rewriting"] 
        Fusion["Operator Fusion"]
        Lowering["TensorIR Lowering"]
    end
    
    subgraph "Core Components"
        PyExprMutator["relax.PyExprMutator"]
        BlockBuilder["relax.BlockBuilder"]
        ModulePass["tvm.ir.transform.module_pass"]
    end
    
    subgraph "Output"
        OptimizedIR["Optimized IR Module"]
        TensorIRFuncs["TensorIR Functions"]
    end
    
    RelaxIR --> AST
    AST --> PatternMatch
    PatternMatch --> Rewrite
    Rewrite --> Fusion
    Fusion --> Lowering
    
    PyExprMutator --> PatternMatch
    PyExprMutator --> Rewrite
    BlockBuilder --> Fusion
    ModulePass --> Lowering
    
    Lowering --> OptimizedIR
    OptimizedIR --> TensorIRFuncs
```

**Sources:** [chapter_graph_optimization/index.md:1-406]()

### AST Data Structure

The Relax AST consists of hierarchical nodes that represent the computational graph structure:

```mermaid
graph TD
    subgraph "IRModule Structure"
        IRModule["IRModule"]
        Function["relax.expr.Function"]
        SeqExpr["SeqExpr (body)"]
        DataflowBlock["DataflowBlock"]
        VarBinding["VarBinding"]
        Call["relax.Call"]
    end
    
    subgraph "Node Components"
        Params["params: List[Var]"]
        Blocks["blocks: List[BindingBlock]"]
        Bindings["bindings: List[Binding]"]
        Var["var: relax.Var"]
        Value["value: relax.Expr"]
        Op["op: tvm.ir.Op"]
        Args["args: List[relax.Expr]"]
    end
    
    IRModule --> Function
    Function --> Params
    Function --> SeqExpr
    SeqExpr --> Blocks
    Blocks --> DataflowBlock
    DataflowBlock --> Bindings
    Bindings --> VarBinding
    VarBinding --> Var
    VarBinding --> Value
    Value --> Call
    Call --> Op
    Call --> Args
```

**Sources:** [chapter_graph_optimization/index.md:41-107]()

## Pattern Matching and Rewriting

The system uses the visitor pattern through `relax.PyExprMutator` to traverse and transform AST nodes. Each rewriter class implements specific transformation logic.

### Core Rewriter Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `relax.PyExprMutator` | Base class for AST transformations | `visit_call_()`, `visit_expr_post_order()` |
| `@relax.expr_functor.mutator` | Decorator for mutator classes | Enables visitor pattern functionality |
| `lookup_binding()` | Resolve variable bindings | Access previous computation results |
| `remove_all_unused()` | Dead code elimination | Clean up unused intermediate variables |

**Sources:** [chapter_graph_optimization/index.md:111-140]()

### Example: Element-wise FMA Fusion

The `EwiseFMARewriter` demonstrates pattern matching by identifying multiply-add sequences and fusing them into `ewise_fma` operations:

```mermaid
flowchart LR
    subgraph "Pattern Detection"
        Add["relax.add call"]
        LookupBinding["lookup_binding()"]
        Multiply["relax.multiply call"]
    end
    
    subgraph "Transformation"
        MatchOps["Match op types"]
        ExtractArgs["Extract arguments"]
        CreateFMA["Create ewise_fma call"]
    end
    
    subgraph "Implementation"
        visit_call_["visit_call_()"]
        OpGet["tvm.ir.Op.get()"]
        RelaxCall["relax.Call()"]
    end
    
    Add --> LookupBinding
    LookupBinding --> Multiply
    Multiply --> MatchOps
    MatchOps --> ExtractArgs
    ExtractArgs --> CreateFMA
    
    visit_call_ --> MatchOps
    OpGet --> MatchOps
    RelaxCall --> CreateFMA
```

**Sources:** [chapter_graph_optimization/index.md:111-140]()

## Operator Fusion

The fusion system creates sub-functions that group multiple operations together, enabling better optimization opportunities while maintaining modularity.

### Fusion Architecture

```mermaid
flowchart TD
    subgraph "Fusion Process"
        PatternID["Pattern Identification"]
        SubFuncGen["Sub-function Generation"] 
        Replacement["Call Replacement"]
        CleanUp["Dead Code Removal"]
    end
    
    subgraph "MatmulAddFusor Components"
        MatchCall["match_call()"]
        Counter["counter: int"]
        PrimitiveAttr["Primitive attribute"]
        GlobalVar["global_var creation"]
    end
    
    subgraph "BlockBuilder Usage"
        BBFunction["bb.function()"]
        BBDataflow["bb.dataflow()"]
        BBEmit["bb.emit()"]
        BBEmitOutput["bb.emit_output()"]
    end
    
    PatternID --> SubFuncGen
    SubFuncGen --> Replacement
    Replacement --> CleanUp
    
    MatchCall --> PatternID
    Counter --> SubFuncGen
    PrimitiveAttr --> SubFuncGen
    GlobalVar --> Replacement
    
    BBFunction --> SubFuncGen
    BBDataflow --> SubFuncGen
    BBEmit --> SubFuncGen
    BBEmitOutput --> SubFuncGen
```

**Sources:** [chapter_graph_optimization/index.md:188-266]()

### MatmulAdd Fusion Implementation

The `MatmulAddFusor` class demonstrates the complete fusion workflow:

| Stage | Implementation | Purpose |
|-------|---------------|---------|
| Pattern Detection | `match_call(node, op)` | Identify matmul→add sequences |
| Sub-function Creation | `relax.BlockBuilder` | Generate fused primitive functions |
| Attribute Setting | `.with_attr("Primitive", 1)` | Mark functions as primitive |
| Module Update | `self.builder_.add_func()` | Add new functions to module |
| Call Generation | `relax.Call(global_var, ...)` | Replace original calls |

**Sources:** [chapter_graph_optimization/index.md:189-255]()

## TensorIR Lowering

The lowering system maps high-level Relax operations to corresponding TensorIR functions using an operation mapping strategy.

### Lowering Pipeline

```mermaid
flowchart TD
    subgraph "LowerToTensorIR System"
        OpMap["op_map: Dict[Op, Function]"]
        Mutator["LowerToTensorIR(PyExprMutator)"]
        CallTE["bb.call_te()"]
    end
    
    subgraph "Operation Mappings"
        map_matmul["map_matmul()"]
        map_add["map_add()"]
        map_relu["map_relu()"]
        map_transpose["map_transpose()"]
    end
    
    subgraph "TOPI Integration"
        topi_nn_matmul["topi.nn.matmul"]
        topi_add["topi.add"]
        topi_nn_relu["topi.nn.relu"]
        topi_transpose["topi.transpose"]
    end
    
    OpMap --> Mutator
    Mutator --> CallTE
    
    map_matmul --> CallTE
    map_add --> CallTE
    map_relu --> CallTE
    map_transpose --> CallTE
    
    map_matmul --> topi_nn_matmul
    map_add --> topi_add
    map_relu --> topi_nn_relu
    map_transpose --> topi_transpose
```

**Sources:** [chapter_graph_optimization/index.md:279-336]()

### Operation Mapping Table

| Relax Operation | Mapping Function | TOPI Function |
|----------------|------------------|---------------|
| `relax.matmul` | `map_matmul()` | `topi.nn.matmul` |
| `relax.add` | `map_add()` | `topi.add` |
| `relax.nn.relu` | `map_relu()` | `topi.nn.relu` |
| `relax.permute_dims` | `map_transpose()` | `topi.transpose` |

**Sources:** [chapter_graph_optimization/index.md:306-325]()

## Module Pass System

Graph optimizations are wrapped in TVM's module pass system for composable transformations.

### Pass Implementation Pattern

```mermaid
flowchart TD
    subgraph "Module Pass Structure"
        Decorator["@tvm.ir.transform.module_pass"]
        PassClass["Pass Class"]
        TransformModule["transform_module()"]
        OptLevel["opt_level parameter"]
    end
    
    subgraph "Pass Examples"
        FuseDenseAddPass["FuseDenseAddPass"]
        LowerToTensorIRPass["LowerToTensorIRPass"]
        FuseTIRPass["FuseTIR()"]
    end
    
    subgraph "Execution"
        PassCall["pass_instance(module)"]
        ModuleReturn["IRModule return"]
    end
    
    Decorator --> PassClass
    PassClass --> TransformModule
    TransformModule --> OptLevel
    
    FuseDenseAddPass --> Decorator
    LowerToTensorIRPass --> Decorator
    FuseTIRPass --> PassCall
    
    PassCall --> ModuleReturn
```

**Sources:** [chapter_graph_optimization/index.md:257-343]()

## Integration Points

### BlockBuilder Integration

The `relax.BlockBuilder` serves as the primary interface for constructing new Relax functions during transformations:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `bb.function(name, params)` | Start function definition | Creating fused sub-functions |
| `bb.dataflow()` | Begin dataflow block | Organizing computations |
| `bb.emit()` | Emit intermediate operations | Building computation sequences |
| `bb.emit_output()` | Mark output values | Finalizing dataflow blocks |
| `bb.call_te()` | Call TensorIR functions | Lowering to tensor operations |

**Sources:** [chapter_graph_optimization/index.md:240-248, 308-318]()

### Transformation Composability

The graph optimization system integrates with other MLC components through a composable transformation pipeline:

```mermaid
flowchart LR
    subgraph "Graph Level"
        PatternRewrite["Pattern Rewriting"]
        OperatorFusion["Operator Fusion"]
        TIRLowering["TensorIR Lowering"]
    end
    
    subgraph "Integration Points"
        RelaxTransform["relax.transform"]
        FuseTIR["FuseTIR()"]
        BuildAndRun["relax.build()"]
    end
    
    subgraph "Downstream Systems"
        TensorIROptim["TensorIR Optimization"]
        CodeGeneration["Code Generation"]
        Execution["VM Execution"]
    end
    
    PatternRewrite --> OperatorFusion
    OperatorFusion --> TIRLowering
    
    TIRLowering --> FuseTIR
    FuseTIR --> BuildAndRun
    
    BuildAndRun --> TensorIROptim
    TensorIROptim --> CodeGeneration
    CodeGeneration --> Execution
```

**Sources:** [chapter_graph_optimization/index.md:341-398]()

## Summary

The graph optimization system provides a flexible framework for high-level computational graph transformations through:

- **AST-based transformations** using the visitor pattern via `relax.PyExprMutator`
- **Pattern matching and rewriting** for identifying and transforming operation sequences  
- **Operator fusion** creating specialized sub-functions for better optimization
- **TensorIR lowering** mapping high-level operations to tensor computations
- **Composable passes** enabling modular optimization pipelines

The system serves as a bridge between high-level model representations and low-level tensor optimizations, enabling sophisticated graph-level optimizations while maintaining integration with the broader MLC compilation pipeline.

**Sources:** [chapter_graph_optimization/index.md:1-406]()

---

# Page: Framework Integration

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_integration/index.md](chapter_integration/index.md)

</details>



This document covers how MLC integrates with external machine learning frameworks to import and translate models into the MLC compilation pipeline. The focus is on the programmatic construction of IRModule from framework-native representations, with particular emphasis on PyTorch integration through FX graph tracing and the BlockBuilder API.

For details about the specific PyTorch integration implementation, see [PyTorch Integration](#5.1). For information about integrating with external runtime libraries, see [External Libraries](#5.2).

## Purpose and Integration Architecture

Framework integration in MLC serves as the entry point for bringing existing ML models from popular frameworks into the MLC compilation flow. The system provides programmatic tools to construct IRModule representations from framework-native computational graphs.

```mermaid
graph TB
    subgraph "External_Frameworks" ["External ML Frameworks"]
        PyTorch["torch.nn.Module<br/>PyTorch Models"]
        Weights["nn.Parameter<br/>Model Parameters"]
    end
    
    subgraph "MLC_Integration_Layer" ["MLC Integration Layer"] 
        FXTrace["fx.symbolic_trace<br/>Graph Extraction"]
        NodeMap["node_map<br/>FX to Relax Translation"]
        BlockBuilder["relax.BlockBuilder<br/>IR Construction"]
    end
    
    subgraph "MLC_IR_System" ["MLC IR System"]
        RelaxFunc["relax.Function<br/>High-level Graph"]
        TensorIRFunc["T.prim_func<br/>Primitive Functions"]
        IRModule["IRModule<br/>Complete Module"]
    end
    
    PyTorch --> FXTrace
    Weights --> NodeMap
    FXTrace --> NodeMap
    NodeMap --> BlockBuilder
    BlockBuilder --> RelaxFunc
    BlockBuilder --> TensorIRFunc
    RelaxFunc --> IRModule
    TensorIRFunc --> IRModule
    
    style PyTorch fill:#f9f9f9
    style BlockBuilder fill:#e1f5fe
    style IRModule fill:#e8f5e8
```

**Framework Integration Architecture**

Sources: [chapter_integration/index.md:1-30]()

## Tensor Expression API for TensorIR Creation

The tensor expression (TE) API provides a domain-specific language for building TensorIR functions programmatically. This API allows composition of operations and automatic fusion.

### Core TE Components

The TE API centers around `te.Tensor` objects that represent computations with tracked shapes and data types:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `te.placeholder` | Input tensor declaration | Creates input tensors with specified shapes |
| `te.compute` | Element-wise computation | Defines computation lambda functions |
| `te.create_prim_func` | Function generation | Converts TE graph to TensorIR function |

```mermaid
graph LR
    subgraph "TE_Creation_Flow" ["Tensor Expression Creation Flow"]
        Placeholder["te.placeholder<br/>(128, 128)"]
        Compute["te.compute<br/>lambda i,j: computation"]
        CreateFunc["te.create_prim_func<br/>([inputs], outputs)"]
    end
    
    subgraph "Generated_TensorIR" ["Generated TensorIR"]
        PrimFunc["T.prim_func<br/>Optimizable Function"]
        Loops["for loops<br/>Iteration Structure"]
        Buffers["T.Buffer<br/>Memory Layout"]
    end
    
    Placeholder --> Compute
    Compute --> CreateFunc
    CreateFunc --> PrimFunc
    PrimFunc --> Loops
    PrimFunc --> Buffers
```

**Tensor Expression to TensorIR Generation Flow**

Key TE functions like `te_matmul` and `te_relu` demonstrate composable operation definitions:

- `te_matmul`: Uses `te.reduce_axis` for reduction computations [chapter_integration/index.md:65-71]()
- `te_relu`: Uses `te.max` for element-wise operations [chapter_integration/index.md:88-90]()
- Composition: Operations can be chained to create fused functions [chapter_integration/index.md:111-118]()

Sources: [chapter_integration/index.md:32-126]()

## BlockBuilder API for IRModule Construction

The `relax.BlockBuilder` API provides structured construction of `relax.Function` objects within IRModule containers. It manages scoping, variable creation, and function emission.

### BlockBuilder Scope Management

```mermaid
graph TD
    subgraph "BlockBuilder_Scopes" ["BlockBuilder Scope Hierarchy"]
        FunctionScope["bb.function('main')<br/>Function Definition"]
        DataflowScope["bb.dataflow()<br/>Computational Graph"]
        EmitTE["bb.emit_te<br/>Tensor Operations"]
        EmitOutput["bb.emit_output<br/>Block Output"]
        EmitFuncOutput["bb.emit_func_output<br/>Function Return"]
    end
    
    subgraph "Generated_Relax" ["Generated Relax IR"]
        RelaxFunc["@R.function<br/>def main(...)"]
        DataflowBlock["with R.dataflow()<br/>Computation Block"]
        CallDPS["R.call_dps_packed<br/>TensorIR Calls"]
        DataflowVar["lv: R.Tensor<br/>Intermediate Results"]
    end
    
    FunctionScope --> RelaxFunc
    DataflowScope --> DataflowBlock
    EmitTE --> CallDPS
    EmitTE --> DataflowVar
    EmitOutput --> DataflowBlock
    EmitFuncOutput --> RelaxFunc
```

**BlockBuilder API to Relax IR Mapping**

The BlockBuilder maintains variable types and scoping:
- `relax.Var`: Input parameters and function outputs
- `relax.DataflowVar`: Intermediate computations within dataflow blocks
- Automatic function generation through `bb.emit_te` calls [chapter_integration/index.md:191-197]()

Sources: [chapter_integration/index.md:127-228]()

## PyTorch Model Import Pipeline

The PyTorch integration pipeline transforms `torch.nn.Module` objects into IRModule through FX graph tracing and node-by-node translation.

### FX Graph Translation Architecture

```mermaid
graph TB
    subgraph "PyTorch_Model" ["PyTorch Model"]
        TorchModule["nn.Module<br/>Model Definition"]
        Parameters["nn.Parameter<br/>Learned Weights"]
        Forward["forward()<br/>Computation Logic"]
    end
    
    subgraph "FX_Tracing" ["TorchFX Tracing"]
        SymbolicTrace["fx.symbolic_trace<br/>Graph Extraction"]
        FXGraph["fx.Graph<br/>Node Representation"]
        FXNodes["fx.Node<br/>Individual Operations"]
    end
    
    subgraph "Translation_Engine" ["from_fx Translation"]
        NodeMap["node_map<br/>{fx.Node: relax.Var}"]
        CallFunctionMap["call_function_map<br/>Operation Mappings"]
        CallModuleMap["call_module_map<br/>Module Mappings"]
    end
    
    subgraph "MLC_Output" ["MLC IRModule"]
        RelaxVars["relax.Var<br/>Translated Variables"]
        TensorIRCalls["call_dps_packed<br/>TensorIR Functions"]
        IRModuleOutput["IRModule<br/>Complete Translation"]
    end
    
    TorchModule --> SymbolicTrace
    Parameters --> NodeMap
    SymbolicTrace --> FXGraph
    FXGraph --> FXNodes
    FXNodes --> NodeMap
    NodeMap --> RelaxVars
    CallFunctionMap --> TensorIRCalls
    CallModuleMap --> TensorIRCalls
    RelaxVars --> IRModuleOutput
    TensorIRCalls --> IRModuleOutput
```

**PyTorch to IRModule Translation Pipeline**

### Translation Logic Components

The `from_fx` function implements the core translation logic with these key components:

| FX Node Type | Handler | Purpose |
|--------------|---------|---------|
| `placeholder` | Input variable creation | Creates `relax.Var` for model inputs |
| `get_attr` | Parameter mapping | Converts `nn.Parameter` to `relax.const` |
| `call_function` | Function mapping | Maps torch functions to TensorIR operations |
| `call_module` | Module mapping | Maps `nn.Module` instances to operations |
| `output` | Output emission | Marks function return values |

Key mapping functions demonstrate the translation patterns:
- `map_matmul`: Translates `torch.matmul` to `te_matmul` [chapter_integration/index.md:329-332]()
- `map_relu`: Translates `torch.relu` to `te_relu` [chapter_integration/index.md:334-336]()
- `map_nn_linear`: Handles `nn.Linear` modules with weights and biases [chapter_integration/index.md:433-439]()

Sources: [chapter_integration/index.md:229-348](), [chapter_integration/index.md:392-468]()

## High-Level vs Low-Level Translation Approaches

MLC supports two primary translation strategies: direct TensorIR generation through TE API and high-level operator abstraction through `relax.op`.

### Translation Strategy Comparison

```mermaid
graph TB
    subgraph "PyTorch_Operation" ["PyTorch nn.Linear"]
        TorchLinear["torch.nn.Linear<br/>weight, bias parameters"]
    end
    
    subgraph "Low_Level_Path" ["Low-Level TensorIR Path"]
        TEDense["bb.emit_te(topi.nn.dense, x, w)<br/>Direct TensorIR Generation"]
        TEAdd["bb.emit_te(topi.add, y, b)<br/>Bias Addition"]
        CallDPS["R.call_dps_packed<br/>TensorIR Function Calls"]
    end
    
    subgraph "High_Level_Path" ["High-Level Operator Path"]
        RelaxLinear["bb.emit(relax.op.linear(x, w, b))<br/>Built-in Operator"]
        HighLevelCall["R.linear<br/>High-level Abstraction"]
    end
    
    subgraph "Optimization_Opportunities" ["Further Optimization"]
        GraphOpt["Graph Optimization<br/>Pattern Matching, Fusion"]
        TensorIRSchedule["TensorIR Scheduling<br/>Hardware Optimization"]
        LibraryCall["Library Integration<br/>Vendor Optimized"]
    end
    
    TorchLinear --> TEDense
    TorchLinear --> RelaxLinear
    TEDense --> TEAdd
    TEAdd --> CallDPS
    RelaxLinear --> HighLevelCall
    
    CallDPS --> TensorIRSchedule
    HighLevelCall --> GraphOpt
    GraphOpt --> TensorIRSchedule
    GraphOpt --> LibraryCall
```

**Translation Strategy Decision Tree**

### Strategy Trade-offs

| Approach | Advantages | Use Cases | Limitations |
|----------|------------|-----------|-------------|
| **Low-Level TensorIR** | Direct control, custom optimization | Novel operations, specialized hardware | More implementation work, manual optimization |
| **High-Level Operators** | Built-in optimizations, easier maintenance | Standard operations, rapid prototyping | Limited customization, dependency on built-ins |

The high-level approach uses `relax.op` functions like:
- `relax.op.linear`: Combines matrix multiplication and bias addition [chapter_integration/index.md:483]()
- `relax.op.nn.relu`: Standard activation function [chapter_integration/index.md:477]()

Sources: [chapter_integration/index.md:470-503]()

## Integration Workflow and Best Practices

The complete integration workflow follows a structured approach from model definition through IRModule generation and execution.

### End-to-End Integration Process

```mermaid
flowchart TD
    subgraph "Model_Preparation" ["Model Preparation"]
        DefineModel["Define nn.Module<br/>Model Architecture"]
        LoadWeights["Load Parameters<br/>Pretrained Weights"]
    end
    
    subgraph "Translation_Setup" ["Translation Configuration"]
        CreateMappings["Define Mapping Functions<br/>call_function_map, call_module_map"]
        InputShapes["Specify Input Shapes<br/>Static Shape Information"]
    end
    
    subgraph "FX_Processing" ["FX Graph Processing"]
        TraceFX["fx.symbolic_trace(model)<br/>Extract Computation Graph"]
        ProcessNodes["Process fx.Graph.nodes<br/>Topological Order"]
    end
    
    subgraph "IRModule_Generation" ["IRModule Construction"]
        BuildIR["from_fx() Translation<br/>BlockBuilder Construction"]
        ValidateIR["Validate IRModule<br/>Type Checking"]
    end
    
    subgraph "Execution_Pipeline" ["Execution and Testing"]
        CompileIR["relax.build(IRModule)<br/>Target Compilation"]
        CreateVM["relax.VirtualMachine<br/>Runtime Environment"]
        TestResults["Validate Outputs<br/>Numerical Correctness"]
    end
    
    DefineModel --> LoadWeights
    LoadWeights --> CreateMappings
    CreateMappings --> InputShapes
    InputShapes --> TraceFX
    TraceFX --> ProcessNodes
    ProcessNodes --> BuildIR
    BuildIR --> ValidateIR
    ValidateIR --> CompileIR
    CompileIR --> CreateVM
    CreateVM --> TestResults
```

**Complete Framework Integration Workflow**

### Key Implementation Considerations

1. **Shape Information**: Static shapes must be provided for FX tracing [chapter_integration/index.md:340]()
2. **Parameter Handling**: `nn.Parameter` objects are converted using `map_param` helper [chapter_integration/index.md:274-277]()
3. **Attribute Access**: `fetch_attr` utility handles nested module attributes [chapter_integration/index.md:279-287]()
4. **Output Validation**: Numerical correctness verification against original framework [chapter_integration/index.md:418-423](), [chapter_integration/index.md:460-468]()

The integration process enables seamless transition from framework development to MLC optimization and deployment pipelines, maintaining model accuracy while enabling hardware-specific optimizations.

Sources: [chapter_integration/index.md:351-468](), [chapter_integration/index.md:504-517]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_integration/index.md](chapter_integration/index.md)

</details>



This document explains how MLC integrates with PyTorch models by importing them through FX graph tracing and translating them into MLC's IRModule format using the BlockBuilder API. This integration allows PyTorch models to be brought into the MLC compilation pipeline for optimization and deployment.

For information about integrating with other external libraries and runtime functions, see [External Libraries](#5.2). For details about the end-to-end compilation process after model import, see [End-to-End Compilation](#3).

## Integration Architecture

The PyTorch integration follows a multi-stage translation process that transforms PyTorch models into MLC's intermediate representation format.

**PyTorch Integration Pipeline Overview**
```mermaid
flowchart TD
    subgraph "PyTorch Space"
        PyTorchModel["nn.Module<br/>PyTorch Model"]
        Parameters["nn.Parameter<br/>Model Weights"]
    end
    
    subgraph "TorchFX Tracing"
        FXTrace["fx.symbolic_trace<br/>Graph Extraction"]
        FXModule["fx.GraphModule<br/>Traced Graph"]
        FXNodes["fx.Node<br/>Graph Operations"]
    end
    
    subgraph "MLC Translation"
        FromFX["from_fx<br/>Translation Function"]
        NodeMap["node_map<br/>FX to Relax Mapping"]
        BlockBuilder["relax.BlockBuilder<br/>IR Construction"]
    end
    
    subgraph "MLC IR Space"
        RelaxVars["relax.Var<br/>Computation Variables"]
        IRModule["IRModule<br/>Final Representation"]
        TensorIRFuncs["TensorIR Functions<br/>Primitive Operations"]
    end
    
    PyTorchModel --> FXTrace
    Parameters --> FXTrace
    FXTrace --> FXModule
    FXModule --> FXNodes
    FXNodes --> FromFX
    FromFX --> NodeMap
    NodeMap --> BlockBuilder
    BlockBuilder --> RelaxVars
    BlockBuilder --> TensorIRFuncs
    RelaxVars --> IRModule
    TensorIRFuncs --> IRModule
```

Sources: [chapter_integration/index.md:229-324]()

## TorchFX Graph Extraction

PyTorch integration begins by using TorchFX to extract a computational graph from a PyTorch model. The `fx.symbolic_trace` function creates a `fx.GraphModule` that contains the model's operations as a graph of `fx.Node` objects.

**TorchFX Node Processing**
```mermaid
flowchart LR
    subgraph "FX Graph Nodes"
        Placeholder["placeholder<br/>Input Variables"]
        GetAttr["get_attr<br/>Model Parameters"]
        CallFunction["call_function<br/>torch Functions"]
        CallModule["call_module<br/>nn.Module Calls"]
        Output["output<br/>Return Values"]
    end
    
    subgraph "Translation Maps"
        CallFunctionMap["call_function_map<br/>{torch.matmul: map_matmul}"]
        CallModuleMap["call_module_map<br/>{nn.Linear: map_nn_linear}"]
    end
    
    subgraph "Relax Variables"
        InputVars["relax.Var<br/>Function Inputs"]
        ParamConsts["relax.const<br/>Parameter Constants"]
        ComputeVars["relax.Var<br/>Operation Results"]
        OutputVar["relax.Var<br/>Function Output"]
    end
    
    Placeholder --> InputVars
    GetAttr --> ParamConsts
    CallFunction --> CallFunctionMap
    CallFunctionMap --> ComputeVars
    CallModule --> CallModuleMap
    CallModuleMap --> ComputeVars
    Output --> OutputVar
```

Sources: [chapter_integration/index.md:249-324]()

The traced graph provides a tabular representation of operations that can be systematically translated into MLC's intermediate representation.

## BlockBuilder Construction Process

The core translation logic uses `relax.BlockBuilder` to incrementally construct a `relax.Function` from the FX graph. The BlockBuilder provides scoped contexts that correspond to different parts of the Relax function structure.

**BlockBuilder API Flow**
```mermaid
flowchart TD
    subgraph "BlockBuilder Scopes"
        BBFunction["bb.function('main')<br/>Function Scope"]
        BBDataflow["bb.dataflow()<br/>Dataflow Block"]
        EmitTE["bb.emit_te<br/>Tensor Expression"]
        EmitOutput["bb.emit_output<br/>Block Output"]
        EmitFuncOutput["bb.emit_func_output<br/>Function Return"]
    end
    
    subgraph "Generated IR Elements"
        RelaxFunction["relax.Function<br/>Main Function"]
        DataflowBlock["DataflowBlock<br/>Computation Graph"]
        CallDPSPacked["call_dps_packed<br/>TensorIR Calls"]
        DataflowVar["DataflowVar<br/>Intermediate Results"]
        FunctionReturn["Function Return<br/>Output Specification"]
    end
    
    BBFunction --> RelaxFunction
    BBDataflow --> DataflowBlock
    EmitTE --> CallDPSPacked
    EmitTE --> DataflowVar
    EmitOutput --> FunctionReturn
    EmitFuncOutput --> FunctionReturn
```

Sources: [chapter_integration/index.md:127-228]()

## Translation Logic and Node Mapping

The `from_fx` function implements the core translation logic that maps FX nodes to Relax variables. It maintains a `node_map` dictionary that tracks the correspondence between FX graph nodes and their translated Relax representations.

The translation process handles different node types:

| FX Node Type | Purpose | Translation Action |
|--------------|---------|-------------------|
| `placeholder` | Input variables | Create `relax.Var` with `TensorStructInfo` |
| `get_attr` | Model parameters | Convert to `relax.const` via `map_param` |
| `call_function` | PyTorch functions | Use `call_function_map` for mapping |
| `call_module` | nn.Module calls | Use `call_module_map` for mapping |
| `output` | Return values | Mark as function output via `bb.emit_output` |

Sources: [chapter_integration/index.md:289-324]()

The `map_param` function converts PyTorch parameters to Relax constants:

```python
def map_param(param: nn.Parameter):
    return relax.const(
        param.data.cpu().numpy(), 
        relax.TensorStructInfo(param.data.shape, "float32")
    )
```

Sources: [chapter_integration/index.md:274-277]()

## Function Registration and Mapping

PyTorch operations are translated through registration maps that associate PyTorch functions and modules with corresponding MLC implementations. These maps enable customizable translation logic for different operation types.

**Function Mapping Architecture**
```mermaid
flowchart TB
    subgraph "PyTorch Operations"
        TorchMatmul["torch.matmul"]
        TorchRelu["torch.relu"]
        NNLinear["nn.Linear"]
        NNRelu["nn.ReLU"]
    end
    
    subgraph "Mapping Functions"
        MapMatmul["map_matmul<br/>bb.emit_te(te_matmul, A, B)"]
        MapRelu["map_relu<br/>bb.emit_te(te_relu, A)"]
        MapNNLinear["map_nn_linear<br/>topi.nn.dense + topi.add"]
        MapNNRelu["map_nn_relu<br/>Delegate to map_relu"]
    end
    
    subgraph "TensorIR Generation"
        TEMatmul["te_matmul<br/>Tensor Expression"]
        TERelu["te_relu<br/>Tensor Expression"]
        TopiDense["topi.nn.dense<br/>Pre-built TE"]
        TopiAdd["topi.add<br/>Pre-built TE"]
    end
    
    subgraph "Registration Maps"
        CallFuncMap["call_function_map"]
        CallModMap["call_module_map"]
    end
    
    TorchMatmul --> CallFuncMap
    TorchRelu --> CallFuncMap
    CallFuncMap --> MapMatmul
    CallFuncMap --> MapRelu
    
    NNLinear --> CallModMap
    NNRelu --> CallModMap
    CallModMap --> MapNNLinear
    CallModMap --> MapNNRelu
    
    MapMatmul --> TEMatmul
    MapRelu --> TERelu
    MapNNLinear --> TopiDense
    MapNNLinear --> TopiAdd
```

Sources: [chapter_integration/index.md:328-456]()

The mapping functions use the BlockBuilder's `bb.emit_te` method to generate TensorIR function calls. For example, `map_matmul` translates a matrix multiplication operation:

```python
def map_matmul(bb, node_map, node: fx.Node):
    A = node_map[node.args[0]]
    B = node_map[node.args[1]]
    return bb.emit_te(te_matmul, A, B)
```

Sources: [chapter_integration/index.md:329-332]()

## Complete Integration Example

The integration process culminates in a complete translation from PyTorch model to IRModule. The example shows how a simple model with matrix multiplication and ReLU activation is translated:

**End-to-End Translation Flow**
```mermaid
sequenceDiagram
    participant PyTorchModel as "MyModel(nn.Module)"
    participant FXTrace as "fx.symbolic_trace"
    participant FXModule as "fx.GraphModule"
    participant FromFX as "from_fx"
    participant BlockBuilder as "relax.BlockBuilder"
    participant IRModule as "IRModule"
    
    PyTorchModel->>FXTrace: model instance
    FXTrace->>FXModule: traced graph
    FXModule->>FromFX: graph.nodes iteration
    FromFX->>BlockBuilder: bb.emit_te calls
    BlockBuilder->>IRModule: constructed IR
    
    Note over FromFX,BlockBuilder: call_function_map<br/>call_module_map
    Note over BlockBuilder,IRModule: TensorIR functions<br/>Relax function
```

Sources: [chapter_integration/index.md:237-349]()

The final IRModule contains both the high-level Relax function representing the computational graph and the low-level TensorIR functions implementing the primitive operations. This structure enables MLC's optimization pipeline to apply transformations at multiple abstraction levels.

For more complex models like the FashionMNIST MLP example, the same translation process applies but with additional mapping functions for operations like `nn.Linear` that involve both matrix operations and bias addition.

Sources: [chapter_integration/index.md:351-468]()

## High-Level Operator Integration

MLC also supports translation to high-level built-in operators through `relax.op` calls instead of direct TensorIR generation. This approach provides an alternative abstraction level that can be beneficial for certain optimization strategies:

```python
def map_nn_linear_op(bb, node_map, node, nn_mod):
    x = node_map[node.args[0]]
    w = map_param(nn_mod.weight)
    b = map_param(nn_mod.bias)
    return bb.emit(relax.op.linear(x, w, b))
```

Sources: [chapter_integration/index.md:474-497]()

This flexibility allows MLC to choose the most appropriate abstraction level during the compilation process, combining high-level operations, TensorIR functions, and external library calls as needed for optimal performance.

---

# Page: External Libraries

# External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_integration/index.md](chapter_integration/index.md)

</details>



This document explains how to integrate external libraries and runtime functions into the MLC compilation flow. It covers patterns for calling external compute libraries, registering custom operators, and managing data exchange through DLPack. For importing models from specific ML frameworks like PyTorch, see [PyTorch Integration](#5.1).

## Purpose and Scope

The external library integration system enables MLC to leverage existing optimized implementations from external compute libraries while maintaining the flexibility of the compilation pipeline. This includes:

- **DLPack Integration**: Standard tensor data exchange between MLC and external libraries
- **Registration Mechanisms**: Registering custom operators and external functions
- **Library Function Calling**: Invoking external library functions through `call_dps_packed` 
- **Custom Operator Integration**: Creating wrapper functions for external implementations

## DLPack Integration Pattern

DLPack provides a standard ABI for tensor data exchange between different frameworks and libraries. MLC uses DLPack to enable seamless data flow between compiled functions and external library calls.

```mermaid
graph TB
    subgraph "MLC Runtime Environment"
        VMExec["VirtualMachine Execution"]
        RelaxFunc["Relax Function"]
        TIRFunc["TensorIR Function"]
    end
    
    subgraph "External Library Space"
        ExtLib["External Compute Library"]
        LibFunc["Library Function"]
        OptImpl["Optimized Implementation"]
    end
    
    subgraph "Data Exchange Layer"
        DLPack["DLPack Tensor"]
        CallDPS["call_dps_packed"]
        RegFunc["Registered Function"]
    end
    
    VMExec --> RelaxFunc
    RelaxFunc --> CallDPS
    CallDPS --> DLPack
    DLPack --> LibFunc
    LibFunc --> OptImpl
    OptImpl --> ExtLib
    
    RegFunc --> CallDPS
    TIRFunc --> CallDPS
```

**MLC External Library Integration Architecture**

The integration follows a layered approach where MLC functions can call external libraries through registered functions that handle DLPack tensor conversion automatically.

Sources: [chapter_integration/index.md:1-517]()

## Registration Mechanisms

MLC provides registration mechanisms to bind external library functions into the compilation pipeline. This allows external implementations to be called alongside native TensorIR functions.

### Function Registration Pattern

External functions are registered with specific signatures and can be called through the `call_dps_packed` mechanism:

```mermaid
graph LR
    subgraph "Registration Flow"
        ExtFunc["External Function"]
        RegAPI["Registration API"] 
        FuncRegistry["Function Registry"]
        CallSite["call_dps_packed Call"]
    end
    
    subgraph "Type System"
        TensorSig["Tensor Signatures"]
        StructInfo["StructInfo"]
        TypeCheck["Type Checking"]
    end
    
    ExtFunc --> RegAPI
    RegAPI --> FuncRegistry
    FuncRegistry --> CallSite
    
    TensorSig --> TypeCheck
    StructInfo --> TypeCheck
    TypeCheck --> CallSite
```

**Function Registration and Type System Integration**

The registration system ensures that external functions integrate properly with MLC's type system and can be called with appropriate tensor signatures.

Sources: [chapter_integration/index.md:191-197]()

## Library Function Calling Patterns

MLC provides several patterns for calling external library functions, ranging from low-level `call_dps_packed` calls to high-level operator abstractions.

### TOPI Library Integration

The TVM Operator Inventory (TOPI) provides pre-optimized implementations that can be directly used in MLC compilation:

```mermaid
graph TB
    subgraph "TOPI Integration"
        TopiNN["topi.nn.dense"]
        TopiAdd["topi.add"] 
        TopiOps["Other TOPI Operations"]
    end
    
    subgraph "MLC BlockBuilder"
        BBEmitTE["bb.emit_te"]
        TEFunc["Tensor Expression"]
        CallDPS["call_dps_packed Generation"]
    end
    
    subgraph "Generated IR"
        RelaxCall["Relax Function Call"]
        TIRPrimFunc["TensorIR Primitive Function"]
    end
    
    TopiNN --> BBEmitTE
    TopiAdd --> BBEmitTE
    TopiOps --> BBEmitTE
    
    BBEmitTE --> TEFunc
    TEFunc --> CallDPS
    CallDPS --> RelaxCall
    CallDPS --> TIRPrimFunc
```

**TOPI Library Function Integration Flow**

TOPI functions are integrated through the `emit_te` API, which automatically generates the appropriate `call_dps_packed` calls and TensorIR primitive functions.

The integration pattern shows how external libraries like TOPI are called:

- `topi.nn.dense(x, w)` performs transposed matrix multiplication `x @ w.T`
- `topi.add` performs broadcast addition
- Functions are emitted via `bb.emit_te(topi.nn.dense, x, w)`

Sources: [chapter_integration/index.md:427-439]()

### High-Level Operator Abstraction

MLC also provides high-level operator abstractions through `relax.op` that can map to either library functions or TensorIR implementations:

```mermaid
graph TB
    subgraph "High-Level Operators"
        RelaxOpNN["relax.op.nn.relu"]
        RelaxOpLinear["relax.op.linear"] 
        RelaxOps["Other Relax Ops"]
    end
    
    subgraph "Implementation Backends"
        LibImpl["Library Implementation"]
        TIRImpl["TensorIR Implementation"]
        CustomImpl["Custom Implementation"]
    end
    
    subgraph "Lowering Process"
        OpLowering["Operator Lowering"]
        BackendSelect["Backend Selection"]
        CodeGen["Code Generation"]
    end
    
    RelaxOpNN --> OpLowering
    RelaxOpLinear --> OpLowering
    RelaxOps --> OpLowering
    
    OpLowering --> BackendSelect
    BackendSelect --> LibImpl
    BackendSelect --> TIRImpl
    BackendSelect --> CustomImpl
    
    LibImpl --> CodeGen
    TIRImpl --> CodeGen
    CustomImpl --> CodeGen
```

**High-Level Operator Lowering to External Libraries**

High-level operators provide an abstraction layer that can be lowered to different implementations, including external library functions, depending on the target and optimization requirements.

Sources: [chapter_integration/index.md:475-496]()

## Custom Operator Integration

For cases where standard library functions are not sufficient, MLC enables integration of completely custom external operators through tensor expression wrappers.

### Custom TE Function Pattern

Custom operators can be wrapped using tensor expressions and integrated into the compilation flow:

| Integration Level | API | Use Case | Example |
|------------------|-----|----------|---------|
| **Low-Level** | `te.compute` | Custom tensor operations | `te_matmul`, `te_relu` |
| **Library** | `topi.*` | Pre-optimized functions | `topi.nn.dense`, `topi.add` |
| **High-Level** | `relax.op.*` | Framework operators | `relax.op.nn.relu`, `relax.op.linear` |
| **External** | `call_dps_packed` | External library calls | Custom registered functions |

The tensor expression approach allows for flexible composition and optimization:

```python
def te_matmul(A: te.Tensor, B: te.Tensor) -> te.Tensor:
    assert A.shape[1] == B.shape[0]
    n = A.shape[0]
    m = B.shape[1]
    k = te.reduce_axis((0, A.shape[1]), name="k")
    return te.compute((n, m), lambda i, j: te.sum(A[i, k] * B[k, j], axis=k), name="matmul")
```

Sources: [chapter_integration/index.md:65-71](), [chapter_integration/index.md:88-90]()

## Function Mapping and Translation

The external library integration relies on mapping functions that translate between framework operations and MLC representations. This mapping system handles both function calls and module calls.

```mermaid
graph TB
    subgraph "Framework Operations"
        TorchMatmul["torch.matmul"]
        TorchReLU["torch.relu"]
        NNLinear["nn.Linear"]
        NNModule["nn.Module"]
    end
    
    subgraph "Mapping Functions"
        MapMatmul["map_matmul"]
        MapReLU["map_relu"]
        MapNNLinear["map_nn_linear"]
        MapNNReLU["map_nn_relu"]
    end
    
    subgraph "MLC Operations"
        TEMatmul["te_matmul"]
        TEReLU["te_relu"]
        TopiDense["topi.nn.dense"]
        TopiAdd["topi.add"]
    end
    
    subgraph "Translation System"
        CallFuncMap["call_function_map"]
        CallModMap["call_module_map"]
        FromFX["from_fx translator"]
    end
    
    TorchMatmul --> MapMatmul
    TorchReLU --> MapReLU
    NNLinear --> MapNNLinear
    NNModule --> MapNNReLU
    
    MapMatmul --> TEMatmul
    MapReLU --> TEReLU
    MapNNLinear --> TopiDense
    MapNNLinear --> TopiAdd
    
    CallFuncMap --> FromFX
    CallModMap --> FromFX
    MapMatmul --> CallFuncMap
    MapNNLinear --> CallModMap
```

**Framework Operation to MLC Translation System**

The mapping system provides a flexible way to translate operations from external frameworks into appropriate MLC representations, whether they are custom TE functions, TOPI library calls, or high-level Relax operators.

The translation system supports two types of mappings:

- **call_function_map**: Maps function calls like `torch.matmul` to MLC implementations
- **call_module_map**: Maps module calls like `nn.Linear` to MLC implementations

Sources: [chapter_integration/index.md:289-324](), [chapter_integration/index.md:329-346](), [chapter_integration/index.md:433-454]()

## Integration Best Practices

The MLC external library integration system provides multiple abstraction levels to maximize both performance and flexibility:

### Abstraction Level Selection

1. **High-Level Operators**: Use `relax.op.*` when available for maximum optimization opportunities
2. **Library Functions**: Use `topi.*` for proven optimized implementations  
3. **Custom TE**: Use `te.compute` for specialized operations not available in libraries
4. **Direct External**: Use `call_dps_packed` for direct external library integration

### Composition Strategy

The best results typically come from combining multiple abstraction levels:

- High-level ops for standard operations
- TOPI functions for optimized compute kernels  
- Custom TE functions for specialized operations
- Direct external calls for hardware-specific libraries

This layered approach allows the compilation system to choose the best implementation for each operation based on the target hardware and optimization constraints.

Sources: [chapter_integration/index.md:499-502]()

---

# Page: Documentation and Development

# Documentation and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_deploy.yaml](.github/workflows/build_deploy.yaml)
- [config.ini](config.ini)
- [static/update_site.py](static/update_site.py)

</details>



This page covers the MLC project's documentation system and development workflow, including the d2lbook documentation framework, configuration management, build processes, and automated deployment pipeline. This system transforms tutorial content into a comprehensive educational website.

For information about the technical content and structure of the educational materials themselves, see the individual chapter pages ([2](#2), [3](#3), [4](#4), [5](#5)). For the overall project architecture, see [Architecture Overview](#1.2).

## Documentation Framework Overview

The MLC project uses the d2lbook system as its documentation engine, which converts markdown files with embedded code into interactive educational content. The system generates both HTML websites and supports integration with platforms like Colab and SageMaker.

```mermaid
graph TB
    subgraph "Source Content"
        MarkdownFiles["*.md Files<br/>Chapter Content"]
        ConfigIni["config.ini<br/>Project Configuration"]
        StaticAssets["static/<br/>Images & Assets"]
    end
    
    subgraph "d2lbook System"
        D2LCore["d2lbook build<br/>Core Engine"]
        NotebookEval["Notebook Evaluation<br/>Code Execution"]
        SphinxBuild["Sphinx Generator<br/>HTML Output"]
    end
    
    subgraph "Build Output"
        BuildHTML["_build/html/<br/>Static Site"]
        BuildEval["_build/eval/<br/>Executed Notebooks"]
    end
    
    MarkdownFiles --> D2LCore
    ConfigIni --> D2LCore
    StaticAssets --> D2LCore
    
    D2LCore --> NotebookEval
    NotebookEval --> SphinxBuild
    SphinxBuild --> BuildHTML
    NotebookEval --> BuildEval
```

**d2lbook Documentation System Architecture**

Sources: [config.ini:1-230](), [.github/workflows/build_deploy.yaml:35-38]()

## Configuration Management

The project configuration is centralized in `config.ini`, which defines project metadata, build settings, HTML appearance, and deployment options across multiple sections.

### Project Configuration

| Configuration Section | Purpose | Key Settings |
|---|---|---|
| `[project]` | Basic project metadata | `name`, `title`, `author`, `release` |
| `[build]` | Build behavior and file processing | `notebooks`, `exclusions`, `resources` |
| `[html]` | Website appearance and navigation | `header_links`, `favicon`, `html_logo` |
| `[deploy]` | Deployment settings | `github_repo`, `s3_bucket` |

The project is configured with:
- **Name**: `mlc` ([config.ini:7]())
- **Title**: "Machine Learning Compiler" ([config.ini:11]())  
- **Notebook Processing**: All `*.md` files are evaluated as Jupyter notebooks ([config.ini:42]())
- **Resource Inclusion**: `img/` directory and `setup.py` are copied to build ([config.ini:60]())

```mermaid
graph LR
    subgraph "config.ini Sections"
        ProjectSection["[project]<br/>name=mlc<br/>title=Machine Learning Compiler<br/>author=Tianqi Chen, et al"]
        BuildSection["[build]<br/>notebooks=**/*.md<br/>eval_notebook=True<br/>resources=img/ setup.py"]
        HTMLSection["[html]<br/>header_links=Course,GitHub,中文版<br/>favicon=static/mlc-favicon.ico<br/>html_logo=static/mlc-logo-with-text-landscape.svg"]
    end
    
    subgraph "Build System"
        D2LBuild["d2lbook build html<br/>Process Configuration"]
    end
    
    ProjectSection --> D2LBuild
    BuildSection --> D2LBuild  
    HTMLSection --> D2LBuild
```

**Configuration Processing Flow**

Sources: [config.ini:7-11](), [config.ini:42-60](), [config.ini:93-101]()

## Build and Deployment Pipeline

The project uses GitHub Actions for automated building and deployment, orchestrated through a workflow that installs dependencies, builds content, and deploys to GitHub Pages.

### GitHub Actions Workflow

The build process is defined in `.github/workflows/build_deploy.yaml` and executes these stages:

1. **Environment Setup**: Creates conda environment from `static/build.yml`
2. **Dependency Installation**: Installs d2lbook and pandoc
3. **Build Execution**: Runs `d2lbook build html` to generate static site
4. **Site Deployment**: Uses `static/update_site.py` to deploy to `mlc-ai.github.io`

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        Trigger["Push to main<br/>Pull Request<br/>workflow_dispatch"]
        Setup["Setup Environment<br/>conda env from static/build.yml"]
        InstallDeps["Install Dependencies<br/>conda install pandoc<br/>pip install d2l-book"]
        BuildStep["Build Site<br/>d2lbook build html"]
        CheckoutSite["Checkout Target Site<br/>git clone mlc-ai.github.io"]
        DeployStep["Deploy Site<br/>python static/update_site.py"]
    end
    
    subgraph "Site Repository"
        TargetRepo["mlc-ai.github.io<br/>GitHub Pages Site"]
    end
    
    Trigger --> Setup
    Setup --> InstallDeps
    InstallDeps --> BuildStep
    BuildStep --> CheckoutSite
    CheckoutSite --> DeployStep
    DeployStep --> TargetRepo
```

**CI/CD Pipeline Flow**

Sources: [.github/workflows/build_deploy.yaml:20-54]()

### Site Update Mechanism

The `static/update_site.py` script handles the deployment process by synchronizing the built HTML content with the GitHub Pages repository.

**Key Functions**:
- **File Cleanup**: Removes existing files except those in `skip_list` ([static/update_site.py:15-23]())
- **Content Sync**: Copies `_build/html/*` to `mlc-ai.github.io` ([static/update_site.py:59]())
- **Git Operations**: Commits and pushes changes with timestamp ([static/update_site.py:60-68]())

The script preserves essential GitHub Pages files:
- `.nojekyll` - Disables Jekyll processing
- `CNAME` - Custom domain configuration
- `.gitignore` - Git ignore rules

```mermaid
graph TD
    subgraph "update_site.py Process"
        InitGit["git fetch<br/>git checkout -B main origin/main"]
        ListFiles["git ls-files<br/>Get current files"]
        RemoveFiles["Remove files<br/>(except skip_list)"]
        CopyContent["cp -rf _build/html/* mlc-ai.github.io"]
        CommitPush["git add --all<br/>git commit<br/>git push origin main"]
    end
    
    subgraph "Skip List Protection"
        SkipList["skip_list = {<br/>'models.html',<br/>'wheels.html',<br/>'.gitignore',<br/>'.nojekyll',<br/>'CNAME'<br/>}"]
    end
    
    SkipList --> RemoveFiles
    InitGit --> ListFiles
    ListFiles --> RemoveFiles
    RemoveFiles --> CopyContent
    CopyContent --> CommitPush
```

**Site Update Process**

Sources: [static/update_site.py:15-23](), [static/update_site.py:46-68]()

## Content Processing Pipeline

The d2lbook system processes markdown files through multiple stages, evaluating code blocks and generating both educational and executable formats.

### File Processing Rules

- **Included Files**: All `*.md` files are processed as notebooks ([config.ini:42]())
- **Excluded Files**: `README.md` is excluded from processing ([config.ini:53]())
- **Resource Files**: `img/` directory and `setup.py` are copied to build output ([config.ini:60]())
- **Evaluation**: Notebook evaluation is enabled by default ([config.ini:63]())

### Build Outputs

The build process generates multiple output formats:

| Output Directory | Content | Purpose |
|---|---|---|
| `_build/html/` | Static HTML website | GitHub Pages deployment |
| `_build/eval/` | Executed notebooks | Intermediate processing |
| `_build/rst/` | reStructuredText files | Sphinx processing |

```mermaid
flowchart LR
    subgraph "Source Files"
        ChapterMD["Chapter *.md Files<br/>Markdown with Code"]
        ImgAssets["img/ Directory<br/>Static Images"]
        SetupPy["setup.py<br/>Package Configuration"]
    end
    
    subgraph "d2lbook Processing"
        MarkdownParse["Markdown Parser<br/>Extract Code Blocks"]
        NotebookExec["Notebook Executor<br/>eval_notebook=True"]
        SphinxGen["Sphinx Generator<br/>HTML Output"]
    end
    
    subgraph "Build Outputs"
        HTMLOut["_build/html/<br/>Static Website"]
        EvalOut["_build/eval/<br/>Executed Notebooks"] 
        RSTOut["_build/rst/<br/>reStructuredText"]
    end
    
    ChapterMD --> MarkdownParse
    ImgAssets --> SphinxGen
    SetupPy --> SphinxGen
    
    MarkdownParse --> NotebookExec
    NotebookExec --> SphinxGen
    NotebookExec --> EvalOut
    SphinxGen --> HTMLOut
    SphinxGen --> RSTOut
```

**Content Processing Pipeline**

Sources: [config.ini:42-63](), [config.ini:67-70]()

## Development Workflow

The development workflow integrates content creation, automated testing, and deployment through a streamlined process that maintains both code quality and educational effectiveness.

### Contributor Workflow

1. **Content Development**: Authors write chapters as markdown files with embedded Python code
2. **Local Testing**: Use `d2lbook build html` to test content locally
3. **Pull Request**: Submit changes through GitHub pull requests
4. **Automated Testing**: GitHub Actions validates builds on all PRs
5. **Deployment**: Merges to main branch trigger automatic deployment to `mlc-ai.github.io`

### Authentication and Permissions

The deployment process uses:
- **GitHub Token**: `secrets.MLC_GITHUB_TOKEN` for repository access ([.github/workflows/build_deploy.yaml:42]())
- **Bot Account**: `mlc-bot` user for automated commits ([.github/workflows/build_deploy.yaml:46-47]())
- **Repository Access**: Write permissions to `mlc-ai/mlc-ai.github.io`

This system ensures that the MLC documentation remains current with the codebase while providing a robust educational resource for understanding machine learning compilation concepts.

Sources: [.github/workflows/build_deploy.yaml:40-54](), [static/update_site.py:26-72]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.ini](config.ini)
- [static/build.yml](static/build.yml)

</details>



This document explains the d2lbook-based documentation system used in the MLC repository. It covers the configuration, build process, and output generation that transforms markdown content into comprehensive educational materials. For information about the development workflow and deployment processes, see [Development Workflow](#6.2).

## System Purpose

The documentation system serves as the foundation for creating educational content about Machine Learning Compilation. It transforms markdown files containing executable code examples into multiple output formats including HTML websites, PDFs, and interactive notebooks. The system is built on d2lbook, a specialized tool designed for creating technical books with executable code.

## d2lbook Architecture Overview

The documentation system is centered around the d2lbook framework, which processes markdown files as executable notebooks and generates multiple output formats.

```mermaid
graph TB
    subgraph "Input Sources"
        ConfigFile["config.ini<br/>Project Configuration"]
        MarkdownFiles["**/*.md<br/>Markdown Notebooks"]
        StaticAssets["img/<br/>Static Resources"]
        BuildDeps["static/build.yml<br/>Dependencies"]
    end
    
    subgraph "d2lbook Processing Engine"
        Parser["d2lbook Parser<br/>Markdown to Notebook"]
        Evaluator["Code Evaluator<br/>Execute Notebooks"]
        Transformer["Format Transformer<br/>Multi-output Generation"]
    end
    
    subgraph "Build Outputs"
        HTMLSite["HTML Website<br/>mlc.ai/zh"]
        PDFBook["PDF Book<br/>mlc.pdf"]
        NotebookFiles["Jupyter Notebooks<br/>.ipynb files"]
        EvalOutput["_build/eval<br/>Execution Results"]
    end
    
    ConfigFile --> Parser
    MarkdownFiles --> Parser
    StaticAssets --> Transformer
    BuildDeps --> Evaluator
    
    Parser --> Evaluator
    Evaluator --> Transformer
    Transformer --> HTMLSite
    Transformer --> PDFBook
    Transformer --> NotebookFiles
    Evaluator --> EvalOutput
    
    style ConfigFile fill:#f9f9f9
    style d2lbook fill:#f0f0f0
    style HTMLSite fill:#f9f9f9
```

**d2lbook System Architecture**

This diagram shows how the d2lbook system processes input files through multiple stages to generate various output formats. The system treats markdown files as executable notebooks, evaluating code blocks and generating results.

Sources: [config.ini:1-230](), [static/build.yml:1-7]()

## Configuration System

The documentation system is controlled by the `config.ini` file, which defines project metadata, build settings, and output configurations across multiple sections.

### Project Configuration

| Setting | Value | Purpose |
|---------|--------|---------|
| `name` | `mlc` | Package and PDF filename |
| `title` | `Machine Learing Compiler` | Display title |
| `author` | `Tianqi Chen, Siyuan Feng, Ruihang Lai, Hongyi Jin` | Author attribution |
| `release` | `0.0.1` | Current version |
| `lang` | `en` | Primary language |

Sources: [config.ini:3-23]()

### Build Configuration

The build section controls how d2lbook processes source files:

```mermaid
flowchart TD
    subgraph "Source Processing"
        SourceDir["source_dir = .<br/>Root Directory"]
        NotebookPattern["notebooks = **/*.md<br/>All Markdown Files"]
        Exclusions["exclusions = README.md<br/>Skip Files"]
    end
    
    subgraph "Processing Pipeline"
        Evaluation["eval_notebook = True<br/>Execute Code Blocks"]
        Resources["resources = img/ setup.py<br/>Copy Static Files"]
        OutputDir["output_dir = _build<br/>Build Directory"]
    end
    
    subgraph "Quality Control"
        WarningHandling["warning_is_error = False<br/>Error Tolerance"]
        Dependencies["dependencies =<br/>Rebuild Triggers"]
    end
    
    SourceDir --> Evaluation
    NotebookPattern --> Evaluation
    Exclusions --> Evaluation
    Evaluation --> Resources
    Resources --> OutputDir
    WarningHandling --> OutputDir
    Dependencies --> OutputDir
```

**Build Configuration Flow**

The build system processes all markdown files as executable notebooks, evaluates code blocks, and copies resources to the output directory.

Sources: [config.ini:35-74]()

## Output Generation

The system generates multiple output formats, each with specific configuration requirements.

### HTML Generation

The HTML output creates a website with navigation and branding:

```mermaid
graph LR
    subgraph "HTML Configuration"
        HeaderLinks["header_links<br/>Course, GitHub, 中文版"]
        Favicon["favicon<br/>static/mlc-favicon.ico"]
        Logo["html_logo<br/>static/mlc-logo-with-text-landscape.svg"]
    end
    
    subgraph "HTML Output"
        WebsitePages["HTML Pages<br/>Interactive Content"]
        Navigation["Navigation Bar<br/>External Links"]
        Branding["Visual Identity<br/>Logos and Icons"]
    end
    
    HeaderLinks --> Navigation
    Favicon --> Branding
    Logo --> Branding
    Navigation --> WebsitePages
    Branding --> WebsitePages
```

**HTML Output Configuration**

The HTML configuration includes navigation links to the MLC course, GitHub repository, and Chinese version of the documentation.

Sources: [config.ini:88-107]()

### PDF Generation

The PDF section configures font settings and LaTeX processing:

| Font Type | Default | Configuration Option |
|-----------|---------|---------------------|
| Main Font | `FreeSerif` | `main_font` |
| Sans Font | `FreeSans` | `sans_font` |
| Mono Font | `FreeMono` | `mono_font` |

Sources: [config.ini:109-137]()

## Integration Points

The documentation system integrates with several external platforms and services:

```mermaid
flowchart TB
    subgraph "Documentation Core"
        D2LBook["d2lbook System<br/>Core Engine"]
        BuildOutput["_build/<br/>Generated Content"]
    end
    
    subgraph "Platform Integrations"
        ColabIntegration["[colab] Section<br/>Google Colab Support"]
        SageMakerIntegration["[sagemaker] Section<br/>AWS SageMaker Support"]
        SlidesIntegration["[slides] Section<br/>Presentation Generation"]
    end
    
    subgraph "Deployment Targets"
        GitHubPages["GitHub Pages<br/>Web Hosting"]
        S3Bucket["S3 Bucket<br/>File Storage"]
        Analytics["Google Analytics<br/>Usage Tracking"]
    end
    
    D2LBook --> BuildOutput
    BuildOutput --> ColabIntegration
    BuildOutput --> SageMakerIntegration  
    BuildOutput --> SlidesIntegration
    ColabIntegration --> GitHubPages
    SageMakerIntegration --> S3Bucket
    SlidesIntegration --> Analytics
```

**Platform Integration Architecture**

The documentation system supports multiple deployment platforms, each with specific configuration sections in `config.ini`.

Sources: [config.ini:159-230]()

## Build Dependencies

The build process requires specific Python packages and dependencies:

```mermaid
graph TD
    subgraph "Runtime Environment"
        PythonVersion["python=3.8<br/>Base Runtime"]
        PipManager["pip<br/>Package Manager"]
    end
    
    subgraph "Core Dependencies"
        D2LPackage["d2l<br/>Documentation Framework"]
        MLCPackage["mlc-ai-nightly<br/>MLC Compiler"]
        WheelSource["-f https://mlc.ai/wheels<br/>Package Index"]
    end
    
    PythonVersion --> PipManager
    PipManager --> D2LPackage
    PipManager --> MLCPackage
    MLCPackage --> WheelSource
```

**Build Dependencies Structure**

The build environment requires Python 3.8, the d2l documentation framework, and nightly builds of the MLC compiler from the MLC wheels repository.

Sources: [static/build.yml:1-7]()

## File Organization

The documentation system follows a structured approach to organizing content and build outputs:

| Directory/File | Purpose | Configuration |
|---------------|---------|---------------|
| `config.ini` | Main configuration | Project settings |
| `**/*.md` | Source notebooks | `notebooks` pattern |
| `img/` | Static images | `resources` setting |
| `setup.py` | Package setup | `resources` setting |
| `_build/` | Build outputs | `output_dir` setting |
| `_build/eval` | Execution results | Evaluation output |

The system treats the entire repository root as the source directory and processes all markdown files as executable notebooks, excluding only `README.md` from the build process.

Sources: [config.ini:42-70]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_deploy.yaml](.github/workflows/build_deploy.yaml)
- [static/mlc-favicon.ico](static/mlc-favicon.ico)
- [static/mlc-favicon.svg](static/mlc-favicon.svg)
- [static/mlc-logo-with-text-landscape.svg](static/mlc-logo-with-text-landscape.svg)
- [static/mlc-logo-with-text-potrait.svg](static/mlc-logo-with-text-potrait.svg)
- [static/mlc-logo.svg](static/mlc-logo.svg)
- [static/update_site.py](static/update_site.py)

</details>



This document covers the build and deployment processes for the MLC documentation system, including GitHub Actions automation, site generation workflows, and static asset management. The workflow transforms the tutorial content into a published website through automated CI/CD pipelines.

For information about the documentation content structure and d2lbook system configuration, see [Documentation System](#6.1).

## Overview

The MLC development workflow implements a continuous integration and deployment pipeline that automatically builds and publishes documentation changes. The system uses GitHub Actions to orchestrate the build process, d2lbook to generate HTML content, and custom deployment scripts to publish to GitHub Pages.

```mermaid
flowchart TD
    subgraph "Development Process"
        PR["Pull Request"] --> Review["Code Review"]
        Review --> Merge["Merge to main"]
        Push["Direct Push to main"] --> Trigger["GitHub Actions Trigger"]
        Merge --> Trigger
    end
    
    subgraph "CI/CD Pipeline"
        Trigger --> BuildJob["Build Job (Ubuntu)"]
        BuildJob --> D2LBuild["d2lbook build html"]
        D2LBuild --> HTMLOutput["_build/html/"]
    end
    
    subgraph "Deployment Process" 
        HTMLOutput --> SiteCheckout["Clone mlc-ai.github.io"]
        SiteCheckout --> UpdateScript["static/update_site.py"]
        UpdateScript --> GitPush["Git Push to GitHub Pages"]
        GitPush --> LiveSite["https://mlc-ai.github.io"]
    end
    
    style BuildJob fill:#f9f9f9
    style UpdateScript fill:#f9f9f9
    style LiveSite fill:#e1f5fe
```

**Build and Deployment Flow**

Sources: [.github/workflows/build_deploy.yaml:1-54](), [static/update_site.py:1-73]()

## GitHub Actions CI/CD Pipeline

The automated build and deployment process is orchestrated by the `build_deploy.yaml` workflow, which handles both continuous integration for pull requests and continuous deployment for main branch changes.

### Workflow Configuration

The GitHub Actions workflow is triggered by three events:
- Push to main branch
- Pull requests to main branch  
- Manual workflow dispatch

```mermaid
flowchart LR
    subgraph "Trigger Events"
        PushMain["push: main"]
        PRMain["pull_request: main"] 
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build Environment"
        Ubuntu["runs-on: ubuntu-latest"]
        CondaEnv["conda env: mlc"]
        BuildYML["environment-file: static/build.yml"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        SetupConda["conda-incubator/setup-miniconda@v2"]
        InstallDeps["pip install d2l-book"]
        D2LBuild["d2lbook build html"]
    end
    
    PushMain --> Ubuntu
    PRMain --> Ubuntu
    Manual --> Ubuntu
    Ubuntu --> CondaEnv
    CondaEnv --> BuildYML
    BuildYML --> Checkout
    Checkout --> SetupConda
    SetupConda --> InstallDeps
    InstallDeps --> D2LBuild
```

**GitHub Actions Pipeline Architecture**

The build job uses a conda environment specified in `static/build.yml` and installs d2l-book from the official repository. The workflow includes conditional deployment steps that only execute on main branch pushes.

Sources: [.github/workflows/build_deploy.yaml:4-12](), [.github/workflows/build_deploy.yaml:20-38]()

### Deployment Authentication

For main branch deployments, the workflow uses the `MLC_GITHUB_TOKEN` secret to authenticate with the `mlc-ai.github.io` repository. The deployment process configures git credentials for the `mlc-bot` user.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        MainBranch["github.ref == 'refs/heads/main'"] --> CheckToken["GITHUB_TOKEN secret"]
        CheckToken --> GitClone["git clone mlc-ai.github.io"]
        GitClone --> GitConfig["git config mlc-bot"]
        GitConfig --> UpdateSite["python static/update_site.py"]
    end
    
    style MainBranch fill:#f9f9f9
    style CheckToken fill:#fff3e0
    style UpdateSite fill:#e8f5e8
```

**Deployment Authentication Process**

Sources: [.github/workflows/build_deploy.yaml:40-54](), [.github/workflows/build_deploy.yaml:46-47]()

## Site Generation and Deployment Process

The `update_site.py` script handles the deployment of built HTML content to the GitHub Pages repository. This script implements a complete site update workflow with file management and git operations.

### Update Script Architecture

The deployment script performs several key operations:

1. **Git Repository Management**: Fetches and checks out the main branch of the target repository
2. **File Cleanup**: Removes existing files while preserving essential GitHub Pages files  
3. **Content Deployment**: Copies new HTML content from the build directory
4. **Git Operations**: Commits and pushes changes to trigger GitHub Pages rebuild

```mermaid
flowchart TD
    subgraph "update_site.py Process"
        Args["Parse Arguments"] --> GitFetch["git fetch origin"]
        GitFetch --> GitCheckout["git checkout -B main origin/main"]
        GitCheckout --> ListFiles["git ls-files"]
        ListFiles --> FilterSkip["Filter skip_list files"]
        FilterSkip --> RemoveFiles["rm -rf existing files"]
        RemoveFiles --> CopyContent["cp -rf _build/html/* target/"]
        CopyContent --> GitAdd["git add --all"]
        GitAdd --> GitCommit["git commit with timestamp"]
        GitCommit --> GitPush["git push origin main"]
    end
    
    subgraph "Configuration"
        SkipList["skip_list: [models.html, wheels.html, .gitignore, .nojekyll, CNAME]"]
        DefaultPaths["site-path: mlc-ai.github.io, source-path: _build/html"]
    end
    
    Args --> SkipList
    Args --> DefaultPaths
```

**Site Update Script Flow**

Sources: [static/update_site.py:26-72](), [static/update_site.py:15-23]()

### File Management Strategy

The script maintains a skip list to preserve critical GitHub Pages configuration files during deployment:

| File | Purpose |
|------|---------|
| `.gitignore` | Git ignore rules |
| `.nojekyll` | Disables Jekyll processing |
| `CNAME` | Custom domain configuration |
| `models.html` | Persistent model listing |
| `wheels.html` | Package distribution page |

The `run_cmd` function provides error handling for all git operations and captures output for debugging.

Sources: [static/update_site.py:15-23](), [static/update_site.py:35-44]()

## Static Asset Management

The project maintains various brand assets and static files that are integrated into the generated documentation. These assets include logos, favicons, and other visual elements.

### Brand Assets

The static asset collection includes multiple logo variations and formats:

```mermaid
flowchart LR
    subgraph "Logo Assets"
        SVGLogo["mlc-logo.svg"] 
        FaviconSVG["mlc-favicon.svg"]
        FaviconICO["mlc-favicon.ico"]
        TextPortrait["mlc-logo-with-text-potrait.svg"]
        TextLandscape["mlc-logo-with-text-landscape.svg"]
    end
    
    subgraph "Asset Usage"
        DocSite["Documentation Website"]
        BrowserTab["Browser Favicon"]
        PrintMaterials["Print Materials"]
    end
    
    SVGLogo --> DocSite
    FaviconSVG --> BrowserTab
    FaviconICO --> BrowserTab
    TextPortrait --> PrintMaterials
    TextLandscape --> PrintMaterials
```

**Static Asset Organization**

All static assets follow the MLC brand guidelines with consistent color schemes using `#062578` (dark blue) as the primary brand color. The assets are stored in the `static/` directory and referenced by the documentation build system.

Sources: [static/mlc-logo.svg:45-48](), [static/mlc-favicon.svg:22-25](), [static/mlc-logo-with-text-potrait.svg:45-51]()

### Asset Integration

The favicon assets are provided in both SVG and ICO formats to ensure compatibility across different browsers and platforms. The SVG format allows for scalable rendering while the ICO format provides fallback support for older browsers.

Sources: [static/mlc-favicon.ico:1-10](), [static/mlc-favicon.svg:1-47]()

## Build Configuration and Dependencies

The development workflow relies on conda environment management and specific package versions to ensure consistent builds across different environments.

### Environment Setup

The build process uses conda for dependency management with the environment configuration specified in `static/build.yml`. Key dependencies include:
- **pandoc**: Document format conversion
- **d2l-book**: Documentation generation system (installed via pip)

The workflow installs d2l-book directly from the GitHub repository to ensure the latest features are available.

```mermaid
flowchart TD
    subgraph "Dependency Management"
        BuildYML["static/build.yml"] --> CondaEnv["conda env: mlc"]
        CondaEnv --> InstallPandoc["conda install pandoc"]
        InstallPandoc --> InstallD2L["pip install git+https://github.com/d2l-ai/d2l-book"]
    end
    
    subgraph "Build Process"
        InstallD2L --> D2LBuild["d2lbook build html"]
        D2LBuild --> HTMLOutput["_build/html/ directory"]
    end
    
    style CondaEnv fill:#f9f9f9
    style D2LBuild fill:#e8f5e8
```

**Build Dependency Chain**

Sources: [.github/workflows/build_deploy.yaml:24-38](), [.github/workflows/build_deploy.yaml:33-35]()

The workflow ensures reproducible builds by using specific action versions (`actions/checkout@v2`, `conda-incubator/setup-miniconda@v2`) and maintaining consistent shell environments with `bash -l {0}` for conda activation.

Sources: [.github/workflows/build_deploy.yaml:16-18](), [.github/workflows/build_deploy.yaml:21-27]()