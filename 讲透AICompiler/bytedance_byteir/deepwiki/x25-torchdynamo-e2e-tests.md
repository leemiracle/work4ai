<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page TorchDynamo E2E Tests · fetched 2026-11-17 -->

# TorchDynamo E2E Tests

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

TorchDynamo E2E tests validate the complete integration of ByteIR with PyTorch's `torch.compile` API, including forward and backward passes with gradient checking. These tests compile PyTorch models through the TorchDynamo frontend, execute them using the ByteIR Runtime (BRT), and verify numerical correctness against reference PyTorch implementations.

For general numerical testing of MLIR operations, see [Numerical Testing](#6.1.1). For information about the PyTorch frontend compilation pipeline, see [PyTorch Frontend](#3.1).

## Overview

The TorchDynamo E2E testing system integrates ByteIR as a custom backend for PyTorch's `torch.compile` API. This allows PyTorch models to be compiled through the full ByteIR stack and validated against PyTorch's native execution, including automatic differentiation support.

**Key Features:**
- Full forward and backward pass compilation
- Gradient correctness validation
- Flash Attention integration tests
- Support for custom operators (byteir.* namespace)
- Automatic graph partitioning for forward/backward graphs

### TorchDynamo Integration Architecture

```mermaid
graph TB
    subgraph "PyTorch Model"
        Model["torch.nn.Module"]
        Compile["torch.compile(backend=byteir_compile_fx)"]
        Model --> Compile
    end
    
    subgraph "TorchDynamo Tracing"
        FXGraph["FX Graph Capture"]
        AOTAutograd["AOT Autograd<br/>Decomposition"]
        Partition["Graph Partitioning<br/>Forward/Backward"]
        
        Compile --> FXGraph
        FXGraph --> AOTAutograd
        AOTAutograd --> Partition
    end
    
    subgraph "ByteIR Compilation"
        FwdCompile["byteir_compile_fx_inner<br/>is_backward=False"]
        BwdCompile["byteir_compile_fx_inner<br/>is_backward=True"]
        
        Partition --> FwdCompile
        Partition --> BwdCompile
        
        Preprocess["preprocess_fx_graph"]
        FlashAttn["replace_flash_attn"]
        TorchFE["torch_frontend.compile_dynamo_model"]
        ByteIRComp["byteir.compile"]
        
        FwdCompile --> Preprocess
        BwdCompile --> Preprocess
        Preprocess --> FlashAttn
        FlashAttn --> TorchFE
        TorchFE --> ByteIRComp
    end
    
    subgraph "BRT Execution"
        ByteIRFunc["ByteIRFunction"]
        Session["brt.Session"]
        ReqCtx["RequestContext<br/>I/O Binding"]
        
        ByteIRComp --> ByteIRFunc
        ByteIRFunc --> Session
        Session --> ReqCtx
    end
    
    subgraph "Validation"
        Golden["PyTorch Native<br/>Execution"]
        Compare["torch.testing.assert_close"]
        
        ReqCtx --> Compare
        Model --> Golden
        Golden --> Compare
    end
    
    style FwdCompile fill:#e1f5ff
    style BwdCompile fill:#e1f5ff
    style ByteIRFunc fill:#ffe1e1
    style Compare fill:#e1ffe1
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:1-177](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:1-169]()

## Backend Implementation

### byteir_compile_fx Backend

The `byteir_compile_fx` function serves as the TorchDynamo backend entry point, integrating with PyTorch's AOT Autograd system to handle both forward and backward graph compilation.

**Implementation Details:**

| Component | Description | Location |
|-----------|-------------|----------|
| `byteir_compile_fx` | Main backend function | [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:142-176]() |
| `byteir_compile_fx_inner` | Per-graph compiler | [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:84-133]() |
| AOT Autograd Integration | Automatic differentiation | [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:167-176]() |
| Graph Partitioning | Forward/backward separation | [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:160-164]() |

**Compilation Flow:**

```mermaid
graph LR
    Input["FX GraphModule<br/>+ example_inputs"]
    
    subgraph "Preprocessing"
        Decompose["get_decompositions<br/>list_decomposed_ops"]
        AttnPattern["fx_replace_attn_pattern"]
        FlashAttn["replace_flash_attn"]
    end
    
    subgraph "AOT Autograd"
        FwComp["fw_compiler"]
        BwComp["bw_compiler"]
        Partition["partition_fn<br/>min_cut_rematerialization"]
    end
    
    subgraph "Per-Graph Compilation"
        FXPreproc["preprocess_fx_graph"]
        GetNone["get_none_indices"]
        TorchComp["torch_frontend.compile_dynamo_model"]
        ByteIRComp["byteir.compile<br/>target=cuda_with_ait"]
        MakeBIRFunc["ByteIRFunction<br/>constructor"]
    end
    
    Input --> Decompose
    Decompose --> AttnPattern
    AttnPattern --> FlashAttn
    FlashAttn --> Partition
    
    Partition --> FwComp
    Partition --> BwComp
    
    FwComp --> FXPreproc
    BwComp --> FXPreproc
    
    FXPreproc --> GetNone
    GetNone --> TorchComp
    TorchComp --> ByteIRComp
    ByteIRComp --> MakeBIRFunc
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:84-176]()

