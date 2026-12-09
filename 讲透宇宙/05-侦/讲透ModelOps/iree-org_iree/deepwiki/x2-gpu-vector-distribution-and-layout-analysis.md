<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · extra page GPU Vector Distribution and Layout Analysis · fetched 2026-11-28 -->

# GPU Vector Distribution and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPatterns.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPatterns.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPromoteMatmulOperands.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPromoteMatmulOperands.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorAlloc.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorAlloc.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_mask.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_mask.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_multi_reduce.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_multi_reduce.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_step.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_step.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_promote_matmul_operands.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_promote_matmul_operands.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_alloc.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_alloc.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir)
- [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp](compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/vector_layout_analysis.mlir](compiler/src/iree/compiler/Codegen/Common/test/vector_layout_analysis.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/PromotionImpls.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/PromotionImpls.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_im2col_dma_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_im2col_dma_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir)
- [tests/e2e/rocm_specific/im2col_dma_conv.mlir](tests/e2e/rocm_specific/im2col_dma_conv.mlir)

</details>



This page documents the vector layout annotation and distribution pipeline used by IREE's LLVMGPU backend to lower vector operations from a SIMD (Single Instruction, Multiple Data) representation to a SIMT (Single Instruction, Multiple Threads) representation. It explains the core `NestedLayoutAttr` structure, the `VectorLayoutAnalysis` two-phase propagation algorithm, the main vector distribution patterns (`DistributeTransferRead`, `DistributeTransferWrite`, `DistributeBroadcast`, `DistributeMultiReduction`), and the LLVMGPU-specific passes (`LLVMGPUConfigureTensorLayouts` and `LLVMGPUVectorDistribute`) that orchestrate this lowering.

For related concepts, see:

- GPU kernel scheduling heuristics producing tiling parameters: [3.1.1]()
- MMA intrinsic attributes affecting layout selection: [3.3]()
- VectorExt dialect operations used here: [3.5]().

---

## NestedLayoutAttr Structure

`NestedLayoutAttr` is the primary attribute defining the vector layout for GPU vector distribution. It models how each vector dimension is tiled across a five-level GPU thread hierarchy.

The attribute is detailed in [VectorExtAttrs.td:16-200]() and implemented extensively in [VectorExtAttrs.cpp:30-159]().

### Hierarchy Levels and Meaning

For a vector of rank `R`, each dimension is partitioned into:

| Level     | Attribute Field   | Description                                                    |
|-----------|-------------------|----------------------------------------------------------------|
| Subgroup  | `subgroup_tile`   | Number of subgroups dividing this dimension                    |
| Batch     | `batch_tile`      | Batch unrolling count within each subgroup                     |
| Outer     | `outer_tile`      | Outer unrolling count per thread                               |
| Thread    | `thread_tile`     | Number of threads partitioning this dimension within subgroup  |
| Element   | `element_tile`    | Contiguous elements per thread (innermost tile)               |

Additionally, distribution strides control dimension mapping:

| Stride Field      | Meaning                                                                                   |
|-------------------|-------------------------------------------------------------------------------------------|
| `subgroup_strides`| Virtual subgroup ID calculation steps, `(subgroup_id / stride[i]) % tile[i]` (0 disables) |
| `thread_strides`  | Virtual thread ID calculation steps, `(thread_id / stride[i]) % tile[i]` (0 disables)     |

Strides of zero indicate replication over that dimension, i.e., no distribution along that axis.

### Distributed Shape

The *distributed shape* represents the per-thread vector fragment containing the tiled elements after distribution. This shape concatenates every layout level for each dimension:

```
[subgroup_tile[0..R-1], batch_tile[0..R-1], outer_tile[0..R-1], thread_tile[0..R-1], element_tile[0..R-1]]
```

This shape corresponds to the SIMD vector fragment a single GPU thread owns.

### Example Layout

```mlir
#layout_col_major = #iree_vector_ext.nested_layout<
  subgroup_tile = [1, 1],
  batch_tile    = [1, 2],
  outer_tile    = [1, 1],
  thread_tile   = [4, 8],
  element_tile  = [4, 1],
  subgroup_strides = [1, 1],
  thread_strides   = [8, 1]
>
```

