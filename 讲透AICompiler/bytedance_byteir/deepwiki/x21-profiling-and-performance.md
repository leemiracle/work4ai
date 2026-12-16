<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Profiling and Performance · fetched 2026-11-17 -->

# Profiling and Performance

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



This document describes the profiling and performance measurement capabilities in ByteIR Runtime (BRT), including the profiling APIs, warmup configuration, timing methodology, and performance testing infrastructure. For information about general execution and session management, see [Session and Request Context](#5.1.1). For distributed execution performance, see [Distributed Execution](#5.2).

## Overview

ByteIR Runtime provides built-in profiling capabilities through the `BRTBackend` class, enabling performance measurement of compiled models on both CPU and CUDA devices. The profiling system supports configurable warmup trials, multiple execution runs for statistical accuracy, and millisecond-precision timing.

The profiling infrastructure is used in two primary contexts:
- **Runtime profiling**: Measuring execution time of compiled models through `BRTBackend.profile()` and `BRTBackend.profile_with_outputs()`
- **Compilation profiling**: Measuring compilation time and benchmarking generated kernels (AIT/Triton)

Sources: [runtime/python/brt/backend.py:1-145](), [tests/numerical_test/execute.py:104-195]()

## BRTBackend Profiling API

The `BRTBackend` class provides two profiling methods that measure model execution performance:

### profile() Method

The `profile()` method allocates output tensors, runs the model, and returns both outputs and timing information.

**Method Signature:**
```python
def profile(self, inputs, check=True, warmup_trials=10, run_trials=50)
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `inputs` | List[torch.Tensor] | Required | Input tensors for the model |
| `check` | bool | True | Validate input shapes and dtypes |
| `warmup_trials` | int | 10 | Number of warmup executions |
| `run_trials` | int | 50 | Number of timed executions |

**Returns:** `(outputs, avg_time)` where `outputs` is a list of output tensors and `avg_time` is the average execution time in milliseconds.

**Implementation Details:**
- Allocates output tensors matching expected shapes and dtypes
- Binds input and output tensors to the request context
- Executes warmup trials without timing
- Measures wall-clock time for all run trials using `time.time()`
- Synchronizes after each execution to ensure accurate timing
- Computes average time: `((end - start) * 1000) / run_trials`

Sources: [runtime/python/brt/backend.py:81-106]()

### profile_with_outputs() Method

The `profile_with_outputs()` method profiles execution when output tensors are pre-allocated by the caller, avoiding allocation overhead in measurements.

**Method Signature:**
```python
def profile_with_outputs(self, inputs, outputs, check=True, warmup_trials=10, run_trials=50)
```

**Parameters:** Same as `profile()`, but includes:
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `outputs` | List[torch.Tensor] | Required | Pre-allocated output tensors |

**Returns:** `avg_time` in milliseconds (does not return outputs since they're provided).

**Usage Pattern:**
This method is preferred in testing and benchmarking scenarios where:
- Output tensors are reused across multiple profile runs
- Memory allocation overhead should not affect timing
- The caller needs precise control over output buffer allocation

Sources: [runtime/python/brt/backend.py:120-141]()

## Profiling Workflow

```mermaid
sequenceDiagram
    participant User
    participant BRTBackend
    participant Session
    participant RequestContext
    participant Device as "Device (CPU/CUDA)"
    
    User->>BRTBackend: profile(inputs, warmup_trials=10, run_trials=50)
    BRTBackend->>BRTBackend: Allocate output tensors
    BRTBackend->>RequestContext: bind_args(inputs)
    BRTBackend->>RequestContext: bind_args(outputs)
    BRTBackend->>RequestContext: finish_io_binding()
    
    Note over BRTBackend,Device: Warmup Phase
    loop warmup_trials times
        BRTBackend->>RequestContext: run()
        RequestContext->>Device: Execute kernels
        Device-->>RequestContext: Complete
        BRTBackend->>RequestContext: sync()
    end
    
    Note over BRTBackend,Device: Timed Execution Phase
    BRTBackend->>BRTBackend: start = time.time()
    loop run_trials times
        BRTBackend->>RequestContext: run()
        RequestContext->>Device: Execute kernels
        Device-->>RequestContext: Complete
        BRTBackend->>RequestContext: sync()
    end
    BRTBackend->>BRTBackend: end = time.time()
    BRTBackend->>BRTBackend: avg = ((end-start)*1000)/run_trials
    
    BRTBackend-->>User: (outputs, avg_time_ms)
```

Sources: [runtime/python/brt/backend.py:81-141]()

## Warmup and Trial Configuration

### Warmup Trials

Warmup trials are critical for accurate performance measurement, particularly on CUDA devices, as they:
- Allow GPU kernel compilation and caching to complete
- Stabilize GPU clock frequencies
- Initialize memory allocators
- Populate instruction caches

**Default Configuration:** 10 warmup trials

**Rationale:** This default provides sufficient warmup for most models while keeping profiling time reasonable. For large models or complex GPU operations, users may increase this value.

### Run Trials

Run trials determine statistical accuracy of the timing measurement. More trials provide more stable averages but increase profiling time.

**Default Configuration:** 50 run trials

**Time Measurement:** Uses Python `time.time()` for wall-clock timing with microsecond precision. The `sync()` call after each trial ensures GPU operations complete before timing.

**Average Calculation:**
```python
avg = ((end - start) * 1000) / run_trials  # Convert to milliseconds
```

Sources: [runtime/python/brt/backend.py:81-141]()

## Performance Testing Framework

The numerical testing infrastructure includes integrated performance profiling capabilities.

### Test Execution Modes

The testing framework supports two modes controlled by the `--mode` argument:

| Mode | Description | Output |
|------|-------------|--------|
| `numerical` | Validates correctness against golden outputs | Pass/fail status, numerical error |
| `profile` | Measures execution performance | Average execution time (ms) |

### Profile Mode Usage

**Command-line invocation:**
```bash
python tests/numerical_test/main.py --target cuda --mode profile
```

**Test Result Structure:**

When running in profile mode, the `compile_and_run_mlir()` and `compile_and_run_torch()` functions return a `TestResult` with:
- `compilation_error`: None if compilation succeeded
- `runtime_error`: None if execution succeeded
- `numerical_error`: None (not checked in profile mode)
- `performance_result`: Average execution time in milliseconds

Sources: [tests/numerical_test/main.py:45-82](), [tests/numerical_test/execute.py:104-195]()

### Profiling Integration Example

```mermaid
graph TB
    TestRunner["Test Runner<br/>(main.py)"]
    ExecuteFunc["compile_and_run_mlir()<br/>compile_and_run_torch()"]
    ByteIRCompile["byteir.compile()"]
    BRTBackend["BRTBackend"]
    ProfileMethod["profile_with_outputs()"]
    TestResult["TestResult<br/>(performance_result)"]
    
    TestRunner -->|"mode='profile'"| ExecuteFunc
    ExecuteFunc -->|"Compile model"| ByteIRCompile
    ByteIRCompile -->|"Generate .rt.mlir"| BRTBackend
    BRTBackend -->|"Initialize"| ProfileMethod
    ProfileMethod -->|"warmup + timing"| TestResult
    ExecuteFunc -->|"Return"| TestResult
    
    style ProfileMethod fill:#f9f9f9
    style TestResult fill:#f9f9f9
```

Sources: [tests/numerical_test/main.py:45-147](), [tests/numerical_test/execute.py:104-195]()

## Compilation-Time Performance Measurement

Beyond runtime execution profiling, ByteIR measures compilation-time performance for specialized kernel generation.

### AIT/Triton Compilation Timing

The `IRProcessor` class tracks compilation time when generating AIT (AITemplate) or Triton kernels for Cat dialect operations.

**Compilation Time Measurement:**

```python
t_st = time.time()
# Compile all work items (Cat functions)
for func in work_items:
    # Parallel or sequential compilation
t_ed = time.time()
print("compilation finished in {}s".format(t_ed-t_st))
```

**Key Implementation Details:**
- Supports parallel compilation with configurable worker processes
- Maximum parallelism limited by available CUDA devices: `MAX_COMPILATION_PARALLELISM = torch.cuda.device_count()`
- Compilation time printed to console for visibility
- Uses multiprocessing pool when `compile_parallelism > 1`

Sources: [compiler/python/byteir/dialects/cat/ir_processor.py:135-148](), [compiler/python/byteir/dialects/cat/ir_processor.py:217-243]()

### Kernel Benchmarking

The `IRProcessor` provides a `benchmark()` method for profiling individual compiled kernels:

**Method Signature:**
```python
def benchmark(self, func_name=None, backend="ait", num_trials=5)
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `func_name` | str | None | Function name to benchmark (defaults to first function) |
| `backend` | str | "ait" | Backend to use ("ait" or "triton") |
| `num_trials` | int | 5 | Number of benchmark trials |

This method compiles the specified function and executes its benchmark routine, which is implemented by the backend-specific builder (AITBuilder or TRITONTBuilder).

Sources: [compiler/python/byteir/dialects/cat/ir_processor.py:266-273]()

## Performance Measurement Components

```mermaid
graph TB
    subgraph "Runtime Profiling"
        BRTBackend_profile["BRTBackend.profile()"]
        BRTBackend_profile_with["BRTBackend.profile_with_outputs()"]
        time_module["time.time()"]
        req_sync["RequestContext.sync()"]
    end
    
    subgraph "Test Framework Profiling"
        numerical_test["numerical_test/main.py"]
        execute_py["execute.py"]
        TestResult["TestResult<br/>(performance_result)"]
    end
    
    subgraph "Compilation Profiling"
        IRProcessor["IRProcessor"]
        ait_compile["AIT Compilation<br/>(_parallel_ait_compile)"]
        tit_compile["Triton Compilation<br/>(_parallel_tit_compile)"]
        benchmark["benchmark()"]
    end
    
    BRTBackend_profile --> time_module
    BRTBackend_profile --> req_sync
    BRTBackend_profile_with --> time_module
    BRTBackend_profile_with --> req_sync
    
    numerical_test --> execute_py
    execute_py --> BRTBackend_profile_with
    execute_py --> TestResult
    
    IRProcessor --> ait_compile
    IRProcessor --> tit_compile
    IRProcessor --> benchmark
    
    style BRTBackend_profile fill:#f9f9f9
    style BRTBackend_profile_with fill:#f9f9f9
    style TestResult fill:#f9f9f9
```

Sources: [runtime/python/brt/backend.py:1-145](), [tests/numerical_test/main.py:1-155](), [tests/numerical_test/execute.py:1-291](), [compiler/python/byteir/dialects/cat/ir_processor.py:1-297]()

## Usage Examples

### Example 1: Basic Profiling

```python
from brt.backend import BRTBackend
import torch

# Initialize backend
backend = BRTBackend("model.rt.mlir", device="cuda")

# Prepare inputs
inputs = [torch.randn(128, 256, device="cuda")]

# Profile with defaults (10 warmup, 50 trials)
outputs, avg_time = backend.profile(inputs)
print(f"Average execution time: {avg_time:.2f} ms")
```

### Example 2: Custom Trial Configuration

```python
# Profile with more warmup for stability
outputs, avg_time = backend.profile(
    inputs,
    warmup_trials=20,  # More warmup for large models
    run_trials=100     # More trials for stable statistics
)
```

### Example 3: Pre-allocated Outputs

```python
# Pre-allocate outputs for repeated profiling
outputs = [torch.empty(128, 512, device="cuda")]

# Profile without allocation overhead
avg_time = backend.profile_with_outputs(
    inputs, 
    outputs,
    warmup_trials=10,
    run_trials=50
)
```

Sources: [runtime/python/brt/backend.py:81-141]()

## Performance Considerations

### Timing Accuracy

**Synchronization:** The `sync()` method ensures GPU operations complete before timing measurements. On CUDA, this translates to `cudaStreamSynchronize()` or `cudaDeviceSynchronize()`.

**Precision:** Python's `time.time()` provides microsecond precision on most systems, sufficient for measuring typical model execution times (>0.1ms).

**Overhead:** The profiling infrastructure introduces minimal overhead:
- I/O binding occurs once before all trials
- `run()` and `sync()` are lightweight C++ calls
- No Python-level data copying during timed execution

### Optimization for Profiling

To obtain accurate and representative performance measurements:

1. **Use sufficient warmup**: Default 10 trials work for most cases, but increase for:
   - Large models with many unique kernels
   - First runs after system boot (cold caches)
   - Operations with adaptive optimization (e.g., cuBLAS autotuning)

2. **Configure appropriate run trials**: Default 50 trials balance accuracy and time. Increase for:
   - Very fast operations (<1ms) where timing variance is high
   - Performance regression testing requiring high confidence
   - Operations with high variance (e.g., dynamic control flow)

3. **Pre-allocate outputs**: Use `profile_with_outputs()` when:
   - Comparing multiple models with same output shapes
   - Measuring raw execution time without allocation
   - Running many profile iterations

4. **Disable shape/dtype checks**: Set `check=False` in production profiling to eliminate validation overhead (only safe when inputs are guaranteed valid).

Sources: [runtime/python/brt/backend.py:81-141]()

---

