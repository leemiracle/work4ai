<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · page 3 Technical Implementation · fetched 2026-11-22 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a detailed overview of HART's technical implementation, focusing on the core components, architecture, and optimizations that enable efficient high-resolution image generation. It covers the internal workings of the hybrid tokenizer, autoregressive model, residual diffusion module, and CUDA optimizations. For usage instructions, see [Getting Started](#2), and for high-level concepts, see [Overview](#1).

## System Architecture

HART uses a hybrid approach combining autoregressive (AR) modeling with lightweight diffusion to achieve both high quality and efficiency. The system integrates several specialized components working together to transform text prompts into 1024×1024 images.

```mermaid
flowchart TD
    subgraph "External Models"
        ShieldGemma["ShieldGemma-2B\nSafety Filter"]
        Qwen["Qwen2-VL-1.5B-Instruct\nText Encoder"]
    end

    subgraph "HART System"
        HybridTokenizer["HybridTokenizer\nDiscrete + Continuous"]
        ARModel["AutoregressiveModel\nDiscrete token prediction"]
        DiffusionModule["ResidualDiffusionModule\nContinuous refinement"]
        Decoder["ImageDecoder\nLatent to pixel space"]
    end

    TextPrompt["Text Prompt"] --> ShieldGemma
    ShieldGemma --> |"Safe prompt"| Qwen
    Qwen --> |"Text embeddings"| ARModel
    
    ARModel --> |"Discrete tokens"| Decoder
    DiffusionModule --> |"Continuous refinements"| Decoder
    HybridTokenizer --> |"Token decomposition"| ARModel
    HybridTokenizer --> |"Token decomposition"| DiffusionModule
    
    Decoder --> GeneratedImage["1024x1024 Image"]
```

Sources: README.md

## Core Components

HART's implementation consists of three primary technical components that work together to generate high-quality images efficiently.

### Hybrid Tokenizer

The hybrid tokenizer is a key innovation in HART that decomposes autoencoder latents into two components:

1. **Discrete tokens**: Representing the "big picture" aspects of the image
2. **Continuous tokens**: Capturing residual details that cannot be accurately represented by discrete tokens alone

This hybrid approach significantly improves reconstruction quality compared to discrete-only tokenizers, reducing FID from 2.11 to 0.30 on the MJHQ-30K dataset.

```mermaid
flowchart LR
    AutoencoderLatents["Autoencoder Latents"] --> TokenDecomposition["Token Decomposition"]
    TokenDecomposition --> DiscreteTokens["Discrete Tokens\n(Major image features)"]
    TokenDecomposition --> ContinuousTokens["Continuous Tokens\n(Residual details)"]
    DiscreteTokens --> ARModel["Autoregressive Model"]
    ContinuousTokens --> DiffusionModule["Residual Diffusion Module"]
```

Sources: README.md

### Autoregressive Model

The autoregressive model generates discrete tokens sequentially, forming the foundation of the image. This model is designed with a scalable-resolution architecture that can efficiently produce high-resolution (1024×1024) images.

The model architecture includes:

- Transformer-based architecture with causal attention
- Specialized positional encoding for 2D token sequences
- Efficient implementation optimized for long sequences

```mermaid
flowchart TD
    TextEmbeddings["Text Embeddings"] --> Transformer["Transformer Layers"]
    Transformer --> TokenPrediction["Token Prediction Head"]
    TokenPrediction --> DiscretePredictions["Discrete Token Predictions"]
    
    subgraph "Transformer Layer Components"
        SelfAttention["Self-Attention\nwith RoPE"]
        FeedForward["Feed-Forward Network"]
        LayerNorm["Layer Normalization"]
    end
```

Sources: README.md

### Residual Diffusion Module

The residual diffusion module is a lightweight component (only 37M parameters) that refines the continuous tokens to capture fine details that the discrete tokens cannot represent. This module is significantly more efficient than full diffusion models while still providing the detail enhancement benefits.

```mermaid
flowchart LR
    ContinuousTokens["Continuous Tokens"] --> DiffusionProcess["Diffusion Process"]
    DiscreteTokens["Discrete Tokens"] --> ConditioningModule["Conditioning Module"]
    ConditioningModule --> DiffusionProcess
    DiffusionProcess --> RefinedContinuous["Refined Continuous Representation"]
```

Sources: README.md

## CUDA Optimizations

HART implements several CUDA-based optimizations to achieve efficient inference on GPUs, particularly for operations that would otherwise become bottlenecks.

### Layer Normalization and Rotary Position Embeddings

Custom CUDA kernels are implemented for critical operations in the transformer architecture:

1. **Layer Normalization**: Optimized implementation that reduces memory transfers and increases throughput
2. **Rotary Position Embeddings (RoPE)**: Fused implementation that efficiently applies positional information to attention computations