For a `vector<16x16xf16>`, this layout describes a per-thread fragment of `vector<4x1xf16>`, distributed with batches and thread partitions as specified.

**NestedLayoutAttr tiling hierarchy:**

```mermaid
graph TD
  V["vector<M x N>"]
  V --> SG["subgroup_tile[M, N]\n(subgroup partitioning)"]
  SG --> B["batch_tile[M, N]\n(unrolled per subgroup)"]
  B --> O["outer_tile[M, N]\n(unrolled per thread)"]
  O --> T["thread_tile[M, N]\n(thread partitioning within subgroup)"]
  T --> E["element_tile[M, N]\n(contiguous elements per thread)"]
```

Sources: [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td:16-200](), [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp:30-159]()

---

## VectorLayoutAnalysis Two-Phase Propagation

The `VectorLayoutAnalysis` pass performs a two-phase approach to infer and assign vector layouts on MLIR values.

The entry point is `propagateVectorLayoutInfo` in [VectorLayoutAnalysis.cpp:503-520](), which drives the analysis integrated into the IR traversal.

### Phase 1: Forward Propagation with Multi-Candidate Tracking

- Seeds layouts from `ToLayoutOp` anchors in the IR (`LayoutAnalysis::seed`) [VectorLayoutAnalysis.cpp:138-143]()
- Propagates through users of values, tracking up to `kMaxCandidatesPerValue=4` possible layout candidates per value [VectorLayoutAnalysis.cpp:35,110-126]()
- Propagation adapts to operation semantics:
  - `scf::ForOp` and `scf::YieldOp` propagate layouts to loop arguments and results [VectorLayoutAnalysis.cpp:175-190]()
  - Elementwise ops propagate the layout forward to all results
  - `vector::MultiDimReductionOp` projects layouts using reduction masks
  - `vector::TransposeOp` permutes layouts per the transpose indices
  - `vector::ContractionOp` combines layouts from LHS and RHS inputs
  - `vector::ShapeCastOp` reshapes layout accordingly
- The aim is to find all reasonable layouts that could apply to each value without mutating the IR.

### Resolve

After forward propagation, each value's layout candidates are resolved by picking the first candidate ("first-wins") [VectorLayoutAnalysis.cpp:337-347](), preparing for applying a concrete layout.

### Phase 2: Backward Fixup with IR Mutation

- Operates in reverse program order, assigning missing operand layouts and inserting conversion ops or cloning "cheap" vector ops as needed [VectorLayoutAnalysis.cpp:365-416]()
- Computes operand layouts from resolved result and operand layouts:
  - `TransferReadOp`, `TransferWriteOp` get mask layouts derived from vector layouts
  - Elementwise ops operands share the layout of their first result
  - Broadcast operands get projected layouts
  - `scf::ForOp` walks recursively to fix yield and init args layouts
- When layout conflicts occur, cheap ops (e.g. `vector::StepOp`, `vector::CreateMaskOp`) are cloned at the use site; others have `ToLayoutOp` conversions inserted.

**VectorLayoutAnalysis phase flow:**

```mermaid
flowchart LR
  A["ToLayoutOp anchors\n(IR walk)"]
  B["LayoutAnalysis::seed"]
  C["LayoutAnalysis::runForward\n(propagateOneForward per value)"]
  D["LayoutAnalysis::resolve\n(first candidate wins)"]
  E["LayoutAnalysis::fixupRegion\n(reverse walk, IR mutation)"]
  F["layouts MapVector\n(output)"]

  A --> B --> C --> D --> E --> F
```

Sources: [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp:1-546]()

---

## Distribution Infrastructure

### VectorLayoutInterface and NestedLayoutAttr

`VectorLayoutInterface` ([VectorExtInterfaces.td:12-80]()) is an MLIR attribute interface implemented by `NestedLayoutAttr`. It provides methods like:

| Method           | Description                                      |
|------------------|------------------------------------------------|
| `isValidLayout`  | Validates layout against a shaped type          |
| `permute`       | Returns layout permuted by given indices         |
| `project`       | Projects layout by dropping selected dims        |
| `apply`         | Applies an affine map on the layout              |
| `reshape`       | Produces layout with a new shape                  |
| `getDistributedShape` | Returns the per-thread fragment shape         |

