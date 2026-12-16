<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 6 Testing and Development · fetched 2026-11-17 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Transforms/GraphClusteringByDevice.h](compiler/include/byteir/Transforms/GraphClusteringByDevice.h)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp](compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp)
- [compiler/lib/Transforms/GraphClusteringByDevice.cpp](compiler/lib/Transforms/GraphClusteringByDevice.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir](compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir)
- [compiler/test/lib/Analysis/CMakeLists.txt](compiler/test/lib/Analysis/CMakeLists.txt)
- [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp](compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)
- [tests/build_and_test_e2e.sh](tests/build_and_test_e2e.sh)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir)
- [tests/numerical_test/torch_dynamo_e2e_testing/backend.py](tests/numerical_test/torch_dynamo_e2e_testing/backend.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/execute.py](tests/numerical_test/torch_dynamo_e2e_testing/execute.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py](tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py)

</details>



This page documents the testing infrastructure, development workflows, and tools used in ByteIR development. It covers the multi-layered testing approach that validates correctness at operation, pipeline, and full system integration levels, as well as the development utilities available for extending the compiler.

For information about the runtime execution and profiling capabilities, see [Runtime Execution](#5). For details about individual compilation passes and their verification, see [Compiler Architecture](#4).

---

## Testing Overview

ByteIR implements a comprehensive testing strategy with four primary layers:

| Test Layer | Purpose | Primary Tool | Test Location |
|-----------|---------|--------------|---------------|
| **Unit Tests** | MLIR pass verification | FileCheck + `byteir-opt` | `compiler/test/` |
| **Numerical Tests** | Operation correctness | Golden reference comparison | `tests/numerical_test/` |
| **E2E Integration** | Full compilation pipeline | `build_and_test_e2e.sh` | `tests/` |
| **Compatibility Tests** | Serialization versioning | Byre IR validation | `tests/compatibility_test/` |

The testing infrastructure is orchestrated through shell scripts that build all components, install dependencies, and execute test suites in sequence.

**Sources:** [tests/build_and_test_e2e.sh:1-42]()

---

## End-to-End Test Orchestration

### Build and Test Pipeline

The main E2E test script coordinates building the compiler, runtime, and frontends, then executes comprehensive test suites:

```mermaid
graph TB
    subgraph "Build Phase"
        BC["compiler/build<br/>byteir-opt, libraries"]
        BR["runtime/build<br/>libbrt.so, Python bindings"]
        BTF["torch-frontend/build<br/>torch_frontend package"]
        BAIT["AITemplate/build<br/>AIT wheel"]
    end
    
    subgraph "Installation Phase"
        INST_COMP["Install byteir wheel<br/>from compiler/build/python/dist/"]
        INST_RT["Install brt wheel<br/>from runtime/python/dist/"]
        INST_TF["Install torch_frontend wheel<br/>from torch-frontend/build/python/dist/"]
        INST_AIT["Install AITemplate wheel<br/>from external/AITemplate/python/dist/"]
        INST_MHLO["Install mhlo_tools<br/>Reference interpreter"]
    end
    
    subgraph "Test Execution"
        NUM["Numerical Test<br/>tests/numerical_test/main.py<br/>--target all"]
        PROF["Profiler Test<br/>profiler.py<br/>CPU and CUDA ops"]
        COMPAT["Compatibility Test<br/>compatibility_test/main.py<br/>Byre serialization"]
    end
    
    BC --> BR
    BR --> BTF
    BTF --> BAIT
    BAIT --> INST_COMP
    INST_COMP --> INST_RT
    INST_RT --> INST_TF
    INST_TF --> INST_AIT
    INST_AIT --> INST_MHLO
    INST_MHLO --> NUM
    NUM --> PROF
    PROF --> COMPAT
```

**E2E Test Script Workflow**

The `build_and_test_e2e.sh` script executes the following steps:

1. **Build compiler** with `scripts/compiler/build_and_test.sh --no-test`
2. **Build runtime** with CUDA and Python support: `scripts/runtime/build_and_test.sh --cuda --python --no-test`
3. **Install torch-frontend requirements** from `torch-cuda-requirements.txt`
4. **Build torch-frontend** with `frontends/torch-frontend/scripts/build_and_test.sh --no-test`
5. **Install all wheels** (AITemplate, byteir, brt, torch_frontend)
6. **Install mhlo_tools** for reference interpretation
7. **Execute numerical tests** targeting all operations
8. **Execute profiler tests** for CPU and CUDA
9. **Generate and run compatibility tests** for serialization versioning

**Sources:** [tests/build_and_test_e2e.sh:1-42]()

---

## Numerical Testing Framework

### Test Architecture

Numerical tests validate operation correctness by comparing ByteIR execution outputs against golden reference implementations. The framework supports both MLIR test cases and PyTorch model tests.

```mermaid
graph TB
    subgraph "Test Input Sources"
        MLIR_TEST["MLIR Test Files<br/>tests/numerical_test/mlir_tests/<br/>*.mlir StableHLO/MHLO"]
        TORCH_TEST["PyTorch Models<br/>torch.nn.Module<br/>Dynamic test generation"]
    end
    
    subgraph "Golden Reference"
        MLIR_GEN["MLIRDataGenerator<br/>Random input tensors"]
        MHLO_INTERP["mhlo_tools.Interpreter<br/>Reference execution"]
        ONNX_RT["ONNX Runtime<br/>Alternative reference"]
        TORCH_REF["PyTorch Native<br/>torch.compile disabled"]
    end
    
    subgraph "ByteIR Compilation"
        TORCH_COMPILE["torch_frontend.compile<br/>Model → StableHLO MLIR"]
        BYTEIR_COMPILE["byteir.compile<br/>StableHLO → Byre<br/>Target: cuda_with_ait/cpu"]
        BRT_EXEC["BRTBackend.run<br/>Execute compiled model"]
    end
    
    subgraph "Validation"
        COMPARE["torch.testing.assert_close<br/>Numerical comparison<br/>Tolerance checks"]
    end
    
    MLIR_TEST --> MLIR_GEN
    MLIR_GEN --> MHLO_INTERP
    MLIR_GEN --> BYTEIR_COMPILE
    
    TORCH_TEST --> TORCH_COMPILE
    TORCH_COMPILE --> MHLO_INTERP
    TORCH_COMPILE --> BYTEIR_COMPILE
    
    MHLO_INTERP --> COMPARE
    BRT_EXEC --> COMPARE
    BYTEIR_COMPILE --> BRT_EXEC
```

**Numerical Test Flow**

### Golden Output Generation

The framework uses multiple reference implementations depending on the test type:

| Reference Implementation | Use Case | Accuracy |
|-------------------------|----------|----------|
| `mhlo_tools.Interpreter` | MLIR StableHLO/MHLO operations | Exact (FP precision) |
| ONNX Runtime | ONNX frontend validation | High |
| PyTorch native execution | torch.compile comparison | Reference baseline |

**MLIR Test Example:**

Test files like [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir:1-7]() define StableHLO operations with specific input shapes:

```mlir
func.func @main(%arg0: tensor<10x32x10xf32>, %arg1: tensor<32xf32>, ...) -> tensor<10x32x10xf32> {
  %0 = "stablehlo.batch_norm_inference"(%arg0, %arg1, %arg2, %arg3, %arg4) 
       <{epsilon = 9.99999974E-6 : f32, feature_index = 1 : i64}> 
       : (...) -> tensor<10x32x10xf32>
  return %0 : tensor<10x32x10xf32>
}
```

The test framework:
1. Generates random input tensors matching the MLIR function signature
2. Executes through `mhlo_tools.Interpreter` for golden output
3. Compiles through ByteIR to Byre IR
4. Executes through BRT runtime
5. Compares outputs with `torch.testing.assert_close`

**Sources:** [tests/build_and_test_e2e.sh:26-28](), [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir:1-7](), [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir:1-7]()

### Profiling Tests

Performance validation tests measure execution time for operations on both CPU and CUDA targets:

```bash
# CPU profiling test
python3 tests/numerical_test/profiler.py \
  tests/numerical_test/mlir_tests/cpu_ops/add.mlir \
  --target cpu

# CUDA profiling test  
python3 tests/numerical_test/profiler.py \
  tests/numerical_test/mlir_tests/ops/add.mlir \
  --target cuda
```

The profiler executes warmup trials followed by timed execution, storing results in `./local_profiling/`.

**Sources:** [tests/build_and_test_e2e.sh:31-34]()

---

## TorchDynamo Integration Testing

### Backend Implementation

ByteIR provides a `torch.compile` backend through `byteir_compile_fx`, enabling seamless integration with PyTorch's dynamo compilation system.

```mermaid
graph TB
    subgraph "PyTorch Model"
        MODEL["torch.nn.Module<br/>User model"]
        COMPILE["torch.compile(model,<br/>backend=byteir_compile_fx)"]
    end
    
    subgraph "TorchDynamo Capture"
        FX_GRAPH["FX GraphModule<br/>Captured computation graph"]
        FAKE_TENSORS["FakeTensorProp<br/>Shape/dtype propagation"]
        DECOMPOSE["get_decompositions<br/>list_decomposed_ops()"]
    end
    
    subgraph "FX Preprocessing"
        FX_REPLACE_ATTN["fx_replace_attn_pattern<br/>Pattern → SDPA"]
        REPLACE_FLASH["replace_flash_attn<br/>SDPA → byteir.flash_attn"]
        PREPROCESS["preprocess_fx_graph<br/>Canonicalization"]
    end
    
    subgraph "Compilation"
        TORCH_FE["torch_frontend.compile_dynamo_model<br/>FX → StableHLO<br/>backend_legal_ops"]
        BYTEIR_COMP["byteir.compile<br/>entry_func=main<br/>target=cuda_with_ait"]
        BRT_FUNC["ByteIRFunction<br/>BRT Session wrapper"]
    end
    
    subgraph "AOT Autograd"
        FW_COMPILER["fw_compiler<br/>Forward graph compilation"]
        BW_COMPILER["bw_compiler<br/>Backward graph compilation"]
        PARTITION["min_cut_rematerialization_partition<br/>Joint graph splitting"]
    end
    
    MODEL --> COMPILE
    COMPILE --> FX_GRAPH
    FX_GRAPH --> FAKE_TENSORS
    FX_GRAPH --> DECOMPOSE
    FX_GRAPH --> FX_REPLACE_ATTN
    FX_REPLACE_ATTN --> REPLACE_FLASH
    REPLACE_FLASH --> PREPROCESS
    PREPROCESS --> TORCH_FE
    
    TORCH_FE --> BYTEIR_COMP
    BYTEIR_COMP --> BRT_FUNC
    
    FW_COMPILER --> TORCH_FE
    BW_COMPILER --> TORCH_FE
    PARTITION -.-> FW_COMPILER
    PARTITION -.-> BW_COMPILER
```

**TorchDynamo Backend: byteir_compile_fx**

The `byteir_compile_fx` function in [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:142-176]() implements the complete compilation backend:

**Key Components:**

1. **Flash Attention Pattern Rewriting**
   - `fx_replace_attn_pattern`: Identifies attention patterns and replaces with `scaled_dot_product_attention`
   - `replace_flash_attn`: Converts SDPA to custom `byteir.flash_attn` operators

2. **FX Graph Preprocessing**
   - `preprocess_fx_graph`: Canonicalizes FX graph structure
   - `get_none_indices`: Tracks None outputs for correct result handling

3. **Decomposition**
   - `list_decomposed_ops`: Returns list of operations to decompose to primitives
   - `get_decompositions`: Applies PyTorch decomposition passes

4. **Compilation Workflow**
   ```python
   # Forward/backward compiler wrapper
   fw_compiler=functools.partial(byteir_compile_fx_inner, is_backward=False)
   bw_compiler=functools.partial(byteir_compile_fx_inner, is_backward=True)
   
   # AOT autograd with rematerialization partitioning
   aot_autograd(
       fw_compiler=fw_compiler,
       bw_compiler=bw_compiler,
       decompositions=decompositions,
       partition_fn=partition_fn,
       keep_inference_input_mutations=True
   )
   ```

5. **ByteIRFunction Wrapper**
   - Manages `brt.Session` lifecycle
   - Handles I/O binding through `RequestContext`
   - Restores None outputs at correct positions

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-81](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:84-133](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:142-176]()

