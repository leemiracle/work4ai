<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 4 Function Transformations · fetched 2026-11-17 -->

# Function Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/stages.py](jax/_src/stages.py)
- [jax/core.py](jax/core.py)
- [jax/experimental/pjit.py](jax/experimental/pjit.py)
- [jax/interpreters/ad.py](jax/interpreters/ad.py)
- [jax/interpreters/batching.py](jax/interpreters/batching.py)
- [jax/interpreters/partial_eval.py](jax/interpreters/partial_eval.py)
- [jax/interpreters/pxla.py](jax/interpreters/pxla.py)
- [jax/interpreters/xla.py](jax/interpreters/xla.py)
- [tests/api_test.py](tests/api_test.py)
- [tests/core_test.py](tests/core_test.py)
- [tests/pmap_test.py](tests/pmap_test.py)

</details>



This page provides an overview of JAX's core function transformations and their underlying tracer-based implementation. Function transformations are composable operations that modify the behavior of JAX functions, enabling just-in-time compilation, automatic differentiation, automatic vectorization, and parallelization. For detailed information about specific transformations, see [JIT Compilation](#4.1), [Automatic Differentiation](#4.2), [Vectorization (vmap)](#4.3), [Parallelization (pmap)](#4.4), and [Control Flow Primitives](#4.5).

## Core Function Transformations

JAX provides four primary function transformations that can be applied individually or composed together to modify function behavior:

| Transformation | User API | Purpose | Key Feature |
|----------------|----------|---------|-------------|
| JIT Compilation | `jax.jit` | Compile functions to XLA | Caching, static/dynamic args, buffer donation |
| Automatic Differentiation | `jax.grad`, `jax.vjp`, `jax.jvp` | Compute derivatives | Forward/reverse mode, custom derivatives |
| Vectorization | `jax.vmap` | Map over batch dimensions | Automatic batching rules |
| Parallelization | `jax.pmap` | SPMD parallelization | Collective operations, device mapping |

Sources: [tests/api_test.py:45-46](), [jax/_src/stages.py:914-950]()

### Transformation Pipeline

```mermaid
graph TB
    A["Python Function"] -->|"@jax.jit"| B["Wrapped Function"]
    B -->|"Call with args"| C["Tracing Phase"]
    C -->|"Intercept operations"| D["Build Jaxpr IR"]
    D -->|".lower()"| E["MLIR Lowering"]
    E -->|".compile()"| F["XLA Compilation"]
    F -->|"Execute"| G["jax.Array Results"]
    
    H["Tracer System"] -.intercepts.-> C
    I["Primitive Rules"] -.guides.-> D
    
    subgraph "Staged API"
        J["Traced"]
        K["Lowered"]
        L["Compiled"]
    end
    
    D --> J
    E --> K
    F --> L
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

**Transformation Pipeline: From Python to Execution**

Sources: [jax/_src/stages.py:399-434](), [jax/_src/stages.py:532-607](), [jax/_src/stages.py:663-817]()

## Tracer-Based Transformation System

JAX's transformation system is built on a tracer infrastructure that intercepts operations during function execution. When a function is transformed, JAX replaces concrete values with special `Tracer` objects that record operations rather than executing them immediately.

### Tracer Architecture

```mermaid
graph TD
    A["core.Tracer<br/>(Base Class)"] --> B["JaxprTracer<br/>(JIT tracing)"]
    A --> C["JVPTracer<br/>(Forward-mode AD)"]
    A --> D["BatchTracer<br/>(vmap batching)"]
    A --> E["MapTracer<br/>(pmap parallel)"]
    
    B -.builds.-> F["Jaxpr IR"]
    C -.tracks.-> G["Primal + Tangent"]
    D -.manages.-> H["Batch Dimension"]
    E -.coordinates.-> I["Device Mapping"]
    
    J["Primitive Operations"] -->|"intercepts"| A
    
    K["abstract_eval"] -.infers shapes/dtypes.-> J
    L["JVP rule"] -.forward derivative.-> J
    M["transpose rule"] -.reverse derivative.-> J
    N["batching rule"] -.vmap behavior.-> J
    O["MLIR lowering"] -.code generation.-> J