### DistributionSignature and Pattern Base Class

- `DistributionSignature` is a map `DenseMap<TypedValue<VectorType>, VectorLayoutInterface>` associating vector SSA values with layouts [GPUVectorDistribution.h:26-27]().
- `DistributionPattern` serves as the base distribution rewrite pattern class [GPUVectorDistribution.h:29-62](), providing utility methods:
  - `getDistributed`: Converts SIMD representation to distributed SIMT form, peeking through `ToSIMDOp` or inserting `ToSIMTOp`.
  - `replaceOpWithDistributedValues`: Replaces op with SIMT result wrapped with `ToSIMDOp`.
  - `getOpSignature`: Retrieves the stored `DistributionSignature` on an op.

There are two primary pattern templates:

| Pattern Type               | Description                                      |
|----------------------------|------------------------------------------------|
| `OpDistributionPattern<Op>` | Distributes a specific op type                   |
| `OpTraitDistributionPattern<Trait>` | Distributes all ops supporting a trait (e.g., Elementwise) |

**Class diagram for distribution infrastructure:**

```mermaid
classDiagram
  class VectorLayoutInterface {
    <<AttrInterface>>
    +isValidLayout(shape, loc)
    +permute(permutation)
    +project(droppedDims)
    +apply(map)
    +reshape(newShape)
    +getDistributedShape()
  }
  class NestedLayoutAttr {
    +subgroup_tile[]
    +batch_tile[]
    +outer_tile[]
    +thread_tile[]
    +element_tile[]
    +subgroup_strides[]
    +thread_strides[]
  }
  class DistributionPattern {
    +getDistributed(rewriter, value, layout)
    +replaceOpWithDistributedValues(rewriter, op, values)
    +getOpSignature(op)
  }
  class OpDistributionPattern~SourceOp~ {
    +matchAndRewrite(op, signature, rewriter)*
  }
  class DistributionSignature {
    <<DenseMap>>
    VectorValue -> VectorLayoutInterface
  }

  VectorLayoutInterface <|.. NestedLayoutAttr
  DistributionPattern <|-- OpDistributionPattern
  OpDistributionPattern --> DistributionSignature
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h:1-32](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:1-192](), [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td:12-80]()

---

## Distribution Patterns

### Generic Vector Distribution Patterns

Populated within the LLVMGPU backend via `populateGPUDistributionPatterns` defined in [LLVMGPUVectorDistribute.cpp:35]().

Common patterns include:

| Pattern Name       | Target Op           | Behavior                                                                                 | Source Lines        |
|--------------------|---------------------|------------------------------------------------------------------------------------------|---------------------|
| `DistributeConstants` | `arith::ConstantOp` | Distributes splat constants to the per-thread fragment shape                            | [GPUDistributionPatterns.cpp:27-57]() |
| `DistributePoison` | `ub::PoisonOp`       | Creates distributed poison operations matching fragment shape                           | [GPUDistributionPatterns.cpp:59-82]() |
| `DistributeElementwise` | Ops with elementwise trait | Distributes operands and replaces op with distributed variant                          | [GPUDistributionPatterns.cpp:84-127]() |
| `DistributeScfFor` | `scf::ForOp`         | Distributes loop init args and body, wrapping block args with `ToSIMDOp`                | [GPUDistributionPatterns.cpp:160-205]() |

### Nested Layout Distribution Patterns

Populated via `populateNestedLayoutDistributionPatterns` [LLVMGPUVectorDistribute.cpp:36-37](), these patterns require `NestedLayoutAttr` and target memory accesses and reductions.

Significant nested layout patterns:

#### DistributeTransferRead

- Computes thread indices from linearized thread ID by invoking `vectorLayout.computeThreadIds`.
- Iterates over `(batch, outer)` tiles (`StaticTileOffsetRange`), producing each memory tile's offset.
- For each tile, linearizes offsets with `affine::AffineLinearizeIndexOp`.
- Performs `vector::TransferReadOp` with `element_tile` shape and inserts into distributed accumulator with `vector::InsertStridedSliceOp`.

#### DistributeTransferWrite

- If layout strides indicate potential write duplication (stride 0), computes a mask for unique thread writing.
- Wraps writes in an `scf::IfOp` based on thread ID checks preventing duplicates.
- Otherwise, emits distributed writes like transfer reads, iterating over tiles.

#### DistributeMultiReduction

- First performs thread-local reduction on distributed dimensions using `vector::MultiDimReductionOp`.
- Uses `gpu::SubgroupReduceOp` for cross-thread reduction based on cluster info.
- Lastly reduces with accumulator operand.

**Distribution of transfer read with nested layout:**

```mermaid
flowchart TD
  TR["vector.transfer_read\n(SIMD, full shape)"]
  TS["NestedLayoutAttr\n(vectorLayout)"]
  WI["vectorLayout.computeThreadIds\n-> warpIndices, threadIndices"]
  LOOP["StaticTileOffsetRange\n(batch x outer tiles)"]
  IDX["getDistributedTransferOffsetsFromNestedLayout\n-> AffineLinearizeIndexOp"]
  INNER["vector.transfer_read\n(element_tile shape)"]
  INS["vector.insert_strided_slice\ninto distributed accumulator"]
  OUT["distributed vector\n(distShape)"]

  TR --> TS
  TS --> WI
  WI --> LOOP
  LOOP --> IDX
  IDX --> INNER
  INNER --> INS
  INS --> OUT
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp:1-150](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp:1-250]()