### Decomposition and Preprocessing

The backend applies several preprocessing steps to the FX graph before compilation:

**Decomposition Operations:**
- Operations are decomposed using `list_decomposed_ops()` from torch_frontend
- Standard PyTorch decompositions via `get_decompositions()`
- Backend-legal ops: `BYTEIR_CUSTOM_OPS + GENERIC_CUSTOM_OPS`

**Pattern Replacements:**
- `fx_replace_attn_pattern`: Identifies and replaces attention patterns with `scaled_dot_product_attention`
- `replace_flash_attn`: Converts `scaled_dot_product_attention` to `byteir.flash_attn` custom operators

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:152-158](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:21-29]()

## ByteIRFunction Execution Wrapper

The `ByteIRFunction` class wraps a BRT session and provides a PyTorch-compatible callable interface for executing compiled models.

### Class Structure

```mermaid
classDiagram
    class ByteIRFunction {
        -_session: brt.Session
        -_req: RequestContext
        -_output_shapes: List[Shape]
        -_output_dtypes: List[dtype]
        -_none_indices: List[int]
        +__init__(module_path, output_shapes, output_dtypes, none_indices)
        +__call__(*inputs) List[Tensor]
    }
    
    class BRTSession {
        +load(module_path)
        +new_request_context(stream)
        +get_input_arg_offsets()
        +get_output_arg_offsets()
        +get_static_shape(offset)
    }
    
    class RequestContext {
        +bind_arg(offset, data_ptr)
        +finish_io_binding()
        +run()
        +sync()
    }
    
    ByteIRFunction --> BRTSession
    ByteIRFunction --> RequestContext
    BRTSession ..> RequestContext : creates
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-81]()

### Execution Workflow

The `ByteIRFunction.__call__` method implements the following execution sequence:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Allocate outputs | Create empty tensors with shape/dtype metadata | [backend.py:52-55]() |
| 2. Verify shapes | Assert input/output shapes match session metadata | [backend.py:56-59]() |
| 3. Bind inputs | Bind input tensor data pointers to BRT session | [backend.py:61-62]() |
| 4. Bind outputs | Bind output tensor data pointers to BRT session | [backend.py:63-64]() |
| 5. Execute | Call `finish_io_binding()`, `run()`, `sync()` | [backend.py:65-67]() |
| 6. Handle None values | Insert None values at appropriate indices | [backend.py:69-80]() |

**Memory Management:**
- Uses CUDA caching allocator: `caching_allocator_alloc` and `caching_allocator_delete`
- Integrates with PyTorch's memory pool
- Supports current CUDA stream via `torch.cuda.current_stream()`

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:37-81]()

### None Value Handling

The system tracks and preserves `None` return values from the original FX graph:

```mermaid
graph LR
    FXGraph["FX Graph<br/>with None outputs"]
    GetNone["get_none_indices"]
    NoneIndices["none_indices: List[int]"]
    Compile["Compile<br/>non-None outputs only"]
    Results["results: List[Tensor]"]
    Insert["Insert None<br/>at tracked indices"]
    Final["Final results<br/>with None values"]
    
    FXGraph --> GetNone
    GetNone --> NoneIndices
    NoneIndices --> Compile
    Compile --> Results
    Results --> Insert
    NoneIndices --> Insert
    Insert --> Final
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:92](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:69-80]()

