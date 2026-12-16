<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 4 Compiler Architecture · fetched 2026-11-17 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.h](compiler/include/byteir/Dialect/mhlo/Passes.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.td](compiler/include/byteir/Dialect/mhlo/Passes.td)
- [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h](compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h](compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h](compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Dialect/mhlo/CMakeLists.txt](compiler/lib/Dialect/mhlo/CMakeLists.txt)
- [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp](compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp)
- [compiler/lib/Pipelines/HloGraphOpt.cpp](compiler/lib/Pipelines/HloGraphOpt.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/scripts/gen_testcases_and_check_diff.sh](compiler/scripts/gen_testcases_and_check_diff.sh)
- [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir](compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir)
- [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir](compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir)
- [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir](compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [runtime/README.md](runtime/README.md)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)
- [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir](tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir)

</details>



## Purpose and Scope

This document describes the architecture of the ByteIR compiler core, including its multi-stage compilation pipeline, dialect system, optimization passes, and code generation backends. The compiler transforms high-level machine learning IR (MHLO/StableHLO) into executable formats for CUDA and CPU targets.

For information about:
- Frontend compilation from frameworks (PyTorch, ONNX, TensorFlow), see [Frontend Compilers](#3)
- Runtime execution of compiled models, see [Runtime Execution](#5)
- Specific dialect details, see [MLIR Dialects](#4.2)
- Testing infrastructure, see [Testing and Development](#6)

---

## Architecture Overview

ByteIR implements a multi-tier compilation system organized around progressive dialect lowering. The compiler operates on MLIR modules, applying transformation passes that lower operations through increasingly concrete representations until reaching target-specific executable formats.

### Compilation Flow

```mermaid
graph TB
    Input["Input: MHLO/StableHLO Module"]
    GraphOpt["hlo-graph-opt Pipeline<br/>Canonicalization<br/>Shape Inference<br/>Folding"]
    FusionOpt["hlo-fusion-opt Pipeline<br/>ElementwiseFusion<br/>MatmulEpilogueFusion<br/>ReductionFusion"]
    CatOpt["Cat Optimization<br/>(Optional for AIT/Triton)<br/>GEMM/BMM/Softmax"]
    LinalgTensor["linalg-tensor-opt<br/>HLO → Linalg<br/>Tiling/Vectorization"]
    ByreTensor["byre-tensor-opt<br/>Device Clustering<br/>Shape Annotation"]
    Bufferize["byteir-bufferize-opt<br/>Tensor → MemRef"]
    BackendOpt["Backend-Specific Opt<br/>gpu-opt or host-opt<br/>SCF/MemRef passes"]
    CodeGen["Code Generation<br/>nvvm-codegen (PTX)<br/>to-llvm (LLVM IR/BC)"]
    ByreHost["byre-host<br/>Entry Point Creation<br/>Serialization"]
    Output["Output: Byre Module + Artifacts<br/>(.mlir/.mlirbc + .ptx/.ll.bc)"]
    
    Input --> GraphOpt
    GraphOpt --> FusionOpt
    FusionOpt --> CatOpt
    CatOpt --> LinalgTensor
    FusionOpt --> LinalgTensor
    LinalgTensor --> ByreTensor
    ByreTensor --> Bufferize
    Bufferize --> BackendOpt
    BackendOpt --> CodeGen
    BackendOpt --> ByreHost
    CodeGen --> Output
    ByreHost --> Output
```

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73]()

The compilation process consists of distinct phases, each operating on specific dialects:

| Phase | Input Dialect | Output Dialect | Primary Function |
|-------|--------------|----------------|------------------|
| Graph Optimization | MHLO | MHLO | Canonicalization, folding, simplification |
| Fusion | MHLO | MHLO (with fusion ops) | Pattern-based operation clustering |
| Cat Specialization | MHLO | Cat (optional) | Fused GEMM/BMM/Softmax via AIT/Triton |
| Linalg Lowering | MHLO/Cat | Linalg | Generic operation representation |
| Bufferization | Tensor | MemRef | Memory allocation strategy |
| Backend Optimization | MemRef | MemRef + GPU/SCF | Target-specific transformations |
| Code Generation | MemRef + GPU | PTX/LLVM | Executable code emission |
| Runtime Wrapping | All | Byre | Runtime IR serialization |

---

## Compilation Entry Points

### Python API

The primary compilation interface is `byteir.compile()` in [compiler/python/byteir/compile.py:563-595]():

```python
def compile(
    input_file_path: str,
    output_file_path: str,
    entry_func: str = "main",
    target: str = "cuda",
    gpu_arch: str = "local",
    cpu_arch: str = "x86_64",
    byre_serial_version: str = "1.0.0",
    verbose: bool = False,
    enable_tf32: bool = False,
    parallelism: int = 1,
    disable_byteir_ait_cache: bool = False,
    **kwargs
) -> None
```

This function:
1. Loads the input MLIR module (`.mlir` or `.mlirbc` format)
2. Legalizes StableHLO to MHLO
3. Dispatches to target-specific compilation backends via `look_up_backend(target)`
4. Outputs host MLIR and device artifacts (PTX, LLVM BC)

**Sources:** [compiler/python/byteir/compile.py:563-595](), [compiler/python/byteir/compile.py:491-561]()

### Compilation Targets

ByteIR supports multiple backend configurations registered via `@register_byteir_compiler_backend`:

| Target | Device | Description | Implementation |
|--------|--------|-------------|----------------|
| `cuda` | CUDA | Standard CUDA compilation with PTX | `_compile_cuda()` [compiler/python/byteir/compile.py:83-173]() |
| `cuda_with_ait` | CUDA | CUDA + AITemplate for fused ops | `_compile_cuda_with_ait()` [compiler/python/byteir/compile.py:175-287]() |
| `cuda_with_triton` | CUDA | CUDA + Triton for fused ops | `_compile_cuda_with_triton()` [compiler/python/byteir/compile.py:290-402]() |
| `cpu` | CPU | CPU compilation via LLVM | `_compile_cpu()` [compiler/python/byteir/compile.py:405-489]() |

**Sources:** [compiler/python/byteir/compile.py:83-489]()

### Command-Line Tool

The `byteir-opt` tool provides command-line access to all transformation passes:

```bash
byteir-opt input.mlir \
  --hlo-graph-opt="entry-func=main target=cuda" \
  --hlo-fusion-opt \
  --linalg-tensor-opt \
  -o output.mlir
```

The tool is implemented in [compiler/tools/byteir-opt/byteir-opt.cpp:109-164]() and registers all dialects and passes.

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:109-164](), [compiler/python/byteir/tools/compiler.py:1-46]()

---

## Pass Pipeline Architecture

### Pipeline Structure

ByteIR organizes passes into named pipelines that are invoked sequentially. Each pipeline is a composition of individual passes with specific ordering guarantees.

```mermaid
graph TB
    subgraph "Graph Optimization Pipeline"
        Inline["Inliner"]
        Canonicalize1["Canonicalize"]
        ExpandTuples["ExpandHloTuples<br/>FlattenTuple"]
        UnfuseBN["UnfuseBatchNorm"]
        HloFolder["HloFolder"]
        HloSimplify["HloSimplify"]
        LegalizeDot["LegalizeDotToDotGeneral"]
        FuseTranspose["FuseTransposeIntoDotGeneral"]
        ConvertOp["ConvertOpToCustomCall"]
    end
    
    subgraph "Fusion Pipeline"
        ElementFusion["ElementwiseFusion"]
        MatmulFusion["MatmulEpilogueFusion"]
        ReductionFusion["ReductionFusion"]
        AggressiveFusion["HloAggressiveFusion"]
    end
    
    subgraph "Lowering Pipeline"
        LinalgTensor["LinalgTensorOpt"]
        ByreTensor["ByreTensorOpt"]
        Bufferize["ByteirBufferizeOpt"]
        LinalgMemref["LinalgMemrefOpt"]
        ScfOpt["ScfOpt"]
    end
    
    subgraph "Backend Pipeline"
        GpuOpt["GpuOpt<br/>(CUDA only)"]
        HostOpt["HostOpt<br/>(CPU only)"]
        SetSpace["SetOpSpace<br/>SetArgSpace"]
        ByreOpt["ByreOpt"]
    end
    
    Inline --> Canonicalize1
    Canonicalize1 --> ExpandTuples
    ExpandTuples --> UnfuseBN
    UnfuseBN --> HloFolder
    HloFolder --> HloSimplify
    HloSimplify --> LegalizeDot
    LegalizeDot --> FuseTranspose
    FuseTranspose --> ConvertOp
    
    ConvertOp --> ElementFusion
    ElementFusion --> MatmulFusion
    MatmulFusion --> ReductionFusion
    ReductionFusion --> AggressiveFusion
    
    AggressiveFusion --> LinalgTensor
    LinalgTensor --> ByreTensor
    ByreTensor --> Bufferize
    Bufferize --> LinalgMemref
    LinalgMemref --> ScfOpt
    
    ScfOpt --> GpuOpt
    ScfOpt --> HostOpt
    GpuOpt --> SetSpace
    HostOpt --> SetSpace
    SetSpace --> ByreOpt
```

**Sources:** [compiler/python/byteir/compile.py:104-142](), [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73]()

### Key Pass Pipelines

#### hlo-graph-opt

Implements high-level graph transformations on MHLO IR:

```cpp
void createHloGraphOptPipelineImpl(OpPassManager &pm,
                                   const std::string &entryFunc,
                                   const std::string &target) {
  pm.addPass(createInlinerPass());
  pm.addPass(createCanonicalizerPass());
  pm.addPass(mhlo::createExpandHloTuplesPass(entryFunc));
  pm.addNestedPass<func::FuncOp>(createUnfuseBatchNormPass());
  pm.addNestedPass<func::FuncOp>(createHloFolderPass());
  pm.addNestedPass<func::FuncOp>(createHloSimplifyPass());
  // ... more passes
}
```

**Key Operations:**
- Constant folding via `HloFolderPass`
- Batch normalization decomposition via `UnfuseBatchNormPass`
- Dot operation canonicalization
- Custom call generation for unsupported ops

**Sources:** [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73](), [compiler/include/byteir/Dialect/mhlo/Passes.td:190-230]()

#### hlo-fusion-opt

Implements operation fusion using pattern-based clustering:

```python
PassManager().parse("builtin.module(hlo-fusion-opt{outline-single-elemwise-op})")
```

**Fusion Strategies:**

| Pass | Attribute | Fusion Pattern | Implementation |
|------|-----------|---------------|----------------|
| `ElementwiseFusion` | `__byteir_elementwise_fusion__` | Element-wise ops + broadcasts | [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:80-217]() |
| `MatmulEpilogueFusion` | `__byteir_matmul_epilogue_fusion__` | Dot + element-wise epilogue | [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:224-257]() |
| `ReductionFusion` | `__byteir_reduction_fusion__` | Reduction + producers | [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:263-335]() |
| `HloAggressiveFusion` | `__byteir_hlo_aggressive_fusion__` | All fusible MHLO ops | [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:341-391]() |
| `CatFusion` | `__byteir_cat_fusion__` | Cat dialect ops | [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:397-438]() |

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:1-112](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:38-672]()

#### linalg-tensor-opt

Lowers MHLO operations to Linalg dialect on tensors, performing tiling and vectorization:

```python
PassManager.parse("builtin.module(linalg-tensor-opt)")
```

This pipeline converts high-level operations into structured loops represented as `linalg.generic` operations.

**Sources:** [compiler/python/byteir/compile.py:110](), [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir:1-60]()

#### byre-tensor-opt

Prepares operations for the Byre runtime dialect:

```python
PassManager.parse("builtin.module(byre-tensor-opt{append-arg-types entry-func=main})")
```

**Key Transformations:**
- Device clustering via `GraphClusteringByDevice`
- Argument type annotation
- TF32 enablement for CUDA targets

**Sources:** [compiler/python/byteir/compile.py:114-117]()

#### byteir-bufferize-opt

Converts tensor-based IR to buffer-based (MemRef) IR:

```python
PassManager.parse("builtin.module(byteir-bufferize-opt)")
```

This critical phase determines memory allocation strategies and buffer management.

**Sources:** [compiler/python/byteir/compile.py:119]()

---

## Fusion System

### Generic Fusion Framework

ByteIR implements a generic fusion framework based on the `GenericFusionPass` template in [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:51-130]():

```cpp
template <typename DerivedT>
class GenericFusionPass : public GenericFusionBase<DerivedT> {
  void runOnOperation() override {
    func::FuncOp funcOp = this->getOperation();
    auto fuse_config = static_cast<DerivedT *>(this)->getConfig();
    ProducerFusionPlanner planner(
        funcOp, fuse_config.fuse_candidate, fuse_config.fuse_start,
        fuse_config.fuse_trigger, fuse_config.fuse_with);
    planner.run();
    // Apply fusion patterns...
  }
};
```

Each fusion pass defines a `GenericFuserConfig` specifying:
- `fuse_candidate`: Which ops can be fused
- `fuse_start`: Which ops can start a fusion cluster
- `fuse_trigger`: Which ops trigger fusion
- `fuse_with`: Whether two ops can fuse together
- `valid_single_op`: Whether single ops should be clustered
- `valid_fusion_pattern`: Pattern validation

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:37-133]()