### Flash Attention Test Example

The Flash Attention E2E test validates both forward and backward passes with gradient checking:

```python
class FlashAttnModel(torch.nn.Module):
    def forward(self, q, k, v):
        return torch.ops.aten.scaled_dot_product_attention(
            q, k, v, attn_mask=None, is_causal=True, 
            scale=0.2, dropout_p=0.0
        )

def test_flash_attn_unit():
    model = FlashAttnModel().to("cuda")
    model_golden = FlashAttnModel().to("cuda")
    
    # Create inputs with requires_grad=True for backward
    q = torch.rand(2, 12, 256, 128, dtype=torch.half, 
                   device="cuda:0", requires_grad=True)
    # ... k, v similarly
    
    # Compile with ByteIR backend
    optimized_model = torch.compile(model, backend=byteir_compile_fx)
    
    # Forward pass comparison
    output = optimized_model(q, k, v)
    golden_output = model_golden(q_clone, k_clone, v_clone)
    torch.testing.assert_close(output, golden_output)
    
    # Backward pass comparison
    output.mean().backward()
    golden_output.mean().backward()
    torch.testing.assert_close(q.grad, q_clone.grad)
```

**Test Suite Structure:**

- `test_flash_attn_unit`: Tests `torch.ops.aten.scaled_dot_product_attention`
- `test_flash_attn_functional_unit`: Tests `torch.nn.functional.scaled_dot_product_attention`
- `test_flash_attn_kvcache`: Tests custom KV-cache operator for inference