---

## LLVMGPUConfigureTensorLayouts Pass

**File:** [LLVMGPUConfigureTensorLayouts.cpp]()

**Pass:** `LLVMGPUConfigureTensorLayoutsPass` (CLI: `iree-llvmgpu-configure-tensor-layouts`)

This pass analyzes `linalg.generic` contraction and `iree_linalg_ext.scan` ops to insert `ToLayoutOp` anchors wrapping their operands and results, introducing initial layout annotations.

### Layout Computation for Contraction Ops

Implemented primarily in `getContractionLayout` ([LLVMGPUConfigureTensorLayouts.cpp:169-246]()):

- Reads `LoweringConfigAttr` and extracts `MmaInterfaceAttr` describing the MMA intrinsic (e.g., `MFMA_F32_32x32x8_F16`).
- Calls `distributeTilingSizes` to compute subgroup counts and strides from the `subgroup_basis` present in lowering config ([LLVMGPUConfigureTensorLayouts.cpp:125-156]()).
- Calculates batch counts from iteration space not covered by subgroup tiling.
- Uses `NestedLayoutAttr::apply` with the operand's indexing map to project layout onto operand coordinate space.

### Anchor Insertion

Wraps operands and results with `ToLayoutOp` to seed layout propagation for the next pass.

### Example

For a matrix multiplication op:

```mlir
// #nested_acc layout example used as an accumulator layout anchor
#nested_acc = #iree_vector_ext.nested_layout<
  subgroup_tile = [1, 1], batch_tile = [3, 2],
  outer_tile = [4, 1], thread_tile = [2, 32],
  element_tile = [4, 1],
  subgroup_strides = [0, 0], thread_strides = [32, 1]>
```

**Data flow diagram for layout configuration:**

```mermaid
flowchart LR
  LC["LoweringConfigAttr\n(mma_kind, subgroup_basis)"]
  MMA["MmaInterfaceAttr\n(MNK shape)"]
  DTS["distributeTilingSizes\n-> subgroupCounts, subgroupStrides"]
  NLA["NestedLayoutAttr\nper operand (LHS/RHS/ACC)"]
  ANCHOR["ToLayoutOp anchors\n(inserted into IR)"]

  LC --> MMA
  LC --> DTS
  MMA --> NLA
  DTS --> NLA
  NLA --> ANCHOR
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp:1-500](), [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir:1-100]()

---

## LLVMGPUVectorDistribute Pass

**File:** [LLVMGPUVectorDistribute.cpp]()

**Pass:** `LLVMGPUVectorDistributePass` (CLI: `iree-llvmgpu-vector-distribute`)

This pass takes IR annotated by `ToLayoutOp` anchors (from the prior pass) and lowers all vector operations from full SIMD vectors into distributed SIMT forms adhering to the layout.

### Pipeline Steps

1. **Pre-distribution normalizations**: Applies canonicalization patterns simplifying vector operations before distribution [LLVMGPUVectorDistribute.cpp:58-62]().

2. **Thread ID Linearization**: Queries or extracts the GPU workgroup size and constructs a linearized thread identifier:

```cpp
linearThreadId = affine.linearize_index([threadId.z, threadId.y, threadId.x],
                                       workgroupSize) // disjoint = true
