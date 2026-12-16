# Page: Overview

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

# Page: Architecture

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

# Page: Attention Heads Classification

# Attention Heads Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv)

</details>



## Purpose and Scope

This document details how DuoAttention classifies transformer attention heads into two categories: Retrieval Heads and Streaming Heads. This classification is fundamental to DuoAttention's approach to efficient long-context LLM inference. For information about how these different head types use optimized KV caches, see [KV Cache Optimization](#2.2).

## Overview of Attention Head Classification

DuoAttention's core innovation lies in its recognition that not all attention heads in a transformer model require full attention across the entire context length. Through careful analysis and optimization, attention heads are bifurcated into two distinct categories with different computational requirements:

```mermaid
flowchart TD
    input["Input Tokens"] --> attnHeads["LLM Attention Heads"]
    attnHeads --> classify["Head Classification Algorithm"]
    
    classify --> retrieval["Retrieval Heads
    (~25% for MHA models)
    (~50% for GQA models)"]
    
    classify --> streaming["Streaming Heads
    (~75% for MHA models)
    (~50% for GQA models)"]
    
    retrieval --> fullKV["Full KV Cache
    Attends to all tokens in context"]
    
    streaming --> lightKV["Lightweight KV Cache
    Attends only to:
    - Sink tokens (~64)
    - Recent tokens (~256)"]
    
    fullKV & lightKV --> output["Model Output"]
```

Sources: [README.md:16-22]()

## Types of Attention Heads

### Retrieval Heads

Retrieval Heads are attention heads that require access to the full context to maintain model performance. These heads are critical for:

- Long-range information retrieval
- Comprehensive context understanding
- Maintaining LLM long-context abilities

### Streaming Heads

Streaming Heads primarily focus on local context and do not require access to the full history. They typically attend to:

- Recent tokens in the sequence
- Attention sink tokens (first few tokens in the context)

This pattern allows for significant optimization without compromising model performance.

```mermaid
flowchart LR
    subgraph "Attention Pattern Comparison"
        subgraph "Retrieval Head"
            r1["Current Token"] --> r2["Attends to ALL previous tokens"]
        end
        
        subgraph "Streaming Head"
            s1["Current Token"] --> s2["Attends only to SINK tokens + RECENT tokens"]
        end
    end
```

Sources: [README.md:15-22]()

## Classification Methodology

DuoAttention uses a systematic approach to identify which attention heads function as retrieval heads versus streaming heads:

```mermaid
flowchart TD
    subgraph "Attention Pattern Training Process"
        model["Pretrained LLM Model"] --> synth["Synthetic Data Generation"]
        synth --> train["Optimization Algorithm Training"]
        train --> weights["Attention Head Weights"]
        weights --> patterns["full_attention_heads.tsv"]
        patterns --> load["load_attn_pattern()"]
        load --> sparsify["sparsify_attention_heads()"]
        sparsify --> classified["Classified Attention Head Patterns"]
    end
```

### Training Process

The classification is determined using a lightweight, optimization-based algorithm with synthetic data:

1. **Synthetic Data Generation**: Specifically designed to test attention head behavior with long contexts
2. **Training Algorithm**: Optimizes weights to identify which heads need full attention
3. **Weight Calculation**: Heads are assigned scores between 0 and 1, indicating their retrieval importance

The results are stored in `full_attention_heads.tsv` files within the `attn_patterns` directory, organized by model.

Sources: [README.md:164-169](), [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv:1-33]()

### Sample Attention Pattern Data

The file format of `full_attention_heads.tsv` contains floating-point values between 0 and 1 for each attention head in the model. Higher values indicate more importance for retrieval operations. Here's a sample from the Llama-3.1-8B-Instruct model:

| Layer | Head 0 | Head 1 | Head 2 | Head 3 | Head 4 | Head 5 | Head 6 | Head 7 |
|-------|--------|--------|--------|--------|--------|--------|--------|--------|
| 1     | 0.6055 | 0.0000 | 0.9688 | 0.6836 | 0.0249 | 0.9688 | 0.0398 | 0.0000 |
| 2     | 0.9961 | 0.0000 | 0.8125 | 1.0000 | 0.0000 | 0.6211 | 0.4063 | 1.0000 |
| ...   | ...    | ...    | ...    | ...    | ...    | ...    | ...    | ...    |
| 31    | 0.9844 | 1.0000 | 0.9961 | 1.0000 | 1.0000 | 0.9961 | 1.0000 | 1.0000 |
| 32    | 0.8906 | 0.9375 | 0.8477 | 0.5430 | 0.9023 | 0.9766 | 0.8320 | 0.9297 |

Values close to 1.0 indicate heads identified as critical for retrieval operations, while values closer to 0.0 indicate heads that can function effectively as streaming heads.

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv:1-33]()

## Practical Implementation

The implementation and usage of attention head classification in DuoAttention follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Utils as "duo_attn.utils"
    participant Patch as "duo_attn.patch"
    participant Model as "HuggingFace Model"
    
    User->>Model: Load pretrained model
    User->>Utils: load_attn_pattern(pattern_path)
    Utils-->>User: Return patterns, sink_size, recent_size
    User->>Utils: sparsify_attention_heads(attn_heads, sparsity)
    Utils-->>User: Return sparsified head patterns
    User->>Patch: enable_duo_attention_eval(model, attn_heads, sink_size, recent_size)
    Patch->>Model: Modify model's attention mechanism
    Patch-->>User: Return patched model
    User->>Model: Run inference with bifurcated attention
```

### Code Integration

To apply attention head classification to a pretrained model:

1. **Load Attention Pattern**: Using the `load_attn_pattern()` function to read the pre-trained classification
2. **Sparsify Attention Heads**: Apply a threshold to determine which heads use full attention
3. **Enable DuoAttention**: Patch the model's attention mechanism to implement the bifurcated approach

Example implementation:
```python
# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads (50% for GQA models)
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)
```

Sources: [README.md:115-153]()

## Performance Impact

The classification of attention heads directly impacts the efficiency gains achieved by DuoAttention:

| Model Type | Retrieval Head Ratio | Memory Reduction | Latency Reduction |
|------------|---------------------|------------------|-------------------|
| MHA (Llama-2-7B) | ~25% | Up to 2.55x | Up to 2.18x |
| GQA (Llama-3-8B) | ~50% | Up to 1.67x | Up to 1.50x |

The performance improvements scale inversely with the percentage of retrieval heads, as fewer full-attention heads mean less memory and compute requirements.

```mermaid
flowchart LR
    subgraph "Memory and Latency Impact"
        classification["Attention Head Classification"] --> reducedHeads["Reduced Retrieval Head %"]
        reducedHeads --> mem["Decreased Memory Usage"]
        reducedHeads --> lat["Decreased Inference Latency"]
    end
    
    subgraph "Model Capacity Impact"
        classification --> capacity["Increased Context Length Capacity"]
        capacity --> example["Example: Llama-3-8B
        with quantization supports
        3.3 million tokens on single A100"]
    end
```

The optimal ratio of retrieval heads varies between models:
- **MHA models** (like Llama-2-7B): Approximately 25% retrieval heads
- **GQA models** (like Llama-3-8B): Approximately 50% retrieval heads

This classification enables long-context inference with substantially reduced resource requirements while maintaining comparable performance to full attention.

Sources: [README.md:190-214]()

## Relation to Other Components

The attention head classification is the foundation upon which other DuoAttention components build:

1. It determines which heads use the full KV cache vs. lightweight KV cache
2. It enables efficient long-context inference by optimizing memory usage
3. It maintains model performance by preserving critical retrieval capabilities

The classified patterns are typically trained once per model and can be reused across inference scenarios with different sink and recent size parameters.

Sources: [README.md:11-23]()

---

# Page: KV Cache Optimization

# KV Cache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the KV (Key-Value) cache optimization techniques implemented in the DuoAttention framework to significantly reduce memory usage and inference latency for long-context LLMs. KV cache optimization focuses specifically on how attention computation results are stored and accessed, complementing the attention head classification approach covered in [Attention Heads Classification](#2.1).

## The Challenge of KV Caches

In transformer-based language models, the KV cache stores precomputed key and value tensors for each attention head to avoid redundant recalculation during autoregressive generation. In standard implementations, this requires storing key and value states for all tokens across all attention heads, leading to:

1. Memory usage that grows linearly with context length
2. Increased computation time for attention operations
3. Hard limits on maximum context length due to GPU memory constraints

```mermaid
graph TD
    subgraph "Standard Full KV Cache Approach"
        input["Input Tokens"] --> attention["Attention Mechanism"]
        attention --> allHeads["All Attention Heads"]
        allHeads --> fullKV["Full KV Cache\nStores all tokens for all heads\nMemory = O(n × h × d)"]
        fullKV --> memIssue["Memory grows linearly\nwith context length"]
    end
```

Where n = sequence length, h = number of heads, d = embedding dimension per head

Sources: [README.md:15-22]()

## DuoAttention's Two-Tier KV Cache Architecture

DuoAttention implements a two-tier KV cache architecture that applies different caching strategies to different types of attention heads:

```mermaid
graph TD
    subgraph "DuoAttention Two-Tier KV Cache"
        input["Input Tokens"] --> attention["Attention Mechanism"]
        attention --> split["Head Classification"]
        
        split --> rHeads["Retrieval Heads\n(~25% for MHA, ~50% for GQA)"]
        split --> sHeads["Streaming Heads\n(~75% for MHA, ~50% for GQA)"]
        
        rHeads --> fullKV["Full KV Cache\nStores all tokens\nMemory = O(n × hr × d)"]
        sHeads --> lightKV["Lightweight KV Cache\nStores only sink + recent tokens\nMemory = O(k × hs × d)"]
        
        fullKV --> combined["Combined KV Cache\nMemory = O(n × hr × d + k × hs × d)"]
        lightKV --> combined
    end
```

Where hr = number of retrieval heads, hs = number of streaming heads, k = sink_size + recent_size (constant)

Sources: [README.md:15-23](), [README.md:136-147]()

## Lightweight KV Cache Structure

The lightweight KV cache used for streaming heads consists of two key components:

```mermaid
graph LR
    subgraph "Lightweight KV Cache Components"
        input["Full Input Sequence"] --> select["Selective Storage"]
        select --> sink["Sink Tokens\n(First ~64 tokens)"]
        select --> discard["Middle Tokens\n(Discarded from KV cache)"]
        select --> recent["Recent Tokens\n(Last ~256 tokens)"]
        
        sink --> lightKV["Lightweight KV Cache\n(Constant size regardless of context length)"]
        recent --> lightKV
    end
```

1. **Sink Tokens**: A small, fixed number of tokens from the beginning of the sequence (typically ~64 tokens)
2. **Recent Tokens**: A sliding window of the most recent tokens (typically ~256 tokens)

This approach is based on empirical observations that streaming heads primarily attend to beginning tokens (sink attention) and recent tokens, while largely ignoring tokens in the middle of long sequences.

The lightweight cache maintains a constant size regardless of the full context length, providing significant memory savings.

Sources: [README.md:15-23](), [README.md:136-147]()

## Implementation and Workflow

The KV cache optimization is applied through a series of utility functions that modify a pre-trained model's attention mechanism:

```mermaid
sequenceDiagram
    participant User
    participant Utils as "duo_attn.utils"
    participant Patch as "duo_attn.patch"
    participant Model as "LLM Model"
    
    User->>Utils: "load_attn_pattern(pattern_path)"
    Note over Utils: "Loads pre-identified patterns"
    Utils-->>User: "Return (attn_heads, sink_size, recent_size)"
    User->>Utils: "sparsify_attention_heads(attn_heads, sparsity=0.5)"
    Note over Utils: "Sets retrieval head ratio"
    Utils-->>User: "Return (attn_heads, sparsity)"
    User->>Patch: "enable_duo_attention_eval(model, attn_heads, sink_size=64, recent_size=256)"
    Note over Patch: "Applies two-tier KV cache"
    Patch->>Model: "Patch model's attention mechanism"
    Patch-->>User: "Return patched model"
    User->>Model: "Run inference with optimized KV cache"
```

Sources: [README.md:119-153]()

## Configuration Parameters

The KV cache optimization can be fine-tuned through several key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `sparsity` | Controls percentage of heads using full KV cache | 0.25 (MHA), 0.5 (GQA) |
| `sink_size` | Number of tokens kept from beginning of sequence | 64 |
| `recent_size` | Number of most recent tokens to keep | 256 |

These parameters allow for customizing the memory/performance trade-off based on specific use cases and hardware constraints.

Sources: [README.md:136-147]()

## Performance Impact

The KV cache optimization provides significant improvements in both memory efficiency and inference speed:

### Memory Reduction

| Model Type | Memory Reduction (Decoding) | Memory Reduction (Pre-filling) |
|------------|----------------------------|-------------------------------|
| MHA (25% retrieval heads) | Up to 2.55x | Up to 2.38x |
| GQA (50% retrieval heads) | Up to 1.67x | Up to 1.53x |

### Latency Reduction

| Model Type | Decoding Latency Reduction | Pre-filling Latency Reduction |
|------------|----------------------------|-------------------------------|
| MHA (25% retrieval heads) | Up to 2.18x | Up to 1.73x |
| GQA (50% retrieval heads) | Up to 1.50x | Up to 1.63x |

As context length increases, these improvements approach the theoretical maximum based on the inverse of the retrieval head ratio.

Sources: [README.md:192-208]()

### Memory-Performance Tradeoff Curve

The sparsity parameter allows for adjusting the ratio of retrieval vs. streaming heads, which directly impacts memory usage and performance:

```mermaid
graph LR
    subgraph "Sparsity vs. Efficiency"
        scale["Sparsity\n(0.0 to 1.0)"] --> impact["Impact"]
        impact --> memory["Memory Usage\n(Lower sparsity = Lower memory)"]
        impact --> latency["Latency\n(Lower sparsity = Lower latency)"]
        impact --> accuracy["Model Accuracy\n(Higher sparsity = Higher accuracy)"]
    end
```

Different sparsity values create different points on the efficiency frontier, allowing users to choose an optimal trade-off for their specific requirements.

Sources: [README.md:205-208]()

## Ultra-Long Context Support

When combined with quantization techniques (8-bit weights and 4-bit KV cache), DuoAttention enables processing contexts of up to 3.3 million tokens on a single A100-80G GPU with the Llama-3-8B model. This represents a significant advancement in extending the practical context length of LLMs.

Sources: [README.md:209-214]()

## Implementation Example

The following example demonstrates how to apply KV cache optimization to a pre-trained model:

```python
from duo_attn.utils import load_attn_pattern, sparsify_attention_heads
from duo_attn.patch import enable_duo_attention_eval
import transformers
import torch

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

# Sparsify attention heads (e.g., use 50% as retrieval heads for GQA)
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention with specific sink and recent sizes
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)

