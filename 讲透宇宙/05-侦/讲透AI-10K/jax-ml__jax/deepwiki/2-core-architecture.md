<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.lax.rst](docs/jax.lax.rst)
- [jax/_src/lax/convolution.py](jax/_src/lax/convolution.py)
- [jax/_src/lax/lax.py](jax/_src/lax/lax.py)
- [jax/_src/lax/slicing.py](jax/_src/lax/slicing.py)
- [jax/_src/lax/windowed_reductions.py](jax/_src/lax/windowed_reductions.py)
- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/jet.py](jax/experimental/jet.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [jax/lax/__init__.py](jax/lax/__init__.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/jet_test.py](tests/jet_test.py)
- [tests/lax_autodiff_test.py](tests/lax_autodiff_test.py)
- [tests/lax_test.py](tests/lax_test.py)
- [tests/lax_vmap_test.py](tests/lax_vmap_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



This document describes the foundational architecture of JAX, including the layered design from user-facing APIs down to compiled executables, the core abstractions that enable tracing and transformation, and the primitive operation layer that all higher-level functionality builds upon.

For information about specific transformations (jit, grad, vmap, pmap), see [Function Transformations](#4). For details on compilation stages and lowering to MLIR, see [Compilation Pipeline](#2.3). For distributed computing and sharding, see [Distributed Computing](#5).

## Layered Architecture

JAX is organized as a series of well-defined layers, each building upon the previous layer:

**System Layers**

```mermaid
graph TB
    subgraph "Layer 1: User-Facing APIs"
        NumPy["jax.numpy<br/>NumPy-compatible operations"]
        Random["jax.random<br/>PRNG operations"]
        Transforms["Transformation APIs<br/>jit(), grad(), vmap(), pmap()"]
    end
    
    subgraph "Layer 2: Primitive Operations"
        LAX["jax.lax<br/>Primitive operations<br/>(add, mul, dot, etc)"]
    end
    
    subgraph "Layer 3: Tracing & IR"
        Tracer["Tracer objects<br/>Abstract execution"]
        Jaxpr["Jaxpr<br/>JAX expression IR"]
        AbstractValue["AbstractValue<br/>ShapedArray, etc"]
    end
    
    subgraph "Layer 4: Compilation"
        Stages["Compilation Stages<br/>Traced → Lowered → Compiled"]
        MLIR["MLIR/StableHLO<br/>Intermediate representation"]
    end
    
    subgraph "Layer 5: Execution"
        XLA["XLA Compiler"]
        Backends["Backend Execution<br/>CPU/GPU/TPU"]
    end
    
    NumPy --> LAX
    Random --> LAX
    Transforms --> Tracer
    LAX --> Tracer
    Tracer --> Jaxpr
    Jaxpr --> Stages
    Stages --> MLIR
    MLIR --> XLA
    XLA --> Backends
    AbstractValue --> Jaxpr
```

Sources: [jax/_src/lax/lax.py:1-100](), [jax/core.py:1-132](), [jax/_src/api.py:1-100]()

**Design Principles**:
- Each layer provides a clean abstraction boundary
- Higher layers compile down to primitives in `jax.lax`
- All transformations operate on the Jaxpr IR representation
- The system is closed under transformations (e.g., grad of grad works)

## Core Abstractions

JAX's architecture centers on several fundamental abstractions that enable tracing, transformation, and compilation:

**Key Abstractions and Their Roles**

| Abstraction | Purpose | Key Module |
|-------------|---------|------------|
| `Tracer` | Represents values during abstract interpretation | `jax.core` |
| `Trace` | Manages the tracing context and transformation state | `jax.core` |
| `AbstractValue` | Represents abstract properties of values (shape, dtype) | `jax.core` |
| `ShapedArray` | Concrete implementation of AbstractValue with shape/dtype | `jax.core` |
| `Jaxpr` | JAX expression IR representing traced computations | `jax.core` |
| `Primitive` | Fundamental operation with transformation rules | `jax.core` |
| `JaxprEqn` | Single equation/operation in a Jaxpr | `jax.core` |

Sources: [jax/core.py:19-68](), [jax/_src/core.py:1-500]()

### Tracer and Trace

The `Tracer` and `Trace` system enables JAX to intercept Python operations and build an IR:

```mermaid
graph LR
    subgraph "Python Execution"
        PyFunc["Python Function<br/>def f(x): return x + 1"]
        PyValue["Python Values<br/>arrays, scalars"]
    end
    
    subgraph "Tracing Layer"
        Trace["Trace object<br/>Manages transformation context"]
        Tracer["Tracer objects<br/>Wrap abstract values"]
        MainTrace["MainTrace<br/>Global trace state"]
    end
    
    subgraph "IR Construction"
        Jaxpr["Jaxpr<br/>Built from traced operations"]
        Primitive["Primitive.bind()<br/>Records operations"]
    end
    
    PyFunc --> Tracer
    PyValue --> Tracer
    Tracer --> Trace
    Trace --> MainTrace
    Tracer --> Primitive
    Primitive --> Jaxpr
```

**Tracing Process**:
1. When a transformation like `jit(f)` is called, a new `Trace` is created
2. Input values are wrapped in `Tracer` objects
3. Operations on tracers call `Primitive.bind()` instead of executing
4. `bind()` records operations in a `Jaxpr` data structure
5. The completed Jaxpr represents the function's computation graph

Sources: [jax/core.py:34-35](), [jax/_src/core.py:500-1000](), [tests/core_test.py:1-100]()

### AbstractValue and ShapedArray

Abstract values represent properties of data without storing actual values:

```mermaid
graph TB
    AbstractValue["AbstractValue<br/>Base class for abstract values"]
    ShapedArray["ShapedArray<br/>shape + dtype + weak_type"]
    DShapedArray["DShapedArray<br/>Shape with dimension variables"]
    ConcreteArray["ConcreteArray<br/>Stores actual array value"]
    AbstractToken["AbstractToken<br/>Represents effect ordering"]
    
    AbstractValue --> ShapedArray
    AbstractValue --> DShapedArray
    AbstractValue --> ConcreteArray
    AbstractValue --> AbstractToken
    
    ShapedArray --> Usage1["Used in: Jaxpr variables<br/>Type checking<br/>Shape inference"]
```

**`ShapedArray` fields**:
- `shape`: tuple of integers representing dimensions
- `dtype`: NumPy dtype of elements
- `weak_type`: bool indicating weak type for promotion
- `sharding`: optional sharding specification

Sources: [jax/core.py:49](), [jax/_src/core.py:1000-1500]()

### Primitive Operations

A `Primitive` represents a fundamental operation with associated transformation rules:

```mermaid
graph TB
    Primitive["Primitive<br/>Base operation class"]
    
    subgraph "Primitive Components"
        Name["name: str<br/>Unique identifier"]
        Bind["bind(*args, **kwargs)<br/>Records operation"]
        ImplRule["impl(*args, **kwargs)<br/>Concrete implementation"]
    end
    
    subgraph "Transformation Rules"
        JVPRule["JVP rule<br/>Forward-mode AD"]
        TransposeRule["Transpose rule<br/>Reverse-mode AD"]
        BatchRule["Batch rule<br/>Vectorization"]
        AbstractEval["Abstract eval<br/>Shape/dtype inference"]
    end
    
    Primitive --> Name
    Primitive --> Bind
    Primitive --> ImplRule
    Primitive --> JVPRule
    Primitive --> TransposeRule
    Primitive --> BatchRule
    Primitive --> AbstractEval
```

**Example**: The `add_p` primitive from [jax/_src/lax/lax.py:1600-1700]():
- `add_p.bind(x, y)` records an addition operation
- JVP rule: `lambda primals, tangents: (x + y, dx + dy)`
- Transpose rule: maps cotangent back to inputs
- Batch rule: handles vectorization via `vmap`
- Abstract eval: computes output shape/dtype

Sources: [jax/core.py:22](), [jax/_src/lax/lax.py:1500-2000](), [jax/_src/core.py:2000-3000]()

## LAX Primitive Layer

The `jax.lax` module defines the fundamental operations that all higher-level APIs compile down to. This layer provides a closed set of operations with well-defined transformation rules.

**LAX Primitive Categories**

```mermaid
graph TB
    subgraph "Elementwise Operations"
        Unary["Unary: neg, abs, exp, log<br/>sin, cos, tanh, etc"]
        Binary["Binary: add, mul, div<br/>max, min, pow, etc"]
        Compare["Comparison: eq, ne, lt, gt<br/>le, ge"]
    end
    
    subgraph "Array Operations"
        Reshape["Shape: reshape, transpose<br/>broadcast, squeeze"]
        Slice["Indexing: slice, dynamic_slice<br/>gather, scatter"]
        Concat["Combining: concatenate<br/>pad, select"]
    end
    
    subgraph "Linear Algebra"
        Dot["dot_general<br/>Generalized dot product"]
        Conv["conv_general_dilated<br/>Convolution operations"]
        Reduce["reduce_sum, reduce_max<br/>Reduction operations"]
    end
    
    subgraph "Control Flow"
        Cond["cond<br/>Conditional execution"]
        While["while_loop<br/>Iteration"]
        Scan["scan<br/>Sequential application"]
    end
    
    LAX["jax.lax<br/>Primitive Layer"]
    
    LAX --> Unary
    LAX --> Binary
    LAX --> Compare
    LAX --> Reshape
    LAX --> Slice
    LAX --> Concat
    LAX --> Dot
    LAX --> Conv
    LAX --> Reduce
    LAX --> Cond
    LAX --> While
    LAX --> Scan
```

**Key Primitive Definitions**:

| Primitive | Purpose | StableHLO Op |
|-----------|---------|--------------|
| `add_p` | Element-wise addition | `stablehlo.add` |
| `mul_p` | Element-wise multiplication | `stablehlo.multiply` |
| `dot_general_p` | General matrix multiplication | `stablehlo.dot_general` |
| `conv_general_dilated_p` | Convolution | `stablehlo.convolution` |
| `reduce_sum_p` | Sum reduction | `stablehlo.reduce` |
| `broadcast_in_dim_p` | Broadcasting | `stablehlo.broadcast_in_dim` |
| `transpose_p` | Dimension permutation | `stablehlo.transpose` |
| `slice_p` | Array slicing | `stablehlo.slice` |
| `dynamic_slice_p` | Dynamic slicing | `stablehlo.dynamic_slice` |
| `gather_p` | Gather operation | `stablehlo.gather` |
| `scatter_p` | Scatter operation | `stablehlo.scatter` |

Sources: [jax/_src/lax/lax.py:85-800](), [jax/lax/__init__.py:1-300](), [tests/lax_test.py:90-150]()

**Primitive Registration**: Each primitive has transformation rules registered in interpreter modules:

```mermaid
graph LR
    Primitive["add_p = Primitive('add')"]
    
    subgraph "Rule Registration"
        JVP["ad.primitive_jvps[add_p]<br/>= add_jvp_rule"]
        Transpose["ad.primitive_transposes[add_p]<br/>= add_transpose_rule"]
        Batch["batching.primitive_batchers[add_p]<br/>= add_batch_rule"]
        MLIR["mlir.register_lowering(add_p)<br/>= add_mlir_lowering"]
    end
    
    Primitive --> JVP
    Primitive --> Transpose
    Primitive --> Batch
    Primitive --> MLIR
```

Sources: [jax/_src/lax/lax.py:1500-2500](), [jax/_src/interpreters/ad.py:1-100](), [jax/_src/interpreters/batching.py:1-100]()

### How jax.numpy Uses LAX

Higher-level APIs like `jax.numpy` are implemented by composing LAX primitives:

**Example**: `jnp.sum()` implementation flow:

1. User calls `jnp.sum(arr, axis=0)`
2. `jax.numpy.sum` [jax/_src/numpy/reductions.py:100-200]() processes arguments
3. Calls `lax.reduce_sum(arr, axes=(0,))` 
4. `reduce_sum` binds `reduce_sum_p` primitive
5. During compilation, `reduce_sum_p` lowers to `stablehlo.reduce`

Sources: [jax/_src/numpy/reductions.py:1-300](), [jax/_src/lax/lax.py:1000-1200]()

## Intermediate Representation: Jaxpr

`Jaxpr` (JAX expression) is the core IR that represents traced computations as a functional program.

**Jaxpr Structure**

```mermaid
graph TB
    Jaxpr["Jaxpr<br/>Functional IR representation"]
    
    subgraph "Jaxpr Components"
        InVars["invars: list[Var]<br/>Input variables"]
        OutVars["outvars: list[Atom]<br/>Output variables/literals"]
        ConstVars["constvars: list[Var]<br/>Closed-over constants"]
        Eqns["eqns: list[JaxprEqn]<br/>Computation equations"]
        Effects["effects: Effects<br/>Side effects"]
    end
    
    subgraph "JaxprEqn Components"
        Primitive["primitive: Primitive<br/>Operation being performed"]
        InVars2["invars: list[Atom]<br/>Input atoms"]
        OutVars2["outvars: list[Var]<br/>Output variables"]
        Params["params: dict<br/>Operation parameters"]
    end
    
    Jaxpr --> InVars
    Jaxpr --> OutVars
    Jaxpr --> ConstVars
    Jaxpr --> Eqns
    Jaxpr --> Effects
    
    Eqns --> JaxprEqn
    
    JaxprEqn --> Primitive
    JaxprEqn --> InVars2
    JaxprEqn --> OutVars2
    JaxprEqn --> Params
```

**Example Jaxpr**: For the function `lambda x: x + 1`:

```
{ lambda ; a:f32[4]. let
    b:f32[4] = add a 1.0
  in (b,) }
```

- `a:f32[4]` is an input variable with shape (4,) and dtype float32
- `add` is the primitive operation
- `b:f32[4]` is the output variable

Sources: [jax/_src/core.py:3000-4000](), [tests/core_test.py:100-300]()

### Jaxpr Type System

Each variable in a Jaxpr has an associated `AbstractValue`:

```mermaid
graph TB
    Var["Var<br/>Named variable"]
    Literal["Literal<br/>Concrete value"]
    DropVar["DropVar<br/>Unused output"]
    
    Atom["Atom = Var | Literal"]
    
    Atom --> Var
    Atom --> Literal
    
    Var --> Aval["aval: AbstractValue<br/>Type information"]
    Literal --> Val["val: Any<br/>Concrete value"]
    
    Aval --> ShapedArray["ShapedArray<br/>shape + dtype"]
```

**Type Checking**: `check_jaxpr(jaxpr)` verifies:
- Variables are used before definition
- Operation input/output types match primitive's abstract eval
- No type mismatches between equations

Sources: [jax/core.py:40](), [jax/_src/core.py:4000-5000]()

### Jaxpr Transformations

Jaxprs can be transformed to implement derivatives, vectorization, etc:

```mermaid
graph LR
    InputJaxpr["Input Jaxpr<br/>Original computation"]
    
    subgraph "Transformation Operations"
        JVP["jvp_jaxpr<br/>Add tangent equations"]
        VJP["vjp_jaxpr<br/>Reverse and transpose"]
        Vmap["vmap_jaxpr<br/>Add batch dimension"]
        Partial["partial_eval<br/>Specialize unknowns"]
    end
    
    subgraph "Output"
        TransJaxpr["Transformed Jaxpr<br/>New computation"]
    end
    
    InputJaxpr --> JVP
    InputJaxpr --> VJP
    InputJaxpr --> Vmap
    InputJaxpr --> Partial
    
    JVP --> TransJaxpr
    VJP --> TransJaxpr
    Vmap --> TransJaxpr
    Partial --> TransJaxpr
```

**Example**: Vectorizing `lambda x: x + 1` with `vmap`:
- Input: `{ lambda ; a:f32[]. let b:f32[] = add a 1.0 in (b,) }`
- After `vmap` with batch size 4:
- Output: `{ lambda ; a:f32[4]. let b:f32[4] = add a 1.0 in (b,) }`

The batch dimension is propagated through the Jaxpr using batching rules.

Sources: [jax/_src/interpreters/partial_eval.py:1-100](), [jax/_src/interpreters/batching.py:1-100](), [tests/batching_test.py:1-100]()

## Compilation Pipeline Overview

JAX compiles Python functions through a multi-stage pipeline:

**Compilation Stages**

```mermaid
graph TB
    subgraph "Stage 1: Tracing"
        PyFunc["Python Function<br/>User code"]
        Trace["trace_to_jaxpr<br/>Abstract interpretation"]
        Jaxpr1["High-level Jaxpr<br/>jax.numpy/lax operations"]
    end
    
    subgraph "Stage 2: Lowering"
        Lower["Lower to MLIR<br/>jaxpr_to_mlir"]
        StableHLO["StableHLO IR<br/>Platform-independent"]
        HLO["HLO<br/>XLA input format"]
    end
    
    subgraph "Stage 3: Optimization"
        XLAOpt["XLA Optimizations<br/>Fusion, layout, etc"]
        BackendCode["Backend Code<br/>LLVM IR, CUDA, etc"]
    end
    
    subgraph "Stage 4: Execution"
        Compile["Compile to Binary"]
        Exec["Executable<br/>Platform-specific binary"]
        Run["Execute on Device"]
    end
    
    PyFunc --> Trace
    Trace --> Jaxpr1
    Jaxpr1 --> Lower
    Lower --> StableHLO
    StableHLO --> HLO
    HLO --> XLAOpt
    XLAOpt --> BackendCode
    BackendCode --> Compile
    Compile --> Exec
    Exec --> Run
```

**Stage Objects**: JAX exposes stages through the `stages` module:

| Stage | Class | Purpose |
|-------|-------|---------|
| Wrapped | `Wrapped` | Original Python function with arguments |
| Traced | `Traced` | Function traced to Jaxpr |
| Lowered | `Lowered` | Jaxpr lowered to MLIR/HLO |
| Compiled | `Compiled` | Platform-specific compiled executable |

Sources: [jax/_src/stages.py:1-200](), [jax/_src/api.py:1000-1500](), [tests/api_test.py:175-250]()

### Tracing Stage

Converting Python to Jaxpr:

```mermaid
graph LR
    Input["Input: Python function + example args"]
    
    subgraph "Tracing Process"
        AbstractArgs["Create abstract arguments<br/>ShapedArray from array shapes"]
        Trace["Create DynamicJaxprTrace"]
        Execute["Execute function with tracers"]
        Record["Record primitive.bind calls"]
    end
    
    Output["Output: ClosedJaxpr<br/>Jaxpr + constant values"]
    
    Input --> AbstractArgs
    AbstractArgs --> Trace
    Trace --> Execute
    Execute --> Record
    Record --> Output
```

**Key Functions**:
- `trace_to_jaxpr_dynamic(fun, in_avals)` [jax/interpreters/partial_eval.py:28]() - Main entry point
- `DynamicJaxprTrace` - Trace object that builds Jaxpr during execution
- `Tracer.full_lower()` - Ensures all tracers are converted to variables

Sources: [jax/_src/interpreters/partial_eval.py:1-500](), [jax/_src/core.py:5000-6000]()

### Lowering Stage

Converting Jaxpr to MLIR/StableHLO:

```mermaid
graph TB
    Jaxpr["Input: ClosedJaxpr"]
    
    subgraph "MLIR Lowering"
        Context["MLIRContext<br/>MLIR compilation context"]
        LowerCtx["LoweringRuleContext<br/>Per-primitive context"]
        Rules["MLIR lowering rules<br/>Registered per primitive"]
        Module["MLIR Module<br/>Contains func.func operations"]
    end
    
    Output["Output: MLIR/StableHLO text"]
    
    Jaxpr --> Context
    Context --> LowerCtx
    LowerCtx --> Rules
    Rules --> Module
    Module --> Output
```

**Lowering Process**:
1. Create MLIR module and function signature from Jaxpr inputs/outputs
2. For each equation in Jaxpr:
   - Look up primitive's MLIR lowering rule
   - Call rule with equation's inputs and parameters
   - Rule generates StableHLO operations
3. Connect outputs and return from function

**Example Primitive Lowering**: `add_p` to StableHLO:
```python
def add_lowering(ctx, x, y):
    return hlo.AddOp(x, y).results
    
mlir.register_lowering(add_p, add_lowering)
```

Sources: [jax/_src/interpreters/mlir.py:1-1000](), [jax/_src/lax/lax.py:2000-3000]()

### Compilation and Execution

The lowered MLIR is compiled by XLA:

```mermaid
graph LR
    MLIR["MLIR/StableHLO"]
    
    subgraph "XLA Compilation"
        XLA["XLA Compiler"]
        Opt["Optimizations<br/>Fusion, layout, etc"]
        Backend["Backend Compiler<br/>LLVM/NVPTX/TPU"]
    end
    
    subgraph "Execution"
        Executable["PjRtExecutable<br/>Compiled binary"]
        Execute["Execute on device(s)"]
        Result["Array results"]
    end
    
    MLIR --> XLA
    XLA --> Opt
    Opt --> Backend
    Backend --> Executable
    Executable --> Execute
    Execute --> Result
```

**Caching**: Compiled executables are cached based on:
- Jaxpr structure (primitive sequence and parameters)
- Input shapes and dtypes
- Device type and count
- Sharding specifications

Sources: [jax/_src/dispatch.py:1-500](), [jax/_src/compiler.py:1-500](), [tests/api_test.py:686-750]()

## Interpreter System

JAX uses multiple interpreters to implement transformations. Each interpreter defines how to handle primitives:

**Interpreter Architecture**

```mermaid
graph TB
    subgraph "Core Interpreters"
        Eval["eval<br/>Concrete evaluation"]
        PartialEval["partial_eval<br/>Tracing & staging"]
        AbstractEval["abstract_eval<br/>Shape/dtype inference"]
    end
    
    subgraph "Transformation Interpreters"
        AD["ad<br/>Automatic differentiation"]
        Batching["batching<br/>Vectorization (vmap)"]
        Pxla["pxla<br/>Parallel execution (pmap)"]
    end
    
    subgraph "Lowering Interpreters"
        MLIR["mlir<br/>StableHLO lowering"]
        XLA["xla<br/>Legacy XLA lowering"]
    end
    
    Primitive["Primitive Operation"] --> Eval
    Primitive --> PartialEval
    Primitive --> AbstractEval
    Primitive --> AD
    Primitive --> Batching
    Primitive --> Pxla
    Primitive --> MLIR
    Primitive --> XLA
```

**Rule Dictionaries**: Each interpreter maintains dictionaries mapping primitives to rules:

| Interpreter | Rule Dictionary | Purpose |
|-------------|----------------|---------|
| `ad` | `primitive_jvps` | Forward-mode AD (JVP) |
| `ad` | `primitive_transposes` | Reverse-mode AD (VJP) |
| `batching` | `primitive_batchers` | Vectorization rules |
| `mlir` | Registered via `register_lowering()` | MLIR/StableHLO generation |
| `partial_eval` | `custom_partial_eval_rules` | Custom tracing behavior |

Sources: [jax/interpreters/ad.py:1-50](), [jax/interpreters/batching.py:1-50](), [jax/interpreters/mlir.py:1-50]()

### Abstract Evaluation

Every primitive must define abstract evaluation to determine output shapes/dtypes:

```mermaid
graph LR
    Inputs["Input AbstractValues<br/>e.g., ShapedArray(shape=(4,), dtype=float32)"]
    
    Primitive["Primitive.abstract_eval"]
    
    Output["Output AbstractValue<br/>e.g., ShapedArray(shape=(4,), dtype=float32)"]
    
    Inputs --> Primitive
    Primitive --> Output
    
    Primitive --> Rules["Abstract eval rules:<br/>- Broadcast shapes<br/>- Promote dtypes<br/>- Check constraints"]
```

**Example**: `add_p.def_abstract_eval(add_abstract_eval)` where:
```python
def add_abstract_eval(x_aval, y_aval):
    out_shape = broadcast_shapes(x_aval.shape, y_aval.shape)
    out_dtype = promote_dtypes(x_aval.dtype, y_aval.dtype)
    return ShapedArray(out_shape, out_dtype)
```

Sources: [jax/_src/lax/lax.py:1500-2000](), [jax/_src/core.py:3000-4000]()

## Data Flow Through JAX

Putting it all together, here's how data flows through the system:

**End-to-End Data Flow**

```mermaid
graph TB
    subgraph "User Code"
        PyCode["@jax.jit<br/>def f(x):<br/>  return x + 1"]
        Input["x = jnp.array([1, 2, 3])"]
    end
    
    subgraph "Tracing"
        Abstract["AbstractArgs: ShapedArray(shape=(3,), dtype=int32)"]
        TraceExec["Execute with Tracers"]
        BuildJaxpr["Build Jaxpr from bind() calls"]
    end
    
    subgraph "IR"
        Jaxpr2["Jaxpr:<br/>{ lambda ; a:i32[3].<br/>  let b:i32[3] = add a 1<br/>  in (b,) }"]
    end
    
    subgraph "Lowering"
        MLIRLower["Lower each primitive to StableHLO"]
        StableHLO2["func @main(%a: tensor<3xi32>):<br/>  %b = stablehlo.add %a, 1<br/>  return %b"]
    end
    
    subgraph "Compilation"
        XLAComp["XLA compiles to backend code"]
        Cache["Cache executable"]
    end
    
    subgraph "Execution"
        Exec2["Execute on device"]
        Result2["result = [2, 3, 4]"]
    end
    
    PyCode --> Input
    Input --> Abstract
    Abstract --> TraceExec
    TraceExec --> BuildJaxpr
    BuildJaxpr --> Jaxpr2
    Jaxpr2 --> MLIRLower
    MLIRLower --> StableHLO2
    StableHLO2 --> XLAComp
    XLAComp --> Cache
    Cache --> Exec2
    Exec2 --> Result2
```

**Transformation Flow**: When transformations are composed (e.g., `jit(grad(f))`):

1. `grad(f)` creates a new function that:
   - Traces `f` to Jaxpr
   - Transforms Jaxpr using AD interpreter
   - Returns function executing transformed Jaxpr

2. `jit(grad(f))` then:
   - Traces the gradient function to Jaxpr
   - Lowers to MLIR/StableHLO
   - Compiles with XLA
   - Returns cached executable

Sources: [jax/_src/api.py:500-1500](), [jax/_src/traceback_util.py:1-100](), [tests/api_test.py:1-500]()

## Summary

JAX's core architecture is built on several key principles:

1. **Layered Design**: Clean separation between user APIs, primitives, IR, and execution
2. **Tracing-based**: Python functions are traced to an IR (Jaxpr) through abstract interpretation
3. **Primitive Operations**: Everything compiles down to a closed set of operations in `jax.lax`
4. **Transformation Rules**: Each primitive defines how it transforms under jit, grad, vmap, etc.
5. **MLIR Lowering**: Jaxpr lowers to StableHLO, then compiles with XLA
6. **Type Safety**: Abstract values track shapes and dtypes through compilation

This architecture enables JAX's composable transformations while maintaining performance through aggressive compilation and caching.

Sources: [jax/core.py:1-132](), [jax/_src/core.py:1-6000](), [jax/_src/lax/lax.py:1-4000](), [jax/_src/api.py:1-2000](), [jax/_src/interpreters/mlir.py:1-2000]()

---

