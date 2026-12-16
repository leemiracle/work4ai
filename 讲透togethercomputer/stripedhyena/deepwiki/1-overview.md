<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This documentation provides a comprehensive guide to StripedHyena, a novel hybrid architecture that combines rotary attention mechanisms with gated convolutions through Hyena blocks. StripedHyena is designed as an alternative to traditional Transformer models, offering competitive performance with improved efficiency for both short and long-context processing. This overview introduces the architecture, key features, and components of the StripedHyena model implementation.

For details on project structure and organization, see [Project Structure](#1.1). For installation instructions, see [Installation & Setup](#1.2).

Sources: [README.md:10-21](), [pyproject.toml:5-9]()

## What is StripedHyena?

StripedHyena is a deep signal processing, hybrid architecture that represents the first alternative model architecture competitive with the best open-source Transformers of similar sizes in both short and long-context evaluations. The architecture consists of two main components:

1. **Rotary (grouped) attention layers** - Specialized for targeted pattern recall
2. **Gated convolutions in Hyena blocks** - Handling the bulk of sequence processing computation

This specialized layer composition allows StripedHyena to achieve efficient autoregressive generation while maintaining high performance on various language tasks.

Sources: [README.md:11-14]()

## Key Features

StripedHyena offers several advantages over traditional Transformer architectures:

- **Efficient long-context processing** - Generate sequences over 500k tokens with a single 80GB GPU
- **Low latency generation** - Faster decoding and higher throughput than Transformers
- **Improved training efficiency** - Significantly faster training and finetuning at long context (>3x at 131k)
- **Better scaling laws** - Improved scaling compared to state-of-the-art architectures on both natural language and biological sequences
- **Training robustness** - Can be trained beyond the compute-optimal frontier (beyond Chinchilla-optimal token amounts)

Sources: [README.md:16-20]()

## StripedHyena Architecture

The architecture of StripedHyena employs a hybrid approach that leverages the specialization of different layer types. Below is a high-level view of the model architecture:

```mermaid
graph TD
    subgraph "StripedHyena Model"
        Input["Input Tokens"] --> Embedding["Embedding Layer"]
        Embedding --> LayerStack["Layer Stack"]
        LayerStack --> UnEmbedding["Unembedding Layer"]
        UnEmbedding --> Output["Output Logits"]
        
        subgraph "Layer Stack Components"
            LayerStack --> AttentionLayers["Attention Layers"]
            LayerStack --> HyenaLayers["Hyena Layers"]
            
            AttentionLayers --> RotaryAttention["Rotary Attention\nwith GroupedQKV"]
            RotaryAttention --> ParallelGatedMLP["Parallel Gated MLP"]
            
            HyenaLayers --> ShortFilter["Short Filter (FIR)"]
            HyenaLayers --> LongFilter["Long Filter (Hyena)"]
            LongFilter --> HybridFilter["Hybrid (IIR + FIR) Filter"]
            HybridFilter --> ParallelGatedMLP2["Parallel Gated MLP"]
        end
    end
```

The model interleaves attention and Hyena layers throughout the network. According to the configuration, the default 7B model has 32 layers total, with 16 attention layers and 17 Hyena layers arranged in a specific pattern.

Sources: [README.md:13-14](), [configs/7b-sh-32k-v1.yml:3-9]()

## Core Components

```mermaid
classDiagram
    class StripedHyena {
        vocab_size
        hidden_size
        num_layers
        embedding_layer
        layer_stack
        final_norm
        unembedding_layer
        forward()
    }
    
    class AttentionBlock {
        norm_attn
        attn
        norm_mlp
        mlp
        forward()
    }
    
    class ParallelGatedConvBlock {
        norm_conv
        conv
        norm_mlp
        mlp
        forward()
    }
    
    class ParallelHyenaFilter {
        short_filter
        long_filter
        forward()
    }
    
    class RotaryAttention {
        num_heads
        proj_groups
        rotary_emb
        forward()
    }
    
    StripedHyena --> AttentionBlock: contains
    StripedHyena --> ParallelGatedConvBlock: contains
    AttentionBlock --> RotaryAttention: uses
    ParallelGatedConvBlock --> ParallelHyenaFilter: uses
```

The StripedHyena model is composed of several key components:

1. **Embedding and Unembedding Layers** - Convert tokens to/from hidden representations
2. **Layer Stack** - Alternating attention and Hyena layers:
   - **Attention Blocks** - Implement rotary attention with grouped query-key-value projections
   - **Parallel Gated Conv Blocks** - Implement the Hyena filters with short and long components
3. **Normalization** - RMSNorm layers applied before each component

Sources: [configs/7b-sh-32k-v1.yml:1-32]()

## Inference Engine

StripedHyena includes a specialized inference engine that optimizes text generation:

```mermaid
flowchart TD
    subgraph "Text Generation Pipeline"
        Input["Input Prompt"] --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenizedPrompt["Tokenized Prompt"]
        TokenizedPrompt --> Prefill["Prefill Stage\nprocess entire prompt"]
        Prefill --> Cache["KV Cache + Filter States"]
        Cache --> AutoregressiveGeneration["Autoregressive Generation"]
        AutoregressiveGeneration --> NextToken["Next Token"]
        NextToken -->|Add to sequence| AutoregressiveGeneration
        NextToken -->|Stop condition met| Detokenizer["Detokenizer"]
        Detokenizer --> Output["Generated Text"]
    end
```

The inference engine supports different prefill styles that optimize for different scenarios:

- **FFT-based prefill** (`prefill_style: fft`) - Default for most prompts, balances speed and memory usage
- **Recurrence-based prefill** (`prefill_style: recurrence`) - For very long prompts, uses less memory but is slower

The engine also leverages several optimizations:
- Flash Attention v2 for efficient attention computation
- Custom kernels for operations like normalization
- Optional FlashFFTConv for optimized convolutions

Sources: [configs/7b-sh-32k-v1.yml:36-48](), [README.md:79-81]()

## Available Models

StripedHyena currently offers two main model variants:

1. **StripedHyena-Hessian-7B** - The base language model
2. **StripedHyena-Nous-7B** - A chat-optimized variant developed in collaboration with Nous Research

Additionally, there is a biological foundation model:

3. **Evo-1-7B** - A biological foundation model for long-context modeling and design of biological sequences

These models share the same architecture but are trained on different datasets and optimized for different tasks.

Sources: [README.md:22-40]()

## Usage and Integration

StripedHyena can be used in two main ways:

1. **Standalone Implementation** - Direct use of the StripedHyena model through the provided scripts
2. **HuggingFace Integration** - Using the models through the HuggingFace Transformers library

The implementation also supports integration with custom kernels for performance optimization, such as:

- **FlashAttention-v2** (required)
- **FusedRMSNorm** (required) 
- **FlashDepthwise** (compatible)
- **FlashFFTConv** (compatible)

For more detailed information about text generation, see [Text Generation](#3), and for HuggingFace integration details, see [HuggingFace Integration](#3.2).

Sources: [README.md:51-96](), [configs/7b-sh-32k-v1.yml:39-48]()

## Performance and Benchmarks

StripedHyena models have been evaluated on standard language model benchmarks to validate their performance. For the 7B model, reported scores on common benchmarks include:

- ARC Challenge: 0.570 (acc norm)
- HellaSwag: 0.816 (acc norm)
- Winogrande: 0.735 (acc)

These scores serve as a baseline to verify correct model operation in your environment.

Sources: [README.md:98-106]()

---

