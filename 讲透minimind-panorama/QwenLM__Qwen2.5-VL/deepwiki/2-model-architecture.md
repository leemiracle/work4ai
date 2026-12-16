<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-VL · page 2 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This document provides a high-level overview of the internal architecture for the Qwen2.5-VL and Qwen3-VL series. It details the core components, structural innovations, and the data flow that enables advanced multimodal reasoning, long-context video understanding, and agentic interactions.

## Overview

Qwen2.5-VL and Qwen3-VL utilize a vision-language architecture that integrates a specialized vision encoder with a large language model (LLM) backbone. The system is designed to handle diverse modalities including images, multi-page documents, and hours-long videos through a unified processing pipeline.

```mermaid
graph TD
    subgraph "Input Modalities"
        IMG["Images / Docs"]
        VID["Video Streams"]
        TXT["Text Prompts"]
    end

    subgraph "Vision Processing Pipeline"
        direction TB
        PRE["qwen-vl-utils<br/>(smart_resize / smart_nframes)"]
        VIT["Vision Encoder<br/>(ViT + DeepStack)"]
        PROJ["Vision-to-Language<br/>Projector"]
    end

    subgraph "Language Model Backbone"
        direction TB
        MROPE["Interleaved-MRoPE /<br/>Text-Timestamp Alignment"]
        LLM["Qwen LLM<br/>(Dense or MoE)"]
    end

    IMG --> PRE
    VID --> PRE
    PRE --> VIT
    VIT --> PROJ
    PROJ --> LLM
    TXT --> LLM
    LLM --> OUT["Multimodal Output<br/>(Text, Bbox, Point, Tool Call)"]

    style VIT fill:none,stroke-dasharray: 5 5
    style LLM fill:none,stroke-dasharray: 5 5
```
Sources: [README.md:17-56](), [README.md:137-138]()

## Key Architectural Innovations

The latest generations introduce three primary structural updates to improve visual perception and temporal reasoning:

1.  **DeepStack**: A multi-level feature fusion mechanism within the vision encoder. It captures fine-grained details by fusing features from different layers of the ViT, sharpening the alignment between image patches and text tokens.
2.  **Interleaved-MRoPE**: An advanced Multimodal Rotary Positional Embedding system. It allocates frequencies across time, width, and height dimensions, providing robust positional signals for long-horizon video reasoning.
3.  **Text-Timestamp Alignment**: In Qwen3-VL, the model moves beyond traditional temporal rotary embeddings (T-RoPE) to precise, timestamp-grounded event localization, facilitating second-level indexing in long videos.

For details on the vision components, see [Vision Encoder](#2.1). For details on the language backbone and embeddings, see [Language Model](#2.2).

Sources: [README.md:43-56]()

## Core Components Implementation

The architecture is implemented via the `Qwen2_5_VLForConditionalGeneration` class (and its Qwen3 equivalents), which orchestrates the interaction between the vision tower and the LLM.

```mermaid
classDiagram
    class Qwen2_5_VLForConditionalGeneration {
        +vision_tower: VisionEncoder
        +language_model: Qwen2.5/3-LLM
        +vision_projection: MLP
        +forward(input_ids, pixel_values, grid_thw)
    }

    class VisionEncoder {
        +patch_embed: PatchEmbed
        +blocks: List[Block]
        +deepstack_fusion()
    }

    class LanguageModel {
        +embed_tokens: Embedding
        +layers: List[Qwen2DecoderLayer]
        +mrope: InterleavedMRoPE
    }

    Qwen2_5_VLForConditionalGeneration *-- VisionEncoder
    Qwen2_5_VLForConditionalGeneration *-- LanguageModel
```
Sources: [README.md:137-138](), [README.md:43-56]()

## Vision Encoder

The vision encoder is a Vision Transformer (ViT) optimized for high-resolution and dynamic inputs. It utilizes **Window Attention** to reduce the computational complexity of processing large images and **SwiGLU** activations to match the LLM's architecture. The **DeepStack** mechanism allows the model to "look back" at earlier features, ensuring that small details (like OCR text or small UI elements) are not lost in deeper layers.

For details, see [Vision Encoder](#2.1).

Sources: [README.md:52-53](), [README.md:43-46]()

## Language Model Backbone

The LLM serves as the central reasoning engine. It supports both **Dense** architectures (e.g., 2B, 7B, 72B) and **Mixture-of-Experts (MoE)** architectures (e.g., 30B-A3B, 235B-A22B). The backbone is enhanced with **YaRN** (Yet another RoPE extension) to support context lengths up to 256K tokens natively, and up to 1M tokens for long-video understanding.

For details, see [Language Model](#2.2).

Sources: [README.md:21-22](), [README.md:32-33]()

## Multimodal Rotary Position Encoding (mRoPE)

The `mRoPE` mechanism is critical for the model's spatial and temporal awareness. It decomposes positional IDs into three components: temporal (T), height (H), and width (W). This allows the model to understand the 3D structure of video data (T, H, W) and the 2D structure of images (1, H, W) within the same embedding space.

In Qwen3-VL, this is further refined by **Text-Timestamp Alignment**, which replaces standard temporal indices with absolute time markers for precise video grounding.

For a deep dive into the math and implementation, see [mRoPE and Positional Encoding](#7.3).

Sources: [README.md:50-54]()

## Memory and Precision Requirements

The models are optimized for various deployment targets, from edge devices to cloud clusters, supporting FP32, BF16, and quantized formats (INT8, INT4, FP8).

| Model Size | Precision | Memory (Min) | Deployment Target |
| :--- | :--- | :--- | :--- |
| **3B** | BF16 | ~5.75 GB | Edge / Mobile |
| **7B** | BF16 | ~13.17 GB | Desktop GPU |
| **72B** | BF16 | ~133.11 GB | Cloud / Multi-GPU |
| **235B (MoE)** | FP8 | Variable | Large-scale Clusters |

Sources: [README.md:203-211](), [README.md:65-66]()

---

