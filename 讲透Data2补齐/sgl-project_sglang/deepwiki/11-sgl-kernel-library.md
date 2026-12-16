<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 11 sgl-kernel Library · fetched 2026-11-22 -->

# sgl-kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/kernels/ops/attention/__init__.py](python/sglang/kernels/ops/attention/__init__.py)
- [python/sglang/kernels/ops/attention/dcp_kernels.py](python/sglang/kernels/ops/attention/dcp_kernels.py)
- [python/sglang/kernels/ops/gemm/__init__.py](python/sglang/kernels/ops/gemm/__init__.py)
- [python/sglang/kernels/ops/gemm/sm120_bf16.py](python/sglang/kernels/ops/gemm/sm120_bf16.py)
- [python/sglang/multimodal_gen/configs/pipeline_configs/cosmos_dreams.py](python/sglang/multimodal_gen/configs/pipeline_configs/cosmos_dreams.py)
- [python/sglang/multimodal_gen/configs/pipeline_configs/cosmos_dreams_transfer.py](python/sglang/multimodal_gen/configs/pipeline_configs/cosmos_dreams_transfer.py)
- [python/sglang/multimodal_gen/runtime/pipelines_core/stages/model_specific_stages/cosmos3_simulation/dreams.py](python/sglang/multimodal_gen/runtime/pipelines_core/stages/model_specific_stages/cosmos3_simulation/dreams.py)
- [python/sglang/multimodal_gen/test/single_test_file/test_cosmos3_action_sp_2_gpu.py](python/sglang/multimodal_gen/test/single_test_file/test_cosmos3_action_sp_2_gpu.py)
- [python/sglang/multimodal_gen/test/unit/test_cosmos_dreams.py](python/sglang/multimodal_gen/test/unit/test_cosmos_dreams.py)
- [python/sglang/multimodal_gen/test/unit/test_cosmos_dreams_transfer.py](python/sglang/multimodal_gen/test/unit/test_cosmos_dreams_transfer.py)
- [python/sglang/srt/layers/attention/aiter_mla_gluon.py](python/sglang/srt/layers/attention/aiter_mla_gluon.py)
- [python/sglang/srt/layers/attention/aiter_triton_mla.py](python/sglang/srt/layers/attention/aiter_triton_mla.py)
- [python/sglang/srt/layers/dcp/__init__.py](python/sglang/srt/layers/dcp/__init__.py)
- [python/sglang/srt/layers/dcp/comm.py](python/sglang/srt/layers/dcp/comm.py)
- [python/sglang/srt/layers/dcp/layout.py](python/sglang/srt/layers/dcp/layout.py)
- [python/sglang/srt/layers/dcp/planner.py](python/sglang/srt/layers/dcp/planner.py)
- [python/sglang/srt/model_executor/forward_batch_deepseek_mha_mixin.py](python/sglang/srt/model_executor/forward_batch_deepseek_mha_mixin.py)
- [test/registered/attention/test_aiter_gluon_h12_fp8.py](test/registered/attention/test_aiter_gluon_h12_fp8.py)
- [test/registered/kernels/ops/gemm/test_sm120_bf16_linear.py](test/registered/kernels/ops/gemm/test_sm120_bf16_linear.py)
- [test/registered/unit/kernels/test_kernels_namespace.py](test/registered/unit/kernels/test_kernels_namespace.py)
- [test/registered/unit/layers/attention/test_aiter_triton_mla_decode.py](test/registered/unit/layers/attention/test_aiter_triton_mla_decode.py)
- [test/registered/unit/multimodal_gen/test_sm120_bf16_linear_dispatch.py](test/registered/unit/multimodal_gen/test_sm120_bf16_linear_dispatch.py)

</details>



## Purpose and Scope

The `sglang.kernels` namespace provides a unified interface for kernel implementations and backend selection. Its metadata distinguishes an implementation’s provenance—such as `TRITON`, `JIT`, `AOT`, `FLASHINFER`, or `CUTE_DSL`—from the devices on which it can run; per-kernel `CapabilityRequirement` metadata expresses platform and, where applicable, CUDA architecture constraints [python/sglang/kernels/spec.py:12-17](). Kernel implementations are loaded lazily, keeping the namespace lightweight until a kernel is called [python/sglang/kernels/spec.py:1-10]().

