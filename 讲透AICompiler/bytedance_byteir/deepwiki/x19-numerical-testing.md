<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Numerical Testing · fetched 2026-11-17 -->

# Numerical Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Transforms/GraphClusteringByDevice.h](compiler/include/byteir/Transforms/GraphClusteringByDevice.h)
- [compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp](compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp)
- [compiler/lib/Transforms/GraphClusteringByDevice.cpp](compiler/lib/Transforms/GraphClusteringByDevice.cpp)
- [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir](compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir)
- [compiler/test/lib/Analysis/CMakeLists.txt](compiler/test/lib/Analysis/CMakeLists.txt)
- [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp](compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py)
- [tests/build_and_test_e2e.sh](tests/build_and_test_e2e.sh)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir)
- [tests/numerical_test/torch_dynamo_e2e_testing/backend.py](tests/numerical_test/torch_dynamo_e2e_testing/backend.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/execute.py](tests/numerical_test/torch_dynamo_e2e_testing/execute.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py](tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py)

</details>



## Purpose and Scope

The Numerical Testing infrastructure validates the correctness of ByteIR's compiler and runtime by comparing execution results against reference implementations. This page documents the test framework architecture, test case structure, golden output generation, and execution workflows.

For information about TorchDynamo integration tests specifically, see [TorchDynamo E2E Tests](#6.1.2). For profiling and performance testing, see [Profiling and Performance](#5.1.2).

## Overview

The numerical test framework operates at multiple abstraction levels to ensure correctness across the compilation pipeline:

```mermaid
graph TB
    subgraph "Test Entry Point"
        MAIN["tests/numerical_test/main.py<br/>--target all|cpu|cuda"]
    end
    
    subgraph "Test Categories"
        MLIR["MLIR Tests<br/>*.mlir files in<br/>mlir_tests/ops/<br/>mlir_tests/cpu_ops/"]
        TORCH["PyTorch Module Tests<br/>torch_frontend.compile"]
        DYNAMO["TorchDynamo Tests<br/>torch.compile backend"]
    end
    
    subgraph "Golden Generation"
        MHLO_INTERP["mhlo_tools.Interpreter<br/>Reference MHLO execution"]
        ONNX_RT["ONNX Runtime<br/>Reference execution"]
        TORCH_REF["PyTorch Native<br/>Reference execution"]
    end
    
    subgraph "ByteIR Execution"
        COMPILE["byteir.compile<br/>StableHLO → ByRE"]
        BRT_EXEC["BRTBackend.run<br/>Execute on target"]
    end
    
    subgraph "Validation"
        COMPARE["torch.testing.assert_close<br/>Numerical comparison<br/>rtol/atol thresholds"]
    end
    
    MAIN --> MLIR
    MAIN --> TORCH
    MAIN --> DYNAMO
    
    MLIR --> MHLO_INTERP
    MLIR --> ONNX_RT
    TORCH --> TORCH_REF
    DYNAMO --> TORCH_REF
    
    MLIR --> COMPILE
    TORCH --> COMPILE
    DYNAMO --> COMPILE
    
    COMPILE --> BRT_EXEC
    
    MHLO_INTERP --> COMPARE
    ONNX_RT --> COMPARE
    TORCH_REF --> COMPARE
    BRT_EXEC --> COMPARE
```

Sources: [tests/build_and_test_e2e.sh:26-28](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-133]()

## Test Framework Architecture

### Main Test Orchestration

The numerical test suite is invoked through `main.py` with target selection:

| Argument | Description |
|----------|-------------|
| `--target all` | Run all tests (CPU + CUDA) |
| `--target cpu` | Run CPU-only tests |
| `--target cuda` | Run CUDA-only tests |

The E2E test script orchestrates the full build and test pipeline:

```mermaid
graph LR
    BUILD_COMPILER["bash scripts/compiler/<br/>build_and_test.sh<br/>--no-test"]
    BUILD_RUNTIME["bash scripts/runtime/<br/>build_and_test.sh<br/>--cuda --python<br/>--no-test"]
    BUILD_TORCH["bash frontends/torch-frontend/<br/>scripts/build_and_test.sh<br/>--no-test"]
    INSTALL_DEPS["pip3 install<br/>- AITemplate<br/>- byteir compiler<br/>- brt runtime<br/>- torch_frontend"]
    INSTALL_MHLO["install_mhlo_tools<br/>from scripts/prepare.sh"]
    RUN_TESTS["python3 tests/numerical_test/<br/>main.py --target all"]
    
    BUILD_COMPILER --> BUILD_RUNTIME
    BUILD_RUNTIME --> BUILD_TORCH
    BUILD_TORCH --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_MHLO
    INSTALL_MHLO --> RUN_TESTS
```

Sources: [tests/build_and_test_e2e.sh:10-28]()

### Test Categories and Structure

#### MLIR Test Cases

MLIR test cases are static `.mlir` files containing StableHLO/MHLO operations. These tests validate individual operations and patterns:

**Directory Structure:**
- `tests/numerical_test/mlir_tests/ops/` - CUDA operation tests
- `tests/numerical_test/mlir_tests/cpu_ops/` - CPU operation tests

**Example Test Case Structure:**

```mlir
module {
  func.func @main(%arg0: tensor<10x32x10xf32>, %arg1: tensor<32xf32>, 
                   %arg2: tensor<32xf32>, %arg3: tensor<32xf32>, 
                   %arg4: tensor<32xf32>) -> tensor<10x32x10xf32> {
    %0 = "stablehlo.batch_norm_inference"(%arg0, %arg1, %arg2, %arg3, %arg4) 
         <{epsilon = 9.99999974E-6 : f32, feature_index = 1 : i64}> 
         : (tensor<10x32x10xf32>, tensor<32xf32>, tensor<32xf32>, 
            tensor<32xf32>, tensor<32xf32>) -> tensor<10x32x10xf32>
    return %0 : tensor<10x32x10xf32>
  }
}
```

Sources: [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir:1-7]()

#### PyTorch Module Tests

PyTorch module tests compile `torch.nn.Module` instances through the `torch_frontend.compile` API and validate against PyTorch native execution.

#### TorchDynamo Tests

TorchDynamo tests use `torch.compile` with the `byteir_compile_fx` backend to test the full integration with PyTorch's dynamo compilation path, including forward and backward passes.

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:1-44]()

