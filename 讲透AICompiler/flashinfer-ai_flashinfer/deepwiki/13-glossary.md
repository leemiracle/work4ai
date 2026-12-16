<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 13 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-doc.yml](.github/workflows/build-doc.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [benchmarks/bench_mm_bf16_fp8.py](benchmarks/bench_mm_bf16_fp8.py)
- [benchmarks/bench_trtllm_gen_fused_moe_autotuner.py](benchmarks/bench_trtllm_gen_fused_moe_autotuner.py)
- [csrc/fmhaReduction.cu](csrc/fmhaReduction.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_dev_kernel.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_dev_kernel.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_common.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_common.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_deepseek.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_deepseek.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_llama4.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_llama4.cu)
- [csrc/trtllm_batched_gemm_runner.cu](csrc/trtllm_batched_gemm_runner.cu)
- [csrc/trtllm_fmha_kernel_launcher.cu](csrc/trtllm_fmha_kernel_launcher.cu)
- [csrc/trtllm_fused_moe_kernel_launcher.cu](csrc/trtllm_fused_moe_kernel_launcher.cu)
- [csrc/trtllm_fused_moe_runner.cu](csrc/trtllm_fused_moe_runner.cu)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/api/gemm.rst](docs/api/gemm.rst)
- [docs/api/mhc.rst](docs/api/mhc.rst)
- [docs/build_docs.sh](docs/build_docs.sh)
- [docs/cli.rst](docs/cli.rst)
- [docs/conf.py](docs/conf.py)
- [docs/design_docs/jit_cache_provider_wheels.md](docs/design_docs/jit_cache_provider_wheels.md)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/recursive_attention.rst](docs/tutorials/recursive_attention.rst)
- [docs/wrap_run_llm.py](docs/wrap_run_llm.py)
- [flashinfer/__init__.py](flashinfer/__init__.py)
- [flashinfer/__main__.py](flashinfer/__main__.py)
- [flashinfer/aot.py](flashinfer/aot.py)
- [flashinfer/artifacts.py](flashinfer/artifacts.py)
- [flashinfer/collect_env.py](flashinfer/collect_env.py)
- [flashinfer/comm/nvshmem.py](flashinfer/comm/nvshmem.py)
- [flashinfer/comm/nvshmem_allreduce.py](flashinfer/comm/nvshmem_allreduce.py)
- [flashinfer/decode.py](flashinfer/decode.py)
- [flashinfer/fused_moe/core.py](flashinfer/fused_moe/core.py)
- [flashinfer/gemm/__init__.py](flashinfer/gemm/__init__.py)
- [flashinfer/gemm/gemm_bf16_fp8.py](flashinfer/gemm/gemm_bf16_fp8.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm100_utils.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_gemm_sm90.py)
- [flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py](flashinfer/gemm/kernels/cute_dsl/w8a16_fp8_splitk_reduce.py)
- [flashinfer/gemm/w8a16_fp8_dispatch.py](flashinfer/gemm/w8a16_fp8_dispatch.py)
- [flashinfer/jit/__init__.py](flashinfer/jit/__init__.py)
- [flashinfer/jit/attention/__init__.py](flashinfer/jit/attention/__init__.py)
- [flashinfer/jit/core.py](flashinfer/jit/core.py)
- [flashinfer/jit/cpp_ext.py](flashinfer/jit/cpp_ext.py)
- [flashinfer/jit/env.py](flashinfer/jit/env.py)
- [flashinfer/jit/fused_moe.py](flashinfer/jit/fused_moe.py)
- [flashinfer/jit/gemm/__init__.py](flashinfer/jit/gemm/__init__.py)
- [flashinfer/jit/gemm/core.py](flashinfer/jit/gemm/core.py)
- [flashinfer/jit/moe_utils.py](flashinfer/jit/moe_utils.py)
- [flashinfer/mla/_core.py](flashinfer/mla/_core.py)
- [flashinfer/pod.py](flashinfer/pod.py)
- [flashinfer/prefill.py](flashinfer/prefill.py)
- [flashinfer/sparse.py](flashinfer/sparse.py)
- [flashinfer/trace/templates/gemm.py](flashinfer/trace/templates/gemm.py)
- [flashinfer/utils.py](flashinfer/utils.py)
- [flashinfer/version.py](flashinfer/version.py)
- [include/flashinfer/trtllm/batched_gemm/KernelRunner.h](include/flashinfer/trtllm/batched_gemm/KernelRunner.h)
- [include/flashinfer/trtllm/fmha/fmhaKernels.cuh](include/flashinfer/trtllm/fmha/fmhaKernels.cuh)
- [include/flashinfer/trtllm/fmha/fmhaRunner.cuh](include/flashinfer/trtllm/fmha/fmhaRunner.cuh)
- [include/flashinfer/trtllm/fmha/fmhaRunnerParams.h](include/flashinfer/trtllm/fmha/fmhaRunnerParams.h)
- [include/flashinfer/trtllm/fmha/kernelParams.h](include/flashinfer/trtllm/fmha/kernelParams.h)
- [include/flashinfer/trtllm/fused_moe/DevKernel.h](include/flashinfer/trtllm/fused_moe/DevKernel.h)
- [include/flashinfer/trtllm/fused_moe/RoutingCustomPolicy.cuh](include/flashinfer/trtllm/fused_moe/RoutingCustomPolicy.cuh)
- [include/flashinfer/trtllm/fused_moe/RoutingKernel.cuh](include/flashinfer/trtllm/fused_moe/RoutingKernel.cuh)
- [include/flashinfer/trtllm/fused_moe/RoutingKernel.h](include/flashinfer/trtllm/fused_moe/RoutingKernel.h)
- [include/flashinfer/trtllm/fused_moe/runner.h](include/flashinfer/trtllm/fused_moe/runner.h)
- [pyproject.toml](pyproject.toml)
- [scripts/check_cake_build_manifests.py](scripts/check_cake_build_manifests.py)
- [tests/attention/test_trtllm_gen_attention_decode.py](tests/attention/test_trtllm_gen_attention_decode.py)
- [tests/attention/test_trtllm_gen_attention_prefill.py](tests/attention/test_trtllm_gen_attention_prefill.py)
- [tests/attention/test_trtllm_gen_mla.py](tests/attention/test_trtllm_gen_mla.py)
- [tests/cli/test_cli_cmds.py](tests/cli/test_cli_cmds.py)
- [tests/moe/test_dpsk_fused_moe_fp8.py](tests/moe/test_dpsk_fused_moe_fp8.py)
- [tests/moe/test_trtllm_gen_fused_moe.py](tests/moe/test_trtllm_gen_fused_moe.py)
- [tests/moe/test_trtllm_gen_moe_pdl_ordering.py](tests/moe/test_trtllm_gen_moe_pdl_ordering.py)
- [tests/moe/test_trtllm_gen_routed_fused_moe.py](tests/moe/test_trtllm_gen_routed_fused_moe.py)
- [tests/moe/trtllm_gen_fused_moe_utils.py](tests/moe/trtllm_gen_fused_moe_utils.py)
- [tests/moe/utils.py](tests/moe/utils.py)
- [tests/trace/example.py](tests/trace/example.py)
- [tests/utils/test_decorators.py](tests/utils/test_decorators.py)
- [version.txt](version.txt)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working on FlashInfer. It maps high-level attention terminology, hardware names, quantization formats, compilation frameworks (including JIT/AOT and CAKE concepts), and FlashInfer-specific abstractions to their exact code implementations and files.

