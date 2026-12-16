<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 6 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/ad/_ad.py](python/taichi/ad/_ad.py)
- [python/taichi/aot/module.py](python/taichi/aot/module.py)
- [python/taichi/aot/utils.py](python/taichi/aot/utils.py)
- [python/taichi/graph/_graph.py](python/taichi/graph/_graph.py)
- [python/taichi/types/compound_types.py](python/taichi/types/compound_types.py)
- [python/taichi/types/ndarray_type.py](python/taichi/types/ndarray_type.py)
- [taichi/aot/graph_data.cpp](taichi/aot/graph_data.cpp)
- [taichi/aot/graph_data.h](taichi/aot/graph_data.h)
- [taichi/aot/module_data.h](taichi/aot/module_data.h)
- [taichi/program/graph_builder.cpp](taichi/program/graph_builder.cpp)
- [taichi/program/graph_builder.h](taichi/program/graph_builder.h)
- [taichi/transforms/auto_diff.cpp](taichi/transforms/auto_diff.cpp)
- [taichi/transforms/reverse_segments.cpp](taichi/transforms/reverse_segments.cpp)
- [tests/cpp/program/graph_test.cpp](tests/cpp/program/graph_test.cpp)
- [tests/python/test_ad_atomic_fwd.py](tests/python/test_ad_atomic_fwd.py)
- [tests/python/test_ad_basics_fwd.py](tests/python/test_ad_basics_fwd.py)
- [tests/python/test_ad_for.py](tests/python/test_ad_for.py)
- [tests/python/test_ad_for_fwd.py](tests/python/test_ad_for_fwd.py)
- [tests/python/test_ad_global_data_access_rule_checker.py](tests/python/test_ad_global_data_access_rule_checker.py)
- [tests/python/test_ad_if_fwd.py](tests/python/test_ad_if_fwd.py)
- [tests/python/test_ad_ndarray.py](tests/python/test_ad_ndarray.py)
- [tests/python/test_aot.py](tests/python/test_aot.py)
- [tests/python/test_deprecation.py](tests/python/test_deprecation.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_graph.py](tests/python/test_graph.py)

</details>



