<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 6 Graph Optimizations · fetched 2026-11-17 -->

# Graph Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/compiler/ops/common/elementwise.py](python/aitemplate/compiler/ops/common/elementwise.py)
- [python/aitemplate/compiler/ops/common/fused_elementwise.py](python/aitemplate/compiler/ops/common/fused_elementwise.py)
- [python/aitemplate/compiler/ops/common/int_elementwise.py](python/aitemplate/compiler/ops/common/int_elementwise.py)
- [python/aitemplate/compiler/ops/groupnorm/groupnorm.py](python/aitemplate/compiler/ops/groupnorm/groupnorm.py)
- [python/aitemplate/compiler/ops/layernorm/group_layernorm.py](python/aitemplate/compiler/ops/layernorm/group_layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm.py](python/aitemplate/compiler/ops/layernorm/layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py](python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/fuse_ops.py](python/aitemplate/compiler/transform/fuse_ops.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_fuse_ops.py](tests/unittest/compiler/test_fuse_ops.py)
- [tests/unittest/compiler/test_fused_elementwise_singleton.py](tests/unittest/compiler/test_fused_elementwise_singleton.py)
- [tests/unittest/compiler/test_op_common_elementwise.py](tests/unittest/compiler/test_op_common_elementwise.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)
- [tests/unittest/ops/test_fused_elementwise.py](tests/unittest/ops/test_fused_elementwise.py)

</details>



Graph optimizations are transformations applied to the AITemplate computational graph to improve performance while preserving correctness. These optimizations occur during the compilation phase after graph conversion from PyTorch and before kernel profiling and code generation. By restructuring operations, removing redundancies, and fusing compatible operations, AITemplate can generate more efficient code for target hardware.

For information about the full compilation pipeline, see [Compilation Pipeline](#2.2). For details on kernel selection and profiling, see [Operation Profiling](#2.2).

```mermaid
flowchart TB
    subgraph "Graph Optimization System"
        direction TB
        AGraph["Input Graph"] --> RemoveNoOps["Remove No-Ops"]
        RemoveNoOps --> FuseOps["Operator Fusion"]
        FuseOps --> |Multiple passes| FuseGroups["Fuse Grouped Operators"]
        FuseGroups --> ElimPermutations["Eliminate Permutations"]
        ElimPermutations --> Padding["Apply Padding"]
        Padding --> SplitLargeOps["Split Large Operations"]
        SplitLargeOps --> TransformPermutes["Transform Permutations"]
        TransformPermutes --> OptGraph["Optimized Graph"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:71-160](). [python/aitemplate/compiler/transform/remove_no_ops.py:15-31]().

## Optimization Pipeline

AITemplate's optimization pipeline is implemented in the `optimize_graph` function, which applies a sequence of graph transformations. The order of these transformations is carefully designed to maximize optimization opportunities and ensure correctness.

```mermaid
flowchart LR
    InputGraph["Sorted Graph"] --> RemoveNoOps[("remove_elementwise_no_ops")]
    RemoveNoOps --> DedupMakeJagged[("dedup_make_jagged_ops")]
    DedupMakeJagged --> FusePermuteBMM[("fuse_permute_bmm_and_gemm")]
    
    FusePermuteBMM --> FuseBmmPermute[("fuse_bmm_permute")]
    FuseBmmPermute --> FuseExpandBmm[("fuse_expand_bmm")]
    FuseExpandBmm --> TransformOddAlign[("transform_odd_alignment")]
    
    TransformOddAlign --> FuseConv[("fuse_conv_elementwise")]
    FuseConv --> FuseParallelGemms[("fuse_single_source_parallel_gemms")]
    FuseParallelGemms --> FuseMM[("fuse_mm_elementwise")]
    
    FuseMM --> MoveViewOps[("move_view_op_before_concat")]
    MoveViewOps --> MergeViewOps[("merge_view_ops")]
    MergeViewOps --> TransformMemOps[("transform_memory_ops")]
    
    TransformMemOps --> FuseOps[("fuse_ops")]
    FuseOps --> FuseElementwise[("fuse_elementwise")]
    FuseElementwise --> FuseParallel[("fuse_parallel_gemms")]
    
    FuseParallel --> FuseGroup[("fuse_group_ops")]
    FuseGroup --> TransformSpecial[("transform_special_ops")]
    TransformSpecial --> ApplyPadding[("apply_padding")]
    
    ApplyPadding --> SplitLarge[("split_large_ops")]
    SplitLarge --> TransformPermute[("transform_permute_to_reshape")]
    TransformPermute --> EliminatePermute[("eliminate_permutations")]
    
    EliminatePermute --> FuseDuplicateFused[("fuse_duplicate_fused_elementwise")]
    FuseDuplicateFused --> OptimizedGraph["Optimized Graph"]
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:103-141](). [python/aitemplate/compiler/transform/__init__.py:15-51]().

