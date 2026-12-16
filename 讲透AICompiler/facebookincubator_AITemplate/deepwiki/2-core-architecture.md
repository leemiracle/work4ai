<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/codegen.py](python/aitemplate/backend/codegen.py)
- [python/aitemplate/backend/main_templates.py](python/aitemplate/backend/main_templates.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/compiler/base.py](python/aitemplate/compiler/base.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/model.py](python/aitemplate/compiler/model.py)
- [python/aitemplate/compiler/transform/constant_folding.py](python/aitemplate/compiler/transform/constant_folding.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [static/csrc/model_container.cpp](static/csrc/model_container.cpp)
- [static/csrc/model_interface.cpp](static/csrc/model_interface.cpp)
- [static/include/model_container.h](static/include/model_container.h)
- [static/include/model_interface.h](static/include/model_interface.h)
- [tests/unittest/backend/test_model_api.py](tests/unittest/backend/test_model_api.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)

</details>



AITemplate (AIT) is a Python framework for AI model inference acceleration that generates high-performance tensor operation code for multiple hardware targets. This document covers the fundamental components, compilation pipeline, and runtime system of AITemplate, explaining how these elements work together to transform AI models into optimized executables.

For information about converting PyTorch models to AITemplate format, see [FX2AIT: PyTorch to AITemplate](#3).

## Fundamental Data Structures

AITemplate's core architecture is built around several key abstractions that represent a computational graph:

```mermaid
classDiagram
    class Node {
        +_attrs: Dict
        +pseudo_code()
    }
    
    class IntVar {
        +values: List[int]
        +symbolic_value
        +lower_bound()
        +upper_bound()
    }
    
    class IntImm {
        +value: int
    }
    
    class JaggedIntVar {
        +batch_dim: IntVar
        +jagged_dims: List[JaggedDim]
        +total_length: IntVar
        +offsets_type: str
    }
    
    class JaggedDim {
        +min_value: IntVar
        +max_value: IntVar
        +offsets: Tensor
    }
    
    class Tensor {
        +shape: List[IntVar]
        +dtype: str
        +src_ops: Set[Operator]
        +dst_ops: Set[Operator]
        +is_input: bool
        +is_output: bool
        +is_view_of: Tensor
        +is_param: bool
    }
    
    class Operator {
        +inputs: List[Tensor]
        +outputs: List[Tensor]
        +_infer_shapes()
        +gen_function()
        +profile()
    }
    
    Node <|-- IntVar
    Node <|-- Tensor
    Node <|-- Operator
    IntVar <|-- IntImm
    IntVar <|-- JaggedIntVar
    
    Tensor --> IntVar : shape contains
    Tensor --> Operator : references via src_ops/dst_ops
    Operator --> Tensor : produces and consumes
    JaggedIntVar --> JaggedDim : contains
```

### Node

`Node` is the abstract base class for all major components in AITemplate. It provides a container for attributes via the `_attrs` dictionary, which stores metadata such as names, relationships, and properties specific to subclasses.

Sources: [python/aitemplate/compiler/base.py:48-86]()

### IntVar and IntImm

AITemplate handles dynamic dimensions through two key classes:

- `IntVar`: Represents a dynamic dimension with a range of possible values
- `IntImm`: A special case of `IntVar` for static dimensions with a single value

These classes enable the system to reason about tensor shapes that may change at runtime, supporting both compile-time optimizations and run-time shape inference.

Sources: [python/aitemplate/compiler/base.py:89-376](), [tests/unittest/compiler/test_symbolic.py:26-42]()

### Tensor

The `Tensor` class represents a multi-dimensional array with attributes including:

- Shape: A list of `IntVar`/`IntImm` dimensions
- Data type: Specified as a string (e.g., "float16")
- Connectivity: References to source and destination operators
- Input/output flags: Indicates graph boundaries
- View relationships: Links to original tensors for views

Tensors form the nodes of the computation graph and store data that flows between operations.

Sources: [python/aitemplate/compiler/base.py:733-989]()

### Operator

The `Operator` class defines the operations that transform tensors. Key capabilities include:

- Shape inference: Determining output shapes from inputs
- Code generation: Producing C++ implementations
- Profiling: Measuring and selecting efficient implementations

Operators form the edges of the computation graph, defining transformations between tensors.

Sources: [python/aitemplate/compiler/base.py:1026-1229]()

## Compilation Pipeline

AITemplate uses a multi-stage compilation process to transform computational graphs into optimized code:

```mermaid
flowchart LR
    Input["Input Graph"] --> Topological["Topological Sort"]
    Topological --> BindConst["Bind Constants"]
    BindConst --> RemoveNoOps["Remove No-Ops"]
    RemoveNoOps --> NameGraph["Name Graph"]
    NameGraph --> MarkParam["Mark Parameter Tensors"]
    MarkParam --> OptimizeGraph["Optimize Graph"]
    OptimizeGraph --> MarkViews["Mark Special Views"]
    MarkViews --> RefineGraph["Refine Graph"]
    RefineGraph --> Profiling["Operation Profiling"]
    Profiling --> ConstFolding["Constant Folding"]
    ConstFolding --> MemPlanning["Memory Planning"]
    MemPlanning --> CodeGen["Code Generation"]
    CodeGen --> BuildLib["Build Library"]
    
    subgraph "Graph Optimization"
        OptimizeGraph
    end
    
    subgraph "Code Generation"
        CodeGen --> FunctionSrc["Generate Function Sources"]
        CodeGen --> ModelSrc["Generate Model Container"]
    end
```

### Graph Transformation Passes

AITemplate applies a series of transformations to optimize the computation graph:

1. **Topological Sort**: Arranges nodes in execution order
2. **Bind Constants**: Associates constant values with tensors
3. **Remove Unused Ops/No-Ops**: Eliminates unnecessary operations
4. **Name Graph**: Assigns unique C-compatible names to tensors and operators
5. **Optimize Graph**: Applies fusion and other optimizations
6. **Mark Special Views**: Identifies tensor views for memory optimization
7. **Refine Graph**: Finalizes the optimized graph structure

Sources: [python/aitemplate/compiler/compiler.py:149-312](), [python/aitemplate/compiler/transform/name_graph.py:64-150]()

### Profiling System

The profiling system selects the most efficient implementation for each operation by measuring the performance of different kernel variants:

1. Generates profiler code for each operation
2. Compiles and executes profilers on target hardware
3. Records execution times for each variant
4. Selects the best-performing implementation

This approach allows AITemplate to make empirical, data-driven decisions about code generation.

Sources: [python/aitemplate/compiler/transform/profile.py:55-130](), [python/aitemplate/backend/profiler_runner.py:151-227]()

### Constant Folding

Constant folding evaluates operations with constant inputs at compile time:

1. Extracts a subgraph of operations with only constant inputs
2. Compiles and executes this subgraph
3. Replaces the evaluated operations with their results in the main graph

This optimization reduces runtime computation by pre-computing constant expressions.

Sources: [python/aitemplate/compiler/transform/constant_folding.py:125-317]()

### Memory Planning

Memory planning optimizes memory usage by:

1. Analyzing tensor lifetimes across the computation graph
2. Allocating overlapping memory regions for tensors with non-overlapping lifetimes
3. Planning workspace memory for temporary buffers

This minimizes memory footprint while ensuring correctness.

Sources: [python/aitemplate/compiler/compiler.py:304-308]()

## Code Generation

AITemplate generates C++ code from the optimized computation graph in several components:

```mermaid
flowchart TD
    Graph["Optimized Graph"] --> GenFunctions["Generate Function Sources"]
    Graph --> GenModelCont["Generate Model Container"]
    
    GenFunctions --> FunctionSrcs["Function Source Files"]
    GenModelCont --> ModelHeader["Model Container Header"]
    
    FunctionSrcs --> CompileEngine["Compilation Engine"]
    ModelHeader --> CompileEngine
    
    CompileEngine --> CompiledLib["Compiled Library (.so)"]
    
    subgraph "Generated Code Structure"
        CompiledLib --> ModelClass["Model Class"]
        CompiledLib --> ModelContainer["ModelContainer Class"]
        CompiledLib --> Interface["C API Interface"]
        
        ModelContainer --> ModelPool["Model Instance Pool"]
        ModelContainer --> ConstantMgmt["Constant Management"]
        
        ModelClass --> RunImpl["Run Implementation"]
        ModelClass --> MemoryMgmt["Memory Management"]
    end
```

### Function Source Generation

For each operation in the graph, AITemplate generates C++ implementation code:

1. Calls `gen_function()` on each operator
2. Writes function sources to separate files
3. Maps tensor names to memory locations
4. Handles inputs/outputs and internal state

Sources: [python/aitemplate/backend/codegen.py:95-129]()

### Model Container Generation

The Model Container orchestrates execution and memory management:

1. Declares tensor variables and their dimensions
2. Sets up input/output bindings
3. Sequences operation function calls
4. Manages constant data
5. Handles synchronization and streams

Sources: [python/aitemplate/backend/codegen.py:324-422](), [python/aitemplate/backend/main_templates.py:21-318]()

## Runtime Architecture

The AITemplate runtime consists of a C++ implementation with Python bindings:

```mermaid
flowchart TD
    PyAPI["Python API"] --> ModelClass["Model Class"]
    ModelClass --> ModelContainer["ModelContainer"]
    ModelContainer --> Runtime["AIT Runtime"]
    
    PyAPI --> Compile["compile_model()"]
    Compile --> GeneratedCode["Generated Code"]
    GeneratedCode --> SharedLib["Shared Library (.so)"]
    
    subgraph "Runtime Execution"
        ModelContainer --> Models["Model Instances"]
        ModelContainer --> Constants["Constants Buffer"]
        ModelContainer --> FoldConst["Constant Folder"]
        
        Models --> MemoryMgmt["Memory Management"]
        Models --> Execution["Kernel Execution"]
        Models --> Synchronization["Stream Synchronization"]
    end
    
    subgraph "Python Interface"
        ModelClass --> RunWithTensors["Run with Tensors"]
        ModelClass --> SetConstant["Set Constants"]
        ModelClass --> Profile["Profile Execution"]
    end
```

### ModelContainer and Model Classes

The runtime is organized into two primary classes:

1. **ModelContainer**: Manages a pool of Model instances and constant memory
   - Handles concurrency through multiple Model instances
   - Manages constant data and double buffering
   - Provides API for setting constants and running inference

2. **Model**: Performs actual inference operations
   - Manages memory for intermediate tensors
   - Executes operation kernels in sequence
   - Handles stream synchronization

Sources: [static/include/model_container.h:154-203](), [static/csrc/model_container.cpp:43-104](), [python/aitemplate/backend/main_templates.py:53-117]()

### Memory Management

AITemplate uses a layered approach to memory management:

1. **Model Blob**: Contiguous memory for all internal tensors
2. **Workspace**: Temporary memory for operations
3. **Constants**: Shared memory for constant tensors
4. **External Memory**: User-provided memory for inputs and outputs

Double buffering enables concurrent execution and constant updates.

Sources: [python/aitemplate/backend/codegen.py:425-452](), [static/csrc/model_container.cpp:211-223]()

### Execution Model

The runtime execution model supports:

1. **Synchronous Execution**: Blocks until completion
2. **Asynchronous Execution**: Returns immediately, synchronizes later
3. **Stream Customization**: Runs on user-provided CUDA/HIP streams
4. **Graph Mode**: Optional CUDA graph capture for improved performance
5. **Multi-threaded Execution**: Parallel inference across multiple models

Sources: [static/include/model_interface.h:195-214](), [python/aitemplate/compiler/model.py:460-483]()

## Integration with Python

AITemplate provides a Python interface through the `Model` class:

1. **Construction**: Loads compiled model from shared library
2. **Execution**: Runs inference with PyTorch tensors
3. **Profiling**: Measures per-operation performance
4. **Constants**: Sets and manages constant tensors

The Python interface uses ctypes to interact with the C++ implementation.

Sources: [python/aitemplate/compiler/model.py:173-201](), [python/aitemplate/compiler/model.py:460-483]()

## Conclusion

AITemplate's core architecture is designed around the principles of:

1. **Flexibility**: Supporting dynamic shapes and multiple hardware targets
2. **Performance**: Empirical profiling and specialized code generation
3. **Memory Efficiency**: Careful planning and buffer reuse
4. **Usability**: Integration with popular frameworks like PyTorch

This architecture enables efficient inference for complex AI models across different hardware backends.

---