## Golden Output Generation

### Reference Implementation Selection

The test framework selects reference implementations based on test type:

```mermaid
graph TB
    TEST_TYPE{"Test Type"}
    
    MLIR_TYPE["MLIR Test<br/>*.mlir file"]
    TORCH_TYPE["PyTorch Test<br/>torch.nn.Module"]
    
    MHLO_INTERP["mhlo_tools.Interpreter<br/>- Pure Python MHLO executor<br/>- Operation-by-operation<br/>- NumPy-based computation"]
    
    ONNX_RUNTIME["ONNX Runtime<br/>- Convert MHLO to ONNX<br/>- Execute with ONNX Runtime<br/>- Fallback option"]
    
    TORCH_NATIVE["PyTorch Native<br/>- Direct torch execution<br/>- Original module.forward()<br/>- CPU or CUDA device"]
    
    TEST_TYPE --> MLIR_TYPE
    TEST_TYPE --> TORCH_TYPE
    
    MLIR_TYPE --> MHLO_INTERP
    MLIR_TYPE -.-> ONNX_RUNTIME
    
    TORCH_TYPE --> TORCH_NATIVE
```

**mhlo_tools.Interpreter Characteristics:**
- Installed via `scripts/prepare.sh::install_mhlo_tools`
- Provides reference implementation for MHLO operations
- Used for MLIR-level test validation

**PyTorch Native Execution:**
- Clones input tensors with `.clone().detach().requires_grad_()`
- Executes unmodified PyTorch module
- Supports both forward and backward passes

Sources: [tests/build_and_test_e2e.sh:23-24](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:30-33]()

### Input Data Generation

