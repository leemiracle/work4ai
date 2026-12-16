<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/parti · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/parti_overview.jpeg](images/parti_overview.jpeg)

</details>



## Purpose and Scope

This document provides an overview of Parti (Pathways Autoregressive Text-to-Image), a text-to-image generation model developed by Google Research. It introduces the core concepts, architecture, and capabilities of Parti. For detailed information about the model architecture, see [Model Architecture](#1.1). For specifics about how Parti scales to 20B parameters, see [Scaling Methodology](#1.2).

Sources: [README.md:5-16]()

## What is Parti?

Parti is an autoregressive text-to-image generation model that achieves high-fidelity photorealistic image generation and supports content-rich synthesis involving complex compositions and world knowledge. Unlike diffusion-based approaches (such as Google's Imagen), Parti treats text-to-image generation as a sequence-to-sequence modeling problem, similar to machine translation, but with image tokens as the target output instead of text tokens.

Parti leverages the ViT-VQGAN image tokenizer to encode images as sequences of discrete tokens and then reconstructs these token sequences back into high-quality, visually diverse images.

```mermaid
graph TD
    subgraph "Parti System"
        TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> AutoregressiveDecoder["Autoregressive Decoder<br>(up to 20B parameters)"]
        AutoregressiveDecoder --> ImageTokens["Image Tokens"]
        ImageTokens --> ViTVQGAN["ViT-VQGAN Tokenizer"]
        ViTVQGAN --> GeneratedImage["Generated Image"]
    end
```

**Diagram: Core Parti System Components**

Sources: [README.md:17-27]()

## Key Achievements

Parti has demonstrated several significant capabilities:

- Consistent quality improvements through scaling the encoder-decoder architecture up to 20 billion parameters
- State-of-the-art zero-shot FID score of 7.23 and finetuned FID score of 3.22 on MS-COCO
- Effectiveness across a wide variety of categories and difficulty aspects, as measured on Localized Narratives and PartiPrompts (P2)

| Model Size | Capabilities |
|------------|--------------|
| 350M       | Basic image generation |
| 750M       | Improved fidelity |
| 3B         | Better compositions |
| 20B        | High fidelity and complex scenes with world knowledge |

Sources: [README.md:29-38]()

## System Architecture

Parti's architecture follows a sequence-to-sequence paradigm, with distinct stages for processing text prompts and generating images.

```mermaid
sequenceDiagram
    participant User
    participant TextEncoder as "Text Encoder"
    participant Decoder as "Autoregressive Decoder"
    participant Tokenizer as "ViT-VQGAN Tokenizer"
    
    User->>TextEncoder: Input text prompt
    Note over TextEncoder: Encodes text into representation
    TextEncoder->>Decoder: Text representation
    loop Token generation
        Decoder->>Decoder: Generate next image token autoregressively
    end
    Decoder->>Tokenizer: Sequence of image tokens
    Tokenizer->>User: Reconstructed high-quality image
```

**Diagram: Text-to-Image Generation Pipeline**

Sources: [README.md:17-27]()

## Relationship to Code Structure

The following diagram illustrates how the conceptual components of Parti relate to the codebase structure:

```mermaid
graph TD
    subgraph "Natural Language Space"
        TextPrompt["Text Prompt"]
        GeneratedImage["Generated Image"]
    end
    
    subgraph "Code Entity Space"
        TextEncoder["Text Encoder Module"]
        AutoregressiveModel["Autoregressive Model"]
        VQGANTokenizer["ViT-VQGAN Tokenizer"]
        
        TextPrompt --> TextEncoder
        TextEncoder --> AutoregressiveModel
        AutoregressiveModel --> VQGANTokenizer
        VQGANTokenizer --> GeneratedImage
    end
    
    subgraph "Evaluation Components"
        FIDMetric["FID Score Calculation"]
        P2Benchmark["PartiPrompts (P2) Benchmark"]
        
        GeneratedImage --> FIDMetric
        GeneratedImage --> P2Benchmark
    end
```

**Diagram: System Components and Code Entities**

Sources: [README.md:39-58]()

## PartiPrompts Benchmark

As part of this work, the authors released PartiPrompts (P2), a comprehensive benchmark consisting of over 1600 prompts in English. This benchmark enables measuring model capabilities across various categories and challenge aspects.

PartiPrompts includes both simple prompts to gauge progress from scaling and complex prompts that test advanced capabilities. For example, the benchmark includes detailed descriptions like a 67-word description of Vincent van Gogh's *The Starry Night*.

For more details on the PartiPrompts benchmark, see [PartiPrompts (P2) Benchmark](#2.1).

```mermaid
graph TD
    subgraph "PartiPrompts Structure"
        P2["PartiPrompts (P2)<br>1600+ prompts"] 
        P2 --> Categories["12 Categories"]
        P2 --> Challenges["11 Challenge Types"]
        
        Categories --> C1["Abstract"]
        Categories --> C2["Animals"]
        Categories --> C3["Arts"]
        Categories --> C4["Vehicles"]
        Categories --> More1["..."]
        
        Challenges --> CH1["Basic"]
        Challenges --> CH2["Complex"]
        Challenges --> CH3["Imagination"]
        Challenges --> More2["..."]
    end
```

**Diagram: PartiPrompts Benchmark Structure**

Sources: [README.md:41-57]()

## Evaluation Methodology

Parti is evaluated using both quantitative metrics and qualitative assessment:

1. **Quantitative**: FID scores on MS-COCO (zero-shot: 7.23, finetuned: 3.22)
2. **Qualitative**: Performance across different categories and challenge aspects in PartiPrompts

The evaluation framework helps demonstrate how model scaling affects performance across different dimensions of image generation capability.

For more detailed information on the evaluation methodology, see [Evaluation Framework](#2).

Sources: [README.md:29-38]()

## Repository Contents

This repository provides information about the Parti model, focusing primarily on the model architecture and evaluation framework. While it may not contain full implementation code for running the model, it includes the PartiPrompts benchmark and related documentation.

For information about the data cards included in the repository, see [Data Cards](#3).

Sources: [README.md:1-101]()

---