### Elementwise Fusion

Fuses chains of element-wise operations and broadcasts:

```cpp
bool isFusibleCandidate(Operation *op) {
  return isMhlo(op) &&
         (isMhloElementwiseOp(op) || isSplatMhloConstantLike(op) ||
          isa<mhlo::BroadcastInDimOp, mhlo::ReshapeOp>(op) ||
          isCustomMhloRngOp(op));
}

bool isFusibleTrigger(Operation *op) {
  if (isMhloElementwiseOp(op) || isa<mhlo::ReshapeOp>(op)) {
    return true;
  }
  // Special broadcast handling...
}
```

**Example Transformation:**

Input:
```mlir
%0 = mhlo.add %arg0, %arg1 : tensor<4xf32>
%1 = mhlo.abs %0 : tensor<4xf32>
%2 = mhlo.add %1, %arg2 : tensor<4xf32>
```

Output:
```mlir
%0 = mhlo.fusion {
  %1 = mhlo.add %arg0, %arg1 : tensor<4xf32>
  %2 = mhlo.abs %1 : tensor<4xf32>
  %3 = mhlo.add %2, %arg2 : tensor<4xf32>
  mhlo.return %3
} {__byteir_elementwise_fusion__}
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:80-217](), [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir:5-20]()

### Matmul Epilogue Fusion

Fuses element-wise operations into matrix multiplication epilogues:

```cpp
bool isFusibleStart(Operation *op) { 
  return isa<mhlo::DotOp>(op); 
}

