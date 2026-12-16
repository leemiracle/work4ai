<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 2 Architecture · fetched 2026-11-22 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the architecture of DuoAttention, a framework that optimizes memory usage and inference latency for long-context LLMs by selectively applying KV cache strategies to different types of attention heads. The architecture section focuses on the core mechanisms and components that enable efficient long-context inference without compromising the model's capabilities. For information about how to train attention patterns, see [Attention Pattern Training](#3), and for evaluation methodologies, see [Evaluation Framework](#4).

## Core Concept

DuoAttention is based on a key insight: not all attention heads in an LLM require full attention across the entire context. By identifying which heads are critical for long-context understanding (Retrieval Heads) and which primarily focus on recent tokens (Streaming Heads), DuoAttention can optimize memory usage and computational efficiency.

```mermaid
flowchart TD
    subgraph "DuoAttention Architecture"
        direction LR
        input["Input Tokens"] --> model["LLM Model"]
        model --> attnLayer["Attention Layer"]
        
        attnLayer --> headBifurcation["Attention Head Bifurcation"]
        
        headBifurcation --> retrievalHeads["Retrieval Heads\n(~25% for MHA, ~50% for GQA)"]
        headBifurcation --> streamingHeads["Streaming Heads\n(~75% for MHA, ~50% for GQA)"]
        
        retrievalHeads --> fullKV["Full KV Cache\n(All tokens)"]
        streamingHeads --> lightKV["Lightweight KV Cache\n(Sink + Recent tokens)"]
        
        fullKV --> attnOutput["Attention Output"]
        lightKV --> attnOutput
        
        attnOutput --> modelOutput["Model Output"]
    end
```

Sources: [README.md:15-23]()

## System Overview

DuoAttention's architecture consists of three primary components:

1. **Attention Head Classification**: Identification of which attention heads function as Retrieval Heads vs. Streaming Heads
2. **KV Cache Optimization**: Application of selective KV cache strategies based on head classification
3. **Model Integration**: Framework for integrating DuoAttention into existing LLM architectures

```mermaid
flowchart LR
    subgraph "Implementation Architecture"
        direction TB
        loadModel["Load HF Model"] --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()"]
        sparsify --> enable["enable_duo_attention_eval()"]
        enable --> inference["Model Inference"]
    end
    
    subgraph "Runtime Components"
        direction TB
        enable -.- patchAttn["Patch Attention Modules"]
        patchAttn -.- bifurcation["Bifurcate Attention Heads"]
        bifurcation -.- kvCache["Optimize KV Cache"]
    end
```

Sources: [README.md:119-151]()

## Attention Head Bifurcation

The foundational concept of DuoAttention is the bifurcation of attention heads into two distinct categories:

### Retrieval Heads

Retrieval Heads are critical for long-context understanding and require full attention across all tokens. These heads function as information retrievers, needing to access information across the entire context window. For optimal performance, approximately 25% of heads in Multi-Head Attention (MHA) models and 50% of heads in Grouped-Query Attention (GQA) models are classified as Retrieval Heads.

### Streaming Heads

Streaming Heads primarily focus on recent tokens and attention sinks. These heads can operate efficiently using a lightweight KV cache that only stores a small subset of tokens:

- **Sink tokens**: A small number of tokens at the beginning of the sequence (typically 64)
- **Recent tokens**: A window of the most recent tokens (typically 256)

This approach significantly reduces memory requirements without compromising model performance.

```mermaid
flowchart TD
    subgraph "Attention Head Classification"
        modelHeads["All Model Attention Heads"]
        
        modelHeads --> classify["Classification Process"]
        classify --> retrievalHeads["Retrieval Heads"]
        classify --> streamingHeads["Streaming Heads"]
        
        subgraph "Retrieval Head Characteristics"
            retrievalPattern["Long-Range Information Retrieval"]
            retrievalMemory["Full Key-Value Cache"]
            retrievalHeads --- retrievalPattern
            retrievalHeads --- retrievalMemory
        end
        
        subgraph "Streaming Head Characteristics"
            streamingPattern["Recent + Sink Token Focus"]
            streamingMemory["Lightweight Key-Value Cache"]
            streamingHeads --- streamingPattern
            streamingHeads --- streamingMemory
        end
    end
```

Sources: [README.md:15-20]()

## KV Cache Optimization

DuoAttention implements two different KV cache strategies based on the attention head classification:

### Full KV Cache for Retrieval Heads

Retrieval Heads use a conventional full KV cache that stores key and value states for all tokens in the sequence. This ensures these heads can access any information across the entire context.

### Lightweight KV Cache for Streaming Heads

Streaming Heads use a significantly smaller KV cache that only stores:

1. **Sink Tokens**: Usually the first 64 tokens in the sequence
2. **Recent Tokens**: The most recent tokens (typically 256)

This optimization dramatically reduces memory usage and computational cost while preserving model performance.

