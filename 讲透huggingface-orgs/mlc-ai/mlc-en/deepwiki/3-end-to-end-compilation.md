<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 3 End-to-End Compilation · fetched 2026-11-18 -->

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

