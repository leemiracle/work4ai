<!-- source: DeepWiki mcp.deepwiki.com · repo tile-ai/tilelang · page 10 Examples and Use Cases · fetched 2026-11-17 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gemm/example_gemm.py](examples/gemm/example_gemm.py)
- [examples/gemm/example_gemm_autotune.py](examples/gemm/example_gemm_autotune.py)
- [testing/python/autotune/test_tilelang_autotune.py](testing/python/autotune/test_tilelang_autotune.py)
- [testing/python/jit/test_tilelang_jit_gemm.py](testing/python/jit/test_tilelang_jit_gemm.py)
- [testing/python/language/test_tilelang_language_alias.py](testing/python/language/test_tilelang_language_alias.py)
- [testing/python/language/test_tilelang_language_clear.py](testing/python/language/test_tilelang_language_clear.py)
- [testing/python/language/test_tilelang_language_mask_op.py](testing/python/language/test_tilelang_language_mask_op.py)
- [testing/python/transform/test_tilelang_transform_legalize_vectorized_loop.py](testing/python/transform/test_tilelang_transform_legalize_vectorized_loop.py)

</details>



This page provides practical examples demonstrating TileLang's capabilities for GPU and CPU kernel development. Examples range from basic matrix multiplication and auto-tuning to complex attention mechanisms like DeepSeek MLA and specialized quantization kernels, showcasing the language's expressiveness and performance optimization features.

**Purpose:** Practical examples demonstrating TileLang usage patterns, linking to child pages for each category.  
**Page type:** This is a PARENT page. It provides high-level overviews and links to child pages for technical details.

---

## Example Repository Structure

TileLang organizes its examples into categories reflecting varying complexity and optimization focus:

| Category                  | Directory                     | Description                              | Key Features Demonstrated                           |
|---------------------------|-------------------------------|------------------------------------------|----------------------------------------------------|
| **Basic Operations**       | `examples/gemm/`               | Matrix multiplication kernels            | `T.gemm`, `T.copy`, `T.Pipelined`, `T.alloc_shared` [examples/gemm/example_gemm.py:6-26]() |
| **Advanced Optimization** | `examples/warp_specialize/` (part of advanced patterns) | Software pipelining, warp specialization | `T.Pipelined`, warp-specialized kernels, TMA usage [examples/gemm/example_gemm.py:19-22]() |
| **Attention and LLM Kernels** | `examples/flash_attention/`, `examples/deepseek_mla/` | Attention mechanisms, Flash Attention, DeepSeek MLA | Online softmax fusion, GQA, split-K decoding |
| **Quantization and Sparse Ops**  | `examples/dequantize_gemm/`, `examples/blocksparse_attention/` | Quantized GEMM, sparse and fine-grained kernels | INT4/FP8 dequantization, fused MoE, sparse blocks |

Sources: [examples/gemm/example_gemm.py:6-26](), [examples/gemm/example_gemm_autotune.py:128-153]()

---

## Kernel Development Workflow

The kernel development process in TileLang transitions from natural language specifications to concrete code entities and optimization routines. Below is a high-level workflow bridging typical developer tasks to key TileLang code constructs and classes:

### Workflow to Code Entity Mapping

```mermaid
graph TD
    NL["NaturalLanguageKernelSpec"] --> Write["WriteKernel: matmul() with @tilelang.jit"]
    Write --> Mem["MemoryManagement: T.alloc_shared, T.alloc_fragment"]
    Mem --> Compile["CompileKernel: compile()"]
    Compile --> Test["TestCorrectness: assert_allclose()"]
    Test --> Correct{"IsResultCorrect"}
    Correct -- No --> Debug["Debug with get_kernel_source()"]
    Debug --> Mem
    Correct -- Yes --> Profile["ProfilePerformance: profiler.do_bench()"]
    Profile --> Optimize{"NeedOptimization"}
    Optimize -- Yes --> Strategy["SelectOptimizationStrategy"]
    Strategy --> Manual["Manual: T.Pipelined, T.use_swizzle"]
    Strategy --> Auto["AutoTuning: AutoTuner.from_kernel()"]
    Manual --> ReTest["ReTestCorrectness"]
    Auto --> ReTest
    ReTest --> Profile
    Optimize -- No --> Deploy["DeployCompiledArtifact"]
```

