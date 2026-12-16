<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page SIMD Vectorization · fetched 2026-11-17 -->

# SIMD Vectorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/jit/backend/ppc/test/test_ppcvector.py](rpython/jit/backend/ppc/test/test_ppcvector.py)
- [rpython/jit/backend/x86/test/test_x86vector.py](rpython/jit/backend/x86/test/test_x86vector.py)
- [rpython/jit/backend/zarch/detect_feature.py](rpython/jit/backend/zarch/detect_feature.py)
- [rpython/jit/backend/zarch/test/test_zarchvector.py](rpython/jit/backend/zarch/test/test_zarchvector.py)
- [rpython/jit/metainterp/optimizeopt/dependency.py](rpython/jit/metainterp/optimizeopt/dependency.py)
- [rpython/jit/metainterp/optimizeopt/guard.py](rpython/jit/metainterp/optimizeopt/guard.py)
- [rpython/jit/metainterp/optimizeopt/schedule.py](rpython/jit/metainterp/optimizeopt/schedule.py)
- [rpython/jit/metainterp/optimizeopt/test/test_costmodel.py](rpython/jit/metainterp/optimizeopt/test/test_costmodel.py)
- [rpython/jit/metainterp/optimizeopt/test/test_dependency.py](rpython/jit/metainterp/optimizeopt/test/test_dependency.py)
- [rpython/jit/metainterp/optimizeopt/test/test_schedule.py](rpython/jit/metainterp/optimizeopt/test/test_schedule.py)
- [rpython/jit/metainterp/optimizeopt/test/test_vecopt.py](rpython/jit/metainterp/optimizeopt/test/test_vecopt.py)
- [rpython/jit/metainterp/optimizeopt/vector.py](rpython/jit/metainterp/optimizeopt/vector.py)
- [rpython/jit/metainterp/optimizeopt/version.py](rpython/jit/metainterp/optimizeopt/version.py)
- [rpython/jit/tool/oparser.py](rpython/jit/tool/oparser.py)

</details>



## Purpose and Scope

This document describes PyPy's SIMD (Single Instruction Multiple Data) vectorization optimization pass, which transforms scalar operations in traced loops into vector operations that execute multiple data elements in parallel. This optimization is applied during the JIT compilation pipeline, specifically in the trace optimization phase. For information about the overall JIT compilation system, see [3](#3). For details on the broader optimization pipeline, see [3.2](#3.2).

The vectorization pass analyzes loop traces to identify isomorphic operations on adjacent memory locations and groups them into "packs" that can be executed using vector instructions (e.g., SSE, AVX on x86, VSX on PowerPC, or SIMD on s390x).

## Overview

The vectorization optimization operates on already-traced loops produced by the meta-tracing JIT. It performs the following high-level steps:

1. **Dependency Analysis**: Constructs a dependency graph of operations
2. **Loop Unrolling**: Unrolls the loop to expose more vectorization opportunities
3. **Pack Formation**: Identifies groups of isomorphic operations (packs) that can be vectorized
4. **Pack Extension**: Follows def-use chains to find more packable operations
5. **Pack Combination**: Merges adjacent packs into larger vector operations
6. **Scheduling**: Reorders operations to emit vector instructions
7. **Guard Strengthening**: Optimizes guard conditions for vectorized code

```mermaid
graph TD
    Input["Loop Trace<br/>(from meta-tracing)"]
    DepGraph["DependencyGraph<br/>build_dependencies()"]
    Unroll["VectorizingOptimizer<br/>unroll_loop_iterations()"]
    FindAdj["find_adjacent_memory_refs()"]
    ExtendPacks["extend_packset()"]
    CombinePacks["combine_packset()"]
    Schedule["VecScheduleState<br/>schedule()"]
    GuardOpt["GuardStrengthenOpt<br/>propagate_all_forward()"]
    Output["Vectorized Loop"]
    
    Input --> DepGraph
    DepGraph --> Unroll
    Unroll --> FindAdj
    FindAdj --> ExtendPacks
    ExtendPacks --> CombinePacks
    CombinePacks --> Schedule
    Schedule --> GuardOpt
    GuardOpt --> Output
```

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:122-271]()

## Entry Point

The main entry point for vectorization is the `optimize_vector` function, which coordinates the entire vectorization pipeline:

```mermaid
graph LR
    Entry["optimize_vector()"]
    Setup["VectorLoop<br/>setup_vectorization()"]
    Optimizer["VectorizingOptimizer<br/>run_optimization()"]
    Teardown["teardown_vectorization()"]
    
    Entry --> Setup
    Setup --> Optimizer
    Optimizer --> Teardown
```

The function takes a traced loop and attempts to vectorize it. If vectorization fails (either because the loop is not vectorizable or not profitable), it returns the original loop unchanged.

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:122-173]()

