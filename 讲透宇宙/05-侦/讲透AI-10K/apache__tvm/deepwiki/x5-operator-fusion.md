<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page Operator Fusion · fetched 2026-11-19 -->

# Operator Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/dpl/__init__.py](python/tvm/relax/dpl/__init__.py)
- [python/tvm/relax/dpl/_ffi.py](python/tvm/relax/dpl/_ffi.py)
- [python/tvm/relax/dpl/context.py](python/tvm/relax/dpl/context.py)
- [python/tvm/relax/dpl/rewrite.py](python/tvm/relax/dpl/rewrite.py)
- [src/relax/analysis/var2value.cc](src/relax/analysis/var2value.cc)
- [src/relax/transform/combine_parallel_matmul.cc](src/relax/transform/combine_parallel_matmul.cc)
- [src/relax/transform/fuse_ops.cc](src/relax/transform/fuse_ops.cc)
- [src/relax/transform/fuse_tir.cc](src/relax/transform/fuse_tir.cc)
- [src/relax/transform/merge_composite_functions.cc](src/relax/transform/merge_composite_functions.cc)
- [tests/python/relax/test_transform_combine_parallel_matmul.py](tests/python/relax/test_transform_combine_parallel_matmul.py)
- [tests/python/relax/test_transform_fuse_ops.py](tests/python/relax/test_transform_fuse_ops.py)
- [tests/python/relax/test_transform_fuse_ops_by_pattern.py](tests/python/relax/test_transform_fuse_ops_by_pattern.py)
- [tests/python/relax/test_transform_fuse_tir.py](tests/python/relax/test_transform_fuse_tir.py)
- [tests/python/relax/test_transform_merge_composite_functions.py](tests/python/relax/test_transform_merge_composite_functions.py)

</details>



## Purpose and Scope
Operator fusion is a critical optimization phase within the Apache TVM Relax graph intermediate representation (IR) compilation pipeline. Its primary goals are to reduce memory bandwidth overhead by eliminating intermediate global tensor allocations, maximize cache locality, and lower high-level tensor operations into unified, schedulable low-level kernels. 

This wiki page documents the core operator fusion passes and related infrastructure implemented in TVM:
- **`FuseOps`**: Graph-level partitioning and fusion via post-dominator analysis [src/relax/transform/fuse_ops.cc:68-105]().
- **`FuseTIR`**: Lowering and merging grouped primitive Relax functions into unified TIR/TIRx kernels [src/relax/transform/fuse_tir.cc:37-45]().
- **`FuseOpsByPattern`**: Structural pattern-based fusion utilizing the Dataflow Pattern Language (DPL).
- **`MergeCompositeFunctions`**: Merging subgraphs annotated by pattern fusion for external accelerator codegen (BYOC) [src/relax/transform/merge_composite_functions.cc:20-35]().
- **`CombineParallelMatmul`**: Specialized tensor-level fusion combining parallel matrix multiplication branches [src/relax/transform/combine_parallel_matmul.cc:48-75]().

---

## 1. Graph Partitioning and Fusion (`FuseOps`)

The `FuseOps` pass groups dataflow bindings inside Relax functions into new, fine-grained primitive functions [src/relax/transform/fuse_ops.cc:21-28](). The main algorithmic challenge in general operator fusion is handling diamond-shaped branches (e.g., where a single tensor output fans out to multiple operators that later reconverge at an elementwise addition). 

### Implementation Details
`FuseOps` solves this by computing post-dominators on a directed acyclic graph (DAG) representation of the dataflow block:
1. **Graph Creation**: `GraphCreator::Create` inspects the `IRModule` and extracts a dataflow dependency graph (`IndexedForwardGraph`) [src/relax/transform/fuse_ops.cc:124-150]().
2. **Post-Dominator Tree**: Computes the immediate post-dominator for each node via a Lowest Common Ancestor (LCA) algorithm optimized for DAGs [src/relax/transform/fuse_ops.cc:90-95]().
3. **Fusion Decision & Union-Find**: Traverses each node and evaluates whether paths to its immediate post-dominator satisfy fusion criteria (`CheckPath`), then commits groups using an Union-Find data structure (`CommitFuse`) [src/relax/transform/fuse_ops.cc:97-104]().

