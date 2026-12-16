<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 7 Performance Improvements · fetched 2026-11-22 -->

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