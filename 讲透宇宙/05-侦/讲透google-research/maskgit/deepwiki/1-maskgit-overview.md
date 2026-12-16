<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maskgit · page 1 MaskGIT Overview · fetched 2026-11-24 -->

# MaskGIT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imgs/class-conditional-teaser-small.png](imgs/class-conditional-teaser-small.png)
- [imgs/teaser.png](imgs/teaser.png)

</details>



## Purpose and Scope

This document provides an introduction to MaskGIT (Masked Generative Image Transformer), a novel image synthesis system that uses masked modeling techniques with transformers for high-quality image generation and editing. This overview explains the core concepts, system architecture, and capabilities of MaskGIT. For detailed information about installation, see [Installation & Setup](#1.1), and for a quick introduction to using the system, see [Quick Start Guide](#1.2).

Sources: [README.md:11-12]()

## What is MaskGIT?

MaskGIT is a bidirectional transformer-based image synthesis model that generates images using an innovative non-autoregressive approach. Unlike traditional autoregressive models that generate image tokens sequentially, MaskGIT generates all tokens simultaneously and then refines them iteratively. This parallel generation approach allows for significantly faster inference while maintaining high image quality.

MaskGIT can perform both class-conditional image generation and region-based image editing. The system has been trained on ImageNet and achieves competitive FID scores for image generation at 256×256 resolution (6.06) and 512×512 resolution (7.32).

```mermaid
flowchart TD
    subgraph "MaskGIT Core Concepts"
        A["Bidirectional Transformer"] --> B["Masked Token Modeling"]
        B --> C["Parallel Token Generation"]
        C --> D["Iterative Refinement"]
        
        E["VQGAN Tokenization"] --> F["Discrete Image Tokens"]
        F --> G["Transformer Processing"]
        G --> H["Image Reconstruction"]
        
        I["Class Conditioning"] --> J["Conditional Generation"]
        K["Region Masking"] --> L["Regional Editing"]
    end
```

Sources: [README.md:11-12](), [README.md:16-24]()

## System Architecture

MaskGIT consists of two main components: a VQGAN Tokenizer and a MaskGIT Transformer. The Tokenizer converts images to and from discrete tokens, while the Transformer predicts masked tokens during training and generation.

```mermaid
graph TD
    subgraph "MaskGIT System Architecture"
        A["MaskGIT System"] --> B["VQGAN Tokenizer"]
        A --> C["MaskGIT Transformer"]
        A --> D["Parallel Decoding Module"]
        
        B --> B1["VQVAE Encoder"]
        B --> B2["Vector Quantizer"]
        B --> B3["VQVAE Decoder"]
        
        C --> C1["Bidirectional Self-Attention"]
        C --> C2["Token Embeddings"]
        C --> C3["Feed-Forward Networks"]
        
        D --> D1["Mask Scheduling"]
        D --> D2["Confidence Scoring"]
        D --> D3["Iterative Refinement"]
    end
```

### VQGAN Tokenizer

The VQGAN Tokenizer discretizes images into tokens that can be processed by the transformer. It contains:
- An encoder that downsamples the image into a feature map
- A vector quantizer that maps features to discrete tokens from a learned codebook
- A decoder that reconstructs the image from the tokenized representation

The tokenizer achieves low reconstruction FIDs of 2.28 for 256×256 images and 1.97 for 512×512 images.

For more details, see [VQGAN Tokenizer](#2.1).

### MaskGIT Transformer

The transformer model processes the discrete tokens and is trained using a masked modeling objective:
- During training, random tokens in the image are masked
- The model learns to predict the original tokens using bidirectional attention
- The model is conditioned on class labels for class-conditional generation

For more details, see [MaskGIT Transformer](#2.2).

### Parallel Decoding Process

The parallel decoding algorithm is a key innovation in MaskGIT:

```mermaid
flowchart TD
    A["Initialize with all masked tokens"] --> B["Predict all tokens simultaneously"]
    B --> C["Calculate confidence scores"]
    C --> D["Keep high-confidence tokens"]
    D --> E["Mask low-confidence tokens"]
    E --> F["Predict masked tokens again"]
    F --> |"Repeat for T iterations"| C
    
    G["Mask schedule controls \n masking ratio per iteration"] --> E
```

For each iteration:
1. The transformer predicts all currently masked tokens
2. Tokens are ranked by confidence (probability)
3. High-confidence tokens are kept, low-confidence tokens are re-masked
4. The ratio of masked tokens decreases over time according to a schedule (typically cosine)

This approach allows for fast generation while maintaining coherence across the image. For more details, see [Parallel Decoding](#2.3).

Sources: [README.md:16-24]()

## Core Capabilities

### Class-Conditional Image Generation

MaskGIT can generate diverse, high-quality images conditioned on class labels from ImageNet.

```mermaid
flowchart LR
    A["Class Label"] --> B["Create Input Tokens"]
    B --> C["Initialize All-Mask Tokens"]
    C --> D["Parallel Decoding Process"]
    D --> E["Final Token Sequence"]
    E --> F["VQGAN Decoder"]
    F --> G["Generated Image"]
```

The generation process:
1. The class label is embedded and provided as conditioning
2. All image tokens start as mask tokens
3. The parallel decoding algorithm progressively fills in tokens
4. The final token sequence is converted back to an image using the VQGAN decoder

For detailed usage and examples, see [Class-Conditional Image Generation](#3).

Sources: [README.md:16-24](), [README.md:25-27]()

### Region-Based Image Editing

MaskGIT can edit specific regions of an image while maintaining coherence with the unedited portions.

```mermaid
flowchart LR
    A["Input Image"] --> B["VQGAN Encoder + Quantizer"]
    B --> C["Image Tokens"]
    
    D["Region Mask"] --> E["Mask Selected Tokens"]
    C --> E
    
    F["Target Class"] --> G["Class Conditioning"]
    
    E --> H["Parallel Decoding of Masked Region"]
    G --> H
    
    H --> I["Updated Tokens"]
    I --> J["VQGAN Decoder"]
    J --> K["Edited Image"]
```

The editing process:
1. The input image is encoded into tokens
2. Tokens corresponding to the region to be edited are masked
3. The transformer generates new tokens for the masked region, conditioned on the target class
4. The updated tokens are decoded back into an image

For detailed usage and examples, see [Image Editing](#4).

Sources: [README.md:25-27]()

## Implementation Details

MaskGIT is implemented in JAX, a high-performance numerical computing library. The codebase provides:

- Pre-trained tokenizer models for 256×256 and 512×512 resolutions
- Pre-trained MaskGIT transformer models for class-conditional generation
- A demo Colab notebook for trying out generation and editing capabilities
- (Future) Training code for customizing models

The system uses a configuration-based approach for defining model architectures and training parameters. For more information on implementation specifics, see the following pages:
- [System Architecture](#2)
- [Configuration System](#5)
- [Implementation Details](#6)

Sources: [README.md:14-27]()

## Research Background

MaskGIT was introduced in the CVPR 2022 paper "MaskGIT: Masked Generative Image Transformer" by Huiwen Chang, Han Zhang, Lu Jiang, Ce Liu, and William T. Freeman. The paper demonstrates state-of-the-art results for non-autoregressive image generation.

Sources: [README.md:2-7](), [README.md:34-43]()

---