This workflow maps developer intents to TileLang-specific language features, compilation steps, and performance tuning tools.

Sources: [examples/gemm/example_gemm.py:5-57](), [examples/gemm/example_gemm_autotune.py:155-168]()

---

## Matrix Multiplication and Optimization

Matrix multiplication (GEMM) kernels are foundational to TileLang's example suite, illustrating core concepts like memory tiling, shared memory usage, pipelining, and layout annotations.

### Basic GEMM Implementation

The standard GEMM kernel in TileLang:

- Uses `T.Kernel` to define the launch grid and thread count [examples/gemm/example_gemm.py:13]().
- Allocates shared memory tiles for input matrices (`T.alloc_shared`) [examples/gemm/example_gemm.py:14-15]().
- Allocates local fragments for accumulation (`T.alloc_fragment`) [examples/gemm/example_gemm.py:16]().
- Uses `T.Pipelined` to overlap load and compute stages for pipeline efficiency [examples/gemm/example_gemm.py:19]().
- Performs computation with `T.gemm` [examples/gemm/example_gemm.py:22]().

A canonical example with 3-stage pipeline is shown in `examples/gemm/example_gemm.py` where the kernel loads tiles into shared memory, performs the GEMM, and writes back results:

```python
with T.Kernel(T.ceildiv(N, block_N), T.ceildiv(M, block_M), threads=128) as (bx, by):
    A_shared = T.alloc_shared((block_M, block_K), dtype)
    B_shared = T.alloc_shared((block_K, block_N), dtype)
    C_local = T.alloc_fragment((block_M, block_N), accum_dtype)
    T.clear(C_local)

    for k in T.Pipelined(T.ceildiv(K, block_K), num_stages=3):
        T.copy(A[by * block_M, k * block_K], A_shared)
        T.copy(B[k * block_K, bx * block_N], B_shared)
        T.gemm(A_shared, B_shared, C_local)

    T.copy(C_local, C[by * block_M, bx * block_N])
```

This basic kernel demonstrates TileLang's abstractions for expressiveness and performance.

### Auto-Tuning System

TileLang integrates an auto-tuning system allowing exploration of kernel parameters such as tile sizes, thread counts, and pipeline stages via the `AutoTuner` class [examples/gemm/example_gemm_autotune.py:5]() and `@autotune` decorator. Using the `MatmulTemplate` [examples/gemm/example_gemm_autotune.py:6]() along with `roller`, the system generates architecture-specific configuration hints, enabling efficient scheduling on CUDA and AMD devices.

Typical steps include:

- Defining a kernel function with tunable parameters (`block_M`, `block_N`, `block_K`, `num_stages`, `thread_num`, etc.) [examples/gemm/example_gemm_autotune.py:117-124]().
- Generating candidate configurations from either a predefined grid or hardware-aware `MatmulTemplate` roller [examples/gemm/example_gemm_autotune.py:48-107]().
- Running benchmarks to select the best-performing configuration [examples/gemm/example_gemm_autotune.py:168]().

This system facilitates maximizing hardware utilization with minimal manual intervention.

