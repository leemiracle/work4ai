<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 13 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/programming_guides/instructions.md](docs/programming_guides/instructions.md)
- [examples/gemm/example_gemm_autotune_early_stop.py](examples/gemm/example_gemm_autotune_early_stop.py)
- [src/layout/layout.cc](src/layout/layout.cc)
- [src/layout/layout.h](src/layout/layout.h)
- [src/op/builtin.cc](src/op/builtin.cc)
- [src/op/builtin.h](src/op/builtin.h)
- [src/op/parallel.cc](src/op/parallel.cc)
- [src/op/parallel.h](src/op/parallel.h)
- [src/transform/merge_shared_memory_allocations.cc](src/transform/merge_shared_memory_allocations.cc)
- [testing/python/kernel/test_tilelang_kernel_gemm.py](testing/python/kernel/test_tilelang_kernel_gemm.py)
- [testing/python/language/test_tilelang_language_warp_vote.py](testing/python/language/test_tilelang_language_warp_vote.py)
- [testing/python/layout/test_tilelang_layout_equal.py](testing/python/layout/test_tilelang_layout_equal.py)
- [testing/python/layout/test_tilelang_layout_expand.py](testing/python/layout/test_tilelang_layout_expand.py)
- [testing/python/layout/test_tilelang_layout_inference.py](testing/python/layout/test_tilelang_layout_inference.py)
- [testing/python/layout/test_tilelang_layout_repeat.py](testing/python/layout/test_tilelang_layout_repeat.py)
- [testing/python/transform/test_tilelang_transform_layout_inference.py](testing/python/transform/test_tilelang_transform_layout_inference.py)
- [tilelang/__init__.py](tilelang/__init__.py)
- [tilelang/autotuner/param.py](tilelang/autotuner/param.py)
- [tilelang/autotuner/tuner.py](tilelang/autotuner/tuner.py)
- [tilelang/cache/__init__.py](tilelang/cache/__init__.py)
- [tilelang/cache/kernel_cache.py](tilelang/cache/kernel_cache.py)
- [tilelang/env.py](tilelang/env.py)
- [tilelang/jit/__init__.py](tilelang/jit/__init__.py)
- [tilelang/jit/kernel.py](tilelang/jit/kernel.py)
- [tilelang/language/__init__.py](tilelang/language/__init__.py)
- [tilelang/language/builtin.py](tilelang/language/builtin.py)
- [tilelang/layout/__init__.py](tilelang/layout/__init__.py)
- [tilelang/layout/fragment.py](tilelang/layout/fragment.py)
- [tilelang/layout/layout.py](tilelang/layout/layout.py)
- [tilelang/layout/swizzle.py](tilelang/layout/swizzle.py)
- [tilelang/transform/__init__.py](tilelang/transform/__init__.py)
- [tilelang/transform/pass_config.py](tilelang/transform/pass_config.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout TileLang. It serves as a technical reference for engineers onboarding to the codebase.

---

## Hardware & Architecture Concepts

### TMA (Tensor Memory Accelerator)
A hardware feature introduced in NVIDIA's Hopper architecture (SM90+) enabling asynchronous, multi-dimensional DMA copies between global and shared memory without consuming CUDA cores. TileLang’s compiler lowers high-level `T.copy()` intrinsics to TMA in supported targets, managing descriptor initialization and bulk copy scheduling. Backend passes enable async commit/wait using memory barriers (`MBarrier`) and parity tracking. The pass config key `"tl.disable_tma_lower"` can disable this lowering temporarily.

Sources: [src/op/builtin.h:21-30](), [src/op/builtin.cc:92-101](), [tilelang/transform/pass_config.py:141-146]()

### WGMMA (Warpgroup Matrix Multiply-Accumulate)
A set of matrix instructions for Hopper architectures that perform MMA operations at the warpgroup level (128 threads) rather than a single warp. TileLang exposes intrinsics and lowering hooks for WGMMA. The `wait_wgmma` intrinsic helps synchronize after WGMMA operations to ensure correctness.

Sources: [src/op/builtin.h:127-131](), [src/op/builtin.cc:127-131]()

### TCGEN05 / TCGEN05MMA
Abbreviations referring to Tensor Core Generation 5 instructions introduced with NVIDIA Blackwell (SM100). TileLang contains gemm lowering and descriptor formation specific to TCGEN05 MMA usages, including alignment requirements for TMEM storage.

Sources: [src/op/builtin.h:127-131]()

### SASS
The low-level NVIDIA GPU assembly language (Streaming Assembler). TileLang exposes pass configs such as `tl.ptxas_register_usage_level` to control PTX assembler (ptxas) optimization aggressiveness and registers used, aiding fine performance tuning.

Sources: [tilelang/transform/pass_config.py:86-91]()

### TMEM (Tensor Memory)
A specialized memory space introduced on SM100 GPUs to store matrix operands and accumulated results at the hardware level. TileLang manages TMEM layouts and alignment constraints in gemm lowering and layout inference, especially for `tcgen05` operations requiring packed 16-byte alignments.

### LDG / STG
Acronyms for Load Global and Store Global memory instructions. TileLang emits these as intrinsics (`__ldg`, `tl.ldg`, `tl.stg`) for optimized memory accesses, including vectorized 256-bit variants unless disabled with configs like `"tl.disable_vectorize_256"`. The explicit `T.__ldg` intrinsic loads through the CUDA read-only data cache.

Sources: [tilelang/language/builtin.py:49-76](), [tilelang/transform/pass_config.py:147-152]()

### Fence Proxy
A mechanism for memory ordering where writes to one memory proxy (such as TMA descriptors) must be visible before another proxy uses them. TileLang models this via explicit memory barriers, parity expressions (`tl.pipeline_mbar_phase_expr`), and fence injection passes.

Sources: [src/op/builtin.h:29-55]()

### Cluster (CTA)
A group of thread block clusters (e.g., SM90+ hardware clusters) enabling global-level synchronization and multi-block memory multicast. TileLang supports this via pipeline planning and pass infrastructure to coordinate launches and memory barriers.

Sources: [tilelang/transform/__init__.py:204-239]()

### AutoDD (Automatic Delta Debugging)
A specialized program reducer/debugger tool integrated with TileLang for minimizing failing kernel IR cases. It detects when running as `python -m tilelang.autodd` and adapts runtime behavior accordingly, leveraged during development.

Sources: [tilelang/env.py:124-137]()

### BlockScaled / MX-FP8 / NVfp4
Data type and format variants supported in hardware and TileLang:
- **BlockScaled**: A scaled fixed-point representation where each matrix block can have a scale factor.
- **MX-FP8**: A mixed-precision FP8 floating format using block-scaled layouts.
- **NVfp4**: A 4-bit NVIDIA floating format with specific block scaling capabilities.

These are exposed in the language frontend (e.g., `gemm_blockscaled`) and require specialized layout inference and lowering logic.

Sources: [tilelang/language/__init__.py:23-23]()

### IKET / HISA / KDA / DSA

- **IKET**: An integrated CUDA timeline profiling tool assisting kernel execution analysis.
- **HISA**: Hierarchical Sparse Attention indexer system within TileLang for sparse attention kernels.
- **KDA**: Kernel-level Data Analysis or specialized sparse attention kernel types.
- **DSA**: Dynamic Sparse Attention or Deformable Sparse Attention, a kernel style supporting sparse inputs efficiently.

Sources: [tilelang/env.py:65-67]()

---

## Memory & Layout System

### Fragment
A low-level register-level distribution of a tile across threads. Unlike a `Layout`, which describes overall memory arrangement and tiling, a `Fragment` defines the per-thread sub-tile ownership. Used during layout inference and lowering for reductions and MMA operations.

Sources: [src/layout/layout.cc:34-120]()

### Swizzle
A bitwise address transformation technique applied to shared memory addresses to avoid bank conflicts. TileLang implements XOR-based swizzle patterns (`quarter`, `half`, `full` bank swizzles) to optimize shared memory layouts, annotated via the `"tl.smem_alignment_map"` pass config.

Sources: [src/layout/layout.cc:50-120](), [src/op/builtin.h:60-60]()

### MBarrier (Memory Barrier)
A hardware synchronization primitive (especially on SM90+ GPUs) coordinating asynchronous execution and memory effects. TileLang tracks the barrier's parity and phase using annotations and uses intrinsics like `mbarrier_wait_parity` and `mbarrier_expect_tx` to generate synchronization code.

Sources: [src/op/builtin.h:28-55](), [src/op/builtin.cc:92-101]()

### LayoutReducer
An internal utility used during reducing operations to compute the output layout after a reduction along certain dimensions. It ensures proper propagation of tiling and fragmentation properties across operators.

Sources: [src/layout/layout.cc:140-177]()

---

## Compiler Entities & IR

### TileOperator
The base abstraction class for TileLang high-level operations that carry computational semantic intent before lowering to backend IR. Examples include `Copy`, `Gemm`, and `ParallelOp`. The TileOperator interface supports cloning and layout inference.

Sources: [src/op/parallel.h:39-39]()

### InferLevel
Enum used during layout inference to indicate the strictness and confidence of layout assignments (`kStrict`, `kCommon`, `kFree`). Controls the propagation of layout constraints during operator layout inference and fusion.

Sources: [src/layout/layout.cc:34-120]()

### PassConfigKey
An enumeration of string constants used for configuring compilation passes via TVM’s `PassContext`. Keys control backend toggles such as `tl.enable_fast_math`, `tl.emit_line_directives`, or disabling optimizations like `tl.disable_tma_lower`. They are essential for controlling compiler behavior across backends.

Sources: [tilelang/transform/pass_config.py:10-120](), [src/op/builtin.cc:17-46]()

### BufferUseDefCollector
A compiler IR visitor/traversal utility built to identify where buffers are defined and used within TileLang programs. It is critical for analyses like buffer aliasing, dependency graphs, and proper synchronization insertion.

Sources: [src/op/parallel.cc:144-156]()

### PlanLoopPartition
Logic or algorithm to partition loops’ iteration spaces among threads or vector lanes, typically guided by data layouts or fragment vector sizes. Used in passes like `LowerTileOp` and parallel lowering to optimize memory and compute efficiency.

Sources: [src/op/parallel.cc:75-121]()

### LowerArgs
A structured argument object holding lowering info such as target, thread binding extents, layout map, and analysis context. Passed down during operator lowering (e.g., in `LowerNormalCopy` or `LowerCopyForTarget`) to track compilation state and produce efficient IR.

Sources: [src/op/parallel.cc:36-47]()

---

## System Architecture Diagrams

### From DSL to Code Generation

Bridging Natural Language Space (user intent and DSL kernels) to Code Entity Space (internal TileLang classes and passes):

```mermaid
graph TD
    UserKernelDefinition["UserKernelDefinition"] --> PrimFunc["PrimFunc (tilelang.language.eager.builder.PrimFunc)"]
    PrimFunc --> JITKernel["JITKernel (tilelang.jit.kernel.JITKernel)"]
    MemoryAllocation["MemoryAllocation"] --> alloc_shared["alloc_shared (tilelang.language.common.alloc_shared)"]
    Computation["Computation"] --> gemm["gemm (tilelang.language.gemm)"]
    gemm --> LowerTileOp["LowerTileOp (tilelang.transform.LowerTileOp)"]
    LowerTileOp --> LayoutInference["LayoutInference (tilelang.transform.LayoutInference)"]
    LayoutInference --> BackendContext["BackendContext (tilelang.backend.module.BackendContext)"]
    BackendContext --> CompiledArtifact["CompiledArtifact (tilelang.engine.param.CompiledArtifact)"]
```

Sources: [tilelang/jit/__init__.py:94-174](), [tilelang/transform/__init__.py:30-49](), [tilelang/cache/kernel_cache.py:23-24]()

### Compilation Pipeline Data Flow

Internal component interaction through the compilation and execution pipeline:

```mermaid
graph LR
    PrimFunc["PrimFunc"] --> LayoutInference["LayoutInference (tilelang.transform.LayoutInference)"]
    LayoutInference --> LowerTileOp["LowerTileOp (tilelang.transform.LowerTileOp)"]
    LowerTileOp --> PipelinePlanning["PipelinePlanning (tilelang.transform.PipelinePlanning)"]
    PipelinePlanning --> InjectSoftwarePipeline["InjectSoftwarePipeline (tilelang.transform.InjectSoftwarePipeline)"]
    InjectSoftwarePipeline --> KernelCache["KernelCache (tilelang.cache.kernel_cache.KernelCache)"]
    KernelCache --> JITKernel["JITKernel (tilelang.jit.kernel.JITKernel)"]
    JITKernel --> BackendContext["BackendContext (tilelang.backend.module.BackendContext)"]
```

Sources: [tilelang/transform/__init__.py:19-60](), [tilelang/cache/kernel_cache.py:35-58]()

---

## JIT & Execution Terms

### JITKernel
The runtime object representing a compiled TileLang kernel. It manages the lifetime of the compiled module, kernel parameter metadata, and exposes a callable PyTorch-compatible interface. Creation and invocation are done via the `compile()` function and the `JITKernel` class.

Sources: [tilelang/jit/__init__.py:92-174](), [tilelang/jit/kernel.py:41-150]()

### CompiledArtifact
A data bundle consisting of compiled device and host code, kernel parameters, and optionally resource usage metadata. Used inside `JITKernel` to represent the persistent form of a compiled kernel.

Sources: [tilelang/jit/kernel.py:11-12](), [tilelang/cache/kernel_cache.py:24-42]()

### AutotuneResult
Stores performance metrics, configurations, and timing information produced during automatic tuning of kernels. Used by the autotuner to select the best kernel variant.

Sources: [tilelang/autotuner/tuner.py:1-50]()

### BackendModule / BackendContext / ExecutionBackendSpec
- **BackendModule**: Handles target-specific code generation and linking.
- **BackendContext**: Created during compilation to hold backend state, target info, and execution backend specifics.
- **ExecutionBackendSpec**: Describes the selected execution backend such as `"tvm_ffi"`, `"cython"`, or `"nvrtc"`.

`BackendContext` and `ExecutionBackendSpec` are initialized in compiler infrastructure and used by `JITKernel` to configure compilation and runtime execution.

Sources: [tilelang/cache/kernel_cache.py:23-24](), [tilelang/jit/kernel.py:113-121]()

### Carver / Roller
Components of the BitBLAS autotuning infrastructure integrated into TileLang. Carver is responsible for exploring and generating candidate configurations, while Roller evaluates and measures kernel performance.

---

### Tabular Definitions of Selected Terms

| Term | Definition | Code References |
|------|------------|-----------------|
| WarpSpecialization | Optimization splitting threads into Producer (data load) and Consumer (compute) groups; can be disabled by `tl.disable_warp_specialized` pass config. | [tilelang/transform/pass_config.py:73-75]() |
| CopyInst | Hardware-level copy instructions (e.g., `ptx_cp_async` intrinsic) used in async memory transfer lowering. | [src/op/builtin.cc:107-111]() |
| GemmInst | Hardware MMA instructions (including WGMMA, TCGEN05); interfaces to select instructions based on target for `tl.gemm`. | [src/op/builtin.cc:127-131]() |
| PassConfigKey | String enumeration keys for customizing compiler passes and lowering behavior in the TileLang PassContext. | [tilelang/transform/pass_config.py:10-120]() |
| KernelParam | Kernel argument metadata used to generate and pass parameters to compiled kernels at runtime. | [tilelang/cache/kernel_cache.py:24-27]() |
| LowerArgs | Bundle of arguments passed to lowering functions including target info and layout maps. | [src/op/parallel.cc:36-47]() |

---

## References by File

- **Backend-neutral intrinsics & pass configs:** `src/op/builtin.h` (lines 20-130), `src/op/builtin.cc` (lines 10-150)
- **GEMM operation and WGMMA/TCGEN05 lowering:** `src/op/builtin.h` (lines 127-131)
- **Layout and Fragment utilities:** `src/layout/layout.cc` (lines 30-180)
- **TileLang pass configs:** `tilelang/transform/pass_config.py` (lines 10-120)
- **Pass pipeline and transforms:** `tilelang/transform/__init__.py` (lines 18-60)
- **JIT compilation and kernel runtime:** `tilelang/jit/__init__.py` (lines 90-174), `tilelang/jit/kernel.py` (lines 40-150)
- **Language intrinsics and builtin ops:** `tilelang/language/builtin.py` (lines 1-170)
- **Kernel caching and backend contexts:** `tilelang/cache/kernel_cache.py` (lines 10-60), (lines 140-180)
- **Environment and tools:** `tilelang/env.py` (lines 120-140)
- **TileLang main language facade:** `tilelang/language/__init__.py` (lines 10-30)

---

This glossary serves as a technical lookup to quickly understand the TileLang domain concepts and major code entities with direct code references for follow-up deep dives.