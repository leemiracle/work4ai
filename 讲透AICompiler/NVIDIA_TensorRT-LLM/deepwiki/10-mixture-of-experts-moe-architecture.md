<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 10 Mixture of Experts (MoE) Architecture · fetched 2026-11-17 -->

# Mixture of Experts (MoE) Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/models/modeling_kimi_linear.py](tensorrt_llm/_torch/models/modeling_kimi_linear.py)
- [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md](tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md)
- [tensorrt_llm/_torch/moe/fused_moe/__init__.py](tensorrt_llm/_torch/moe/fused_moe/__init__.py)
- [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py](tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py)
- [tensorrt_llm/_torch/moe/fused_moe/create_moe.py](tensorrt_llm/_torch/moe/fused_moe/create_moe.py)
- [tensorrt_llm/_torch/moe/fused_moe/cutlass/w4a16_nvfp4.py](tensorrt_llm/_torch/moe/fused_moe/cutlass/w4a16_nvfp4.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl_b12x.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl_b12x.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl_fc12.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl_fc12.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cutlass.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_cutlass.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_deepgemm.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_deepgemm.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_densegemm.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_densegemm.py)
- [tensorrt_llm/_torch/moe/fused_moe/fused_moe_trtllm_gen.py](tensorrt_llm/_torch/moe/fused_moe/fused_moe_trtllm_gen.py)
- [tensorrt_llm/_torch/moe/fused_moe/impl_contract.py](tensorrt_llm/_torch/moe/fused_moe/impl_contract.py)
- [tensorrt_llm/_torch/moe/fused_moe/interface.py](tensorrt_llm/_torch/moe/fused_moe/interface.py)
- [tensorrt_llm/_torch/moe/fused_moe/mega_moe/mega_moe_cute_dsl.py](tensorrt_llm/_torch/moe/fused_moe/mega_moe/mega_moe_cute_dsl.py)
- [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py](tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py)
- [tensorrt_llm/_torch/moe/fused_moe/moe_scheduler.py](tensorrt_llm/_torch/moe/fused_moe/moe_scheduler.py)
- [tensorrt_llm/_torch/moe/fused_moe/quantization.py](tensorrt_llm/_torch/moe/fused_moe/quantization.py)
- [tensorrt_llm/_torch/moe/fused_moe/trtllm_gen/base.py](tensorrt_llm/_torch/moe/fused_moe/trtllm_gen/base.py)
- [tests/microbenchmarks/bench_moe/backend.py](tests/microbenchmarks/bench_moe/backend.py)
- [tests/unittest/_torch/models/test_qwen3_next_moe_quant.py](tests/unittest/_torch/models/test_qwen3_next_moe_quant.py)
- [tests/unittest/_torch/moe/moe_test_utils.py](tests/unittest/_torch/moe/moe_test_utils.py)
- [tests/unittest/_torch/moe/test_cute_dsl_b12x_moe_backend.py](tests/unittest/_torch/moe/test_cute_dsl_b12x_moe_backend.py)
- [tests/unittest/_torch/moe/test_kimi_k3_situ_moe.py](tests/unittest/_torch/moe/test_kimi_k3_situ_moe.py)
- [tests/unittest/_torch/moe/test_moe_backend.py](tests/unittest/_torch/moe/test_moe_backend.py)
- [tests/unittest/_torch/moe/test_moe_impl.py](tests/unittest/_torch/moe/test_moe_impl.py)

</details>



## Purpose and Scope

TensorRT-LLM’s MoE system provides configurable expert computation, distributed communication, quantization, and optional expert load balancing. This page summarizes how those parts fit together; implementation and configuration details are covered in the child pages. The developer guide describes the MoE layer as routing tokens to experts, applying expert computation, and combining outputs. [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:3-32]()

Sources: [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:3-32]()

---

## Core Architecture Overview

`ConfigurableMoE` composes a compute backend, an optional communication strategy, optional expert parallel load balancing (EPLB), and a scheduler. The scheduler coordinates forward execution; backends and communication strategies can have different execution contracts. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:34-70]()