```

**Tracer System: Specialized tracers for each transformation**

Sources: [jax/core.py:34-36](), [jax/interpreters/partial_eval.py:17-18](), [jax/interpreters/ad.py:23-24](), [jax/interpreters/batching.py:20-32](), [jax/interpreters/pxla.py:30-32]()

### How Tracing Works

When a transformed function is called, JAX:

1. **Replaces inputs with tracers**: Concrete array values become `Tracer` objects carrying abstract shape/dtype information
2. **Intercepts primitive operations**: Operations on tracers are recorded rather than executed
3. **Builds intermediate representation**: The sequence of operations becomes a Jaxpr (JAX expression)
4. **Applies transformation-specific logic**: Each tracer type implements transformation semantics (e.g., differentiation rules, batching rules)

```mermaid
graph LR
    A["x = jnp.array(3.0)"] --> B["@jax.jit<br/>def f(x)"]
    B --> C["x becomes<br/>JaxprTracer"]
    C --> D["y = jnp.sin(x)"]
    D --> E["Records sin_p<br/>operation"]
    E --> F["z = y * 2"]
    F --> G["Records mul_p<br/>operation"]
    G --> H["Jaxpr:<br/>sin_p, mul_p"]
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

**Tracing Process: Concrete values become tracers that record operations**

Sources: [tests/api_test.py:88-134](), [tests/core_test.py:405-443]()

## Core Transformation Overview

### JIT Compilation (`jax.jit`)

Compiles functions to optimized XLA executables with caching based on input signatures. Supports:
- Static arguments that trigger recompilation when changed
- Buffer donation for memory efficiency  
- Explicit device placement
- AOT (ahead-of-time) compilation via `.lower().compile()`

```python
# Usage examples from tests
jit(f, static_argnums=(0, 1))  # Static arguments
jit(f, donate_argnums=(0,))    # Buffer donation
jit(f, device=device)           # Device placement
```

Sources: [tests/api_test.py:82-161](), [tests/api_test.py:417-607]()

### Automatic Differentiation (`jax.grad`, `jax.vjp`, `jax.jvp`)

Implements both forward-mode (JVP) and reverse-mode (VJP) automatic differentiation:
- `jax.grad`: Reverse-mode gradient computation
- `jax.jvp`: Forward-mode derivative with Jacobian-vector product
- `jax.vjp`: Reverse-mode derivative returning primal and VJP function
- `jax.linearize`: Separate primal computation from linearization

The AD system uses `JVPTracer` objects that track both primal values and their tangents.

Sources: [jax/interpreters/ad.py:22-43](), [tests/api_test.py:46]()

### Vectorization (`jax.vmap`)

Automatically vectorizes functions by mapping over batch dimensions:
- `in_axes`: Specifies which axes to map over
- `out_axes`: Controls output batch dimension placement
- Batching rules define how primitives handle batch dimensions

The `BatchTracer` manages the batch dimension through the computation.

Sources: [jax/interpreters/batching.py:20-32](), [tests/pmap_test.py:72-99]()

### Parallelization (`jax.pmap`)

SPMD (Single Program Multiple Data) parallelization across devices:
- `axis_name`: Named axes for collective operations
- Collective operations: `psum`, `pmean`, `all_gather`, `ppermute`
- Device mesh mapping for multi-device execution

The `MapTracer` coordinates parallel execution.

Sources: [jax/interpreters/pxla.py:30-32](), [tests/pmap_test.py:119-184]()

## Transformation Composition

JAX transformations compose freely, enabling complex program transformations. The tracer system handles composition by stacking transformation contexts:

```mermaid
graph TD
    A["Original Function<br/>f(x)"] --> B["jit(f)"]
    B --> C["grad(jit(f))"]
    C --> D["vmap(grad(jit(f)))"]
    
    E["Execution Stack"] --> F["BatchTrace<br/>(vmap)"]
    F --> G["JVPTrace<br/>(grad)"]
    G --> H["DynamicJaxprTrace<br/>(jit)"]
    H --> I["Base Operations"]
    
    J["Outer → Inner"] -.trace order.-> E
    
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**Transformation Composition: Transformations stack with outermost applied first**

### Composition Examples

```python
# From test suite
jit(partial(jvp, f), (args, tangents))  # JIT of differentiation
jit(jit(f))                             # Nested JIT (flattened)
vmap(grad(f))                           # Per-example gradients
grad(jit(f))                            # Differentiate compiled function
```

Composition rules:
1. **Outermost transformation applied first** during tracing
2. **Transformations can wrap other transformed functions** (e.g., `jit(grad(f))`)
3. **Nested same-transformation optimizations** (e.g., `jit(jit(f))` → `jit(f)`)
4. **Primitive rules must handle all transformation combinations**

Sources: [tests/api_test.py:144-158](), [tests/core_test.py:126-158]()

## Staged API

JAX exposes a staged compilation API through three primary classes representing different stages of the transformation pipeline:

```mermaid
graph LR
    A["Wrapped Function<br/>(PjitFunction)"] --> B["trace()"]
    B --> C["Traced Stage<br/>(Jaxpr IR)"]
    
    C --> D["lower()"]
    D --> E["Lowered Stage<br/>(StableHLO/MLIR)"]
    
    E --> F["compile()"]
    F --> G["Compiled Stage<br/>(XLA Executable)"]
    
    A -.direct call.-> H["__call__()"]
    H -.traces, lowers,<br/>compiles, caches.-> G
    
    C -.args_info<br/>out_info.-> C
    E -.args_info<br/>out_info<br/>compiler_ir().-> E
    G -.args_info<br/>out_info<br/>input_shardings<br/>output_shardings.-> G
