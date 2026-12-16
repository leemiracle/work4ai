<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 7 Interoperability · fetched 2026-11-17 -->

# Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/experimental/jax2tf/README.md](jax/experimental/jax2tf/README.md)
- [jax/experimental/jax2tf/call_tf.py](jax/experimental/jax2tf/call_tf.py)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md)
- [jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template](jax/experimental/jax2tf/g3doc/jax_primitives_coverage.md.template)
- [jax/experimental/jax2tf/jax2tf.py](jax/experimental/jax2tf/jax2tf.py)
- [jax/experimental/jax2tf/tests/call_tf_test.py](jax/experimental/jax2tf/tests/call_tf_test.py)
- [jax/experimental/jax2tf/tests/jax2tf_limitations.py](jax/experimental/jax2tf/tests/jax2tf_limitations.py)
- [jax/experimental/jax2tf/tests/jax2tf_test.py](jax/experimental/jax2tf/tests/jax2tf_test.py)
- [jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py](jax/experimental/jax2tf/tests/jax_primitives_coverage_test.py)
- [jax/experimental/jax2tf/tests/primitives_test.py](jax/experimental/jax2tf/tests/primitives_test.py)
- [jax/experimental/jax2tf/tests/shape_poly_test.py](jax/experimental/jax2tf/tests/shape_poly_test.py)
- [jax/experimental/jax2tf/tests/sharding_test.py](jax/experimental/jax2tf/tests/sharding_test.py)
- [jax/experimental/jax2tf/tests/tf_test_util.py](jax/experimental/jax2tf/tests/tf_test_util.py)

</details>



## Purpose and Scope

This document describes JAX's interoperability capabilities, focusing on how JAX programs can exchange data and execution with other frameworks. The primary interoperability mechanism is bidirectional integration with TensorFlow through the `jax2tf` module.

**Scope of this document:**
- Converting JAX functions to TensorFlow with `jax2tf.convert`
- Calling TensorFlow functions from JAX with `jax2tf.call_tf`
- Serialization strategies (native and graph-based)
- Shape polymorphism for flexible input shapes
- Testing infrastructure for interoperability