Tests are organized in [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/]() and executed through [tests/numerical_test/torch_dynamo_e2e_testing/execute.py:20-23]().

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:6-44](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:47-83](), [tests/numerical_test/torch_dynamo_e2e_testing/execute.py:16-23]()

### Custom Flash Attention Operators

ByteIR defines custom Flash Attention operators using PyTorch's Library API for TorchDynamo integration:

```python
@op("byteir::flash_attn_fwd(...) -> (...)")
def byteir_flash_attn_fwd(q, k, v, dropout_p, softmax_scale, causal, return_softmax):
    # Returns meta tensors for shape inference during tracing
    out = torch.empty_like(q_padded)
    softmax_lse = torch.empty((batch_size, num_heads, seqlen_q), ...)
    # ... other outputs
    return out, q_padded, k_padded, v_padded, out_padded, softmax_lse, p, rng

@op("byteir::flash_attn_bwd(...) -> (...)")  
def byteir_flash_attn_bwd(dout, q, k, v, out, softmax_lse, ...):
    # Returns gradient tensors
    dq = torch.empty_like(q)
    dk = torch.empty_like(k)
    dv = torch.empty_like(v)
    return dq, dk, dv, softmax_d, dq_accum
```

These operators are registered in the `byteir` namespace and automatically converted to custom calls during `torch_frontend.compile_dynamo_model`.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:8-26](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:29-55](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:57-82]()