## Test Suite Organization

### Test Structure

The TorchDynamo E2E tests are organized in the following structure:

```
tests/numerical_test/torch_dynamo_e2e_testing/
├── backend.py                    # ByteIR backend implementation
├── execute.py                    # Test execution orchestration
└── test_suite/
    └── test_flash_attn.py       # Flash Attention test cases
```

### Test Execution Entry Point

Tests are executed through the `run_torch_dynamo_tests()` function, which filters tests based on GPU compute capability:

```mermaid
graph TB
    Entry["run_torch_dynamo_tests(arch)"]
    CheckArch{"arch >= 80?"}
    SM80Tests["SM80_PLUS_DYNAMO_TESTS"]
    
    TestFlashAttn["test_flash_attn_unit"]
    TestFlashAttnFunc["test_flash_attn_functional_unit"]
    TestKVCache["test_flash_attn_kvcache<br/>(commented out)"]
    
    Entry --> CheckArch
    CheckArch -->|Yes| SM80Tests
    SM80Tests --> TestFlashAttn
    SM80Tests --> TestFlashAttnFunc
    SM80Tests -.-> TestKVCache
    
    style TestKVCache stroke-dasharray: 5 5
```

**Compute Capability Requirements:**
- SM80+ (Ampere or newer): Required for Flash Attention tests
- Tests are skipped on older architectures

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/execute.py:1-24]()

## Flash Attention Tests

### Test Cases

The Flash Attention test suite validates different variants of scaled dot product attention:

| Test Function | Attention Variant | Input Shape | Forward | Backward |
|--------------|-------------------|-------------|---------|----------|
| `test_flash_attn_unit` | `torch.ops.aten.scaled_dot_product_attention` | (2, 12, 256, 128) | ✓ | ✓ |
| `test_flash_attn_functional_unit` | `torch.nn.functional.scaled_dot_product_attention` | (2, 12, 256, 128) | ✓ | ✓ |
| `test_flash_attn_kvcache` | `torch.ops.byteir.flash_attn_kvcache` | (2, 1, 3, 32) | ✓ | ✗ |

**Common Parameters:**
- dtype: `torch.float16` (FP16 precision)
- device: `cuda:0`
- requires_grad: `True` (for backward pass tests)

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:1-169]()

### Test Pattern: Forward and Backward Validation

Each test follows a consistent pattern for validating both forward and backward passes:

```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Model as Model (ByteIR)
    participant Golden as Model (PyTorch)
    participant Compile as torch.compile
    participant Validate as torch.testing.assert_close
    
    Test->>Model: Create model
    Test->>Golden: Create golden model
    Test->>Golden: load_state_dict from model
    
    Test->>Test: Create input tensors (q, k, v)
    Test->>Test: Clone inputs for golden
    Test->>Model: zero_grad()
    Test->>Golden: zero_grad()
    
    Test->>Compile: torch.compile(model, backend=byteir_compile_fx)
    Compile-->>Test: optimized_model
    
    Test->>Model: output = optimized_model(q, k, v)
    Test->>Golden: golden_output = model_golden(q_clone, k_clone, v_clone)
    
    Test->>Validate: assert_close(output, golden_output)
    
    Test->>Model: output.mean().backward()
    Test->>Golden: golden_output.mean().backward()
    
    Test->>Validate: assert_close(q.grad, q_clone.grad)
    Test->>Validate: assert_close(k.grad, k_clone.grad)
    Test->>Validate: assert_close(v.grad, v_clone.grad)
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:16-44](), [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:55-83]()

### Flash Attention Model Implementations

#### Standard Attention Model

```python
class FlashAttnModel(torch.nn.Module):
    def forward(self, q, k, v):
        return torch.ops.aten.scaled_dot_product_attention(
            q, k, v, attn_mask=None, is_causal=True, scale=0.2, dropout_p=0.0
        )
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:6-13]()

#### Functional Attention Model