Backend resolution considers the requested backend and the layer’s capabilities. `moe_resolution.py` defines backend families and an implementation priority order; the wrapper documentation notes that resolution can select a compatible fallback when the requested backend cannot serve a layer. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:15-18](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:123-133]()

| Concern | Role in the system |
|---|---|
| Backend | Performs the expert computation; implementations include CUTLASS, TRTLLM-Gen, DeepGEMM, CuteDSL, Triton, and Marlin. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:96-129]() |
| Communication | Dispatches tokens to experts and combines results across ranks when the selected execution path uses external communication. [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:114-129]() |
| Scheduler | Selects between `EXTERNAL_COMM` and `FUSED_COMM` execution strategies. [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70]() |
| Quantization | Provides quantization method and scale representations used by MoE computation paths. [tensorrt_llm/_torch/moe/fused_moe/quantization.py:65-135]() |
| EPLB | Provides optional expert assignment and scheduling hooks. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:88-97](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:116-129]()

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:123-133](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/quantization.py:65-135](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70]()

### High-Level MoE System Architecture

The diagram maps MoE concepts to code entities named in the implementation and developer guide. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:34-70]()

```mermaid
graph LR
    NL["MoE layer: route tokens and combine expert outputs"] --> CM["ConfigurableMoE"]
    CM --> RES["resolve_moe_impl"]
    RES --> CUT["CutlassFusedMoE"]
    RES --> TRT["TRTLLMGenFusedMoE"]
    RES --> DG["DeepGemmFusedMoE"]
    RES --> CUTE["CuteDslFusedMoE"]
    CM --> SCH["create_moe_scheduler"]
    SCH --> EX["ExternalCommMoEScheduler"]
    SCH --> FC["FusedCommMoEScheduler"]
    EX --> COMM["Communication.dispatch / Communication.combine"]
    CM --> Q["FusedMoEMethodBase"]
    CM --> EPLB["layer_load_balancer"]
```

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70]()

---

## MoE Interface and Backend Implementations <a name="10.1"></a>

`ConfigurableMoE` is a composition-based wrapper around a concrete backend. It coordinates communication selection and optional EPLB integration, while the selected backend supplies the computation. Backend selection is capability-aware; see [MoE Interface and Backend Implementations](#10.1) for the interface, factory, and selection details. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:123-133]()

### Interface and Factory Association (Natural Language Space ↔ Code Entity Space)

```mermaid
graph LR
    NL["Composed MoE layer"] --> CM["ConfigurableMoE"]
    NL2["Backend choice for a layer"] --> RES["resolve_moe_impl"]
    NL3["Abstract MoE interface"] --> BASE["MoE"]
    CM --> BASE
    RES --> IMPL["MoEImplBase"]
    CM --> SCHED["create_moe_scheduler"]
```

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:123-143](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:15-18]()

For details, see [MoE Interface and Backend Implementations](#10.1).

---

## MoE Backend Variants <a name="10.2"></a>

The resolver’s implementation priority includes specialized and general backend candidates, including CUTLASS leaves, TRTLLM-Gen implementations, DeepGEMM, CuteDSL, Triton, Marlin, and a reference `VanillaMoE` path. The available choice depends on the layer and deployment capabilities; consult [MoE Backend Variants](#10.2) for per-backend and kernel details. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129]()

The Kimi K3 model, for example, uses an 896-expert latent MoE with MXFP4 routed experts and two shared experts. Its MoE layer uses a configurable MoE TP x EP split, defaulting to EP-only. [tensorrt_llm/_torch/models/modeling_kimi_linear.py:10-13](), [tensorrt_llm/_torch/models/modeling_kimi_linear.py:42-44]()

| Code entity | High-level role |
|---|---|
| `CutlassFusedMoE` | CUTLASS backend family name; implementation is in the `cutlass` subpackage. [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cutlass.py:15-25]() |
| `TRTLLMGenFusedMoE` | TRTLLM-Gen backend candidate. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:58-70]() |
| `DeepGemmFusedMoE` | DeepGEMM backend candidate. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:35-38]() |
| `CuteDslFusedMoE` | CuteDSL backend family name; implementation is in the `cutedsl` subpackage. [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cute_dsl.py:15-25]() |
| `TritonFusedMoE`, `MarlinCudaNvfp4Impl` | Additional candidates in backend resolution. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:38-39](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:55-56]() |
| `MegaMoECuteDsl` | MegaMoE CuteDSL NVFP4 backend, wrapping architecture-specific MegaMoE kernels. [tensorrt_llm/_torch/moe/fused_moe/mega_moe/mega_moe_cute_dsl.py:15-25]() |
| `DeepgemmCudaW4a8Mxfp4Mxfp8Impl` | MegaMoE DeepGEMM backend for W4A8 MXFP4/MXFP8. [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:104]() |