Test inputs are generated programmatically with controlled randomness:

**For MLIR Tests:**
- `MLIRDataGenerator` creates random inputs matching tensor shapes
- Supports various data types (f32, f16, i32, etc.)
- Ensures reproducibility with fixed seeds

**For PyTorch Tests:**
- `torch.rand()` generates random tensors
- Specifies dtype, device, and requires_grad explicitly
- Uses deterministic initialization for reproducibility

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:21-32]()

## ByteIR Compilation and Execution

### Compilation Pipeline

The test framework compiles models through the ByteIR stack:

```mermaid
graph TB
    INPUT["Input MLIR/Module"]
    
    subgraph "PyTorch Path"
        FX_PREPROCESS["preprocess_fx_graph<br/>- Pattern replacement<br/>- Flash attention<br/>- Custom ops"]
        TORCH_COMPILE["torch_frontend.compile_dynamo_model<br/>- FX → StableHLO<br/>- backend_legal_ops"]
    end
    
    subgraph "MLIR Path"
        MLIR_FILE["*.mlir file<br/>StableHLO IR"]
    end
    
    BYTEIR_COMPILE["byteir.compile<br/>- entry_func='main'<br/>- target='cuda_with_ait' | 'cpu'<br/>- Optimization passes<br/>- Code generation"]
    
    OUTPUT_MLIR["Output ByRE MLIR<br/>*.rt.mlir"]
    
    BRT_SESSION["brt.Session<br/>- Load ByRE module<br/>- Device allocation<br/>- Kernel dispatch"]
    
    INPUT --> FX_PREPROCESS
    INPUT --> MLIR_FILE
    
    FX_PREPROCESS --> TORCH_COMPILE
    TORCH_COMPILE --> BYTEIR_COMPILE
    MLIR_FILE --> BYTEIR_COMPILE
    
    BYTEIR_COMPILE --> OUTPUT_MLIR
    OUTPUT_MLIR --> BRT_SESSION
```

**Compilation Parameters:**
- `entry_func`: Function name to compile (typically `"main"`)
- `target`: Backend target (`"cuda_with_ait"`, `"cpu"`)
- Output: Runtime-executable ByRE MLIR

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:93-121]()

### Execution via ByteIRFunction

The `ByteIRFunction` class wraps BRT execution for testing:

| Component | Responsibility |
|-----------|----------------|
| `_session` | BRT session with CUDA memory allocators |
| `_req` | Request context for I/O binding |
| `_output_shapes` | Expected output tensor shapes |
| `_output_dtypes` | Expected output tensor dtypes |
| `_none_indices` | Indices of None values in returns |

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant BFunc as "ByteIRFunction"
    participant Session as "brt.Session"
    participant Req as "RequestContext"
    
    Test->>BFunc: __call__(*inputs)
    BFunc->>BFunc: Allocate output tensors
    BFunc->>Req: bind_arg(offset, ptr) for inputs
    BFunc->>Req: bind_arg(offset, ptr) for outputs
    BFunc->>Req: finish_io_binding()
    BFunc->>Req: run()
    BFunc->>Req: sync()
    BFunc->>BFunc: Insert None values at _none_indices
    BFunc-->>Test: Return results list
