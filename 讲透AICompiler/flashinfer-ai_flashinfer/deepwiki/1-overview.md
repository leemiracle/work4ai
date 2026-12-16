<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-doc.yml](.github/workflows/build-doc.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [benchmarks/bench_mm_bf16_fp8.py](benchmarks/bench_mm_bf16_fp8.py)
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
- [flashinfer/collect_env.py](flashinfer/collect_env.py)
- [flashinfer/comm/nvshmem.py](flashinfer/comm/nvshmem.py)
- [flashinfer/comm/nvshmem_allreduce.py](flashinfer/comm/nvshmem_allreduce.py)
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
- [flashinfer/trace/templates/gemm.py](flashinfer/trace/templates/gemm.py)
- [flashinfer/version.py](flashinfer/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/check_cake_build_manifests.py](scripts/check_cake_build_manifests.py)
- [tests/cli/test_cli_cmds.py](tests/cli/test_cli_cmds.py)
- [tests/trace/example.py](tests/trace/example.py)
- [version.txt](version.txt)

</details>



FlashInfer is a high-performance GPU kernel library and generator designed for Large Language Model (LLM) inference and serving. It delivers state-of-the-art performance across a wide range of GPU architectures—from SM 7.5 (Turing) to the latest SM 12.x (Blackwell) [README.md:18-27](). The library provides unified APIs for core operations including attention, GEMM (General Matrix Multiply), and Mixture-of-Experts (MoE), incorporating automatic backend selection, dual compilation strategies (JIT and AOT), and extensive support for low-precision computation formats such as FP8 and FP4 [README.md:18-27]().

**Scope:**  
This overview introduces FlashInfer’s purpose, architectural layers, core capabilities, and system organization. Detailed documentation on specific functional blocks and hardware support is available in the child pages:

- [Core Components](#1.1) — Functional core modules like attention mechanisms, GEMM, MoE, sampling, and communication primitives.  
- [Hardware and Backend Support](#1.2) — Supported GPU architectures, backend implementations, and backend selection logic.

Sources: [README.md:1-27](), [README.md:28-62](), [docs/index.rst:11-12](), [version.txt:1-1]()

---

## System Architecture

FlashInfer’s design follows a layered architecture separating Python-level APIs, backend selection & dispatch logic, kernel execution backends, and compilation/deployment infrastructure. This modular structure enables seamless integration and optimization across various hardware generations and use cases.

### Architecture Layers

```mermaid
graph TB
    subgraph "Python API Layer"
        PrefillAPI["single_prefill_with_kv_cache\nBatchPrefillWithPagedKVCacheWrapper\n(flashinfer/prefill.py)"]
        DecodeAPI["single_decode_with_kv_cache\nBatchDecodeWithPagedKVCacheWrapper\n(flashinfer/decode.py)"]
        MLAAPI["BatchMLAPagedAttentionWrapper\n(flashinfer/mla.py)"]
        GEMMAPI["mm_bf16, bmm_fp8, mm_fp4\n(flashinfer/gemm.py)"]
        MoEAPI["cutlass_fused_moe\n(flashinfer/fused_moe.py)"]
        SamplingAPI["top_k_sampling, top_p_sampling\n(flashinfer/sampling.py)"]
    end
    
    subgraph "Backend Selection & Dispatch"
        AttentionSelector["determine_attention_backend()\n(flashinfer/utils.py)"]
        BackendRouter["Backend Router\nFA2/FA3/cuDNN/TRT-LLM"]
    end
    
    subgraph "Kernel Execution Backends"
        FA2["FlashAttention-2\n(gen_single_prefill_module())"]
        FA3["FlashAttention-3 (SM90+ optimized)"]
        CUDNN["cuDNN SDPA\n(cudnn_batch_decode_with_kv_cache)"]
        TRTLLM["TensorRT-LLM Gen\n(trtllm_fmha_v2_prefill)"]
        CUTLASS["CUTLASS / CuTe DSL\n(cute_dsl_fused_moe_nvfp4)"]
        KDA["Key-Driven Attention\n(recurrent_kda)"]
    end
    
    subgraph "Compilation & Artifacts"
        JIT["JIT Compiler\n(flashinfer/jit/)"]
        AOT["AOT Cubins\n(flashinfer-cubin package)"]
        CubinLoader["setup_cubin_loader()\n(flashinfer/jit/cubin_loader.py)"]
    end
    
    PrefillAPI --> AttentionSelector
    DecodeAPI --> AttentionSelector
    MLAAPI --> BackendRouter
    GEMMAPI --> BackendRouter
    MoEAPI --> BackendRouter
    
    AttentionSelector --> BackendRouter
    BackendRouter --> FA2
    BackendRouter --> FA3
    BackendRouter --> CUDNN
    BackendRouter --> TRTLLM
    BackendRouter --> CUTLASS
    BackendRouter --> KDA
    
    FA2 --> JIT
    FA3 --> JIT
    CUDNN --> CubinLoader
    TRTLLM --> CubinLoader
    CUTLASS --> JIT
    KDA --> JIT
    
    JIT --> AOT
    CubinLoader --> AOT
```

This diagram shows how user-facing Python APIs invoke backend selection logic, which routes calls to appropriate kernel implementations optimized for diverse GPUs and features [flashinfer/__init__.py:25-170](), [flashinfer/aot.py:37-88](). The compilation system manages kernel generation, caching, and loading, with options for just-in-time (JIT) or ahead-of-time (AOT) compilation [flashinfer/jit/__init__.py:24-105]().

Sources: [flashinfer/__init__.py:25-170](), [flashinfer/aot.py:37-88](), [flashinfer/jit/__init__.py:24-105](), [flashinfer/utils.py:148-156]()

---

## Core Operation Categories

FlashInfer organizes its functionality into key categories accessible through the top-level `flashinfer` module [flashinfer/__init__.py:31-170](). Each category corresponds to crucial LLM inference kernels and algorithms [README.md:28-62]().

| Category         | Key Code Entities                                                                                           | Representative Files                                       |
|------------------|-----------------------------------------------------------------------------------------------------------|------------------------------------------------------------|
| **Attention**    | `BatchPrefillWithPagedKVCacheWrapper`, `BatchDecodeWithPagedKVCacheWrapper`, `BatchMLAPagedAttentionWrapper` | [flashinfer/prefill.py](), [flashinfer/decode.py](), [flashinfer/mla.py]()         |
| **GEMM**         | `mm_bf16`, `mm_fp8`, `mm_fp4`, `tgv_gemm_sm100`, `grouped_mm_bf16`                                        | [flashinfer/gemm.py](), [flashinfer/grouped_mm.py]()       |
| **MoE**          | `cutlass_fused_moe`, `trtllm_bf16_moe`, `cute_dsl_fused_moe_nvfp4`                                        | [flashinfer/fused_moe.py]()                                |
| **Sampling**     | `top_k_sampling`, `top_p_sampling`, `chain_speculative_sampling`                                          | [flashinfer/sampling.py]()                                 |
| **Normalization, RoPE** | `fused_add_rmsnorm`, `apply_rope`, `apply_llama31_rope`                                                  | [flashinfer/norm.py](), [flashinfer/rope.py]()              |

This modular organization supports flexible composition of LLM inference pipelines, with kernels designed for phases such as prefill, decode, batch processing, mixture-of-experts routing, and sampling [README.md:28-62]().

For comprehensive detail on these components, refer to the child page [Core Components](#1.1).

Sources: [flashinfer/__init__.py:31-170](), [README.md:28-62]()

---

## Backend Selection and Hardware Support

FlashInfer automatically selects the most optimized backend implementation for each operation based on the detected GPU architecture and workload characteristics. This enables efficient use across a wide range of NVIDIA GPU generations [README.md:63-74]().

- **Legacy & Mainstream GPUs (SM 7.5 to 8.9):**  
  Support includes FlashAttention-2 (FA2) and cuDNN Single Data-Parallel Attention (SDPA) backends [README.md:67-69]().  
- **Hopper (SM 9.0):**  
  FlashAttention-3 (FA3) and CUTLASS-based FP8 kernels are optimized for these architectures [README.md:70]().  
- **Blackwell (SM 10.0+):**  
  Advanced backends like TensorRT-LLM, CuTe DSL kernels, and Key-Driven Attention (KDA) offer support for FP4/FP8 computation, groupwise GEMM, and expert system workloads [README.md:71-73]().

Automatic backend selection is encapsulated in dispatch utilities (e.g., `determine_attention_backend()`) that map high-level kernel requests to the best available implementation [flashinfer/jit/core.py:122-136]().

Detailed hardware support and backend implementation strategies are covered in the dedicated page [Hardware and Backend Support](#1.2).

Sources: [README.md:63-74](), [flashinfer/aot.py:51-88](), [flashinfer/jit/core.py:122-136]()

---

## Compilation and Deployment

To balance flexibility with performance, FlashInfer employs a dual compilation strategy [README.md:94-107](), [docs/installation.rst:32-49]():

- **JIT Compilation (Just-In-Time):**  
  At runtime, kernels with parameters such as data types and head dimensions are compiled on-the-fly. This is managed using the `JitSpec` and `JitSpecRegistry` abstractions, which describe kernel build requirements and track the compiled artifacts [flashinfer/jit/core.py:160-201]().

- **AOT Compilation (Ahead-Of-Time):**  
  Pre-compiled kernel binaries and caches are provided in the `flashinfer-cubin` and `flashinfer-jit-cache` packages. These enable instant kernel availability without runtime compilation overhead [docs/installation.rst:32-49]().

```mermaid
graph LR
    subgraph "Compilation Strategy"
        JIT["JIT Compilation\n(flashinfer/jit/)"]
        AOT["AOT Cubin Packages\n(flashinfer-cubin)"]
    end

    subgraph "Core Entities"
        JitSpec["JitSpec\n(flashinfer/jit/core.py)"]
        JitRegistry["JitSpecRegistry\n(flashinfer/jit/core.py)"]
        AOTGen["Module Generators (gen_fa2 / gen_fa3)\n(flashinfer/aot.py)"]
    end

    JIT --> JitSpec
    JitSpec --> JitRegistry
    AOT --> AOTGen
```

This compilation system ensures both rapid development iteration via JIT and production-ready performance with AOT kernels [flashinfer/aot.py:116-213]().

Sources: [README.md:94-107](), [docs/installation.rst:32-49](), [flashinfer/jit/core.py:160-201](), [flashinfer/aot.py:116-213]()

---

## Codebase Organization

The FlashInfer repository is structured to cleanly separate kernel implementations, compilation infrastructure, and Python bindings:

- **`include/`**: Contains framework-agnostic CUDA kernel headers and shared utilities used by multiple backends.
- **`csrc/`**: Houses PyTorch operator registration, low-level C++ bindings, and Jinja templates that assist JIT code generation.
- **`flashinfer/`**: The main Python package that includes the user-facing API, JIT infrastructure (`flashinfer/jit/`), and code for high-level kernel dispatch [flashinfer/jit/core.py:18-20](), [flashinfer/utils.py:1-30]().
- **`tests/` and `docs/`**: Contain validation suites and Sphinx documentation configuration respectively [docs/conf.py:1-42]().

This modular organization facilitates contribution, testing, and multi-backend maintenance.

Sources: [flashinfer/jit/core.py:18-20](), [docs/conf.py:1-42](), [flashinfer/utils.py:1-30]()

---

The above provides a comprehensive high-level picture of the FlashInfer system. For detailed exploration, navigate to the following child pages:
- [Core Components](#1.1)
- [Hardware and Backend Support](#1.2)

---