```

**Staged API: Explicit control over transformation stages**

### Stage Interfaces

| Stage | Class | Key Methods | Purpose |
|-------|-------|-------------|---------|
| Traced | `Traced` | `lower()`, `.jaxpr`, `.out_info` | Traced Jaxpr with metadata |
| Lowered | `Lowered` | `compile()`, `as_text()`, `compiler_ir()`, `cost_analysis()` | Compiler input (StableHLO) |
| Compiled | `Compiled` | `__call__()`, `as_text()`, `cost_analysis()`, `memory_analysis()` | Executable with execution info |

Each stage provides progressively more detailed information:
- **Traced**: Function structure, argument types, output types
- **Lowered**: Compiler IR, pre-optimization cost estimates
- **Compiled**: Input/output shardings, memory usage, optimized code

Sources: [jax/_src/stages.py:399-494](), [jax/_src/stages.py:532-661](), [jax/_src/stages.py:663-892]()

### Usage Pattern

```python
# Explicit staging (from tests)
f = jax.jit(lambda x: x + 1)
traced = f.trace(x)          # Get Traced with Jaxpr
lowered = traced.lower()      # Get Lowered with StableHLO
compiled = lowered.compile()  # Get Compiled executable
result = compiled(x)          # Execute

# Or use shortcuts
lowered = f.lower(x)          # trace + lower
compiled = f.lower(x).compile()
```

Sources: [tests/pmap_test.py:185-233]()

## Primitive-Based Implementation

All JAX transformations operate on primitives (low-level operations). Each primitive defines rules for each transformation:

```mermaid
graph TD
    A["Primitive<br/>(e.g., sin_p, mul_p)"] --> B["abstract_eval"]
    A --> C["JVP rule"]
    A --> D["transpose rule"]
    A --> E["batching rule"]
    A --> F["MLIR lowering"]
    
    B -.used by.-> G["JaxprTracer"]
    C -.used by.-> H["JVPTracer"]
    D -.used by.-> I["Reverse-mode AD"]
    E -.used by.-> J["BatchTracer"]
    F -.used by.-> K["Compilation"]
    
    L["User Operation<br/>jnp.sin(x)"] --> M["Maps to<br/>lax.sin_p"]
    M --> A
```

**Primitive System: Each primitive defines transformation behavior**

Primitive rules enable transformation composition:
- `abstract_eval`: Shape/dtype inference for tracing
- `JVP rule`: Forward-mode differentiation behavior
- `transpose rule`: Reverse-mode differentiation behavior  
- `batching rule`: How to handle vectorization
- `MLIR lowering`: Code generation

When transformations compose, primitive rules are applied in sequence according to the tracer stack.

Sources: [jax/core.py:22-23](), [jax/interpreters/ad.py:28-43](), [jax/interpreters/batching.py:20-32]()

## Relationship to Other Systems

Function transformations interact with several other JAX subsystems:

- **Core Architecture ([#2](#2))**: Transformations build on the tracer system and Jaxpr IR
- **LAX Primitives ([#2.2](#2.2))**: Transformations operate on primitive operations
- **Compilation Pipeline ([#2.3](#2.3))**: Transformations feed into MLIR lowering and XLA compilation
- **Sharding System ([#5.1](#5.1))**: Transformations respect array sharding annotations
- **Control Flow Primitives ([#4.5](#4.5))**: Special primitives like `cond`, `while_loop`, `scan` require special transformation rules

The transformation system is the primary user-facing interface to JAX's program transformation capabilities, abstracting the complexity of the underlying tracer and compilation infrastructure.

Sources: [tests/api_test.py:1-76](), [jax/_src/stages.py:1-60]()

---

