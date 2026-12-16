<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 5 Runtime Execution · fetched 2026-11-17 -->

# Runtime Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/include/byteir/Transforms/GraphClusteringByDevice.h](compiler/include/byteir/Transforms/GraphClusteringByDevice.h)
- [compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp](compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp)
- [compiler/lib/Transforms/GraphClusteringByDevice.cpp](compiler/lib/Transforms/GraphClusteringByDevice.cpp)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir](compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir)
- [compiler/test/lib/Analysis/CMakeLists.txt](compiler/test/lib/Analysis/CMakeLists.txt)
- [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp](compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py)
- [runtime/README.md](runtime/README.md)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/build_and_test_e2e.sh](tests/build_and_test_e2e.sh)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir)
- [tests/numerical_test/torch_dynamo_e2e_testing/backend.py](tests/numerical_test/torch_dynamo_e2e_testing/backend.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/execute.py](tests/numerical_test/torch_dynamo_e2e_testing/execute.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py](tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py)

</details>



## Overview

The ByteIR Runtime (BRT) executes compiled machine learning models represented in the Byre dialect format. This page documents the runtime execution architecture, including session management, memory allocation, I/O binding, and execution APIs. For information about the compilation process that produces Byre artifacts, see [Compilation Pipeline](#4.1). For distributed execution across multiple GPUs, see [Distributed Execution](#5.2).

The runtime consumes outputs from the ByteIR compiler and provides Python APIs for model execution and profiling.

## Compiled Artifacts and Byre Format

The ByteIR compiler produces several artifacts that the runtime loads and executes:

| Artifact Type | File Extension | Target | Purpose |
|---------------|----------------|--------|---------|
| Byre MLIR | `.mlir` | Host | Host control flow and operation dispatch |
| Byre Bytecode | `.mlirbc` | Host | Serialized binary format of Byre MLIR |
| PTX Kernels | `.ptx` | CUDA | GPU kernel implementations |
| LLVM Bitcode | `.ll.bc` | CPU | CPU kernel implementations |
| AIT Libraries | `.so` | CUDA | Optimized GEMM/BMM/Softmax operations |

The Byre MLIR module contains:
- **Entry point function** marked with `byre.entry_point` attribute
- **`byre.compute` operations** representing kernel invocations
- **`byre.copy` operations** for memory transfers
- **Argument metadata** including shapes, dtypes, and memory spaces

Serialization and deserialization functions:
- [compiler/python/byteir/compile.py:169](): `byteir.serialize_byre()` - Write `.mlirbc` format
- [compiler/python/byteir/compile.py:170](): `byteir.deserialize_byre()` - Load `.mlirbc` format

**Sources:** [compiler/python/byteir/compile.py:163-173](), [compiler/python/byteir/compile.py:480-489](), [compiler/README.md:132-135]()

## BRT Session Architecture

```mermaid
graph TB
    subgraph "User Code"
        APP["Application<br/>(Python/C++)"]
    end
    
    subgraph "BRT Python API"
        BACKEND["BRTBackend<br/>brt/backend.py"]
        SESSION["brt.Session"]
        REQ["RequestContext<br/>(req)"]
    end
    
    subgraph "Memory Management"
        CUDA_ALLOC["caching_allocator_alloc<br/>(torch.cuda.memory)"]
        CUDA_FREE["caching_allocator_delete<br/>(torch.cuda.memory)"]
        CPU_ALLOC["malloc"]
    end
    
    subgraph "Execution"
        IO_BIND["I/O Binding<br/>bind_args()"]
        EXEC["Execute<br/>req.run()"]
        SYNC["Synchronize<br/>req.sync()"]
    end
    
    subgraph "Compiled Artifacts"
        BYRE_FILE["*.mlir / *.mlirbc"]
        PTX_FILE["*.ptx"]
        LLVMBC_FILE["*.ll.bc"]
        AIT_SO["*.so (AIT)"]
    end
    
    APP --> BACKEND
    BACKEND --> SESSION
    SESSION --> REQ
    SESSION -.loads.-> BYRE_FILE
    
    SESSION -.uses.-> CUDA_ALLOC
    SESSION -.uses.-> CUDA_FREE
    SESSION -.uses.-> CPU_ALLOC
    
    REQ --> IO_BIND
    IO_BIND --> EXEC
    EXEC --> SYNC
    
    EXEC -.dispatches.-> PTX_FILE
    EXEC -.dispatches.-> LLVMBC_FILE
    EXEC -.dispatches.-> AIT_SO
```

**Sources:** [runtime/python/brt/backend.py:8-27](), [tests/numerical_test/execute.py:141-154]()

### Session Lifecycle

The `brt.Session` class manages the entire lifecycle of model execution:

1. **Initialization**: Create session with device specification and memory allocators
2. **Loading**: Load Byre MLIR/MLIRBC file containing model definition
3. **Request Context Creation**: Create execution contexts for each inference request
4. **I/O Binding**: Bind input/output tensor pointers to argument offsets
5. **Execution**: Run the model
6. **Synchronization**: Wait for completion

**Session Creation (CUDA):**
```python
# From runtime/python/brt/backend.py:20-24
session = brt.Session(
    device="CUDA",
    alloc_func=caching_allocator_alloc,
    free_func=caching_allocator_delete
)
```

**Session Creation (CPU):**
```python
# From runtime/python/brt/backend.py:20-24
session = brt.Session(
    device="CPU",
    alloc_func=None,
    free_func=None
)
```

**Sources:** [runtime/python/brt/backend.py:20-26](), [runtime/README.md:70-72]()

### Memory Allocation Strategy

The runtime integrates with PyTorch's CUDA caching allocator for GPU memory:

- **CUDA**: Uses `torch.cuda.memory.caching_allocator_alloc` and `caching_allocator_delete`
- **CPU**: Uses standard malloc/free (allocator functions set to `None`)

This integration enables:
- Zero-copy execution with PyTorch tensors
- Efficient memory reuse through PyTorch's caching mechanism
- Reduced allocation overhead during inference

**Sources:** [runtime/python/brt/backend.py:12-19](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:34-41]()

## BRTBackend Python Interface

The `BRTBackend` class provides a high-level Python API for model execution. It wraps `brt.Session` and provides convenient methods for running inference and profiling.

```mermaid
graph LR
    subgraph "BRTBackend Class"
        INIT["__init__<br/>(byre_file_path, device)"]
        RUN["run(inputs)<br/>→ outputs"]
        RUN_OUT["run_with_outputs<br/>(inputs, outputs)"]
        PROFILE["profile(inputs)<br/>→ (outputs, avg_time)"]
        PROFILE_OUT["profile_with_outputs<br/>(inputs, outputs)<br/>→ avg_time"]
    end
    
    subgraph "Internal State"
        SESSION_OBJ["self.session"]
        REQ_OBJ["self.req"]
        SHAPES["self.input_shapes<br/>self.output_shapes"]
        DTYPES["self.input_dtypes<br/>self.output_dtypes"]
        OFFSETS["self.input_arg_offsets<br/>self.output_arg_offsets"]
    end
    
    INIT --> SESSION_OBJ
    INIT --> REQ_OBJ
    INIT --> SHAPES
    INIT --> DTYPES
    INIT --> OFFSETS
    
    RUN --> SESSION_OBJ
    RUN_OUT --> SESSION_OBJ
    PROFILE --> SESSION_OBJ
    PROFILE_OUT --> SESSION_OBJ
```

**Sources:** [runtime/python/brt/backend.py:8-142]()

### Class Initialization

[runtime/python/brt/backend.py:9-41]() shows the `BRTBackend.__init__` method:

1. **Device Selection**: Validates device is "cuda" or "cpu"
2. **Allocator Setup**: Configures appropriate memory allocators
3. **Session Creation**: Instantiates `brt.Session` with device and allocators
4. **Model Loading**: Calls `session.load(byre_file_path)`
5. **Request Context**: Creates `session.new_request_context(stream)`
6. **Metadata Caching**: Pre-fetches and caches input/output shapes, dtypes, and offsets

The cached metadata enables efficient shape/dtype validation without repeated queries to the session.

**Sources:** [runtime/python/brt/backend.py:9-41]()

### Execution Methods

#### `run(inputs, check=True)`

[runtime/python/brt/backend.py:62-79]() implements the basic execution interface:

1. **Validation**: Check input shapes/dtypes match expected (if `check=True`)
2. **Output Allocation**: Create empty tensors with correct shapes/dtypes
3. **I/O Binding**: Call `_bind_inputs()` and `_bind_outputs()`
4. **Execution**: `req.finish_io_binding()`, `req.run()`, `req.sync()`
5. **Return**: Output tensors

#### `run_with_outputs(inputs, outputs, check=True)`

[runtime/python/brt/backend.py:108-118]() allows pre-allocated outputs:

- Useful when outputs are already allocated (e.g., in-place operations)
- Validates both inputs and outputs
- Executes without additional allocation

#### `profile(inputs, check=True, warmup_trials=10, run_trials=50)`

[runtime/python/brt/backend.py:81-106]() measures execution performance:

1. Allocate outputs
2. Bind I/O
3. Warmup phase: Run `warmup_trials` iterations
4. Measurement phase: Time `run_trials` iterations
5. Return outputs and average time in milliseconds

#### `profile_with_outputs(inputs, outputs, check=True, warmup_trials=10, run_trials=50)`

[runtime/python/brt/backend.py:120-141]() profiles with pre-allocated outputs.

**Sources:** [runtime/python/brt/backend.py:62-141]()

### I/O Binding Implementation

The binding process maps PyTorch tensor data pointers to Byre argument offsets:

```mermaid
graph LR
    subgraph "Byre Arguments"
        ARG0["Arg Offset 0"]
        ARG1["Arg Offset 1"]
        ARG2["Arg Offset 2"]
        ARG_N["Arg Offset N"]
    end
    
    subgraph "PyTorch Tensors"
        T0["input[0].data_ptr()"]
        T1["input[1].data_ptr()"]
        T2["output[0].data_ptr()"]
        TN["output[M].data_ptr()"]
    end
    
    T0 -.bind.-> ARG0
    T1 -.bind.-> ARG1
    T2 -.bind.-> ARG2
    TN -.bind.-> ARG_N
```

[runtime/python/brt/backend.py:50-60]() implements the binding logic:
- `_bind_inputs()`: Creates list of `(offset, data_ptr)` tuples from `input_arg_offsets`
- `_bind_outputs()`: Creates list of `(offset, data_ptr)` tuples from `output_arg_offsets`
- Calls `req.bind_args()` with the offset-pointer pairs

**Sources:** [runtime/python/brt/backend.py:50-60]()

## Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Backend as "BRTBackend"
    participant Session as "brt.Session"
    participant Req as "RequestContext"
    participant Runtime as "BRT Runtime<br/>(C++)"
    
    App->>Backend: __init__(byre_file, device)
    Backend->>Session: Session(device, alloc, free)
    Backend->>Session: load(byre_file)
    Session-->>Backend: 
    Backend->>Session: new_request_context(stream)
    Session-->>Backend: req
    Backend->>Session: get_input_arg_offsets()
    Backend->>Session: get_output_arg_offsets()
    Backend->>Session: get_static_shape(offset)
    Backend->>Session: get_data_type(offset)
    Backend-->>App: BRTBackend instance
    
    App->>Backend: run(inputs)
    Backend->>Backend: _check_shape_dtype(inputs)
    Backend->>Backend: allocate outputs
    Backend->>Backend: _bind_inputs(inputs)
    Backend->>Backend: _bind_outputs(outputs)
    Backend->>Req: finish_io_binding()
    Backend->>Req: run()
    Req->>Runtime: dispatch byre.compute ops
    Runtime-->>Req: 
    Backend->>Req: sync()
    Req-->>Runtime: wait for completion
    Runtime-->>Backend: 
    Backend-->>App: outputs
```

**Sources:** [runtime/python/brt/backend.py:9-79](), [tests/numerical_test/execute.py:141-154]()

## Integration with Numerical Testing

The numerical testing framework demonstrates runtime usage patterns:

### MLIR Test Execution

[tests/numerical_test/execute.py:104-196]() shows the `compile_and_run_mlir` function:

1. **Data Generation**: `MLIRDataGenerator` creates random inputs based on MLIR function signature
2. **Golden Output**: Use `mhlo_tools.Interpreter` to generate reference outputs
3. **Compilation**: Call `byteir.compile()` to produce Byre artifacts
4. **Runtime Execution**: Create `BRTBackend` and execute
5. **Validation**: Compare BRT outputs against golden outputs using `torch.testing.assert_close`

### PyTorch Test Execution

[tests/numerical_test/execute.py:198-291]() shows the `compile_and_run_torch` function:

1. **Golden Trace**: Generate reference outputs from PyTorch model
2. **Frontend Compilation**: Use `torch_frontend.compile()` to produce StableHLO
3. **Backend Compilation**: Call `byteir.compile()` to produce Byre
4. **Execution**: Run through `BRTBackend`
5. **Validation**: Assert numerical closeness

**Sources:** [tests/numerical_test/execute.py:104-291]()

## PyTorch Dynamo Integration

The `ByteIRFunction` class in [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-80]() provides integration with PyTorch's `torch.compile` API:

```mermaid
graph TB
    subgraph "PyTorch Model"
        MODEL["torch.nn.Module"]
    end
    
    subgraph "torch.compile"
        DYNAMO["TorchDynamo<br/>(capture graph)"]
        BACKEND["byteir_compile_fx<br/>(backend function)"]
    end
    
    subgraph "ByteIR Compilation"
        FX["FX Graph"]
        STABLEHLO["StableHLO MLIR"]
        BYRE["Byre MLIR"]
    end
    
    subgraph "Runtime"
        BYTEIR_FN["ByteIRFunction"]
        BRT_SESSION["brt.Session"]
    end
    
    MODEL --> DYNAMO
    DYNAMO --> BACKEND
    BACKEND --> FX
    FX --> STABLEHLO
    STABLEHLO --> BYRE
    BYRE --> BYTEIR_FN
    BYTEIR_FN --> BRT_SESSION
```

### ByteIRFunction Class

[tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-80]() implements a callable wrapper:

**Initialization:**
- Creates `brt.Session` with CUDA caching allocators
- Loads compiled Byre module
- Creates request context with current CUDA stream
- Stores output shapes, dtypes, and none indices

**Execution (`__call__`):**
- Allocates output tensors on appropriate device
- Validates shapes match session expectations
- Binds input/output pointers via `req.bind_arg()`
- Calls `req.finish_io_binding()`, `req.run()`, `req.sync()`
- Inserts `None` values at appropriate positions (for optional outputs)

### torch.compile Backend

[tests/numerical_test/torch_dynamo_e2e_testing/backend.py:142-176]() implements `byteir_compile_fx`:

1. **Decomposition**: Apply decompositions to FX graph
2. **AOT Autograd**: Use `aot_autograd` to separate forward/backward graphs
3. **Flash Attention**: Replace attention patterns with custom implementations
4. **Compilation**: For each graph (forward/backward):
   - Preprocess FX graph
   - Compile to StableHLO via `torch_frontend.compile_dynamo_model()`
   - Compile to Byre via `byteir.compile()`
   - Create `ByteIRFunction` wrapper
5. **Return**: Compiled function that behaves like original PyTorch module

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-176](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:35-43]()

## Profiling and Performance Measurement

The runtime provides profiling capabilities through warmup and measurement phases:

### Profiling Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `warmup_trials` | 10 | Number of warmup iterations to stabilize performance |
| `run_trials` | 50 | Number of timed iterations for measurement |

### Profiling Workflow

[runtime/python/brt/backend.py:81-141]() implements profiling:

1. **I/O Setup**: Allocate and bind tensors (one-time cost)
2. **Warmup**: Execute `warmup_trials` iterations to:
   - Warm up GPU/CPU caches
   - Trigger JIT compilation if applicable
   - Stabilize GPU clock speeds
3. **Measurement**: 
   - Record start time
   - Execute `run_trials` iterations
   - Record end time
   - Compute average time per iteration in milliseconds

### Usage in Testing

[tests/numerical_test/execute.py:153-161]() shows profiling in numerical tests:

```python
# mode="numerical" → run_with_outputs (validation)
# mode="profile" → profile_with_outputs (performance)
if mode == "numerical":
    brt_backend.run_with_outputs(torch_inputs, torch_outputs)
else:
    avg_time = brt_backend.profile_with_outputs(torch_inputs, torch_outputs)
```

**Sources:** [runtime/python/brt/backend.py:81-141](), [tests/numerical_test/execute.py:104-196](), [tests/numerical_test/profiler.py]()

## Command-Line Tools

### Compiler Tool

[compiler/python/byteir/tools/compiler.py:1-46]() provides a command-line interface for compilation:

```bash
python -m byteir.tools.compiler input.mlir -o output.mlir \
    --target cuda \
    --gpu_arch sm_80 \
    --entry_func main
```

**Sources:** [compiler/python/byteir/tools/compiler.py:1-46](), [compiler/README.md:84-88]()

### Test Execution

[tests/build_and_test_e2e.sh:1-42]() shows end-to-end testing:

1. Build compiler, runtime, and frontends
2. Run numerical tests: `python3 tests/numerical_test/main.py --target all`
3. Run profiler tests: `python3 tests/numerical_test/profiler.py`
4. Run compatibility tests: `python3 tests/compatibility_test/main.py`

**Sources:** [tests/build_and_test_e2e.sh:1-42](), [tests/numerical_test/main.py:1-155]()

## Device Support

The runtime supports both CPU and CUDA execution:

### CUDA Support

- Requires PTX files generated by NVVM codegen pass
- Uses `torch.cuda.memory` caching allocator
- Supports CUDA streams for asynchronous execution
- Enables AIT library integration for optimized kernels

### CPU Support

- Uses LLVM bitcode files for kernel execution
- Standard malloc/free for memory allocation
- No stream parameter (synchronous execution)

Device is specified during `BRTBackend` initialization:
- [runtime/python/brt/backend.py:9-10](): `BRTBackend(byre_file_path, device="cuda")` or `device="cpu"`

**Sources:** [runtime/python/brt/backend.py:9-27](), [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/compile.py:405-489]()

## Error Handling and Validation

The runtime performs several validation checks:

### Shape and Dtype Validation

[runtime/python/brt/backend.py:43-48]() implements `_check_shape_dtype`:
- Compares tensor shapes against cached expected shapes
- Compares tensor dtypes against cached expected dtypes
- Raises assertion error on mismatch

### Execution-Time Checks

- Shape validation: Ensures input shapes match session expectations
- Offset validation: Verifies argument offsets are valid
- Device validation: Confirms tensors are on correct device

The `check` parameter (default `True`) enables/disables validation:
- Useful for debugging: Keep enabled to catch errors early
- Performance optimization: Disable in production after validation

**Sources:** [runtime/python/brt/backend.py:43-48](), [runtime/python/brt/backend.py:62-141]()

## Example Usage

### Basic Inference

```python
from brt.backend import BRTBackend
import torch

# Initialize backend
backend = BRTBackend("model.mlir", device="cuda")

# Prepare inputs
inputs = [torch.randn(1, 3, 224, 224, device="cuda")]

# Run inference
outputs = backend.run(inputs)
```

### Performance Profiling

```python
# Profile with custom trials
outputs, avg_time = backend.profile(
    inputs, 
    warmup_trials=20, 
    run_trials=100
)
print(f"Average time: {avg_time:.3f} ms")
```

### Pre-allocated Outputs

```python
# Allocate outputs manually
outputs = [torch.empty((1, 1000), device="cuda")]

# Run without additional allocation
backend.run_with_outputs(inputs, outputs)
```

**Sources:** [runtime/python/examples/add2.py](), [tests/numerical_test/execute.py:141-154]()

---