```python
class FlashAttnFunctionalModel(torch.nn.Module):
    def forward(self, q, k, v):
        return torch.nn.functional.scaled_dot_product_attention(q, k, v, is_causal=True)
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:47-53]()

#### KV Cache Model

```python
class FlashAttnKVCacheModel(torch.nn.Module):
    def forward(self, q, k, v, kcache, vcache, seqlen):
        out, _ = torch.ops.byteir.flash_attn_kvcache(
            q, k, v, kcache, vcache, seqlen, 0.5, True
        )
        return out
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:86-94]()

## Custom Flash Attention Operators

The ByteIR Flash Attention integration defines custom operators in the `byteir` namespace that are registered with PyTorch's operator library.

### Operator Definitions

| Operator | Signature | Purpose |
|----------|-----------|---------|
| `byteir::flash_attn_fwd` | `(q, k, v, dropout_p, scale, causal, return_softmax) -> (out, q_pad, k_pad, v_pad, out_pad, softmax_lse, p, rng)` | Forward pass |
| `byteir::flash_attn_bwd` | `(dout, q, k, v, out, softmax_lse, dropout_p, scale, causal, rng) -> (dq, dk, dv, softmax_d, dq_accum)` | Backward pass |
| `byteir::flash_attn_kvcache` | `(q, k, v, kcache, vcache, seqlen_k, scale, causal) -> (out, softmax_lse)` | KV cache variant |

**Operator Registration:**
- Uses PyTorch's `torch.library.Library` API
- Registered with "CompositeExplicitAutograd" implementation
- Returns meta tensors for shape inference

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:1-250]()

### CustomFlashAttnFunc Autograd Function

The `CustomFlashAttnFunc` class implements PyTorch's autograd function protocol to enable automatic differentiation:

```mermaid
graph TB
    subgraph "Forward Pass"
        FwdInput["Inputs: q, k, v<br/>dropout_p, scale<br/>causal, return_softmax"]
        FwdOp["torch.ops.byteir.flash_attn_fwd"]
        FwdSave["ctx.save_for_backward<br/>q_pad, k_pad, v_pad<br/>out_pad, softmax_lse, rng"]
        FwdOutput["Output: out<br/>(transposed 1,2)"]
        
        FwdInput --> FwdOp
        FwdOp --> FwdSave
        FwdOp --> FwdOutput
    end
    
    subgraph "Backward Pass"
        BwdInput["Gradient: dout<br/>(transposed 1,2)"]
        BwdRestore["ctx.saved_tensors"]
        BwdOp["torch.ops.byteir.flash_attn_bwd"]
        BwdOutput["Gradients: dq, dk, dv<br/>+ None for non-tensor args"]
        
        BwdInput --> BwdOp
        BwdRestore --> BwdOp
        BwdOp --> BwdOutput
    end
    
    FwdSave --> BwdRestore
```

**Key Implementation Details:**
- Forward pass transposes inputs (1, 2) for Flash Attention V2 format
- Backward pass transposes gradients back to original format
- Saves intermediate tensors (q_pad, k_pad, v_pad, out_pad, softmax_lse, rng_state) for backward
- Handles head dimension padding by slicing gradients

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:100-149]()

## Integration with E2E Test Script

The TorchDynamo tests are integrated into the overall E2E test workflow:

### Build and Test Script Flow

```mermaid
graph TB
    Start["build_and_test_e2e.sh"]
    
    subgraph "Build Phase"
        BuildComp["Build Compiler<br/>build_and_test.sh --no-test"]
        BuildRT["Build Runtime<br/>build_and_test.sh --cuda --python --no-test"]
        BuildTF["Build torch_frontend<br/>build_and_test.sh --no-test"]
    end
    
    subgraph "Install Phase"
        InstallAIT["pip install AITemplate"]
        InstallComp["pip install compiler wheel"]
        InstallRT["pip install runtime wheel"]
        InstallTF["pip install torch_frontend wheel"]
        InstallMHLO["install_mhlo_tools"]
    end
    
    subgraph "Test Phase"
        NumTest["Numerical Test<br/>main.py --target all"]
        ProfileTest["Profiler Test<br/>profiler.py"]
        CompatTest["Compatibility Test<br/>main.py --testdir=./local_golden"]
    end
    
    Start --> BuildComp
    BuildComp --> BuildRT
    BuildRT --> BuildTF
    
    BuildTF --> InstallAIT
    InstallAIT --> InstallComp
    InstallComp --> InstallRT
    InstallRT --> InstallTF
    InstallTF --> InstallMHLO
    
    InstallMHLO --> NumTest
    NumTest --> ProfileTest
    ProfileTest --> CompatTest
```