---

## 1. Attention Terminology

### Paged KV-Cache
A memory management scheme where Key and Value tensors are stored in non-contiguous physical memory blocks (pages) to mitigate memory fragmentation during dynamic batching.
* **Implementation**: Managed by the `paged_kv_t` struct in [include/flashinfer/page.cuh:38-110]().
* **Data Layouts**:
  * `NHD`: (Batch/Page, SeqLen, NumHeads, HeadDim).
  * `HND`: (Batch/Page, NumHeads, SeqLen, HeadDim).
* **Code Pointers**: `flashinfer::TensorLayout` [flashinfer/utils.py:56-59](), `_unpack_paged_kv_cache` [flashinfer/utils.py:213-216]().

### Prefill vs. Decode
* **Prefill**: Processing a new prompt (context) where query length $L_q > 1$. Typically compute-bound.
  * **Kernels & Wrappers**: `SinglePrefillWithKVCache`, `BatchPrefillWithPagedKVCacheWrapper`.
  * **Source**: `flashinfer.prefill.single_prefill_with_kv_cache` [flashinfer/prefill.py:220-222](), `flashinfer.prefill.get_fmha_module` [flashinfer/prefill.py:221-223]().
* **Decode**: Generating a single new token where $L_q = 1$. Typically memory-bandwidth bound.
  * **Kernels & Wrappers**: `SingleDecodeWithKVCache`, `BatchDecodeWithPagedKVCacheWrapper`.
  * **Source**: `flashinfer.decode.single_decode_with_kv_cache` [flashinfer/decode.py:88-88](), `flashinfer.decode.BatchDecodeWithPagedKVCacheWrapper` [flashinfer/decode.py:71-73]().

### Online Softmax
An incremental algorithm used to compute softmax normalization constants on-the-fly without storing all intermediate logits, essential for single-pass and tiled attention kernels.
* **Implementation**: `OnlineSoftmaxTempStorage` [include/flashinfer/sampling.cuh:159-169]().