```mermaid
graph TD
    subgraph "Code Entity Space: Graph Construction"
        GC["GraphCreator::Create"] --> IFG["IndexedForwardGraph"]
        IFG --> EV["ExprVisitor::VisitExpr_"]
    end
    subgraph "Code Entity Space: Analysis & Grouping"
        IFG --> PDA["Post-Dominator LCA Analysis"]
        PDA --> UF["Union-Find Grouping Structure"]
        UF --> FP["Primitive Function Extraction"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging natural language operator fusion concepts to `GraphCreator` and `IndexedForwardGraph` entities in C++.*

Sources: `src/relax/transform/fuse_ops.cc:68-150]()`

---

## 2. Kernel Lowering and Merging (`FuseTIR`)

Once `FuseOps` annotates groups of operators as private primitive functions (with `attrs={"Primitive": True}`), the **`FuseTIR`** pass lowers and fuses them into schedulable TensorIR (S-TIR) functions.

### Implementation Details
- `FuseTIR` traverses the Relax module, detects calls to primitive functions, and merges their constituent TE/TOPI operations into a single cohesive TIR body [tests/python/relax/test_transform_fuse_tir.py:38-78]().
- **`SymbolicMatcher`**: When parameterized expressions and symbolic shapes must align across fused boundaries, `SymbolicMatcher` resolves symbolic variables against concrete arguments, updating shape remappings (`var_remap`) and proving constraints via the analytical engine [src/relax/transform/fuse_tir.cc:45-66]().

Sources: `src/relax/transform/fuse_tir.cc:37-164()`, `tests/python/relax/test_transform_fuse_tir.py:38-78()`

---

## 3. Pattern-Based Fusion (`FuseOpsByPattern`)

While `FuseOps` relies on general heuristics and op-pattern kinds (e.g., elementwise, broadcast, reduction, opaque), **`FuseOpsByPattern`** enables target-specific or library-specific fusion rules (such as for TensorRT, DNNL, cuBLAS, or CUTLASS) via the Dataflow Pattern Language (DPL).

### Mechanisms
- **`PatternContext` & `DFPattern`**: Users define structural subgraphs (e.g., `is_op("relax.nn.conv2d")` followed by `is_op("relax.nn.relu")`) [tests/python/relax/test_transform_fuse_ops_by_pattern.py:40-100]().
- **Annotation**: Matches are annotated with `"Composite"` and `"Codegen"` attributes, turning matched subgraphs into specialized composite functions ready for external lowering or code generation [tests/python/relax/test_transform_fuse_ops_by_pattern.py:70-90]().

Sources: `tests/python/relax/test_transform_fuse_ops_by_pattern.py:40-150]()`, `python/tvm/relax/dpl/rewrite.py:32-152()`

---

## 4. Merging Composite Functions (`MergeCompositeFunctions`)

When multiple composite subgraphs are identified via `FuseOpsByPattern`, they sometimes need to be merged into larger offloadable units for external runtimes. The **`MergeCompositeFunctions`** pass handles this grouping.

### Implementation Details
- **`CompositeGroupsBuilder`**: Implements a `MemoizedExprTranslator` that assigns a `GraphPartitioner::Group` to each subexpression according to dataflow order [src/relax/transform/merge_composite_functions.cc:80-112]().
- **Transitive Dependency Tracking**: Prevents cyclic dependencies when merging child composite nodes into parent groups by propagating direct and indirect dependency relations [src/relax/transform/merge_composite_functions.cc:28-55]().

```mermaid
graph TD
    subgraph "Code Entity Space: Composite Grouping"
        CGB["CompositeGroupsBuilder::Run"] --> CVU["CollectVarUsage"]
        CVU --> VE["VisitExpr_ (SeqExpr/Call/Tuple)"]
        VE --> G["GraphPartitioner::Group"]
    end
    subgraph "Code Entity Space: Dependency Resolution"
        G --> MG["MergeGroup / FindRoot"]
        MG --> UGD["UpdateGroupDependencies"]
        UGD --> AN["Annotate kCodegen & kGlobalSymbol"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping composite function merging logic to `CompositeGroupsBuilder` and `GraphPartitioner::Group` C++ classes.*

Sources: `src/relax/transform/merge_composite_functions.cc:74-176()`

---

## 5. Specialized Tensor Fusions (`CombineParallelMatmul`)

In transformer architectures and multi-head attention blocks, multiple parallel matrix multiplications are frequently invoked independently. The **`CombineParallelMatmul`** pass identifies these parallel branches and fuses them into a single wide matrix multiplication followed by `concat` and `split` operations [src/relax/transform/combine_parallel_matmul.cc:48-80](), [tests/python/relax/test_transform_combine_parallel_matmul.cc:84-130]().

### Workflow
1. **Pattern Matching**: Uses `Patterns` and `PatternContext` to locate parallel `relax.matmul` calls sharing the same left-hand side (LHS) input tensor [src/relax/transform/combine_parallel_matmul.cc:65-116]().
2. **Shape Grouping**: Groups Right-Hand Side (RHS) matrices by rank and verifies batch-dimension compatibility using `sym::Analyzer` [src/relax/transform/combine_parallel_matmul.cc:48-55](), [src/relax/transform/combine_parallel_matmul.cc:121-134]().
3. **Rewriting**: Concatenates RHS weights along the reduction/column axis, executes a single batched `relax.matmul`, adds optional biases, and splits the resulting tensor back into the expected separate branches [tests/python/relax/test_transform_combine_parallel_matmul.cc:90-157]().

Sources: `src/relax/transform/combine_parallel_matmul.cc:39-181()`, `tests/python/relax/test_transform_combine_parallel_matmul.cc:78-188()`

---

