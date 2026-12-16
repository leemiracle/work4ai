<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page Residual Diffusion Module · fetched 2026-11-22 -->

# Residual Diffusion Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the Residual Diffusion Module, a key component in HART's hybrid architecture for visual generation. The module is responsible for refining continuous tokens, complementing the discrete token processing handled by the Autoregressive Model (detailed in [Autoregressive Model](#3.1.2)).

## Overview

The Residual Diffusion Module is a lightweight diffusion-based neural network that processes and refines the continuous token components from the Hybrid Tokenizer. Unlike traditional diffusion models that handle the entire image generation process, this module focuses exclusively on modeling residual information that cannot be effectively captured by discrete tokens.

At just 37M parameters, this module is significantly smaller than full diffusion models while still providing critical refinement capabilities that improve the overall image quality of HART's outputs.

```mermaid
graph TD
    subgraph "Hybrid Approach in HART"
        direction LR
        
        Input["Text Embedding"] --> HT["Hybrid Tokenizer"]
        
        HT --> |"Discrete Tokens"| ARM["Discrete Autoregressive Model"]
        HT --> |"Continuous Tokens"| RDM["Residual Diffusion Module"]
        
        ARM --> |"Discrete Token Predictions"| ID["Image Decoder"]
        RDM --> |"Refined Continuous Values"| ID
        
        ID --> Output["Generated Image"]
    end
```

Sources: README.md

## Architecture and Integration

The Residual Diffusion Module works in parallel with the Autoregressive Model and forms a critical part of HART's hybrid approach. This module enables HART to overcome a fundamental limitation of pure autoregressive models: the poor reconstruction quality when using only discrete tokenization.

```mermaid
graph TD
    subgraph "Residual Diffusion Module Flow"
        direction TB
        
        CT["Continuous Tokens\nfrom Hybrid Tokenizer"] --> Diffusion["Diffusion Process"]
        Diffusion --> RCV["Refined Continuous Values"]
        RCV --> IC["Image Construction\n(with Image Decoder)"]
        
        subgraph "Diffusion Process Details"
            direction LR
            Noise["Initial Noise"] --> |"Denoising Steps"| RefVal["Refined Values"]
            TextCond["Text Conditioning"] --> RefVal
        end
    end
```

Sources: README.md

## Technical Specifications

The Residual Diffusion Module is designed to be highly efficient while still providing significant improvements to image quality:

| Characteristic | Specification |
|----------------|---------------|
| Parameter Count | 37 million |
| Primary Function | Refining continuous token components |
| Integration | Parallel processing with Autoregressive Model |
| Input | Continuous tokens from Hybrid Tokenizer |
| Output | Refined continuous values for Image Decoder |
| Architecture Type | Lightweight diffusion model |

The module's small size (37M parameters) is particularly notable when compared to conventional diffusion models which typically have hundreds of millions of parameters. This efficiency contributes significantly to HART's overall speed advantages over pure diffusion approaches.

Sources: README.md

## Performance Contribution

The Residual Diffusion Module plays a crucial role in achieving HART's impressive image quality while maintaining high computational efficiency:

1. **Reconstruction Quality**: Improves reconstruction FID from 2.11 (with discrete-only VAR tokenizer) to 0.30 on MJHQ-30K dataset
2. **Generation Quality**: Contributes to a 31% generation FID improvement (from 7.85 to 5.38)
3. **Computational Efficiency**: Part of HART's overall efficiency advantage with 4.5-7.7x higher throughput and 6.9-13.4x lower MACs compared to state-of-the-art diffusion models

The module demonstrates that modeling residual continuous information, even with a small network, provides substantial improvements to the overall image fidelity while maintaining the speed benefits of the autoregressive approach.

```mermaid
graph LR
    subgraph "Quality Contribution of Residual Diffusion Module"
        direction TB
        
        D["Discrete-only\nApproach"] --> |"FID: 7.85"| Quality1["Lower Quality\nGeneration"]
        
        H["Hybrid Approach\n(with Residual Diffusion)"] --> |"FID: 5.38\n(31% improvement)"| Quality2["Higher Quality\nGeneration"]
        
        R["Reconstruction\nQuality"] --> |"Without RDM:\nFID 2.11"| RQ1["Poor Reconstruction"]
        R --> |"With RDM:\nFID 0.30"| RQ2["Excellent Reconstruction"]
    end
```

Sources: README.md

## Implementation Details

The Residual Diffusion Module uses a specialized architecture that's significantly more lightweight than traditional diffusion models. While maintaining the iterative denoising concept from conventional diffusion models, it focuses exclusively on refining the continuous token components that represent fine details and texture information that discrete tokens cannot effectively capture.

```mermaid
graph TD
    subgraph "Residual Diffusion Module in HART Pipeline"
        direction LR
        
        TE["Text Encoder"] --> |"Text Embeddings"| HT["Hybrid Tokenizer"]
        
        HT --> |"Discrete Tokens"| ARM["Discrete AR Model\n(Main structure)"]
        HT --> |"Continuous Tokens"| RDM["Residual Diffusion Module\n(37M params)"]
        
        ARM --> |"Primary Image Structure"| DEC["Decoder"]
        RDM --> |"Fine Details & Texture"| DEC
        
        DEC --> IMG["1024x1024 Output Image"]
    end
```

Sources: README.md

## Key Benefits

The Residual Diffusion Module exemplifies HART's hybrid approach to achieving the best of both worlds:

1. **Quality**: Achieves diffusion-like image quality with the help of continuous token refinement
2. **Speed**: Maintains the throughput advantages of autoregressive models by limiting diffusion to just the residual components
3. **Efficiency**: Uses far fewer parameters (37M) than typical diffusion models
4. **Reconstruction**: Dramatically improves reconstruction quality (FID from 2.11 to 0.30)

This module is a key innovation that enables HART to achieve state-of-the-art results in visual generation while maintaining significant efficiency advantages.

Sources: README.md

## Summary

The Residual Diffusion Module in HART represents an elegant solution to the limitations of pure autoregressive image generation models. By focusing a small diffusion model exclusively on refining continuous token components (representing details that discrete tokens struggle to capture), HART achieves excellent image quality while maintaining the computational efficiency advantages of autoregressive approaches.

The module's design demonstrates that the hybrid approach can successfully combine the strengths of both autoregressive models (efficiency and throughput) and diffusion models (image quality and fidelity) while minimizing their respective weaknesses.

---