---

## FileCheck Testing Infrastructure

### MLIR Pass Testing with byteir-opt

FileCheck tests verify MLIR transformation passes by pattern-matching the output of `byteir-opt`. These tests ensure passes correctly transform IR.

```mermaid
graph LR
    subgraph "Test File Structure"
        RUN["RUN: byteir-opt %s<br/>-pass-name args<br/>| FileCheck %s"]
        INPUT["func.func @test(...)<br/>Input MLIR operations"]
        CHECK["CHECK-LABEL: func.func @test<br/>CHECK-NEXT: operation<br/>Expected output patterns"]
    end
    
    subgraph "Test Execution"
        BYTEIR_OPT["byteir-opt tool<br/>Apply transformation passes"]
        FILECHECK["FileCheck utility<br/>Pattern matching"]
    end
    
    subgraph "Verification"
        MATCH["Pattern Match Success<br/>Test passes"]
        FAIL["Pattern Mismatch<br/>Test fails with diff"]
    end
    
    RUN --> BYTEIR_OPT
    INPUT --> BYTEIR_OPT
    BYTEIR_OPT --> FILECHECK
    CHECK --> FILECHECK
    FILECHECK --> MATCH
    FILECHECK --> FAIL
```

**FileCheck Test Example: Graph Clustering**

The test [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir:1-57]() validates the `GraphClusteringByDevice` pass:

```mlir
// RUN: byteir-opt %s -allow-unregistered-dialect \
//   -test-graph-clustering-by-device-op-num="op-num=2" \
//   --split-input-file --canonicalize | FileCheck %s

func.func @use_bottom_up(%arg0 : tensor<4xf32>) -> tensor<4xf32> {
  %0 = "foo.bar"(%arg0) : (tensor<4xf32>) -> tensor<4xf32>
  %1 = "foo.bar"(%0) {device = "host"} : (tensor<4xf32>) -> tensor<4xf32>
  %2 = "foo.bar"(%0) : (tensor<4xf32>) -> tensor<4xf32>
  %3 = "foo.bar"(%1) : (tensor<4xf32>) -> tensor<4xf32>
  %4 = "foo.bar"(%2, %3) : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
  %5 = "foo.bar"(%4, %0) : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
  return %5 : tensor<4xf32>
}

// CHECK-LABEL: func.func @use_bottom_up
//   CHECK-NEXT: call @use_bottom_up_test_0
//   CHECK-NEXT: "foo.bar"
//   CHECK-NEXT: call @use_bottom_up_test
// CHECK-LABEL: func.func @use_bottom_up_test
//   CHECK-NEXT: "foo.bar"
//   CHECK-NEXT: "foo.bar"
//   CHECK-NEXT: "foo.bar"
//   CHECK-NEXT: return
```

This test validates that:
1. Operations marked with `device = "host"` are separated into host functions
2. Device operations are clustered into device functions with at least `op-num=2` operations
3. The original function is replaced with calls to the partitioned functions

**Sources:** [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir:1-57]()

### byteir-opt Tool

The `byteir-opt` tool is the primary utility for testing MLIR passes. It's analogous to LLVM's `opt` tool.

**Available Passes:**

The tool registers all ByteIR passes from multiple categories:

| Pass Category | Registration Function | Description |
|--------------|----------------------|-------------|
| Conversion | `registerByteIRConversionPasses()` | Dialect conversion passes |
| Transforms | `registerByteIRTransformsPasses()` | General transformations |
| MHLO | `registerByteIRMhloPassesExt()` | MHLO dialect passes |
| Linalg | `registerByteIRLinalgPasses()` | Linalg optimizations |
| GPU | `registerByteIRGPUPasses()` | GPU-specific passes |
| Byre | `registerByteIRByrePasses()` | Runtime dialect passes |
| Pipelines | `registerAllByteIRCommonPipelines()` | Pre-configured pass pipelines |

**Test-Specific Passes:**

When `BYTEIR_INCLUDE_TESTS` is defined, additional test passes are registered:

```cpp
void registerTestPasses() {
  byteir::test::registerTestByreSerialRoundtripPass();
  byteir::test::registerTestConvertFuncToCustomCallPass();
  byteir::test::registerTestGraphClusteringByDeviceOpNumPass();
  byteir::test::registerTestPrintLivenessPass();
  byteir::test::registerTestPrintShapeAnalysisPass();
  // ... more test passes
}
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:109-164](), [compiler/tools/byteir-opt/CMakeLists.txt:1-62]()

---

## Development Tools and Utilities

### Test Pass Development

Custom test passes enable validation of specific compiler features. Example: `TestGraphClusteringByDeviceOpNum` validates graph clustering with a minimum operation count constraint.

**Test Pass Structure:**

```cpp
struct TestGraphClusteringByDeviceOpNum
    : public PassWrapper<TestGraphClusteringByDeviceOpNum,
                         OperationPass<ModuleOp>> {
  
  StringRef getArgument() const final {
    return "test-graph-clustering-by-device-op-num";
  }
  
  Option<int64_t> opNum{*this, "op-num",
                        llvm::cl::desc("the minimum size of sub-graph"),
                        llvm::cl::init(1)};
  
  void runOnOperation() override {
    auto validateSubGraphFn = [&](llvm::ArrayRef<Operation *> ops) -> bool {
      return ops.size() >= static_cast<size_t>(opNum);
    };
    
    PassManager pm(ctx);
    pm.addPass(createGraphClusteringByDevicePass(
        "device", "test", "__byteir_test_device__", 
        false, false, GraphClusteringAlgo::kGreedy, 
        /*enableMultiGraph=*/true, validateSubGraphFn));
    
    if (failed(pm.run(m))) {
      signalPassFailure();
    }
  }
};
```

**ValidateSubGraphFn Callback:**

The `GraphClusteringByDevice` pass accepts a `ValidateSubGraphFn` callback to validate each candidate subgraph:

```cpp
using ValidateSubGraphFn = std::function<bool(llvm::ArrayRef<Operation *>)>;
```

This allows test passes to enforce custom constraints, such as minimum operation count, memory requirements, or specific operation patterns.

**Sources:** [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp:30-83](), [compiler/include/byteir/Transforms/GraphClusteringByDevice.h:32-47]()

### Dialect and Extension Registration

ByteIR uses CAPI for dialect registration in Python bindings, enabling dialects to be used in Python tests and tools.

```mermaid
graph TB
    subgraph "C API Layer"
        CAPI["ByteIRCAPI<br/>byteir-c/Dialects.h<br/>C function exports"]
        REG_CAT["byteirRegisterCatDialect"]
        REG_BYRE["byteirRegisterByreDialect"]
        REG_CCL["byteirRegisterCclDialect"]
        REG_EXT["byteirRegisterDialectExtensions"]
    end
    
    subgraph "C++ Implementation"
        CPP_DIALECTS["lib/CAPI/Dialects.cpp<br/>MLIR_DEFINE_CAPI_DIALECT_REGISTRATION"]
        CPP_EXT["registerOpInterfaceExtensions<br/>registerPDLPatternHooksInterface<br/>Transform dialect extensions"]
    end
    
    subgraph "Python Bindings"
        PY_MODULES["ByteIRModules.cpp<br/>Python module definition"]
        PY_INIT["_site_initialize_0.py<br/>context_init_hook"]
    end
    
    subgraph "Python Usage"
        IMPORT["import byteir<br/>Automatic dialect registration"]
        CONTEXT["MLIRContext<br/>with dialects loaded"]
    end
    
    CAPI --> REG_CAT
    CAPI --> REG_BYRE
    CAPI --> REG_CCL
    CAPI --> REG_EXT
    
    REG_CAT --> CPP_DIALECTS
    REG_BYRE --> CPP_DIALECTS
    REG_CCL --> CPP_DIALECTS
    REG_EXT --> CPP_EXT
    
    CPP_DIALECTS --> PY_MODULES
    CPP_EXT --> PY_MODULES
    PY_MODULES --> PY_INIT
    PY_INIT --> IMPORT
    IMPORT --> CONTEXT
```

**Python Dialect Registration:**

The initialization hook in [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17]() automatically registers all ByteIR dialects when the `byteir` module is imported:

```python
def context_init_hook(context):
    from ._byteir import (
        register_cat_dialect, register_ace_dialect, 
        register_ccl_dialect, register_byre_dialect,
        register_byre_serial_dialect
    )
    from ._byteir import (
        register_dialect_extensions, 
        register_translation_dialects
    )
    
    register_stablehlo_dialect(context)
    register_mhlo_dialect(context)
    register_cat_dialect(context)
    # ... register all dialects
    register_dialect_extensions(context)
    register_translation_dialects(context)
    
    context.allow_unregistered_dialects = True
```

**Sources:** [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17](), [compiler/lib/CAPI/Dialects.cpp:18-53](), [compiler/include/byteir-c/Dialects.h:18-40]()

### Build System Integration

The Python package build system integrates compiled C++ extensions with Python source files:

```mermaid
graph TB
    subgraph "CMake Build Targets"
        CAPI_AGG["ByteIRCAPIAggregation<br/>Aggregated CAPI library<br/>Links all dialect CAPIs"]
        PY_MODS["ByteIRPythonModules<br/>Python module generation<br/>Copies to build/python_packages/"]
        PY_PACK["byteir-python-pack<br/>Custom target: setup.py bdist_wheel"]
    end
    
    subgraph "Python Sources"
        PY_SRC["compiler/python/byteir/<br/>compile.py<br/>utils.py<br/>tools/*.py"]
        PY_DIALECTS["dialects/*.py<br/>cat/*.py"]
    end
    
    subgraph "C++ Extensions"
        BYTEIR_EXT["_byteir.so<br/>Main Python extension<br/>ByteIRModules.cpp"]
        CAPI_SO["ByteIRCAPIAggregation.so<br/>Shared library with version"]
    end
    
    subgraph "Package Output"
        WHEEL["dist/byteir-X.Y.Z.whl<br/>Distributable wheel"]
    end
    
    CAPI_AGG --> CAPI_SO
    BYTEIR_EXT --> PY_MODS
    CAPI_SO --> PY_MODS
    PY_SRC --> PY_MODS
    PY_DIALECTS --> PY_MODS
    PY_MODS --> PY_PACK
    PY_PACK --> WHEEL