## Core Components

### VectorizingOptimizer

The `VectorizingOptimizer` class orchestrates the entire vectorization process:

| Method | Purpose |
|--------|---------|
| `run_optimization()` | Main driver for the vectorization pipeline |
| `linear_find_smallest_type()` | Determines the smallest data type in the loop to calculate unroll factor |
| `get_unroll_count()` | Computes how many times to unroll based on vector register size |
| `unroll_loop_iterations()` | Duplicates loop body to create more vectorization opportunities |
| `find_adjacent_memory_refs()` | Identifies memory operations with consecutive access patterns |
| `extend_packset()` | Follows dependency chains to find additional packable operations |
| `combine_packset()` | Merges packs that can be combined into larger vector operations |

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:207-522]()

### Dependency Graph

The `DependencyGraph` class builds a graph representing data dependencies between operations:

```mermaid
graph TD
    DG["DependencyGraph"]
    Node1["Node<br/>(operation wrapper)"]
    Node2["Node"]
    Node3["Node"]
    Dep1["Dependency<br/>(edge)"]
    Dep2["Dependency"]
    
    DG --> Node1
    DG --> Node2
    DG --> Node3
    Node1 -- "provides" --> Dep1
    Dep1 -- "to" --> Node2
    Node2 -- "provides" --> Dep2
    Dep2 -- "to" --> Node3
    
    Node2 -- "depends" --> Dep1
    Node3 -- "depends" --> Dep2
```

Each `Node` wraps a ResOperation and maintains:
- **adjacent_list**: Dependencies this node provides (forward edges)
- **adjacent_list_back**: Dependencies this node depends on (backward edges)
- **memory_ref**: Associated memory reference if this is a load/store
- **pack**: Pack this node belongs to
- **priority**: Scheduling priority

**Sources:** [rpython/jit/metainterp/optimizeopt/dependency.py:131-410](), [rpython/jit/metainterp/optimizeopt/dependency.py:537-833]()

### Memory References and Index Variables

Memory references track array access patterns:

```mermaid
graph LR
    MemRef["MemoryRef"]
    IndexVar["IndexVar<br/>coefficient*(var/divisor)+offset"]
    Array["array box"]
    
    MemRef --> IndexVar
    MemRef --> Array
```

An `IndexVar` represents a linear function of a loop variable:
- **var**: The base variable (e.g., loop index)
- **coefficient**: Multiplier
- **divisor**: Divisor
- **offset**: Constant offset

This allows the system to recognize patterns like `array[i]`, `array[i+1]`, `array[2*i]`, etc., and determine which are adjacent.

**Sources:** [rpython/jit/metainterp/optimizeopt/dependency.py:866-1088]()

## Pack Formation and Extension

### Pack and Pair Classes

A `Pack` represents a group of isomorphic operations that can be vectorized together:

| Attribute | Description |
|-----------|-------------|
| `operations` | List of Node objects representing operations to pack |
| `accumulator` | For reduction operations (sum, product, etc.) |
| `operator` | Operation type (e.g., '+' for INT_ADD) |
| `position` | Position in accumulation chain |

A `Pair` is a special Pack with exactly two operations, used during pack construction.

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:781-1032]()

### Pack Formation Process

```mermaid
graph TD
    FindAdj["find_adjacent_memory_refs()<br/>Find adjacent loads/stores"]
    InitPairs["Create initial Pairs<br/>for adjacent memory ops"]
    ExtendFwd["follow_def_uses()<br/>Follow forward def-use chains"]
    ExtendBwd["follow_use_defs()<br/>Follow backward use-def chains"]
    Combine["combine_packset()<br/>Merge Pairs into larger Packs"]
    Split["split_overloaded_packs()<br/>Split packs exceeding vector reg size"]
    
    FindAdj --> InitPairs
    InitPairs --> ExtendFwd
    ExtendFwd --> ExtendBwd
    ExtendBwd --> Combine
    Combine --> Split
```

The `extend_packset()` method iteratively grows packs by:
1. Following **forward dependencies** (`follow_def_uses`): If operations A and B are packed, and both produce results used by operations C and D respectively, try to pack C and D
2. Following **backward dependencies** (`follow_use_defs`): If operations A and B are packed, and both use results from operations E and F respectively, try to pack E and F

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:404-497]()

### Isomorphism Check

Two operations are isomorphic if they:
- Have the same opcode
- Have compatible types
- Have matching immediate operands (constants)
- Are not guards with different conditions

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:670-697]()

## Scheduling

Once packs are formed, the scheduler must emit operations in dependency-respecting order while inserting vector operations.

### SchedulerState

The base `SchedulerState` class provides generic scheduling:

| Attribute | Purpose |
|-----------|---------|
| `graph` | DependencyGraph to schedule |
| `oplist` | Output list of scheduled operations |
| `worklist` | Priority queue of ready-to-emit nodes |
| `seen` | Set of emitted operations |
| `delayed` | Operations that can be delayed until needed |
| `renamer` | Renamer to handle SSA variable renaming |

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:30-238]()

### VecScheduleState

`VecScheduleState` extends `SchedulerState` with vectorization-specific logic:

```mermaid
graph TD
    TryEmit["try_emit_or_delay()"]
    CheckPack{Is this node<br/>part of a pack?}
    EmitPack["Turn entire pack<br/>into vector operation"]
    EmitScalar["Emit scalar operation"]
    Unpack["ensure_args_unpacked()<br/>Unpack vector boxes if needed"]
    
    TryEmit --> CheckPack
    CheckPack -- Yes --> EmitPack
    CheckPack -- No --> EmitScalar
    EmitPack --> Unpack
    EmitScalar --> Unpack
```

Key responsibilities:
- **turn_into_vector()**: Converts a pack into a single vector operation
- **prepare_arguments()**: Ensures arguments are in vector form (packing or expanding scalars)
- **ensure_args_unpacked()**: Extracts scalar values from vectors when needed by non-vectorized operations
- **expand()**: Creates vector operations that broadcast scalar values

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:584-780]()

### Vector Operation Creation

When turning a pack into a vector operation, the system must handle several cases:

```mermaid
graph TD
    Pack["Pack of N operations"]
    PrepArgs["prepare_arguments()"]
    CheckArg{Argument type?}
    VecArg["Already vector<br/>Check alignment/size"]
    ScalarConst["Constant<br/>expand() - broadcast"]
    ScalarVar["Variable<br/>expand() - pack into vector"]
    CreateVecOp["VecOperation<br/>VecOperationNew"]
    
    Pack --> PrepArgs
    PrepArgs --> CheckArg
    CheckArg -- Vector --> VecArg
    CheckArg -- Constant --> ScalarConst
    CheckArg -- Variable --> ScalarVar
    VecArg --> CreateVecOp
    ScalarConst --> CreateVecOp
    ScalarVar --> CreateVecOp
```

The `expand()` function handles scalar arguments by:
1. Checking if expansion already exists (reuse)
2. For uniform values (same across pack): Create `vec_expand` operation
3. For heterogeneous values: Create `vec_pack` operations to assemble vector

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:322-583]()

## Vector Operations

The system generates several types of vector operations:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `VEC_LOAD_I/F` | Load multiple values | Load 4 floats from array |
| `VEC_STORE` | Store multiple values | Store 4 ints to array |
| `VEC_INT_ADD` | Vector arithmetic | Add two vectors element-wise |
| `VEC_FLOAT_MUL` | Vector arithmetic | Multiply two float vectors |
| `VEC_PACK` | Assemble vector | Pack 2 scalars into vector |
| `VEC_UNPACK` | Extract elements | Extract element from vector |
| `VEC_EXPAND` | Broadcast scalar | Replicate scalar to all lanes |
| `VEC_INT_SIGNEXT` | Type conversion | Sign-extend integers |
| `VEC_CAST_*` | Type casting | Cast float to int vectors |

**Sources:** [rpython/jit/metainterp/optimizeopt/schedule.py:322-583](), [rpython/jit/metainterp/resoperation.py]() (referenced)

## Cost Model

The `GenericCostModel` evaluates whether vectorization is profitable by tracking:

```mermaid
graph LR
    Savings["savings counter<br/>(starts at 0)"]
    PackBenefit["+benefit from packing<br/>N operations into 1"]
    UnpackCost["-cost of unpacking<br/>vector elements"]
    CastCost["-cost of type conversions"]
    PackCost["-cost of assembling vectors"]
    Decision{savings >= threshold?}
    
    Savings --> PackBenefit
    PackBenefit --> UnpackCost
    UnpackCost --> CastCost
    CastCost --> PackCost
    PackCost --> Decision
    Decision -- Yes --> Profitable
    Decision -- No --> NotProfitable
```

Key methods:
- `record_pack_savings()`: Adds benefit from vectorizing a pack
- `record_vector_unpack()`: Subtracts cost of extracting elements
- `record_vector_pack()`: Subtracts cost of building vectors
- `record_cast_int()`: Subtracts cost of type conversions
- `profitable()`: Returns whether `savings >= threshold`

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:601-658]()

## Guard Strengthening

The `GuardStrengthenOpt` optimization strengthens or eliminates guards in vectorized loops:

```mermaid
graph TD
    Collect["collect_guard_information()"]
    Guards["Guards on same variable"]
    Compare{Does guard A<br/>imply guard B?}
    Strengthen["Replace B with A<br/>Mark B as not emitted"]
    Keep["Keep both guards"]
    Eliminate["eliminate_guards()<br/>Emit strengthened guards only"]
    
    Collect --> Guards
    Guards --> Compare
    Compare -- Yes --> Strengthen
    Compare -- No --> Keep
    Strengthen --> Eliminate
    Keep --> Eliminate
```