For comprehensive details, see [Matrix Multiplication Examples](#10.1).

Sources: [examples/gemm/example_gemm.py:6-26](), [examples/gemm/example_gemm_autotune.py:6-107]()

---

## Advanced Optimization Patterns

TileLang supports advanced GPU optimization patterns for reaching peak hardware performance:

- **Software Pipelining:** Exploiting `T.Pipelined` to overlap computation and memory movement [examples/gemm/example_gemm.py:19]().
- **Warp Specialization:** Splitting producer/consumer roles among warps for efficient synchronization.
- **TMA (Tensor Memory Accelerator) Usage:** Employing asynchronous bulk memory transfer intrinsics.

These patterns are crucial on architectures like NVIDIA Hopper where fine control over hardware features and synchronization yields significant speedups.

The examples in the child pages illustrate persistent kernels, split-K and stream-K GEMM variants, and dynamic shape support, demonstrating how TileLang integrates these advanced concepts cleanly into kernel code.

For details, see [Advanced Optimization Patterns](#10.2).

Sources: [examples/gemm/example_gemm.py:19-22]()

---

## Flash Attention and LLM Kernels

TileLang showcases implementations of high-performance attention mechanisms used in large language models (LLMs):

- **Flash Attention:** Efficient attention implementation with online softmax fusion and prefetching.
- **Grouped Query Attention (GQA):** Indexed attention heads using group factors.
- **Flash Decoding:** Split-K and combine strategies to parallelize autoregressive decoding.
- **DeepSeek MLA:** Multi-head latent attention kernels with latent compression and split-K.
- **Blocksparse Attention:** Sparse masked attention kernels accelerating sparse patterns in transformer models.

These examples highlight TileLang's ability to express complex control flows, reductions (`T.reduce_max`, `T.reduce_sum`), and custom memory layouts needed for state-of-the-art LLM kernels.

For details, see [Flash Attention and LLM Kernels](#10.3).

Sources: [examples/gemm/example_gemm.py:19-22]()

---

## Quantization and Specialized Operations

TileLang excels in fusing quantization and dequantization steps directly into compute kernels, enabling fine-grained control and avoiding costly intermediate copies:

- Supports FP8, INT4, FP4 quantization formats.
- Implements fused dequantization and GEMM to increase throughput.
- Provides layout annotations for atomic operations and TMA access.
- Supports sparse operations, grouped GEMM, elementwise ops (norms, topk).
- Examples include ladder transforms for int4, bitnet, dsa_hisa, and sparse fine-tuning kernels.

### DSL Construct to Hardware Execution Mapping

The diagram below illustrates how high-level TileLang constructs correspond to code emitters and hardware primitives across compiler passes:

```mermaid
graph LR
    T_gemm["T.gemm() in example_gemm.py"] --> MMA_Emitter["TensorCoreIntrinEmitter"]
    T_copy["T.copy() operation"] --> TMA_Pass["TMA_AsyncCopy_Lowering"]
    T_pipe["T.Pipelined() construct"] --> WS_Pass["WarpSpecializationPass"]
    T_swiz["T.use_swizzle() API"] --> Swizzle_Pass["L2SwizzleTransformation"]

    MMA_Emitter --> TC["TensorCores WGMMA TCGEN05 MFMA"]
    TMA_Pass --> DMA["TMAbulkcp.asyncUnits"]
    WS_Pass --> SMEM["SharedMemorySMEM"]
    Swizzle_Pass --> L2["L2CacheRasterization"]
```

These mappings demonstrate how TileLang's abstractions lower to specific hardware features to exploit tensor cores, async copies, warp control, and cache locality.

For full examples and pattern usages, see [Quantization and Specialized Operations](#10.4).

Sources: [examples/gemm/example_gemm.py:22](), [testing/python/transform/test_tilelang_transform_legalize_vectorized_loop.py:40-41]()

---

# Summary

TileLang's example suite is designed to gradually introduce users to kernel development, from basic GEMM kernels to complex LLM attention and quantization patterns. The examples reveal core primitives (`T.gemm`, `T.copy`, `T.Pipelined`, `T.alloc_shared`), advanced execution strategies (warp specialization, TMA), and integrated autotuning to achieve high performance across diverse hardware backends.

For detailed code walkthroughs, study the child pages:

- [Matrix Multiplication Examples](#10.1)
- [Advanced Optimization Patterns](#10.2)
- [Flash Attention and LLM Kernels](#10.3)
- [Quantization and Specialized Operations](#10.4)

Each child page dives deeper into implementation details, code snippets, and performance techniques tailored for TileLang.

---

**Sources:**  
[examples/gemm/example_gemm.py:6-26](), [examples/gemm/example_gemm_autotune.py:6-168](), [testing/python/transform/test_tilelang_transform_legalize_vectorized_loop.py:40-41]()

---