The optimization pipeline has two modes:
1. **Full optimization mode**: Applies all optimization passes to maximize performance
2. **Minimal optimization mode**: Applies only essential transformations for correctness, used when debugging or when optimization is not desired

```python
# For minimal optimization, only these passes are applied
if not optimize:
    funcs = [
        process_singleton_elementwise,
        apply_padding,
        split_large_slice_scatter_ops,
        split_large_concat_ops,
        split_large_split_ops,
    ]
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:143-152]().

## Removing No-Op Operations

No-op removal is a crucial optimization that identifies and eliminates operations that don't functionally change tensor values. This reduces computational overhead and simplifies the graph.

The `remove_no_ops` function applies several specialized passes to remove different types of no-ops:

```mermaid
flowchart TD
    subgraph "No-Op Removal Passes"
        RemoveID["_remove_id_ops\nRemoves identity operations"]
        RemoveNoOpConcat["_remove_no_op_concats\nRemoves concat ops that don't change tensors"]
        RemoveNoOpSlice["_remove_no_op_dynamic_slices\nRemoves slice ops that return full tensor"]
        RemoveNoOpSplits["_remove_no_op_splits\nRemoves split ops that return single tensor"]
        RemoveNoOpExpands["_remove_no_op_expands\nRemoves expand ops that don't expand anything"]
        FuseExpandElem["_fuse_expand_elementwise\nRemoves expand before elementwise where broadcasting works"]
    end
    
    Input["Input Graph"] --> RemoveID
    RemoveID --> RemoveNoOpConcat
    RemoveNoOpConcat --> RemoveNoOpSlice
    RemoveNoOpSlice --> RemoveNoOpSplits
    RemoveNoOpSplits --> RemoveNoOpExpands
    RemoveNoOpExpands --> FuseExpandElem
    FuseExpandElem --> Output["Optimized Graph"]
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:340-363](). [python/aitemplate/compiler/transform/remove_no_ops.py:354-359]().

### Example No-Op Patterns

The following patterns are examples of operations that can be eliminated:

1. **Identity operations**:
   ```
   Y = Identity(X) → Replace Y with X
   ```

2. **No-op concatenations**:
   ```
   Y = Concat([X]) → Replace Y with X
   Y = Concat([empty, X, empty]) → Replace Y with X
   ```

3. **No-op dynamic slices**:
   ```
   Y = X[:] → Replace Y with X
   ```

4. **No-op split operations**:
   ```
   [Y] = Split(X, split_size=X.shape[dim], dim) → Replace Y with X
   ```

5. **No-op expand operations**:
   ```
   Y = Expand(X, [-1, -1, -1]) → Replace Y with X
   ```

6. **Expand before elementwise**:
   ```
   Y = Add(Expand(X, shape), Z) → Y = Add(X, Z) (If broadcasting handles the shape difference)
   ```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:44-339](). [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py:35-153](). [tests/unittest/compiler/test_remove_no_op_splits.py:34-169]().

## Operator Fusion

