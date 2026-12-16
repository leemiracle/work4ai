<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page KV Cache Concepts and Formats · fetched 2026-11-17 -->

# KV Cache Concepts and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_npu_programming/13_finetune/fetch_data.py](02_npu_programming/13_finetune/fetch_data.py)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-17/anthropic/claude-pricing.html)
- [09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html](09_inference_system/cost_analysis/coding_plan/data/pricing_raw/2026-04-18/anthropic/claude-pricing.html)
- [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md](09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-csa-hca.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-gqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mha.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mla.svg)
- [09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg](09_inference_system/kv_cache/01_concepts/basic/img/format-mqa.svg)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx](09_inference_system/kv_cache/01_concepts/basic/kv_cache_basics.pptx)
- [09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py](09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md](09_inference_system/kv_cache/01_concepts/basic/paged_attention.md)
- [09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html](09_inference_system/kv_cache/01_concepts/basic/paged_attention_visual.html)
- [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md](09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md)
- [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md](09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md)
- [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md](09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md)
- [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md](09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md)
- [09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md](09_inference_system/kv_cache/01_concepts/offloading/01_kv_offloading.md)
- [09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md](09_inference_system/kv_cache/01_concepts/offloading/02_layerwise_pipeline.md)
- [09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md](09_inference_system/kv_cache/01_concepts/offloading/03_kv_cache_prefetching.md)
- [09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png](09_inference_system/kv_cache/01_concepts/offloading/layer-wise-pipeline.png)
- [09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md](09_inference_system/kv_cache/01_concepts/offloading/sparse_attention_driven_offloading_problems.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md](09_inference_system/kv_cache/01_concepts/pd_transfer/01_disaggregated_prefill_kv_transfer.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/claude_prompt_caching.md](09_inference_system/kv_cache/01_concepts/prefix_caching/claude_prompt_caching.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md](09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md)
- [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_verify.py](09_inference_system/kv_cache/01_concepts/prefix_caching/rope_verify.py)
- [09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md](09_inference_system/kv_cache/01_concepts/scheduling/01_vllm_chunked_prefill.md)
- [09_inference_system/parallelism/parallelism_strategies.md](09_inference_system/parallelism/parallelism_strategies.md)
- [09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md](09_inference_system/prefill_decode/prefill_decode_qkv_calculation.md)

</details>



## Purpose and Scope

This document details the core concepts, physical storage formats, memory management strategies, eviction dynamics, and execution graph constraints of the KV Cache subsystem in modern LLM serving engines (such as vLLM and SGLang). It covers attention formats from standard MHA to advanced MLA and CSA/HCA, memory virtualization via PagedAttention, numerical stability constraints driven by Attention Sinks, sparse attention taxomomies, RoPE interaction with prefix caching, and CUDA Graph execution models.

Sources: [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-181](), [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:1-175](), [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-140]()

---

## 1. Attention KV Cache Formats (MHA, MQA, GQA, MLA, CSA/HCA)

The physical footprint of the KV Cache is fundamentally determined by the multi-head attention architecture. 

- **MHA (Multi-Head Attention)**: Allocates a distinct $K$ and $V$ head for every query head ($num\_q\_heads = num\_kv\_heads$). This leads to large memory footprints in long contexts [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:11-36]().
- **GQA (Grouped-Query Attention)**: Groups multiple query heads to share a single $K/V$ head pair (e.g., 8:1 ratio in LLaMA-2 70B), reducing KV Cache size proportionally [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:38-69]().
- **MQA (Multi-Query Attention)**: An extreme variant where all query heads share a single $K/V$ pair [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:71-90]().
- **MLA (Multi-head Latent Attention)**: Utilized in DeepSeek-V2/V3. Instead of storing full high-dimensional $K$ and $V$, MLA compresses them into a shared latent vector (`kv_lora_rank`) and decouples the position-dependent RoPE key (`qk_rope_head_dim`) to be shared across all heads, reducing footprint significantly [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:93-124]().
- **CSA/HCA (Compressed Sparse Attention / Heavily Compressed Attention)**: Introduced in DeepSeek-V4, these alternate per layer to compress both token dimensions and token counts (e.g., c4a 8:1 overlap and c128a 128:1 non-overlap compression), mapping entries via specialized block pools [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:127-181]().

Diagram: Attention Format to Engine Implementation Mapping
```mermaid
graph TD
    A["ModelConfig"] --> B{"Attention Type"}
    B -->|"num_kv_heads == num_q_heads"| C["MHA Backend"]
    B -->|"num_kv_heads < num_q_heads"| D["GQA / MQA Backend"]
    B -->|"kv_lora_rank > 0"| E["DeepseekV2Attention / MLA Backend"]
    B -->|"Compressed Layers"| F["KVCacheGroupSpec / Sparse Attention Indexer"]
    
    C --> G["vllm/model_executor/layers/attention.py"]
    D --> G
    E --> H["vllm/model_executor/layers/fused_attention.py"]
    F --> I["vllm/model_executor/layers/sparse_attn_indexer.py"]
```
Sources: [09_inference_system/kv_cache/01_concepts/basic/attention_kv_cache_formats.md:1-181](), [09_inference_system/kv_cache/01_concepts/basic/kv_cache_calc.py:22-122]()

---

## 2. Why Only KV and Not Q?

A common question is why Queries ($Q$) are not cached alongside Keys ($K$) and Values ($V$) during generation.

- **Role Separation**: $Q$ represents the active query token ("What am I looking for?"), whereas $K$ and $V$ form the persistent answer library ("What information do I contain?") [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:7-22]().
- **Causal Mask Constraints**: Due to causal masking, a query token $Q_t$ only queries keys up to position $t$. Past queries ($Q_1, Q_2, \dots, Q_{t-1}$) are never queried by subsequent tokens. Caching $Q$ would consume gigabytes of VRAM per request for data that is never read again [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:23-53]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/why_only_kv.md:1-61]()