```

**Key Build Specifications:**

- **CAPI Aggregation:** [compiler/python/CMakeLists.txt:65-90]() creates a unified CAPI library linking all MLIR and ByteIR dialects
- **Python Module Generation:** [compiler/python/CMakeLists.txt:95-109]() assembles Python sources and compiled extensions
- **Wheel Packaging:** [compiler/python/setup.py:36-85]() creates distributable wheels with custom build logic

**Sources:** [compiler/python/CMakeLists.txt:1-122](), [compiler/python/setup.py:1-86]()

---

## Compatibility and Versioning Testing

### Byre Serialization Versioning

ByteIR implements versioning for the Byre runtime dialect to ensure serialized modules remain compatible across versions.

**Version Structure:**

```cpp
struct Version {
  uint32_t major;
  uint32_t minor;
  uint32_t patch;
  
  std::string getBytecodeProducerString() const {
    return "BYRE_" + std::to_string(major) + "_" + 
           std::to_string(minor) + "_" + std::to_string(patch);
  }
  
  static ArrayRef<Version> getSupportedVersions() {
    static SmallVector<Version> gVersions = {{1, 0, 0}};
    return gVersions;
  }
  
  static bool checkSupportedVersion(const Version &version);
  static Version getCurrentVersion();
  static std::optional<Version> parse(llvm::StringRef versionStr);
};
```

**Compatibility Testing Workflow:**

1. **Generate test artifacts** with `gen_brt_tests.py` at current version
2. **Store in `./local_golden`** directory as golden reference
3. **Execute compatibility tests** that load and verify serialized modules
4. **Validate version compatibility** through `verifySerializableIRVersion`

The compatibility test validates:
- Serialization format can be read by current version
- Operations, types, and attributes are compatible
- Version constraints are satisfied for all IR elements

**Serializable Interface:**

Operations, types, and attributes implement version checking through interfaces:

```cpp
LogicalResult verifySerializableIRVersion(Operation *topLevelOp,
                                          const Version &version) {
  return topLevelOp->walk([&](Operation *op) {
    if (auto iface = dyn_cast<SerializableOpInterface>(op)) {
      if (version < iface.getMinVersion() || 
          iface.getMaxVersion() < version) {
        op->emitError() << " was not compatible with version " 
                        << version.toString();
        return WalkResult::interrupt();
      }
    }
    // ... check attributes and types
    return WalkResult::advance();
  });
}
```

**Sources:** [tests/build_and_test_e2e.sh:36-39](), [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:34-149]()

---

## Test Infrastructure Summary

The ByteIR testing infrastructure provides comprehensive validation at multiple levels:

| Test Category | Framework | Target | Execution Frequency |
|--------------|-----------|--------|-------------------|
| **Unit Tests** | FileCheck + lit | MLIR pass correctness | Per commit |
| **Numerical Tests** | Golden reference comparison | Operation accuracy | Pre-release |
| **E2E Tests** | Full pipeline validation | System integration | Nightly |
| **Profiling Tests** | Performance measurement | Runtime performance | On-demand |
| **Compatibility Tests** | Versioned serialization | Backward compatibility | Per release |

**Development Workflow:**

1. **Add new pass:** Implement in `compiler/lib/` and register in appropriate category
2. **Write FileCheck test:** Create `.mlir` test file in `compiler/test/` with RUN and CHECK directives
3. **Add numerical test:** If pass affects operation semantics, add golden reference test
4. **Validate with E2E:** Run `build_and_test_e2e.sh` to verify full pipeline integration
5. **Update compatibility:** If changing Byre dialect, update version and add compatibility test

**Sources:** [tests/build_and_test_e2e.sh:1-42](), [compiler/tools/byteir-opt/byteir-opt.cpp:109-164](), [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp:30-83]()

---