bool isFusibleTrigger(Operation *op) {
  // Trigger for anything but dot
  return !isa<mhlo::DotOp>(op);
}
```

This enables fused operations like `MatMul + Bias + ReLU` which are critical for performance.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:224-257]()

### Aggressive Fusion

The most permissive fusion strategy, attempting to fuse all compatible MHLO operations:

```cpp
bool isFusibleCandidate(Operation *op) {
  if (isCustomMhloRngOp(op) || isCustomMhloByteirRepeatOp(op))
    return true;
  if (llvm::isa<mhlo::CustomCallOp>(op))
    return false;
  return isMhlo(op);
}

bool isFusibleWith(Operation *, Operation *) {
  return true;  // Fuse everything
}
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:341-391](), [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir:4-17]()

---

## Dialect System

### MHLO/StableHLO Dialect

**Purpose:** Primary input IR representing high-level operations from ML frameworks.

**Key Operations:**
- Arithmetic: `mhlo.add`, `mhlo.multiply`, `mhlo.abs`
- Linear algebra: `mhlo.dot`, `mhlo.dot_general`, `mhlo.convolution`
- Shape manipulation: `mhlo.reshape`, `mhlo.broadcast_in_dim`, `mhlo.transpose`
- Control flow: `mhlo.while`, `mhlo.if`
- Custom operations: `mhlo.custom_call`