```mermaid
flowchart TD
    subgraph "CUDA Kernel Components"
        LayerNorm["LayerNorm Kernel"]
        RoPE["Rotary Position Embedding Kernel"]
        DispatchUtils["Dispatch Utilities"]
        ReductionUtils["Reduction Utilities"]
        TypeConversion["Type Conversion Utilities"]
    end
    
    DispatchUtils --> LayerNorm
    ReductionUtils --> LayerNorm
    TypeConversion --> LayerNorm
    TypeConversion --> RoPE
    
    LayerNorm --> TransformerLayers["Transformer Layers"]
    RoPE --> TransformerLayers
```

Sources: README.md

### CUDA Utilities

The implementation includes several utility components for efficient CUDA operations:

| Utility Component | Purpose |
|-------------------|---------|
| Dispatch Utilities | Specialized templates for dispatching operations with different data types |
| Reduction Utilities | Efficient parallel reduction operations common in deep learning |
| Type Conversion | Utilities for handling different precision formats (FP16, FP32, BF16) |

These optimizations significantly contribute to HART's performance advantages, enabling 4.5-7.7x higher throughput and 6.9-13.4x lower MACs compared to state-of-the-art diffusion models.

Sources: README.md

## Integration with External Models

HART integrates with two external models to provide a complete image generation pipeline:

```mermaid
flowchart LR
    subgraph "External Components"
        Qwen["Qwen2-VL-1.5B-Instruct"]
        ShieldGemma["ShieldGemma-2B"]
    end
    
    subgraph "Internal Components"
        HARTCore["HART Core System"]
    end
    
    UserPrompt["User Prompt"] --> ShieldGemma
    ShieldGemma --> |"Safe prompt"| Qwen
    Qwen --> |"Text embeddings"| HARTCore
    HARTCore --> GeneratedImage["Generated Image"]
```

### Text Encoding (Qwen2-VL)

Text prompts are encoded using the Qwen2-VL-1.5B-Instruct model, which provides rich text embeddings for conditioning the image generation process. This model is loaded separately and integrated with HART at runtime.

Setup command:
```
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

Sources: README.md

### Safety Filtering (ShieldGemma)

For public deployment, HART integrates with Google DeepMind's ShieldGemma-2B model to filter out potentially unsafe prompts. This is an optional but recommended component for responsible AI deployment.

Setup command:
```
git clone https://huggingface.co/google/shieldgemma-2b
```

Sources: README.md

## Generation Process Data Flow

The following diagram illustrates the complete data flow during the image generation process, from text prompt to final image:

```mermaid
sequenceDiagram
    participant User
    participant Safety as SafetyFilter (ShieldGemma)
    participant TextEnc as TextEncoder (Qwen2-VL)
    participant AR as AutoregressiveModel
    participant Diff as ResidualDiffusion
    participant Decoder as ImageDecoder
    
    User->>Safety: Text prompt
    Safety->>TextEnc: Filtered safe prompt
    TextEnc->>AR: Text embeddings
    
    loop Token Generation
        AR->>AR: Generate discrete tokens autoregressively
    end
    
    AR->>Diff: Condition on discrete tokens
    
    loop Diffusion Steps
        Diff->>Diff: Refine continuous tokens
    end
    
    AR->>Decoder: Discrete tokens
    Diff->>Decoder: Continuous tokens
    Decoder->>User: 1024x1024 image
```

The process works through several stages:
1. The user's text prompt is filtered for safety
2. The filtered prompt is encoded into embeddings by Qwen2-VL
3. The autoregressive model generates discrete tokens sequentially
4. The residual diffusion module refines the continuous tokens
5. Both token types are combined and decoded into the final high-resolution image

Sources: README.md

## Performance Characteristics

HART achieves state-of-the-art performance while maintaining high efficiency:

| Metric | HART Performance | Comparison to Diffusion Models |
|--------|------------------|--------------------------------|
| FID on MJHQ-30K | 5.38 (improved from 7.85) | Outperforms SOTA diffusion models |
| CLIP Score | Higher | Outperforms SOTA diffusion models |
| Throughput | - | 4.5-7.7x higher |
| MACs | - | 6.9-13.4x lower |
| Resolution | 1024x1024 | Comparable to high-end diffusion models |

These metrics demonstrate HART's ability to maintain high visual quality while achieving significant computational efficiency improvements.

Sources: README.md

## Workflow Integration

HART provides several interfaces for integration into different workflows:

```mermaid
flowchart TD
    HARTCore["HART Core System"] --> GradioDemo["Gradio Demo\n(app.py)"]
    HARTCore --> CommandLine["Command Line Interface\n(sample.py)"]
    HARTCore --> Benchmark["Latency Benchmarking\n(latency_profile.py)"]
    
    GradioDemo --> WebInterface["Web Interface\n(Interactive Usage)"]
    CommandLine --> BatchProcessing["Batch Processing\n(Multiple Prompts)"]
    Benchmark --> PerformanceMetrics["Performance Metrics\n(Throughput Analysis)"]
```

Each of these interfaces provides different functionality while using the same underlying HART implementation, making the system versatile for different use cases from interactive demos to batch processing.

Sources: README.md

---