**Related pages:**
- For detailed JAX-TensorFlow interoperability examples and SavedModel export, see [JAX-TensorFlow Interoperability](#7.1)
- For JAX's compilation pipeline, see [Compilation Pipeline](#2.3)
- For XLA integration details, see [XLA Compiler Integration](#2.4)

## Interoperability Architecture

The JAX interoperability system provides bidirectional conversion between JAX and TensorFlow, enabling JAX functions to run in TensorFlow contexts and vice versa.

```mermaid
graph TB
    subgraph "JAX World"
        JF["JAX Function"]
        JA["JAX Arrays"]
        JP["JAX Primitives"]
        JG["JAX Gradients (jax.grad)"]
    end
    
    subgraph "Conversion Layer"
        J2T["jax2tf.convert"]
        CT["call_tf"]
        SHM["StableHLO Module"]
        XCM["XlaCallModule Op"]
    end
    
    subgraph "TensorFlow World"
        TF["TensorFlow Function"]
        TT["tf.Tensor"]
        TO["TensorFlow Ops"]
        TG["tf.GradientTape"]
        SM["SavedModel"]
    end
    
    JF -->|"convert()"| J2T
    J2T --> SHM
    SHM --> XCM
    XCM --> TF
    TF --> SM
    
    TF -->|"call_tf()"| CT
    CT --> JF
    
    JA -->|"to TF"| TT
    TT -->|"to JAX"| JA
    
    JG -.->|"custom_gradient"| J2T
    TG -.->|"vjp"| CT
    
    style J2T fill:#e1f5ff
    style CT fill:#ffe1e1
    style SHM fill:#fff4e1
    style XCM fill:#e1ffe1
```

**Diagram: Bidirectional JAX-TensorFlow Interoperability**

Sources: [jax/experimental/jax2tf/README.md:1-110](), [jax/experimental/jax2tf/jax2tf.py:14-89]()

## JAX to TensorFlow Conversion

The `jax2tf.convert` function transforms JAX functions into TensorFlow callables that can be executed in TensorFlow contexts, saved to SavedModel, or used with TensorFlow tooling.

### Conversion Flow

```mermaid
graph LR
    subgraph "Input"
        JF["JAX Function<br/>fun_jax"]
        JA["JAX Args"]
    end
    
    subgraph "jax2tf.convert"
        CVT["convert() entry"]
        NSI["NativeSerializationImpl"]
        EXP["export._export_internal"]
        MOD["MLIR Module<br/>Serialized"]
    end
    
    subgraph "TensorFlow Execution"
        CTF["converted_fun_tf"]
        XCM["XlaCallModule<br/>TF Op"]
        RES["TF Results"]
    end
    
    JF -->|"convert(fun_jax)"| CVT
    CVT --> NSI
    NSI -->|"export"| EXP
    EXP --> MOD
    
    JA --> CTF
    CTF -->|"contains"| XCM
    XCM -->|"executes"| MOD
    XCM --> RES
    
    style CVT fill:#e1f5ff
    style NSI fill:#ffe1e1
    style XCM fill:#e1ffe1
```

**Diagram: jax2tf.convert Execution Flow**

The conversion process involves:

1. **Entry Point**: `jax2tf.convert(fun_jax, ...)` wraps the JAX function
2. **Native Serialization**: `NativeSerializationImpl` handles the serialization strategy
3. **Export to StableHLO**: Uses `jax.export` to lower JAX to StableHLO MLIR
4. **XlaCallModule Wrapper**: Embeds the serialized module in a TensorFlow op

Sources: [jax/experimental/jax2tf/jax2tf.py:141-327](), [jax/experimental/jax2tf/jax2tf.py:330-392]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `convert()` | [jax/experimental/jax2tf/jax2tf.py:141-150]() | Main API function for JAX→TF conversion |
| `NativeSerializationImpl` | [jax/experimental/jax2tf/jax2tf.py:330-350]() | Manages native serialization via StableHLO |
| `converted_fun_tf` | [jax/experimental/jax2tf/jax2tf.py:244-325]() | Returned TensorFlow-callable function |
| `_run_exported_as_tf` | [jax/experimental/jax2tf/jax2tf.py:573-688]() | Executes exported StableHLO as XlaCallModule |

### Native Serialization Mode

Native serialization (the default mode since JAX 0.4.14) lowers JAX functions to StableHLO and executes them through the `XlaCallModule` TensorFlow op:

```mermaid
graph TD
    JF["JAX Function"]
    JIT["jax.jit wrapper"]
    EXP["jax.export"]
    SHLO["StableHLO MLIR"]
    SER["Serialized Module<br/>mlir_module_serialized"]
    
    XCM["XlaCallModule Op<br/>(TensorFlow)"]
    XLAC["XLA Compiler"]
    EXEC["Device Execution"]
    
    JF --> JIT
    JIT --> EXP
    EXP --> SHLO
    SHLO --> SER
    
    SER -->|"embedded in"| XCM
    XCM --> XLAC
    XLAC --> EXEC
    
    style SHLO fill:#fff4e1
    style XCM fill:#e1ffe1
```

**Diagram: Native Serialization Through StableHLO**

Key attributes of `XlaCallModule`:

- `module`: Serialized StableHLO bytes
- `version`: Calling convention version
- `Tout`: Output TensorFlow dtypes
- `Sout`: Output shapes (with None for dynamic dimensions)
- `platforms`: Target platforms (CPU, GPU, TPU)

Sources: [jax/experimental/jax2tf/jax2tf.py:573-688](), [jax/experimental/jax2tf/README.md:22-57]()

### Gradient Support

When `with_gradient=True` (default), `jax2tf.convert` adds a `tf.custom_gradient` that ensures TensorFlow autodiff delegates to JAX's VJP computation:

```mermaid
graph TB
    subgraph "Forward Pass"
        TFI["TF Input"]
        CVT["Converted JAX Function"]
        TFO["TF Output"]
    end
    
    subgraph "Custom Gradient"
        CG["tf.custom_gradient"]
        VJP["JAX vjp computation"]
        GFN["grad_fn_tf"]
    end
    
    subgraph "Backward Pass"
        TFCT["TF Cotangents"]
        CVTG["Converted Gradient"]
        TFGR["TF Gradients"]
    end
    
    TFI --> CVT
    CVT --> TFO
    CVT -.->|"wrapped with"| CG
    
    CG --> VJP
    VJP --> GFN
    
    TFCT --> GFN
    GFN --> CVTG
    CVTG --> TFGR
    
    style CG fill:#ffe1e1
    style VJP fill:#fff4e1
```

**Diagram: Gradient Computation via Custom Gradient**

The gradient function is created lazily when differentiation is requested:

1. Forward pass runs the converted JAX function
2. Residuals (primal inputs) are saved
3. On backward pass, `_make_custom_gradient_fn_tf` invokes `jax.vjp`
4. The JAX gradient is converted to TensorFlow and executed

Sources: [jax/experimental/jax2tf/jax2tf.py:512-570](), [jax/experimental/jax2tf/jax2tf.py:296-309]()

## TensorFlow to JAX Calling

The `jax2tf.call_tf` function enables JAX programs to invoke TensorFlow functions, with support for autodiff and multiple execution modes.

### Call TF Architecture

```mermaid
graph TB
    subgraph "JAX Context"
        JC["JAX Function<br/>with call_tf"]
        JARG["JAX Arrays"]
        VJP["JAX VJP"]
    end
    
    subgraph "call_tf Implementation"
        MC["make_call<br/>(custom_vjp)"]
        CTP["call_tf_p primitive"]
        IMPL["_call_tf_impl<br/>(op-by-op)"]
        LOWER["_call_tf_lowering<br/>(compiled)"]
    end
    
    subgraph "TensorFlow Context"
        TFF["TF Function<br/>callable_tf"]
        TFT["tf.Tensor"]
        TGT["tf.GradientTape<br/>(for VJP)"]
    end
    
    JC --> MC
    MC --> CTP
    CTP --> IMPL
    CTP --> LOWER
    
    IMPL -->|"eager mode"| TFF
    LOWER -->|"compiled"| TFF
    
    TFF --> TFT
    
    VJP --> TGT
    TGT --> TFF
    
    JARG -.->|"dlpack/convert"| TFT
    TFT -.->|"dlpack/convert"| JARG
    
    style MC fill:#e1f5ff
    style CTP fill:#ffe1e1
    style TGT fill:#fff4e1
```

**Diagram: call_tf Execution Modes**

Sources: [jax/experimental/jax2tf/call_tf.py:69-285](), [jax/experimental/jax2tf/call_tf.py:337-370]()

### Execution Modes

`call_tf` adapts to different JAX execution contexts:

| Context | Implementation | TF Execution Mode |
|---------|---------------|-------------------|
| Op-by-op (outside `jax.jit`) | `_call_tf_impl` [jax/experimental/jax2tf/call_tf.py:341-370]() | TensorFlow eager mode |
| JIT compiled | `_call_tf_lowering` [jax/experimental/jax2tf/call_tf.py:372-487]() | Compiled via `tf.function(jit_compile=True)` |
| Inside transformations | `_call_tf_abstract_eval` + lowering | Compiled StableHLO |

### Data Transfer

On GPU, `call_tf` uses DLPack to avoid data copying between JAX and TensorFlow:

```python
# From _call_tf_impl
if (isinstance(arg_jax, jax.Array) and
    list(arg_jax.devices())[0].platform in _DLPACK_PLATFORMS and
    dlpack.is_supported_dtype(arg_jax.dtype)):
  return tf.experimental.dlpack.from_dlpack(arg_jax.__dlpack__())
```

Sources: [jax/experimental/jax2tf/call_tf.py:343-354](), [jax/experimental/jax2tf/call_tf.py:64]()

### VJP Support

The `call_tf` primitive implements custom VJP by invoking TensorFlow's `tf.GradientTape`:

```mermaid
graph LR
    subgraph "Forward"
        JA["JAX Args"]
        FWD["make_call_vjp_fwd"]
        RES["Results"]
        RESID["Residuals<br/>(args)"]
    end
    
    subgraph "Backward"
        CT["Cotangents"]
        BWD["make_call_vjp_bwd"]
        TFVJP["tf_vjp_fun<br/>(tf.GradientTape)"]
        GRAD["Gradients"]
    end
    
    JA --> FWD
    FWD --> RES
    FWD --> RESID
    
    CT --> BWD
    RESID --> BWD
    BWD --> TFVJP
    TFVJP -->|"recursive call_tf"| GRAD
    
    style FWD fill:#e1f5ff
    style BWD fill:#ffe1e1
    style TFVJP fill:#fff4e1
```

**Diagram: call_tf Custom VJP Implementation**

The backward pass uses `call_tf` recursively to execute the TensorFlow VJP function, ensuring gradients respect TensorFlow's custom gradient definitions.

Sources: [jax/experimental/jax2tf/call_tf.py:218-282]()

## Shape Polymorphism

Shape polymorphism allows `jax2tf.convert` to produce TensorFlow functions that accept inputs with variable dimensions, useful for batch-size-agnostic models.

### Polymorphic Shape Specification

```mermaid
graph TB
    subgraph "Input Specification"
        PS["polymorphic_shapes<br/>'(b, 28, 28)'"]
        TS["tf.TensorSpec<br/>[None, 28, 28]"]
    end
    
    subgraph "Dimension Variables"
        DIMB["Dimension 'b'<br/>(batch size)"]
        DIM28A["Dimension 28<br/>(height)"]
        DIM28B["Dimension 28<br/>(width)"]
    end
    
    subgraph "JAX Tracing"
        AVAL["Abstract Values<br/>ShapedArray(b, 28, 28)"]
        JAXPR["Jaxpr with<br/>symbolic shapes"]
    end
    
    subgraph "TensorFlow Output"
        TFOUT["TF Function<br/>output shape: [None, ...]"]
    end
    
    PS --> DIMB
    PS --> DIM28A
    PS --> DIM28B
    TS --> DIMB
    
    DIMB --> AVAL
    DIM28A --> AVAL
    DIM28B --> AVAL
    
    AVAL --> JAXPR
    JAXPR --> TFOUT
    
    style PS fill:#e1f5ff
    style AVAL fill:#fff4e1
    style JAXPR fill:#ffe1e1
```

**Diagram: Shape Polymorphism Flow**

### Dimension Variable Syntax

Dimension specifications in `polymorphic_shapes` use:

- **String variables** (e.g., `"b"`, `"height"`): Symbolic dimensions ≥1
- **Integer constants** (e.g., `28`): Fixed dimensions
- **Underscore `_`**: Monomorphic dimension from `tf.TensorSpec`
- **Ellipsis `...`**: Series of underscores for remaining dimensions

Example from tests:
```python
# Function takes f32[batch, 28, 28] images
f_tf = jax2tf.convert(
    f_jax,
    polymorphic_shapes=["(b, 28, 28)"]
)
f_tf = tf.function(f_tf, autograph=False)
f_tf.get_concrete_function(tf.TensorSpec([None, 28, 28], tf.float32))
```

Sources: [jax/experimental/jax2tf/README.md:356-450](), [jax/experimental/jax2tf/tests/shape_poly_test.py:238-267]()

### Shape Constraints

For complex shape relationships, `polymorphic_constraints` enforces inequalities:

```python
# Ensure dimension 'a' is at least 8
jax2tf.convert(
    f_jax,
    polymorphic_shapes=["a"],
    polymorphic_constraints=["a >= 8"]
)
```

Sources: [jax/experimental/jax2tf/tests/shape_poly_test.py:323-329](), [jax/experimental/jax2tf/jax2tf.py:199-201]()

## Testing Infrastructure

JAX maintains comprehensive testing infrastructure to validate interoperability across primitives, dtypes, and devices.

### Test Harness System

```mermaid
graph TB
    subgraph "Test Definition"
        TH["test_harnesses.Harness"]
        GRP["group_name<br/>(primitive name)"]
        ARGS["arg_descriptors<br/>(test inputs)"]
        DTYPE["dtype"]
    end
    
    subgraph "Limitations"
        LIM["Jax2TfLimitation"]
        DEV["devices filter"]
        DTFILTER["dtypes filter"]
        MODE["modes<br/>(eager/graph/compiled)"]
    end
    
    subgraph "Test Execution"
        CONV["ConvertAndCompare"]
        JAX["JAX execution"]
        TF["TF execution"]
        CMP["Result comparison"]
    end
    
    TH --> GRP
    TH --> ARGS
    TH --> DTYPE
    
    TH --> LIM
    LIM --> DEV
    LIM --> DTFILTER
    LIM --> MODE
    
    TH --> CONV
    CONV --> JAX
    CONV --> TF
    JAX --> CMP
    TF --> CMP
    
    style TH fill:#e1f5ff
    style LIM fill:#ffe1e1
    style CONV fill:#fff4e1
```

**Diagram: Test Harness Architecture**

### Test Components

| Component | File | Purpose |
|-----------|------|---------|
| Harness definitions | [jax/_src/internal_test_util/test_harnesses.py]() | Define test cases for each primitive |
| Limitations | [jax/experimental/jax2tf/tests/jax2tf_limitations.py:28-98]() | Specify known issues by device/dtype |
| Primitive tests | [jax/experimental/jax2tf/tests/primitives_test.py:85-142]() | Parameterized tests for all primitives |
| Shape poly tests | [jax/experimental/jax2tf/tests/shape_poly_test.py:58-232]() | Test shape polymorphism |
| Call TF tests | [jax/experimental/jax2tf/tests/call_tf_test.py:71-520]() | Test TF→JAX calling |

### Limitation Tracking

The `Jax2TfLimitation` class tracks known issues:

```python
class Jax2TfLimitation:
    description: str           # What's limited
    devices: Sequence[str]     # Which devices
    dtypes: Sequence[DType]    # Which dtypes
    modes: Sequence[str]       # eager/graph/compiled
    expect_tf_error: bool      # Expected to fail
    custom_assert: Callable    # Custom comparison
    tol: float                 # Numerical tolerance
```

Example limitation:
```python
custom_numeric(
    dtypes=[np.float32],
    devices="cpu",
    modes=("eager", "graph", "compiled"),
    tol=1e-4
)
```

Sources: [jax/experimental/jax2tf/tests/jax2tf_limitations.py:28-83](), [jax/experimental/jax2tf/tests/primitives_test.py:100-141]()

## Serialization and Version Management

The interoperability system manages compatibility through versioned calling conventions and serialization formats.

### Calling Convention Version

```mermaid
graph LR
    subgraph "JAX Side"
        JEXP["jax.export<br/>calling_convention_version"]
        MAXJ["maximum_supported:<br/>current + N months"]
        MINJ["minimum_supported:<br/>current - 3 weeks"]
    end
    
    subgraph "TensorFlow Side"
        TFXLA["tfxla.call_module"]
        MAXT["maximum_supported_version()"]
    end
    
    subgraph "Compatibility"
        VER["Actual version used:<br/>min(JAX_max, TF_max)"]
        CHK["Version checking<br/>in _run_exported_as_tf"]
    end
    
    JEXP --> MAXJ
    JEXP --> MINJ
    TFXLA --> MAXT
    
    MAXJ --> VER
    MAXT --> VER
    VER --> CHK
    
    style VER fill:#e1f5ff
    style CHK fill:#ffe1e1
```

**Diagram: Version Compatibility Management**

Version checking ensures the serialized module can be loaded:

```python
# From _run_exported_as_tf
version = exported.calling_convention_version
max_supported_version = tfxla.call_module_maximum_supported_version()

if version > max_supported_version:
    raise NotImplementedError(
        f"XlaCallModule supports up to version {max_supported_version} "
        f"but module needs version {version}. "
        "You should upgrade TensorFlow."
    )
```

Sources: [jax/experimental/jax2tf/jax2tf.py:605-623](), [jax/experimental/jax2tf/tests/tf_test_util.py:183-195]()

### Backward and Forward Compatibility

| Time Window | Guarantee |
|-------------|-----------|
| **Backward (6 months)** | Code serialized today works with tooling built up to 6 months in the future |
| **Forward (3 weeks)** | Code serialized today works with tooling built up to 3 weeks in the past |

This is achieved through:
- StableHLO version compatibility guarantees
- XlaCallModule version negotiation
- Safety checks that can be disabled via `DisabledSafetyCheck`

Sources: [jax/experimental/jax2tf/README.md:154-160](), [jax/experimental/jax2tf/jax2tf.py:640-651]()

---