```mermaid
flowchart TD
    subgraph "KV Cache Strategies"
        direction LR
        
        subgraph "Full KV Cache"
            fullKV["Complete Key-Value Cache"]
            token1["Token 1"] --> fullKV
            token2["Token 2"] --> fullKV
            tokenN["Token N"] --> fullKV
        end
        
        subgraph "Lightweight KV Cache"
            lightKV["Reduced Key-Value Cache"]
            
            subgraph "Sink Tokens"
                sinkToken1["Token 1"] --> lightKV
                sinkToken2["Token 2"] --> lightKV
                sinkTokenS["Token S (sink_size)"] --> lightKV
            end
            
            subgraph "Recent Tokens"
                recentToken1["Token N-R+1"] --> lightKV
                recentToken2["Token N-R+2"] --> lightKV
                recentTokenR["Token N (recent_size)"] --> lightKV
            end
        end
    end
```

Sources: [README.md:20-22]()

## Implementation Details

The implementation of DuoAttention consists of several key components:

### Core Functions

1. **`load_attn_pattern`**: Loads pre-trained attention patterns that identify which heads should be treated as Retrieval Heads
2. **`sparsify_attention_heads`**: Adjusts the attention head patterns to achieve a desired sparsity level
3. **`enable_duo_attention_eval`**: Patches the model's attention mechanism to implement DuoAttention

```mermaid
classDiagram
    class DuoAttentionUtils {
        +load_attn_pattern(pattern_path)
        +sparsify_attention_heads(attn_heads, sparsity)
    }
    
    class DuoAttentionPatch {
        +enable_duo_attention_eval(model, attn_heads, sink_size, recent_size)
        -patch_attention_module()
        -bifurcate_heads()
        -optimize_kv_cache()
    }
    
    DuoAttentionUtils -- DuoAttentionPatch : uses
```

### Integration Workflow

The workflow for integrating DuoAttention with an existing model involves the following steps:

1. Load the pre-trained LLM model using Hugging Face's model loading utilities
2. Load the attention pattern using `load_attn_pattern`
3. Sparsify the attention heads to achieve the desired ratio of Retrieval vs. Streaming Heads
4. Enable DuoAttention on the model using `enable_duo_attention_eval`
5. Move the model to the desired device (e.g., GPU)
6. Perform inference with the optimized model

This process is demonstrated in the following code snippet from the README:

```python
# Load the model
model = transformers.AutoModelForCausalLM.from_pretrained(
    "models/Llama-3-8B-Instruct-Gradient-1048k",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    attn_implementation="eager",
)

# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)
```

Sources: [README.md:119-151]()

## Performance Characteristics

DuoAttention delivers significant performance improvements by optimizing KV cache usage:

### Memory Usage Reduction
- Up to 2.55x reduction for Multi-Head Attention (MHA) models
- Up to 1.67x reduction for Grouped-Query Attention (GQA) models

### Latency Improvements
- Decoding: Up to 2.18x speedup for MHA and 1.50x for GQA models
- Pre-filling: Up to 1.73x speedup for MHA and 1.63x for GQA models

These improvements scale with context length, approaching the inverse of the retrieval head ratios as context length increases.

```mermaid
flowchart TD
    subgraph "Memory and Latency Improvements"
        direction TB
        duo["DuoAttention"]
        
        duo --> mha["Multi-Head Attention (MHA)"]
        duo --> gqa["Grouped-Query Attention (GQA)"]
        
        mha --> mhaMemory["Memory: Up to 2.55x reduction"]
        mha --> mhaDecoding["Decoding: Up to 2.18x speedup"]
        mha --> mhaPrefilling["Pre-filling: Up to 1.73x speedup"]
        
        gqa --> gqaMemory["Memory: Up to 1.67x reduction"]
        gqa --> gqaDecoding["Decoding: Up to 1.50x speedup"]
        gqa --> gqaPrefilling["Pre-filling: Up to 1.63x speedup"]
    end
```

Sources: [README.md:196-214]()

## Supported Models

DuoAttention currently supports several long-context models:

| Model | Type | Context Length | Optimal Retrieval Head Ratio |
|-------|------|-----------------|------------------------------|
| Llama-2-7B-32K-Instruct | MHA | 32K | 25% |
| Llama-3-8B-Instruct-Gradient-1048k | GQA | 1048K | 50% |
| Llama-3-8B-Instruct-Gradient-4194k | GQA | 4194K | 50% |
| Mistral-7B-Instruct-v0.2 | GQA | Standard | 50% |
| Mistral-7B-Instruct-v0.3 | GQA | Standard | 50% |
| Meta-Llama-3.1-8B-Instruct | GQA | Standard | 50% |

Sources: [README.md:103-108](), [README.md:115-116]()

## Relationship to Other Components

DuoAttention is part of a larger framework that includes attention pattern training and evaluation components. For more details on these related systems, see:

- [Attention Pattern Training](#3) for understanding how retrieval heads are identified
- [Attention Heads Classification](#2.1) for deeper details on the classification process
- [KV Cache Optimization](#2.2) for in-depth explanation of the caching strategies
- [Evaluation Framework](#4) for benchmarking and performance assessment

---