---

## 3. PagedAttention and GPU Memory Management

Traditional pre-allocation of continuous memory for the maximum possible sequence length leads to severe reservation waste and external fragmentation [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:46-51]().

- **KV Blocks**: PagedAttention divides the KV Cache into fixed-size blocks (e.g., `block_size=16` by default), serving as the minimum allocation granularity [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:73-82]().
- **Block Tables**: Each request maintains a software-managed block table mapping logical block indices to physical GPU memory addresses (`block_table[i] = physical_block_id`) [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:86-107]().
- **Software MMU Execution**: Attention kernels perform dynamic gathering across scattered physical blocks using custom CUDA kernels that act as a software MMU [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:113-125]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/paged_attention.md:1-175]()

---

## 4. Eviction Policies and Attention Sinks

When GPU memory is exhausted, eviction becomes mandatory. Naive sliding windows fail catastrophically due to **Attention Sinks**.

- **Numerical Instability of Sliding Windows**: Dropping the earliest tokens causes the SoftMax denominator and exponential scaling to collapse, creating a sequence-level perplexity cliff [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:52-84]().
- **Attention Sinks Constraint**: The first few tokens (Attention Sinks) must be permanently retained because all subsequent queries route attention mass to them due to causal mask visibility, stabilizing the numerical distribution [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:75-88]().
- **Informed Eviction Strategies**: 
  - *StreamingLLM*: Retains fixed Sink tokens plus a recent sliding window [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:98-115]().
  - *H2O (Heavy Hitter Oracle)*: Tracks cumulative attention scores to preserve high-scoring Heavy Hitters alongside Sinks and recent windows [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:117-151]().
  - *SnapKV*: Uses prefill-stage attention distributions to pre-select important token blocks [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:154-160]().

Sources: [09_inference_system/kv_cache/01_concepts/eviction/attention_sinks_and_eviction.md:1-160]()

---

## 5. Sparse Attention Taxonomy

Sparse attention methodologies balance memory bandwidth and computation by determining which tokens to read or approximate:

| Decision Timing | Route | Representative Methods |
| :--- | :--- | :--- |
| **Pre-computation** | Fixed Pattern | Sliding Window, Longformer, BigBird [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |
| **Dynamic Selection** | Content-Driven | StreamingLLM, Vegas, NSA/DSA, H2O [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |
| **Approximation via Compression** | Sub-Representation | CSA, HCA, Linformer [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:27-32]() |

A core insight across all sparse attention mechanisms is that *reading less data does not automatically mean storing less data*, because scanning or compressing full history often requires complete physical KV presence in GPU memory [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:116-119]().

Sources: [09_inference_system/kv_cache/01_concepts/basic/sparse_attention_taxonomy.md:1-140]()

---

## 6. Prefix Caching, RoPE, and Position-Aware Reuse

Prefix Caching enables high-efficiency reuse of identical prompt blocks across multiple requests, but Rotary Position Embeddings (RoPE) introduce strict constraints [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:1-7]().

- **Absolute Position Embedding Problem**: RoPE bakes absolute token positions into the numerical values of $K$ vectors (`content-identical != cache-identical`) [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:40-44]().
- **Bypassing Strategies**:
  - *Position-restricted Matching*: vLLM APC uses hash chaining where each block hash incorporates prior block hashes, restricting reuse to identical absolute offset ranges [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:80-90]().
  - *Nope + Re-RoPE*: Store only non-positional parts of $K$ (or use MLA's decoupled latent structure) and re-apply RoPE targeting new positions dynamically upon cache hit [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:91-105]().
  - *Rotary Correction*: Apply a rotation difference matrix $R_{m'-m}$ to already computed $K$ vectors without full re-computation (e.g., LMCache CacheBlend) [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:109-123]().

Sources: [09_inference_system/kv_cache/01_concepts/prefix_caching/rope_and_prefix_caching.md:1-164]()

---

## 7. Capacity Planning and CUDA Graph Execution

To eliminate CPU kernel launch overheads during generation steps, serving frameworks employ CUDA Graphs, which conflict directly with the dynamic nature of KV Cache block tables [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-5]().

- **Full CUDA Graph**: Treats `block_table` and `slot_mapping` as mutable graph input buffers updated by the CPU before each graph replay [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:44-60](). Requires fixed batch sizes handled via multi-size pre-recording (`cudagraph_capture_sizes`) with padding [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:61-76]().
- **Piecewise CUDA Graph**: Dissects the execution graph at attention boundaries. Operations reading block tables execute outside the graph, while stable tensor projections and FFN layers are captured as subgraphs, avoiding expensive re-captures during dynamic block changes [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:90-110]().

Diagram: Natural Language Space to Code Entity Space: CUDA Graph Execution Dispatch
```mermaid
graph TD
    A["User Request Batch"] --> B{"Batch Type / Dynamic State"}
    B -->|"Uniform Decode Batch"| C["Full CUDA Graph Execution"]
    B -->|"Mixed Prefill / Decode / KV Eviction"| D["Piecewise CUDA Graph Execution"]
    
    C --> E["vllm/worker/model_runner.py (execute_model)"]
    D --> E
    
    E --> F["vllm/v1/worker/gpu_worker.py"]
    F --> G["CudaGraphRunner.capture() / replay()"]
    G --> H["vllm/attention/backends/flash_attn.py"]
```
Sources: [09_inference_system/kv_cache/01_concepts/execution/01_vllm_cuda_graph.md:1-140]()

---