# Model is now ready for efficient inference
model = model.cuda()
```

Sources: [README.md:119-153]()

---

# Page: Attention Pattern Training

# Attention Pattern Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json)

</details>



## Purpose and Scope

This document details the attention pattern training system in DuoAttention, which is responsible for identifying which attention heads should be classified as Retrieval Heads (requiring full KV cache) versus Streaming Heads (requiring only limited KV cache). This training process is central to the DuoAttention framework, as it enables memory and latency optimizations without sacrificing the model's long-context capabilities. For information about how these attention patterns are applied during inference, see [Architecture](#2).

Sources: [README.md:18-22]()

## Training Process Overview

The DuoAttention framework employs a lightweight, optimization-based algorithm that uses synthetic data to identify retrieval heads accurately. The training process is designed to determine which attention heads are critical for handling long-context information, and which can function effectively with only recent tokens.

```mermaid
flowchart TD
    subgraph "Attention Pattern Training Flow"
        direction TB
        dataset["Synthetic Dataset\n(Multiple PassKey Format)"] --> training["run_train.sh Script"]
        training --> optimization["Optimization Algorithm\n(lr, regularization)"]
        optimization --> evaluation["Pattern Evaluation"]
        evaluation --> patterns["Attention Head Patterns\n(.tsv format)"]
    end

    subgraph "Pattern Application"
        direction TB
        patterns --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()"]
        sparsify --> enableDuo["enable_duo_attention_eval()"]
    end

    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class training,optimization,evaluation process;
    class dataset,patterns,loadPattern,sparsify,enableDuo data;
```

Sources: [README.md:165-169](), [README.md:115-147]()

## Training Configuration

The training process is highly configurable through various parameters specified in the configuration file. These parameters control aspects such as the model selection, dataset characteristics, learning rate, and regularization strength.

```mermaid
graph TD
    subgraph "Training Configuration Parameters"
        config["Training Configuration"]
        
        config --- modelParams["Model Parameters"]
        modelParams --- model["model_name"]
        modelParams --- configName["config_name"]
        
        config --- datasetParams["Dataset Parameters"]
        datasetParams --- dataset["dataset_name\n(e.g., booksum.jsonl.zst)"]
        datasetParams --- format["dataset_format\n(multiple_passkey)"]
        datasetParams --- split["split (train)"]
        
        config --- optimizationParams["Optimization Parameters"]
        optimizationParams --- lr["learning_rate (0.02)"]
        optimizationParams --- numSteps["num_steps (2000)"]
        optimizationParams --- batchSize["batch_size (1)"]
        optimizationParams --- regWeight["reg_weight (0.05)"]
        
        config --- contextParams["Context Parameters"]
        contextParams --- maxLength["max_length (128000)"]
        contextParams --- minCtxLength["context_length_min (1000)"]
        contextParams --- maxCtxLength["context_length_max (128000)"]
        contextParams --- intervalsNum["context_lengths_num_intervals (50)"]
        
        config --- sinkParams["Sink/Recent Parameters"]
        sinkParams --- sinkSize["sink_size (128)"]
        sinkParams --- recentSize["recent_size (256)"]
        
        config --- passKeyParams["PassKey Parameters"]
        passKeyParams --- numPasskeys["num_passkeys (10)"]
        passKeyParams --- passKeyLength["passkey_length (32)"]
    end
    
    classDef params fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class config,modelParams,datasetParams,optimizationParams,contextParams,sinkParams,passKeyParams params;
```

Key configuration parameters include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| model_name | Path to the model being trained | models/Meta-Llama-3.1-8B-Instruct |
| dataset_name | Path to the dataset | datasets/booksum.jsonl.zst |
| dataset_format | Format of the dataset | multiple_passkey |
| lr | Learning rate | 0.02 |
| reg_weight | Regularization weight | 0.05 |
| num_steps | Number of training steps | 2000 |
| max_length | Maximum token length | 128000 |
| context_length_min | Minimum context length | 1000 |
| context_length_max | Maximum context length | 128000 |
| sink_size | Number of sink tokens | 128 |
| recent_size | Number of recent tokens | 256 |
| num_passkeys | Number of passkeys for testing | 10 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json:1]()

## Multiple PassKey Training Methodology

DuoAttention uses a synthetic task called "multiple passkey" to identify which attention heads are critical for retrieving information from distant context. This approach inserts multiple "passkeys" (unique token sequences) at different positions throughout a long context, then asks the model to retrieve information associated with those passkeys.

```mermaid
sequenceDiagram
    participant Tokens as "Input Tokens"
    participant Training as "Training Process"
    participant Heads as "Attention Heads"
    participant Output as "Pattern Output"
    
    Note over Tokens: Long context with embedded passkeys
    Tokens->>Training: Feed context with passkeys at different positions
    Training->>Heads: Optimize head importance weights
    Note over Heads: Heads that retrieve distant passkeys<br>get higher weights
    Heads->>Output: Generate attention pattern (.tsv)
    Note over Output: Heads above threshold<br>classified as Retrieval Heads
```

The training process:

1. Generates synthetic data with multiple passkeys embedded at various positions
2. Uses an optimization algorithm to learn which heads are important for retrieving information from distant context
3. Assigns importance weights to attention heads based on their ability to retrieve distant information
4. Heads with weights above a threshold are classified as Retrieval Heads

Sources: [README.md:166-169](), [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json:1]()

## Code Implementation and Execution

The attention pattern training is implemented and executed through a script called `run_train.sh`. The main components involved in this process include:

```mermaid
graph TD
    subgraph "Attention Pattern Training Code Structure"
        direction LR
        runTrain["scripts/run_train.sh"] --> trainModule["train.py"]
        trainModule --> syntheticData["Synthetic Data Generation"]
        trainModule --> optimAlgorithm["Optimization Algorithm"]
        trainModule --> patternIdentification["Pattern Identification"]
        patternIdentification --> savePattern["Save Pattern (.tsv)"]
    end
    
    subgraph "Pattern Application"
        direction LR
        pattern["full_attention_heads.tsv"] --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()\nsparsity parameter"]
        sparsify --> enable["enable_duo_attention_eval()\nsink_size, recent_size"]
    end
    
    pattern -.-> loadPattern
    
    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class runTrain,trainModule,syntheticData,optimAlgorithm,patternIdentification,savePattern code;
    class pattern,loadPattern,sparsify,enable data;
```

To train attention patterns, users can execute:

```bash
bash scripts/run_train.sh
```

This script will:
1. Load the specified model
2. Generate synthetic data based on the configuration
3. Run the optimization algorithm to identify important attention heads
4. Save the attention patterns to a TSV file in the specified output directory

Sources: [README.md:165-169](), [README.md:132-147]()

## Applying Trained Patterns

After training, the attention patterns are stored in TSV files and can be applied to models using the DuoAttention API. The process involves three main functions:

1. `load_attn_pattern()`: Loads the attention pattern from the saved file
2. `sparsify_attention_heads()`: Adjusts the pattern based on desired sparsity
3. `enable_duo_attention_eval()`: Applies the pattern to the model for efficient inference

Example usage:

```python
# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads (e.g., use 50% retrieval heads)
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention with the pattern
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)
```

This configuration enables the model to use full attention only for the identified retrieval heads while using lightweight KV cache for streaming heads, resulting in significant memory and latency reductions.

Sources: [README.md:118-151]()

## Performance Implications

The quality of the trained attention patterns directly impacts both the efficiency gains and the preservation of model capabilities. The DuoAttention paper reports that:

- For Multi-Head Attention (MHA) models like Llama-2-7B, using 25% retrieval heads achieves up to 2.55× memory reduction and 2.18× latency reduction
- For Grouped-Query Attention (GQA) models like Llama-3-8B, using 50% retrieval heads achieves up to 1.67× memory reduction and 1.50× latency reduction

These optimization results maintain comparable accuracy to full attention on benchmarks such as Needle-in-a-Haystack and LongBench.

Sources: [README.md:172-184](), [README.md:192-203]()

## Pretrained Patterns

DuoAttention provides pretrained attention patterns for several models, located in the `attn_patterns` directory:

- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

Users can apply these pretrained patterns directly without running the training process themselves.

Sources: [README.md:115-116]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json)

</details>



This document provides detailed information about the configuration parameters used for training attention patterns in the DuoAttention framework. These configurations dictate how the system learns to classify attention heads into retrieval and streaming categories, which is fundamental to the DuoAttention approach. For information about how these patterns are actually used once trained, see [Attention Heads Classification](#2.1).

## Overview of Training Configuration

The DuoAttention framework's effectiveness depends on proper identification of which attention heads require full context access (retrieval heads) and which can operate with limited context (streaming heads). This identification is achieved through a training process with carefully selected configuration parameters.

```mermaid
flowchart TB
    subgraph "Training Configuration Pipeline"
        direction TB
        config["Config Parameters"] --> dataset["Dataset Selection"]
        config --> model["Model Selection"]
        config --> hyperparams["Hyperparameters"]
        config --> context["Context Length Settings"]
        
        dataset --> train["Training Process"]
        model --> train
        hyperparams --> train
        context --> train
        
        train --> patterns["Attention Patterns"]
        patterns --> evaluation["Evaluation"]
        evaluation --> deploy["Deployment"]
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Configuration File Structure

The training configuration is defined in a JSON file that specifies all necessary parameters for the training process. The example below shows a typical configuration file structure used for training attention patterns for the Meta-Llama-3.1-8B-Instruct model.

```mermaid
classDiagram
    class TrainingConfig {
        model_configuration
        dataset_configuration
        training_parameters
        context_parameters
        depth_ratio_parameters
        passkey_parameters
        cache_size_parameters
        output_parameters
        hardware_parameters
        supervision_parameters
        generation_parameters
        miscellaneous
    }
    
    class ModelConfiguration {
        model_name: String
        config_name: String|null
    }
    
    class DatasetConfiguration {
        dataset_name: String
        dataset_format: String
        split: String
    }
    
    class TrainingParameters {
        lr: Float
        num_steps: Integer
        batch_size: Integer
        gradient_accumulation_steps: Integer
        reg_weight: Float
        initial_value: Float
        save_steps: Integer
        resume: Boolean
    }
    
    class ContextParameters {
        max_length: Integer
        context_length_min: Integer
        context_length_max: Integer
        context_lengths_num_intervals: Integer
        context_length: Integer
    }
    
    TrainingConfig --> ModelConfiguration
    TrainingConfig --> DatasetConfiguration
    TrainingConfig --> TrainingParameters
    TrainingConfig --> ContextParameters
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Core Configuration Parameters

### Model and Dataset Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_name` | Path to the pre-trained model | "models/Meta-Llama-3.1-8B-Instruct" |
| `config_name` | Specific configuration name (if applicable) | null |
| `dataset_name` | Path to the dataset used for training | "datasets/booksum.jsonl.zst" |
| `dataset_format` | Format of the dataset | "multiple_passkey" |
| `split` | Dataset split to use | "train" |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

### Training Hyperparameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `lr` | Learning rate for optimization | 0.02 |
| `num_steps` | Total number of training steps | 2000 |
| `batch_size` | Batch size for training | 1 |
| `gradient_accumulation_steps` | Number of steps to accumulate gradients | 1 |
| `reg_weight` | Weight for regularization | 0.05 |
| `initial_value` | Initial value for trainable parameters | 1.0 |
| `save_steps` | Frequency of saving checkpoints (in steps) | 50 |
| `resume` | Whether to resume from a checkpoint | false |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Context Length Configuration

The context length configuration is crucial for training attention patterns that work effectively across different context lengths. DuoAttention training samples context lengths from a range to ensure the model learns robust patterns.

```mermaid
flowchart LR
    subgraph "Context Length Configuration"
        direction LR
        min["context_length_min: 1000"] --> sampling["Context Length Sampling"]
        max["context_length_max: 128000"] --> sampling
        intervals["context_lengths_num_intervals: 50"] --> sampling
        
        sampling --> train["Training Process"]
        default["Default context_length: 16384"] --> train
        
        train --> patterns["Attention Patterns"]
    end
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `max_length` | Maximum sequence length the model can handle | 128000 |
| `context_length_min` | Minimum context length for training | 1000 |
| `context_length_max` | Maximum context length for training | 128000 |
| `context_lengths_num_intervals` | Number of intervals for sampling context lengths | 50 |
| `context_length` | Default context length for evaluation | 16384 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Depth Ratio and Needle Parameters

The depth ratio parameters control where "needle" information (key information to be retrieved) is placed within the context during training. This helps train the model to identify which attention heads are responsible for information retrieval from different depths.

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `depth_ratio_num_intervals` | Number of intervals for sampling depth ratios | 1000 |
| `min_needle_depth_ratio` | Minimum depth ratio for placing needle information | 0.05 |
| `max_needle_depth_ratio` | Maximum depth ratio for placing needle information | 0.95 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Passkey Parameters

Passkey parameters configure the synthetic task used for training. The passkey task involves placing "passkeys" in the context and training the model to retrieve them.

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `num_passkeys` | Number of passkeys to include | 10 |
| `passkey_length` | Length of each passkey | 32 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Cache Size Configuration

These parameters define the KV cache sizes used during training. They are crucial for the DuoAttention mechanism as they determine how many tokens streaming heads can access.

```mermaid
flowchart TD
    subgraph "Cache Size Configuration"
        direction TD
        sink["sink_size: 128"] --> streaming["Streaming Attention Heads"]
        recent["recent_size: 256"] --> streaming
        
        deploy_sink["deploy_sink_size: null"] --> deployment["Deployment Configuration"]
        deploy_recent["deploy_recent_size: null"] --> deployment
        
        streaming --> attn["DuoAttention Mechanism"]
        deployment --> attn
    end
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `sink_size` | Number of sink tokens for streaming heads | 128 |
| `recent_size` | Number of recent tokens for streaming heads | 256 |
| `deploy_sink_size` | Override sink size for deployment (if specified) | null |
| `deploy_recent_size` | Override recent size for deployment (if specified) | null |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Output and Experiment Tracking

These parameters control where the trained attention patterns are saved and how the training experiment is tracked.

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `output_dir` | Directory for saving outputs | "attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10" |
| `exp_name` | Experiment name for logging | "Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10" |
| `disable_wandb` | Whether to disable Weights & Biases logging | false |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Hardware and Implementation Options

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `enable_pp` | Enable pipeline parallelism | false |
| `enable_tp` | Enable tensor parallelism | false |
| `device` | Device to use for training | "cuda:0" |
| `streaming_attn_implementation` | Implementation of streaming attention | "blocksparse" |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Supervision and Task Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `supervision` | Type of supervision for training | "distill" |
| `task` | Specific task for training | "default" |
| `attn_load_dir` | Directory to load pre-trained attention patterns (if any) | null |
| `threshold` | Threshold for binary classification | 0.5 |
| `sparsity` | Target sparsity level (if applicable) | null |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Generation and Prefilling Parameters

These parameters configure how generation and prefilling are handled during training and evaluation.

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `generation_length` | Length of text to generate | 256 |
| `stride_length` | Stride length for sliding window | 256 |
| `prefilling_chunk_size` | Chunk size for prefilling | 4096 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Recommended Configuration by Model Size

Different model sizes might require different configurations. Here are some general recommendations based on model size:

```mermaid
graph TD
    subgraph "Configuration by Model Size"
        direction TD
        model["Model Sizes"]
        model --> small["Small (1B-7B)"]
        model --> medium["Medium (7B-13B)"]
        model --> large["Large (13B+)"]
        
        small --> small_config["lr: 0.01-0.03
                               reg_weight: 0.03-0.07
                               sink_size: 64-128
                               recent_size: 128-256"]
        
        medium --> medium_config["lr: 0.005-0.02
                                reg_weight: 0.05-0.1
                                sink_size: 128-256
                                recent_size: 256-512"]
        
        large --> large_config["lr: 0.001-0.01
                              reg_weight: 0.05-0.15
                              sink_size: 256-512
                              recent_size: 512-1024"]
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Configuration Naming Convention

The configuration file and output directory follow a naming convention that encodes key training parameters. For example:

```
lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10
```

This indicates:
- Learning rate (`lr`) of 0.02
- Regularization weight (`reg`) of 0.05
- Context length range (`ctx`) from 1000 to 128000
- Multiple passkey format with 10 passkeys

This naming convention helps track different training configurations and their results.

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

## Complete Configuration Example

Below is the complete configuration used for training attention patterns for the Meta-Llama-3.1-8B-Instruct model:

| Category | Parameter | Value |
|----------|-----------|-------|
| **Model** | model_name | "models/Meta-Llama-3.1-8B-Instruct" |
|  | config_name | null |
| **Dataset** | dataset_name | "datasets/booksum.jsonl.zst" |
|  | dataset_format | "multiple_passkey" |
|  | split | "train" |
| **Training** | lr | 0.02 |
|  | num_steps | 2000 |
|  | batch_size | 1 |
|  | gradient_accumulation_steps | 1 |
|  | reg_weight | 0.05 |
|  | initial_value | 1.0 |
|  | save_steps | 50 |
|  | resume | false |
| **Context** | max_length | 128000 |
|  | context_length_min | 1000 |
|  | context_length_max | 128000 |
|  | context_lengths_num_intervals | 50 |
|  | context_length | 16384 |
| **Depth Ratio** | depth_ratio_num_intervals | 1000 |
|  | min_needle_depth_ratio | 0.05 |
|  | max_needle_depth_ratio | 0.95 |
| **Passkey** | num_passkeys | 10 |
|  | passkey_length | 32 |
| **Cache Size** | sink_size | 128 |
|  | recent_size | 256 |
|  | deploy_sink_size | null |
|  | deploy_recent_size | null |
| **Output** | output_dir | "attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10" |
|  | exp_name | "Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10" |
|  | disable_wandb | false |
| **Hardware** | enable_pp | false |
|  | enable_tp | false |
|  | device | "cuda:0" |
|  | streaming_attn_implementation | "blocksparse" |
| **Supervision** | supervision | "distill" |
|  | n_samples | null |
|  | task | "default" |
|  | attn_load_dir | null |
|  | threshold | 0.5 |
|  | sparsity | null |
| **Generation** | generation_length | 256 |
|  | stride_length | 256 |
|  | prefilling_chunk_size | 4096 |
| **Misc** | rope_theta | null |
|  | seed | 42 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/config.json]()

---

# Page: Attention Head Weights

# Attention Head Weights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv](attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv)

</details>



## Purpose and Scope

This document explains the structure, format, and interpretation of attention head weights data in the DuoAttention framework. Attention head weights are critical numerical values that determine how attention heads are classified into Retrieval Heads or Streaming Heads, which is a core component of the DuoAttention system. For details on how these heads are used in the overall architecture, see [Architecture](#2) and [Attention Heads Classification](#2.1).

## Structure of Attention Head Weight Data

Attention head weights are stored in tab-separated value (TSV) files named `full_attention_heads.tsv`. These files contain numerical weights for each attention head in each layer of a model, representing the likelihood that a particular attention head should be classified as a Retrieval Head.

```mermaid
graph TD
    subgraph "Attention Head Weight File Structure"
        file["full_attention_heads.tsv"] --> rows["Rows (One per layer)"]
        rows --> layerIdx["Layer Index | Weight Values"]
        layerIdx --> headWeights["Head 1  Head 2  Head 3  ...  Head N"]
        headWeights --> weightValue["Floating-point values between 0.0 and 1.0"]
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv]()

## Weight File Format

The `full_attention_heads.tsv` file follows a specific format:

- Each row corresponds to a single layer in the model
- Rows begin with a layer index (starting from 1), followed by a pipe character (`|`)
- After the pipe, tab-separated floating-point values represent the weight for each attention head in that layer
- The number of values matches the number of attention heads per layer in the model
- Values range from 0.0 to 1.0, with higher values indicating a stronger likelihood of being a Retrieval Head

Example of the file structure (first few rows for Llama-3.1-8B-Instruct):

| Layer | Head 1 | Head 2 | Head 3 | Head 4 | Head 5 | Head 6 | Head 7 | Head 8 |
|-------|--------|--------|--------|--------|--------|--------|--------|--------|
| 1     | 0.6055 | 0.0000 | 0.9688 | 0.6836 | 0.0249 | 0.9688 | 0.0398 | 0.0000 |
| 2     | 0.9961 | 0.0000 | 0.8125 | 1.0000 | 0.0000 | 0.6211 | 0.4063 | 1.0000 |
| 3     | 0.0000 | 0.9922 | 0.0000 | 0.9766 | 1.0000 | 0.9922 | 0.4375 | 0.5664 |

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv]()

## Interpretation of Weights

The attention head weights directly influence how DuoAttention classifies heads:

- Weights closer to 1.0: Higher probability of being classified as a Retrieval Head
- Weights closer to 0.0: Higher probability of being classified as a Streaming Head

When DuoAttention applies these weights, it typically uses a threshold or sparsity parameter to make a binary classification. The weights represent the importance of each head for information retrieval across the full context.

```mermaid
flowchart LR
    subgraph "Attention Head Weight Interpretation"
        weight["Attention Head Weight"] --> range["Value Range: 0.0 to 1.0"]
        
        range --> high["High Value (Near 1.0)"]
        range --> low["Low Value (Near 0.0)"]
        
        high --> retrieval["Likely Retrieval Head\nNeeds access to full context"]
        low --> streaming["Likely Streaming Head\nCan use lightweight KV cache"]
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv]()

## Weight Generation Process

The attention head weights are generated during the training process with specific hyperparameters, which are often reflected in the directory structure where the TSV file is stored. For example:

- `lr=0.02`: Learning rate used during training
- `reg=0.05`: Regularization parameter
- `ctx=1000_128000`: Context length range used for training
- `multi_passkey10`: Training methodology identifier

These weights are determined by analyzing how each attention head accesses information across different context lengths and identifying which heads require full context access for tasks that need long-range information retrieval.

```mermaid
flowchart TD
    subgraph "Weight Generation Process"
        train["Attention Pattern Training"] --> synthetic["Synthetic Data\n(e.g., passkey retrieval tasks)"]
        synthetic --> optimization["Optimization Algorithm\nlr=0.02, reg=0.05"]
        optimization --> patterns["Learned Attention Patterns"]
        patterns --> weights["Attention Head Weights\n(full_attention_heads.tsv)"]
    end
    
    subgraph "Weight Application"
        weights --> loadPattern["load_attn_pattern()"]
        loadPattern --> sparsify["sparsify_attention_heads()\nApply threshold/sparsity"]
        sparsify --> classify["Binary Classification\nRetrieval vs. Streaming"]
        classify --> enable["enable_duo_attention_eval()\nApply to model"]
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv]()

## Using Attention Head Weights in DuoAttention

In the DuoAttention system, the attention head weights are used as follows:

1. Weights are loaded from the TSV file using a utility function
2. A sparsification function applies a threshold to convert the continuous weights to binary classifications
3. These classifications determine which heads will use the full KV cache (Retrieval Heads) and which will use the lightweight KV cache (Streaming Heads)
4. The ratio of Retrieval to Streaming heads affects the memory-efficiency tradeoff of the model

```mermaid
graph TD
    subgraph "Weight Integration in DuoAttention"
        tsv["full_attention_heads.tsv"] --> load["Load Weight File"]
        load --> threshold["Apply Sparsity Threshold"]
        threshold --> classification["Head Classification\n(Retrieval vs. Streaming)"]
        
        classification --> retrievalHeads["Retrieval Heads (~25% for MHA, ~50% for GQA)"]
        classification --> streamingHeads["Streaming Heads (~75% for MHA, ~50% for GQA)"]
        
        retrievalHeads --> fullKV["Full KV Cache\nAttends to all tokens"]
        streamingHeads --> lightKV["Lightweight KV Cache\nSink Size: ~64\nRecent Size: ~256"]
        
        fullKV --> memory["Memory Usage"]
        lightKV --> memory
        fullKV --> performance["Inference Performance"]
        lightKV --> performance
    end
```

Sources: [attn_patterns/Meta-Llama-3.1-8B-Instruct/lr=0.02-reg=0.05-ctx=1000_128000-multi_passkey10/full_attention_heads.tsv]()

## Weight Distribution Characteristics

The distribution of weights across different layers and heads provides insights into the model's attention patterns:

1. Early layers (closer to input) often have more varied weights, with some heads strongly biased toward either retrieval or streaming
2. Middle layers typically show a mix of retrieval and streaming heads
3. Later layers (closer to output) often have more heads with high weights, indicating a greater need for full context access near the output

This distribution reflects how different parts of the model process information:
- Early layers focus on local patterns and token-level features
- Middle layers build intermediate representations
- Later layers integrate information across the entire context for final predictions

## Practical Considerations

When working with attention head weights in DuoAttention:

1. The optimal threshold for classification depends on the specific model architecture and downstream tasks
2. Different models (e.g., MHA vs. GQA) typically have different optimal proportions of Retrieval vs. Streaming heads
3. For Multi-Head Attention (MHA) models, approximately 25% of heads are typically classified as Retrieval Heads
4. For Grouped-Query Attention (GQA) models, approximately 50% of heads are typically classified as Retrieval Heads

The weights file is a critical component for achieving the memory and latency reductions that DuoAttention enables while preserving model performance on long-context tasks.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_efficiency.sh](scripts/run_efficiency.sh)
- [scripts/run_longbench.sh](scripts/run_longbench.sh)
- [scripts/run_niah.sh](scripts/run_niah.sh)

</details>



The Evaluation Framework in DuoAttention provides a comprehensive suite of tools and methodologies for assessing the performance, efficiency, and accuracy of DuoAttention compared to standard full attention mechanisms. This framework validates that DuoAttention maintains long-context capabilities while delivering significant efficiency improvements.