Sources: [tensorrt_llm/_torch/moe/fused_moe/fused_moe_cutlass.py:15-25](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:31-70](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/mega_moe/mega_moe_cute_dsl.py:15-25](), [tensorrt_llm/_torch/models/modeling_kimi_linear.py:10-13](), [tensorrt_llm/_torch/models/modeling_kimi_linear.py:42-44]()

For details, see [MoE Backend Variants](#10.2).

---

## MoE Communication Strategies <a name="10.3"></a>

Communication strategies handle distributed token dispatch and result combination in external-communication execution paths. The developer guide describes `ExternalCommMoEScheduler` coordinating communication calls around backend execution. In contrast, `FusedCommMoEScheduler` uses backends whose communication is fused into the backend kernel. [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:114-129]()

The communication factory and backend selection connect these execution choices to the deployment. For details on AllToAll, DeepEP, NVLink variants, MNNVL utilities, and communication selection, see [MoE Communication Strategies](#10.3). [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:51-53]()

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:51-53](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:114-129]()

---

## MoE Quantization Methods <a name="10.4"></a>

MoE quantization methods represent weight and activation formats, scales, and loading behavior for supported execution paths. The quantization module defines scale structures for formats including FP8, NVFP4, MXFP4, and MXFP8; backend resolution also contains format-specific candidates. [tensorrt_llm/_torch/moe/fused_moe/quantization.py:65-135](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:96-129]()

For example, `FusedMoEQuantScalesNVFP4` defines the scale structure for NVFP4 quantization, including global and block scales for FC1 and FC2 layers. [tensorrt_llm/_torch/moe/fused_moe/quantization.py:77-87]() Similarly, `FusedMoEQuantScalesMXFP8` defines block scales for MXFP8 (W8A8) MoE. [tensorrt_llm/_torch/moe/fused_moe/quantization.py:125-135]()

For details on `FusedMoEMethodBase`, supported schemes, and block-scale quantization, see [MoE Quantization Methods](#10.4). [tests/unittest/_torch/moe/test_moe_backend.py:135-150]()

Sources: [tensorrt_llm/_torch/moe/fused_moe/quantization.py:65-135](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:96-129](), [tests/unittest/_torch/moe/test_moe_backend.py:135-150]()

---

## Expert Parallel Load Balancing <a name="10.5"></a>

EPLB is an optional part of the `ConfigurableMoE` composition. The developer guide describes scheduler hooks for waiting on and updating load-balancing statistics during chunked execution. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:88-97](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:116-129]()

For dynamic expert assignment, EPLB configuration, and wide EP deployment patterns, see [Expert Parallel Load Balancing](#10.5).

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:88-97](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:116-129]()

---

## Summary

The MoE system separates expert computation from communication and execution scheduling. `ConfigurableMoE` composes those concerns, while resolution selects a backend candidate and quantization methods provide format-specific support. Optional EPLB integrates with the composed execution path. The child pages cover each subsystem in depth. [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70]()

Sources: [tensorrt_llm/_torch/moe/fused_moe/configurable_moe.py:75-97](), [tensorrt_llm/_torch/moe/fused_moe/moe_resolution.py:89-129](), [tensorrt_llm/_torch/moe/fused_moe/MOE_DEVELOPER_GUIDE.md:61-70]()

---