Sources:
* [flashinfer/decode.py:71-73]()
* [flashinfer/decode.py:88-88]()
* [flashinfer/prefill.py:220-223]()
* [flashinfer/utils.py:213-216]()
* [flashinfer/utils.py:56-59]()
* [include/flashinfer/page.cuh:38-110]()
* [include/flashinfer/sampling.cuh:159-169]()

---

## 2. Hardware Architecture & Backends

FlashInfer dispatches to different backend implementations based on the GPU's Compute Capability (SM version).

| Term | SM Version | Description |
| :--- | :--- | :--- |
| **Turing** | SM 7.5 | Initial Tensor Core support. |
| **Ampere** | SM 8.0, 8.6 | Supports `cp.async` and FP16/BF16 Tensor Cores. |
| **Ada Lovelace** | SM 8.9 | Supports FP8 E4M3/E5M2 operations. |
| **Hopper** | SM 9.0 | Supports TMA (Tensor Memory Accelerator) and WGMMA instructions. |
| **Blackwell** | SM 10.0, 10.3, 10.7, 11.0, 12.0, 12.1 | Supports `tcgen05` MMA, advanced FP4/FP8 formats, and CuTe DSL kernels. SM 107 represents Rubin. |

### Backend Selection
Heuristic logic that determines whether to invoke `fa2`, `fa3`, `cudnn`, or `cutlass` based on hardware support and tensor layouts.
* **Code Pointer**: `determine_attention_backend` [flashinfer/utils.py:117-117]().

### TRT-LLM Integration
Integration with TensorRT-LLM's high-performance fused kernels for attention, MoE, and batched GEMM.
* **Implementation**: `gen_trtllm_gen_fmha_module` [flashinfer/prefill.py:65-65](), `gen_trtllm_gen_fused_moe_sm100_module` [flashinfer/fused_moe/core.py:70-70]().
* **MoE Runner**: `TrtllmMoERunner` aliased in [flashinfer/fused_moe/core.py:96-96]().

Sources:
* [flashinfer/fused_moe/core.py:70-70]()
* [flashinfer/fused_moe/core.py:96-96]()
* [flashinfer/prefill.py:65-65]()
* [flashinfer/utils.py:117-117]()

---

## 3. Quantization Formats

FlashInfer supports low-precision formats for both KV-cache and weights to optimize memory bandwidth and compute throughput.

* **FP8 (E4M3/E5M2)**: 8-bit floating point formats used for scaling compute on Hopper and Blackwell architectures.
  * **Check**: `is_float8` [flashinfer/utils.py:202-203]().
  * **Quantization API**: `mxfp8_quantize`, `mxfp8_dequantize_host` [flashinfer/__init__.py:121-123]().
* **FP4 (NVFP4/MXFP4)**: 4-bit floating-point representations introduced in Blackwell (SM100+).
  * **Check**: `_is_nvfp4_kv_dtype` [flashinfer/prefill.py:76-76]().
  * **Quantization API**: `nvfp4_quantize`, `mxfp4_quantize` [flashinfer/__init__.py:100-102]().
* **Block Scaling**: Quantization schemes where scaling factors are applied per-block (e.g., groups of 32 elements) rather than globally per-tensor.
  * **Code Pointer**: `FP8BlockScaleMoe` [tests/moe/test_trtllm_gen_fused_moe.py:80-86]().

Sources:
* [flashinfer/__init__.py:100-102]()
* [flashinfer/__init__.py:121-123]()
* [flashinfer/prefill.py:76-76]()
* [flashinfer/utils.py:202-203]()
* [tests/moe/test_trtllm_gen_fused_moe.py:80-86]()

---

## 4. Compilation & CAKE Concepts

### JIT (Just-In-Time) Compilation
Kernels are compiled dynamically at runtime using Ninja and Jinja template rendering based on runtime template parameters.
* **Orchestrator**: `build_jit_specs` [flashinfer/aot.py:34-34]() and JIT specification registries under [flashinfer/jit/core.py]().

### AOT (Ahead-Of-Time) Compilation
Pre-compiled kernel artifacts packaged with the library to bypass runtime compilation overhead.
* **Artifact Paths**: `ArtifactPath` dataclass defining paths to pre-compiled cubin repositories [flashinfer/artifacts.py:133-160]().
* **Checksums**: `CheckSumHash` storing SHA256 hashes for artifact verification [flashinfer/artifacts.py:162-184]().
* **Loader**: `setup_cubin_loader` initializes the cubin lookup mechanism [flashinfer/prefill.py:68-68]().

### CAKE Generated Kernel System
An architecture (`cake-build/1`) for generated kernels comprising build manifests (`build.json`), architecture-hashed kernel/binding `.cu` pairs, and ABI binding plans loaded via `cake_jit.py` [pyproject.toml:90-126]().