```

3. **Options Construction**: Instantiates `ContractionVectorLayoutOptions` which populates the GPU and nested layout distribution patterns [LLVMGPUVectorDistribute.cpp:31-38]():

```cpp
ContractionVectorLayoutOptions options(rootOp, linearThreadIdVal, subgroupSize, workgroupSize);
```

4. **Distribution Invocation**: Calls `distributeVectorOps` with the gathered patterns and options to apply distribution throughout the function [LLVMGPUVectorDistribute.cpp:129-132]().

The distribution phase includes:

- Running `propagateVectorLayoutInfo` to determine layouts per SSA value.
- Annotating each op with a distribution signature.
- Applying vector distribution rewrite patterns greedily, replacing vector ops with their distributed SIMT variants.

### Pass pipeline diagram:

```mermaid
flowchart TD
  IR["IR with ToLayoutOp anchors\n(from LLVMGPUConfigureTensorLayouts)"]
  PRENORM["preVectorDistributionNormalizations\n(Canonicalization)"]
  LINID["affine.linearize_index\n-> linearThreadIdVal"]
  OPTS["ContractionVectorLayoutOptions\n(populateGPUDistributionPatterns\n+ populateNestedLayoutPatterns)"]
  ANALYSIS["propagateVectorLayoutInfo\n-> layouts MapVector"]
  SIG["setOpSignature\n(__vector_layout_fetcher_storage attr)"]
  DISTRIB["distributeVectorOps\n(GreedyPatternRewrite)"]
  OUT["SIMT IR\n(distributed vector.transfer_read/write,\narith ops, gpu.subgroup_reduce)"]

  IR --> PRENORM --> LINID --> OPTS --> ANALYSIS --> SIG --> DISTRIB --> OUT
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp:1-136](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:128-190]()

---

## Full Pipeline Overview

The two LLVMGPU codegen passes and supporting infrastructure coordinate to transform vector operations with the following sequence:

```mermaid
sequenceDiagram
  participant Config as "LLVMGPUConfigureTensorLayouts"
  participant IR as "IR (MLIR)"
  participant Analysis as "VectorLayoutAnalysis"
  participant Distribute as "LLVMGPUVectorDistribute"
  participant Patterns as "DistributionPatterns"

  Config->>IR: Insert ToLayoutOp anchors on contraction operands/results
  Distribute->>IR: Pre-normalize (Canonicalization)
  Distribute->>Analysis: Forward propagate layouts (seed from ToLayoutOp)
  Analysis->>Analysis: Resolve layouts (first candidate wins)
  Analysis->>IR: Backward fixup (insert ToLayoutOp, clone cheap ops)
  Distribute->>IR: Attach distribution signatures
  Distribute->>Patterns: Apply distribution rewrite patterns (TransferRead, TransferWrite, Elementwise, etc.)
  Patterns->>IR: Replace SIMD ops with SIMT ops (ToSIMTOp/ToSIMDOp boundaries)
```

### Key IR Boundary Operations

| Operation                    | Role                                                |
|------------------------------|-----------------------------------------------------|
| `iree_vector_ext.to_layout`  | Layout anchor; seeds the vector layout analysis     |
| `iree_vector_ext.to_simt`    | Converts full SIMD vector to distributed SIMT form  |
| `iree_vector_ext.to_simd`    | Converts distributed SIMT fragment back to SIMD     |

After lowering and distribution, pairs of `to_simt` / `to_simd` ops are canonicalized away, leaving pure SIMT vector arithmetic [GPUVectorDistribution.cpp:158-164]().

Sources:  
- [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp:1-546]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:1-192]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp:1-250]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp:1-150]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp:1-500]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp:1-136]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir:13-26]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir:1-100]()

---

