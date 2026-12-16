<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)

</details>



Quest is a query-aware sparsity framework for efficient long-context large language model (LLM) inference. It reduces memory bandwidth consumption during attention computation by selectively loading only critical portions of the key-value (KV) cache based on query-dependent token criticality estimation.

## Purpose and Motivation

As context windows for LLMs expand to 128K or 1M tokens, inference speed degrades significantly. The primary bottleneck is loading large KV caches during self-attention—a memory bandwidth-bound operation. While previous work (H2O, StreamingLLM) showed that a small subset of critical tokens dominates attention outcomes, Quest recognizes that **token criticality is query-dependent**.

### Key Innovation

Quest implements a query-aware token criticality estimation algorithm with three core mechanisms:

1. **Page-based KV Cache Organization**: The `paged_kv_t` structure [kernels/include/decode/decode_page.cuh]() organizes the KV cache into fixed-size pages (default 16 tokens per page)
2. **Min/Max Metadata Tracking**: Each page maintains min/max Key values for efficient criticality estimation without loading actual data
3. **Selective Page Loading**: Only the top-K critical pages (controlled by `token_budget` parameter) are loaded for attention computation

This approach achieves:
- Up to **7.03× self-attention speedup**
- Up to **2.23× end-to-end inference latency reduction**
- **Negligible accuracy loss** on long-context benchmarks

