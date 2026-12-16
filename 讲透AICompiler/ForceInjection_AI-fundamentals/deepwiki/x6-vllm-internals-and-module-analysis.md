<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page vLLM Internals and Module Analysis · fetched 2026-11-17 -->

# vLLM Internals and Module Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/memory_calc/README.md](09_inference_system/memory_calc/README.md)
- [09_inference_system/memory_calc/calculate_deepseek_v4_memory.py](09_inference_system/memory_calc/calculate_deepseek_v4_memory.py)
- [09_inference_system/memory_calc/calculate_qwen3_memory.py](09_inference_system/memory_calc/calculate_qwen3_memory.py)
- [09_inference_system/memory_calc/deepseek_v4_pro_config.json](09_inference_system/memory_calc/deepseek_v4_pro_config.json)
- [09_inference_system/memory_calc/memory_analysis.md](09_inference_system/memory_calc/memory_analysis.md)
- [09_inference_system/model_optimization/mtp-multi-token-prediction.md](09_inference_system/model_optimization/mtp-multi-token-prediction.md)
- [09_inference_system/prefill_decode/continuous_batching.md](09_inference_system/prefill_decode/continuous_batching.md)
- [09_inference_system/vllm/README.md](09_inference_system/vllm/README.md)
- [09_inference_system/vllm/module_analysis/assets/gmq_architecture.png](09_inference_system/vllm/module_analysis/assets/gmq_architecture.png)
- [09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html](09_inference_system/vllm/module_analysis/assets/kimi_k3_attention_visual.html)
- [09_inference_system/vllm/module_analysis/assets/x3.png](09_inference_system/vllm/module_analysis/assets/x3.png)
- [09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md](09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md)
- [09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v3_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md](09_inference_system/vllm/module_analysis/deepseek_v4_attention_support.md)
- [09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md](09_inference_system/vllm/module_analysis/deepseek_v4_inference_pipeline.md)
- [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md](09_inference_system/vllm/module_analysis/flashattention_deep_dive.md)
- [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md](09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md)
- [09_inference_system/vllm/module_analysis/kimi_k3_attention.md](09_inference_system/vllm/module_analysis/kimi_k3_attention.md)
- [09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md](09_inference_system/vllm/module_analysis/speculative_decoding_landscape.md)
- [09_inference_system/vllm/routing/router.md](09_inference_system/vllm/routing/router.md)
- [09_inference_system/vllm/routing/semantic_router_deep_dive.md](09_inference_system/vllm/routing/semantic_router_deep_dive.md)

</details>



## Purpose and Scope
This document provides a technical deep-dive into vLLM runtime internals, memory subsystems, scheduler redesigns, attention backends, and pipeline architectures (including DeepSeek V3/V4 and Kimi K3). It bridges high-level inference concepts with concrete codebase entities across vLLM core engine components, memory managers, and attention execution paths.

Sources: `09_inference_system/vllm/README.md:1-27` [09_inference_system/vllm/README.md:1-27]()

---

## 1. vLLM V1 Scheduler and Continuous Batching

The vLLM V1 architecture departs from traditional two-phase batching (separate prefill and decode stages) by unifying request execution around token-level accounting. 

### 1.1 Token-Level Unification
Instead of managing distinct queues for prefill and decode phases, the scheduler (`scheduler.py`) tracks requests via `num_computed_tokens` and `num_tokens_with_spec`. At each iteration step, the scheduler assigns token budgets to close the gap between computed and target tokens. Chunked prefill is handled naturally through `max_num_scheduled_tokens` without specialized routing paths.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["NewRequestQueue"]
        N2["RunningBatch"]
        N3["TokenBudgetAllocation"]
    end
    subgraph "CodeEntitySpace"
        C1["Scheduler"] -->|Calls| C2["schedule()"]
        C2 -->|Evaluates| C3["num_computed_tokens"]
        C2 -->|Allocates| C4["KVCacheManager"]
        C4 -->|Triggers| C5["_preempt_request()"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C4
```
*Diagram 1: Scheduler Natural Language to Code Entity Mapping*

Sources: `09_inference_system/prefill_decode/continuous_batching.md:104-170` [09_inference_system/prefill_decode/continuous_batching.md:104-170]()

---

## 2. Memory Management: VMM and ExtensibleTensor

In vLLM, memory allocation has shifted away from static profiling (`gpu-memory-utilization`) toward dynamic, driver-backed virtual memory management (VMM).

### 2.1 VMM and ExtensibleTensor Mechanics
Using CUDA/HIP VMM driver APIs (`vmm_driver.py`), memory is reserved virtually via `cuMemCreate`/`cuMemMap` without immediate physical commitment. The core abstraction `ExtensibleTensor` (`extensible_tensor.py`) manages `_VirtualBuffer` instances, committing physical memory incrementally via granularity-sized granules.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        M1["GrowableKVCache"]
        M2["PhysicalPageCommitment"]
    end
    subgraph "CodeEntitySpace"
        V1["ExtensibleTensor"] -->|Wraps| V2["_VirtualBuffer"]
        V2 -->|Invokes| V3["vmm_driver.py"]
        V3 -->|Calls| V4["cuMemMap()"]
        V1 -->|Standardizes| V5["KVCacheLayout"]
    end
    M1 -.-> V1
    M2 -.-> V3
```
*Diagram 2: Memory Subsystem Natural Language to Code Entity Mapping*

Sources: `09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:1-128` [09_inference_system/vllm/module_analysis/gpu-memory-utilization-retirement.md:1-128]()

---

## 3. Attention Infrastructure & FlashAttention Deep Dive

FlashAttention relies on IO-aware tiling and online softmax to keep intermediate attention scores entirely within SRAM, avoiding costly roundtrips to HBM.

### 3.1 PagedAttention Retirement and Pipeline Evolution
With the advent of complex attention structures like MLA (Multi-head Latent Attention), CSA, HCA, and FlashMLA, traditional PagedAttention faces limitations (e.g., MLA incompatibility, double-pass bandwidth overhead, lack of native FP8 support). Modern engines utilize matrix-absorption and specialized tiled backends.

Sources: `09_inference_system/vllm/module_analysis/flashattention_deep_dive.md:1-160`, `09_inference_system/vllm/module_analysis/pagedattention_retirement.md:1-21`, `09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md:1-193` [09_inference_system/vllm/module_analysis/flashattention_deep_dive.md:1-160] [09_inference_system/vllm/module_analysis/pagedattention_retirement.md:1-21] [09_inference_system/vllm/module_analysis/deepseek_attention_evolution_mla_to_csa_hca.md:1-193]()

---

## 4. Semantic Router and External Routing

To maximize prefix caching and cluster-level throughput, external routers work alongside vLLM instances.

### 4.1 Routing Strategies
The semantic router analyzes incoming prompt embeddings to route semantically similar queries to vLLM engine replicas that already contain matching prefix blocks in their Radix/KV caches.

Sources: `09_inference_system/vllm/README.md:29-35` [09_inference_system/vllm/README.md:29-35]()

---

