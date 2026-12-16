<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces DuoAttention, a framework for enabling efficient long-context inference in Large Language Models (LLMs). DuoAttention significantly reduces both decoding and pre-filling memory usage and latency without compromising long-context abilities. For detailed architectural information, see [Architecture](#2), and for usage implementation details, see [Usage Guide](#5).

## What is DuoAttention?

DuoAttention is a novel approach that optimizes LLM inference by recognizing that not all attention heads require full context. The framework identifies which attention heads are critical for long-range dependencies (Retrieval Heads) and which primarily focus on recent tokens (Streaming Heads), then applies different KV cache strategies to each type.

```mermaid
flowchart LR
    subgraph "DuoAttention Framework"
        input["Input Tokens"] --> process["Attention Processing"]
        process --> split["Head Classification"]
        split --> retrieval["Retrieval Heads\n(~25% for MHA, ~50% for GQA)"]
        split --> streaming["Streaming Heads\n(~75% for MHA, ~50% for GQA)"]
        retrieval --> fullKV["Full KV Cache\n(All Tokens)"]
        streaming --> lightKV["Lightweight KV Cache\n(Sink + Recent Tokens)"]
        fullKV --> output["Model Output"]
        lightKV --> output
    end
```

Sources: [README.md:15-23]()

## Key Insight and Core Concept

DuoAttention is built on the observation that in long-context LLMs, only a fraction of attention heads—the Retrieval Heads—are critical for processing information across the entire context. The remaining heads—Streaming Heads—primarily focus on recent tokens and attention sinks, making full KV caching unnecessary for these heads.

By bifurcating attention heads and applying selective KV cache optimization, DuoAttention achieves significant memory and computational efficiency without sacrificing the model's ability to process long contexts.

```mermaid
graph TD
    subgraph "Standard Attention"
        std["All Attention Heads"] --> stdKV["Full KV Cache\nFor All Heads"]
        stdKV --> stdMem["High Memory Usage"]
        stdKV --> stdLat["High Latency"]
    end
    
    subgraph "DuoAttention"
        duo["Attention Heads"] --> classify["Classification"]
        classify --> rHeads["Retrieval Heads"]
        classify --> sHeads["Streaming Heads"]
        
        rHeads --> fullKV["Full KV Cache"]
        sHeads --> lightKV["Lightweight KV Cache\n(Sink Size + Recent Size)"]
        
        fullKV --> reducedMem["Reduced Memory Usage"]
        lightKV --> reducedMem
        fullKV --> reducedLat["Reduced Latency"]
        lightKV --> reducedLat
    end
```

Sources: [README.md:15-23](), [README.md:195-208]()

## System Components

DuoAttention consists of three primary components:

1. **Attention Head Classification**: An optimization-based algorithm that identifies which heads are Retrieval Heads and which are Streaming Heads
2. **KV Cache Management**: Different cache strategies for different head types
3. **Inference Optimization**: Mechanisms to efficiently process inputs through the bifurcated attention system

```mermaid
graph TD
    subgraph "DuoAttention System Components"
        train["Training Component"] --> optAlg["Optimization Algorithm"]
        optAlg --> synthData["Synthetic Data"]
        optAlg --> attnPat["Attention Pattern Identification"]
        attnPat --> headClass["Retrieval/Streaming Head Classification"]
        
        infer["Inference Component"] --> patch["Model Patching"]
        patch --> kvCache["KV Cache Management"]
        kvCache --> fullKV["Full KV Cache\n(For Retrieval Heads)"]
        kvCache --> lightKV["Lightweight KV Cache\n(For Streaming Heads)"]
        
        eval["Evaluation Component"] --> benchmarks["Benchmarks"]
        benchmarks --> effi["Efficiency Metrics"]
        benchmarks --> niah["Needle-in-a-Haystack"]
        benchmarks --> lb["LongBench"]
    end
```

Sources: [README.md:162-208]()

## Implementation and Integration

DuoAttention is designed to be easily integrated with existing HuggingFace transformer models. The framework provides functions for loading pretrained attention patterns, sparsifying attention heads, and enabling DuoAttention for model evaluation.

The implementation workflow follows these steps:
1. Load a pretrained model
2. Load the attention pattern for the model
3. Sparsify attention heads to the desired ratio
4. Enable DuoAttention with specified sink and recent sizes
5. Run inference with the optimized model

```mermaid
sequenceDiagram
    participant User
    participant Model as "HuggingFace Model"
    participant DuoAttn as "DuoAttention"
    
    User->>Model: Load pretrained model
    Note over User,Model: from_pretrained()
    User->>DuoAttn: Load attention pattern
    Note over User,DuoAttn: load_attn_pattern()
    User->>DuoAttn: Sparsify attention heads
    Note over User,DuoAttn: sparsify_attention_heads(sparsity=0.5)
    User->>DuoAttn: Enable DuoAttention
    Note over User,DuoAttn: enable_duo_attention_eval(sink_size=64, recent_size=256)
    DuoAttn->>Model: Patch model's attention mechanism
    User->>Model: Run inference with long context
    Model->>User: Generate output with reduced memory/latency
```

Sources: [README.md:114-153]()

## Performance Improvements

DuoAttention achieves significant efficiency improvements compared to standard attention mechanisms:

| Model Type | Memory Reduction (max) | Decoding Speedup (max) | Pre-filling Speedup (max) |
|------------|------------------------|------------------------|---------------------------|
| MHA Models | 2.55x                  | 2.18x                  | 1.73x                     |
| GQA Models | 1.67x                  | 1.50x                  | 1.63x                     |

When combined with quantization (8-bit weights and 4-bit KV cache), DuoAttention enables the Llama-3-8B model to process up to 3.3 million tokens on a single A100-80G GPU.

```mermaid
graph LR
    subgraph "Memory and Latency Reduction"
        input["KV Budget Reduction"] --> mha["MHA Models\n(25% Retrieval Heads)"]
        input --> gqa["GQA Models\n(50% Retrieval Heads)"]
        
        mha --> mhaMem["Memory: Up to 2.55x reduction"]
        mha --> mhaLat["Latency: Up to 2.18x reduction"]
        
        gqa --> gqaMem["Memory: Up to 1.67x reduction"]
        gqa --> gqaLat["Latency: Up to 1.50x reduction"]
    end
```

Sources: [README.md:195-214]()

## Supported Models

DuoAttention currently supports the following models with pretrained attention patterns:

- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

The framework can be extended to other transformer-based models with appropriate attention pattern training.

```mermaid
graph TD
    subgraph "DuoAttention Code Integration"
        duo["duo_attn"] --> utils["utils.py"]
        duo --> patch["patch.py"]
        
        utils --> load["load_attn_pattern()"]
        utils --> sparsify["sparsify_attention_heads()"]
        patch --> enable["enable_duo_attention_eval()"]
        
        load --> attnPat["Attention Pattern Files"]
        sparsify --> enable
        enable --> model["Patched Model"]
    end
```

Sources: [README.md:97-113](), [README.md:114-153]()

## Comparison with Other Approaches

DuoAttention differentiates itself from existing KV cache optimization methods by:

1. **Selective Optimization**: Only optimizing streaming heads while preserving full attention for retrieval heads
2. **Minimal Accuracy Impact**: Maintaining long-context abilities with minimal performance degradation
3. **Significant Efficiency Gains**: Achieving greater memory and latency reductions than general KV cache pruning approaches
4. **Training-Free Deployment**: Using pretrained patterns that can be applied to existing models without retraining

Table of DuoAttention results on LongBench compared to other KV cache optimization methods:

| Method | KV Budget Reduction | Accuracy Impact | Long-Context Ability |
|--------|---------------------|-----------------|----------------------|
| Full Attention | 1x (baseline) | None | Full |
| Uniform KV Cache Pruning | Variable | Significant at high rates | Compromised |
| Attention Sink | Minor | Minimal | Preserved |
| DuoAttention | Up to 4x | Minimal | Preserved |

Sources: [README.md:180-188]()

---

