<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-1 · page 3 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)

</details>



This document provides a detailed technical overview of the Grok-1 model architecture. It covers the structural components, design principles, and implementation details that form the foundation of this 314B parameter language model. For information on using the model for inference, see [Running Inference](#2.3).

## Overview

Grok-1 is a large language model using a decoder-only transformer architecture with a Mixture of Experts (MoE) design. The model features 314 billion parameters distributed across 64 transformer layers, implementing a sparse MoE approach that selectively activates only a portion of the network for each token.

**Diagram: High-Level Model Architecture**
```mermaid
flowchart TD
    subgraph "Grok-1 Language Model"
        direction TB
        input["Input Tokens"] --> embeddings["Token Embeddings"]
        embeddings --> transformer["Transformer Stack"]
        transformer --> norm["Final RMSNorm"]
        norm --> projection["Output Projection"]
        projection --> logits["Logits/Next Token Prediction"]
        
        subgraph "Key Components"
            direction LR
            comp1["64 Transformer Layers"]
            comp2["Mixture of 8 Experts"]
            comp3["48 Query Heads / 8 KV Heads"]
            comp4["6,144 Embedding Dimension"]
            comp5["Rotary Position Embeddings"]
        end
    end
```

Sources: [README.md:20-36](), [model.py:1201-1289]()

**Core Specifications:**
- Parameters: 314B
- Layers: 64
- Embedding Size: 6,144
- Attention Heads: 48 query heads, 8 key/value heads
- MoE Architecture: 8 experts per layer, 2 experts used per token
- Maximum Context Length: 8,192 tokens
- Tokenizer: SentencePiece with 131,072 token vocabulary

## Transformer Architecture

Grok-1 uses a decoder-only transformer architecture with key optimizations for scaling, including grouped-query attention and sparse activation via Mixture of Experts.

### Layer Structure

Each of the 64 transformer layers follows a standard pattern with two residual connections:

**Diagram: Transformer Layer Structure**
```mermaid
flowchart TD
    input["Input"] --> norm1["RMSNorm"]
    norm1 --> attn["Multi-Head Attention"]
    attn --> addnorm1["Add & RMSNorm"]
    addnorm1 --> moe["MoE Feed-Forward"]
    moe --> output["Output + Residual Connection"]
    
    input --> |"Residual Connection"| addnorm1
    addnorm1 --> |"Residual Connection"| output
```

Sources: [model.py:1010-1103]()

The implementation in the `DecoderLayer` class handles both attention and feed-forward processing, with the option to use either standard feed-forward networks or Mixture of Experts.

### Attention Mechanism

Grok-1 implements a unique approach to attention, using 48 query heads but only 8 key/value heads - a technique known as grouped-query attention that saves computation and parameters.

**Diagram: Multi-Head Attention**
```mermaid
flowchart LR
    subgraph "MultiHeadAttention"
        direction TB
        inp["Input"] --> qproj["Query Projection\n(48 heads)"]
        inp --> kproj["Key Projection\n(8 heads)"]
        inp --> vproj["Value Projection\n(8 heads)"]
        
        qproj --> |"Apply RoPE"| q["Query"]
        kproj --> |"Apply RoPE"| k["Key"] 
        vproj --> v["Value"]
        
        q --> attn["Attention Calculation"]
        k --> attn
        v --> attn
        
        attn --> out["Linear Output Projection"]
    end
    
    subgraph "Memory Management"
        kv["KV Cache\nStores previous keys/values"]
    end
    
    k <--> kv
    v <--> kv
```

Sources: [model.py:694-912]()

The attention implementation includes these key features:
- **Rotary Position Embeddings (RoPE)**: Applies position information directly in the attention mechanism
- **Grouped-Query Attention**: Uses more query heads than key/value heads for efficient scaling
- **KV-Caching**: Stores previously computed keys and values for efficient autoregressive generation

## Mixture of Experts (MoE)

The MoE architecture is a central scaling innovation in Grok-1, allowing for a massive increase in parameter count without a proportional increase in computation for any single forward pass.

**Diagram: Mixture of Experts Architecture**
```mermaid
flowchart TD
    input["Input Tokens"] --> router["Router Network"]
    router --> |"Routing Weights"| experts["8 Expert Networks"]
    
    subgraph "Expert Selection"
        direction LR
        router --> topk["Top-K Selection\n(K=2)"]
        topk --> gate["Gating Values"]
    end
    
    experts --> |"Expert Outputs"| combine["Weighted Combination"]
    gate --> combine
    combine --> output["Final Output"]
```

Sources: [model.py:208-250](), [model.py:272-400]()

The MoE implementation works as follows:
1. A router network computes routing probabilities for each token to each expert
2. The top 2 experts are selected for each token
3. Token representations are processed by only their selected experts
4. Outputs are combined with a weighted sum based on routing probabilities

This design allows Grok-1 to have 314B parameters while only using a fraction (~25%) of them for any single token, significantly improving computational efficiency.

## Memory Management

Efficient memory handling is critical for transformer models, especially for long sequence handling. Grok-1 implements a KV-cache system for autoregressive generation.

**Diagram: Memory System Structure**
```mermaid
classDiagram
    class Memory {
        +List[KVMemory] layers
    }
    
    class KVMemory {
        +Array k
        +Array v
        +Array step
    }
    
    Memory "1" *-- "64" KVMemory : contains
    
    class Transformer {
        +init_memory(batch_size, sequence_len, dtype)
        +__call__(embeddings, mask, memory)
    }
    
    Transformer --> Memory : creates/manages
```

Sources: [model.py:178-206](), [model.py:1313-1324]()

The memory system:
- Maintains separate key and value caches for each attention layer
- Tracks the current position in the sequence with a step counter
- Efficiently appends new tokens during autoregressive generation
- Optimizes memory usage for large context lengths

## Component Architecture

The Grok-1 model is structured as a hierarchy of components, each handling specific aspects of the model's functionality.

**Diagram: Component Hierarchy**
```mermaid
classDiagram
    class LanguageModel {
        +Transformer model
        +LanguageModelConfig config
        +__call__(tokens, memory)
        +init_memory(batch_size, seq_len)
    }
    
    class Transformer {
        +int num_layers
        +int num_q_heads
        +int num_kv_heads
        +int num_experts
        +__call__(embeddings, mask, memory)
    }
    
    class DecoderLayer {
        +MultiHeadAttention attn
        +MoELayer moe
        +__call__(inputs, mask, padding_mask, memory)
    }
    
    class MultiHeadAttention {
        +__call__(query, key, value, mask, kv_memory)
    }
    
    class MoELayer {
        +Router router
        +num_experts
        +num_selected_experts
        +__call__(inputs, padding_mask)
    }
    
    class Router {
        +compute_routing_prob(inputs, padding_mask, num_experts)
    }
    
    LanguageModel *-- Transformer
    Transformer *-- "64" DecoderLayer
    DecoderLayer -- MultiHeadAttention
    DecoderLayer -- MoELayer
    MoELayer -- Router
```

Sources: [model.py:1146-1290](), [model.py:1291-1398](), [model.py:1010-1103](), [model.py:694-912](), [model.py:272-400](), [model.py:208-250]()

### Language Model

The `LanguageModel` class [model.py:1202-1289]() serves as the top-level component that:
1. Embeds input tokens
2. Processes them through the transformer stack
3. Converts the final hidden states to logits for token prediction
4. Manages memory initialization and prefilling

### Transformer Stack

The `Transformer` class [model.py:1292-1398]() orchestrates the flow of data through multiple decoder layers, maintaining the proper shape of tensors and managing memory across layers.

### Decoder Layer

Each `DecoderLayer` [model.py:1010-1103]() implements:
1. Self-attention with RMSNorm
2. Feed-forward processing (either standard or MoE)
3. Residual connections
4. Memory management for key-value caching

### Mixture of Experts Implementation

The MoE functionality is implemented through:
- `Router` [model.py:208-250](): Calculates routing probabilities
- `MoELayer` [model.py:272-400](): Manages expert selection and combination

## Configuration and Initialization

Grok-1's architecture is configured through a set of configuration objects that specify model dimensions, layer counts, and other hyperparameters.

**Diagram: Configuration Hierarchy**
```mermaid
flowchart TD
    lmconfig["LanguageModelConfig"] --> transconfig["TransformerConfig"]
    transconfig --> |"makes"| transformer["Transformer"]
    lmconfig --> |"makes"| lm["LanguageModel"]
    
    subgraph "Key Configuration Parameters"
        p1["vocab_size: 131072"]
        p2["emb_size: 6144"]
        p3["num_layers: 64"]
        p4["num_q_heads: 48"]
        p5["num_kv_heads: 8"]
        p6["num_experts: 8"]
        p7["num_selected_experts: 2"]
    end
```

Sources: [model.py:420-474](), [model.py:1146-1196]()

The configuration system:
- Defines model dimensions and hyperparameters
- Specifies sharding rules for distributed execution
- Creates the appropriate model components
- Sets up memory structures

## Additional Optimizations

Grok-1 implements several optimizations for efficient processing:

1. **Activation Sharding**: Distributes activations across devices for parallel processing
2. **8-bit Quantization**: Supports weight quantization for reduced memory footprint
3. **Rotary Position Embeddings**: More efficient than traditional positional encodings
4. **RMSNorm**: Used instead of LayerNorm for efficiency and stability

Sources: [README.md:32-35](), [model.py:489-496](), [model.py:635-691]()

## Full Data Flow

The complete data flow through the model during inference follows this path:

**Diagram: Full Inference Data Flow**
```mermaid
flowchart TD
    input["Input Tokens"] --> embed["Token Embeddings"]
    embed --> |"For each of 64 layers"| attn["Multi-Head Attention"]
    attn --> |"KV Cache"| memory["Memory Storage"]
    attn --> ffn["MoE Feed-Forward"]
    ffn --> |"Next Layer"| next["Next Layer or Output"]
    next --> norm["Final RMSNorm"]
    norm --> proj["Output Projection"]
    proj --> logits["Token Logits"]
    logits --> sample["Sampling"]
    sample --> output["Output Token"]
    
    memory -.-> |"For next token prediction"| attn
```

Sources: [model.py:1211-1289](), [model.py:1326-1398]()

During generation, previously computed keys and values are cached in memory, allowing the model to efficiently process one token at a time without re-computing attention for previous tokens in the sequence.

For more detailed information on specific components, see [Transformer Architecture](#3.1), [Mixture of Experts](#3.2), and [Memory and KV-Cache](#3.3).

---

