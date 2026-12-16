<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/logo.png](images/logo.png)
- [images/minimind-3v.gif](images/minimind-3v.gif)

</details>



## Purpose and Scope

MiniMind-V is a lightweight visual language model (VLM) designed for efficient training and inference with limited computational resources. The system enables language models to understand and process images alongside text, while maintaining minimal computational requirements. MiniMind-V stands out from other VLMs by focusing on extreme efficiency — the project aims to train a multimodal model from scratch with a cost of approximately 3 RMB and 2 hours of work [README.md:35-37](). The smallest version, `minimind-3v`, is only 65M parameters, which is about 1/2600 the size of GPT-3 [README.md:37-37]().

This document provides a technical overview of the MiniMind-V architecture, components, training pipeline, and usage patterns.

Sources: [README.md:35-43](), [README_en.md:35-46]()

## System Architecture

MiniMind-V builds upon the MiniMind language model, extending it with visual understanding capabilities through a visual encoder and a projection layer. The system follows a standard VLM architecture pattern but is optimized for minimal size.

### Natural Language Space to Code Entity Space

The following diagram bridges the high-level architecture concepts to the specific implementation entities found in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Concepts)"
        UI["User Input (Image + Text)"]
        IM["Image Processing"]
        AL["Feature Alignment"]
        GEN["Text Generation"]
    end

    subgraph "Code Entity Space (Implementation)"
        VI["siglip2-base-p32-256-ve"]
        LLM_M["MiniMindLM (LLM)"]
        VLM_M["MiniMindVLM (VLM)"]
        PROJ["vision_proj (MLP)"]
        SFT_S["train_sft_vlm.py"]
    end

    UI --> VLM_M
    IM --> VI
    AL --> PROJ
    GEN --> LLM_M
    SFT_S --> VLM_M
    
    VLM_M -- "wraps" --> LLM_M
    VLM_M -- "contains" --> PROJ
    VLM_M -- "uses" --> VI
```

The architecture consists of three main components:
1.  **Visual Encoder**: Processes images and extracts visual features. Recent versions use `SiglipVisionModel` [README.md:80-80]().
2.  **Projection Layer**: Aligns visual features with the LLM's text embedding space using an MLP [README.md:93-95]().
3.  **MiniMind LLM**: Processes combined text and visual information. It supports both dense and Mixture of Experts (MoE) architectures [README.md:90-93]().

Sources: [README.md:78-83](), [README.md:90-97](), [README_en.md:80-85](), [README_en.md:92-98]()

## Core Components

### Visual Encoder (SigLIP2)
Starting with version 3v, MiniMind-V switched from CLIP to `SigLIP2` (specifically `siglip2-base-p32-256-ve`) [README.md:92-92]().
- **Input**: Fixed 256×256 resolution [README.md:80-80]().
- **Output**: Native P32 patch size results in 64 tokens (8x8 grid), which eliminates the need for complex downsampling [README.md:79-81]().

Sources: [README.md:78-82](), [README.md:92-92]()

### Projection Layer
The projector maps the high-dimensional visual features to the hidden dimension of the LLM.
- **Implementation**: Uses an MLP Projection [README.md:95-95]().
- **Refinement**: Recent updates added `LayerNorm` to the projector to stabilize training [README.md:79-79]().
- **Token Handling**: Visual tokens are integrated into the text stream via the `<|image_pad|>` placeholder [README.md:94-94]().

Sources: [README.md:79-79](), [README.md:92-95]()

### MiniMind LLM
The underlying language model is a Transformer-based architecture.
- **Variants**: Supports a unified 768 hidden dimension with 8 layers [README.md:93-93]().
- **MoE**: The `minimind-3v-moe` variant uses a Mixture of Experts structure (200M total parameters, 65M active) [README.md:66-66]().
- **Format**: Unified to the `Transformers` format for easier integration [README.md:95-95]().

Sources: [README.md:64-71](), [README.md:90-95]()

## Data Flow and Token Processing

The data flow during inference illustrates how images and text are combined into a single sequence for the LLM.

```mermaid
flowchart LR
    subgraph "Input Processing"
        IMG["Raw Image"] --> VE["SiglipVisionModel"]
        TXT["Text + <|image_pad|>"] --> TOK["Tokenizer"]
    end
    
    VE --> |"64 Visual Tokens"| PROJ["vision_proj (MLP)"]
    TOK --> |"Text Embeddings"| JOIN["Token Replacement"]
    PROJ --> JOIN
    
    JOIN --> LLM["MiniMind LLM"]
    LLM --> OUT["Generated Text"]

    classDef code font-family:monospace;
    class VE,PROJ,LLM,JOIN code;
```

1.  **Image Encoding**: The image is passed through the vision encoder to produce 64 tokens.
2.  **Projection**: These tokens are projected to the LLM's dimension (e.g., 768).
3.  **Token Insertion**: The software identifies the `<|image_pad|>` placeholder in the text sequence and replaces it with the 64 projected visual tokens [README.md:94-94]().
4.  **Inference**: The LLM processes the unified sequence to generate a response.

Sources: [README.md:79-81](), [README.md:92-95]()

## Training Pipeline

MiniMind-V utilizes a streamlined training process, often simplified into a single-stage SFT for the latest versions.

### Training Stages
- **Pretraining (Alignment)**: Focuses on image-text alignment using datasets like ALLaVA-4V (1.27M samples) [README.md:81-83](). This stage typically trains the `vision_proj` and potentially the first/last layers of the LLM [README.md:82-82]().
- **Supervised Fine-Tuning (SFT)**: Focuses on instruction following and conversation using 2.9M samples [README.md:81-81]().
- **Freeze Strategy**: By default, `freeze_llm=1` is used, which unfreezes only the first and last layers of the LLM while keeping the middle layers frozen to preserve existing language capabilities [README.md:82-82]().

### Dataset Format
The project has moved from loose image files to the `Parquet` format for integrated storage of text and images, which improves loading speeds and reduces storage overhead [README.md:235-240]().

Sources: [README.md:78-83](), [README.md:230-246](), [README.md:250-261]()

## Key Features and Applications

- **Lightweight**: Models as small as 26M or 65M parameters [README.md:67-69]().
- **Efficient Training**: Can be trained on a single NVIDIA 3090 in approximately 2 hours for one epoch of SFT [README.md:43-43]().
- **Multi-GPU Support**: Training scripts support Distributed Data Parallel (DDP) and `bfloat16` mixed precision [README.md:96-96]().
- **Web Interface**: Includes a Gradio-based WebUI that supports dynamic model scanning and switching [README.md:94-94]().

Sources: [README.md:35-43](), [README.md:64-72](), [README.md:96-98]()

---

