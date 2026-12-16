<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 2 Model Architecture · fetched 2026-12-02 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/7b-sh-32k-v1.yml](configs/7b-sh-32k-v1.yml)
- [stripedhyena/model.py](stripedhyena/model.py)

</details>



## Purpose and Scope

This document provides a technical overview of the StripedHyena model architecture, detailing its hybrid design that combines rotary attention mechanisms and gated convolutions in Hyena blocks. This page focuses on the core architectural components and their organization, explaining how these elements work together to form a complete language model. For details about specific attention mechanisms, see [Attention Mechanisms](#2.1), and for information about Hyena filters, see [Hyena Filters](#2.2).

Sources: [README.md:11-14]()

## Overview

StripedHyena is a hybrid deep signal processing architecture designed as an alternative to traditional Transformer models. It specializes its layer types, with Hyena layers implementing the bulk of sequence processing computation and attention layers supplementing targeted pattern recall capabilities. This architecture offers several advantages including efficient autoregressive generation, lower latency, faster decoding, and improved scaling on long contexts.

```mermaid
graph TD
    subgraph "StripedHyena Model"
        A["Embedding Layer"] --> B["Layer Stack"]
        B --> C["Normalization"]
        C --> D["Unembedding Layer"]
        
        subgraph "Layer Stack"
            E["Alternating Layers"]
            E --> F["AttentionBlock"]
            E --> G["ParallelGatedConvBlock"]
        end
    end
```

Sources: [README.md:11-14](), [stripedhyena/model.py:336-370]()

## Architecture Components

The StripedHyena model follows a sequential architecture consisting of:

1. **Embedding Layer**: Converts input tokens to embeddings
2. **Layer Stack**: Processes embeddings through alternating attention and Hyena blocks
3. **Normalization**: Applies final RMSNorm
4. **Unembedding Layer**: Projects to vocabulary logits

The key innovation is in the alternating pattern of different layer types throughout the model depth.

```mermaid
flowchart TB
    subgraph "StripedHyena Class Structure"
        SH["StripedHyena"]
        SH --> EL["VocabParallelEmbedding"]
        SH --> BS["Blocks (ModuleList)"]
        SH --> NORM["RMSNorm"]
        SH --> UE["Unembedding"]
        
        BS --> AB["AttentionBlock(s)"]
        BS --> GC["ParallelGatedConvBlock(s)"]
        
        AB --> ANorm["RMSNorm"]
        AB --> MHA["MHA (Flash Attention)"]
        AB --> PMLP1["ParallelGatedMLP"]
        
        GC --> GNorm["RMSNorm"]
        GC --> PHF["ParallelHyenaFilter"]
        GC --> PMLP2["ParallelGatedMLP"]
    end
```

Sources: [stripedhyena/model.py:336-370](), [configs/7b-sh-32k-v1.yml:1-52]()

## Layer Organization

StripedHyena uses a specific alternating pattern of attention and Hyena layers. In the default 7B configuration (StripedHyena-7B), the model consists of 32 total layers with:

- **Attention Layers**: Located at indices 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31
- **Hyena Layers**: Located at indices 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32

This means Hyena layers slightly outnumber attention layers, with Hyena layers at both the input and output boundaries of the network.

| Layer Type | Count | Position |
|------------|-------|----------|
| Attention  | 16    | Even-indexed positions (after 0) |
| Hyena      | 17    | Odd-indexed positions (including 0) |

Sources: [configs/7b-sh-32k-v1.yml:6-8](), [stripedhyena/model.py:324-333]()

## AttentionBlock

The `AttentionBlock` class implements the attention mechanism in StripedHyena. It contains:

1. Pre-normalization and post-normalization layers (RMSNorm)
2. Multi-head attention with rotary embeddings
3. Parallel gated MLP

```mermaid
flowchart TB
    subgraph "AttentionBlock"
        Input["Input Tensor"] --> PreNorm["pre_norm (RMSNorm)"]
        PreNorm --> MHA["inner_mha_cls (MHA)"]
        MHA --> Add1["+ Input (Residual)"]
        Add1 --> PostNorm["post_norm (RMSNorm)"]
        PostNorm --> PGMLP["mlp (ParallelGatedMLP)"]
        PGMLP --> Add2["+ Add1 (Residual)"]
        Add2 --> Output["Output Tensor"]
    end
```

The attention module uses rotary position embeddings and can optionally use Flash Attention for improved performance. The block employs two residual connections: one after the attention module and another after the MLP.

Sources: [stripedhyena/model.py:26-82]()

## ParallelGatedConvBlock

The `ParallelGatedConvBlock` class implements the Hyena portion of the architecture and consists of:

1. Pre-normalization and post-normalization layers (RMSNorm)
2. Projections for input transformation 
3. ParallelHyenaFilter for sequence processing
4. Output projection
5. Parallel gated MLP

```mermaid
flowchart TB
    subgraph "ParallelGatedConvBlock"
        Input["Input Tensor"] --> PreNorm["pre_norm (RMSNorm)"]
        PreNorm --> Proj["projections (Linear)"]
        Proj --> Filter["filter (ParallelHyenaFilter)"]
        Filter --> OutDense["out_filter_dense (Linear)"]
        OutDense --> Add1["+ Input (Residual)"]
        Add1 --> PostNorm["post_norm (RMSNorm)"]
        PostNorm --> PGMLP["mlp (ParallelGatedMLP)"]
        PGMLP --> Add2["+ Add1 (Residual)"]
        Add2 --> Output["Output Tensor"]
    end
```

This block combines convolution-like processing with MLP operations. Like the attention block, it also uses two residual connections.

Sources: [stripedhyena/model.py:277-321]()

## ParallelHyenaFilter

The `ParallelHyenaFilter` class is a key innovation in StripedHyena. It processes sequences through a combination of:

1. Short-range FIR (Finite Impulse Response) filters
2. Long-range IIR (Infinite Impulse Response) filters based on complex poles and residues

```mermaid
flowchart TB
    subgraph "ParallelHyenaFilter"
        Input["Input Tensor"] --> ShortFIR["Short Filter (FIR)"]
        ShortFIR --> Split["Split into x1, x2, v"]
        Split --> LongIIR["Long Filter (IIR)"]
        LongIIR --> Output["Output Tensor"]
        
        subgraph "Inference Paths"
            Parallel["parallel_forward"] --- PFir["parallel_fir"]
            Parallel --- PIir["parallel_iir"]
            Sequential["sequential_forward"] --- SFir["step_fir"]
            Sequential --- SIir["step_iir"]
        end
    end
```

The filter can operate in two modes:
- **Parallel mode**: Processes the entire sequence at once (during training and prefill)
- **Sequential mode**: Processes tokens one by one (during autoregressive generation)

Sources: [stripedhyena/model.py:85-275]()

## Forward Pass Flow

The model supports two types of forward passes:

1. **Stateless Forward**: Used during training and when processing complete sequences
2. **Stateful Forward**: Used during inference, particularly for autoregressive generation

```mermaid
flowchart TB
    subgraph "StripedHyena Forward Pass"
        Input["Input Tokens"] --> Embed["embedding_layer.embed"]
        
        Embed --> Check{"inference_params_dict?"}
        Check -->|Yes| Stateful["stateful_forward"]
        Check -->|No| Stateless["stateless_forward"]
        
        Stateful --> Norm["norm (RMSNorm)"]
        Stateless --> Norm
        
        Norm --> Unembed["unembed.unembed"]
        Unembed --> Output["Output Logits"]
    end
```

During inference, the model maintains state information to enable efficient autoregressive generation, particularly for the recurrent components in the Hyena filters.

Sources: [stripedhyena/model.py:358-387]()

## Inference Parameters

For efficient inference, StripedHyena uses two types of inference parameter objects:

1. **InferenceParams**: Used by attention blocks, storing key-value caches
2. **RecurrentInferenceParams**: Used by Hyena blocks, storing states for FIR and IIR filters

This allows the model to efficiently process sequences token-by-token during generation without recomputing previous states.

```mermaid
flowchart TB
    subgraph "Inference Parameters"
        IP["initialize_inference_params"]
        IP --> MHA["mha: InferenceParams"]
        IP --> HY["hyena: RecurrentInferenceParams"]
        
        MHA --> MS["max_seqlen"]
        MHA --> MB["max_batch_size"]
        MHA --> SO1["seqlen_offset"]
        
        HY --> FL["fir_filter_length"]
        HY --> SD["state_dim"]
        HY --> SO2["seqlen_offset"]
    end
```

Sources: [stripedhyena/model.py:389-402]()

## Configuration

The model architecture is highly configurable through a YAML configuration file. Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| vocab_size | Size of the vocabulary | 32000 |
| hidden_size | Model dimension | 4096 |
| num_filters | Number of filters in Hyena blocks | 4096 |
| attn_layer_idxs | Indices of attention layers | [1,3,5,...] |
| hyena_layer_idxs | Indices of Hyena layers | [0,2,4,...] |
| num_layers | Total number of layers | 32 |
| short_filter_length | Length of FIR filter | 3 |
| num_attention_heads | Number of attention heads | 32 |
| state_size | Number of recurrent states per channel | 2 |
| proj_groups | Number of groups in GQA | 4 |
| hyena_filter_groups | Number of groups in Hyena | 1 |

Sources: [configs/7b-sh-32k-v1.yml:1-52]()

## Optimization Features

StripedHyena supports several optimization features for improved performance:

1. **Flash Attention**: Fast attention implementation
2. **Flash RMSNorm**: Optimized normalization 
3. **Flash Depthwise**: Optimized FIR filtering (optional)
4. **FlashFFTConv**: Fast FFT-based convolution (optional)

These optimizations, particularly Flash Attention, are critical for efficient processing of long sequences.

Sources: [configs/7b-sh-32k-v1.yml:38-48](), [stripedhyena/model.py:438-445]()

## Numerical Precision

The model supports mixed precision for improved performance while maintaining numerical stability:

- Most parameters use `bfloat16` for efficiency
- Poles and residues in Hyena filters are kept in `float32` for stability

This is particularly important for the stable computation of the complex-valued operations in the IIR filters.

Sources: [stripedhyena/model.py:438-445](), [README.md:116]()

---

