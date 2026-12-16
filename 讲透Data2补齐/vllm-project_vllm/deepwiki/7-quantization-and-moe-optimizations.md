<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 7 Quantization and MoE Optimizations · fetched 2026-11-22 -->

# Quantization and MoE Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/quantization/modelopt.md](docs/features/quantization/modelopt.md)
- [tests/kernels/moe/test_moe_weight_loading_padded.py](tests/kernels/moe/test_moe_weight_loading_padded.py)
- [tests/kernels/moe/test_ocp_mx_moe.py](tests/kernels/moe/test_ocp_mx_moe.py)
- [tests/kernels/moe/test_trtllm_bf16_moe.py](tests/kernels/moe/test_trtllm_bf16_moe.py)
- [tests/models/kimi_k3/test_sequence_parallel.py](tests/models/kimi_k3/test_sequence_parallel.py)
- [tests/quantization/test_blackwell_moe.py](tests/quantization/test_blackwell_moe.py)
- [tests/quantization/test_gfx950_moe.py](tests/quantization/test_gfx950_moe.py)
- [tests/quantization/test_modelopt.py](tests/quantization/test_modelopt.py)
- [tests/quantization/test_modelopt_nvfp4_embedding.py](tests/quantization/test_modelopt_nvfp4_embedding.py)
- [vllm/cute_utils/mbarrier.py](vllm/cute_utils/mbarrier.py)
- [vllm/model_executor/layers/fused_moe/config.py](vllm/model_executor/layers/fused_moe/config.py)
- [vllm/model_executor/layers/fused_moe/experts/ocp_mx_emulation_moe.py](vllm/model_executor/layers/fused_moe/experts/ocp_mx_emulation_moe.py)
- [vllm/model_executor/layers/fused_moe/experts/ocp_mx_routed_dequant.py](vllm/model_executor/layers/fused_moe/experts/ocp_mx_routed_dequant.py)
- [vllm/model_executor/layers/fused_moe/layer.py](vllm/model_executor/layers/fused_moe/layer.py)
- [vllm/model_executor/layers/fused_moe/oracle/fp8.py](vllm/model_executor/layers/fused_moe/oracle/fp8.py)
- [vllm/model_executor/layers/fused_moe/oracle/mxfp4.py](vllm/model_executor/layers/fused_moe/oracle/mxfp4.py)
- [vllm/model_executor/layers/fused_moe/oracle/nvfp4.py](vllm/model_executor/layers/fused_moe/oracle/nvfp4.py)
- [vllm/model_executor/layers/fused_moe/routed_experts.py](vllm/model_executor/layers/fused_moe/routed_experts.py)
- [vllm/model_executor/layers/fused_moe/runner/moe_runner.py](vllm/model_executor/layers/fused_moe/runner/moe_runner.py)
- [vllm/model_executor/layers/fused_moe/runner/moe_runner_interface.py](vllm/model_executor/layers/fused_moe/runner/moe_runner_interface.py)
- [vllm/model_executor/layers/fused_moe/runner/shared_experts.py](vllm/model_executor/layers/fused_moe/runner/shared_experts.py)
- [vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w4a4_nvfp4.py](vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w4a4_nvfp4.py)
- [vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w8a8_fp8.py](vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w8a8_fp8.py)
- [vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w8a8_mxfp8.py](vllm/model_executor/layers/quantization/compressed_tensors/compressed_tensors_moe/compressed_tensors_moe_w8a8_mxfp8.py)
- [vllm/model_executor/layers/quantization/fp8.py](vllm/model_executor/layers/quantization/fp8.py)
- [vllm/model_executor/layers/quantization/modelopt.py](vllm/model_executor/layers/quantization/modelopt.py)
- [vllm/model_executor/layers/quantization/mxfp4.py](vllm/model_executor/layers/quantization/mxfp4.py)
- [vllm/model_executor/layers/quantization/online/fp8.py](vllm/model_executor/layers/quantization/online/fp8.py)
- [vllm/model_executor/layers/quantization/online/int8.py](vllm/model_executor/layers/quantization/online/int8.py)
- [vllm/model_executor/layers/quantization/online/moe_base.py](vllm/model_executor/layers/quantization/online/moe_base.py)
- [vllm/model_executor/layers/quantization/online/mxfp8.py](vllm/model_executor/layers/quantization/online/mxfp8.py)
- [vllm/model_executor/layers/quantization/quark/quark_moe.py](vllm/model_executor/layers/quantization/quark/quark_moe.py)
- [vllm/model_executor/layers/quantization/utils/fp8_utils.py](vllm/model_executor/layers/quantization/utils/fp8_utils.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how vLLM manages model quantization configurations, orchestrates mixed-precision execution, implements the `FusedMoE` architecture, and selects hardware-specific backend kernels. As a parent page, it introduces core subsystems and links to detailed child pages.

Sources: [vllm/model_executor/layers/quantization/modelopt.py:176-191](), [vllm/model_executor/layers/fused_moe/layer.py:94-152]()

For implementation details, see the child pages:
- [Quantization Methods Overview](#7.1) — Quantization concepts, supported methods (FP8, INT8, GPTQ, AWQ, compressed-tensors, Quark, online quant), configuration and kernel selection.
- [FP8 and Low-Precision Quantization](#7.2) — FP8 quantization, block quantization, MXFP4, NVFP4, DeepGEMM utilities, and backend selection.
- [FusedMoE Layer Architecture](#7.3) — FusedMoE design, modular kernel interfaces, expert execution, router implementations, and sub-modules.
- [MoE Quantization and Backend Selection](#7.4) — MoE-specific quantization, CUTLASS/DeepGemm/FlashInfer/TRTLLM/AITER backends, and oracle-based selection.
- [Custom Kernels and C++/CUDA Extensions](#7.5) — `csrc/` layout, torch bindings, `_custom_ops.py` wrappers, CMake build, and kernel warmup.

Sources: [vllm/model_executor/layers/quantization/modelopt.py:176-191](), [vllm/model_executor/layers/fused_moe/layer.py:18-45](), [vllm/model_executor/layers/quantization/quark/quark_moe.py:8-10]()

---

## Quantization Methods Overview

Quantization configurations define how precision reduction techniques apply across model layers. Classes such as `Fp8Config` and `ModelOptFp8Config` record serialization settings, activation schemes, and ignored layers, using `get_quant_method()` to attach appropriate execution methods to `LinearBase` or `RoutedExperts` modules [vllm/model_executor/layers/quantization/modelopt.py:176-191](), [vllm/model_executor/layers/quantization/fp8.py:91-186]().

Supported frameworks include ModelOpt, Quark, compressed-tensors, and native formats like MXFP4. These integrate directly with linear kernels and `FusedMoE` execution abstractions [vllm/model_executor/layers/quantization/quark/quark_moe.py:151-161](), [vllm/model_executor/layers/quantization/mxfp4.py:56-114]().

Diagram: Quantization configuration to layer method
```mermaid
flowchart TD
    Config["QuantizationConfig"] --> ModelOptConfig["ModelOptFp8Config"]
    ModelOptConfig --> Select["get_quant_method()"]
    Select --> Linear["LinearBase"]
    Select --> Experts["RoutedExperts"]
    Linear --> LinearMethod["Fp8LinearMethod"]
    Experts --> MoeMethod["FusedMoEMethodBase"]
```

Sources: [vllm/model_executor/layers/quantization/modelopt.py:176-191](), [vllm/model_executor/layers/quantization/fp8.py:178-186](), [vllm/model_executor/layers/quantization/mxfp4.py:92-108]()

For details, see [Quantization Methods Overview](#7.1).

---

## FP8 and Low-Precision Quantization

Low-precision formats handle scaling factors and block structures to maximize throughput on modern accelerators. Configurations support per-tensor, per-channel, and block-wise quantization (e.g., 128x128 FP8 blocks or MXFP4/NVFP4 group sizes) [vllm/model_executor/layers/quantization/modelopt.py:156-190](), [vllm/model_executor/layers/quantization/fp8.py:121-133]().

For MoE layers, low-precision weights and activations route through format-specific oracles (`Fp8MoeBackend`, `NvFp4MoeBackend`, `Mxfp4MoeBackend`) that choose between libraries like DeepGEMM, CUTLASS, FlashInfer, and Triton [vllm/model_executor/layers/fused_moe/oracle/fp8.py:56-88](), [vllm/model_executor/layers/fused_moe/oracle/nvfp4.py:60-68](), [vllm/model_executor/layers/fused_moe/oracle/mxfp4.py:145-180]().

Sources: [vllm/model_executor/layers/quantization/modelopt.py:156-190](), [vllm/model_executor/layers/fused_moe/oracle/fp8.py:56-88](), [vllm/model_executor/layers/fused_moe/oracle/nvfp4.py:60-68]()

For details, see [FP8 and Low-Precision Quantization](#7.2).

---

## FusedMoE Layer Architecture

The `FusedMoEFactory` function constructs the complete Mixture-of-Experts execution pipeline, combining a token router (`FusedMoERouter`), expert parameter container (`RoutedExperts`), and execution runner (`MoERunner`) [vllm/model_executor/layers/fused_moe/layer.py:95-152](). Parallelism is managed via `FusedMoEParallelConfig`, supporting Tensor Parallelism (TP), Expert Parallelism (EP), and Sequence Parallelism [vllm/model_executor/layers/fused_moe/layer.py:50-76]().

Modular components defined in `modular_kernel.py` decouple preparation (quantization, dispatch, all-to-all communication) from expert GEMMs and finalization/reduction steps.

Diagram: FusedMoE components in code
```mermaid
flowchart LR
    Factory["FusedMoEFactory"] --> Router["FusedMoERouter"]
    Factory --> Experts["RoutedExperts"]
    Factory --> Runner["MoERunner"]
    Router --> RoutingType["RoutingMethodType"]
    Runner --> Modular["MoERunnerInterface"]
```

Sources: [vllm/model_executor/layers/fused_moe/layer.py:32-41](), [vllm/model_executor/layers/fused_moe/layer.py:95-152](), [vllm/model_executor/layers/fused_moe/config.py:133-161]()

For details, see [FusedMoE Layer Architecture](#7.3).

---

## MoE Quantization and Backend Selection

MoE quantization is governed by dedicated backend oracles that inspect hardware capabilities, quantization keys, and parallel configurations to select the optimal execution kernel class via `backend_to_kernel_cls()` [vllm/model_executor/layers/fused_moe/oracle/fp8.py:90-161]().

Backends include FlashInfer (TRTLLM / CUTLASS / CuteDSL), DeepGEMM, vLLM CUTLASS, Triton, Marlin, and AITER for ROCm [vllm/model_executor/layers/fused_moe/oracle/fp8.py:56-88]().

Diagram: MoE backend oracle selection
```mermaid
flowchart TD
    Method["Fp8MoEMethod"] --> Oracle["_get_priority_backends"]
    Oracle --> BackendEnum["Fp8MoeBackend"]
    BackendEnum --> KernelMap["backend_to_kernel_cls()"]
    KernelMap --> ExpertClasses["TrtLlmFp8ExpertsMonolithic"]
    ParallelConfig["FusedMoEParallelConfig"] --> Oracle
```

Sources: [vllm/model_executor/layers/fused_moe/oracle/fp8.py:90-115](), [vllm/model_executor/layers/fused_moe/oracle/fp8.py:159-183]()

For details, see [MoE Quantization and Backend Selection](#7.4).

---

## Custom Kernels and C++/CUDA Extensions

Performance-critical operations rely on custom C++/CUDA extensions housed under `csrc/`. These extensions expose stable ABI operations and PyTorch custom ops via `_custom_ops.py` wrappers [vllm/model_executor/layers/quantization/quark/quark_moe.py:10-10](). JIT compilation libraries (such as Triton and FlashInfer JIT) and kernel warmup routines ensure minimal latency during initial inference requests.

Sources: [vllm/model_executor/layers/quantization/quark/quark_moe.py:10-10]()

For details, see [Custom Kernels and C++/CUDA Extensions](#7.5).

---

## Natural-Language Concepts Mapped to Code Entities

Diagram: Quantization configuration and method mapping
```mermaid
flowchart LR
    Config["QuantizationConfig"] --> ModelOptConfig["ModelOptFp8Config"]
    Config --> Mxfp4Config["Mxfp4Config"]
    ModelOptConfig --> GetMethod["get_quant_method()"]
    Mxfp4Config --> MakeMethod["_make_moe_method()"]
    GetMethod --> Linear["Fp8LinearMethod"]
    GetMethod --> Experts["RoutedExperts"]
    Experts --> MoEMethod["FusedMoEMethodBase"]
```

Sources: [vllm/model_executor/layers/quantization/modelopt.py:176-191](), [vllm/model_executor/layers/quantization/mxfp4.py:87-108](), [vllm/model_executor/layers/quantization/fp8.py:178-186]()

Diagram: FusedMoE routing, execution, and backend resolution
```mermaid
flowchart LR
    Factory["FusedMoEFactory"] --> RouterFactory["create_fused_moe_router"]
    RouterFactory --> Router["FusedMoERouter"]
    Router --> Runner["MoERunner"]
    Runner --> Routed["RoutedExperts"]
    Routed --> Oracle["select_fp8_moe_backend"]
    Oracle --> Backend["Fp8MoeBackend"]
    Backend --> Kernel["backend_to_kernel_cls()"]
```

Sources: [vllm/model_executor/layers/fused_moe/layer.py:32-41](), [vllm/model_executor/layers/fused_moe/layer.py:95-152](), [vllm/model_executor/layers/fused_moe/oracle/fp8.py:56-88](), [vllm/model_executor/layers/fused_moe/oracle/fp8.py:159-183]()

For implementation details, follow the child pages:
- [Quantization Methods Overview](#7.1)
- [FP8 and Low-Precision Quantization](#7.2)
- [FusedMoE Layer Architecture](#7.3)
- [MoE Quantization and Backend Selection](#7.4)
- [Custom Kernels and C++/CUDA Extensions](#7.5)

---

