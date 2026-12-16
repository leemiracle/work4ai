<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 6 Layout Inference System · fetched 2026-11-17 -->

# Layout Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/layout/layout.cc](src/layout/layout.cc)
- [src/layout/layout.h](src/layout/layout.h)
- [src/op/parallel.cc](src/op/parallel.cc)
- [src/op/parallel.h](src/op/parallel.h)
- [testing/python/layout/test_tilelang_layout_equal.py](testing/python/layout/test_tilelang_layout_equal.py)
- [testing/python/layout/test_tilelang_layout_expand.py](testing/python/layout/test_tilelang_layout_expand.py)
- [testing/python/layout/test_tilelang_layout_inference.py](testing/python/layout/test_tilelang_layout_inference.py)
- [testing/python/layout/test_tilelang_layout_repeat.py](testing/python/layout/test_tilelang_layout_repeat.py)
- [testing/python/transform/test_tilelang_transform_layout_inference.py](testing/python/transform/test_tilelang_transform_layout_inference.py)
- [tilelang/layout/__init__.py](tilelang/layout/__init__.py)
- [tilelang/layout/fragment.py](tilelang/layout/fragment.py)
- [tilelang/layout/layout.py](tilelang/layout/layout.py)
- [tilelang/layout/swizzle.py](tilelang/layout/swizzle.py)

</details>



The Layout Inference System automatically determines memory layouts, fragment distributions, and thread-to-data mappings for buffers within TileLang kernels. By analyzing data flow across high-level tile operators, the system resolves optimal layouts satisfying hardware restrictions for tensor instructions, shared memory bank constraints, and warp-level thread cooperation.

As a parent page, this document provides a high-level architectural overview of layout inference. For deep technical details on specific subsystems, consult the child pages:

- **Layout and Fragment Types**: See [Layout and Fragment Types](#6.1) — covers `LayoutNode`, `FragmentNode`, forward/inverse mappings, and replication [src/layout/layout.h:47-191]().
- **Multi-Stage Inference Algorithm**: See [Multi-Stage Inference Algorithm](#6.2) — covers the 3-phase BFS inference process (`kStrict`, `kCommon`, `kFree`), layout cost models, and buffer aliasing [src/op/parallel.h:145-155]().
- **Architecture-Specific Layout Strategies**: See [Architecture-Specific Layout Strategies](#6.3) — covers layout factories for Volta, Ampere, Hopper, CDNA, and SM100 architectures [tilelang/layout/swizzle.py:66-127]().
- **Bank Swizzling and Shared Memory Optimization**: See [Bank Swizzling and Shared Memory Optimization](#6.4) — covers swizzle patterns (quarter/half/full bank), XOR-based permutations, and conflict avoidance [tilelang/layout/swizzle.py:94-127]().
- **Loop Partitioning and Vectorization**: See [Loop Partitioning and Vectorization](#6.5) — covers warp partitioning strategies, thread-to-data mapping, and vectorization patterns [src/op/parallel.cc:75-121]().
- **TileOperator Interface and Layout Propagation**: See [TileOperator Interface and Layout Propagation](#6.6) — covers the `TileOperator` base class, `InferLayout` interface, and layout propagation through operators [src/op/parallel.h:145-155]().

Sources: `[src/layout/layout.h:47-191]`, `[src/op/parallel.cc:75-121]`, `[src/op/parallel.h:145-155]`, `[tilelang/layout/swizzle.py:66-127]`

---

## Architectural Overview

The layout inference system executes as a transformation pass over the TIR representation. The core workflow coordinates buffer access collection, iterative BFS inference across distinct permission levels (`kStrict`, `kCommon`, `kFree`), alias-aware layout reshaping, and consistency validation.

Title: Layout Inference Pipeline and Code Entities
```mermaid
graph TD
    Start["StartPass"] --> Collector["ParallelLoopNestVisitor<br/>[src/op/parallel.cc:132-182]"]
    Collector --> BuildGraph["BuildUseDefGraph<br/>- loop_layout_<br/>- indice_map_<br/>- reducer_updates_"]
    BuildGraph --> Strict["Phase1_kStrict<br/>[src/op/parallel.h:145-155]"]
    Strict --> Common["Phase2_kCommon<br/>[src/op/parallel.h:145-155]"]
    Common --> Free["Phase3_kFree<br/>[src/op/parallel.h:145-155]"]
    Free --> Validate["ValidateCompleteness<br/>[src/op/parallel.cc:169-182]"]
    Validate --> Result["LayoutInferenceResult<br/>- loop_layout<br/>- predicate"]
```
Sources: `[src/op/parallel.cc:132-182]`, `[src/op/parallel.h:87-177]`

---

## Layout and Fragment Types

TileLang represents layouts using mathematical mappings from logical indices to physical locations, implemented via `LayoutNode` and `FragmentNode` classes defined in `src/layout/layout.h` and wrapped in Python via `tilelang/layout/layout.py` and `tilelang/layout/fragment.py`.

- **`Layout`**: Encapsulates an input logical shape and a forward index mapping expression, supporting transformations such as `Forward`, `Inverse`, `Repeat`, `Expand`, and `Reshape` operations [src/layout/layout.h:47-155]. The C++ class `LayoutNode` and its wrapper `Layout` provide these methods for addressing complex mappings and reshaping.
- **`Fragment`**: Extends `Layout` for thread-local distribution of data by adding forward thread mapping and replication factors (`replicate_size`) [src/layout/layout.h:171-191]. This allows fine-grained control of how thread indices map onto subregions of buffers, essential for fragment-based GPU tensor core computations and warp-level vectorization.

The Python `Fragment` class acts as a front-end for defining thread replication and index mapping [tilelang/layout/fragment.py:11-100]. For full details on class hierarchies, forward/inverse mappings, and replication mechanisms, see [Layout and Fragment Types](#6.1).

Title: Natural Language to Code Entity Mapping for Layout and Fragment
```mermaid
graph LR
    LayoutConcept["LayoutConcept"] --> LayoutNodeClass["LayoutNode<br/>[src/layout/layout.h:47]"]
    FragmentConcept["FragmentConcept"] --> FragmentNodeClass["FragmentNode<br/>[src/layout/layout.h:171]"]
    LayoutPy["LayoutPyWrapper"] --> LayoutPyClass["Layout<br/>[tilelang/layout/layout.py:11]"]
    FragmentPy["FragmentPyWrapper"] --> FragmentPyClass["Fragment<br/>[tilelang/layout/fragment.py:11]"]
```
Sources: `[src/layout/layout.h:47-191]`, `[src/layout/layout.cc:36-190]`, `[tilelang/layout/layout.py:10-44]`, `[tilelang/layout/fragment.py:11-100]`

---

## Multi-Stage Inference Algorithm

The layout inference algorithm uses a breadth-first search across the buffer use-def graph with distinct permission levels encoded by `InferLevel`:

- **`kStrict` (Phase 1)**: Collects hard requirements and explicit user annotations (`T.annotate_layout`). Layout inference respects mandatory layout choices at this phase.
- **`kCommon` (Phase 2)**: Propagates known layouts along connected buffer use-def chains, refining or reconciling inferred layouts using shared constraints.
- **`kFree` (Phase 3)**: Assigns layouts to unconstrained or undecided buffers using cost model evaluations.

Operators implement the `InferLayout` interface, which receives the current `InferLevel` and returns inferred or forced layouts [src/op/parallel.h:145-155].

Title: InferLevel Permission Hierarchy and Per-Operator Logic
```mermaid
graph LR
    subgraph InferLevelHierarchy ["InferLevel Hierarchy [src/op/parallel.h]"]
        Strict["kStrict"]
        Common["kCommon"]
        Free["kFree"]
        Strict --> Common --> Free
    end

    subgraph OperatorInferLayoutLogic ["Per-Operator Layout Inference Logic"]
        InferLayout["ParallelOpNode::InferLayout<br/>[src/op/parallel.h:149]"]
        InferLayout -->|kStrict| RecordRequirements["RecordBufferAccess"]
        InferLayout -->|kCommon| PropagateLayouts["ComputeLoopLayoutFromBuffer"]
        InferLayout -->|kFree| ChooseBestCandidate["ChooseBestCandidate"]
    end

    InferLayout -.-> InferLevelHierarchy
```
Sources: `[src/op/parallel.h:145-155]`, `[src/op/parallel.cc:132-182]`

For further details on BFS queue logic, layout cost modeling, and alias-aware layout finalization, see [Multi-Stage Inference Algorithm](#6.2).

---

## Architecture-Specific Layout Strategies

Hardware backends impose strict constraints on data organization for optimal performance. TileLang provides layout factories that generate fragment and buffer layouts optimized for NVIDIA Volta, Ampere, Hopper, SM100, and AMD CDNA GPU architectures.

- **Swizzling Layouts:** Swizzling patterns mitigate shared memory bank conflicts and are exposed via Python bindings in `tilelang/layout/swizzle.py` (e.g., `make_swizzled_layout`, `make_volta_swizzled_layout`, `make_wgmma_swizzled_layout`, and `make_tcgen05mma_swizzled_layout`) [tilelang/layout/swizzle.py:66-91].
- **Bank Swizzling Helpers:** Functions like `make_full_bank_swizzled_layout`, `make_half_bank_swizzled_layout`, and `make_quarter_bank_swizzled_layout` construct specific 128B, 64B, and 32B swizzled layouts [tilelang/layout/swizzle.py:94-127].

For comprehensive explanations of these architectures and their layout factories, see [Architecture-Specific Layout Strategies](#6.3) and [Bank Swizzling and Shared Memory Optimization](#6.4).

Title: Natural Language to Code Entity Mapping for Swizzling and Layout Factories
```mermaid
graph TD
    SwizzledLayout["StandardSwizzledLayout"] --> MakeSwizzled["make_swizzled_layout<br/>[tilelang/layout/swizzle.py:66]"]
    VoltaLayout["VoltaSwizzledLayout"] --> MakeVolta["make_volta_swizzled_layout<br/>[tilelang/layout/swizzle.py:72]"]
    WGMMA当我["WGMMASwizzledLayout"] --> MakeWGMMA["make_wgmma_swizzled_layout<br/>[tilelang/layout/swizzle.py:78]"]
    TCGEN05Layout["TCGEN05MMALayout"] --> MakeTCGEN05["make_tcgen05mma_swizzled_layout<br/>[tilelang/layout/swizzle.py:86]"]
```
Sources: `[tilelang/layout/swizzle.py:66-91]`

---

## Loop Partitioning and Vectorization

Layout inference outcomes directly inform loop transformations, including partitioning, vectorization, and warp specialization. The `ParallelOpNode` inspects downstream buffer accesses to infer loop layouts [src/op/parallel.h:87-177]. These layouts guide the warp partitioner and vectorizer on how loop indices map spatially to threads and vector lanes.

Heuristics such as `SelectMinPaddingVectorSize` compute vector widths aiming to minimize zero-padding and maximize active thread slots [src/op/parallel.cc:75-121].

For detailed strategies on warp partitioning, thread-to-data mapping, and vectorization patterns, see [Loop Partitioning and Vectorization](#6.5).

Sources: `[src/op/parallel.cc:75-121]`, `[src/op/parallel.h:87-177]`

---

## TileOperator Interface and Layout Propagation

All TileLang high-level operators derive from the `TileOperatorNode` base class and expose an `InferLayout` interface [src/op/parallel.h:145-155]:

```cpp
virtual LayoutMap InferLayout(const LayoutInferArgs &layout_args, InferLevel level) const;
```

This modular and polymorphic interface enables coordinated negotiation of layouts across the IR graph. For detailed documentation of this interface and traversal rules, see [TileOperator Interface and Layout Propagation](#6.6).

Sources: `[src/op/parallel.h:145-155]`, `[src/op/parallel.cc:149-151]`

---

# Summary

The Layout Inference System integrates diverse components, including layout abstractions (`Layout`, `Fragment`), a multi-phase BFS propagation algorithm, architecture-specific factories, and operator-driven layout negotiation. Each subsystem is expanded extensively in linked child pages for thorough technical reference.

---

# Links to Child Pages

- [Layout and Fragment Types](#6.1)
- [Multi-Stage Inference Algorithm](#6.2)
- [Architecture-Specific Layout Strategies](#6.3)
- [Bank Swizzling and Shared Memory Optimization](#6.4)
- [Loop Partitioning and Vectorization](#6.5)
- [TileOperator Interface and Layout Propagation](#6.6)

---