Operator fusion combines multiple operations into single fused operations that can be executed more efficiently. This reduces memory transfers and increases computational throughput.

### Elementwise Fusion

The `fuse_elementwise` function identifies chains of compatible elementwise operations that can be combined.

```mermaid
flowchart TD
    subgraph "Elementwise Fusion Process"
        FindEl["Find fusable elementwise ops\n(_find_fusable_elementwise_ops)"]
        Partition["Partition by output shape\n(_partition_subgraphs)"]
        Collect["Collect inputs/outputs\n(_collect_info)"]
        CreateFused["Create fused operators\n(_create_fuse_ops)"]
    end
    
    Graph["Input Graph"] --> FindEl
    FindEl --> Partition
    Partition --> Collect
    Collect --> CreateFused
    CreateFused --> FusedGraph["Fused Graph"]
```

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:310-337](). [python/aitemplate/compiler/transform/fuse_ops.py:80-107]().

The fusion algorithm works by:

1. Identifying groups of elementwise operations that can be fused
2. Partitioning operations by output shape to ensure fusion compatibility
3. Determining inputs and outputs for each fused operation
4. Creating new `fused_elementwise` operations

Elementwise operations can be fused when:
- Operations are connected in a chain
- Intermediate tensors are not model outputs
- Intermediate tensors are not used by non-elementwise operations

Sources: [python/aitemplate/compiler/ops/common/fused_elementwise.py:39-126](). [tests/unittest/ops/test_fused_elementwise.py:50-219]().

### Specialized Fusion Patterns

AITemplate implements several specialized fusion patterns for common operation sequences:

```mermaid
flowchart LR
    subgraph "Specialized Fusion Patterns"
        direction TB
        LayerNormSig["layernorm + sigmoid + mul\n→ layernorm_sigmoid_mul"]
        ExpandBMM["expand + bmm\n→ bmm with broadcasting"]
        PermuteBMM["permute + bmm\n→ specialized bmm"]
        ConvElem["conv + elementwise\n→ fused conv"]
        MMElem["matmul + elementwise\n→ fused matmul"]
    end
```

Sources: [python/aitemplate/compiler/transform/fuse_expand_bmm.py:15-126](). [python/aitemplate/compiler/transform/fuse_ops.py:380-445](). [tests/unittest/compiler/test_fuse_expand_bmm.py:17-445]().

### Group Operator Fusion

Some operation patterns involving multiple operations with compatible shapes can be fused into specialized group operations. For example:

- Multiple `layernorm` operations with the same batch dimensions can be fused into a `group_layernorm`
- A `groupnorm + sigmoid + mul` pattern can be fused into a `group_norm_swish`

Sources: [python/aitemplate/compiler/ops/layernorm/group_layernorm.py:29-166](). [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py:18-110](). [tests/unittest/compiler/test_fuse_ops.py:26-91]().

## Permutation Optimizations

Permutation operations (`permute`, `permute021`, etc.) rearrange tensor dimensions but don't change tensor values. AITemplate implements several optimizations to reduce the cost of permutations.

### Permutation Elimination

The `eliminate_permutations` function identifies and removes redundant permutation operations:

```mermaid
flowchart LR
    subgraph "Permutation Elimination"
        P1["Permutation 1\nDims: [0,2,1]"] --> T1["Temporary Tensor"]
        T1 --> P2["Permutation 2\nDims: [0,2,1]"]
        P2 --> T2["Output Tensor"]
    end
    
    subgraph "After Elimination"
        P1_opt["Permutation 1\nDims: [0,2,1]"] --> T2_opt["Output Tensor"]
    end
    
    Original["Original Subgraph"] --> Eliminated["Eliminated Permutations"]
```

When two permutations are applied in sequence and they cancel each other out (the second permutation is the inverse of the first), both permutations can be removed.

Sources: [python/aitemplate/compiler/transform/transform_permutations.py:90-136](). [tests/unittest/compiler/test_eliminate_permutations.py:31-314]().

### Fusing Permutations with Matrix Operations