**Registration:**

The dialect is registered via MLIR-HLO external project and loaded in [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17]():

```python
def context_init_hook(context):
    from ._stablehlo import register_dialect as register_stablehlo_dialect
    from ._mlirHlo import register_mhlo_dialect
    
    register_stablehlo_dialect(context)
    register_mhlo_dialect(context)
```

**Legalization:**

StableHLO is legalized to MHLO at the start of compilation:

```python
PassManager.parse("builtin.module(canonicalize,stablehlo-legalize-to-hlo,canonicalize)")
```

**Sources:** [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17](), [compiler/python/byteir/compile.py:524-526](), [compiler/README.md:106-112]()

### Cat Dialect

**Purpose:** Represents specialized fused operations optimized via external code generators (AITemplate, Triton).

**Key Operations:**
```cpp
SUPPORTED_CAT_OPS = [
    "cat.gemm_rrr", "cat.gemm_rcr", "cat.gemm_rrr_bias", "cat.gemm_rcr_bias",
    "cat.bmm_rrr", "cat.bmm_rcr", "cat.bmm_crr", "cat.bmm_ccr",
    "cat.softmax", "cat.layernorm"
]
```

**Code Generation Flow:**

```mermaid
graph LR
    MhloOps["MHLO Operations<br/>(gemm, bmm, softmax)"]
    ConvertHloToCat["convert-hlo-to-cat Pass"]
    CatOps["Cat Operations<br/>(cat.gemm_rrr, etc)"]
    IRProcessor["IRProcessor.ait_opt_pass()"]
    AITCompile["AITemplate Compilation"]
    SoLibrary["Shared Library (.so)"]
    ByreCustomCall["byre.custom_call<br/>with ait_lib_path attr"]
    
    MhloOps --> ConvertHloToCat
    ConvertHloToCat --> CatOps
    CatOps --> IRProcessor
    IRProcessor --> AITCompile
    AITCompile --> SoLibrary
    IRProcessor --> ByreCustomCall
```

**Implementation:**

The `IRProcessor` class in [compiler/python/byteir/dialects/cat/ir_processor.py:52-277]() manages Cat compilation:

```python
class IRProcessor:
    def cat_opt_pass(self, anchor_only=False):
        with self.module.context:
            pass_arg = "builtin.module(func.func(convert-hlo-to-cat{valid-cat-ops=" + \
                       ",".join(SUPPORTED_CAT_OPS) + "}))"
            pm = PassManager.parse(pass_arg)
            pm.run(self.module.operation)
    
    def ait_opt_pass(self, output_dir):
        # Generate AITemplate .so libraries for cat functions
        # Handle caching, parallel compilation
```

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:18-163](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:397-438]()

### Byre Dialect

**Purpose:** Runtime IR representing executable operations with explicit memory management.

**Key Operations:**
- `byre.compute`: Kernel execution
- `byre.copy`: Memory transfer
- Entry point marking via `byre.entry_point` attribute

**Serialization:**

Byre modules are serialized to bytecode (`.mlirbc`) for runtime loading:

```python
if output_type is OutputType.MLIRBC:
    byteir.serialize_byre(module, compile_options.byre_serial_version, output_host_mlirbc_path)
    deserialized_module = byteir.deserialize_byre(open(output_host_mlirbc_path, "rb").read(), context)
```

**Versioning:**