```

**Memory Management:**
- Uses CUDA caching allocator: `caching_allocator_alloc`, `caching_allocator_delete`
- Binds tensors by data pointer: `tensor.data_ptr()`
- Validates shapes match session expectations

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-80]()

## Test Execution and Validation

### Comparison Strategy

The framework uses `torch.testing.assert_close` for numerical comparison with configurable tolerances:

**Tolerance Configuration:**
| Data Type | Default rtol | Default atol |
|-----------|-------------|-------------|
| float32 | 1e-5 | 1e-8 |
| float16 | 1e-3 | 1e-5 |
| bfloat16 | 1e-2 | 1e-4 |

**Validation Points:**
- Forward pass outputs
- Backward pass gradients (for each input tensor)
- Intermediate activations (optional)

### Test Case Example: Flash Attention

```mermaid
graph TB
    CREATE_MODEL["Create FlashAttnModel<br/>- Model instance<br/>- Golden copy"]
    
    GEN_INPUTS["Generate Inputs<br/>q, k, v tensors<br/>- dtype=torch.half<br/>- device='cuda:0'<br/>- requires_grad=True"]
    
    CLONE_INPUTS["Clone for Golden<br/>q_clone, k_clone, v_clone<br/>- .clone().detach()<br/>- .requires_grad_()"]
    
    COMPILE["torch.compile<br/>backend=byteir_compile_fx"]
    
    FWD_BYTEIR["Forward Pass (ByteIR)<br/>output = optimized_model(q,k,v)"]
    
    FWD_GOLDEN["Forward Pass (Golden)<br/>golden_output = model_golden<br/>(q_clone,k_clone,v_clone)"]
    
    COMPARE_FWD["assert_close<br/>(output, golden_output)"]
    
    BWD_BYTEIR["Backward Pass (ByteIR)<br/>output.mean().backward()"]
    
    BWD_GOLDEN["Backward Pass (Golden)<br/>golden_output.mean().backward()"]
    
    COMPARE_GRADS["assert_close<br/>(q.grad, q_clone.grad)<br/>(k.grad, k_clone.grad)<br/>(v.grad, v_clone.grad)"]
    
    CREATE_MODEL --> GEN_INPUTS
    GEN_INPUTS --> CLONE_INPUTS
    CLONE_INPUTS --> COMPILE
    COMPILE --> FWD_BYTEIR
    CLONE_INPUTS --> FWD_GOLDEN
    FWD_BYTEIR --> COMPARE_FWD
    FWD_GOLDEN --> COMPARE_FWD
    COMPARE_FWD --> BWD_BYTEIR
    COMPARE_FWD --> BWD_GOLDEN
    BWD_BYTEIR --> COMPARE_GRADS
    BWD_GOLDEN --> COMPARE_GRADS
```

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:16-44]()

### Gradient Checking

For tests with `requires_grad=True`, the framework validates backward pass correctness:

1. **Forward Pass:** Compare outputs
2. **Loss Computation:** Apply reduction (e.g., `.mean()`)
3. **Backward Pass:** Call `.backward()` on both paths
4. **Gradient Comparison:** Validate `.grad` for all input tensors

**Example Assertions:**
```python
torch.testing.assert_close(output, golden_output)
output.mean().backward()
golden_output.mean().backward()
torch.testing.assert_close(q.grad, q_clone.grad)
torch.testing.assert_close(k.grad, k_clone.grad)
torch.testing.assert_close(v.grad, v_clone.grad)
```

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:38-43]()

## Test Organization and Discovery

### Directory Structure

```
tests/numerical_test/
├── main.py                          # Main test entry point
├── profiler.py                      # Performance profiling tests
├── gen_brt_tests.py                 # BRT test generation
├── mlir_tests/
│   ├── ops/                         # CUDA operation tests
│   │   ├── add.mlir
│   │   ├── batch_norm_inference.mlir
│   │   └── ...
│   └── cpu_ops/                     # CPU operation tests
│       ├── add.mlir
│       ├── batch_norm_inference_f16.mlir
│       └── ...
└── torch_dynamo_e2e_testing/
    ├── backend.py                   # ByteIR compilation backend
    ├── execute.py                   # Test execution orchestration
    └── test_suite/
        ├── test_flash_attn.py       # Flash attention tests
        ├── test_ops.py              # Operation tests
        └── ...
```

### Test Selection by Architecture

The framework selects tests based on GPU compute capability:

```mermaid
graph TB
    ARCH_DETECT["Detect GPU Architecture<br/>arch = get_compute_capability()"]
    
    SM80_CHECK{"arch >= 80?"}
    
    SM80_TESTS["SM80+ Tests<br/>- test_flash_attn_unit<br/>- test_flash_attn_functional_unit<br/>- test_flash_attn_kvcache"]
    
    BASIC_TESTS["Basic Tests<br/>- Element-wise ops<br/>- Linear algebra<br/>- Reduction ops"]
    
    ARCH_DETECT --> SM80_CHECK
    SM80_CHECK -->|Yes| SM80_TESTS
    SM80_CHECK -->|No| BASIC_TESTS
    SM80_TESTS --> BASIC_TESTS