This parent page outlines the library’s organization, dispatch model, and optimization themes. For implementation detail, see [Build System and Multi-Architecture Support](#11.1), [Kernel Categories and Implementations](#11.2), [Quantization Kernels](#11.3), [MoE Fused Kernels](#11.4), [Third-Party Library Integration](#11.5), and [CPU and JIT Kernel Support](#11.6).

Sources: [python/sglang/kernels/spec.py:1-17]()

---

## Package Structure and Build System

### High-Level Build Architecture

The kernel namespace describes multiple implementation backends, including pure PyTorch, Triton, JIT, AOT, CuTe DSL, FlashInfer, DeepGEMM, AITER, and `torch_npu`; the backend name describes implementation provenance, not device compatibility [python/sglang/kernels/spec.py:29-54](). Device support is declared separately through capability requirements, including CUDA architecture bounds [python/sglang/kernels/spec.py:125-162](). Build configuration and platform-specific compilation are covered in [Build System and Multi-Architecture Support](#11.1).

**Kernel metadata and dispatch concepts**

```mermaid
graph LR
    NL["Kernel implementation"] --> Spec["KernelSpec"]
    Spec --> Backend["KernelBackend"]
    Spec --> Capability["CapabilityRequirement"]
    Capability --> Platform["PlatformInfo"]
    Backend --> Selector["select_kernel"]
    Platform --> Selector
```

Sources: [python/sglang/kernels/spec.py:9-17](), [python/sglang/kernels/spec.py:29-54](), [python/sglang/kernels/spec.py:68-77](), [python/sglang/kernels/spec.py:125-162]()

The build system’s CMake configuration, SM90/SM100 compilation, ROCm support, and platform-specific build paths are detailed in [Build System and Multi-Architecture Support](#11.1). This overview focuses on the runtime-facing distinction between kernel backend and device capability, rather than prescribing build steps [python/sglang/kernels/spec.py:12-17]().

Sources: [python/sglang/kernels/spec.py:12-17]()

---

## Kernel Categories and Implementations

### Kernel Source Organization and Registration

The Python namespace groups kernels by operation family. For example, `sglang.kernels.ops.attention` registers Triton attention and metadata kernels, while `sglang.kernels.ops.gemm` registers GEMM operations and backend alternatives [python/sglang/kernels/ops/attention/__init__.py:25-73](), [python/sglang/kernels/ops/gemm/__init__.py:78-149](). Activation operations can expose a pure-PyTorch reference and optimized AOT, JIT, or AITER implementations behind a shared fused-op interface [python/sglang/kernels/ops/activation/__init__.py:28-48](), [python/sglang/kernels/ops/activation/__init__.py:50-106]().

`BaseFusedOp` provides the shared operator abstraction and dispatches among implementations according to explicit or forced backend selection, platform capability, and fallback behavior [python/sglang/kernels/fused_op.py:1-20](), [python/sglang/kernels/fused_op.py:23-44](). For category-specific inventory and PyTorch binding details, see [Kernel Categories and Implementations](#11.2).

**Operation families mapped to code entities**

```mermaid
graph LR
    Attention["Attention compute"] --> AttentionPkg["ops/attention"]
    AttentionPkg --> Decode["decode_attention_fwd"]
    AttentionPkg --> Prefill["context_attention_fwd"]
    GEMM["Matrix multiplication"] --> GemmPkg["ops/gemm"]
    GemmPkg --> ScaledMM["Fp8ScaledMMOp"]
    Activation["Fused activation"] --> ActivationPkg["ops/activation"]
    ActivationPkg --> Silu["SiluAndMulOp"]
    Silu --> Dispatch["forward_native / forward_aot / forward_jit"]
```

Sources: [python/sglang/kernels/ops/attention/__init__.py:25-73](), [python/sglang/kernels/ops/gemm/__init__.py:78-149](), [python/sglang/kernels/ops/activation/__init__.py:28-80]()

---

## Quantization Kernels

Quantization-related operations are represented in the kernel namespace alongside their alternatives and eligibility conditions. For instance, `Fp8ScaledMMOp` exposes AOT and PyTorch paths for FP8 scaled matrix multiplication, with a shape- and platform-dependent eligibility check for the PyTorch route [python/sglang/kernels/ops/gemm/__init__.py:30-76](), [python/sglang/kernels/ops/gemm/__init__.py:78-147](). The `per_token_group_quant` kernel handles per-token, per-group quantization for various output types (FP8, INT8) and scale formats (FP32, UE8M0) [python/sglang/kernels/ops/quantization/per_token_group_quant.py:104-152](). This kernel can also fuse SiLU and multiplication operations [python/sglang/kernels/ops/quantization/per_token_group_quant.py:114-115](). The precise supported formats and implementations—including FP8, NVFP4, INT8, and AWQ—are covered in [Quantization Kernels](#11.3).

Sources: [python/sglang/kernels/ops/gemm/__init__.py:30-76](), [python/sglang/kernels/ops/gemm/__init__.py:78-147](), [python/sglang/kernels/ops/quantization/per_token_group_quant.py:104-152](), [python/sglang/kernels/ops/quantization/per_token_group_quant.py:114-115]()

---

## MoE Fused Kernels

Kernel operations support MoE-related paths as well as general-purpose compute. For example, the Muse Spark model imports specialized routing and GEMM operations from `sglang.kernels.ops` and uses different expert execution paths for BF16 and NVFP4 weights [python/sglang/srt/models/muse_spark.py:22-43](), [python/sglang/srt/models/muse_spark.py:74-75](). The `silu_and_mul_masked_post_quant` kernel is used in MoE contexts for DeepSeek-V4, performing SiLU and multiplication followed by FP8 quantization on masked inputs [python/sglang/kernels/jit/csrc/deepseek_v4/silu_and_mul_masked_post_quant.cuh:39-61](). The MoE child page covers fused gating, expert selection, grouped GEMM, and alignment kernels in detail: [MoE Fused Kernels](#11.4).

Sources: [python/sglang/srt/models/muse_spark.py:22-43](), [python/sglang/srt/models/muse_spark.py:74-75](), [python/sglang/kernels/jit/csrc/deepseek_v4/silu_and_mul_masked_post_quant.cuh:39-61]()

---

## Third-Party Library Integration

The backend vocabulary includes implementations associated with libraries such as FlashInfer, DeepGEMM, and AITER [python/sglang/kernels/spec.py:40-54](). Operation registrations can point to a specific backend and target; GEMM registrations, for example, include FlashInfer and CuTe DSL targets [python/sglang/kernels/ops/gemm/__init__.py:151-184](). DeepGEMM is integrated for various grouped GEMM operations, including FP8 and BF16 variants, with JIT compilation and pre-compilation support [python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:48-171](), [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:160-184](). The `cutedsl_bf16_gemm` kernel provides low-latency Blackwell (SM10x) GEMM using CuTe DSL primitives [python/sglang/kernels/ops/gemm/cutedsl_bf16_gemm.py:10-25](). See [Third-Party Library Integration](#11.5) for the integration details and supported libraries.

Sources: [python/sglang/kernels/spec.py:40-54](), [python/sglang/kernels/ops/gemm/__init__.py:151-184](), [python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:48-171](), [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:160-184](), [python/sglang/kernels/ops/gemm/cutedsl_bf16_gemm.py:10-25]()

---

## CPU and JIT Kernel Support

The dispatch model includes CPU as a device type and JIT as an implementation backend; those are separate dimensions, and device eligibility is determined by capability metadata [python/sglang/kernels/spec.py:29-37](), [python/sglang/kernels/spec.py:57-65](). The namespace is designed to avoid importing kernel backends until needed, and its metadata module does not import Torch or the JIT implementation at module import time [python/sglang/kernels/spec.py:1-10](). DeepGEMM utilizes JIT compilation, with options for pre-compilation and fast warmup to optimize kernel loading [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:42-103](). See [CPU and JIT Kernel Support](#11.6) for CPU kernels, JIT infrastructure, and platform-specific optimizations.

Sources: [python/sglang/kernels/spec.py:1-10](), [python/sglang/kernels/spec.py:29-37](), [python/sglang/kernels/spec.py:57-65](), [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:42-103]()

---

## Bridging Natural Language Concepts to Code Entities

### Runtime Optimization Concepts to Code Entities

The following map connects common kernel-library concepts to symbols and modules visible in the codebase. `BaseFusedOp` supplies a shared multi-backend operator contract, while `KernelSpec` records an operation’s backend and target for registry-based lookup [python/sglang/kernels/fused_op.py:1-16](), [python/sglang/kernels/spec.py:1-10]().

**Runtime optimization entities**
```mermaid
graph LR
    MultiBackend["Multiple implementations"] --> BaseFusedOp["BaseFusedOp"]
    OperationInventory["Operation inventory"] --> KernelSpec["KernelSpec"]
    DeviceEligibility["Device eligibility"] --> CapabilityRequirement["CapabilityRequirement"]
    RuntimePlatform["Runtime platform"] --> PlatformInfo["PlatformInfo"]
    FP8GEMM["FP8 scaled GEMM"] --> Fp8Op["Fp8ScaledMMOp"]
    Fp8Op --> AOT["forward_aot"]
    Fp8Op --> Native["forward_native"]
    JITCompilation["JIT Compilation"] --> DeepGemmCompileUtils["compile_utils.py"]
    DeepGemmCompileUtils --> DeepGemmKernelType["DeepGemmKernelType"]
    DeepGemmCompileUtils --> _maybe_compile_deep_gemm_one_type_all["_maybe_compile_deep_gemm_one_type_all"]
    BlackwellGEMM["Blackwell SM10x GEMM"] --> TgvGemmCuteExtKernel["TgvGemmCuteExtKernel"]
    TgvGemmCuteExtKernel --> cutedsl_bf16_gemm["cutedsl_bf16_gemm"]
```

Sources: [python/sglang/kernels/fused_op.py:1-16](), [python/sglang/kernels/spec.py:1-10](), [python/sglang/kernels/spec.py:68-77](), [python/sglang/kernels/spec.py:125-162](), [python/sglang/kernels/ops/gemm/__init__.py:78-147](), [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:113-121](), [python/sglang/srt/layers/deep_gemm_wrapper/compile_utils.py:150-184](), [python/sglang/kernels/ops/gemm/cutedsl_bf16_gemm.py:99-104]()

### Attention and Distributed Decode Concepts to Code Entities

Decode context parallelism (DCP) illustrates how a runtime operation can combine kernel code with communication code: `dcp_kernels.py` defines Triton routines for KV-index construction and attention-output correction, while `comm.py` coordinates gathered statistics and output merging across a `GroupCoordinator` [python/sglang/kernels/ops/attention/dcp_kernels.py:15-20](), [python/sglang/srt/layers/dcp/comm.py:45-53](), [python/sglang/srt/layers/dcp/comm.py:56-82](). Linear attention models like Jet Nemotron use fused recurrent kernels for gated delta rule operations [python/sglang/srt/models/jet_nemotron.py:8-10](), [python/sglang/kernels/ops/attention/fla/fused_recurrent.py:126-184]().

**Distributed decode and attention entities**
```mermaid
graph LR
    DCPAttention["DCP attention"] --> KVIndex["create_triton_kv_indices_for_dcp_triton"]
    DCPAttention --> MLAIndex["create_mla_kv_page_table_for_dcp"]
    DCPAttention --> Merge["cp_lse_ag_out_rs_mla"]
    KVIndex --> TritonModule["ops/attention/dcp_kernels.py"]
    MLAIndex --> TritonModule
    Merge --> CommModule["srt/layers/dcp/comm.py"]
    Merge --> Correction["correct_attn_out"]
    Merge --> ReduceScatter["reduce_scatter_along_dim"]
    LinearAttention["Linear Attention"] --> FusedRecurrent["fused_recurrent_gated_delta_rule_fwd"]
    FusedRecurrent --> FusedRecurrentKernel["fused_recurrent_gated_delta_rule_fwd_kernel"]
    FusedRecurrentKernel --> TritonJIT["triton.jit"]
```

Sources: [python/sglang/kernels/ops/attention/dcp_kernels.py:15-20](), [python/sglang/kernels/ops/attention/dcp_kernels.py:33-72](), [python/sglang/kernels/ops/attention/dcp_kernels.py:79-125](), [python/sglang/srt/layers/dcp/comm.py:85-123](), [python/sglang/srt/models/jet_nemotron.py:8-10](), [python/sglang/kernels/ops/attention/fla/fused_recurrent.py:16-42](), [python/sglang/kernels/ops/attention/fla/fused_recurrent.py:126-184]()

---

## Summary

The `sglang.kernels` namespace organizes kernel implementations by operation and describes their backend and platform eligibility through registry metadata [python/sglang/kernels/spec.py:12-17](), [python/sglang/kernels/spec.py:125-162](). Shared fused-op dispatch supports optimized implementations and fallbacks behind a common operator interface [python/sglang/kernels/fused_op.py:1-16](), [python/sglang/kernels/fused_op.py:23-44](). For detailed treatment, continue to the child pages:

- [Build System and Multi-Architecture Support](#11.1)
- [Kernel Categories and Implementations](#11.2)
- [Quantization Kernels](#11.3)
- [MoE Fused Kernels](#11.4)
- [Third-Party Library Integration](#11.5)
- [CPU and JIT Kernel Support](#11.6)

Sources: [python/sglang/kernels/spec.py:12-17](), [python/sglang/kernels/spec.py:125-162](), [python/sglang/kernels/fused_op.py:1-16](), [python/sglang/kernels/fused_op.py:23-44]()

---

