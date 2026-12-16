<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 6 Inference System · fetched 2026-11-17 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/README.md](09_inference_system/README.md)
- [09_inference_system/assets/pgc-01-three-observations.png](09_inference_system/assets/pgc-01-three-observations.png)
- [09_inference_system/assets/pgc-02-ppc-arch.png](09_inference_system/assets/pgc-02-ppc-arch.png)
- [09_inference_system/assets/pgc-03-maio-template.png](09_inference_system/assets/pgc-03-maio-template.png)
- [09_inference_system/cost_analysis/README.md](09_inference_system/cost_analysis/README.md)
- [09_inference_system/deployment/README.md](09_inference_system/deployment/README.md)
- [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md](09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md)
- [09_inference_system/deployment/logprobs-precision-diagnosis.md](09_inference_system/deployment/logprobs-precision-diagnosis.md)
- [09_inference_system/kv_cache/README.md](09_inference_system/kv_cache/README.md)
- [09_inference_system/model_optimization/README.md](09_inference_system/model_optimization/README.md)
- [09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md](09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md)
- [09_inference_system/model_optimization/inference_quantization.md](09_inference_system/model_optimization/inference_quantization.md)
- [09_inference_system/reference_design/README.md](09_inference_system/reference_design/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This page serves as the parent overview for Section 6 (**Inference System**), the largest domain within the `ForceInjection/AI-fundamentals` repository (`[09_inference_system/README.md:1-6]()`). The inference system domain addresses the core architectural contradictions of large language model (LLM) serving: **insufficient VRAM capacity**, **compute underutilization during token generation**, and **latency jitter caused by long prefill phases blocking decodes** (`[09_inference_system/README.md:3-3]()`). 

This parent page introduces the six sub-domains of modern inference engineering: serving engines, KV cache subsystems, parallelism and post-KV-cache architectures, model optimization, enterprise deployment, and token economics. For deep technical implementation details, refer to the respective child pages linked throughout.

---

## 6.1 Serving Engines: vLLM and SGLang

Modern serving engines bridge high-level model definitions with hardware execution primitives, abstracting continuous batching, memory management, and parallel execution. 

- **vLLM Internals**: Implements unified token-level scheduling, ExtensibleTensor/VMM memory management, KVCacheLayout abstractions, and DeepSeek-V3/V4 pipeline integration (`[09_inference_system/README.md:46-52]()`).
- **SGLang Scheduler**: Focuses on `event_loop_overlap`, UnifiedRadixTree prefix caching, chunked prefill, and HiCache / HiSparse tiering (`[09_inference_system/README.md:54-65]()`).

```mermaid
---
title: "Serving Engine Abstraction and Routing Architecture"
---
graph TD
    Client["Client Request"] --> Router["Semantic Router / SGLang Scheduler"]
    Router -->|Prefill Phase| PrefillWorker["Prefill Worker (Compute-Bound)"]
    Router -->|Decode Phase| DecodeWorker["Decode Worker (Memory-Bound)"]
    
    subgraph "vLLM & SGLang Core Entities"
    PrefillWorker --> BaseV1["KVConnectorBase_V1\n[vllm/distributed/kv_transfer/kv_connector/v1/base.py]"]
    BaseV1 --> Factory["KVConnectorFactory\n[vllm/distributed/kv_transfer/kv_connector/v1/factory.py]"]
    Factory --> NixlWorker["NixlPullConnectorWorker\n[pull_worker.py:301-316]"]
    DecodeWorker --> EplbState["EplbState.step()\n[vllm/distributed/eplb/eplb_state.py]"]
    end
```
*Sources: `[09_inference_system/README.md:46-65]()`, `[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-155]()`*

For details, see [Serving Engines: vLLM and SGLang](#6.1).

---

## 6.2 KV Cache Subsystem

The KV cache subsystem manages the memory footprint of attention keys and values across execution phases. It covers formats (MHA, MQA, GQA, MLA, CSA-HCA), PagedAttention memory pooling, Prefix Caching via Radix trees, hierarchical offloading (L1-L4 tiering), and distributed transfer (PD disaggregation via `NixlConnector` and `MooncakeConnector`) (`[09_inference_system/README.md:29-33](), [09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:42-50]()`). It also incorporates FAST'26 storage research such as SolidAttention and programmable page caches (`[09_inference_system/deployment/README.md:44-46]()`).

For details, see [KV Cache Subsystem](#6.2).

---

## 6.3 Parallelism and Post-KV-Cache Architectures

As models scale past single-node limits, tensor parallelism (TP), pipeline parallelism (PP), expert parallelism (EP), and data parallelism (DP) must be co-designed with memory management. This domain explores expert load balancing (EPLB) (`[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:125-155]()`), multi-head latent attention (MLA) KV redundancy patterns, linear attention state serving (delta-rule models like Gated DeltaNet), and DeepSeek V4/V4.1 CSA/HCA compression mechanics (`[09_inference_system/README.md:9-19]()`).

```mermaid
---
title: "Distributed KV Transfer and Expert Parallelism Mapping"
---
graph TD
    Producer["KV Producer (Prefill Rank)"] -->|ZMQ Handshake| Consumer["KV Consumer (Decode Rank)"]
    Producer -->|NIXL RDMA Pull/Push| Consumer
    
    subgraph "Code Entity Architecture"
    Consumer --> ConnectorBase["KVConnectorBase_V1\n[kv_connector/v1/base.py:21-40]"]
    ConnectorBase --> TransferWorker["NixlPullConnectorWorker\n[pull_worker.py]"]
    Consumer --> ExpertBalancer["EplbState\n[eplb_state.py:526-658]"]
    ExpertBalancer --> Policy["DefaultEplbPolicy\n[policy/default.py:23-73]"]
    end
```
*Sources: `[09_inference_system/deployment/deepseek_v3_h20_vllm_deep_dive.md:15-180]()`*

For details, see [Parallelism and Post-KV-Cache Architectures](#6.3).

---

## 6.4 Model Optimization: Quantization, Speculative Decoding, MTP

Model-level optimizations compress parameter footprints and bypass serial decoding bottlenecks:
- **Quantization**: FP8 (E4M3 vs E5M2), SmoothQuant, AWQ, and GPTQ quantization algorithms (`[09_inference_system/model_optimization/inference_quantization.md:20-125]()`).
- **Speculative Decoding & MTP**: Multi-Token Prediction (MTP) and block-diffusion drafting architectures (`[09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:50-75]()`).
- **Drafting Code Entities**: Utilizing `DFlashDraftModel` and `Qwen3DFlashAttention` for parallel token drafting (`[09_inference_system/model_optimization/dflash-block-diffusion-speculative-decoding.md:55-72]()`).

For details, see [Model Optimization: Quantization, Speculative Decoding, MTP](#6.4).

---

## 6.5 Deployment, Reference Design and Agent Serving

Enterprise rollout requires rigorous SLO verification, hardware-specific optimization recipes (NVIDIA H20/B300, Huawei Ascend 950), and precision diagnosis tools (`[09_inference_system/deployment/README.md:1-48]()`). 

- **Precision Diagnosis**: Utilizing `logprobs=N` API parameters to quantitatively distinguish between hardware floating-point noise and state-corruption bugs (`[09_inference_system/deployment/logprobs-precision-diagnosis.md:29-80]()`).
- **Cluster Scaling**: Managing agent workloads, high-bandwidth fabric (HBF) vs HBM tradeoffs, and memory storage calculators (`[09_inference_system/README.md:10-18]()`).

For details, see [Deployment, Reference Design and Agent Serving](#6.5).

---

## 6.6 Cost Analysis and Token Economics

The ultimate metric for inference systems is token economics. This domain investigates LLM API pricing dynamics via automated scrapers (`[09_inference_system/README.md:104-105]()`), coding-plan subscription comparisons, and the Token Factory framework which evaluates SLO-goodput capacity against hardware energy efficiency (tokens/watt) (`[09_inference_system/README.md:100-106]()`).

For details, see [Cost Analysis and Token Economics](#6.6).

---

