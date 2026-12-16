<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 3 TileLang Language Reference · fetched 2026-11-17 -->

# TileLang Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/programming_guides/instructions.md](docs/programming_guides/instructions.md)
- [docs/programming_guides/language_basics.md](docs/programming_guides/language_basics.md)
- [examples/dsa_sparse_finetune/indexer_topk_reducesum.py](examples/dsa_sparse_finetune/indexer_topk_reducesum.py)
- [src/op/builtin.cc](src/op/builtin.cc)
- [src/op/builtin.h](src/op/builtin.h)
- [src/transform/merge_shared_memory_allocations.cc](src/transform/merge_shared_memory_allocations.cc)
- [testing/python/autotune/test_tilelang_autotune_eager_mode.py](testing/python/autotune/test_tilelang_autotune_eager_mode.py)
- [testing/python/autotune/test_tilelang_autotune_with_inputs.py](testing/python/autotune/test_tilelang_autotune_with_inputs.py)
- [testing/python/components/test_storage_rewrite_detect_inplace.py](testing/python/components/test_storage_rewrite_detect_inplace.py)
- [testing/python/components/test_tilelang_pass_config_disable_tma_lower.py](testing/python/components/test_tilelang_pass_config_disable_tma_lower.py)
- [testing/python/issue/test_tilelang_issue_1008.py](testing/python/issue/test_tilelang_issue_1008.py)
- [testing/python/issue/test_tilelang_issue_1237.py](testing/python/issue/test_tilelang_issue_1237.py)
- [testing/python/kernel/test_tilelang_kernel_gemm.py](testing/python/kernel/test_tilelang_kernel_gemm.py)
- [testing/python/language/test_tilelang_language_annot.py](testing/python/language/test_tilelang_language_annot.py)
- [testing/python/language/test_tilelang_language_int64.py](testing/python/language/test_tilelang_language_int64.py)
- [testing/python/language/test_tilelang_language_warp_vote.py](testing/python/language/test_tilelang_language_warp_vote.py)
- [testing/python/runtime/test_tilelang_runtime_dynamic_shared_memory.py](testing/python/runtime/test_tilelang_runtime_dynamic_shared_memory.py)
- [tilelang/cuda/language/random.py](tilelang/cuda/language/random.py)
- [tilelang/language/__init__.py](tilelang/language/__init__.py)
- [tilelang/language/builtin.py](tilelang/language/builtin.py)
- [tilelang/language/common.py](tilelang/language/common.py)
- [tilelang/language/symbolics.py](tilelang/language/symbolics.py)
- [tilelang/transform/__init__.py](tilelang/transform/__init__.py)
- [tilelang/transform/pass_config.py](tilelang/transform/pass_config.py)

</details>



This document provides a comprehensive overview of the TileLang Domain-Specific Language (DSL) syntax, constructs, and organization. TileLang is a Python-embedded DSL designed for high-performance GPU and CPU kernel development, extending TVM's TIR scripting capabilities [tilelang/language/__init__.py:1-7]() to express tile-based computations.

**Scope**: As a parent page, this document outlines the major language areas and links to detailed child pages for each sub-topic. For deep technical specifications, grammar rules, and builder internals, consult the corresponding child sections below.

---

## Overview of Language Areas

TileLang exposes its functionality through the `tilelang.language` facade (commonly aliased as `T`) [tilelang/language/__init__.py:1-12](). The language covers core structuring primitives, memory management, computation operators, control flow, hardware intrinsics, type management, and layout annotations.

### Natural Language to Code Entity Mapping for Core Language Areas

