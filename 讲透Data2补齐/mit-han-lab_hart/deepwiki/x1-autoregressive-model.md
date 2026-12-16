<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page Autoregressive Model · fetched 2026-11-22 -->

# Autoregressive Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the discrete autoregressive (AR) model component of the HART system, which is responsible for generating discrete tokens that represent the "big picture" aspects of the image. The AR model is a key component of HART's hybrid approach, working alongside the residual diffusion module to enable high-quality image generation. For information about the hybrid tokenizer that feeds into this model, see [Hybrid Tokenizer](#3.1.1). For details about the residual diffusion module that complements this model, see [Residual Diffusion Module](#3.1.3).

## Position in HART Architecture

```mermaid
graph TD
    subgraph "HART System"
        TextEncoder["Text Encoder\n(Qwen2-VL-1.5B)"] --> |"Text Embedding"| AR["Autoregressive Model"]
        
        subgraph "Hybrid Tokenizer"
            HT["Tokenizer"] --> |"Discrete Tokens"| AR
            HT --> |"Continuous Tokens"| RD["Residual Diffusion\nModule"]
        end
        
        AR --> |"Discrete Token\nPredictions"| ID["Image Decoder"]
        RD --> |"Refined Continuous\nValues"| ID
        
        ID --> |"Generated Image"| Output["1024x1024 Image"]
    end

    style AR fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: README.md

## Autoregressive Model Design

The autoregressive model in HART is designed to generate discrete tokens that capture the main structural elements of the image. It follows a sequential generation approach, predicting each token based on previously generated tokens.

```mermaid
graph TD
    subgraph "Autoregressive Model Architecture"
        Input["Text Embedding + Previous Tokens"] --> |"Input"| Transformer["Transformer Architecture"]
        Transformer --> Prediction["Token Prediction"]
        Prediction --> |"Next Token"| Output["Generated Discrete Tokens"]
        Output --> |"Feedback Loop\n(For Next Position)"| Input
    end

    subgraph "Key Components"
        Transformer --- Attention["Multi-head\nAttention Layers"]
        Transformer --- FFN["Feed-Forward\nNetworks"]
        Transformer --- RoPE["Rotary Position\nEmbedding"]
        Transformer --- LN["Layer Normalization"]
    end
```

Sources: README.md

## Scalable Resolution Design

A distinctive feature of HART's autoregressive model is its scalable-resolution design, which allows it to efficiently generate high-resolution (1024x1024) images while managing computational complexity.

### Token Grid Representation

The autoregressive model operates on a grid of tokens, where each token represents a portion of the image. The model generates these tokens in a predefined sequence.

```mermaid
graph TD
    subgraph "Token Generation Process"
        TextEmb["Text Embedding"] --> TokenGeneration["Token Generation Process"]
        TokenGeneration --> |"Sequential Generation"| TokenGrid["Token Grid (Image Representation)"]
        
        subgraph "Grid Structure"
            T1["Token 1"] --> T2["Token 2"]
            T2 --> T3["Token 3"]
            T3 --> T4["..."]
            T4 --> TN["Token N"]
        end
    end
```

Sources: README.md

## Integration with Other Components

The autoregressive model integrates closely with other HART components to enable efficient image generation:

| Component | Interface with AR Model | Purpose |
|-----------|-------------------------|---------|
| Hybrid Tokenizer | Provides discrete tokens | Splits autoencoder latents into discrete and continuous representations |
| Text Encoder (Qwen2-VL) | Provides text embeddings | Processes text prompts into embeddings that guide image generation |
| Image Decoder | Receives discrete token predictions | Combines discrete and continuous information to generate the final image |
| CUDA Kernels | Optimization for operations | Accelerates key operations like layer normalization and position embeddings |

Sources: README.md

## Technical Implementation Details

### Generation Process

The autoregressive model generates discrete tokens in a sequential manner, following these steps:

```mermaid
sequenceDiagram
    participant Text as "Text Encoder"
    participant AR as "Autoregressive Model"
    participant Decoder as "Image Decoder"
    
    Text->>AR: Text embedding
    Note over AR: Initialize with start token
    
    loop For each position in token grid
        AR->>AR: Generate probability distribution over vocabulary
        AR->>AR: Sample next token
        Note over AR: Update context with new token
    end
    
    AR->>Decoder: Complete set of discrete tokens
```

Sources: README.md

### Performance Characteristics

The autoregressive model is designed for computational efficiency, which is crucial for HART's overall performance advantages compared to diffusion models:

- Enables direct generation of 1024x1024 images
- Contributes to HART's 4.5-7.7x higher throughput compared to diffusion models
- Helps achieve 6.9-13.4x lower MACs (Multiply-Accumulate Operations)
- Works with optimized CUDA operations for layer normalization and rotary position embeddings

Sources: README.md

## Architectural Innovations

The autoregressive model in HART represents an advancement over previous approaches by addressing key limitations:

1. **Image Quality**: By working with the hybrid tokenizer approach, it overcomes the poor reconstruction quality typical of pure discrete tokenizers
2. **Resolution Scalability**: The scalable design allows generation of 1024x1024 images without prohibitive computational costs
3. **Efficiency**: The model architecture enables fast inference while maintaining high image quality

Sources: README.md

## Conclusion

The autoregressive model is a fundamental component of HART's hybrid approach to image generation. By focusing on generating discrete tokens that capture the big picture aspects of the image, it provides the structural foundation that is later refined by the residual diffusion module. This hybrid approach enables HART to achieve high-quality image generation with significantly better computational efficiency than pure diffusion models.

---