This page documents advanced features in the Taichi programming language that extend its core functionality. These features enable sophisticated programming paradigms, deployment options, and specialized computational techniques. For information about core language features like fields and kernels, see [Core Language Features](#2).

## Automatic Differentiation

Taichi provides a robust automatic differentiation (AD) system that enables differentiable programming for applications like physical simulation, machine learning, and optimization. The AD system supports both reverse-mode (backward) and forward-mode differentiation.

```mermaid
graph TD
    subgraph "User Interface"
        UserCode["User Code"] --> Tape["ti.ad.Tape Context Manager"]
        UserCode --> FwdMode["ti.ad.FwdMode Context Manager"]
    end
    
    subgraph "AD Modes"
        Tape --> ReverseModeAD["Reverse-mode AD"]
        FwdMode --> ForwardModeAD["Forward-mode AD"]
    end
    
    subgraph "Reverse-mode Components"
        ReverseModeAD --> AdStack["AD Stack"]
        ReverseModeAD --> GradientClear["clear_all_gradients()"]
        ReverseModeAD --> KernelCapture["target_tape.insert()"]
        ReverseModeAD --> GradientEval["tape.grad()"]
    end
    
    subgraph "Forward-mode Components"
        ForwardModeAD --> DualNumbers["Dual Numbers"]
        ForwardModeAD --> SeedValues["param.dual[None] = seed"]
        ForwardModeAD --> ForwardProp["AutodiffMode.FORWARD"]
    end
    
    subgraph "IR Transformation"
        AdStack --> ReplaceLocalVarWithStacks["ReplaceLocalVarWithStacks"]
        AdStack --> PromoteSSA["PromoteSSA2LocalVar"]
        ReverseModeAD --> IBs["IdentifyIndependentBlocks"]
        IBs --> MakeAdjoint["MakeAdjoint"]
    end
    
    subgraph "Runtime Features"
        GradientEval --> ReverseOrder["Execute Kernels in Reverse Order"]
        GradientEval --> GradKernels["Call func.grad()"]
        ReverseModeAD --> GradReplaced["grad_replaced/grad_for"]
        ReverseModeAD --> GradChecker["GradChecker"]
        ReverseModeAD --> Validation["Validation Mode"]
    end
```

### Reverse-mode Differentiation

Reverse-mode AD (also known as backpropagation) is implemented using the `Tape` context manager, which tracks operations and computes gradients by propagating derivatives backward from outputs to inputs.

```python
with ti.ad.Tape(loss=loss_field):
    forward_kernel()
# Gradients are automatically computed when exiting the context
```

The `Tape` context manager:
1. Clears existing gradients when entered
2. Captures all kernel calls within its scope
3. Sets the loss gradient to 1.0
4. Executes captured kernels' gradient functions in reverse order when exited

For validation and debugging, you can use gradient checking:

```python
with ti.ad.Tape(loss=loss_field, grad_check=[field1, field2]):
    forward_kernel()
```

The implementation identifies independent blocks (IBs) in the code - regions where AD transformations can be safely applied. It then transforms these blocks by replacing local variables with AD stacks to track intermediate values needed for gradient computation.

Sources: 
- [python/taichi/ad/_ad.py:139-276](python/taichi/ad/_ad.py:139-276)
- [taichi/transforms/auto_diff.cpp:225-333](taichi/transforms/auto_diff.cpp:225-333)

### Forward-mode Differentiation

Forward-mode AD propagates derivatives forward from inputs to outputs using dual numbers. It's implemented with the `FwdMode` context manager:

```python
with ti.ad.FwdMode(loss=output_field, param=input_field, seed=[1.0, 0.0, 0.0]):
    forward_kernel()
# Derivatives are stored in output_field.dual
```

The `FwdMode` context manager:
1. Takes a loss (output), a parameter (input), and a seed vector
2. Sets the seed values to the parameter's dual components
3. Executes forward kernels with `AutodiffMode.FORWARD`
4. Stores derivative values in the loss field's dual components

Forward-mode AD is particularly efficient when there are many outputs and few inputs. It works by augmenting each variable with a "dual" component that tracks the derivative information during computation.

Sources:
- [python/taichi/ad/_ad.py:418-507](python/taichi/ad/_ad.py:418-507)
- [tests/python/test_ad_basics_fwd.py:1-48](tests/python/test_ad_basics_fwd.py:1-48)
- [tests/python/test_ad_for_fwd.py:6-141](tests/python/test_ad_for_fwd.py:6-141)

### Custom Gradients

Taichi allows defining custom gradients for functions using `grad_replaced` and `grad_for` decorators:

```python
@ti.ad.grad_replaced
def custom_function(x):
    kernel_function(x)

@ti.ad.grad_for(custom_function)
def custom_function_grad(x):
    gradient_kernel(x)
```

You can also skip gradient calculation for certain functions using the `no_grad` decorator:

```python
@ti.ad.no_grad
def non_differentiable_function(x):
    kernel_function(x)
```

These decorators provide fine-grained control over the differentiation process, allowing you to optimize or customize gradient computation for specific operations.

Sources:
- [python/taichi/ad/_ad.py:302-416](python/taichi/ad/_ad.py:302-416)

### Implementation Details

The automatic differentiation implementation involves several key components:

1. **Independent Blocks (IBs)** - Regions of code where AD transformations are applied
2. **AD Stack** - Manages the stack of intermediate values for gradient calculation
3. **SSA to Local Variables** - Transforms Static Single Assignment to local variables
4. **MakeAdjoint** - Generates the adjoint (gradient) version of a block
5. **Segment Reversal** - Reverses the execution order of segments for backward AD

```mermaid
flowchart LR
    subgraph "AD Compilation Pipeline"
        direction TB
        IR["Taichi IR"] --> IB["IdentifyIndependentBlocks"]
        IB --> PSV["PromoteSSA2LocalVar"]
        PSV --> RLVS["ReplaceLocalVarWithStacks"]
        RLVS --> ROL["ReverseOuterLoops"]
        ROL --> MA["MakeAdjoint"]
    end
    
    subgraph "AD Runtime"
        direction TB
        Tape["ti.ad.Tape"] --> KC["target_tape.insert()"]
        KC --> RE["Reverse Execution"]
        RE --> GC["func.grad() calls"]
    end
    
    IR -.- Tape
    MA -.- GC
```

The AD system supports various operations including:

| Operation Type | Examples | Implementation |
|----------------|----------|----------------|
| Mathematical Functions | sin, cos, exp, log, sqrt | UnaryOpStmt transformations |
| Basic Arithmetic | add, sub, mul, div | BinaryOpStmt transformations |
| Control Flow | if statements, for loops | Control flow preservation |
| Tensor Operations | matrix operations | Element-wise differentiation |
| Non-linear Operations | abs, tanh, pow | Special gradient rules |

Sources:
- [taichi/transforms/auto_diff.cpp:40-1158](taichi/transforms/auto_diff.cpp:40-1158)
- [taichi/transforms/reverse_segments.cpp:11-84](taichi/transforms/reverse_segments.cpp:11-84)
- [tests/python/test_ad_ndarray.py:15-179](tests/python/test_ad_ndarray.py:15-179)

## Ahead-of-Time Compilation

Ahead-of-Time (AOT) compilation allows Taichi programs to be compiled once and deployed without the Python environment, enabling efficient deployment on various platforms.

```mermaid
graph TD
    subgraph "AOT Module Creation"
        UserCode["User Code"] --> |"1. Define"| TaichiKernels["Taichi Kernels"]
        TaichiKernels --> |"2. Add to"| Module["ti.aot.Module"]
        Module --> |"3. Save/Archive"| Artifacts["AOT Artifacts"]
    end
    
    subgraph "AOT Artifacts"
        MetadataJSON["metadata.json"] 
        KernelFiles["Kernel Files (.bc, .metal, .spv)"]
        FieldJSON["Field Metadata"]
        TCM["TCM Archive (.tcm)"]
    end
    
    Artifacts --> MetadataJSON
    Artifacts --> KernelFiles
    Artifacts --> FieldJSON
    Artifacts --> TCM
    
    subgraph "Module Components"
        AddField["m.add_field()"]
        AddKernel["m.add_kernel()"]
        AddKernelTemplate["m.add_kernel_template()"]
        AddGraph["m.add_graph()"]
        Save["m.save()"]
        Archive["m.archive()"]
    end
    
    Module --> AddField
    Module --> AddKernel
    Module --> AddKernelTemplate
    Module --> AddGraph
    Module --> Save
    Module --> Archive
    
    subgraph "Graph Integration"
        GraphBuilder["ti.graph.GraphBuilder"]
        GraphCompile["graph.compile()"]
        GraphCompile --> AddGraph
    end
```

Sources:
- [python/taichi/aot/module.py:66-252](python/taichi/aot/module.py:66-252)
- [tests/python/test_aot.py:15-98](tests/python/test_aot.py:15-98)

### Creating and Saving AOT Modules

To create and save an AOT module:

```python
# Create AOT module
m = ti.aot.Module()

# Add fields
m.add_field("density", density_field)

# Add kernels
m.add_kernel(initialize_kernel)
m.add_kernel(simulation_kernel)

# Save to directory
m.save('/path/to/output')
```

The saved module contains all necessary information for runtime execution, including:

1. Kernel implementations for the target architecture
2. Field metadata (type, shape, etc.)
3. Metadata about parameters and their types

The module can be initialized with specific device capabilities:

```python
# Create module with specific capabilities
m = ti.aot.Module(caps=[ti.DeviceCapability.spirv_has_float16])
```

Sources:
- [python/taichi/aot/module.py:66-228](python/taichi/aot/module.py:66-228)
- [tests/python/test_aot.py:15-98](tests/python/test_aot.py:15-98)
- [tests/python/test_aot.py:612-637](tests/python/test_aot.py:612-637)

### Template Kernel Support

AOT modules can include template kernels with different instantiations:

```python
@ti.kernel
def template_kernel(x: ti.template()):
    # Kernel implementation using template parameter x

with m.add_kernel_template(template_kernel) as kt:
    kt.instantiate(x=field1)
    kt.instantiate(x=field2)
```

This allows a single kernel to be specialized for different parameter types. The template instantiation process generates specialized kernel variants at compile time, which are then included in the AOT module.

The `KernelTemplate` class handles the instantiation process by:
1. Generating a unique key for each template parameter combination
2. Ensuring the kernel is compiled with the specific parameters
3. Adding the compiled kernel to the AOT module

Sources:
- [python/taichi/aot/module.py:20-65](python/taichi/aot/module.py:20-65)
- [python/taichi/aot/module.py:182-215](python/taichi/aot/module.py:182-215)
- [tests/python/test_aot.py:100-117](tests/python/test_aot.py:100-117)

### Archiving AOT Modules

For easier distribution, AOT modules can be archived into a single `.tcm` file:

```python
m = ti.aot.Module()
# Add kernels and fields
m.archive('/path/to/output.tcm')
```

The TCM archive contains all module artifacts in a compressed format along with version information. The archive process:

1. Creates a temporary directory
2. Saves the module to the temporary directory
3. Packages all files into a zip archive with the `.tcm` extension
4. Includes version information for compatibility checking

This makes distribution and deployment of Taichi programs much simpler, especially for embedded systems or applications where file management is important.

Sources:
- [python/taichi/aot/module.py:229-252](python/taichi/aot/module.py:229-252)
- [tests/python/test_aot.py:533-560](tests/python/test_aot.py:533-560)

### Integration with Computation Graphs

AOT modules can include computation graphs for optimized kernel execution:

```python
# Create a graph
g_builder = ti.graph.GraphBuilder()
g_builder.dispatch(kernel1, arg1, arg2)
g_builder.dispatch(kernel2, arg1, arg3)
graph = g_builder.compile()

# Add graph to AOT module
m = ti.aot.Module()
m.add_graph("my_graph", graph)
m.save('/path/to/output')
```

This enables efficient execution of multiple kernels with data dependencies. The graph system provides several advantages:

1. Optimized execution order based on data dependencies
2. Reduced overhead between kernel calls
3. Better memory management across multiple kernels
4. Simplified deployment of complex kernel sequences

Sources:
- [python/taichi/aot/module.py:178-180](python/taichi/aot/module.py:178-180)
- [tests/python/test_aot.py:563-585](tests/python/test_aot.py:563-585)
- [tests/python/test_graph.py:15-45](tests/python/test_graph.py:15-45)

## Computation Graph System

The computation graph system provides a way to organize and optimize the execution of multiple Taichi kernels, especially useful for complex applications with data dependencies.

```mermaid
flowchart TD
    subgraph "Graph Builder API"
        GraphBuilder["ti.graph.GraphBuilder"]
        Sequential["builder.create_sequential()"]
        Dispatch["builder.dispatch(kernel, *args)"]
        Append["builder.append(node)"]
        Compile["builder.compile()"]
    end
    
    subgraph "Node Types"
        DispatchNode["Dispatch Node"]
        SequentialNode["Sequential Node"]
    end
    
    subgraph "Argument System"
        ScalarArg["ArgKind.SCALAR"]
        MatrixArg["ArgKind.MATRIX"]
        NdarrayArg["ArgKind.NDARRAY"]
        TextureArg["ArgKind.TEXTURE"]
        RWTextureArg["ArgKind.RWTEXTURE"]
    end
    
    subgraph "Graph Execution"
        GraphRun["graph.run(args_dict)"]
        JitRun["jit_run()"]
        RuntimeContext["init_runtime_context()"]
        AOTIntegration["CompiledGraph"]
    end
    
    GraphBuilder --> Sequential
    GraphBuilder --> Dispatch
    Sequential --> SequentialNode
    Dispatch --> DispatchNode
    Sequential --> Append
    SequentialNode --> Append
    
    Dispatch --> |"Uses"| ScalarArg
    Dispatch --> |"Uses"| MatrixArg
    Dispatch --> |"Uses"| NdarrayArg
    Dispatch --> |"Uses"| TextureArg
    Dispatch --> |"Uses"| RWTextureArg
    
    GraphBuilder --> Compile
    Compile --> GraphRun
    GraphRun --> JitRun
    JitRun --> RuntimeContext
    Compile --> AOTIntegration
```

Sources:
- [python/taichi/graph/_graph.py:37-90](python/taichi/graph/_graph.py:37-90)
- [taichi/program/graph_builder.h:13-74](taichi/program/graph_builder.h:13-74)
- [taichi/program/graph_builder.cpp:6-37](taichi/program/graph_builder.cpp:6-37)

### Graph Construction

A computation graph is built using the `GraphBuilder` class:

```python
# Create a graph builder
builder = ti.graph.GraphBuilder()

# Dispatch kernels with symbolic arguments
builder.dispatch(kernel1, arg1, arg2)
builder.dispatch(kernel2, arg3)

# Compile the graph
graph = builder.compile()

# Run the graph with concrete arguments
graph.run({"arg1": value1, "arg2": value2, "arg3": value3})
```

Graphs can also include sequential nodes for executing kernels in order:

```python
# Create a sequential node
seq = builder.create_sequential()
seq.dispatch(kernel1, arg1)
seq.dispatch(kernel2, arg2)

# Add sequential node to graph
builder.append(seq)
```

The graph construction process involves:
1. Creating symbolic arguments that represent inputs/outputs
2. Dispatching kernels with these symbolic arguments
3. Organizing kernels into sequential execution groups if needed
4. Compiling the graph into an executable form
5. Running the graph with concrete argument values

Sources:
- [python/taichi/graph/_graph.py:37-90](python/taichi/graph/_graph.py:37-90)
- [taichi/program/graph_builder.h:13-74](taichi/program/graph_builder.h:13-74)
- [taichi/aot/graph_data.cpp:13-45](taichi/aot/graph_data.cpp:13-45)

### Graph Arguments

The graph system supports several types of arguments through the `Arg` class:

| Argument Kind | Description | Example |
|---------------|-------------|---------|
| `ArgKind.SCALAR` | Primitive types (int, float) | `ti.graph.Arg(ti.graph.ArgKind.SCALAR, "x", ti.f32)` |
| `ArgKind.MATRIX` | Matrix/Vector types | `ti.graph.Arg(ti.graph.ArgKind.MATRIX, "mat", ti.types.matrix(3, 3, ti.f32))` |
| `ArgKind.NDARRAY` | N-dimensional arrays | `ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "arr", ti.f32, ndim=2)` |
| `ArgKind.TEXTURE` | Read-only textures | `ti.graph.Arg(ti.graph.ArgKind.TEXTURE, "tex", ndim=2)` |
| `ArgKind.RWTEXTURE` | Read-write textures | `ti.graph.Arg(ti.graph.ArgKind.RWTEXTURE, "tex", ndim=2, fmt=ti.Format.r32f)` |

Arguments are first defined symbolically when building the graph, then bound to concrete values when running the graph. The argument system handles type checking and validation to ensure compatibility between symbolic arguments and runtime values.

```mermaid
flowchart TD
    subgraph "Symbolic Arguments"
        ArgCreation["ti.graph.Arg()"]
        ArgKind["ArgKind Enum"]
        ArgName["Argument Name"]
        ArgType["Data Type"]
        ArgDims["Dimensions/Shape"]
    end
    
    subgraph "Runtime Values"
        ScalarValue["int/float Values"]
        MatrixValue["ti.Matrix Values"]
        NdarrayValue["ti.ndarray Values"]
        TextureValue["ti.Texture Values"]
    end
    
    subgraph "Binding Process"
        GraphRun["graph.run(args_dict)"]
        TypeCheck["Type Checking"]
        ShapeCheck["Shape Validation"]
        BindArgs["Bind Arguments to Kernel"]
    end
    
    ArgCreation --> ArgKind
    ArgCreation --> ArgName
    ArgCreation --> ArgType
    ArgCreation --> ArgDims
    
    GraphRun --> TypeCheck
    TypeCheck --> ShapeCheck
    ShapeCheck --> BindArgs
    
    ScalarValue --> GraphRun
    MatrixValue --> GraphRun
    NdarrayValue --> GraphRun
    TextureValue --> GraphRun
```

Sources:
- [python/taichi/graph/_graph.py:92-264](python/taichi/graph/_graph.py:92-264)
- [taichi/aot/graph_data.h:24-134](taichi/aot/graph_data.h:24-134)
- [taichi/aot/graph_data.cpp:42-143](taichi/aot/graph_data.cpp:42-143)

### Graph Execution and Integration

When a graph is executed with `graph.run()`, the system:

1. Binds concrete arguments to the symbolic arguments
2. Launches kernels in the specified order
3. Handles data dependencies between kernels

The execution process involves:

```python
# Create and compile a graph
builder = ti.graph.GraphBuilder()
builder.dispatch(kernel, arg)
graph = builder.compile()

# Run the graph with concrete arguments
graph.run({"arg": value})

# Add to AOT module for deployment
m = ti.aot.Module()
m.add_graph("my_graph", graph)
m.save('/path/to/output')
```

The `CompiledGraph` class manages the execution of dispatches, handling the runtime context initialization and kernel launching. It supports both JIT (Just-In-Time) execution for development and AOT (Ahead-Of-Time) execution for deployment.

Sources:
- [taichi/aot/graph_data.cpp:13-143](taichi/aot/graph_data.cpp:13-143)
- [tests/cpp/program/graph_test.cpp:17-45](tests/cpp/program/graph_test.cpp:17-45)
- [python/taichi/aot/utils.py:30-122](python/taichi/aot/utils.py:30-122)

## Template Programming

Taichi supports template programming through several mechanisms that enable generic, reusable code.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplateParam["ti.template() Parameter"]
        KernelTemplate["@ti.kernel with Templates"]
        FuncTemplate["@ti.func with Templates"]
        RealFunc["@ti.real_func"]
    end
    
    subgraph "Template Parameter Types"
        Fields["ti.field Parameters"]
        Matrices["ti.Matrix Parameters"]
        Structs["ti.types.struct Parameters"]
        Ndarrays["ti.ndarray Parameters"]
    end
    
    subgraph "Real Function Features"
        Recursion["Recursive Function Calls"]
        ReturnTypes["Multiple Return Statements"]
        RefParams["Reference Parameters (ti.ref)"]
        ControlFlow["Control Flow (if/for/while)"]
    end
    
    TemplateParam --> KernelTemplate
    TemplateParam --> FuncTemplate
    
    KernelTemplate --> Fields
    KernelTemplate --> Matrices
    KernelTemplate --> Structs
    KernelTemplate --> Ndarrays
    
    RealFunc --> Recursion
    RealFunc --> ReturnTypes
    RealFunc --> RefParams
    RealFunc --> ControlFlow
```

Sources:
- [tests/python/test_function.py:66-130](tests/python/test_function.py:66-130)
- [python/taichi/types/compound_types.py:8-88](python/taichi/types/compound_types.py:8-88)

### Kernel Templates

Kernel templates allow parameters with undetermined types that are resolved at compile time:

```python
@ti.kernel
def generic_kernel(x: ti.template(), factor: ti.f32):
    for i in range(10):
        x[i] *= factor
```

This kernel can be called with different field types:

```python
float_field = ti.field(ti.f32, shape=10)
int_field = ti.field(ti.i32, shape=10)

generic_kernel(float_field, 1.5)  # Works with float field
generic_kernel(int_field, 2.0)    # Works with int field
```

Templates are particularly useful for creating reusable, generic algorithms. The template system works by:

1. Marking parameters with `ti.template()` annotation
2. Deferring type checking until kernel invocation
3. Generating specialized kernel implementations for each unique parameter type combination
4. Caching compiled kernels for reuse with the same parameter types

Sources:
- [tests/python/test_function.py:66-130](tests/python/test_function.py:66-130)
- [tests/python/test_graph.py:400-430](tests/python/test_graph.py:400-430)

### Real Functions

Taichi provides `ti.real_func` for defining functions that can:
- Return values (unlike `ti.func`)
- Support recursion
- Have multiple return statements

```python
@ti.real_func
def factorial(n: ti.i32) -> ti.i32:
    if n <= 1:
        return 1
    return n * factorial(n - 1)

@ti.kernel
def compute():
    result = factorial(5)  # Returns 120
```

Real functions support:
- Type-annotated parameters and return values
- Recursion with proper stack management
- Multiple return statements in control flow
- Reference parameters (`ti.ref()`)
- Break and continue statements in loops

Real functions differ from regular functions (`ti.func`) in that they:
1. Are not inlined at the call site
2. Can have return statements anywhere in the function body
3. Support recursive calls
4. Require explicit type annotations for parameters and return values

Sources:
- [tests/python/test_function.py:7-324](tests/python/test_function.py:7-324)
- [tests/python/test_function.py:218-324](tests/python/test_function.py:218-324)
- [tests/python/test_deprecation.py:98-120](tests/python/test_deprecation.py:98-120)

### Function Templates

Function templates (`ti.func`) can also use the `ti.template()` annotation:

```python
@ti.func
def process_field(x: ti.template()):
    for i in x:
        x[i] += 1
        
@ti.kernel
def main():
    field1 = ti.field(ti.f32, shape=10)
    field2 = ti.field(ti.i32, shape=8)
    process_field(field1)  # Works with field1
    process_field(field2)  # Works with field2
```

Unlike real functions, template functions are inlined at their call sites and cannot have return statements outside control flow. The template system also supports:

- Matrix and vector parameters
- Struct parameters
- Ndarray parameters with type checking

```python
@ti.func
def test_func(a: ti.template()):
    a.id = 0
    a.val = 1.0
    a.center = ti.Vector([0.0, 0.0, 0.0])
    
@ti.func
def test_ndarray(a: ti.types.ndarray(ndim=1)):
    a[0] = [100, 100, 100]
```

Sources:
- [tests/python/test_function.py:69-130](tests/python/test_function.py:69-130)
- [tests/python/test_function.py:366-429](tests/python/test_function.py:366-429)
- [tests/python/test_graph.py:400-430](tests/python/test_graph.py:400-430)

## Summary

Taichi's advanced features significantly expand its capabilities beyond basic computation:

1. **Automatic Differentiation** provides powerful tools for gradient-based optimization, machine learning, and physics simulation with both forward and reverse modes.

2. **Ahead-of-Time Compilation** enables deployment of Taichi programs without Python dependencies, crucial for production environments and mobile devices.

3. **Computation Graph System** offers a way to organize and optimize multiple kernel executions with data dependencies, enhancing performance for complex applications.

4. **Template Programming** enables generic, reusable code through template parameters, real functions, and recursive capabilities.

These advanced features make Taichi suitable for diverse applications from machine learning to physical simulation, game development, and high-performance computing.

---

