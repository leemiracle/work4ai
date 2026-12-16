<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-1 · page 1 Grok-1 Overview · fetched 2026-11-19 -->

# Grok-1 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose

This document provides an introduction to the Grok-1 repository, explaining what Grok-1 is, its key architectural components, and the purpose of the codebase. This overview is intended to give you a high-level understanding of the system. For specific implementation details, refer to the corresponding sections in this wiki.

For setup instructions and running Grok-1, see [Getting Started](#2).
For detailed model architecture, see [Model Architecture](#3).

## What is Grok-1?

Grok-1 is a large language model with 314 billion parameters, implemented as a Mixture of Experts (MoE) architecture. This repository contains the JAX code for loading and running the Grok-1 open-weights model. The implementation focuses on providing a working example without requiring custom kernels, allowing users to validate the model's correctness.

Sources: [README.md:1-19]()

## Model Specifications

Grok-1 is built with the following specifications:

| Feature | Specification |
|---------|---------------|
| Parameters | 314 billion |
| Architecture | Mixture of 8 Experts (MoE) |
| Experts Per Token | 2 experts used |
| Layers | 64 |
| Attention Heads | 48 for queries, 8 for keys/values |
| Embedding Size | 6,144 |
| Tokenization | SentencePiece with 131,072 tokens |
| Maximum Context Length | 8,192 tokens |
| Additional Features | Rotary embeddings (RoPE), activation sharding, 8-bit quantization |

Sources: [README.md:21-36]()

## System Architecture Overview

### High-Level Component Diagram

```mermaid
graph TD
    subgraph "Core Model"
        A["LanguageModel"] --> B["Transformer"]
        B --> C["DecoderLayer"]
        C --> D["MultiHeadAttention"]
        C --> E["MoELayer"]
        E --> F["Router"]
    end
    
    subgraph "Runtime Infrastructure"
        G["InferenceRunner"] --> H["ModelRunner"]
        H --> A
        G --> I["Tokenizer"]
        G --> J["Memory Management"]
    end
    
    subgraph "Checkpoint System"
        K["Checkpoint Loading"] --> L["State Restoration"]
    end
    
    M["run.py"] --> G
    G --> K
```

Sources: [README.md:3-19]()

### Inference Data Flow

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenizer"]
    B --> |"Token IDs"| C["LanguageModel"]
    
    subgraph "Model Processing"
        C --> D["Embeddings"]
        D --> E["Transformer Stack"]
        E --> |"64 Layers"| F["Final Layer Norm"]
        F --> G["Output Logits"]
    end
    
    G --> H["Sampling"]
    H --> I["Selected Token"]
    I --> |"Feed Back for Next Token"| C
    I --> J["Detokenize"]
    J --> K["Generated Text"]
    
    L["KV-Cache Memory"] <--> E
```

Sources: [README.md:15-19]()

## Core Components

### Transformer Architecture

Grok-1 uses a decoder-only transformer architecture with 64 layers. Each layer consists of:

1. Multi-head attention with 48 query heads and 8 key/value heads
2. Mixture of Experts feed-forward networks
3. Residual connections and normalization layers

The model employs rotary position embeddings (RoPE) to encode positional information.

```mermaid
graph TD
    subgraph "Grok-1 Transformer Layer"
        A["Input"] --> B["RMSNorm"]
        B --> C["Multi-Head Attention"]
        C --> D["Residual Connection"]
        D --> E["RMSNorm"]
        E --> F["MoE Feed Forward"]
        F --> G["Residual Connection"]
        G --> H["Output to Next Layer"]
        
        subgraph "Multi-Head Attention Details"
            C1["48 Query Heads"]
            C2["8 Key/Value Heads"]
            C3["Rotary Position Embeddings"]
        end
    end
```

Sources: [README.md:25-35]()

### Mixture of Experts (MoE)

The Mixture of Experts architecture is a key component of Grok-1, allowing the model to have 314B parameters while keeping computation efficient:

```mermaid
graph TD
    A["Input Token Representation"] --> B["Router"]
    B --> C["Expert Selection"]
    C --> D["Process with 2 Selected Experts"]
    
    subgraph "8 Expert Networks"
        E1["Expert 1"]
        E2["Expert 2"]
        E3["Expert 3"]
        E4["Expert 4"]
        E5["Expert 5"]
        E6["Expert 6"]
        E7["Expert 7"]
        E8["Expert 8"]
    end
    
    D --> F["Combine Expert Outputs"]
    F --> G["Output Token Representation"]
```

For each token, the router selects 2 out of 8 available experts to process the token. This allows the model to have a large number of parameters while only activating a fraction of them for any given input.

Sources: [README.md:25-27]()

## Implementation Structure

The key code components that implement Grok-1:

```mermaid
classDiagram
    class LanguageModel {
        +Transformer model
        +__call__(tokens, memory)
        +init_memory()
    }
    
    class Transformer {
        +DecoderLayer[] layers
        +__call__(embeddings, mask, memory)
    }
    
    class DecoderLayer {
        +MultiHeadAttention attention
        +MoELayer feed_forward
        +__call__(inputs, mask, padding_mask, memory)
    }
    
    class MoELayer {
        +Router router
        +num_experts
        +num_selected_experts
        +__call__(inputs, padding_mask)
    }
    
    class InferenceRunner {
        +ModelRunner model_runner
        +initialize()
        +run()
    }
    
    class ModelRunner {
        +initialize()
        +load_or_init()
    }
    
    InferenceRunner --> ModelRunner
    ModelRunner --> LanguageModel
    LanguageModel --> Transformer
    Transformer --> DecoderLayer
    DecoderLayer --> MultiHeadAttention
    DecoderLayer --> MoELayer
```

The implementation is designed to:
1. Load large model weights from checkpoints
2. Perform efficient text generation with support for various sampling strategies
3. Utilize JAX for distributed computation via pjit and sharding

Sources: [README.md:3-19]()

## Using the Repository

This repository allows you to:

1. Download the Grok-1 model weights
2. Load the model checkpoint
3. Run inference with the model on your own text inputs

For detailed instructions on setting up and running Grok-1, see [Getting Started](#2).

Sources: [README.md:4-14]()

## Limitations

The current implementation has some limitations:

1. Due to the model's size (314B parameters), a machine with significant GPU memory is required.
2. The implementation of the MoE layer is not optimized for efficiency, as it was designed to avoid custom kernels.

Sources: [README.md:18-19]()

## Licensing

The code and associated Grok-1 weights are licensed under the Apache 2.0 license. This license applies to the source files in the repository and the model weights.

For more information about the license and contribution guidelines, see [Development and Contribution](#5).

Sources: [README.md:52-56]()

---

