<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Fusion Passes · fetched 2026-11-17 -->

# Fusion Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/Passes.h](compiler/include/byteir/Dialect/mhlo/Passes.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.td](compiler/include/byteir/Dialect/mhlo/Passes.td)
- [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h](compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h](compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h](compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h)
- [compiler/lib/Dialect/mhlo/CMakeLists.txt](compiler/lib/Dialect/mhlo/CMakeLists.txt)
- [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp](compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp)
- [compiler/lib/Pipelines/HloGraphOpt.cpp](compiler/lib/Pipelines/HloGraphOpt.cpp)
- [compiler/scripts/gen_testcases_and_check_diff.sh](compiler/scripts/gen_testcases_and_check_diff.sh)
- [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir](compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir)
- [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir](compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir)
- [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir](compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir](tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir)

</details>



Fusion passes identify and group MHLO operations into `mhlo.fusion` regions to reduce memory traffic, enable kernel-level optimization, and improve execution performance. These passes operate on the MHLO dialect during the high-level optimization phase before lowering to specialized dialects or backend code.

For information about the overall compilation pipeline structure, see [4.1 Compilation Pipeline](#4.1). For details on how fused operations are converted to specialized Cat dialect operations, see [4.3.3 HloToCat Conversion](#4.3.3).

## Overview

ByteIR implements multiple fusion strategies through a generic fusion framework. Each fusion pass targets specific operation patterns and applies domain-specific fusion rules. All fusion passes produce `mhlo.fusion` operations marked with fusion-specific attributes that guide later compilation stages.

The fusion framework operates through pattern matching and producer-consumer analysis, traversing the computation graph to identify fusible operation clusters based on configurable predicates.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:1-672](), [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:1-113]()

## Generic Fusion Framework

ByteIR implements a template-based generic fusion system that enables different fusion strategies to share common infrastructure while defining strategy-specific fusion rules.

### Core Components

```mermaid
graph TB
    GenericFuserConfig["GenericFuserConfig<br/>Fusion Strategy Definition"]
    ProducerFusionPlanner["ProducerFusionPlanner<br/>Graph Traversal & Analysis"]
    MhloFusionPattern["MhloFusionPattern<br/>Set of Operations"]
    applyMhloFusionPattern["applyMhloFusionPattern()<br/>Create mhlo.fusion"]
    
    GenericFuserConfig --> ProducerFusionPlanner
    ProducerFusionPlanner --> MhloFusionPattern
    MhloFusionPattern --> applyMhloFusionPattern
    
    Predicates["Predicates:<br/>- isFusibleCandidate<br/>- isFusibleStart<br/>- isFusibleTrigger<br/>- isFusibleWith<br/>- isValidSingleOp<br/>- isValidFusionPattern"]
    
    Predicates --> GenericFuserConfig
```

**`GenericFuserConfig` Structure**

The configuration structure defines fusion behavior through six function predicates:

| Predicate | Purpose |
|-----------|---------|
| `fuse_candidate` | Determines if an operation can participate in fusion |
| `fuse_start` | Identifies operations that can initiate fusion patterns |
| `fuse_trigger` | Determines if an operation triggers fusion of its producers |
| `fuse_with` | Checks if a target operation can fuse with a start operation |
| `valid_single_op` | Validates if a single operation should be wrapped in fusion |
| `valid_fusion_pattern` | Validates complete fusion patterns before application |

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:37-45](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:37-91]()

### Fusion Algorithm

The `GenericFusionPass` template implements the fusion algorithm:

```mermaid
graph TB
    Start["Start: func::FuncOp"]
    Replicate["deepReplicateAncestorOps()<br/>Replicate foldable operations"]
    CreatePlanner["ProducerFusionPlanner<br/>Initialize with config predicates"]
    RunPlanner["planner.run()<br/>Traverse graph & build fusion plan"]
    GetPlan["planner.getFusionPlan()<br/>Get MhloFusionPlan"]
    
    Iterate["Iterate patterns in reverse"]
    ValidatePattern{"valid_fusion_pattern()?"}
    CheckSize{"pattern.size() > 1?"}
    ApplyMulti["applyMhloFusionPattern()<br/>Create mhlo.fusion with attribute"]
    CheckSingle{"clusterSingleOp &&<br/>valid_single_op()?"}
    ApplySingle["applyMhloFusionPattern()<br/>Wrap single op in fusion"]
    Skip["Skip pattern"]
    
    Start --> Replicate
    Replicate --> CreatePlanner
    CreatePlanner --> RunPlanner
    RunPlanner --> GetPlan
    GetPlan --> Iterate
    Iterate --> ValidatePattern
    ValidatePattern -->|Yes| CheckSize
    ValidatePattern -->|No| Skip
    CheckSize -->|Yes| ApplyMulti
    CheckSize -->|No| CheckSingle
    CheckSingle -->|Yes| ApplySingle
    CheckSingle -->|No| Skip
    Skip --> Iterate
    ApplyMulti --> Iterate
    ApplySingle --> Iterate
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:91-130]()

## Elementwise Fusion

The elementwise fusion pass (`ElementwiseFusionPass`) groups elementwise operations, broadcasts, reshapes, and splat constants into fused kernels.

### Configuration

**Fusible Candidates:** MHLO elementwise operations, splat constants, `mhlo.broadcast_in_dim`, `mhlo.reshape`, and custom RNG operations.

**Fusion Rules:**
- All elementwise operations can start fusion patterns
- Elementwise operations and reshapes trigger fusion of their producers
- Broadcasts trigger fusion only when their operands are scalar or have single use
- Splat constants fuse into all patterns
- Single elementwise operations, broadcasts, and IOTAs are valid for standalone fusion

**Pass Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `cluster-single-op` | false | Wrap single operations in `mhlo.fusion` |
| `disable-elementwise-fusion` | false | Only outline single ops, disable pattern fusion |

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:80-148](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:445-484]()

### Example Transformations

Input MLIR:
```mlir
%0 = "mhlo.add"(%arg0, %arg1) : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
%1 = "mhlo.abs"(%0) : (tensor<4xf32>) -> tensor<4xf32>
%2 = "mhlo.add"(%arg0, %arg2) : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
%3 = "mhlo.add"(%1, %2) : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
```

Output after fusion:
```mlir
%result = mhlo.fusion {
  %0 = mhlo.add %arg0, %arg1 : tensor<4xf32>
  %1 = mhlo.abs %0 : tensor<4xf32>
  %2 = mhlo.add %arg0, %arg2 : tensor<4xf32>
  %3 = mhlo.add %1, %2 : tensor<4xf32>
  mhlo.return %3 : tensor<4xf32>
} {__byteir_elementwise_fusion__}
```

**Sources:** [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir:5-20]()

### Broadcast Fusion Behavior

The pass handles broadcasts specially to avoid inefficient fusion:
- Scalar broadcasts fuse when their operand is a scalar elementwise operation with single use
- Non-scalar broadcasts are treated as triggers but may not fuse their operands based on usage patterns

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:99-114]()

## Concat-Slice Fusion

The `ConcatSliceFusionPass` fuses concatenation operations with upstream reshape and slice operations, enabling efficient memory layout transformations.

### Configuration

**Fusible Candidates:** `mhlo.concatenate`, `mhlo.reshape`, `mhlo.slice`

**Fusion Rules:**
- All candidates can start and trigger fusion
- Only `mhlo.slice` and `mhlo.reshape` can fuse with start operations
- Concatenate operations must be present in valid patterns
- All concatenate inputs must trace through reshape/slice operations within the pattern

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:150-217](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:486-511]()

### Pattern Validation

```mermaid
graph TB
    Pattern["MhloFusionPattern"]
    CheckConcat{"Contains<br/>mhlo.concatenate?"}
    IterateOps["Iterate operations"]
    CheckOp{"Is concatenate?"}
    TraceOperands["Trace operands backward"]
    ValidateChain{"All operands from<br/>reshape/slice in pattern?"}
    Accept["Valid Pattern"]
    Reject["Invalid Pattern"]
    
    Pattern --> CheckConcat
    CheckConcat -->|No| Reject
    CheckConcat -->|Yes| IterateOps
    IterateOps --> CheckOp
    CheckOp -->|No| IterateOps
    CheckOp -->|Yes| TraceOperands
    TraceOperands --> ValidateChain
    ValidateChain -->|Yes| IterateOps
    ValidateChain -->|No| Reject
    IterateOps -->|Complete| Accept
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:175-207]()

## Matmul Epilogue Fusion

The `MatmulEpilogueFusionPass` fuses `mhlo.dot` operations with elementwise epilogue operations (bias addition, activation functions) to create fused GEMM kernels.

### Configuration

**Fusible Candidates:** `mhlo.dot`, elementwise operations, constants, broadcasts, reshapes

**Fusion Rules:**
- Only `mhlo.dot` operations can start patterns
- All operations except `mhlo.dot` trigger fusion
- All candidates can fuse with dot operations
- Single operations are never valid (at least dot + epilogue required)
- All patterns are valid once formed

**Command-Line:** `--fuse-matmul-epilogue`

**Fusion Attribute:** `__byteir_matmul_epilogue_fusion__`

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:224-256](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:513-540]()

### Typical Pattern

```
mhlo.dot → [broadcast] → mhlo.add → mhlo.relu → ...
```

This pattern enables backend code generators to produce fused GEMM operations with bias and activation fusion, common in neural network inference.

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:45-46]()

## Reduction Fusion

The `ReductionFusionPass` fuses `mhlo.reduce` operations with their elementwise producers to reduce memory traffic in reduction kernels.

### Configuration

**Fusible Candidates:** Elementwise operations, splat constants, broadcasts, reshapes, `mhlo.reduce`

**Fusion Rules:**
- All candidates can start patterns
- Elementwise operations, reshapes, broadcasts (with restrictions), and reduces trigger fusion
- Only elementwise operations, constants, broadcasts, and reshapes can fuse as producers (must have single use)
- Only `mhlo.reduce` is valid as a single operation
- Patterns must contain a reduction with non-trivial reduced dimensions

**Command-Line:** `--fuse-reduction`