Byre supports versioned serialization with compatibility checking:

```cpp
struct Version {
  uint32_t major;
  uint32_t minor;
  uint32_t patch;
  
  static ArrayRef<Version> getSupportedVersions();
  static Version getCurrentVersion();
  static std::optional<Version> parse(StringRef versionStr);
};
```

Current supported versions are defined in [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:43-58]().

**Sources:** [compiler/python/byteir/compile.py:168-172](), [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:1-149](), [compiler/README.md:132-134]()

### Supporting Dialects

| Dialect | Purpose | Key Operations |
|---------|---------|----------------|
| **Ace** | MHLO supplement operations | Custom tensor operations |
| **Ccl** | Collective communication | `ccl.all_reduce`, `ccl.all_gather` |
| **LinalgExt** | Extended Linalg operations | Advanced tiling, transformations |
| **ShapeExt** | Shape manipulation extensions | Dynamic shape utilities |
| **Lccl** | Low-level collective ops | Device-specific CCL operations |

**Registration:**

All ByteIR dialects are registered via CAPI in [compiler/lib/CAPI/Dialects.cpp:36-53]():

```cpp
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Cat, cat, mlir::cat::CatDialect)
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Ace, ace, mlir::ace::AceDialect)
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Ccl, ccl, mlir::ccl::CclDialect)
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Byre, byre, mlir::byre::ByreDialect)
```

**Sources:** [compiler/lib/CAPI/Dialects.cpp:1-53](), [compiler/README.md:102-135]()

---

## Backend Code Generation

### CUDA Backend

**Pipeline:**

```mermaid
graph TB
    MemRefIR["MemRef IR"]
    GpuOpt["gpu-opt Pass<br/>use-bare-ptr-memref-call-conv<br/>device-file-name"]
    GpuLaunch["GPU Launch Configuration<br/>Block/Grid Sizes"]
    Inline["Inline Pass"]
    LcclToByre["lccl-to-byre<br/>Convert CCL ops"]
    GpuLaunchToByre["gpu-launch-func-to-byre<br/>Convert GPU launches"]
    SetSpace["set-op-space<br/>set-arg-space<br/>Assign device spaces"]
    DeviceModule["Device Module<br/>(Clone for PTX)"]
    NvvmCodegen["nvvm-codegen Pass<br/>gpu-arch=sm_XX"]
    PTXTranslate["translate_to_ptx()"]
    PTXFile[".ptx File"]
    
    MemRefIR --> GpuOpt
    GpuOpt --> GpuLaunch
    GpuLaunch --> Inline
    Inline --> LcclToByre
    LcclToByre --> GpuLaunchToByre
    GpuLaunchToByre --> SetSpace
    SetSpace --> DeviceModule
    DeviceModule --> NvvmCodegen
    NvvmCodegen --> PTXTranslate
    PTXTranslate --> PTXFile
```

**Implementation:**

The CUDA compilation path in [compiler/python/byteir/compile.py:124-154]() performs:

1. **GPU Optimization:**
```python
PassManager.parse("builtin.module(gpu-opt{use-bare-ptr-memref-call-conv=true device-file-name=output.ptx})")
```

2. **Conversion to Byre:**
```python
PassManager.parse("builtin.module(inline)")
PassManager.parse("builtin.module(func.func(lccl-to-byre))")
PassManager.parse("builtin.module(func.func(gpu-launch-func-to-byre))")
PassManager.parse("builtin.module(func.func(set-op-space{entry-func=main space=cuda}))")
PassManager.parse("builtin.module(set-arg-space{entry-func=main all-space=cuda})")
```

3. **PTX Generation:**
```python
# Create device module for PTX generation
module_str = module.operation.get_asm(print_generic_op_form=True)
device_module = ir.Module.parse(module_str, context)

PassManager.parse("builtin.module(nvvm-codegen{use-bare-ptr-memref-call-conv=true gpu-arch=sm_80})")
byteir.translate_to_ptx(device_module, output_file_dir + "/" + output_file_prefix, gpu_arch)
```

**GPU Architecture Detection:**

```python
def detect_gpu_arch_with_nvidia_smi():
    proc = Popen(["nvidia-smi", "--query-gpu=gpu_name", "--format=csv"], ...)
    sm_names = {
        "sm_70": ["V100"],
        "sm_75": ["T4", "Quadro T2000"],
        "sm_80": ["PG509", "A100", "A10", "RTX 30", "A30", "RTX 40", "A16"],
        "sm_90": ["H100", "H800"],
    }
```

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/utils.py:154-174]()

### CPU Backend

**Pipeline:**