**Note:** TorchDynamo tests are executed as part of the numerical test suite in `main.py --target all`.

**Sources:** [tests/build_and_test_e2e.sh:1-42]()

## Compilation Artifacts and Directory Structure

The TorchDynamo backend generates compilation artifacts in a structured directory layout:

### Output Directory Structure

```
./local_test/
├── test_forward_0/
│   ├── test_forward_0.stablehlo.mlir    # StableHLO IR from torch_frontend
│   └── test_forward_0.rt.mlir            # ByRE runtime IR from byteir.compile
├── test_backward_1/
│   ├── test_backward_1.stablehlo.mlir
│   └── test_backward_1.rt.mlir
└── ...
```

**File Naming Convention:**
- Model name: `test` (hardcoded)
- Category: `forward` or `backward`
- Graph ID: Sequential counter from `g_graph_id`
- Extensions: `.stablehlo.mlir` for frontend output, `.rt.mlir` for BRT executable

**Global Graph Counter:**
```python
g_graph_id = count(0)  # Generates unique IDs: 0, 1, 2, ...
category_name = f"{category}_{next(g_graph_id)}"
```

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:82](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:103-113]()

## Gradient Checking Strategy

The tests validate automatic differentiation by comparing gradients computed through ByteIR with those from PyTorch's native autograd:

### Gradient Validation Workflow

```mermaid
graph TB
    subgraph "Setup"
        CreateTensors["Create input tensors<br/>with requires_grad=True"]
        CloneTensors["Clone tensors for golden model"]
        ZeroGrad["zero_grad() both models"]
    end
    
    subgraph "Forward Pass"
        ByteIRFwd["ByteIR Model<br/>output = optimized_model(q, k, v)"]
        GoldenFwd["Golden Model<br/>golden_output = model_golden(q_clone, k_clone, v_clone)"]
        CompareFwd["assert_close(output, golden_output)"]
        
        ByteIRFwd --> CompareFwd
        GoldenFwd --> CompareFwd
    end
    
    subgraph "Backward Pass"
        Loss["loss = output.mean()"]
        ByteIRBwd["loss.backward()<br/>Triggers backward graph compilation"]
        GoldenBwd["golden_loss.backward()"]
    end
    
    subgraph "Gradient Validation"
        CompareQ["assert_close(q.grad, q_clone.grad)"]
        CompareK["assert_close(k.grad, k_clone.grad)"]
        CompareV["assert_close(v.grad, v_clone.grad)"]
    end
    
    CreateTensors --> CloneTensors
    CloneTensors --> ZeroGrad
    ZeroGrad --> ByteIRFwd
    ZeroGrad --> GoldenFwd
    
    CompareFwd --> Loss
    Loss --> ByteIRBwd
    Loss --> GoldenBwd
    
    ByteIRBwd --> CompareQ
    GoldenBwd --> CompareQ
    CompareQ --> CompareK
    CompareK --> CompareV
```

**Key Validation Points:**
1. **Forward Output:** Verify computed output matches PyTorch reference
2. **Input Gradients:** Verify all input gradients (dq, dk, dv) match reference
3. **Numerical Tolerance:** Uses `torch.testing.assert_close` with default tolerances

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:16-44]()

## Compiler Target Configuration

The TorchDynamo backend compiles models with specific target configurations:

**Compilation Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `compile_type` | `"stablehlo"` | Frontend output format |
| `backend_legal_ops` | `BYTEIR_CUSTOM_OPS + GENERIC_CUSTOM_OPS` | Legal operations for backend |
| `entry_func` | `"main"` | Entry point function name |
| `target` | `"cuda_with_ait"` | Backend target (CUDA + AITemplate) |

**Backend Legal Operations:**
- `BYTEIR_CUSTOM_OPS`: ByteIR-specific custom calls (flash_attn, etc.)
- `GENERIC_CUSTOM_OPS`: Generic custom operation support

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:95-121]()

---

