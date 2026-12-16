<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Session and Request Context · fetched 2026-11-17 -->

# Session and Request Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [runtime/README.md](runtime/README.md)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)

</details>



## Purpose and Scope

This document explains the ByteIR Runtime (BRT) session and request context architecture, which forms the core execution interface for running compiled ByteIR models. The session manages device resources and compiled modules, while request contexts handle per-execution state including I/O binding and kernel execution.

For information about the compilation process that produces the `.mlir` or `.mlirbc` files consumed by sessions, see [4.1](#4.1). For distributed execution patterns, see [5.2](#5.2). For profiling and performance measurement details, see [5.1.2](#5.1.2).

## Session and Request Context Architecture

The BRT execution model separates long-lived resource management (sessions) from per-request execution state (request contexts). A single session can create multiple request contexts, enabling concurrent execution or sequential runs with different inputs.

```mermaid
graph TB
    subgraph "Session Layer"
        SESSION["brt.Session"]
        DEVICE_INFO["Device Type<br/>(CUDA/CPU)"]
        ALLOCATOR["Memory Allocators<br/>alloc_func<br/>free_func"]
        MODULE_METADATA["Module Metadata<br/>input_arg_offsets<br/>output_arg_offsets<br/>static shapes<br/>data types"]
        COMPILED_MODULE["Loaded ByRE Module<br/>.mlir or .mlirbc"]
    end
    
    subgraph "Request Context Layer"
        REQ1["RequestContext #1"]
        REQ2["RequestContext #2"]
        STREAM1["CUDA Stream #1"]
        STREAM2["CUDA Stream #2"]
        IO_BINDING1["I/O Binding State"]
        IO_BINDING2["I/O Binding State"]
        EXEC_STATE1["Execution State"]
        EXEC_STATE2["Execution State"]
    end
    
    subgraph "Execution"
        BIND["bind_args()"]
        FINISH["finish_io_binding()"]
        RUN["run()"]
        SYNC["sync()"]
    end
    
    SESSION --> DEVICE_INFO
    SESSION --> ALLOCATOR
    SESSION --> MODULE_METADATA
    SESSION --> COMPILED_MODULE
    
    SESSION -->|"new_request_context(stream)"| REQ1
    SESSION -->|"new_request_context(stream)"| REQ2
    
    REQ1 --> STREAM1
    REQ1 --> IO_BINDING1
    REQ1 --> EXEC_STATE1
    
    REQ2 --> STREAM2
    REQ2 --> IO_BINDING2
    REQ2 --> EXEC_STATE2
    
    REQ1 --> BIND
    BIND --> FINISH
    FINISH --> RUN
    RUN --> SYNC
```

**Diagram: BRT Session and Request Context Architecture**

Sources: [runtime/python/brt/backend.py:1-145]()

## Session Lifecycle

### Session Creation

A `brt.Session` is created by specifying the device type and optional memory allocator functions. For CUDA execution, PyTorch's caching allocator is typically used to share memory management with the PyTorch runtime.

**Session Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `device` | string | Device type: `"CUDA"` or `"CPU"` (uppercase) |
| `alloc_func` | function | Memory allocation function (optional, device-specific) |
| `free_func` | function | Memory deallocation function (optional, device-specific) |

```mermaid
graph LR
    subgraph "CUDA Path"
        CUDA_SESSION["brt.Session<br/>device='CUDA'"]
        TORCH_ALLOC["torch.cuda.memory<br/>.caching_allocator_alloc"]
        TORCH_FREE["torch.cuda.memory<br/>.caching_allocator_delete"]
        CUDA_STREAM["torch.cuda.current_stream()<br/>._as_parameter_.value"]
    end
    
    subgraph "CPU Path"
        CPU_SESSION["brt.Session<br/>device='CPU'"]
        NO_ALLOC["alloc_func=None"]
        NO_FREE["free_func=None"]
        NO_STREAM["stream=None"]
    end
    
    CUDA_SESSION --> TORCH_ALLOC
    CUDA_SESSION --> TORCH_FREE
    CUDA_SESSION --> CUDA_STREAM
    
    CPU_SESSION --> NO_ALLOC
    CPU_SESSION --> NO_FREE
    CPU_SESSION --> NO_STREAM
```

**Diagram: Device-Specific Session Initialization**

Sources: [runtime/python/brt/backend.py:9-27]()

### Loading Compiled Modules

After creating a session, the compiled ByRE module is loaded using `session.load(byre_file_path)`. The module file can be either a text `.mlir` file or a binary `.mlirbc` file produced by the ByteIR compiler.

**Module Loading Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Session as brt.Session
    participant Module as Loaded Module
    participant Metadata as Module Metadata
    
    Client->>Session: __init__(device, alloc_func, free_func)
    Session-->>Client: session instance
    
    Client->>Session: load(byre_file_path)
    Session->>Module: Parse ByRE MLIR/MLIRBC
    Module->>Metadata: Extract function signatures
    Module->>Metadata: Extract arg offsets
    Module->>Metadata: Extract shape/dtype info
    Session-->>Client: load complete
    
    Client->>Session: get_input_arg_offsets()
    Session-->>Client: [offset0, offset1, ...]
    
    Client->>Session: get_output_arg_offsets()
    Session-->>Client: [offsetN, offsetN+1, ...]
    
    Client->>Session: get_static_shape(offset)
    Session-->>Client: shape tuple
    
    Client->>Session: get_data_type(offset)
    Session-->>Client: dtype enum
```

**Diagram: Module Loading and Metadata Extraction Sequence**

Sources: [runtime/python/brt/backend.py:20-41]()

### Session Metadata API

The session provides methods to query metadata about the compiled module's entry point:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_input_arg_offsets()` | list[int] | Argument offsets for input tensors |
| `get_output_arg_offsets()` | list[int] | Argument offsets for output tensors |
| `get_static_shape(offset)` | tuple[int] | Static shape of tensor at given offset |
| `get_data_type(offset)` | enum | Data type of tensor at given offset |

**Static Shape Model Assumptions:** The current BRT implementation assumes all tensors have static shapes known at compile time, enabling efficient memory planning and kernel dispatch. This is enforced by the `use-bare-ptr-memref-call-conv=true` compilation option.

Sources: [runtime/python/brt/backend.py:29-41](), [compiler/python/byteir/compile.py:97-98]()

## Request Context

### Request Context Creation

A request context represents a single execution instance. Multiple request contexts can be created from a single session, each associated with its own CUDA stream (for GPU execution) or execution thread (for CPU execution).

**Request Context Creation:**

```python
req = session.new_request_context(stream)
```

For CUDA execution, `stream` is the raw stream handle obtained from `torch.cuda.current_stream()._as_parameter_.value`. For CPU execution, `stream` is `None`.

Sources: [runtime/python/brt/backend.py:26]()

### I/O Binding

Request contexts use an offset-based binding mechanism to associate input and output tensors with the compiled function's arguments. Each argument has a unique offset determined during compilation.

**Binding Flow:**

```mermaid
graph TB
    subgraph "Tensor Preparation"
        INPUT_TENSORS["Input Tensors<br/>(torch.Tensor)"]
        OUTPUT_TENSORS["Output Tensors<br/>(torch.Tensor)"]
        DATA_PTR1["input.data_ptr()"]
        DATA_PTR2["output.data_ptr()"]
    end
    
    subgraph "Offset Mapping"
        INPUT_OFFSETS["input_arg_offsets<br/>[0, 1, 2]"]
        OUTPUT_OFFSETS["output_arg_offsets<br/>[3, 4]"]
    end
    
    subgraph "Binding State"
        REQ["RequestContext"]
        BIND_ARGS["bind_args([(offset, ptr), ...])"]
        FINISH_IO["finish_io_binding()"]
    end
    
    INPUT_TENSORS --> DATA_PTR1
    OUTPUT_TENSORS --> DATA_PTR2
    
    DATA_PTR1 --> BIND_ARGS
    DATA_PTR2 --> BIND_ARGS
    INPUT_OFFSETS --> BIND_ARGS
    OUTPUT_OFFSETS --> BIND_ARGS
    
    BIND_ARGS --> REQ
    REQ --> FINISH_IO
```

**Diagram: I/O Binding Process**

**Binding Implementation:**

The binding process involves three steps:

1. **Prepare offset-pointer pairs** for inputs and outputs
2. **Call `req.bind_args()`** with the list of `(offset, data_ptr)` tuples
3. **Call `req.finish_io_binding()`** to finalize the bindings

Sources: [runtime/python/brt/backend.py:50-60]()

### Execution Flow

Once I/O binding is complete, the request context can execute the compiled model. The execution follows a three-step pattern: `run()`, `sync()`, and result retrieval.

**Standard Execution Pattern:**

```mermaid
sequenceDiagram
    participant Client
    participant ReqCtx as RequestContext
    participant Device as GPU/CPU Device
    participant Output as Output Tensors
    
    Client->>ReqCtx: bind_args(input_bindings)
    Client->>ReqCtx: bind_args(output_bindings)
    Client->>ReqCtx: finish_io_binding()
    
    Client->>ReqCtx: run()
    ReqCtx->>Device: Launch kernels
    Device-->>Device: Execute asynchronously
    
    Client->>ReqCtx: sync()
    ReqCtx->>Device: Wait for completion
    Device-->>ReqCtx: Execution complete
    
    ReqCtx-->>Client: Execution finished
    Client->>Output: Read results
```

**Diagram: Request Context Execution Sequence**

**Execution Methods:**

| Method | Behavior | Use Case |
|--------|----------|----------|
| `run()` | Launch execution (asynchronous on CUDA) | Start computation |
| `sync()` | Wait for completion | Ensure results are ready |

The `run()` method returns immediately for CUDA execution, allowing the host to continue processing while kernels execute on the GPU. The `sync()` method blocks until all GPU work completes.

Sources: [runtime/python/brt/backend.py:75-77]()

## BRTBackend Wrapper

The `BRTBackend` class provides a high-level Python wrapper around the session and request context API, optimized for static-shape models.

### BRTBackend Architecture

```mermaid
graph TB
    subgraph "BRTBackend Initialization"
        CONSTRUCTOR["__init__<br/>(byre_file_path, device)"]
        CREATE_SESSION["brt.Session(device, alloc_func, free_func)"]
        LOAD_MODULE["session.load(byre_file_path)"]
        CREATE_REQ["session.new_request_context(stream)"]
        CACHE_METADATA["Cache shapes and dtypes<br/>for all inputs/outputs"]
    end
    
    subgraph "Cached Metadata"
        INPUT_SHAPES["self.input_shapes"]
        INPUT_DTYPES["self.input_dtypes"]
        OUTPUT_SHAPES["self.output_shapes"]
        OUTPUT_DTYPES["self.output_dtypes"]
        INPUT_OFFSETS["self.input_arg_offsets"]
        OUTPUT_OFFSETS["self.output_arg_offsets"]
    end
    
    subgraph "Execution Methods"
        RUN["run(inputs)"]
        RUN_WITH_OUTPUTS["run_with_outputs(inputs, outputs)"]
        PROFILE["profile(inputs)"]
        PROFILE_WITH_OUTPUTS["profile_with_outputs(inputs, outputs)"]
    end
    
    CONSTRUCTOR --> CREATE_SESSION
    CREATE_SESSION --> LOAD_MODULE
    LOAD_MODULE --> CREATE_REQ
    CREATE_REQ --> CACHE_METADATA
    
    CACHE_METADATA --> INPUT_SHAPES
    CACHE_METADATA --> INPUT_DTYPES
    CACHE_METADATA --> OUTPUT_SHAPES
    CACHE_METADATA --> OUTPUT_DTYPES
    CACHE_METADATA --> INPUT_OFFSETS
    CACHE_METADATA --> OUTPUT_OFFSETS
    
    INPUT_SHAPES --> RUN
    INPUT_SHAPES --> RUN_WITH_OUTPUTS
    INPUT_SHAPES --> PROFILE
    INPUT_SHAPES --> PROFILE_WITH_OUTPUTS
```

**Diagram: BRTBackend Class Structure**

### Key Features

**Static Shape Optimization:** During initialization, `BRTBackend` queries and caches shape and dtype information for all inputs and outputs. This eliminates repeated metadata queries during execution and enables automatic output tensor allocation.

**Memory Management Integration:** For CUDA execution, `BRTBackend` integrates with PyTorch's caching allocator (`torch.cuda.memory.caching_allocator_alloc` and `caching_allocator_delete`). This enables efficient memory reuse and avoids fragmentation when mixing PyTorch and BRT operations.

**Stream Integration:** The backend captures the current PyTorch CUDA stream during initialization, ensuring BRT operations execute on the same stream as surrounding PyTorch operations, maintaining correct ordering without explicit synchronization.

Sources: [runtime/python/brt/backend.py:8-42]()

### Execution API

The `BRTBackend` class provides four execution methods:

**Method Comparison:**

| Method | Output Allocation | Return Value | Use Case |
|--------|-------------------|--------------|----------|
| `run(inputs)` | Automatic | `List[torch.Tensor]` | Simple inference |
| `run_with_outputs(inputs, outputs)` | Pre-allocated | None | Reused output buffers |
| `profile(inputs)` | Automatic | `(List[torch.Tensor], float)` | Performance measurement with allocation |
| `profile_with_outputs(inputs, outputs)` | Pre-allocated | `float` | Performance measurement without allocation |

**Implementation: `run()` method**

```mermaid
graph TB
    RUN_START["run(inputs, check=True)"]
    
    CHECK{"check=True?"}
    VALIDATE["_check_shape_dtype(inputs,<br/>self.input_shapes,<br/>self.input_dtypes)"]
    
    ALLOC["Allocate output tensors<br/>torch.empty(shape, dtype, device)"]
    
    BIND_IN["_bind_inputs(inputs)"]
    BIND_OUT["_bind_outputs(outputs)"]
    
    FINISH["req.finish_io_binding()"]
    EXECUTE["req.run()"]
    SYNC["req.sync()"]
    
    RETURN["return outputs"]
    
    RUN_START --> CHECK
    CHECK -->|Yes| VALIDATE
    CHECK -->|No| ALLOC
    VALIDATE --> ALLOC
    
    ALLOC --> BIND_IN
    BIND_IN --> BIND_OUT
    BIND_OUT --> FINISH
    FINISH --> EXECUTE
    EXECUTE --> SYNC
    SYNC --> RETURN
```

**Diagram: `run()` Method Flow**

Sources: [runtime/python/brt/backend.py:62-79]()

### Shape and Dtype Validation

The `BRTBackend` performs automatic validation of input and output tensors against the cached metadata when `check=True` (default):

**Validation Checks:**
- Tensor shape matches expected shape
- Tensor dtype matches expected dtype
- Number of tensors matches expected count

This validation catches common errors before execution, providing clear error messages rather than cryptic runtime failures.

Sources: [runtime/python/brt/backend.py:43-48]()

## Execution Patterns

### Pattern 1: Simple Execution with Automatic Output Allocation

The simplest execution pattern uses `run()`, which automatically allocates output tensors:

```python
backend = BRTBackend(mlir_file_path, device="cuda")
outputs = backend.run(inputs, check=True)
```

This pattern is suitable for one-off inference or when output tensors are not reused.

Sources: [runtime/python/brt/backend.py:62-79]()

### Pattern 2: Execution with Pre-Allocated Outputs

For repeated execution or integration with existing tensor buffers, `run_with_outputs()` accepts pre-allocated output tensors:

```python
backend = BRTBackend(mlir_file_path, device="cuda")

# Allocate outputs once
outputs = [torch.empty(shape, dtype=dtype, device=device)
           for shape, dtype in zip(backend.output_shapes, backend.output_dtypes)]

# Reuse outputs across multiple runs
for inputs in input_batch:
    backend.run_with_outputs(inputs, outputs, check=True)
    # Process outputs...
```

This pattern reduces allocation overhead and memory fragmentation for high-throughput scenarios.

Sources: [runtime/python/brt/backend.py:108-118](), [tests/numerical_test/execute.py:141-152]()

### Pattern 3: Profiling with Warmup

Performance measurement requires warmup iterations to account for GPU kernel launch overhead and memory initialization:

```python
backend = BRTBackend(mlir_file_path, device="cuda")

outputs, avg_time_ms = backend.profile(
    inputs,
    check=True,
    warmup_trials=10,
    run_trials=50
)

print(f"Average execution time: {avg_time_ms:.3f} ms")
```

The `profile()` method performs `warmup_trials` executions to warm up the GPU and memory subsystem, then times `run_trials` executions to compute the average latency.

Sources: [runtime/python/brt/backend.py:81-106]()

### Pattern 4: Profiling with Pre-Allocated Outputs

For accurate profiling that excludes allocation overhead, `profile_with_outputs()` measures only execution time:

```python
backend = BRTBackend(mlir_file_path, device="cuda")

# Pre-allocate outputs
outputs = [torch.empty(shape, dtype=dtype, device=device)
           for shape, dtype in zip(backend.output_shapes, backend.output_dtypes)]

avg_time_ms = backend.profile_with_outputs(
    inputs,
    outputs,
    check=True,
    warmup_trials=10,
    run_trials=50
)
```

This pattern provides the most accurate execution time measurement for comparing different compilation strategies or kernel implementations.

Sources: [runtime/python/brt/backend.py:120-141](), [tests/numerical_test/execute.py:153-161]()

## Usage in Numerical Testing

The numerical test framework demonstrates production usage patterns for the session and request context API:

```mermaid
graph TB
    subgraph "Test Setup"
        MLIR_FILE["MHLO/StableHLO<br/>test file"]
        DATA_GEN["MLIRDataGenerator<br/>generate_np_inputs()"]
        GOLDEN["Golden Reference<br/>mhlo_tools.Interpreter"]
    end
    
    subgraph "ByteIR Execution"
        COMPILE["byteir.compile()<br/>MLIR → ByRE"]
        BYRE_FILE[".rt.mlir file"]
        BACKEND["BRTBackend(byre_file, device)"]
        TORCH_INPUTS["Convert np arrays<br/>to torch tensors"]
        TORCH_OUTPUTS["Allocate output tensors<br/>generate_torch_outputs()"]
        EXECUTE["backend.run_with_outputs(inputs, outputs)"]
    end
    
    subgraph "Validation"
        COMPARE["torch.testing.assert_close(golden, outputs)"]
        PASS["Test Pass"]
        FAIL["Test Fail"]
    end
    
    MLIR_FILE --> DATA_GEN
    MLIR_FILE --> GOLDEN
    DATA_GEN --> GOLDEN
    
    MLIR_FILE --> COMPILE
    COMPILE --> BYRE_FILE
    BYRE_FILE --> BACKEND
    DATA_GEN --> TORCH_INPUTS
    TORCH_INPUTS --> EXECUTE
    TORCH_OUTPUTS --> EXECUTE
    BACKEND --> EXECUTE
    
    GOLDEN --> COMPARE
    EXECUTE --> COMPARE
    
    COMPARE -->|Pass| PASS
    COMPARE -->|Fail| FAIL
```

**Diagram: Numerical Testing Flow Using BRTBackend**

The numerical test infrastructure uses `BRTBackend` with pre-allocated outputs to validate correctness against golden reference implementations. This pattern ensures zero-copy execution and accurate performance measurement.

Sources: [tests/numerical_test/execute.py:104-195]()

---