```mermaid
graph TB
    MemRefIR["MemRef IR"]
    HostOpt["host-opt Pass<br/>file-name=output.kernel.ll.bc"]
    SetSpace["set-op-space<br/>set-arg-space<br/>space=cpu"]
    LLVMModule["LLVM Module<br/>(Clone)"]
    ToLLVM["to-llvm Pass"]
    TranslateLLVMBC["translate_to_llvmbc()"]
    TranslateLLVMIR["translate_to_llvmir()"]
    BCFile[".kernel.ll.bc File"]
    LLFile[".kernel.ll File"]
    
    MemRefIR --> HostOpt
    HostOpt --> SetSpace
    SetSpace --> LLVMModule
    LLVMModule --> ToLLVM
    ToLLVM --> TranslateLLVMBC
    ToLLVM --> TranslateLLVMIR
    TranslateLLVMBC --> BCFile
    TranslateLLVMIR --> LLFile
```

**Implementation:**

The CPU backend in [compiler/python/byteir/compile.py:449-473]() generates LLVM bitcode:

```python
PassManager.parse("builtin.module(host-opt{file-name=output.kernel.ll.bc})")

PassManager.parse("builtin.module(func.func(set-op-space{entry-func=main space=cpu}))")
PassManager.parse("builtin.module(set-arg-space{entry-func=main all-space=cpu})")

# Clone module for LLVM lowering
module_str = module.operation.get_asm(print_generic_op_form=True)
llvm_module = ir.Module.parse(module_str, context)

PassManager.parse("builtin.module(to-llvm)").run(llvm_module.operation)

# Generate LLVM bitcode and IR
byteir.translate_to_llvmbc(llvm_module, output_bc_path)
byteir.translate_to_llvmir(llvm_module, output_llir_path)
```

**Architecture Support:**
- x86_64
- aarch64 (specified via `cpu_arch` parameter)

**Sources:** [compiler/python/byteir/compile.py:405-489]()

### AIT and Triton Integration

For `cuda_with_ait` and `cuda_with_triton` targets, specialized Cat operations are compiled via external code generators:

**AITemplate Flow:**

```python
processor = IRProcessor(name, "./workspace", enable_tf32=enable_tf32, ...)
processor.module = module

processor.preprocess_pass()
processor.cat_opt_pass(anchor_only=False)

# Generate AIT .so libraries
module = processor.ait_opt_pass(output_file_dir)
```

The `ait_opt_pass()` method:
1. Identifies Cat operations marked with `__byteir_cat_fusion__` attribute
2. Checks cache for previously compiled libraries
3. Compiles new functions via AITemplate in parallel
4. Generates `byre.custom_call` operations with `ait_lib_path` attributes

**Triton Flow:**

Similar to AIT but generates PTX directly:

```python
processor.triton_opt_pass(output_file_dir)
```

Generates PTX files with grid/block size configuration for Triton-compiled kernels.

**Sources:** [compiler/python/byteir/compile.py:175-287](), [compiler/python/byteir/dialects/cat/ir_processor.py:106-163]()

---

## Translation APIs

ByteIR provides C API functions for translating MLIR to executable formats:

```cpp
// PTX translation
void byteir.translate_to_ptx(Module module, str output_prefix, str gpu_arch);

// LLVM translation
void byteir.translate_to_llvmbc(Module module, str output_path);
void byteir.translate_to_llvmir(Module module, str output_path);

// Byre serialization
void byteir.serialize_byre(Module module, str version, str output_path);
Module byteir.deserialize_byre(bytes data, Context context);
```

These functions are exposed through Python bindings generated from CAPI in [compiler/lib/CAPI/Dialects.cpp]().

**Sources:** [compiler/python/byteir/compile.py:154](), [compiler/python/byteir/compile.py:169](), [compiler/python/byteir/compile.py:471-473]()

---

## Pass Infrastructure

### Pass Registration

ByteIR passes are registered through multiple mechanisms:

**Tablegen-based Registration:**

Passes defined in [compiler/include/byteir/Dialect/mhlo/Passes.td]() are auto-generated:

```tablegen
def HloSimplify : Pass<"hlo-simplify", "func::FuncOp"> {
  let summary = "Graph simplify for hlo ops";
  let constructor = "mlir::createHloSimplifyPass()";
}
```

**Manual Registration:**

Additional passes not defined in tablegen are registered in [compiler/include/byteir/Dialect/mhlo/Passes.h:51-78]():

```cpp
inline void registerByteIRMhloPassesExt() {
  registerByteIRMhloPasses();  // Tablegen passes
  
  // Manual registrations
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createElementFusionPass();
  });
  
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createCatFusionPass();
  });
}
```

**byteir-opt Registration:**

The `byteir-opt` tool registers all passes in [compiler/tools/byteir-opt/byteir-opt.cpp:109-136]():

```cpp
mlir::registerAllPasses();
mlir::mhlo::registerAllMhloPasses();

registerByteIRConversionPasses();
registerByteIRTransformsPasses();
registerByteIRAcePasses();
registerByteIRByrePasses();
registerByteIRMhloPassesExt();
// ... more registrations
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Passes.h:51-78](), [compiler/tools/byteir-opt/byteir-opt.cpp:109-136](), [compiler/include/byteir/Dialect/mhlo/Passes.td:1-373]()

### PassManager Usage

The Python API uses MLIR's `PassManager` for pass execution:

```python
from byteir.passmanager import PassManager