Operations like `fuse_permute_bmm_and_gemm` and `fuse_bmm_permute` identify patterns where permutations can be fused with matrix multiplication operations to avoid the explicit permutation.

For example, a `permute + bmm` pattern can be transformed into a specialized BMM operation that handles the permutation internally, which can be more efficient.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:106-107](). [tests/unittest/compiler/test_eliminate_permutations.py:31-314]().

### Transforming Permutations to Reshapes

In some cases, permutation operations can be replaced with reshape operations, which may be more efficient depending on the hardware.

```mermaid
flowchart LR
    subgraph "Permutation Transformation"
        direction TB
        Permute["Permute"] -->|"Eligible patterns"| Reshape["Reshape"]
        Permute -->|"Non-eligible patterns"| RemainsPermute["Remains Permute"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:135]().

## Memory Operation Transformations

AITemplate applies various transformations to optimize operations that affect memory layout and access patterns.

### View Operation Transformations

Operations like `reshape`, `flatten`, and `squeeze` change tensor shapes without changing the underlying data. AITemplate optimizes these operations by:

1. Moving view operations before concatenation operations when possible
2. Merging multiple consecutive view operations
3. Transforming view operations to more efficient patterns

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:115-116](). [python/aitemplate/backend/cuda/view_ops/view_ops.py:93-198]().

### Padding Optimizations

The `apply_padding` transformation adds padding to tensor dimensions to improve memory access patterns and alignment, which can significantly improve performance on GPUs.

```mermaid
flowchart LR
    subgraph "Padding Transformation"
        direction TB
        UnalignedTensor["Tensor with\nunaligned dimensions"] --> PaddingOp["Apply Padding"]
        PaddingOp --> AlignedTensor["Tensor with\naligned dimensions"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:127]().

### Splitting Large Operations

Large operations like `concat`, `split`, and `slice_scatter` may exceed hardware limitations. AITemplate splits these operations into smaller ones:

```mermaid
flowchart LR
    subgraph "Operation Splitting"
        direction TB
        LargeOp["Large Operation\n(e.g., concat with many inputs)"] --> Split["Split into smaller operations"]
        Split --> SmallOp1["Small Operation 1"]
        Split --> SmallOp2["Small Operation 2"]
        Split --> SmallOpN["Small Operation N"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:132-134]().

## Performance Impact

Graph optimizations in AITemplate can significantly improve performance:

1. **Reduced Memory Transfers**: Operator fusion reduces intermediate tensors, decreasing memory bandwidth usage.
2. **Better Hardware Utilization**: Optimizations like padding and alignment improve memory access patterns.
3. **Lower Computational Overhead**: Eliminating no-ops and redundant permutations reduces unnecessary computation.
4. **Specialized Kernels**: Fused operations can use specialized, highly optimized kernels.

For operations that occur in sequence in deep learning models (like elementwise operations in activation functions), fusion can reduce execution time by 2-3x by eliminating memory round-trips.

## Implementation Details

### Optimization Control

The main entry point `optimize_graph` accepts an `optimize` parameter that controls the level of optimization:

```python
def optimize_graph(
    sorted_graph: List[Tensor], workdir: str, optimize=True
) -> List[Tensor]:
```

When `optimize=False`, only essential passes for correctness are applied.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:71-73]().

### Debugging Support

Graph optimizations include debugging support for analyzing transformation effects:

```python
graph_utils.dump_graph_debug_str_to_file(
    sorted_graph, workdir, f"{i:02}-{func.__name__}"
)
```

This generates debug files showing the graph state after each transformation pass.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:156-158]().

### Tensor Type Handling

Some optimizations handle different tensor types specially, such as:
- Jagged tensors (tensors with variable-length dimensions)
- Constant tensor values
- Boolean tensors with type promotion

Sources: [python/aitemplate/compiler/ops/common/elementwise.py:33-144](). [tests/unittest/compiler/test_op_common_elementwise.py:43-98]().

---