Sources:
* [flashinfer/aot.py:34-34]()
* [flashinfer/artifacts.py:133-160]()
* [flashinfer/artifacts.py:162-184]()
* [flashinfer/prefill.py:68-68]()
* [pyproject.toml:90-126]()

---

## 5. System Mapping Diagrams

### Attention Data Flow: Python to CUDA
This diagram bridges the high-level Python API wrapper to the low-level `paged_kv_t` abstraction in CUDA.

```mermaid
graph TD
    subgraph "PythonSpace"
        A["BatchPrefillWithPagedKVCacheWrapper.forward()"] --> B["_unpack_paged_kv_cache"]
        B --> C["flashinfer::prefill_run (Custom Op)"]
    end

    subgraph "C++CUDAspace"
        C --> D["paged_kv_t<DType,IdType>"]
        D --> E["indices (page pointers)"]
        D --> F["indptr (batch offsets)"]
        D --> G["last_page_len"]
    end

    style D stroke-width:2px
```
Sources:
* [flashinfer/utils.py:213-216]()
* [include/flashinfer/page.cuh:38-60]()

### Sampling Pipeline: Logits to Tokens
Mapping the sampling abstractions from mathematical space to deterministic CUDA kernel implementations.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        L["LogitsTensor"] --> S["SoftmaxNormalization"]
        S --> P["Probabilities"]
        P --> Sam["TopK/TopP Sampling"]
    end

    subgraph "CodeEntitySpace"
        L_code["torch.Tensor (logits)"] -- "flashinfer::softmax" --> Soft_code["sampling::softmax"]
        Sam_code["flashinfer::sampling_from_probs"] -- "uses" --> Scan_code["sampling::DeterministicInclusiveSum"]
    end

    Soft_code --> Scan_code
```
Sources:
* [flashinfer/__init__.py:63-64]()
* [include/flashinfer/sampling.cuh:182-202]()

---

## 6. Matrix Operations & MoE

### Fused Mixture of Experts (MoE)
Kernels that combine routing, token permutation, and expert GEMM operations into optimized execution pipelines.
* **Routing Inputs**: `RoutingInputMode` enum supporting `FromLogits`, `PackedPrecomputed`, and `UnpackedPrecomputed` [csrc/trtllm_fused_moe_kernel_launcher.cu:52-57]().
* **Weight Shuffling**: `get_shuffle_matrix_a_row_indices` and `get_shuffle_matrix_sf_a_row_indices` handle expert weight reordering [flashinfer/fused_moe/core.py:107-108]().
* **Launcher**: `trtllm_fused_moe_kernel_launcher` coordinates execution tactics [csrc/trtllm_fused_moe_kernel_launcher.cu:1-133]().
* **Routing Metadata**: `TrtllmMoERoutingMetadataSlot` manages graph-stable routing metadata buffers [flashinfer/fused_moe/core.py:134-167]().

Sources:
* [csrc/trtllm_fused_moe_kernel_launcher.cu:1-133]()
* [csrc/trtllm_fused_moe_kernel_launcher.cu:52-57]()
* [flashinfer/fused_moe/core.py:107-108]()
* [flashinfer/fused_moe/core.py:134-167]()

---

## 7. Memory & Layout Jargon

* **Indptr**: "Index Pointer." An array used in CSR-like ragged formats to store the starting index of each sequence or batch in flattened memory [flashinfer/utils.py:206-210]().
* **Stride**: Number of elements skipped in memory to reach the next row or page (e.g., `stride_page`, `stride_h`) [include/flashinfer/page.cuh:105-110]().
* **Workspace Buffer**: Temporary GPU memory allocated to store intermediate states and reduction results [flashinfer/utils.py:105-105]().
* **Permuted Shared Memory**: Shared memory layout optimization that reorders elements to avoid bank conflicts during matrix loads [include/flashinfer/permuted_smem.cuh:61-83]().
* **`ldmatrix`/`stmatrix`**: PTX instructions used to transfer data between shared memory and Tensor Core register fragments [include/flashinfer/mma.cuh:69-75]().
* **`cp.async`**: Asynchronous copy instructions moving data directly from global memory to shared memory without intermediate register staging [include/flashinfer/cp_async.cuh:100-105]().
* **MLA (Multi-Head Latent Attention)**: Attention mechanism used in DeepSeek models featuring compressed KV latent representations and factorized KV caches [flashinfer/decode.py:36-40]().

Sources:
* [flashinfer/decode.py:36-40]()
* [flashinfer/utils.py:105-105]()
* [flashinfer/utils.py:206-210]()
* [include/flashinfer/cp_async.cuh:100-105]()
* [include/flashinfer/mma.cuh:69-75]()
* [include/flashinfer/page.cuh:105-110]()
* [include/flashinfer/permuted_smem.cuh:61-83]()