```

**Architecture-Specific Requirements:**
- **SM80+** (Ampere): Flash Attention v2 support
- **SM70+** (Volta): Tensor Core operations
- **SM60+** (Pascal): General CUDA operations

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/execute.py:15-23]()

## Profiling Integration

The numerical test infrastructure integrates with the profiler for performance validation:

**Profiler Invocation:**
```bash
python3 tests/numerical_test/profiler.py \
    tests/numerical_test/mlir_tests/cpu_ops/add.mlir \
    --target cpu

python3 tests/numerical_test/profiler.py \
    tests/numerical_test/mlir_tests/ops/add.mlir \
    --target cuda
```

**Output Location:** `./local_profiling/`

Sources: [tests/build_and_test_e2e.sh:31-34]()

## Compatibility Testing

The framework generates and validates compatibility across ByteIR versions:

```mermaid
graph LR
    GEN["gen_brt_tests.py<br/>Generate test artifacts"]
    GOLDEN["./local_golden/<br/>Saved test cases<br/>+ expected outputs"]
    COMPAT["compatibility_test/main.py<br/>--testdir=./local_golden"]
    VALIDATE["Validate<br/>- Serialization format<br/>- Version compatibility<br/>- Numerical equivalence"]
    
    GEN --> GOLDEN
    GOLDEN --> COMPAT
    COMPAT --> VALIDATE
```

**Purpose:**
- Ensure backward compatibility of ByRE serialization format
- Validate version upgrade/downgrade paths
- Detect breaking changes in runtime behavior

Sources: [tests/build_and_test_e2e.sh:36-39]()

## Integration with Development Workflow

### Continuous Integration

The E2E test script is designed for CI integration:

**Exit Behavior:**
- `set -e`: Exit on first error
- `set -x`: Echo commands for debugging
- Returns non-zero exit code on failure

**Test Artifacts:**
```
./local_test/          # Temporary test files (cleaned)
./local_profiling/     # Profiling results (cleaned)
./local_golden/        # Golden test cases (cleaned)
```

### Local Development Testing

**Quick Validation:**
```bash
# Test specific target
python3 tests/numerical_test/main.py --target cuda

# Test specific operation
python3 tests/numerical_test/profiler.py \
    tests/numerical_test/mlir_tests/ops/add.mlir --target cuda
```

**Full E2E Testing:**
```bash
bash tests/build_and_test_e2e.sh
```

Sources: [tests/build_and_test_e2e.sh:3-4](), [tests/build_and_test_e2e.sh:26-39]()

## Test Case Development Guidelines

### Adding New MLIR Tests

1. Create `.mlir` file in appropriate directory
2. Define `func.func @main` with typed arguments
3. Include StableHLO/MHLO operations
4. Ensure deterministic behavior (avoid random ops)

### Adding New PyTorch Tests

1. Subclass `torch.nn.Module`
2. Implement `forward()` method
3. Create test function with pattern:
   - Instantiate model and golden copy
   - Generate inputs with `requires_grad=True`
   - Clone inputs for golden path
   - Compile with `torch.compile(backend=byteir_compile_fx)`
   - Compare forward outputs
   - Compare backward gradients

### Debugging Test Failures

**Output Inspection:**
- Forward pass outputs: Check shape and value mismatches
- Backward pass gradients: Verify gradient flow
- Compilation artifacts: Inspect `./local_test/*/` MLIR files

**Common Issues:**
- **Shape mismatches:** Check broadcasting rules
- **Type mismatches:** Verify dtype conversions
- **Numerical precision:** Adjust rtol/atol for lower precision types
- **Device placement:** Ensure consistent CUDA device usage

Sources: [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:104-130](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:16-44]()

---