For example:
- If `guard(i < 10)` appears before `guard(i < 20)`, the second is implied by the first
- If `guard(i >= 5)` and `guard(i >= 10)` both exist, strengthen to `guard(i >= 10)`

This reduces the number of guard checks in vectorized code.

**Sources:** [rpython/jit/metainterp/optimizeopt/guard.py:165-302]()

## Loop Unrolling

Before vectorization, the loop is unrolled to create multiple iterations in the trace:

```mermaid
graph LR
    Original["Original loop:<br/>label(i)<br/>body<br/>jump(i+1)"]
    Unroll["unroll_loop_iterations(N)"]
    Unrolled["Unrolled N times:<br/>label(i)<br/>body<br/>body'<br/>body''<br/>jump(i+N)"]
    
    Original --> Unroll
    Unroll --> Unrolled
```

The unroll factor is calculated based on:
- Vector register size (e.g., 16 bytes for SSE)
- Smallest type size in loop (e.g., 4 bytes for float)
- Unroll factor = `vec_reg_size / smallest_type_size - 1`

For example, with 16-byte vectors and 4-byte floats: unroll factor = 16/4 - 1 = 3 (creating 4 total iterations).

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:273-357]()

## Architecture Support

The vectorization system is designed to support multiple CPU architectures:

| Architecture | Vector Extension | Register Size | Test File |
|--------------|------------------|---------------|-----------|
| x86/x86-64 | SSE/AVX | 16-32 bytes | test_x86vector.py |
| PowerPC | VSX | 16 bytes | test_ppcvector.py |
| s390x | SIMD | 16 bytes | test_zarchvector.py |

Each backend provides a `vector_ext` object that defines:
- `vec_size()`: Size of vector registers
- `get_operation_restriction()`: Returns restrictions for vector operations
- Supported operations and type combinations

**Sources:** [rpython/jit/backend/x86/test/test_x86vector.py:1-170](), [rpython/jit/backend/ppc/test/test_ppcvector.py:1-31](), [rpython/jit/backend/zarch/test/test_zarchvector.py:1-27]()

## Example Transformation

Consider a simple loop that adds two arrays:

**Input trace (unrolled):**
```
f10 = raw_load_f(p0, i0, descr=double)
f11 = raw_load_f(p1, i0, descr=double)
f12 = float_add(f10, f11)
raw_store(p2, i0, f12, descr=double)
f13 = raw_load_f(p0, i1, descr=double)
f14 = raw_load_f(p1, i1, descr=double)
f15 = float_add(f13, f14)
raw_store(p2, i1, f15, descr=double)
```

**After vectorization:**
```
v10[2xf64] = vec_load_f(p0, i0, 1, 0, descr=double)
v11[2xf64] = vec_load_f(p1, i0, 1, 0, descr=double)
v12[2xf64] = vec_float_add(v10[2xf64], v11[2xf64])
vec_store(p2, i0, v12[2xf64], 1, 0, descr=double)
```

This transforms 8 scalar operations into 4 vector operations, potentially doubling throughput.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_vecopt.py:626-653]()

## Key Data Structures Summary

```mermaid
classDiagram
    class VectorizingOptimizer {
        +PackSet packset
        +CPU cpu
        +run_optimization()
        +unroll_loop_iterations()
        +find_adjacent_memory_refs()
    }
    
    class PackSet {
        +list~Pack~ packs
        +add_pack()
        +combine()
        +split_overloaded_packs()
    }
    
    class Pack {
        +list~Node~ operations
        +numops()
        +leftmost()
        +rightmost()
    }
    
    class DependencyGraph {
        +list~Node~ nodes
        +dict memory_refs
        +build_dependencies()
    }
    
    class VecScheduleState {
        +DependencyGraph graph
        +PackSet packset
        +CostModel costmodel
        +schedule()
    }
    
    class Node {
        +ResOperation op
        +Pack pack
        +list adjacent_list
        +MemoryRef memory_ref
    }
    
    VectorizingOptimizer --> PackSet
    VectorizingOptimizer --> DependencyGraph
    VectorizingOptimizer --> VecScheduleState
    PackSet --> Pack
    Pack --> Node
    DependencyGraph --> Node
    VecScheduleState --> DependencyGraph
    VecScheduleState --> PackSet
```

**Sources:** [rpython/jit/metainterp/optimizeopt/vector.py:207-522](), [rpython/jit/metainterp/optimizeopt/schedule.py:30-1032](), [rpython/jit/metainterp/optimizeopt/dependency.py:131-833]()

---