```mermaid
graph TB
subgraph "Natural Language Space"
    NCore["Kernel Definition"]
    NMem["Shared Memory Allocation"]
    NComp["Matrix Multiplication"]
    NLoop["Loop Scheduling & Control"]
    NIntrinsics["Hardware Intrinsics & Barriers"]
    NTypeSys["Type & Data Types"]
    NLayout["Layout & Swizzling"]
end
subgraph "Code Entity Space"
    ECore["Kernel<br/>tilelang/cuda/language/__init__.py"]
    EMem["alloc_shared, alloc_fragment<br/>tilelang/language/common.py"]
    EComp["gemm, copy, reduce_*<br/>tilelang/language/common.py"]
    ELoop["Parallel, Pipelined, serial, unroll<br/>tilelang/language/common.py"]
    EIntrinsics["access_ptr, mbarrier APIs<br/>src/op/builtin.cc & tilelang/language/common.py"]
    ETypeSys["dtype system, float8, bfloat16<br/>tilelang/language/builtin.py"]
    ELayout["Layout, Fragment, swizzle<br/>tilelang/language/common.py"]
end
NCore --> ECore
NMem --> EMem
NComp --> EComp
NLoop --> ELoop
NIntrinsics --> EIntrinsics
NTypeSys --> ETypeSys
NLayout --> ELayout
```

Sources: [tilelang/language/__init__.py:11-29](), [tilelang/language/common.py:43-237](), [src/op/builtin.cc:1-166](), [tilelang/language/builtin.py:1-170]()

---

## 3.1 Core Language Constructs

TileLang programs are structured using fundamental constructs such as `T.prim_func` for device-function definition, and `T.Kernel` which declares a thread/block grid launch nest [tilelang/language/__init__.py:11-18](). These form the backbone of kernel generation.

The language supports symbolic shapes and parameterization via standard Python expressions and builder hooks. Both eager JIT builder mode and lazy AST-building modes are supported for IR construction [docs/programming_guides/language_basics.md:3-182](), [tilelang/language/builtin.py:16-46]().

