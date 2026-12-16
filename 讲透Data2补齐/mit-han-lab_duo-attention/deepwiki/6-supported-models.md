<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 6 Supported Models · fetched 2026-11-22 -->

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json)
- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv)

</details>



This document provides a comprehensive reference of the models officially supported by the DuoAttention framework. It details the model architectures, context length capabilities, and available attention patterns that are compatible with the DuoAttention optimization technique. For information about how to implement DuoAttention with these models, see [Usage Guide](#5).

## Officially Supported Models

DuoAttention currently supports several long-context large language models (LLMs) that can benefit from the memory and latency optimizations. The framework has been specifically tested and validated with the following models:

```mermaid
graph TD
    subgraph "Supported Model Architectures"
        root["DuoAttention Compatible Models"]
        root --> mha["Multi-Head Attention (MHA) Models"]
        root --> gqa["Grouped Query Attention (GQA) Models"]
        
        mha --> llama2["Llama-2-7B-32K-Instruct"]
        
        gqa --> llama3["Llama-3 Models"]
        gqa --> mistral["Mistral Models"]
        
        llama3 --> llama3_1048k["Llama-3-8B-Instruct-Gradient-1048k"]
        llama3 --> llama3_4194k["Llama-3-8B-Instruct-Gradient-4194k"]
        llama3 --> llama3_1_8b["Meta-Llama-3.1-8B-Instruct"]
        
        mistral --> mistral_v02["Mistral-7B-Instruct-v0.2"]
        mistral --> mistral_v03["Mistral-7B-Instruct-v0.3"]
    end
```

Sources: [README.md:103-108]()

### MHA vs. GQA Models

DuoAttention optimization behaves differently depending on the attention mechanism of the model:

| Attention Type | Models | Optimal Retrieval Head Ratio | Memory Reduction | Latency Improvement |
|----------------|--------|------------------------------|------------------|---------------------|
| Multi-Head Attention (MHA) | Llama-2-7B | ~25% | Up to 2.55x | Up to 2.18x |
| Grouped Query Attention (GQA) | Llama-3-8B, Mistral-7B | ~50% | Up to 1.67x | Up to 1.50x |

Sources: [README.md:195-196](), [README.md:205-207]()

## Context Length Capabilities

The supported models have varying maximum context length capabilities, which can be further extended with DuoAttention optimization:

```mermaid
graph LR
    subgraph "Model Context Windows"
        models["DuoAttention-Compatible Models"]
        models --> llama2["Llama-2-7B-32K\n32K tokens"]
        models --> llama3_1048k["Llama-3-8B-1048K\n1048K tokens"]
        models --> llama3_4194k["Llama-3-8B-4194K\n4194K tokens"]
        models --> mistral["Mistral-7B-Instruct\n32K+ tokens"]
        models --> llama3_1["Meta-Llama-3.1-8B\n128K tokens"]
    end
    
    subgraph "With Quantization (W8A8KV4)"
        models --> quantized["Llama-3-8B with DuoAttn + W8A8KV4\n3.3M tokens on A100-80G"]
    end
```

Sources: [README.md:210-214]()

## Attention Pattern Availability

DuoAttention requires pretrained attention head patterns to identify which heads should be treated as retrieval heads vs. streaming heads. The repository provides these patterns for all supported models:

```mermaid
graph TB
    subgraph "Attention Pattern Files"
        attn["attn_patterns/"]
        
        attn --> pat_llama2["Llama-2-7B-32K-Instruct/"]
        attn --> pat_llama3_1048k["Llama-3-8B-Instruct-Gradient-1048k/"]
        attn --> pat_llama3_4194k["Llama-3-8B-Instruct-Gradient-4194k/"]
        attn --> pat_mistral_v02["Mistral-7B-Instruct-v0.2/"]
        attn --> pat_mistral_v03["Mistral-7B-Instruct-v0.3/"]
        attn --> pat_llama3_1["Meta-Llama-3.1-8B-Instruct/"]
        
        pat_llama3_1 --> pattern_file["lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/\nfull_attention_heads.tsv\nconfig.json"]
    end
```

Sources: [README.md:115-116](), [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv](), [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Model-Specific Optimization Characteristics

The effectiveness of DuoAttention varies across different model architectures:

### MHA Models (e.g., Llama-2-7B)

```mermaid
flowchart TD
    subgraph "MHA Model with DuoAttention"
        input["Input Tokens"]
        input --> attn["Attention Mechanism"]
        attn --> split["Head Classification"]
        split --> ret["Retrieval Heads\n~25% of Heads"]
        split --> str["Streaming Heads\n~75% of Heads"]
        ret --> full["Full KV Cache"]
        str --> light["Lightweight KV Cache\nSink: 64 tokens\nRecent: 256 tokens"]
        full & light --> output["Model Output"]
    end
```

### GQA Models (e.g., Llama-3-8B, Mistral-7B)

```mermaid
flowchart TD
    subgraph "GQA Model with DuoAttention"
        input["Input Tokens"]
        input --> attn["Attention Mechanism"]
        attn --> split["Head Classification"]
        split --> ret["Retrieval Heads\n~50% of Heads"]
        split --> str["Streaming Heads\n~50% of Heads"]
        ret --> full["Full KV Cache"]
        str --> light["Lightweight KV Cache\nSink: 64 tokens\nRecent: 256 tokens"]
        full & light --> output["Model Output"]
    end
```

Sources: [README.md:195-196](), [README.md:205-207]()

## Quantized Models for Demo

For demonstration purposes, DuoAttention also supports quantized versions of Llama-3 models:

| Model | Quantization | Context Length | Hardware Requirements |
|-------|--------------|----------------|------------------------|
| Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel | W8A8KV4 (8-bit weights, 8-bit activations, 4-bit KV cache) | 1048K tokens | Single A100 GPU |
| Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel | W8A8KV4 (8-bit weights, 8-bit activations, 4-bit KV cache) | Up to 3.3M tokens | Single A100-80G GPU |

Sources: [README.md:110-112](), [README.md:210-214]()

## Implementation Notes

When applying DuoAttention to the supported models, the following default configurations are recommended:

```mermaid
flowchart LR
    subgraph "Implementation Pipeline"
        load["load_attn_pattern()\nFrom attn_patterns directory"]
        load --> sparsify["sparsify_attention_heads()\nMHA: sparsity=0.75\nGQA: sparsity=0.5"]
        sparsify --> enable["enable_duo_attention_eval()\nsink_size=64\nrecent_size=256"]
    end
```

Sources: [README.md:119-148]()

The optimal sparsity values (percentage of heads treated as streaming heads) are:
- For MHA models like Llama-2-7B: 75% streaming heads (25% retrieval heads)
- For GQA models like Llama-3-8B and Mistral-7B: 50% streaming heads (50% retrieval heads)

These sparsity ratios have been empirically determined to provide the best balance between memory/latency reduction and maintaining accuracy on benchmarks like Needle-in-a-Haystack and LongBench.

Sources: [README.md:170-176](), [README.md:177-188]()

## Custom Model Support

While the models listed above are officially supported and have pretrained patterns available, DuoAttention can potentially be applied to other models by training custom attention patterns using the provided training scripts. For information about training your own patterns, see [Attention Pattern Training](#3).

Sources: [README.md:167-169]()

---