# Parse pass pipeline string
pm = PassManager().parse("builtin.module(hlo-graph-opt{entry-func=main target=cuda})")
pm.run(module.operation)

# Nested passes
pm = PassManager.parse("builtin.module(func.func(convert-hlo-to-cat{valid-cat-ops=cat.gemm_rrr}))")
pm.run(module.operation)
```

Pass options are specified using curly braces `{option=value}`.

**Sources:** [compiler/python/byteir/compile.py:104-142]()

### Debug and Verbose Modes

The compiler supports verbose output for debugging:

```python
def _print_verbose(module: ir.Module, pipeline_msg: str):
    print(pipeline_msg)
    print(module.operation.get_asm(large_elements_limit=10))
    print()

if verbose:
    _print_verbose(module, "// IR Dump After Hlo Graph Opt:")
```

Additional debug types are defined in [compiler/python/byteir/compile.py:50-75]():

```python
class DebugType(Enum):
    NO_DEBUG = 0
    PRINT_AFTER_FAILURE = 1
    PRINT_AFTER_ONLY_CHANGE = 2
```

**Sources:** [compiler/python/byteir/compile.py:50-80]()

---

## Compilation Options

### CompileOptions Class

All compilation parameters are encapsulated in `CompileOptions`:

```python
class CompileOptions:
    def __init__(self,
                 target: str,                    # "cuda", "cpu", etc.
                 module: ir.Module,              # Input MLIR module
                 output_dir: str,
                 output_file_prefix: str,
                 output_type: OutputType = OutputType.MLIR,  # .mlir or .mlirbc
                 entry_func: str = "main",
                 gpu_arch: str = "local",        # "sm_70", "sm_80", etc.
                 cpu_arch: str = '',
                 byre_serial_version: str = "1.0.0",
                 verbose: bool = False,
                 name: str = "model",
                 enable_tf32: bool = False,
                 parallelism: int = 1,           # AIT compilation parallelism
                 disable_byteir_ait_cache: bool = False,
                 **kwargs):
```

**Sources:** [compiler/python/byteir/compile.py:17-48]()

### Output Types

```python
class OutputType(Enum):
    MLIR = "mlir"      # Text format
    MLIRBC = "mlirbc"  # Bytecode format
```

Bytecode format enables faster loading and version compatibility checking.

**Sources:** [compiler/python/byteir/compile.py:13-15]()

### Target-Specific Options

| Option | Targets | Description |
|--------|---------|-------------|
| `gpu_arch` | CUDA | GPU architecture: "local", "sm_70", "sm_75", "sm_80", "sm_86", "sm_90" |
| `cpu_arch` | CPU | CPU architecture: "x86_64", "aarch64" |
| `enable_tf32` | CUDA | Enable TensorFloat-32 for Ampere+ GPUs (requires sm_80+) |
| `parallelism` | AIT/Triton | Number of parallel compilation processes |
| `disable_byteir_ait_cache` | AIT/Triton | Disable compilation caching |

**Sources:** [compiler/python/byteir/compile.py:17-48]()

---

## Build System

### CMake Structure

ByteIR uses CMake with multiple subdirectories:

```
compiler/cmake/
├── CMakeLists.txt          # Main build configuration
├── MLIR.cmake              # MLIR/LLVM integration
└── mhlo.cmake              # MLIR-HLO integration

compiler/
├── lib/                    # C++ implementation
│   ├── Dialect/            # Dialect implementations
│   ├── Transforms/         # Pass implementations
│   ├── Conversion/         # Conversion passes
│   └── CAPI/               # C API bindings
├── python/                 # Python bindings
│   ├── CMakeLists.txt      # Python build config
│   └── byteir/             # Python package
└── tools/                  # Command-line tools
    └── byteir-opt/         # Optimization tool
```

**Key Build Targets:**

```cmake
# Dialect libraries
add_byteir_dialect_library(MLIRByreDialect ...)
add_byteir_dialect_library(MLIRCatDialect ...)

# Pass libraries
add_byteir_dialect_library(ByteIRMhloPasses ...)

# CAPI aggregation
add_mlir_python_common_capi_library(ByteIRCAPIAggregation ...)

# Python modules
add_mlir_python_modules(ByteIRPythonModules ...)
```

**Sources:** [compiler/cmake/CMakeLists.txt:1-166](), [compiler/python/CMakeLists.txt:1-122](), [compiler/lib/Dialect/mhlo/CMakeLists.txt:1-143]()

### Python Bindings

Python bindings are generated via MLIR's Python binding infrastructure:

```cmake
declare_mlir_python_extension(ByteIRPythonExtensions.Main
  MODULE_NAME _byteir
  SOURCES ByteIRModules.cpp
  EMBED_CAPI_LINK_LIBS ByteIRCAPI
)