For detailed syntax, grammar rules, and usage patterns, see [Core Language Constructs](#3.1).

Sources: [tilelang/language/__init__.py:11-18](), [docs/programming_guides/language_basics.md:3-182](), [tilelang/language/builtin.py:16-46]()

---

## 3.2 Memory Management and Buffer Types

Memory in TileLang is explicitly managed with clear hardware memory scope distinctions: global DRAM, shared memory, thread-local fragments, and scalars. Core abstractions include `T.Tensor` and `T.Buffer` to represent data with shapes and storage scopes. Memory allocation functions like `alloc_shared`, `alloc_fragment`, and `alloc_local` map to respective device memories, critical for performance and correctness [tilelang/language/common.py:60-69]().

Explicit allocation and reuse, along with aliasing control, ensure efficient kernel memory layouts across execution phases.

For comprehensive details on memory scopes and allocation APIs, see [Memory Management and Buffer Types](#3.2).

Sources: [tilelang/language/common.py:60-69]()

---

## 3.3 Computation Primitives

TileLang provides high-level compute operators to abstract complex instructions into expressive DSL forms:

- `T.gemm`: high-performance matrix multiply with options for transpose and block scaling.
- `T.copy`: copies between memory scopes, supporting broadcasting and asynchronous variants.
- `T.reduce_*`: reductions like sum, max, min, absmax, and bitwise operations.
- `T.fill` / `T.clear`: tensor and pattern initialization helpers.

These primitives are lowered into efficient hardware instructions including Tensor Cores, Warp MMA, and other device-specific intrinsics [tilelang/language/common.py:71-105]().

For full operator signatures, semantics, and examples, refer to [Computation Primitives](#3.3).

Sources: [tilelang/language/common.py:71-105]()

---

## 3.4 Loop Constructs and Control Flow

Loops and parallelism are expressed with constructs that map cleanly to physical threads or processors:

- `T.serial`: classical sequential for-loop.
- `T.unroll`: unrolled loop directives.
- `T.Parallel`: nested parallel loops for data-parallelism.
- `T.Pipelined`: software pipelining for overlapped compute and data movement.
- `T.vectorized`: vectorization hints for memory access.

These loop constructs support annotations for scheduling and hardware mapping, enabling loop fusion, partitioning, and vectorization passes during compilation [tilelang/language/common.py:21-31]().

For detailed control flow constructs and annotation usage, see [Loop Constructs and Control Flow](#3.4).

Sources: [tilelang/language/common.py:21-31]()

---

## 3.5 Built-in Intrinsics and Hardware Primitives

TileLang integrates backend-neutral built-in intrinsics to control low-level device capabilities such as:

- Explicit `access_ptr` for memory address acquisition and synchronization.
- Barrier synchronization intrinsics like `mbarrier_wait_parity` and `mbarrier_expect_tx`.
- Warp-level vote and shuffle operations (`ballot`, `shfl_sync`, `activemask`).
- CUDA/ROCm hardware-specific instructions such as `ptx_stmatrix`, `tma_load`, and `cp.async`.

Additionally, the language and compilation pipeline use extensive pass configuration flags (`PassConfigKey`) to guide lowering, optimization, and debugging [src/op/builtin.cc:10-166](), [tilelang/transform/pass_config.py:10-158]().

### Intrinsics and Pass Config Integration

```mermaid
graph TB
subgraph "Natural Language Space"
    NBuiltin["Atomic Add / Barrier / Shuffle"]
    NPassConfig["Pass Configurations"]
end
subgraph "Code Entity Space"
    EBuiltin["atomic_add(), access_ptr(), sync_threads()<br/>tilelang/language/common.py & builtin.cc"]
    EPassConfig["PassConfigKey Enum<br/>tilelang/transform/pass_config.py"]
end
NBuiltin --> EBuiltin
NPassConfig --> EPassConfig
```

Sources: [src/op/builtin.cc:1-166](), [tilelang/language/common.py:123-142](), [tilelang/transform/pass_config.py:10-158]()

For low-level intrinsic details and synchronization usage, see [Built-in Intrinsics and Hardware Primitives](#3.5).

---

## 3.6 Type System and Data Types

TileLang builds on TVM's type system, supporting standard scalar types and extended formats required for specialized hardware:

- Standard types: `int8`, `int32`, `float16`, `float32`.
- Custom types: `float8` variants (E2M1, E4M3), `bfloat16`, and experimental low-bit types like `fp4`.
- Automatic conversion utilities across Python, NumPy, PyTorch, and TVM types.

Type promotion, casting, and storage rules are carefully implemented to maintain correctness and optimize kernel efficiency [tilelang/language/builtin.py:10-11](), [tilelang/language/builtin.py:78-100]().

For type conversion details and custom data types, see [Type System and Data Types](#3.6).

Sources: [tilelang/language/builtin.py:10-11](), [tilelang/language/builtin.py:78-100]()

---

## 3.7 Layout Annotations and Swizzling

TileLang's layout system allows users to precisely control how multidimensional data maps to linear memory and registers:

- `Layout` and `Fragment` classes define memory layouts and tile fragments.
- Swizzle patterns (e.g., XOR permutations for bank conflict avoidance) optimize shared memory usage.
- APIs support user annotations to propagate layouts through the kernel pipeline.

This layout system is integral to performance tuning, enabling sophisticated hardware-specific data access patterns [tilelang/language/common.py:19-20]().

For an in-depth look at layout inference, swizzle patterns, and user annotations, see [Layout Annotations and Swizzling](#3.7).

Sources: [tilelang/language/common.py:19-20]()

---

This completes the high-level view of TileLang language areas. For detailed language grammar, constructs, and idiomatic usage, navigate to the respective child pages:

- [Core Language Constructs](#3.1)  
- [Memory Management and Buffer Types](#3.2)  
- [Computation Primitives](#3.3)  
- [Loop Constructs and Control Flow](#3.4)  
- [Built-in Intrinsics and Hardware Primitives](#3.5)  
- [Type System and Data Types](#3.6)  
- [Layout Annotations and Swizzling](#3.7)  

Each child page elaborates on the syntax, semantics, and usage examples crucial for building efficient kernels with TileLang.

---

**End of Language Reference**

Sources:  
[tilelang/language/__init__.py:1-18]()  
[tilelang/language/common.py:1-237]()  
[src/op/builtin.cc:1-166]()  
[tilelang/language/builtin.py:1-170]()  
[tilelang/transform/pass_config.py:10-158]()  
[docs/programming_guides/language_basics.md:3-182]()

---