This page describes the evaluation components, metrics, and workflow. For information about the architecture of DuoAttention itself, see [Architecture](#2). For details on attention pattern training, see [Attention Pattern Training](#3).

## Framework Overview

The Evaluation Framework consists of three primary components, each designed to measure different aspects of DuoAttention's performance:

```mermaid
graph TD
    subgraph "Evaluation Framework"
        eval["Evaluation System"]
        eval --> efficiency["Efficiency Evaluation"]
        eval --> niah["Needle-in-a-Haystack (NIAH)"]
        eval --> longbench["LongBench Evaluation"]
    end
    
    subgraph "Performance Metrics"
        efficiency --> decMem["Decoding Memory Usage"]
        efficiency --> decLat["Decoding Latency"]
        efficiency --> prefillMem["Pre-filling Memory"]
        efficiency --> prefillLat["Pre-filling Latency"]
        
        niah --> niahAcc["Information Retrieval Accuracy"]
        
        longbench --> tasks["Multiple NLP Tasks"]
        tasks --> sum["Summarization"]
        tasks --> qa["Question Answering"]
        tasks --> multi["Multi-document Reasoning"]
        tasks --> other["Other Tasks"]
    end
    
    subgraph "Supported Models"
        models["Model Types"]
        models --> mha["MHA Models (Llama-2-7B-32K)"]
        models --> gqa["GQA Models (Llama-3-8B, Mistral-7B)"]
    end
    
    eval --- models
```

Sources: [README.md:186-209](). [scripts/run_efficiency.sh:1-21]().

## Evaluation Workflow

The typical workflow for evaluating DuoAttention follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Evaluation Scripts"
    participant Model as "LLM Model"
    participant DuoAttn as "DuoAttention Module"
    participant Metrics as "Performance Metrics"
    
    User->>Scripts: Select evaluation type
    User->>Scripts: Configure model & parameters
    Scripts->>Model: Load model
    Scripts->>DuoAttn: Load attention pattern
    Note over DuoAttn: From load_attn_pattern()
    Scripts->>DuoAttn: Set sparsity level
    Note over DuoAttn: Using sparsify_attention_heads()
    Scripts->>DuoAttn: Apply to model
    Note over DuoAttn: Via enable_duo_attention_eval()
    
    alt Efficiency Evaluation
        Scripts->>Model: Run with varying context lengths
        Model->>Metrics: Measure memory usage & latency
    else NIAH Evaluation
        Scripts->>Model: Run with needle in haystack tests
        Model->>Metrics: Measure retrieval accuracy
    else LongBench Evaluation
        Scripts->>Model: Run multiple NLP tasks
        Model->>Metrics: Calculate task-specific metrics
    end
    
    Metrics->>User: Return evaluation results
```

Sources: [README.md:118-136](). [README.md:162-184]().

## Efficiency Evaluation

The Efficiency Evaluation component measures memory usage and processing latency of DuoAttention compared to standard full attention across varying context lengths.

### Evaluation Configuration

```mermaid
flowchart TD
    input["Input Configuration"]
    input --> model["Model Selection"]
    input --> pattern["Attention Pattern"]
    input --> sparsity["Sparsity Level"]
    input --> context["Context Length Range"]
    
    model --> run["run_efficiency.sh"]
    pattern --> run
    sparsity --> run
    context --> run
    
    run --> metrics["Efficiency Metrics"]
    metrics --> decMem["Decoding Memory"]
    metrics --> decLat["Decoding Latency"]
    metrics --> prefillMem["Pre-filling Memory"]
    metrics --> prefillLat["Pre-filling Latency"]
```

The efficiency evaluation script tests both MHA models (e.g., Llama-2-7B-32K) and GQA models (e.g., Llama-3-8B) with different sparsity levels and across a range of context lengths. For example:

- Llama-3-8B (GQA): Context lengths from 100K to 1M tokens, sparsity of 0 and 0.5
- Llama-2-7B (MHA): Context lengths from 20K to 200K tokens, sparsity of 0 and 0.75

Sources: [scripts/run_efficiency.sh:1-21](). [README.md:190-209]().

### Metrics and Results

The efficiency evaluation produces four key metrics:

1. **Decoding Memory Usage**: Memory consumed during token generation
2. **Decoding Latency**: Time taken per token generation
3. **Pre-filling Memory Usage**: Memory consumed during initial context processing
4. **Pre-filling Latency**: Time taken to process the input context

As demonstrated in the README, DuoAttention achieves significant improvements across all metrics:

| Model Type | Memory Reduction | Latency Reduction |
|------------|------------------|-------------------|
| MHA (Llama-2-7B) | Up to 2.55x | Up to 2.18x |
| GQA (Llama-3-8B) | Up to 1.67x | Up to 1.50x |

Pre-filling optimizations are also substantial:

| Model Type | Pre-filling Memory Reduction | Pre-filling Latency Reduction |
|------------|------------------------------|-------------------------------|
| MHA (Llama-2-7B) | Up to 2.38x | Up to 1.73x |
| GQA (Llama-3-8B) | Up to 1.53x | Up to 1.63x |

Sources: [README.md:196-208]().

## Needle-in-a-Haystack Evaluation

The Needle-in-a-Haystack (NIAH) evaluation tests the model's ability to retrieve specific information embedded in a long context. This evaluation is crucial for ensuring that DuoAttention maintains the retrieval capabilities of the original model despite using a reduced KV cache.

### Evaluation Process

```mermaid
flowchart TD
    config["NIAH Configuration"] --> model["Model Selection"]
    config --> pattern["Attention Pattern"]
    config --> sparsity["Sparsity Level"]
    config --> minCtx["Minimum Context Length"]
    config --> maxCtx["Maximum Context Length"]
    
    model --> script["run_niah.sh"]
    pattern --> script
    sparsity --> script
    minCtx --> script
    maxCtx --> script
    
    script --> test["Needle-in-Haystack Test"]
    test --> embed["Embed Information in Context"]
    test --> query["Query for Embedded Information"]
    test --> measure["Measure Retrieval Accuracy"]
    
    measure --> results["NIAH Results"]
```

The NIAH evaluation is run with specific configurations for different model types:

- Llama-3-8B (GQA): Minimum context length of 80K, sparsity of 0.5
- Llama-2-7B (MHA): Minimum context length of 2K, sparsity of 0.75

Sources: [scripts/run_niah.sh:1-17](). [README.md:171-178]().

### Results Interpretation

The NIAH evaluation demonstrates that DuoAttention provides comparable accuracy to full attention on information retrieval tasks, even with significantly reduced KV cache usage. This confirms that:

1. For MHA models (e.g., Llama-2-7B), using just 25% of attention heads as retrieval heads maintains information retrieval capabilities
2. For GQA models (e.g., Llama-3-8B), using 50% of attention heads as retrieval heads preserves accuracy

This validates a key premise of DuoAttention: that only a subset of attention heads (retrieval heads) are critical for processing long contexts, while the rest (streaming heads) can use a lightweight KV cache.

Sources: [README.md:175-178]().

## LongBench Evaluation

LongBench is a comprehensive benchmark suite for evaluating long-context understanding in LLMs. It includes diverse tasks that require reasoning over extended contexts, summarization of long documents, and retrieval of information from lengthy texts.

### Tasks and Categories

The LongBench evaluation in DuoAttention covers 20 tasks across multiple categories:

```mermaid
flowchart LR
    lb["LongBench Tasks"]
    
    lb --> sum["Summarization"]
    sum --> samsum["samsum"]
    sum --> govreport["gov_report"]
    sum --> qmsum["qmsum"]
    sum --> multinews["multi_news"]
    sum --> vcsum["vcsum"]
    
    lb --> qa["Question Answering"]
    qa --> narrativeqa["narrativeqa"]
    qa --> qasper["qasper"]
    qa --> triviaqa["triviaqa"]
    qa --> hotpotqa["hotpotqa"]
    qa --> wikimqa["2wikimqa"]
    qa --> musique["musique"]
    
    lb --> multi["Multi-document Tasks"]
    multi --> multien["multifieldqa_en"]
    multi --> multizh["multifieldqa_zh"]
    multi --> dureader["dureader"]
    
    lb --> other["Other Tasks"]
    other --> classification["Classification (trec, lsht)"]
    other --> passage["Passage Tasks"]
    other --> code["Code Understanding"]
```

Sources: [scripts/run_longbench.sh:6-6](). [README.md:180-184]().

### Evaluation Configuration

The LongBench evaluation script runs the benchmark with:

1. Different models (Llama-2-7B-32K-Instruct, Llama-3-8B-Instruct-Gradient-1048k)
2. Multiple sparsity levels (0, 0.5, 0.75)
3. All supported LongBench tasks

The script first runs the tasks individually and then aggregates results using the LongBench evaluation system.

```mermaid
flowchart TD
    config["LongBench Configuration"]
    config --> model["Model Selection"]
    config --> pattern["Attention Pattern"]
    config --> sparsity["Sparsity Levels"]
    config --> tasks["Task Selection"]
    
    model --> script["run_longbench.sh"]
    pattern --> script
    sparsity --> script
    tasks --> script
    
    script --> run["Run Individual Tasks"]
    run --> agg["Aggregate Results"]
    agg --> eval["Calculate Metrics"]
    
    eval --> results["Task-specific Performance"]
    eval --> avg["Category Averages"]
    eval --> overall["Overall Performance"]
```

Sources: [scripts/run_longbench.sh:1-19](). [README.md:180-184]().

### Results Analysis

The LongBench evaluation demonstrates that DuoAttention provides a better KV cache budget and accuracy trade-off compared to other optimization approaches. Even with significantly reduced memory usage, DuoAttention maintains performance across diverse long-context tasks.

The results validate that by properly identifying and preserving retrieval heads while using lightweight streaming heads, DuoAttention achieves both efficiency and effectiveness in long-context scenarios.

Sources: [README.md:186-187]().

## Supported Models

The Evaluation Framework supports multiple long-context models:

| Model | Type | Context Length | DuoAttention Configuration |
|-------|------|---------------|----------------------------|
| Llama-2-7B-32K-Instruct | MHA | 32K | 25% retrieval heads |
| Llama-3-8B-Instruct-Gradient-1048k | GQA | 1048K | 50% retrieval heads |
| Llama-3-8B-Instruct-Gradient-4194k | GQA | 4194K | 50% retrieval heads |
| Mistral-7B-Instruct-v0.2 | GQA | Varies | 50% retrieval heads |
| Mistral-7B-Instruct-v0.3 | GQA | Varies | 50% retrieval heads |

The framework can also evaluate quantized models, with the README demonstrating that W8A8KV4 quantization combined with DuoAttention enables processing up to 3.3 million tokens on a single A100-80G GPU.

Sources: [README.md:97-113](). [README.md:210-214]().

## Running Evaluations

To run evaluations with the framework, use the provided scripts:

1. For efficiency evaluation:
   ```bash
   bash scripts/run_efficiency.sh
   ```

2. For Needle-in-a-Haystack evaluation:
   ```bash
   bash scripts/run_niah.sh
   ```

3. For LongBench evaluation:
   ```bash
   bash scripts/run_longbench.sh
   ```

Each script can be configured with different model paths, attention patterns, sparsity levels, and context lengths by modifying the script parameters.

Sources: [README.md:162-194]().

## Summary

The Evaluation Framework provides a robust system for assessing DuoAttention across three critical dimensions:

1. **Efficiency**: Measuring memory usage and latency improvements
2. **Information Retrieval**: Ensuring the model can still find specific information in long contexts
3. **Long-context Tasks**: Verifying comprehensive performance across diverse NLP tasks

The framework demonstrates that DuoAttention achieves substantial efficiency improvements without compromising model capabilities, validating the central premise that attention heads can be effectively bifurcated into retrieval and streaming categories.

For implementation details on applying DuoAttention to your own models, see [Quick Start Implementation](#5.2). For training your own attention patterns, see [Training Configuration](#3.1).

---

# Page: Efficiency Evaluation

# Efficiency Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_efficiency.sh](scripts/run_efficiency.sh)

</details>



## Purpose and Scope

This document details the efficiency evaluation framework for the DuoAttention system, focusing specifically on measuring memory usage and latency improvements across varying context sizes. The evaluation quantifies both decoding and pre-filling performance gains achieved by using DuoAttention's selective KV cache optimization technique. For information about accuracy and information retrieval performance, see [Needle-in-a-Haystack Evaluation](#4.2) and [LongBench Evaluation](#4.3).

Sources: [README.md:190-208]()

## Evaluation Workflow

The efficiency evaluation process systematically measures the performance of DuoAttention compared to full attention across different models, context lengths, and sparsity settings (retrieval head ratios).

```mermaid
flowchart TD
    subgraph "Input Parameters"
        models["Model Selection"]
        patterns["Attention Pattern"]
        sparsity["Sparsity Level"]
        context["Context Length"]
    end

    subgraph "Execution"
        script["efficiency.sh"]
        run["run_efficiency.sh"]
    end

    subgraph "Metrics Collection"
        dec_mem["Decoding Memory Usage"]
        dec_lat["Decoding Latency"]
        pre_mem["Pre-filling Memory"]
        pre_lat["Pre-filling Latency"]
    end

    models --> run
    patterns --> run
    sparsity --> run
    context --> run
    
    run --> script
    script --> dec_mem
    script --> dec_lat
    script --> pre_mem
    script --> pre_lat
```

The evaluation script systematically tests different models with varying configurations to comprehensively evaluate DuoAttention's efficiency improvements.

Sources: [scripts/run_efficiency.sh:1-21](), [README.md:190-195]()

## Evaluation Setup

The efficiency evaluation is configured to test:

1. **Models**:
   - Llama-2-7B-32K-Instruct (MHA - Multi-Head Attention architecture)
   - Llama-3-8B-Instruct-Gradient-1048k (GQA - Grouped-Query Attention architecture)

2. **Sparsity Settings**:
   - Full attention (sparsity = 0)
   - DuoAttention with 25% retrieval heads for MHA (sparsity = 0.75)
   - DuoAttention with 50% retrieval heads for GQA (sparsity = 0.5)

3. **Context Lengths**:
   - MHA: 20K to 200K tokens in 20K increments
   - GQA: 100K to 1M tokens in 100K increments

4. **Metrics Measured**:
   - Per-token decoding latency
   - Decoding memory usage
   - Pre-filling latency
   - Pre-filling memory usage

The evaluation uses pre-trained attention patterns identified during the training phase.

Sources: [scripts/run_efficiency.sh:1-21]()

## Evaluation Implementation

The efficiency evaluation is implemented through bash scripts that execute the tests across different configurations. The main scripts are:

```mermaid
flowchart LR
    user["User"] --> run_script["run_efficiency.sh"]
    run_script --> efficiency_script["efficiency.sh"]
    
    efficiency_script --> load["Load Model"]
    load --> pattern["Load Attention Pattern"]
    pattern --> sparsify["Sparsify Attention Heads"]
    sparsify --> enable["Enable DuoAttention"]
    enable --> measure["Measure Performance"]
    
    subgraph "Performance Metrics"
        measure --> dec_mem["Decoding Memory"]
        measure --> dec_lat["Decoding Latency"]
        measure --> pre_mem["Pre-filling Memory"]
        measure --> pre_lat["Pre-filling Latency"]
    end
```

To run the efficiency evaluation:

```
bash scripts/run_efficiency.sh
```

This script invokes `efficiency.sh` for each combination of model, attention pattern, sparsity level, and context length.

Sources: [scripts/run_efficiency.sh:1-21](), [README.md:192-194]()

## Decoding Performance Results

The evaluation measures per-token decoding latency and memory usage across varying context sizes, comparing DuoAttention to full attention.

### Key Findings for Decoding:

1. **Memory Reduction**:
   - Up to 2.55× for MHA models (Llama-2-7B)
   - Up to 1.67× for GQA models (Llama-3-8B)

2. **Latency Reduction**:
   - Up to 2.18× for MHA models
   - Up to 1.50× for GQA models

3. **Scaling with Context Length**:
   - As context length increases, the efficiency gains approach the inverse of the retrieval head ratios
   - DuoAttention enables processing of longer contexts before hitting OOM (out-of-memory) errors

The measured performance scales linearly with the ratio of retrieval heads used, demonstrating that DuoAttention's selective KV cache approach effectively reduces computational and memory overhead.

Sources: [README.md:196-198](), [README.md:205-208]()

## Pre-filling Performance Results

The evaluation also assesses pre-filling latency and memory usage across varying pre-filling chunk sizes.

### Key Findings for Pre-filling:

1. **Memory Reduction**:
   - Up to 2.38× for MHA models (pre-filling 100K tokens)
   - Up to 1.53× for GQA models (pre-filling 320K tokens)

2. **Latency Reduction**:
   - Up to 1.73× for MHA models
   - Up to 1.63× for GQA models

3. **Chunk Size Impact**:
   - As the pre-filling chunk size decreases, efficiency gains increase
   - This highlights DuoAttention's effectiveness in streaming scenarios with incremental context processing

The pre-filling performance benefits are particularly significant for large context processing scenarios where traditional approaches would consume excessive memory and computation time.

Sources: [README.md:200-203]()

## Memory Capacity Extension

When combined with quantization techniques, DuoAttention significantly extends the maximum context length that can be processed on a single GPU:

1. **Without DuoAttention or Quantization**:
   - Standard implementations limit context lengths to hardware memory constraints

2. **With DuoAttention + 8-bit weight and 4-bit KV cache quantization**:
   - Llama-3-8B model can accommodate up to 3.3 million tokens on a single A100-80G GPU
   - This represents a dramatic increase in the practical context window for deployment scenarios

This extension of KV cache capacity enables new applications requiring ultra-long context processing without specialized hardware.

Sources: [README.md:211-214]()

## Efficiency vs. KV Budget Trade-off

The efficiency evaluation reveals a clear relationship between the KV budget (determined by the ratio of retrieval heads) and performance metrics:

1. **Linear Scaling**:
   - Memory usage scales linearly with the proportion of retrieval heads
   - Latency also scales approximately linearly with the retrieval head ratio

2. **Optimal Configurations**:
   - 25% retrieval heads for MHA architectures provides the best efficiency-performance trade-off
   - 50% retrieval heads for GQA architectures balances efficiency and model capabilities

3. **Context Length Impact**:
   - Efficiency gains become more pronounced as context length increases
   - For very short contexts, the overhead of DuoAttention's bifurcated attention system becomes more significant relative to total processing

The evaluation demonstrates that DuoAttention successfully addresses the memory bottleneck of long-context LLM inference while maintaining model capabilities.

Sources: [README.md:205-208]()

## Running Custom Evaluations

To evaluate efficiency for custom models or configurations, users can modify `scripts/run_efficiency.sh` to set:

1. **Model name**: The target model to evaluate
2. **Attention pattern**: Path to the pre-trained attention pattern file
3. **Sparsity levels**: The proportion of heads to classify as streaming (e.g., 0.75 for 25% retrieval heads)
4. **Context lengths**: The sequence lengths to evaluate

These parameters allow for customized evaluation across different deployment scenarios and hardware constraints.

Sources: [scripts/run_efficiency.sh:1-21]()

## Implementation Notes

The efficiency evaluation leverages the core DuoAttention API functions:

1. `load_attn_pattern`: Loads the pre-trained attention head pattern
2. `sparsify_attention_heads`: Applies the specified sparsity level to determine which heads use full attention
3. `enable_duo_attention_eval`: Patches the model's attention mechanism to use the DuoAttention approach

The actual measurement process collects memory and latency metrics during both pre-filling and decoding phases, allowing for comprehensive analysis of DuoAttention's impact across the full inference pipeline.

Sources: [README.md:119-153]()

---

# Page: Needle-in-a-Haystack Evaluation

# Needle-in-a-Haystack Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_niah.sh](scripts/run_niah.sh)

</details>



## Purpose and Scope

This document details the Needle-in-a-Haystack (NIAH) evaluation methodology used in the DuoAttention framework. NIAH is a benchmark specifically designed to test a model's information retrieval capabilities across long contexts. It evaluates whether a model can accurately retrieve specific information ("needles") placed within a large context window ("haystack"), serving as a critical test for long-context LLMs.

For information about other evaluation methodologies, see [Efficiency Evaluation](#4.1) and [LongBench Evaluation](#4.3).

Sources: [README.md:171-178]()

## Benchmark Methodology

The Needle-in-a-Haystack test evaluates how effectively models can retrieve information from long contexts by:

1. Inserting specific pieces of information (needles) at various positions within a large document (haystack)
2. Prompting the model to locate and retrieve these specific pieces of information
3. Measuring the model's accuracy in retrieving the correct information

This evaluation is particularly important for assessing whether optimizations like DuoAttention's selective KV caching maintain a model's ability to access information across the entire context window.

```mermaid
flowchart TD
    A["Document Creation"] --> B["Insert 'Needles'"]
    B --> C["Create Test Prompt"]
    C --> D["Model Processing"]
    D --> E["Evaluate Response"]
    E --> F["Calculate Accuracy"]

    subgraph "Needle Placement"
        G["Early Position"] 
        H["Middle Position"]
        I["Late Position"]
    end

    B --- G
    B --- H
    B --- I

    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F process
```

**Diagram: NIAH Evaluation Process Flow**

Sources: [README.md:171-178]()

## Implementation Details

The NIAH evaluation in DuoAttention allows for testing with different context lengths, models, and attention patterns. It compares the performance of models using full attention against those using DuoAttention with varying retrieval head ratios.

```mermaid
graph TD
    subgraph "NIAH Execution Flow"
        runNiah["run_niah.sh"] --> niahScript["niah.sh"]
        niahScript --> niahPy["NIAH Evaluation Module"]
        niahPy --> modelLoad["Load Model"]
        modelLoad --> attnPatternLoad["Load Attention Pattern"]
        attnPatternLoad --> sparsifyHeads["Sparsify Attention Heads"]
        sparsifyHeads --> enableDuo["Enable DuoAttention"]
        enableDuo --> runTests["Run NIAH Tests"]
        runTests --> calculateAcc["Calculate Accuracy"]
        calculateAcc --> genResults["Generate Results"]
    end

    subgraph "Key Parameters"
        params["Parameters:"]
        params --> attnPattern["attn_pattern: Path to attention pattern"]
        params --> sparsity["sparsity: % of heads to use streaming"]
        params --> model["model: Model name"]
        params --> contextLen["context_lengths_min: Minimum context length"]
        params --> pretrained["pretrained_len: Maximum context length"]
    end

    runNiah --- params

    classDef script fill:#f9f9f9,stroke:#333,stroke-width:1px
    class runNiah,niahScript,niahPy script
```

**Diagram: NIAH Implementation Architecture**

Sources: [scripts/run_niah.sh:1-17](), [README.md:171-178]()

## Configuration Parameters

The NIAH evaluation script accepts several key parameters that control how the evaluation is performed:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `attn_pattern` | Path to the attention pattern file | `"attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"` |
| `sparsity` | Percentage of heads to use streaming approach (0.5 = 50%) | `0.5` for GQA, `0.75` for MHA |
| `model` | Model name/path | `"Llama-3-8B-Instruct-Gradient-1048k"` |
| `context_lengths_min` | Minimum context length for testing | `80000` |
| `pretrained_len` | Maximum context length the model supports | `1048000` |
| `model_provider` | Model architecture family | `LLaMA` |

Sources: [scripts/run_niah.sh:1-17]()

## Execution Process

The NIAH evaluation is executed through shell scripts that configure and run the evaluation on different models. The basic process is:

1. Load the target model
2. Load pre-identified attention patterns
3. Apply DuoAttention with specified sparsity (percentage of streaming heads)
4. Run the NIAH benchmark across various context lengths
5. Measure and report retrieval accuracy

```mermaid
sequenceDiagram
    participant User
    participant run_niah.sh as "run_niah.sh"
    participant niah.sh as "niah.sh"
    participant Model as "Model with DuoAttention"
    
    User->>run_niah.sh: Execute with parameters
    run_niah.sh->>niah.sh: Pass configuration
    niah.sh->>Model: Load model
    niah.sh->>Model: Load attention pattern
    niah.sh->>Model: Apply sparsity (DuoAttention)
    niah.sh->>Model: Run NIAH benchmark
    Model-->>niah.sh: Return results
    niah.sh-->>run_niah.sh: Aggregate results
    run_niah.sh-->>User: Display accuracy metrics
```

**Diagram: NIAH Execution Sequence**

Sources: [scripts/run_niah.sh:1-17](), [README.md:171-178]()

## Running the Evaluation

To run the NIAH evaluation, you can use the provided script with appropriate parameters for your model:

```bash
# For Llama-3-8B (GQA model)
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 bash scripts/niah.sh \
    attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10 \
    0.5 \
    Llama-3-8B-Instruct-Gradient-1048k \
    80000 \
    0 \
    1048000 \
    LLaMA

# For Llama-2-7B (MHA model)
CUDA_VISIBLE_DEVICES=0 bash scripts/niah.sh \
    attn_patterns/Llama-2-7B-32K-Instruct/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10 \
    0.75 \
    Llama-2-7B-32K-Instruct \
    2000 \
    0 \
    32000 \
    LLaMA
```

The script `run_niah.sh` is a wrapper that sets these parameters and calls the main evaluation script (`niah.sh`).

Sources: [scripts/run_niah.sh:1-17]()

## Results and Interpretation

DuoAttention's performance on the NIAH benchmark demonstrates its ability to maintain information retrieval capabilities while significantly reducing memory and computational costs. Key findings include:

1. With a 25% retrieval head ratio for MHA models (Llama-2-7B), DuoAttention achieves comparable accuracy to full attention
2. With a 50% retrieval head ratio for GQA models (Llama-3-8B), DuoAttention maintains similar information retrieval capabilities
3. The results confirm that only a fraction of attention heads are critical for long-context information retrieval

```mermaid
graph LR
    subgraph "NIAH Evaluation Results"
        A["Full Attention"] --> B["100% Retrieval Accuracy<br>100% Memory Usage"]
        C["DuoAttention<br>(MHA: 25% retrieval heads)"] --> D["~100% Retrieval Accuracy<br>~25% Memory Usage"]
        E["DuoAttention<br>(GQA: 50% retrieval heads)"] --> F["~100% Retrieval Accuracy<br>~50% Memory Usage"]
    end

    classDef results fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F results
```

**Diagram: NIAH Performance Comparison**

The NIAH results validate the core premise of DuoAttention: that only a subset of attention heads (retrieval heads) are responsible for long-context information retrieval, while the remaining heads (streaming heads) primarily focus on recent tokens and attention sinks.

Sources: [README.md:171-178]()

## Model Comparison

The table below shows supported models and their recommended DuoAttention configurations for NIAH evaluation:

| Model | Architecture | Retrieval Head Ratio | Context Length | Attention Pattern Path |
|-------|-------------|---------------------|----------------|------------------------|
| Llama-2-7B-32K | MHA | 25% (sparsity=0.75) | 32K | `attn_patterns/Llama-2-7B-32K-Instruct/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10` |
| Llama-3-8B-1048k | GQA | 50% (sparsity=0.5) | 1048K | `attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10` |
| Llama-3-8B-4194k | GQA | 50% (sparsity=0.5) | 4194K | `attn_patterns/Llama-3-8B-Instruct-Gradient-4194k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10` |
| Mistral-7B-v0.2 | GQA | 50% (sparsity=0.5) | Varies | `attn_patterns/Mistral-7B-Instruct-v0.2/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10` |
| Mistral-7B-v0.3 | GQA | 50% (sparsity=0.5) | Varies | `attn_patterns/Mistral-7B-Instruct-v0.3/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10` |

Sources: [README.md:98-108](), [scripts/run_niah.sh:1-17]()

## Relationship to Overall Evaluation Framework

The NIAH evaluation is one component of DuoAttention's comprehensive evaluation framework, which also includes:

```mermaid
graph TD
    eval["DuoAttention Evaluation Framework"] --> eff["Efficiency Evaluation<br>(Memory & Latency)"]
    eval --> niah["Needle-in-a-Haystack<br>(Information Retrieval)"]
    eval --> lb["LongBench<br>(Task Performance)"]

    niah --> nihRes["Tests model's ability to<br>retrieve specific information<br>from long contexts"]
    eff --> effRes["Measures memory usage<br>and processing speed"]
    lb --> lbRes["Evaluates performance on<br>diverse long-context tasks"]

    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px
    class niah,nihRes current
```

**Diagram: NIAH in the Evaluation Framework**

The NIAH evaluation specifically focuses on testing information retrieval capabilities, providing a targeted assessment of whether DuoAttention preserves the model's ability to access information throughout the entire context window.

Sources: [README.md:161-208]()

---

# Page: LongBench Evaluation

# LongBench Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_longbench.sh](scripts/run_longbench.sh)

</details>



## Purpose and Scope

This document describes the LongBench evaluation system used in the DuoAttention framework for assessing long-context performance. LongBench serves as a comprehensive benchmark for evaluating how effectively models with DuoAttention can handle extended context tasks compared to standard attention mechanisms. For information about other evaluation methods, see [Efficiency Evaluation](#4.1) and [Needle-in-a-Haystack Evaluation](#4.2).

Sources: [README.md:180-189]()

## Overview of LongBench

LongBench is a multi-task benchmark suite specifically designed to evaluate language models on their long-context understanding capabilities. The benchmark comprises diverse tasks that require models to process, understand, and generate text based on lengthy contexts.

```mermaid
flowchart TD
    subgraph "LongBench Benchmark Suite"
        longbench["LongBench Evaluation"]
        
        subgraph "Summarization Tasks"
            sum1["samsum: Dialogue Summarization"]
            sum2["gov_report: Government Report Summarization"]
            sum3["qmsum: Meeting Summarization"]
            sum4["multi_news: Multi-Document News Summarization"]
            sum5["vcsum: Video Conference Summarization"]
        end
        
        subgraph "Question Answering Tasks"
            qa1["narrativeqa: Story-based QA"]
            qa2["qasper: Scientific Paper QA"]
            qa3["triviaqa: Knowledge-intensive QA"]
            qa4["hotpotqa: Multi-hop QA"]
            qa5["2wikimqa: Multi-document QA"]
            qa6["musique: Multi-hop QA"]
            qa7["dureader: Chinese Reading Comprehension"]
        end
        
        subgraph "Information Retrieval Tasks"
            ir1["passage_count: Text Analysis"]
            ir2["passage_retrieval_en: English Passage Retrieval"]
            ir3["passage_retrieval_zh: Chinese Passage Retrieval"]
        end
        
        subgraph "Multilingual Tasks"
            mt1["multifieldqa_en: English Multi-field QA"]
            mt2["multifieldqa_zh: Chinese Multi-field QA"]
        end
        
        subgraph "Code Tasks"
            code1["lcc: Code Completion"]
            code2["repobench-p: Repository-level Code Understanding"]
        end
        
        subgraph "Classification Task"
            cls1["trec: Question Classification"]
            cls2["lsht: Long Document Classification"]
        end
        
        longbench --> sum1 & sum2 & sum3 & sum4 & sum5
        longbench --> qa1 & qa2 & qa3 & qa4 & qa5 & qa6 & qa7
        longbench --> ir1 & ir2 & ir3
        longbench --> mt1 & mt2
        longbench --> code1 & code2
        longbench --> cls1 & cls2
    end
```

Sources: [scripts/run_longbench.sh:6-6]()

## Evaluation Setup

The LongBench evaluation in DuoAttention is designed to compare the performance of models with different attention head sparsity configurations, demonstrating the framework's ability to maintain performance while reducing computational requirements.

```mermaid
flowchart TD
    subgraph "LongBench Evaluation Setup"
        config["Configuration Parameters"]
        models["Evaluated Models"]
        sparsity["Sparsity Levels"]
        tasks["LongBench Tasks"]
        
        config --> models
        config --> sparsity
        config --> tasks
        
        models --> m1["Llama-2-7B-32K-Instruct\n(MHA Architecture)"]
        models --> m2["Llama-3-8B-Instruct-Gradient-1048k\n(GQA Architecture)"]
        
        sparsity --> s1["0 (Full Attention)"]
        sparsity --> s2["0.5 (50% Streaming Heads)"]
        sparsity --> s3["0.75 (75% Streaming Heads)"]
        
        tasks --> t1["Summarization Tasks"]
        tasks --> t2["Question Answering Tasks"]
        tasks --> t3["Information Retrieval Tasks"]
        tasks --> t4["Other Specialized Tasks"]
    end
```

Sources: [scripts/run_longbench.sh:2-5]()

## Evaluation Process

The LongBench evaluation process involves running each task with different model configurations and then aggregating the results for analysis. The process is automated through shell scripts that execute individual task evaluations and then collect results.

```mermaid
sequenceDiagram
    participant Script as run_longbench.sh
    participant Task as longbench.sh
    participant Model as LLM Model
    participant Evaluator as eval.py
    
    Script->>Script: Set parameters (models, tasks, sparsities)
    loop For each model
        loop For each task
            loop For each sparsity level
                Script->>Task: Run task with configuration
                Task->>Model: Load model
                Task->>Model: Apply DuoAttention (if sparsity > 0)
                Task->>Model: Run inference on task data
                Model-->>Task: Return predictions
                Task-->>Script: Store results
            end
        end
        Script->>Evaluator: Aggregate results
        Evaluator->>Evaluator: Compute metrics
        Evaluator-->>Script: Return evaluation summary
    end
```

Sources: [scripts/run_longbench.sh:8-19]()

## Task Execution

The LongBench evaluation executes through a structured workflow that processes each model configuration against all benchmark tasks.

```mermaid
flowchart LR
    subgraph "LongBench Task Execution"
        start["run_longbench.sh"]
        
        subgraph "Model Configuration"
            model["Load Model\n(Llama, Mistral)"]
            pattern["Load Attention Pattern\nfrom attn_patterns/"]
            sparsify["Apply Sparsity\n(0, 0.5, 0.75)"]
            enable["Enable DuoAttention\nwith sink_size and recent_size"]
        end
        
        subgraph "Task Execution"
            task["Execute Task\n(e.g., samsum, narrativeqa)"]
            inference["Model Inference"]
            results["Collect Results"]
        end
        
        subgraph "Evaluation"
            eval["Run eval.py"]
            metrics["Calculate Metrics\n(task-specific scores)"]
            report["Generate Report"]
        end
        
        start --> model --> pattern --> sparsify --> enable
        enable --> task --> inference --> results
        results --> eval --> metrics --> report
        
        %% Function and file references for code tracing
        sparsify -.-> |"sparsify_attention_heads()"| code1["duo_attn.utils"]
        enable -.-> |"enable_duo_attention_eval()"| code2["duo_attn.patch"]
        eval -.-> |"eval.py"| code3["eval/LongBench"]
    end
```

Sources: [scripts/run_longbench.sh:8-19](), [README.md:118-148]()

## Performance Metrics and Visualization

The LongBench evaluation system analyzes model performance across different configurations and visualizes the results to demonstrate the effectiveness of DuoAttention.

```mermaid
flowchart TD
    subgraph "LongBench Metrics Analysis"
        data["Raw Evaluation Data"]
        process["Data Processing"]
        metrics["Performance Metrics"]
        viz["Visualization"]
        
        data --> process --> metrics --> viz
        
        metrics --> m1["Task-Specific Scores\n(e.g., ROUGE, F1, EM)"]
        metrics --> m2["Average Performance\nAcross Tasks"]
        metrics --> m3["Performance vs.\nKV Cache Budget"]
        
        viz --> chart["Trade-off Chart:\nAccuracy vs. KV Cache Efficiency"]
    end
```

Sources: [README.md:186-188]()

## Results Interpretation

The LongBench results demonstrate that DuoAttention provides a more effective trade-off between KV cache budget (memory efficiency) and model accuracy. This is visualized in the project documentation showing how various sparsity configurations perform across the benchmark suite.

```mermaid
flowchart LR
    subgraph "Results Interpretation Framework"
        input["LongBench Results"]
        
        subgraph "Analysis Dimensions"
            dim1["Sparsity Level\nImpact"]
            dim2["Model Architecture\nComparison\n(MHA vs GQA)"]
            dim3["Task Type\nPerformance"]
            dim4["Memory-Accuracy\nTrade-off"]
        end
        
        subgraph "Key Findings"
            find1["Optimal Sparsity\nConfiguration"]
            find2["Architecture-Specific\nConsiderations"]
            find3["Task-Specific\nPerformance Patterns"]
            find4["Efficiency Gains\nwithout Accuracy Loss"]
        end
        
        input --> dim1 & dim2 & dim3 & dim4
        dim1 & dim2 & dim3 & dim4 --> find1 & find2 & find3 & find4
    end
```

Sources: [README.md:186-188]()

## Integration with DuoAttention Framework

The LongBench evaluation system plays a crucial role in the overall DuoAttention framework by validating that the attention head optimization approach maintains model accuracy while improving efficiency.

```mermaid
flowchart TD
    subgraph "DuoAttention Evaluation Pipeline"
        duo["DuoAttention Framework"]
        
        subgraph "Evaluation Systems"
            eval1["Efficiency Evaluation\n(Memory & Latency)"]
            eval2["NIAH Evaluation\n(Information Retrieval)"]
            eval3["LongBench Evaluation\n(Comprehensive Performance)"]
        end
        
        subgraph "LongBench Components"
            longbench["run_longbench.sh"]
            task["longbench.sh\n(per task execution)"]
            aggregate["eval.py\n(results aggregation)"]
        end
        
        subgraph "Integration Points"
            int1["Attention Pattern Loading\nload_attn_pattern()"]
            int2["Head Sparsification\nsparsify_attention_heads()"]
            int3["DuoAttention Enabling\nenable_duo_attention_eval()"]
        end
        
        duo --> eval1 & eval2 & eval3
        eval3 --> longbench
        longbench --> task --> aggregate
        task --> int1 --> int2 --> int3
    end
```

Sources: [README.md:118-148](), [scripts/run_longbench.sh:8-19]()

## Practical Usage

To run the LongBench evaluation with DuoAttention, users can execute the provided script that automates the process across different models and configurations.

```bash
# Run LongBench evaluation across multiple models and sparsity levels
bash scripts/run_longbench.sh
```

The evaluation requires setting up the appropriate environment with the necessary dependencies, as detailed in the installation instructions in the project's README.

Sources: [README.md:46-47](), [scripts/run_longbench.sh:1-20]()

## Conclusion

The LongBench evaluation is a critical component of the DuoAttention framework that demonstrates the framework's ability to maintain model performance on complex, long-context tasks while significantly reducing memory usage and computational requirements. The results show that by intelligently bifurcating attention heads into Retrieval and Streaming heads, DuoAttention achieves a better balance between efficiency and accuracy than full attention or other pruning approaches.

Sources: [README.md:180-189]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for implementing and using DuoAttention in your applications. It covers environment setup, implementation steps, and how to run the demo script. For more details on how DuoAttention works, refer to the [Architecture](#2) page, and for information about training attention patterns, see the [Attention Pattern Training](#3) page.

## Environment Setup

DuoAttention requires specific environments for training/evaluation and for running the demo. Below are the setup instructions for both environments.

### Training and Evaluation Environment

To set up the environment for training attention patterns and evaluating DuoAttention performance:

```bash
conda create -yn duo python=3.10
conda activate duo

conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev
conda install -y pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia

pip install transformers==4.45.2 accelerate sentencepiece datasets wandb zstandard matplotlib huggingface_hub==0.25.2
pip install tensor_parallel==2.0.0

pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation

# LongBench evaluation
pip install seaborn rouge_score einops pandas

pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.4/

# Install DuoAttention
pip install -e .

# Install Block Sparse Streaming Attention
git clone https://github.com/mit-han-lab/Block-Sparse-Attention
cd Block-Sparse-Attention
python setup.py install
```

### Demo Environment

For running the demo with quantized models:

```bash
conda create -yn duo_demo python=3.10
conda activate duo_demo

# Install DuoAttention
pip install -e .

conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev

# Install QServe
git clone https://github.com:mit-han-lab/qserve
cd qserve
pip install -e .
pip install ninja packaging
pip install flash-attn==2.4.1 --no-build-isolation
cd kernels
python setup.py install

# Install FlashInfer
pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.3/
pip install tensor_parallel
```

Sources: [README.md:27-85]()

### Model Preparation

Before using DuoAttention, you need to download the supported models:

```bash
mkdir -p models
cd models

# Models that DuoAttention currently supports for evaluation
huggingface-cli download togethercomputer/Llama-2-7B-32K-Instruct --local-dir Llama-2-7B-32K-Instruct
huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-1048k --local-dir Llama-3-8B-Instruct-Gradient-1048k
huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-4194k --local-dir Llama-3-8B-Instruct-Gradient-4194k
huggingface-cli download mistralai/Mistral-7B-Instruct-v0.2 --local-dir Mistral-7B-Instruct-v0.2
huggingface-cli download mistralai/Mistral-7B-Instruct-v0.3 --local-dir Mistral-7B-Instruct-v0.3

# W8A8KV4 models using SmoothQuant and QServe for demo purposes
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel
```

Sources: [README.md:98-113]()

## DuoAttention Implementation Workflow

The diagram below illustrates the workflow for implementing DuoAttention with a pre-trained model:

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Load pretrained model"] --> B["Load attention pattern"]
        B --> C["Sparsify attention heads"]
    end
    
    subgraph "DuoAttention Enablement"
        C --> D["Enable DuoAttention"]
        D --> E["Move model to GPU"]
    end
    
    subgraph "Inference"
        E --> F["Text generation with reduced memory/latency"]
    end
    
    classDef default stroke-width:2px;
```

Sources: [README.md:115-153]()

## Quick Start Implementation

DuoAttention can be easily integrated with HuggingFace models. Pre-trained attention patterns are available in the `attn_patterns` directory for the following models:
- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

Below is a step-by-step guide to enable DuoAttention on a pre-trained model:

```python
from duo_attn.utils import load_attn_pattern, sparsify_attention_heads
from duo_attn.patch import enable_duo_attention_eval
import transformers
import torch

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

# Move model to GPU
model = model.cuda()

# Ready for inference!
```

This code does the following:
1. Loads a pre-trained model
2. Loads pre-trained attention patterns for identifying retrieval heads
3. Sparsifies the attention heads with a defined sparsity ratio (e.g., 0.5 means 50% of heads are retrieval heads)
4. Enables DuoAttention with specified sink and recent sizes for streaming heads
5. Moves the model to GPU for inference

Sources: [README.md:115-153]()

## DuoAttention Code Components

```mermaid
graph TD
    subgraph "DuoAttention API Components"
        utils["duo_attn.utils"] --> load["load_attn_pattern()"]
        utils --> sparsify["sparsify_attention_heads()"]
        patch["duo_attn.patch"] --> enable["enable_duo_attention_eval()"]
    end
    
    subgraph "DuoAttention Parameters"
        params["Key Parameters"] --> sink["sink_size: Number of tokens in attention sink"]
        params --> recent["recent_size: Number of recent tokens to attend to"]
        params --> spars["sparsity: Ratio of retrieval heads\n(0.25 for MHA, 0.5 for GQA recommended)"]
    end
    
    load --> sparsify
    sparsify --> enable
    sink --> enable
    recent --> enable
    
    classDef default stroke-width:2px;
```

Sources: [README.md:115-153]()

## Key API Functions

The DuoAttention implementation relies on three main API functions:

| Function | Module | Purpose | Parameters |
|----------|--------|---------|------------|
| `load_attn_pattern` | `duo_attn.utils` | Loads pre-trained attention patterns | `pattern_path`: Path to the attention pattern directory |
| `sparsify_attention_heads` | `duo_attn.utils` | Configures ratio of retrieval vs. streaming heads | `attn_heads`: Attention head data<br>`sparsity`: Target sparsity ratio |
| `enable_duo_attention_eval` | `duo_attn.patch` | Patches model to use DuoAttention | `model`: HF model<br>`attn_heads`: Sparsified patterns<br>`sink_size`: Size of attention sink<br>`recent_size`: Size of recent token cache |

Sources: [README.md:115-153]()

## Parameters and Recommendations

DuoAttention's performance can be tuned using these key parameters:

1. **Sparsity Ratio**: 
   - For MHA models (e.g., Llama-2): 0.25 (25% retrieval heads)
   - For GQA models (e.g., Llama-3, Mistral): 0.50 (50% retrieval heads)

2. **KV Cache Parameters**:
   - `sink_size`: Typically 64 (tokens in attention sink)
   - `recent_size`: Typically 256 (recent tokens to attend to)

These values offer a good balance between efficiency and accuracy based on evaluations shown in the [Performance Improvements](#7) page.

Sources: [README.md:175-208]()

## Demo Execution

After setting up the environment, you can run the DuoAttention demo on the Llama-3-8B model. The demo uses a W4A8KV4 quantized model with DuoAttention, supporting a context length of up to 3.3 million tokens on a single A100 GPU:

```bash
bash scripts/run_demo.sh
```

The demo showcases the memory efficiency of DuoAttention, particularly when combined with quantization techniques.

Sources: [README.md:155-160]()

## Demo Architecture

```mermaid
sequenceDiagram
    participant User
    participant run_demo.sh as "run_demo.sh"
    participant QServe as "QServe Quantization"
    participant DuoAttention as "DuoAttention"
    participant Model as "Llama-3-8B-4194k-w8a8kv4"
    
    User->>run_demo.sh: Execute demo script
    run_demo.sh->>QServe: Load quantized model (W8A8KV4)
    QServe->>Model: Initialize model
    run_demo.sh->>DuoAttention: load_attn_pattern()
    DuoAttention->>run_demo.sh: Return attention patterns
    run_demo.sh->>DuoAttention: sparsify_attention_heads()
    DuoAttention->>run_demo.sh: Return sparsified patterns
    run_demo.sh->>DuoAttention: enable_duo_attention_eval()
    DuoAttention->>Model: Patch model with DuoAttention
    run_demo.sh->>Model: Generate text with long context
    Model->>User: Return generated output
```

Sources: [README.md:155-160]()

## Memory Comparison

The following table shows the approximate memory usage for different configurations with a context length of 1M tokens for Llama-3-8B:

| Configuration | Decoding Memory Usage | Maximum Context Length (A100-80GB) |
|---------------|----------------------|-------------------------|
| Full Attention | ~150 GB | ~512K tokens |
| DuoAttention (50% retrieval) | ~80 GB | ~1M tokens |
| DuoAttention + W8A8KV4 | ~35 GB | ~3.3M tokens |

DuoAttention with quantization enables handling of extremely long contexts (up to 3.3M tokens) on a single A100 GPU, far beyond what's possible with standard attention mechanisms.

Sources: [README.md:193-214]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides detailed instructions for setting up the required environment to use DuoAttention for both training/evaluation and demonstration purposes. For information about implementing DuoAttention in your code, see [Quick Start Implementation](#5.2).

## Overview

DuoAttention requires specific dependencies for optimal performance, including PyTorch, CUDA, and various libraries for efficient attention mechanisms. Two separate environment configurations are provided:

1. **Training and Evaluation Environment**: A comprehensive setup for training attention patterns and running performance evaluations
2. **Demo Environment**: A lightweight setup focused on running demonstrations with pre-trained models

```mermaid
flowchart TD
    subgraph "Environment Options"
        train["Training & Evaluation Environment"]
        demo["Demo Environment"]
    end
    
    subgraph "Common Components"
        python["Python 3.10"]
        cuda["CUDA Toolkit 12.4"]
        pytorch["PyTorch with CUDA"]
        duoAttn["DuoAttention Package"]
    end
    
    subgraph "Training Specific"
        flash["Flash Attention 2.6.3"]
        blockSparse["Block Sparse Attention"]
        evalLibs["Evaluation Libraries"]
    end
    
    subgraph "Demo Specific"
        qserve["QServe"]
        flashInferDemo["FlashInfer"]
        flashDemo["Flash Attention 2.4.1"]
    end
    
    train --> python & cuda & pytorch & duoAttn
    train --> flash & blockSparse & evalLibs
    
    demo --> python & cuda & pytorch & duoAttn
    demo --> qserve & flashInferDemo & flashDemo
```

Sources: [README.md:29-85]()

## System Requirements

Before proceeding with installation, ensure your system meets these requirements:

- CUDA-compatible GPU (NVIDIA A100 recommended for full functionality)
- Sufficient RAM for model loading (80GB+ for the largest models)
- Adequate disk space for models and datasets (100GB+ recommended)
- Linux operating system (Ubuntu 20.04+ recommended)

## Training and Evaluation Environment

This setup provides a complete environment for training attention patterns and evaluating DuoAttention performance on various benchmarks.

### Step-by-Step Installation

```mermaid
flowchart LR
    conda["conda create\n-yn duo\npython=3.10"] --> 
    cudaToolkit["Install\nCUDA Toolkit"] --> 
    pytorch["Install\nPyTorch"] --> 
    transformers["Install\nTransformers &\nAccelerate"] --> 
    flashAttn["Install\nFlash Attention"] --> 
    evalLibs["Install\nEvaluation\nLibraries"] --> 
    flashInfer["Install\nFlashInfer"] --> 
    duoAttn["Install\nDuoAttention"] --> 
    blockSparse["Install\nBlock Sparse\nAttention"]
```

1. **Create and activate conda environment**:
   ```bash
   conda create -yn duo python=3.10
   conda activate duo
   ```

2. **Install CUDA toolkit and dependencies**:
   ```bash
   conda install -y git
   conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
   conda install -y nvidia::cuda-cudart-dev
   ```

3. **Install PyTorch**:
   ```bash
   conda install -y pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia
   ```

4. **Install Transformers and utilities**:
   ```bash
   pip install transformers==4.45.2 accelerate sentencepiece datasets wandb zstandard matplotlib huggingface_hub==0.25.2
   pip install tensor_parallel==2.0.0
   ```

5. **Install Flash Attention**:
   ```bash
   pip install ninja packaging
   pip install flash-attn==2.6.3 --no-build-isolation
   ```

6. **Install evaluation libraries**:
   ```bash
   pip install seaborn rouge_score einops pandas
   ```

7. **Install FlashInfer**:
   ```bash
   pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.4/
   ```

8. **Install DuoAttention**:
   ```bash
   pip install -e .
   ```

9. **Install Block Sparse Attention**:
   ```bash
   git clone https://github.com/mit-han-lab/Block-Sparse-Attention
   cd Block-Sparse-Attention
   python setup.py install
   ```

Sources: [README.md:29-58]()

## Demo Environment

The demo environment is designed for running demonstrations with pre-trained models, particularly the quantized models that can handle extremely long contexts.

### Step-by-Step Installation

```mermaid
flowchart LR
    conda["conda create\n-yn duo_demo\npython=3.10"] --> 
    duoAttn["Install\nDuoAttention"] --> 
    cuda["Install\nCUDA Toolkit"] --> 
    qserve["Clone & Install\nQServe"] --> 
    flashAttn["Install\nFlash Attention\n2.4.1"] --> 
    kernels["Install\nQServe Kernels"] --> 
    flashInfer["Install\nFlashInfer"] --> 
    tensorP["Install\nTensor Parallel"]
```

1. **Create and activate conda environment**:
   ```bash
   conda create -yn duo_demo python=3.10
   conda activate duo_demo
   ```

2. **Install DuoAttention**:
   ```bash
   pip install -e .
   ```

3. **Install CUDA toolkit**:
   ```bash
   conda install -y git
   conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
   conda install -y nvidia::cuda-cudart-dev
   ```

4. **Install QServe** (note the repository URL correction):
   ```bash
   git clone https://github.com/mit-han-lab/qserve.git
   cd qserve
   pip install -e .
   pip install ninja packaging
   pip install flash-attn==2.4.1 --no-build-isolation
   cd kernels
   python setup.py install
   ```

5. **Install FlashInfer and Tensor Parallel**:
   ```bash
   pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.3/
   pip install tensor_parallel
   ```

Sources: [README.md:62-85]()

## DuoAttention Component Structure

The following diagram shows the main components of the DuoAttention codebase and their relationships:

```mermaid
flowchart TD
    subgraph "Core DuoAttention Components"
        utils["duo_attn.utils\nAttention pattern handling"] --> 
        patch["duo_attn.patch\nModel patching functionality"]
    end
    
    subgraph "External Dependencies"
        transformers["transformers\nHuggingFace Models"]
        flashAttn["flash-attn\nEfficient attention implementation"]
        blockSparse["Block-Sparse-Attention\nSparse attention kernels"]
        flashInfer["flashinfer\nOptimized inference"]
    end
    
    subgraph "Core Functions"
        loadPattern["load_attn_pattern()\nLoads trained patterns"] 
        sparsify["sparsify_attention_heads()\nApplies sparsity to patterns"]
        enable["enable_duo_attention_eval()\nPatches model with DuoAttention"]
    end
    
    utils --> loadPattern
    utils --> sparsify
    patch --> enable
    
    transformers & flashAttn & blockSparse & flashInfer --> enable
```

Sources: [README.md:115-153]()

## Dataset Setup

For training and evaluation, you'll need to download the required datasets.

### Downloading the Dataset

```bash
mkdir -p datasets
cd datasets
wget https://huggingface.co/datasets/togethercomputer/Long-Data-Collections/resolve/main/fine-tune/booksum.jsonl.zst
```

Sources: [README.md:87-95]()

## Model Setup

DuoAttention supports several models that need to be downloaded before use.

```mermaid
flowchart TD
    subgraph "Model Download Process"
        createDir["mkdir -p models\ncd models"] --> 
        download["huggingface-cli download"]
    end
    
    subgraph "Supported Models"
        llama2["togethercomputer/\nLlama-2-7B-32K-Instruct\n(MHA Architecture)"]
        llama3_1048k["gradientai/\nLlama-3-8B-Instruct-Gradient-1048k\n(GQA Architecture)"]
        llama3_4194k["gradientai/\nLlama-3-8B-Instruct-Gradient-4194k\n(GQA Architecture)"]
        mistral02["mistralai/\nMistral-7B-Instruct-v0.2\n(GQA Architecture)"]
        mistral03["mistralai/\nMistral-7B-Instruct-v0.3\n(GQA Architecture)"]
    end
    
    subgraph "Quantized Demo Models"
        w8a8kv4_1048k["mit-han-lab/\nLlama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel"]
        w8a8kv4_4194k["mit-han-lab/\nLlama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel"]
    end
    
    download --> llama2 & llama3_1048k & llama3_4194k & mistral02 & mistral03
    download --> w8a8kv4_1048k & w8a8kv4_4194k
```

### Step-by-Step Model Download

1. Create a models directory:
   ```bash
   mkdir -p models
   cd models
   ```

2. Download evaluation models:
   ```bash
   huggingface-cli download togethercomputer/Llama-2-7B-32K-Instruct --local-dir Llama-2-7B-32K-Instruct
   huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-1048k --local-dir Llama-3-8B-Instruct-Gradient-1048k
   huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-4194k --local-dir Llama-3-8B-Instruct-Gradient-4194k
   huggingface-cli download mistralai/Mistral-7B-Instruct-v0.2 --local-dir Mistral-7B-Instruct-v0.2
   huggingface-cli download mistralai/Mistral-7B-Instruct-v0.3 --local-dir Mistral-7B-Instruct-v0.3
   ```

3. Download quantized models for demo:
   ```bash
   huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel
   huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel
   ```

Sources: [README.md:97-113]()

## Verifying the Environment

After completing the setup, verify your environment is working correctly:

1. **For the training environment**:
   ```bash
   conda activate duo
   python -c "from duo_attn.utils import load_attn_pattern; from duo_attn.patch import enable_duo_attention_eval; print('Training environment setup successful!')"
   ```

2. **For the demo environment**:
   ```bash
   conda activate duo_demo
   python -c "from duo_attn.utils import load_attn_pattern; from duo_attn.patch import enable_duo_attention_eval; print('Demo environment setup successful!')"
   ```

## Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| CUDA version conflicts | Ensure CUDA toolkit version matches PyTorch CUDA version |
| Flash Attention build failures | Try installing with `pip install flash-attn --no-build-isolation` |
| Missing HuggingFace models | Check network connection and HuggingFace token authentication |
| Out of memory errors | Reduce model size or use a machine with more GPU memory |
| Block Sparse Attention installation failure | Verify CUDA compiler is installed and working correctly |

## Next Steps

Once your environment is set up, you can:

1. Run the demo script to experience DuoAttention capabilities:
   ```bash
   bash scripts/run_demo.sh
   ```

2. Explore the [Quick Start Implementation](#5.2) to learn how to integrate DuoAttention into your own code.

3. Run the training script to identify retrieval heads:
   ```bash
   bash scripts/run_train.sh
   ```

4. Evaluate DuoAttention performance:
   ```bash
   bash scripts/run_niah.sh  # Needle in a Haystack benchmark
   bash scripts/run_longbench.sh  # LongBench benchmark
   bash scripts/run_efficiency.sh  # Efficiency benchmark
   ```

Sources: [README.md:155-160](), [README.md:167-193]()

---

# Page: Quick Start Implementation

# Quick Start Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a step-by-step guide for implementing DuoAttention on pre-trained language models. DuoAttention is a framework that optimizes long-context LLM inference by bifurcating attention heads into Retrieval Heads (using full KV cache) and Streaming Heads (using lightweight KV cache). For environment setup instructions, see [Environment Setup](#5.1), and for details on running the demo, see [Demo Execution](#5.3).

## Overview of Implementation Process

The DuoAttention implementation follows a straightforward process that can be applied to supported models with minimal code:

```mermaid
flowchart LR
    A["Load Pretrained Model"] --> B["Load Attention Pattern"]
    B --> C["Sparsify Attention Heads"]
    C --> D["Enable DuoAttention"]
    D --> E["Move to GPU"]
    E --> F["Inference Ready"]
```

Sources: [README.md:119-153]()

## Prerequisites

Before implementing DuoAttention, ensure you have:

1. A supported model downloaded (Llama-2, Llama-3, or Mistral variants)
2. The DuoAttention package installed
3. Pre-trained attention patterns (available in the `attn_patterns` directory)

## Step 1: Load the Model

First, load your pretrained model using Hugging Face's `AutoModelForCausalLM`:

```python
import transformers
import torch

model = transformers.AutoModelForCausalLM.from_pretrained(
    "models/Llama-3-8B-Instruct-Gradient-1048k",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    attn_implementation="eager",
)
```

Important parameters:
- `torch_dtype=torch.bfloat16`: Uses bfloat16 precision for better memory efficiency
- `low_cpu_mem_usage=True`: Reduces CPU memory footprint during loading
- `attn_implementation="eager"`: Uses eager implementation instead of Flash Attention

Sources: [README.md:125-131]()

## Step 2: Load the Attention Pattern

DuoAttention relies on pre-identified attention patterns that classify each attention head as either a Retrieval Head or a Streaming Head:

```python
from duo_attn.utils import load_attn_pattern

attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)
```

The `load_attn_pattern` function retrieves:
- `attn_heads`: Classification scores for each attention head
- `sink_size`: Recommended size for attention sinks
- `recent_size`: Recommended size for recent token cache

Sources: [README.md:134-136]()

## Step 3: Sparsify Attention Heads

Next, determine the proportion of heads that should be treated as Retrieval Heads using the `sparsify_attention_heads` function:

```python
from duo_attn.utils import sparsify_attention_heads

attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)
```

Key parameter:
- `sparsity`: Controls the percentage of heads classified as Retrieval Heads
  - For MHA models (e.g., Llama-2-7B), a sparsity of 0.25 (25% Retrieval Heads) is typically optimal
  - For GQA models (e.g., Llama-3-8B), a sparsity of 0.5 (50% Retrieval Heads) is recommended

Sources: [README.md:139](), [README.md:173-174](), [README.md:192-196]()

## Step 4: Enable DuoAttention

Now, patch the model to use DuoAttention for efficient inference:

```python
from duo_attn.patch import enable_duo_attention_eval

enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)
```

Important parameters:
- `sink_size`: Number of tokens in the attention sink (typically 64)
- `recent_size`: Number of recent tokens to keep in the lightweight KV cache (typically 256)

These parameters determine the memory footprint and performance characteristics of the Streaming Heads.

Sources: [README.md:142-147]()

## Step 5: Prepare for Inference

Finally, move the model to GPU and begin inference:

```python
# Move model to GPU
model = model.cuda()

# Ready for inference!
```

Sources: [README.md:149-151]()

## Implementation Architecture

The following diagram illustrates how DuoAttention is integrated with the model's attention mechanism:

```mermaid
graph TD
    subgraph "DuoAttention Implementation"
        loadModel["Load Model\nAutoModelForCausalLM.from_pretrained()"] --> loadPattern["Load Attention Pattern\nload_attn_pattern()"]
        
        loadPattern --> sparsify["Sparsify Attention Heads\nsparsify_attention_heads()"]
        
        sparsify --> enableDuo["Patch Model\nenable_duo_attention_eval()"]
        
        subgraph "Attention Mechanism"
            attnMech["Original Attention\nMechanism"]
            
            attnMech --> bifurcate["Bifurcate Attention Heads"]
            
            bifurcate --> retrievalHeads["Retrieval Heads\n25% for MHA, 50% for GQA"]
            bifurcate --> streamingHeads["Streaming Heads\n75% for MHA, 50% for GQA"]
            
            retrievalHeads --> fullCache["Full KV Cache\nAttends to all tokens"]
            streamingHeads --> lightCache["Lightweight KV Cache\nsink_size=64\nrecent_size=256"]
        end
        
        enableDuo --> attnMech
    end
    
    subgraph "Model Inference"
        enableDuo --> gpuMove["Move to GPU\nmodel.cuda()"]
        gpuMove --> inference["Inference\nModel forward pass"]
    end
```

Sources: [README.md:119-153]()

## Key Components and Interactions

This diagram shows the core functional components and their interactions during the DuoAttention implementation:

```mermaid
classDiagram
    class ModelLoader {
        +from_pretrained(model_name)
    }
    
    class DuoAttentionUtils {
        +load_attn_pattern(pattern_path)
        +sparsify_attention_heads(attn_heads, sparsity)
    }
    
    class DuoAttentionPatch {
        +enable_duo_attention_eval(model, attn_heads, sink_size, recent_size)
    }
    
    class AttentionMechanism {
        +forward(query, key, value)
        +RetrievalHeads
        +StreamingHeads
    }
    
    class KVCache {
        +FullKVCache
        +LightweightKVCache
    }
    
    ModelLoader --> DuoAttentionUtils: 1. Load model then patterns
    DuoAttentionUtils --> DuoAttentionPatch: 2. Sparsify before patching
    DuoAttentionPatch --> AttentionMechanism: 3. Patch attention
    AttentionMechanism --> KVCache: 4. Use appropriate caches
```

Sources: [README.md:119-153]()

## Memory and Performance Improvements

By implementing DuoAttention, you can expect significant efficiency improvements:

| Model Type | Retrieval Head Ratio | Memory Reduction | Decoding Latency Reduction | Pre-filling Latency Reduction |
|------------|---------------------|------------------|----------------------------|-------------------------------|
| MHA (e.g., Llama-2-7B) | 25% | Up to 2.55× | Up to 2.18× | Up to 1.73× |
| GQA (e.g., Llama-3-8B) | 50% | Up to 1.67× | Up to 1.50× | Up to 1.63× |

These improvements scale with context length, with greater benefits for longer contexts.

Sources: [README.md:192-208]()

## Usage Example

After implementing DuoAttention, you can use the model for inference like any standard Hugging Face model:

```python
from transformers import AutoTokenizer

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("models/Llama-3-8B-Instruct-Gradient-1048k")

# Prepare input text (can be very long)
input_text = "Your very long context here..."
inputs = tokenizer(input_text, return_tensors="pt").to("cuda")

# Generate response
with torch.no_grad():
    output_ids = model.generate(
        inputs.input_ids,
        max_new_tokens=512,
        do_sample=True,
        temperature=0.7,
        top_p=0.9,
    )

# Decode output
output_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
print(output_text)
```

## Supported Models

DuoAttention currently supports the following models with pre-trained attention patterns:

- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k 
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

Sources: [README.md:115-116]()

## Notes and Recommendations

1. For optimal performance, use the recommended sparsity ratio for your model type:
   - MHA models: 25% Retrieval Heads
   - GQA models: 50% Retrieval Heads

2. The `sink_size` and `recent_size` parameters can be adjusted based on your specific use case, but the default values (64 and 256 respectively) work well for most scenarios.

3. Combined with quantization techniques, DuoAttention can enable extremely long context lengths (up to 3.3 million tokens for Llama-3-8B) on a single GPU.

Sources: [README.md:210-214]()

---

# Page: Demo Execution

# Demo Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how to run and understand the DuoAttention demo script, which showcases the system's ability to handle extremely long contexts (up to 3.3 million tokens) on a single GPU. For information about setting up the general environment, see [Environment Setup](#5.1). For implementing DuoAttention in your own code, see [Quick Start Implementation](#5.2).

## Demo Overview

The DuoAttention demo demonstrates the practical application of the framework using a quantized Llama-3-8B model with DuoAttention optimization. It showcases:

1. Efficient long-context inference (up to 3.3 million tokens)
2. Combined application of quantization and DuoAttention
3. Running on a single A100 GPU
4. Practical memory and latency improvements

```mermaid
flowchart TB
    subgraph "Demo System"
        run["run_demo.sh"] --> loadModel["Load Quantized Model\n(W8A8KV4)"]
        loadModel --> loadPattern["Load Pretrained\nAttention Patterns"]
        loadPattern --> enableDuo["Enable DuoAttention\n(sink_size=64, recent_size=256)"]
        enableDuo --> inference["Run Inference\nwith Long Context"]
    end
    
    subgraph "Memory Optimization"
        weightQuant["8-bit Weight\nQuantization"]
        kvQuant["4-bit KV Cache\nQuantization"]
        duoAttn["DuoAttention\n(50% Retrieval Heads)"]
        
        weightQuant & kvQuant & duoAttn --> reducedMem["3.3M Token Context\non Single A100"]
    end
```

Sources: [README.md:155-159]()

## Prerequisites

Before running the demo, ensure you have:

1. A machine with at least one A100 GPU (or equivalent)
2. The demo environment properly installed
3. Downloaded the required quantized model

The demo requires a specialized environment different from the main training environment:

```mermaid
flowchart LR
    subgraph "Demo Environment Setup"
        conda["conda create -yn duo_demo\npython=3.10"] --> demoEnv["conda activate duo_demo"]
        demoEnv --> duoInstall["pip install -e ."]
        duoInstall --> cudaSetup["CUDA Toolkit\n(CUDA 12.4)"]
        cudaSetup --> qserveSetup["QServe Installation\n(Quantization)"]
        qserveSetup --> flashAttn["Flash Attention 2.4.1"]
        flashAttn --> flashInfer["FlashInfer\n(Efficient Inference)"]
        flashInfer --> tensorParallel["TensorParallel"]
    end
```

Sources: [README.md:62-85]()

### Setting Up the Demo Environment

To set up the demo environment, follow these commands:

```bash
conda create -yn duo_demo python=3.10
conda activate duo_demo

# Install DuoAttention
pip install -e .

conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev

# Install QServe
git clone https://github.com:mit-han-lab/qserve
cd qserve
pip install -e .
pip install ninja packaging
pip install flash-attn==2.4.1 --no-build-isolation
cd kernels
python setup.py install

# Install FlashInfer
pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.3/
pip install tensor_parallel
```

Sources: [README.md:62-85]()

### Downloading Required Models

The demo uses specially quantized versions of the Llama-3-8B models:

```bash
mkdir -p models
cd models

# W8A8KV4 models using SmoothQuant and QServe for demo purposes
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel
```

Sources: [README.md:110-112]()

## Demo Components

The demo combines several key technologies to achieve efficient long-context inference:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Quantized Model | W8A8KV4 (8-bit weights, 8-bit activations, 4-bit KV cache) | SmoothQuant + QServe |
| DuoAttention | Bifurcated attention mechanism (retrieval + streaming heads) | `enable_duo_attention_eval` function |
| Attention Patterns | Pre-trained patterns identifying which heads are retrieval/streaming | Stored in `attn_patterns` directory |
| FlashInfer | Optimized inference kernels for large language models | Integrated with TensorParallel |

Sources: [README.md:155-159](), [README.md:110-112]()

## Running the Demo

To execute the demo, run:

```bash
bash scripts/run_demo.sh
```

This script performs the following operations:

```mermaid
sequenceDiagram
    participant User
    participant Demo as run_demo.sh
    participant Model as Quantized Model
    participant DuoAttn as DuoAttention
    
    User->>Demo: Execute script
    Demo->>Model: Load quantized Llama-3-8B model
    Note over Model: W8A8KV4 format (8-bit weights, 4-bit KV cache)
    Demo->>DuoAttn: Load pre-trained attention patterns
    DuoAttn->>Model: Apply DuoAttention optimization
    Note over Model: 50% retrieval heads with full KV cache<br>50% streaming heads with lightweight KV cache
    Model->>User: Accept long-context prompt input
    Model->>Model: Process input with up to 3.3M tokens
    Model->>User: Generate optimized output
```

Sources: [README.md:155-159]()

## Demo Implementation

The demo implementation follows this workflow, similar to the quick start implementation but with pre-quantized models:

```mermaid
flowchart TB
    subgraph "Demo Implementation Flow"
        direction TB
        modelLoad["Load Quantized Model"] --> patternLoad["Load Attention Pattern"]
        patternLoad --> sparsify["Sparsify Attention Heads\n(50% ratio for GQA models)"]
        sparsify --> enableDuo["Enable DuoAttention\n(sink_size=64, recent_size=256)"]
        enableDuo --> moveGPU["Move Model to GPU"]
        moveGPU --> inference["Run Inference"]
    end
    
    subgraph "Code Entities"
        loadModel["AutoModelForCausalLM.from_pretrained()"]
        loadAttention["load_attn_pattern()"]
        sparsifyFunction["sparsify_attention_heads()"]
        enableFunction["enable_duo_attention_eval()"]
        
        loadModel --> loadAttention --> sparsifyFunction --> enableFunction
    end
```

Sources: [README.md:119-153]()

The implementation is similar to the following code (adapted for the demo context):

```python
# Load the quantized model
model = transformers.AutoModelForCausalLM.from_pretrained(
    "models/Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    attn_implementation="eager",
)

# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-4194k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads (50% for GQA model)
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)

# Move model to GPU
model = model.cuda()

# Ready for inference!
```

Sources: [README.md:119-153]()

## Expected Outputs and Performance

When running the demo, you can expect to observe:

1. Successful loading of the quantized model with DuoAttention enabled
2. The ability to process extremely long contexts (up to 3.3 million tokens)
3. Significant memory savings compared to standard attention
4. Improved inference speed, especially during decoding

The performance improvements are particularly notable:

| Model Type | Memory Reduction | Latency Reduction |
|------------|-----------------|-------------------|
| GQA (Llama-3-8B) | Up to 1.67x | Up to 1.50x |

These improvements combine with quantization (W8A8KV4) to enable the processing of 3.3 million tokens on a single A100-80G GPU.

Sources: [README.md:210-214]()

## Troubleshooting

Common issues when running the demo include:

1. **GPU Out-of-Memory Errors**: Ensure you're using an A100 or equivalent GPU with at least 80GB of memory.

2. **Model Loading Failures**: Verify that the quantized models were downloaded correctly and placed in the proper directory.

3. **Environment Issues**: Ensure all dependencies are installed according to the demo environment setup instructions, particularly QServe, Flash Attention, and FlashInfer.

4. **CUDA Version Mismatch**: The demo requires CUDA 12.4 with the appropriate CUDA toolkit installed.

If you encounter other issues, check that the attention pattern files are properly placed in the `attn_patterns` directory and match the model you're using.

Sources: [README.md:62-85](), [README.md:155-159]()

---

# Page: Supported Models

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

# Page: Performance Improvements

# Performance Improvements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/run_efficiency.sh](scripts/run_efficiency.sh)

</details>



This document details the quantifiable performance benefits of the DuoAttention framework compared to standard attention mechanisms in large language models. We focus specifically on efficiency metrics including memory usage, latency reduction, and scaling properties across different model architectures. For information about the underlying architecture that enables these improvements, see [Architecture](#2).

## Overview of Performance Gains

DuoAttention achieves significant improvements in both memory efficiency and computational performance by selectively applying different KV cache strategies to different attention heads. The key performance improvements include:

- **Memory Usage**: Reduction by up to 2.55x for MHA models and 1.67x for GQA models
- **Decoding Latency**: Speedup by up to 2.18x for MHA models and 1.50x for GQA models
- **Pre-filling Latency**: Acceleration by up to 1.73x for MHA and 1.63x for GQA models
- **Context Length Capacity**: Combined with quantization, enables processing up to 3.3 million tokens on a single A100 GPU

Sources: [README.md:12-22]()

## Memory Efficiency

DuoAttention significantly reduces memory requirements for long-context inference by applying a full KV cache only to retrieval heads while using a lightweight, constant-size KV cache for streaming heads.

```mermaid
flowchart LR
    subgraph "Standard Attention"
        input1["Input Tokens"] --> fullAttn["Full Attention\nAll Heads"]
        fullAttn --> fullKV["Full KV Cache\nO(n) Memory"]
    end
    
    subgraph "DuoAttention"
        input2["Input Tokens"] --> split["sparsify_attention_heads()"]
        split --> retrieval["Retrieval Heads\n25% (MHA)\n50% (GQA)"]
        split --> streaming["Streaming Heads\n75% (MHA)\n50% (GQA)"]
        retrieval --> fullKVOptim["Full KV Cache"]
        streaming --> lightKV["Lightweight KV Cache\n(sink_size + recent_size)"]
        fullKVOptim --> memReduction["Memory Reduction\n2.55x (MHA)\n1.67x (GQA)"]
        lightKV --> memReduction
    end
```

Memory efficiency improvements scale with context length, approaching theoretical maximum improvements (4x for MHA with 25% retrieval heads, 2x for GQA with 50% retrieval heads) as context length increases.

Sources: [README.md:194-208]()

## Decoding Performance

Per-token decoding latency is significantly reduced with DuoAttention, especially at longer context lengths. The performance improvements come from reducing the computational overhead of attention operations on streaming heads.

```mermaid
graph TD
    subgraph "Decoding Performance Comparison"
        input["Model Input"] --> decodeFull["Standard Full Attention"]
        input --> decodeDuo["enable_duo_attention_eval()"]
        
        decodeFull --> latFull["Full Latency"]
        decodeDuo --> latReduced["Reduced Latency\n2.18x (MHA)\n1.50x (GQA)"]
        
        latFull --> comparison["Comparison"]
        latReduced --> comparison
    end
    
    subgraph "Context Length Scaling"
        length["Context Length"] --- scale["Latency Scaling"]
        scale --> fullScale["Full Attention: O(n)"]
        scale --> duoScale["DuoAttention: O(r*n+(1-r)*c)"]
        
        note["r = retrieval head ratio\nn = context length\nc = constant (sink+recent)"]
    end
```

The decoding latency reduction approaches the inverse of the retrieval head ratio as context length increases, matching the theoretical limit (e.g., 4x for MHA with 25% retrieval heads).

Sources: [README.md:195-199]()

## Pre-filling Efficiency

Pre-filling (processing the initial context before generation) also benefits significantly from DuoAttention's approach, particularly when processing large documents in smaller chunks.

```mermaid
flowchart LR
    subgraph "Pre-filling Performance"
        input["Long Context\nInput"] --> chunk["Pre-filling\nChunk Size"]
        chunk --> fullPre["Standard\nPre-filling"]
        chunk --> duoPre["DuoAttention\nPre-filling"]
        
        fullPre --> fullLatMem["Full Memory & Latency"]
        duoPre --> reducedLatMem["Reduced Memory & Latency\nMemory: 2.38x (MHA), 1.53x (GQA)\nLatency: 1.73x (MHA), 1.63x (GQA)"]
    end
```

As pre-filling chunk size decreases, DuoAttention achieves greater performance improvements, enabling more efficient processing of very long documents.

Sources: [README.md:200-204]()

## KV Budget vs. Performance Trade-offs

The ratio of retrieval heads directly impacts memory usage and latency, offering a tunable parameter to balance performance against context capabilities.

```mermaid
graph LR
    subgraph "KV Budget Trade-offs"
        budget["KV Budget\n(% of Full Attention)"] --> memory["Memory Usage"]
        budget --> latency["Decoding Latency"]
        
        memory --> linearMem["Linear Reduction\nas Budget Decreases"]
        latency --> linearLat["Linear Reduction\nas Budget Decreases"]
    end
    
    subgraph "Configuration Parameters"
        config["enable_duo_attention_eval()"] --> params["Parameters:"]
        params --> p1["model"]
        params --> p2["attn_heads"]
        params --> p3["sink_size (default 64)"]
        params --> p4["recent_size (default 256)"]
    end
```

The relationship between KV budget and performance is nearly linear, which allows practitioners to predictably balance efficiency against retrieval capability based on application requirements.

Sources: [README.md:205-208]()

## Model Architecture Impact

Different model architectures show varying degrees of improvement with DuoAttention:

| Model Type | Attention Mechanism | Optimal Retrieval Head Ratio | Max Memory Reduction | Max Latency Reduction |
|------------|---------------------|------------------------------|----------------------|-----------------------|
| Llama-2-7B | MHA                 | 25%                          | 2.55x                | 2.18x                 |
| Llama-3-8B | GQA                 | 50%                          | 1.67x                | 1.50x                 |

MHA models (like Llama-2-7B) show more dramatic improvements than GQA models (like Llama-3-8B) because GQA already incorporates some efficiency optimizations. However, both model types benefit significantly from DuoAttention.

Sources: [README.md:194-208](), [scripts/run_efficiency.sh:1-21]()

## Quantization Integration

DuoAttention can be combined with quantization techniques to further extend context handling capabilities:

```mermaid
flowchart TD
    subgraph "Extended Context Capabilities"
        model["Llama-3-8B"] --> stdAttn["Standard Attention"]
        model --> duoAttn["DuoAttention"]
        model --> quant["8-bit Weight +\n4-bit KV Quantization"]
        model --> duoQuant["DuoAttention +\n8-bit Weight +\n4-bit KV Quantization"]
        
        stdAttn --> ctxStd["Limited Context"]
        duoAttn --> ctxDuo["Extended Context"]
        quant --> ctxQuant["Extended Context"]
        duoQuant --> ctxMax["Maximum Context:\n3.3 Million Tokens\non Single A100-80G"]
    end
```

The combination of DuoAttention with quantization enables unprecedented context lengths. For example, Llama-3-8B can handle up to 3.3 million tokens on a single A100-80G GPU when both techniques are applied together.

Sources: [README.md:210-214]()

## Practical Implementation

To achieve these performance improvements in your implementation, the key steps are:

1. Load the appropriate attention pattern for your model
2. Sparsify attention heads based on desired performance/capability balance
3. Enable DuoAttention with appropriate sink and recent sizes

```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as "load_attn_pattern()"
    participant Sparsifier as "sparsify_attention_heads()"
    participant Enabler as "enable_duo_attention_eval()"
    participant Model as "LLM Model"
    
    App->>Loader: Load attention pattern with path
    Loader-->>App: Return attention heads, sink_size, recent_size
    App->>Sparsifier: Sparsify with desired ratio (e.g., 0.75 for MHA)
    Sparsifier-->>App: Return optimized patterns and sparsity
    App->>Enabler: Enable DuoAttention with model and patterns
    Enabler->>Model: Patch model's attention mechanism
    Enabler-->>App: Return patched model
    App->>Model: Run inference with long context
    Model-->>App: Return generated text with reduced memory/latency
```

The process can be customized based on your specific performance requirements and model architecture. The optimal sparsity (percentage of heads treated as streaming heads) depends on your model type: approximately 75% for MHA models and 50% for GQA models.

Sources: [README.md:125-151]()

## Performance Scaling with Context Length

The memory and latency improvements become more pronounced as context length increases:

| Context Length | MHA Memory Reduction | MHA Latency Reduction | GQA Memory Reduction | GQA Latency Reduction |
|----------------|----------------------|-----------------------|----------------------|-----------------------|
| 20K            | ~1.5x               | ~1.3x                 | ~1.2x                | ~1.15x                |
| 100K           | ~2.2x               | ~1.8x                 | ~1.4x                | ~1.3x                 |
| 500K           | ~2.45x              | ~2.1x                 | ~1.6x                | ~1.45x                |
| 1M+            | ~2.55x              | ~2.18x                | ~1.67x               | ~1.5x                 |

These improvements approach the theoretical limits determined by the retrieval head ratio as context length increases.

Sources: [README.md:195-199]()

## Conclusion

DuoAttention provides substantial performance improvements across memory usage and latency for both decoding and pre-filling operations. The gains are most significant for MHA models and at longer context lengths, with practical improvements scaling nearly linearly with the ratio of streaming to retrieval heads.

The integration with quantization techniques enables truly massive context lengths on standard hardware, making DuoAttention a practical solution for efficient deployment of long-context LLMs in production environments.

Sources: [README.md:12-22](), [README.md:194-214]()