**Fusion Attribute:** `__byteir_reduction_fusion__`

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:263-333](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:542-566]()

### Pattern Validation

The pass validates that reduction patterns actually reduce data:

```mermaid
graph LR
    GetOutputs["getOutputsOfCluster()<br/>Extract pattern outputs"]
    CheckSingle{"Single output?"}
    IsReduce{"Is mhlo.reduce?"}
    CheckDims["Check dimensions attribute"]
    ValidateDim{"Any reduced dim != 1?"}
    Accept["Valid"]
    Reject["Invalid"]
    
    GetOutputs --> CheckSingle
    CheckSingle -->|Yes| IsReduce
    CheckSingle -->|No| Reject
    IsReduce -->|Yes| CheckDims
    IsReduce -->|No| Reject
    CheckDims --> ValidateDim
    ValidateDim -->|Yes| Accept
    ValidateDim -->|No| Reject
```

This prevents fusion of trivial reductions where all reduced dimensions have size 1.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:308-327]()

## Aggressive Fusion

The `HloAggressiveFusionPass` implements an aggressive fusion strategy that groups arbitrary MHLO operations together. This pass is typically used for exploration or as a fallback strategy.

### Configuration

**Fusible Candidates:** All MHLO operations except non-RNG/non-Repeat custom calls

**Fusion Rules:**
- All candidates can start, trigger, and fuse together
- All single operations are valid
- Patterns containing only alias-like operations (reshape, continuous slice) are invalid

**Pass Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `disable-fusion` | false | Only outline single operations, no pattern fusion |

**Command-Line:** `--hlo-aggressive-fusion`

**Fusion Attribute:** `__byteir_hlo_aggressive_fusion__`

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:341-390](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:568-611]()

### Usage Modes

**Aggressive Mode (default):** Groups operations aggressively into large fusion patterns, potentially spanning multiple operation types.

**No-Fusion Mode (`disable-fusion=true`):** Wraps each operation in individual `mhlo.fusion` operations without grouping, useful for uniform kernel outlining.

**Sources:** [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir:1-63]()

## Cat Fusion

The `CatFusionPass` identifies and wraps Cat dialect operations into fusion groups. This pass typically runs after Cat dialect operations have been generated.

### Configuration

**Fusible Candidates:** 
- Operations implementing `cat::CatOpInterface`
- `mhlo.transpose` operations with specific permutations

**Fusion Rules:**
- All candidates can start patterns
- No operations trigger fusion of producers
- No multi-operation patterns are formed (single-op fusion only)
- All single operations are valid

**Command-Line:** `--cat-fusion`

**Fusion Attribute:** `__byteir_cat_fusion__`

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:397-437](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:613-641]()

### Transpose Handling

The pass identifies transpose operations with unsupported permutations for offloading:
- `{0, 2, 3, 1}` (NCHW → NHWC)
- `{0, 3, 1, 2}` (NHWC → NCHW)

Transposes with other permutations are marked for offloading to specialized backends like AIT.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:399-418]()

## Fusion Attributes and Integration

Each fusion pass attaches a unique attribute to created `mhlo.fusion` operations, enabling later passes to recognize fusion types:

| Fusion Pass | Attribute Name |
|-------------|----------------|
| Elementwise | `__byteir_elementwise_fusion__` |
| Matmul Epilogue | `__byteir_matmul_epilogue_fusion__` |
| Reduction | `__byteir_reduction_fusion__` |
| Aggressive | `__byteir_hlo_aggressive_fusion__` |
| Cat | `__byteir_cat_fusion__` |
| Concat-Slice | `__byteir_elementwise_fusion__` |

These attributes guide:
- Backend selection (CUDA, CPU, AIT)
- Code generation strategies
- Further optimization passes
- Performance analysis and profiling

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:33-59]()

## Pass Registration and Creation

Fusion passes are registered and created through factory functions:

```cpp
// Creation functions in HloFuser.h
std::unique_ptr<OperationPass<func::FuncOp>> 
createElementFusionPass(bool clusterSingleElemwiseOp = false,
                        bool disableElementwiseFuse = false);

std::unique_ptr<OperationPass<func::FuncOp>> 
createMatmulEpilogueFusionPass();

std::unique_ptr<OperationPass<func::FuncOp>> 
createReductionFusionPass();

std::unique_ptr<OperationPass<func::FuncOp>>
createHloAggressiveFusionPass(bool disableFusion = false);

std::unique_ptr<OperationPass<func::FuncOp>> 
createCatFusionPass();

std::unique_ptr<OperationPass<func::FuncOp>> 
createConcatSliceFusionPass();
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:81-109](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:644-672]()

## Pipeline Integration

Fusion passes execute during the `hlo-fusion-opt` phase of the compilation pipeline, typically after graph-level canonicalization and before lowering to Linalg or specialized dialects:

```
hlo-graph-opt → hlo-fusion-opt → linalg-tensor-opt → bufferize → ...
```

The fusion order and selection depend on the target backend and optimization goals configured in the pipeline.

**Sources:** [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73](), [compiler/include/byteir/Dialect/mhlo/Passes.td:56-71]()

---