add_mlir_python_common_capi_library(ByteIRCAPIAggregation
  DECLARED_SOURCES
    MLIRPythonSources
    MLIRHLOPythonSources
    StablehloPythonSources
    ByteIRPythonSources
    ByteIRPythonExtensions
)
```

The CAPI aggregation library links all C API libraries into a single shared object for Python.

**Dialect Registration Hook:**

Python dialect initialization occurs via `_site_initialize_0.py`:

```python
def context_init_hook(context):
    register_stablehlo_dialect(context)
    register_mhlo_dialect(context)
    register_cat_dialect(context)
    register_ace_dialect(context)
    register_ccl_dialect(context)
    register_byre_dialect(context)
    register_byre_serial_dialect(context)
    register_dialect_extensions(context)
    register_translation_dialects(context)
    
    context.allow_unregistered_dialects = True
```

**Sources:** [compiler/python/CMakeLists.txt:1-122](), [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17]()

### Building and Installation

**Building:**
```bash
cmake -B./compiler/build \
      -H./compiler/cmake \
      -DLLVM_INSTALL_PATH=/path/to/llvm \
      -DBYTEIR_ENABLE_BINDINGS_PYTHON=ON

cmake --build ./compiler/build --target check-byteir
```

**Python Wheel Packaging:**
```bash
cmake --build ./compiler/build --target byteir-python-pack
# Output: compiler/build/python/dist/byteir-*.whl
```

**Sources:** [compiler/README.md:39-100](), [compiler/python/setup.py:1-86]()

---

## Testing Infrastructure

### Test Organization

ByteIR tests are organized by dialect and pass:

```
compiler/test/
├── Dialect/
│   ├── Mhlo/transforms/
│   │   ├── elementFusion.mlir
│   │   ├── aggressiveFusion.mlir
│   │   └── ...
│   └── ...
├── Pipelines/
│   ├── LinalgTensorOpt/
│   │   └── elementwiseCodegen.mlir
│   └── ...
└── E2E/
    ├── CUDA/
    └── Host/
```

**Sources:** [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir:1-205]()

### FileCheck Tests

Tests use LLVM's `FileCheck` utility to verify transformations:

```mlir
// RUN: byteir-opt %s -fuse-element | FileCheck %s

func.func @mhlo_element(%arg0 : tensor<4xf32>) -> tensor<4xf32> {
  %0 = mhlo.add %arg0, %arg0 : tensor<4xf32>
  return %0 : tensor<4xf32>
}

// CHECK-LABEL: func.func @mhlo_element
// CHECK-NEXT:  mhlo.fusion
// CHECK-NEXT:    mhlo.add
// CHECK-NEXT:    mhlo.return
// CHECK: {__byteir_elementwise_fusion__}
```

**Sources:** [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir:1-40]()

### Numerical Tests

End-to-end numerical correctness tests are in `tests/numerical_test/`:

```python
def compile_and_run_mlir(mhlo_file, target, workdir, verbose, mode="numerical"):
    # Generate random inputs
    data_generator = MLIRDataGenerator(mhlo_file, target)
    np_inputs = data_generator.generate_np_inputs()
    
    # Run golden interpreter
    from mhlo_tools.ir_executor import Interpreter
    interp = Interpreter.load_from_file(mhlo_file, is_stablehlo=True)
    golden_outputs = interp.call_function(entry_func_name, np_inputs)
    
    # Compile with ByteIR
    byteir.compile(mhlo_file, output_mlir_file_name, target=target, ...)
    
    # Execute with BRT
    brt_backend = BRTBackend(output_mlir_file_name, device)
    brt_backend.run_with_outputs(torch_inputs, torch_outputs)
    
    # Compare results
    torch.testing.assert_close(golden_outputs, torch_outputs)
```

**Sources:** [tests/numerical_test/execute.py:104-195](), [tests/numerical_test/main.py:1-155]()

---

## Summary

ByteIR's compiler architecture implements a sophisticated multi-stage compilation system with the following key characteristics:

1. **Progressive Lowering:** IR is transformed through multiple dialects (MHLO → Cat → Linalg → MemRef → Byre) with increasing concreteness

2. **Modular Fusion System:** Generic fusion framework enables multiple fusion strategies (elementwise, matmul epilogue, reduction, aggressive) via pattern-based clustering

3. **Multi-Backend Support:** Unified compilation to CUDA (PTX), CPU (LLVM), with optional specialized backends (AIT, Triton) for fused operations

4. **Versioned Serialization:** Byre dialect provides stable runtime IR with version compatibility

5. **Extensive Pass Infrastructure:** TableGen-generated and hand-written passes organized into composable pipelines

6. **Python-First API:** Primary interface through Python bindings with CAPI underneath

The compilation flow from high-level MHLO to executable Byre modules is orchestrated by the `compile()` function, which dispatches to target-specific backends that apply appropriate pass pipelines and code generation strategies.

**Sources:** [compiler/python/byteir/compile.py:1-596](), [compiler/README.md:1-138]()

---