For installation instructions, see [Installation](#1.1). For quick usage examples, see [Quick Start](#1.2).

Sources:
- [README.md:1-17]()
- [README.md:102-104]()

## System Architecture

### High-Level Component Overview

Quest consists of four primary layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph "Quest Framework Core"
        QuestAttn["QuestAttention Module<br/>quest/models/QuestAttention.py"]
        KVCache["paged_kv_t Structure<br/>kernels/include/decode/decode_page.cuh"]
        CUDAKernels["CUDA Kernels<br/>AppendPagedKVCache*<br/>QKApplyRotaryInPlace"]
    end
    
    subgraph "Model Integration Layer"
        HFPatch["Model Patching<br/>evaluation/llama.py<br/>evaluation/mistral.py"]
        FlashAttn["Flash Attention 2<br/>optimized baseline"]
        QuestModel["quest.LlamaForCausalLM<br/>quest.MistralForCausalLM"]
    end
    
    subgraph "Python Bindings"
        PyBind["_kernels Module<br/>quest/ops/csrc/"]
        TorchOps["PyTorch Operators<br/>torch.ops.quest.*"]
    end
    
    subgraph "Evaluation & Benchmarking"
        LongBench["LongBench Tasks<br/>evaluation/pred/"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey.py"]
        PPL["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
        Bench["Efficiency Benchmarks<br/>scripts/bench_*.sh"]
    end
    
    CUDAKernels --> PyBind
    PyBind --> TorchOps
    TorchOps --> QuestAttn
    QuestAttn --> KVCache
    QuestAttn --> QuestModel
    HFPatch --> QuestModel
    FlashAttn --> QuestModel
    
    QuestModel --> LongBench
    QuestModel --> Passkey
    QuestModel --> PPL
    QuestModel --> Bench
```

**Core Layer**: The `QuestAttention` class [quest/models/QuestAttention.py]() implements query-aware page selection. It manages the `paged_kv_t` structure and coordinates CUDA kernel invocations.

**Integration Layer**: Model-specific patching code [evaluation/llama.py]() and [evaluation/mistral.py]() replaces standard attention with `QuestAttention` in HuggingFace Transformers models.

**Bindings Layer**: PyBind11 operators [quest/ops/csrc/]() expose CUDA kernels to PyTorch via the `_kernels` extension module, accessible as `torch.ops.quest.*`.

**Evaluation Layer**: Comprehensive benchmarks test accuracy (LongBench, Passkey, PG-19) and efficiency (kernel-level and end-to-end) across multiple token budgets.

Sources:
- [README.md:105-106]()
- [quest/models/QuestAttention.py]()
- [evaluation/llama.py]()
- [evaluation/mistral.py]()
- [quest/ops/CMakeLists.txt]()

## Inference Pipeline

Quest operates in two distinct phases: **prefill** and **decode**. Each phase uses specialized CUDA kernels optimized for its access patterns.

### Two-Phase Inference Architecture

```mermaid
flowchart TB
    subgraph "Prefill Phase"
        Input["Input Prompt<br/>up to 128K tokens"]
        Tokenizer["AutoTokenizer.encode"]
        PrefillAttn["QuestAttention.forward<br/>full_cache=True"]
        PrefillKV["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_cache.cu"]
        InitCache["Initialize paged_kv_t<br/>with min/max metadata"]
    end
    
    subgraph "Decode Phase Loop"
        DecodeAttn["QuestAttention.forward<br/>single token"]
        Criticality["compute_quantized_weight<br/>query @ min/max"]
        TopK["select_pages_topk<br/>based on token_budget"]
        DecodeKV["AppendPagedKVCacheDecode<br/>append new K/V"]
        FlashAttn2["flash_attn_with_kvcache<br/>on selected pages"]
        Sample["Sampling<br/>top-k/top-p"]
    end
    
    Input --> Tokenizer
    Tokenizer --> PrefillAttn
    PrefillAttn --> PrefillKV
    PrefillKV --> InitCache
    InitCache --> DecodeAttn
    
    DecodeAttn --> Criticality
    Criticality --> TopK
    TopK --> DecodeKV
    DecodeKV --> FlashAttn2
    FlashAttn2 --> Sample
    Sample --> DecodeAttn
```

### Prefill Phase

During prefill, the entire input context is processed in a single forward pass:

1. **Tokenization**: Input text converted to token IDs via `AutoTokenizer`
2. **Full Attention**: `QuestAttention.forward()` processes all tokens with full KV cache
3. **Cache Initialization**: `AppendPagedKVCachePrefill` [kernels/src/append_paged_kv_cache.cu]() populates `paged_kv_t` and computes min/max metadata per page
4. **RoPE Application**: `QKApplyRotaryInPlace` [kernels/src/qk_apply_rope.cu]() applies rotary position embeddings

### Decode Phase

Token generation proceeds autoregressively with query-aware page selection:

1. **Query Projection**: Current token projected via `self.q_proj`
2. **Criticality Estimation**: `compute_quantized_weight()` approximates attention scores using query vector and cached min/max values per page
3. **Page Selection**: `select_pages_topk()` selects top-K pages based on `token_budget` parameter (e.g., 256, 512, 2048)
4. **KV Update**: `AppendPagedKVCacheDecode` appends new key/value to selected pages
5. **Sparse Attention**: `flash_attn_with_kvcache()` computes attention only on selected pages
6. **Sampling**: Generated logits sampled to produce next token

The `token_budget` parameter controls the memory-accuracy tradeoff. Lower budgets (256-512) maximize speedup; higher budgets (8192-32768) approximate full attention.

Sources:
- [README.md:14-17]()
- [quest/models/QuestAttention.py]()
- [kernels/src/append_paged_kv_cache.cu]()
- [kernels/src/qk_apply_rope.cu]()

## Core Implementation Components

### QuestAttention Module

The `QuestAttention` class [quest/models/QuestAttention.py]() is the primary interface replacing standard attention in transformer models. Key methods:

| Method | Purpose |
|--------|---------|
| `quest_init()` | Initializes page table and metadata structures for KV cache |
| `forward()` | Main attention computation with query-aware page selection |
| `compute_quantized_weight()` | Estimates page criticality using query and min/max metadata |
| `select_pages_topk()` | Selects top-K critical pages based on token budget |

The module integrates with HuggingFace Transformers by replacing the attention layer in `LlamaForCausalLM` and `MistralForCausalLM`:

> Based on the [Huggingface Transformers](https://github.com/huggingface/transformers/blob/main/src/transformers/models/llama/modeling_llama.py), we enable a KV-Cache manager which supports query-aware sparsity as shown in `quest/models/QuestAttention.py`.

Sources:
- [README.md:106-107]()
- [quest/models/QuestAttention.py]()

### Paged KV Cache Data Structure

The `paged_kv_t` structure [kernels/include/decode/decode_page.cuh]() organizes KV cache with the following schema:

```mermaid
graph LR
    subgraph "paged_kv_t Structure"
        PageTable["page_table<br/>int32_t* indices"]
        KData["k_data<br/>paged key tensors"]
        VData["v_data<br/>paged value tensors"]
        MinMax["min_values / max_values<br/>per-page metadata"]
    end
    
    subgraph "Page Organization"
        Page0["Page 0<br/>tokens 0-15"]
        Page1["Page 1<br/>tokens 16-31"]
        PageN["Page N<br/>tokens N*16 to N*16+15"]
    end
    
    PageTable --> Page0
    PageTable --> Page1
    PageTable --> PageN
    
    KData --> Page0
    VData --> Page0
    MinMax --> Page0
```

**Key Features**:
- **Page Size**: 16 tokens per page (configurable via `page_size` parameter)
- **Min/Max Metadata**: Each page stores min/max values across the key dimension, enabling efficient criticality estimation without loading full data
- **Indirection**: `page_table` provides indirection for non-contiguous page allocation
- **Memory Layout**: Optimized for coalesced GPU memory access

Sources:
- [kernels/include/decode/decode_page.cuh]()

### CUDA Kernel Operations

Quest implements specialized CUDA kernels for page-based KV cache operations:

```mermaid
graph TB
    subgraph "Prefill Kernels"
        PrefillKV["AppendPagedKVCachePrefill<br/>kernels/src/append_paged_kv_cache.cu"]
        PrefillRoPE["apply_rope_prefill<br/>batch processing"]
    end
    
    subgraph "Decode Kernels"
        DecodeKV["AppendPagedKVCacheDecode<br/>single token append"]
        DecodeRoPE["QKApplyRotaryInPlace<br/>kernels/src/qk_apply_rope.cu"]
    end
    
    subgraph "Attention Kernels"
        FlashAttn["flash_attn_with_kvcache<br/>from flash-attn library"]
        PagedAttn["sparse attention<br/>on selected pages"]
    end
    
    PrefillKV --> FlashAttn
    DecodeKV --> PagedAttn
    PrefillRoPE --> PrefillKV
    DecodeRoPE --> DecodeKV
```

**Kernel Specifications**:

| Kernel | File | Purpose |
|--------|------|---------|
| `AppendPagedKVCachePrefill` | [kernels/src/append_paged_kv_cache.cu]() | Batch append K/V during prefill, compute min/max metadata |
| `AppendPagedKVCacheDecode` | [kernels/src/append_paged_kv_cache.cu]() | Single-token append during decode, update metadata |
| `QKApplyRotaryInPlace` | [kernels/src/qk_apply_rope.cu]() | Apply RoPE to query and key tensors in-place |

These kernels are exposed to Python via PyBind11 [quest/ops/csrc/]() and built using:

```
cd quest/ops
bash setup.sh
```

Sources:
- [README.md:51-56]()
- [quest/ops/CMakeLists.txt]()
- [kernels/src/append_paged_kv_cache.cu]()
- [kernels/src/qk_apply_rope.cu]()

## Model Integration and Support

### Integration Architecture

Quest integrates with HuggingFace Transformers through model-specific patching:

```mermaid
graph TB
    subgraph "Original Models"
        HFLlama["transformers.LlamaForCausalLM"]
        HFMistral["transformers.MistralForCausalLM"]
    end
    
    subgraph "Patching Layer"
        LlamaPatch["evaluation/llama.py<br/>patch_llama_attention()"]
        MistralPatch["evaluation/mistral.py<br/>patch_mistral_attention()"]
    end
    
    subgraph "Quest Models"
        QuestLlama["quest.LlamaForCausalLM<br/>with QuestAttention"]
        QuestMistral["quest.MistralForCausalLM<br/>with QuestAttention"]
    end
    
    HFLlama --> LlamaPatch
    HFMistral --> MistralPatch
    LlamaPatch --> QuestLlama
    MistralPatch --> QuestMistral
```

The patching process:
1. Loads pre-trained HuggingFace model
2. Replaces each `LlamaAttention` / `MistralAttention` layer with `QuestAttention`
3. Initializes paged KV cache structures via `quest_init()`
4. Preserves original weights—no retraining required

Sources:
- [evaluation/llama.py]()
- [evaluation/mistral.py]()

### Supported Model Families

Quest supports multiple model families with extended context windows:

| Model Family | Max Context Length | Configuration File | Status |
|--------------|-------------------|-------------------|--------|
| LongChat-7B-v1.5-32K | 32K tokens | `model2path.json` | ✓ Stable |
| Yarn-Llama-2-7B-128K | 128K tokens | `model2path.json` | ✓ Stable |
| Llama-3.1-8B-Instruct | 128K tokens | `model2path.json` | ✓ Recent |
| Mistral-v0.3-7B | 32K tokens | `model2path.json` | ✓ Recent |

Recent updates:
> [2024/10] 🔥 We released Quest support for the **Llama-3.1** and **Mistral-v0.3** model family!

All models use configuration files in `evaluation/configs/`:
- `model2path.json`: Maps model names to HuggingFace paths
- `model2maxlen.json`: Specifies maximum context length per model

Sources:
- [README.md:8-9]()
- [README.md:58-59]()
- [evaluation/configs/model2path.json]()
- [evaluation/configs/model2maxlen.json]()

## Performance Characteristics

### Speedup Results

Quest achieves significant performance improvements over full-cache attention baselines:

| Metric | Improvement | Evaluation Method |
|--------|-------------|------------------|
| Self-attention speedup | Up to 7.03× | Kernel-level benchmarks with NVBench |
| End-to-end inference latency reduction | Up to 2.23× | Text generation on 32K-128K contexts |
| Accuracy impact | Negligible | LongBench, Passkey, PG-19 perplexity |

### Token Budget Trade-offs

The `token_budget` parameter controls the memory-accuracy trade-off:

| Token Budget | Use Case | Expected Speedup | Accuracy |
|-------------|----------|-----------------|----------|
| 256-512 | Maximum efficiency, simple tasks | 4-7× attention speedup | Slight degradation |
| 1024-2048 | Balanced, most long-context tasks | 2-4× attention speedup | Minimal degradation |
| 8192-32768 | High accuracy, complex reasoning | 1.2-1.5× attention speedup | Near-identical |

The following visualization from the README demonstrates end-to-end efficiency:

![End-to-end efficiency](./assets/figures/fig_e2e.png)

**Evaluation Hardware**:
- NVIDIA Ada6000 GPU
- NVIDIA RTX 4090 GPU
- CUDA 12.4

**Evaluation Datasets**:
- LongBench: 6 tasks including qasper, narrativeqa, hotpotqa
- Passkey Retrieval: Information retrieval at varying depths
- PG-19: Perplexity on continuous text (8192 token sequences)

Sources:
- [README.md:16-17]()
- [README.md:102-104]()
- [README.md:58-73]()
- [README.md:76]()

## Evaluation Framework

Quest provides a comprehensive two-dimensional evaluation strategy covering accuracy and efficiency:

### Accuracy Benchmarks

```mermaid
graph TB
    subgraph "Accuracy Evaluation Suite"
        LongBench["LongBench<br/>evaluation/pred/*.py"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey.py"]
        PG19["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
    end
    
    subgraph "LongBench Tasks"
        Task1["qasper<br/>question answering"]
        Task2["narrativeqa<br/>reading comprehension"]
        Task3["hotpotqa<br/>multi-hop reasoning"]
        Task4["triviaqa<br/>knowledge retrieval"]
        Task5["repobench-p<br/>code completion"]
        Task6["lcc<br/>Chinese tasks"]
    end
    
    subgraph "Configuration"
        Configs["evaluation/configs/<br/>dataset2prompt.json<br/>dataset2maxlen.json"]
    end
    
    LongBench --> Task1
    LongBench --> Task2
    LongBench --> Task3
    LongBench --> Task4
    LongBench --> Task5
    LongBench --> Task6
    
    Configs --> LongBench
    Configs --> Passkey
    Configs --> PG19
```

**Evaluation Scripts**:
- `scripts/passkey.sh`: Passkey retrieval across multiple depths and context lengths
- `scripts/longbench.sh`: LongBench evaluation with different token budgets
- `scripts/ppl_eval.sh`: PG-19 perplexity measurement

Sources:
- [README.md:58-73]()
- [scripts/passkey.sh]()
- [scripts/longbench.sh]()
- [scripts/ppl_eval.sh]()

### Efficiency Benchmarks

```mermaid
graph TB
    subgraph "Kernel-Level"
        UnitTests["Unit Tests<br/>kernels/src/test/<br/>googletest framework"]
        NVBench["Performance Benchmarks<br/>kernels/src/bench/<br/>NVBench profiling"]
    end
    
    subgraph "End-to-End"
        E2EBench["Text Generation<br/>scripts/bench_textgen.py"]
        Profile["Profiling<br/>scripts/profile_textgen.py"]
    end
    
    subgraph "Test Execution"
        Run1["./test_batch_decode<br/>correctness verification"]
        Run2["./bench_batch_decode<br/>throughput measurement"]
        Run3["bench_efficiency_e2e.sh<br/>full pipeline"]
    end
    
    UnitTests --> Run1
    NVBench --> Run2
    E2EBench --> Run3
    Profile --> Run3
```

**Benchmark Scripts**:
- `scripts/bench_efficiency_e2e.sh`: End-to-end inference benchmarks
- `scripts/bench_kernels.sh`: Kernel-level performance comparison with FlashInfer baseline

**Testing Commands**:
```bash
# Kernel correctness
cd kernels/build
./test_batch_decode

# Kernel performance  
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]

# End-to-end benchmarks
bash scripts/bench_efficiency_e2e.sh
```

Sources:
- [README.md:75-116]()
- [scripts/bench_efficiency_e2e.sh]()
- [scripts/bench_kernels.sh]()

## Quick Usage Examples

Quest provides example scripts demonstrating basic usage:

### Text Generation Example

```bash
python3 scripts/example_textgen.py
```

Demonstrates long-context summarization with `LongChat-7B-v1.5-32K` model. Sample output:

![Example output](./assets/figures/fig-examples.png)

### Interactive Demo

```bash
python3 scripts/example_demo.py
```

Provides a text user interface (TUI) comparing Quest against baselines:
- Standard Transformers with full KV cache
- FlashInfer baseline
- Quest with configurable token budgets (256, 512, 1024, 2048)

The demo visualizes speedup for custom input prompts (up to 32K tokens).

![Interactive demo](./assets/figures/demo.gif)

Example speedup: Quest with 2048 token budget achieves 1.7× speedup on FP16 LongChat-7B-v1.5-32K with 32K input.

Sources:
- [README.md:118-126]()
- [scripts/example_textgen.py]()
- [scripts/example_demo.py]()

## Related Wiki Pages

For detailed information about specific components, see:
- [Query-Aware Sparsity](#2.1)
- [Paged KV Cache](#2.2)
- [Quest Attention Mechanism](#2.3)
- [CUDA Kernels](#3.1)
- [Model Integration](#3.2)
- [PyTorch Extension](#3.3)
- [Text Generation Examples](#4.1)
- [Evaluation](#5)

---

