# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/VLM-structure-moe.jpg](images/VLM-structure-moe.jpg)
- [images/VLM-structure.jpg](images/VLM-structure.jpg)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_vlm.py](model/model_vlm.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page provides a high-level overview of the MiniMind-V architecture, explaining the core components and their relationships. MiniMind-V is a lightweight visual language model (VLM) designed for efficient training and inference with limited computational resources.

## High-Level Architecture Overview

MiniMind-V combines a language model with visual processing capabilities to enable image understanding and multimodal reasoning. It follows a "vision-encoder + projection + LLM" paradigm.

```mermaid
flowchart TD
    subgraph "MiniMind-V Architecture"
        VE["Visual Encoder: SiglipVisionModel\n(Frozen)"] -- "Hidden States" --> Proj["Projection Layer: MMVisionProjector\n(Trainable)"]
        Proj -- "Projected Visual Tokens" --> LLM["MiniMind LLM: MiniMindVLM\n(Causal LM)"]
    end
    
    User([User Input]) --> |"Text + Image"| MiniMind-V
    MiniMind-V --> |"Generated Response"| Output([Text Output])
```

The system integrates three primary components defined in the codebase:
1.  **MiniMind LLM**: A transformer-based language model (class `MiniMindVLM` inheriting from `MiniMindForCausalLM`) that handles text processing and multimodal fusion [model/model_vlm.py:36-43]().
2.  **Visual Encoder**: A `SiglipVisionModel` (defaulting to SigLIP2) that processes images into visual features [model/model_vlm.py:7-13](), [model/model_vlm.py:42-59]().
3.  **Projection Layer**: The `MMVisionProjector`, an MLP that aligns visual features with the text embedding space [model/model_vlm.py:23-33]().

Sources: [model/model_vlm.py:23-59](), [model/model_vlm.py:112-128]()

## Component Architecture Details

The architecture transforms visual inputs into tokens that the LLM treats as part of its sequence.

### Core Components
The system's logic is encapsulated in the `MiniMindVLM` class, which manages the lifecycle of both the vision and language components.

*   **MiniMind LLM**: Based on `MiniMindConfig`, it uses a standard transformer structure with `Attention` blocks, `RMSNorm`, and `Rotary Positional Embeddings` [model/model_minimind.py:10-108]().
*   **Visual Encoder**: Initialized via `get_vision_model`, it uses `SiglipImageProcessor` for preprocessing and `SiglipVisionModel` for feature extraction. It is explicitly frozen during initialization (`param.requires_grad = False`) [model/model_vlm.py:46-59]().
*   **Projection Layer**: The `MMVisionProjector` consists of a `LayerNorm` followed by a two-layer MLP with `GELU` activation [model/model_vlm.py:26-31]().

For details, see [Core Components](#2.1).

Sources: [model/model_vlm.py:23-33](), [model/model_vlm.py:46-59](), [model/model_minimind.py:91-108]()

### Model Configuration
Configuration is handled by `VLMConfig`, which extends the base `MiniMindConfig`. Key multimodal parameters include `image_token_len` (default 64) and `image_hidden_size` (default 768) [model/model_vlm.py:13-21](). The underlying LLM supports optional Mixture of Experts (MoE) via `MOEFeedForward` [model/model_minimind.py:261-303]().

For details, see [Model Configuration](#2.2).

Sources: [model/model_vlm.py:13-21](), [model/model_minimind.py:10-45]()

## Data Flow & Token Processing

During inference, the model bridges "Natural Language Space" and "Code Entity Space" by mapping images to specific token markers.

```mermaid
flowchart TB
    subgraph "Image Processing"
        RawImg["PIL Image"] --> Proc["SiglipImageProcessor"]
        Proc --> |"pixel_values"| SigLIP["SiglipVisionModel"]
        SigLIP --> |"last_hidden_state"| Proj["MMVisionProjector"]
    end

    subgraph "Token Integration"
        Text["Text Input"] --> Tok["Tokenizer"]
        Tok --> |"input_ids"| MarkerDetect{"count_vision_proj"}
        Proj --> |"vision_tensors"| MarkerDetect
        MarkerDetect --> |"Replaced Tokens"| LLM["MiniMindVLM.forward"]
    end
```

### Inference Sequence
1.  **Image Encoding**: `image2tensor` converts images for the `SiglipVisionModel` [model/model_vlm.py:61-65]().
2.  **Projection**: `get_image_embeddings` extracts visual features which are then passed through `self.vision_proj` [model/model_vlm.py:67-73](), [model/model_vlm.py:119-121]().
3.  **Token Replacement**: The `count_vision_proj` function identifies `image_ids` (default ID 12, `<|image_pad|>`) in the `input_ids` and replaces those embeddings with the projected visual tensors [model/model_vlm.py:75-96]().
4.  **Generation**: The combined `hidden_states` are passed through the transformer layers [model/model_vlm.py:139-147]().

For details, see [Data Flow & Token Processing](#2.3).

Sources: [model/model_vlm.py:75-96](), [model/model_vlm.py:112-128](), [model/tokenizer_config.json:102-109]()

## Model Variants

MiniMind-V supports standard and "Small" variants, primarily distinguished by the `hidden_size` and `num_hidden_layers` in the `MiniMindConfig` [model/model_minimind.py:12-16](). It also supports Mixture of Experts (MoE) configurations to balance parameter count and computational efficiency [model/model_minimind.py:40-45]().

Sources: [model/model_minimind.py:10-45](), [model/model_vlm.py:151-152]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_init.md](model/model_init.md)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_vlm.py](model/model_vlm.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



MiniMind-V is a lightweight multimodal model that integrates visual perception into a small language model (SLM) framework. The architecture consists of three primary pillars: the **MiniMind LLM** (acting as the brain), the **SigLIP2 Visual Encoder** (acting as the eyes), and a **Projection Layer** (the bridge between vision and language).

## System Components Overview

MiniMind-V uses a modular design where image features are projected into the same hidden dimension as text embeddings, allowing the LLM to process them as a continuous sequence of tokens.

```mermaid
graph TD
    subgraph "MiniMind-V (MiniMindVLM)"
        VE["Visual Encoder<br/>(SiglipVisionModel)"] -- "last_hidden_state" --> PL["Projection Layer<br/>(MMVisionProjector)"]
        PL -- "Projected Visual Tokens" --> CVP["Token Replacement<br/>(count_vision_proj)"]
        
        TI["Text Input<br/>(with <|image_pad|>)"] -- "Embedding" --> ET["Embed Tokens<br/>(embed_tokens)"]
        ET --> CVP
        
        CVP -- "Multimodal Hidden States" --> LLM["MiniMind LLM<br/>(MiniMindForCausalLM)"]
        LLM --> Out["Text Response"]
    end

    subgraph "Data Flow Classes"
        VE_C["transformers.SiglipVisionModel"]
        PL_C["model_vlm.MMVisionProjector"]
        LM_C["model_minimind.MiniMindForCausalLM"]
    end

    VE -.-> VE_C
    PL -.-> PL_C
    LLM -.-> LM_C
```

Sources: [model/model_vlm.py:36-44](), [model/model_vlm.py:112-127]()

---

## 1. MiniMind LLM (Language Model)

The core language capability is provided by `MiniMindForCausalLM`, a decoder-only transformer. It is designed for extreme efficiency, supporting both standard dense layers and Mixture-of-Experts (MoE) configurations.

### Key Architecture Details
- **Attention Mechanism**: Implements Multi-Query Attention (MQA) or Grouped-Query Attention (GQA) depending on `num_key_value_heads` [model/model_minimind.py:22-23]().
- **Position Embeddings**: Uses Rotary Positional Embeddings (RoPE) with support for YaRN scaling for long-context inference [model/model_minimind.py:32-39](), [model/model_minimind.py:62-78]().
- **Normalization**: Employs `RMSNorm` for stabilized training [model/model_minimind.py:50-60]().
- **MoE Support**: If `use_moe` is enabled in `MiniMindConfig`, the standard FeedForward is replaced by `MOEFeedForward`, which routes tokens to a subset of experts [model/model_minimind.py:12-16](), [model/model_vlm.py:151]().

```mermaid
graph TD
    subgraph "model_minimind.MiniMindBlock"
        Input["Hidden States"] --> Norm1["RMSNorm"]
        Norm1 --> Attn["Attention (MQA/GQA)"]
        Attn --> Add1["Residual Connection"]
        
        Add1 --> Norm2["RMSNorm"]
        Norm2 --> FFN["FeedForward / MOEFeedForward"]
        FFN --> Add2["Residual Connection"]
        Add2 --> Output["Next Layer"]
    end

    subgraph "Attention Entities"
        Attn_Q["q_proj"]
        Attn_K["k_proj"]
        Attn_V["v_proj"]
        Attn_O["o_proj"]
    end
    
    Attn --- Attn_Q
```

Sources: [model/model_minimind.py:91-108](), [model/model_minimind.py:146-168](), [model/model_vlm.py:151]()

---

## 2. Visual Encoder (SigLIP2)

Unlike previous versions using CLIP, MiniMind-V utilizes **SigLIP2** (`siglip2-base-p32-256-ve`) as the default visual backbone.

- **Implementation**: The encoder is instantiated via `SiglipVisionModel` from the Transformers library [model/model_vlm.py:52]().
- **Freezing**: During training, the visual encoder is set to `eval()` mode, and all its parameters are frozen (`requires_grad = False`) to preserve pre-trained features and reduce computational overhead [model/model_vlm.py:57-59]().
- **Processing**: Images are converted to tensors using `SiglipImageProcessor` [model/model_vlm.py:55](), [model/model_vlm.py:62-65]().
- **Output**: The encoder produces a `last_hidden_state` representing visual patches [model/model_vlm.py:73]().

Sources: [model/model_vlm.py:39-42](), [model/model_vlm.py:46-59](), [model/model_init.md:3-10]()

---

## 3. Projection Layer (MMVisionProjector)

The `MMVisionProjector` is a lightweight MLP that maps visual feature dimensions to the LLM's hidden dimension.

### Implementation Structure
The projector consists of a `LayerNorm` followed by a two-layer MLP with a `GELU` activation [model/model_vlm.py:26-31]():
1. **LayerNorm**: Normalizes the incoming `image_hidden_size` (typically 768).
2. **Linear 1**: Expands/Projects features to the LLM `hidden_size`.
3. **GELU**: Non-linear activation.
4. **Linear 2**: Final projection to maintain the `hidden_size` dimension.

### Data Alignment
The function `count_vision_proj` is responsible for the spatial alignment of these tokens. It scans the input `input_ids` for the `image_special_token` (ID 12, `<|image_pad|>`) and replaces those specific slots with the projected visual embeddings from the `MMVisionProjector` [model/model_vlm.py:76-96](), [model/tokenizer_config.json:102-109]().

| Parameter | Default Value | Source |
| :--- | :--- | :--- |
| `image_hidden_size` | 768 | [model/model_vlm.py:19]() |
| `image_token_len` | 64 | [model/model_vlm.py:20]() |
| `image_special_token`| `<|image_pad|>` | [model/model_vlm.py:17]() |
| `image_ids` | `[12]` | [model/model_vlm.py:18]() |

Sources: [model/model_vlm.py:23-33](), [model/model_vlm.py:43](), [model/model_vlm.py:119-127]()

---

## Component Interaction Table

| Stage | Component | Action | Output |
| :--- | :--- | :--- | :--- |
| **Preprocessing** | `SiglipImageProcessor` | Resizes and normalizes raw image | `pixel_values` |
| **Feature Extraction** | `SiglipVisionModel` | Forward pass through frozen ViT | `last_hidden_state` (Visual Features) |
| **Alignment** | `MMVisionProjector` | MLP projection to LLM dimension | `vision_tensors` |
| **Integration** | `count_vision_proj` | Replaces `<|image_pad|>` tokens with visual features | Combined `hidden_states` |
| **Reasoning** | `MiniMindForCausalLM` | Processes sequence through transformer blocks | Logits for next token prediction |

Sources: [model/model_vlm.py:98-154]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/model_vlm.py](model/model_vlm.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page provides detailed information about the configurable parameters of MiniMind-V, including model dimensions, layer counts, attention mechanisms, and Mixture of Experts (MoE) options. It explains how to configure the model for different variants and performance requirements.

## Configuration Overview

MiniMind-V's configuration is defined through the `VLMConfig` class, which inherits from `MiniMindConfig`. This structure manages both the base language model parameters and the visual-specific settings required for multimodal integration.

```mermaid
flowchart TD
    subgraph "MiniMind-V Configuration Structure"
        VLMConfig["VLMConfig"]
        MiniMindConfig["MiniMindConfig"]
        
        VLMConfig -- "inherits" --> MiniMindConfig
        
        MiniMindConfig --> BaseParams["Base LLM Parameters<br>(hidden_size, num_hidden_layers)"]
        MiniMindConfig --> AttentionParams["Attention Parameters<br>(num_attention_heads, num_key_value_heads)"]
        MiniMindConfig --> MoEParams["MoE Parameters<br>(num_experts, num_experts_per_tok)"]
        
        VLMConfig --> VisionParams["Vision Parameters<br>(image_hidden_size, image_token_len)"]
    end
    
    subgraph "Code Entity Mapping"
        VLMConfig_Code["VLMConfig (model/model_vlm.py)"]
        MMConfig_Code["MiniMindConfig (model/model_minimind.py)"]
        Projector_Code["MMVisionProjector (model/model_vlm.py)"]
    end

    VLMConfig --- VLMConfig_Code
    MiniMindConfig --- MMConfig_Code
    VisionParams --- Projector_Code
```

Sources: [model/model_vlm.py:13-21](), [model/model_minimind.py:10-45]()

## Base Language Model Configuration

The base language model is configured via `MiniMindConfig`. Key parameters determine the transformer architecture's depth and width.

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `hidden_size` | Model dimension size | 768 | Directly affects model capacity and memory [model/model_minimind.py:14]() |
| `num_hidden_layers` | Number of transformer layers | 8 | Controls depth of the model [model/model_minimind.py:15]() |
| `num_attention_heads` | Number of query heads | 8 | Affects multi-head attention resolution [model/model_minimind.py:22]() |
| `num_key_value_heads` | Number of KV heads (GQA) | 4 | Implements Grouped-Query Attention for efficiency [model/model_minimind.py:23]() |
| `vocab_size` | Vocabulary size | 6400 | Size of the embedding matrix [model/model_minimind.py:18]() |
| `max_position_embeddings` | Context window size | 32768 | Maximum sequence length supported [model/model_minimind.py:27]() |
| `flash_attn` | Use Flash Attention | True | Optimizes speed via `scaled_dot_product_attention` [model/model_minimind.py:21]() |

Sources: [model/model_minimind.py:12-31]()

## Mixture of Experts (MoE) Configuration

MiniMind-V supports a Mixture of Experts (MoE) implementation for the feed-forward blocks, configured within the `MiniMindConfig` and implemented in `MOEFeedForward`.

```mermaid
flowchart LR
    subgraph "MoE Data Flow"
        Input["Input Tensor"] --> Router["MoERouter"]
        Router --> |"Top-K Routing"| Gate["Gate Scores"]
        Gate --> |"Dispatch"| Experts["Expert Selection (num_experts)"]
        Experts --> |"Weighted Sum"| Output["Output Tensor"]
    end

    subgraph "MoE Parameters (MiniMindConfig)"
        use_moe["use_moe: bool"]
        num_experts["num_experts: int"]
        num_experts_per_tok["num_experts_per_tok: int"]
        moe_int_size["moe_intermediate_size: int"]
    end

    use_moe --> Router
    num_experts --> Experts
    num_experts_per_tok --> Gate
```

| MoE Parameter | Description | Default | Impact |
|---------------|-------------|---------|--------|
| `use_moe` | Enable MoE architecture | False | Switches FFN to `MOEFeedForward` [model/model_minimind.py:16]() |
| `num_experts` | Total available experts | 4 | Total parameter count of the MoE layer [model/model_minimind.py:41]() |
| `num_experts_per_tok` | Experts active per token | 1 | Controls inference compute cost [model/model_minimind.py:42]() |
| `norm_topk_prob` | Normalize routing scores | True | Ensures gate weights sum to 1 [model/model_minimind.py:44]() |

Sources: [model/model_minimind.py:40-45](), [model/model_minimind.py:151-152]()

## Visual and Multimodal Configuration

The `VLMConfig` adds parameters specifically for the vision-language bridge. It defines how visual features from the `vision_encoder` (SigLIP2) are mapped into the LLM space via the `MMVisionProjector`.

| Multimodal Parameter | Description | Default |
|----------------------|-------------|---------|
| `image_special_token` | Token used as image placeholder | `'<|image_pad|>'` [model/model_vlm.py:17]() |
| `image_ids` | Token ID list for image tokens | `[12]` [model/model_vlm.py:18]() |
| `image_hidden_size` | Output dimension of vision encoder | 768 [model/model_vlm.py:19]() |
| `image_token_len` | Number of visual tokens per image | 64 [model/model_vlm.py:20]() |

The `MMVisionProjector` is a two-layer MLP with a `LayerNorm` and `GELU` activation that performs the dimension alignment:
`Linear(image_hidden_size) -> GELU -> Linear(hidden_size)`.

Sources: [model/model_vlm.py:16-21](), [model/model_vlm.py:23-31](), [model/model_vlm.py:43]()

## Tokenizer Configuration

The tokenizer uses a specific set of special tokens to handle multimodal and structural markers. These are defined in the `tokenizer_config.json`.

| Token ID | Content | Purpose |
|----------|---------|---------|
| 1 | `<|im_start|>` | Start of a message block [model/tokenizer_config.json:15]() |
| 2 | `<|im_end|>` | End of a message block [model/tokenizer_config.json:23]() |
| 9 | `<|vision_start|>` | Marker for visual sequence start [model/tokenizer_config.json:79]() |
| 12 | `<|image_pad|>` | Placeholder token for visual embeddings [model/tokenizer_config.json:103]() |

Sources: [model/tokenizer_config.json:5-110](), [model/model_vlm.py:18]()

## Positional Embedding Configuration

MiniMind-V utilizes Rotary Positional Embeddings (RoPE) with support for YaRN scaling to handle long sequences.

| RoPE Parameter | Value | Source |
|----------------|-------|--------|
| `rope_theta` | 1e6 | [model/model_minimind.py:29]() |
| `rope_scaling` | YaRN (beta_fast=32, factor=16) | [model/model_minimind.py:32-39]() |
| `head_dim` | `hidden_size // num_attention_heads` | [model/model_minimind.py:24]() |

The `precompute_freqs_cis` function generates the cosine and sine buffers used during the forward pass in `Attention` layers.

Sources: [model/model_minimind.py:29-39](), [model/model_minimind.py:62-78]()

---

# Page: Data Flow & Token Processing

# Data Flow & Token Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [images/minimind-v-input.jpg](images/minimind-v-input.jpg)
- [model/model_vlm.py](model/model_vlm.py)

</details>



This page describes the data flow and token processing mechanisms in MiniMind-V, focusing on how the system handles the transformation of multimodal inputs (images and text) into a format suitable for processing by the underlying language model. For information about the core model architecture, see [Core Components](./2.1) and [Model Configuration](./2.2).

## Overview of Token Processing Pipeline

MiniMind-V processes inputs through a sequential pipeline that transforms raw images and text into a unified token stream. Unlike earlier versions, MiniMind-3v uses `SiglipVisionModel` and a multi-layer projector to handle visual data.

```mermaid
flowchart LR
    subgraph "Input_Processing"
        img["Image Input"] --> VE["SiglipVisionModel\n(P32/256x256)"]
        txt["Text Input with\n&lt;|image_pad|&gt; placeholder"] --> Tok["Tokenizer"]
    end
    
    VE --> |"64 visual tokens\n(768-dim each)"| Proj["MMVisionProjector\n(MLP + LayerNorm)"]
    Tok --> |"Text tokens"| TR["Token Replacement\n(count_vision_proj)"]
    Proj --> |"Aligned visual tokens"| TR
    
    TR --> |"Combined token stream"| LLM["MiniMind LLM\n(MiniMindForCausalLM)"]
    LLM --> |"Text tokens"| Out["Output Text"]
```

Sources: [model/model_vlm.py:16-20](), [model/model_vlm.py:39-43](), [model/model_vlm.py:76-96]()

The token processing workflow consists of four main stages:

1.  **Visual Encoding**: Images are processed through the `SiglipVisionModel`, which extracts 64 visual tokens of 768 dimensions each (using P32 patches on a 256x256 input) [model/model_vlm.py:19-20]().
2.  **Text Tokenization**: Input text containing the special image placeholder `<|image_pad|>` is tokenized [model/model_vlm.py:16-17]().
3.  **Token Alignment**: The `MMVisionProjector` aligns visual tokens with the LLM's `hidden_size` using a 2-layer MLP with `LayerNorm` and `GELU` [model/model_vlm.py:23-33]().
4.  **Token Replacement**: The `count_vision_proj` function replaces placeholder tokens with the aligned visual tokens [model/model_vlm.py:76-96]().

## Visual Token Extraction

The extraction process uses a SigLIP-based encoder. In MiniMind-3v, the image resolution is fixed at 256x256 pixels, and the patch size is 32x32 (P32), resulting in an 8x8 grid of 64 tokens.

```mermaid
flowchart TD
    subgraph "Visual_Token_Extraction"
        img["Input Image\n(256x256px)"] --> processor["SiglipImageProcessor"]
        processor --> patch["Patch Embedding\n(32x32 patches)"]
        patch --> |"8x8=64 tokens"| enc["Siglip Encoder Layers"]
        enc --> |"64 tokens\n(768-dim each)"| out["last_hidden_state"]
    end
```

Sources: [model/model_vlm.py:19-20](), [model/model_vlm.py:61-73](), [README.md:79-80]()

Key details:
*   **Frozen Encoder**: The `vision_encoder` is typically frozen during both Pretraining and SFT stages (`param.requires_grad = False`) [model/model_vlm.py:56-59]().
*   **Native Tokens**: Unlike previous versions that used downsampling/pooling, MiniMind-3v uses the native 64 tokens from SigLIP P32 directly [README.md:79]().

## Token Alignment and Integration

After extraction, visual features flow through the `MMVisionProjector` and are spliced into the text embedding sequence.

### The Projection Layer (`MMVisionProjector`)
The projector is a lightweight bridge consisting of a `LayerNorm` followed by two `Linear` layers with a `GELU` activation [model/model_vlm.py:23-33](). It maps the `image_hidden_size` (768) to the LLM's `hidden_size` (e.g., 512 or 768) [model/model_vlm.py:43]().

### The Replacement Mechanism (`count_vision_proj`)
This function iterates through the tokenized sequence. When it encounters the `image_ids` (defaulting to token ID 12 for `<|image_pad|>`), it replaces those specific slots in the `hidden_states` tensor with the projected visual embeddings [model/model_vlm.py:76-96]().

```mermaid
flowchart TD
    subgraph "Token_Integration_Logic"
        ids["input_ids: [1, 54, 12, 12, ..., 12, 102]"]
        h_text["Text Embeddings\n(seq_len, hidden_size)"]
        v_feat["Projected Visual Features\n(64, hidden_size)"]
        
        ids --> find["Find indices where\nid == image_id"]
        find --> replace["torch.cat(\n[h_text[:start], v_feat, h_text[end:]]\n)"]
        h_text --> replace
        v_feat --> replace
        
        replace --> final["Combined Hidden States"]
    end
```

Sources: [model/model_vlm.py:16-18](), [model/model_vlm.py:76-96](), [model/model_vlm.py:112-127]()

## Multi-Image Data Flow

MiniMind-V supports multiple images by detecting multiple blocks of `<|image_pad|>` tokens. During the `forward` pass, if `pixel_values` contains multiple images (e.g., a 5D tensor of `[batch, num_images, channels, h, w]`), the system processes them sequentially or in a flattened batch.

```mermaid
flowchart TD
    subgraph "Multi_Image_Processing"
        P["pixel_values (BS, Num, C, H, W)"] --> Flat["Flatten (BS*Num, C, H, W)"]
        Flat --> SigLIP["vision_encoder"]
        SigLIP --> Proj["vision_proj"]
        Proj --> Reshape["View (BS, Num, 64, Hidden)"]
        Reshape --> Replacement["count_vision_proj\n(Iterative replacement)"]
    end
```

Sources: [model/model_vlm.py:114-127]()

In `count_vision_proj`, a counter `k` tracks which image feature block is currently being inserted into the text stream, allowing the model to associate specific `<|image_pad|>` sequences with specific images in the input batch [model/model_vlm.py:84-92]().

## Inference and Training Flow Differences

| Feature | Inference Flow | Training Flow (SFT) |
| :--- | :--- | :--- |
| **Vision Encoder** | `eval()` mode, frozen [model/model_vlm.py:59]() | `eval()` mode, frozen [model/model_vlm.py:59]() |
| **Projector** | Active | Trainable [README.md:250]() |
| **LLM Layers** | Active | Partially Trainable (First/Last layers) [README.md:82]() |
| **KV Cache** | Used for auto-regressive generation [model/model_vlm.py:101]() | Not used; full sequence parallel processing |

Sources: [model/model_vlm.py:36-60](), [README.md:78-83](), [train_sft_vlm.py:1-200]() (inferred from general logic)

## Summary of Data Flow
1.  **Image** $\rightarrow$ `SiglipImageProcessor` $\rightarrow$ `SiglipVisionModel` $\rightarrow$ **Visual Tokens (64x768)**.
2.  **Visual Tokens** $\rightarrow$ `MMVisionProjector` $\rightarrow$ **Aligned Tokens (64xHidden)**.
3.  **Text** $\rightarrow$ `Tokenizer` $\rightarrow$ `embed_tokens` $\rightarrow$ **Text Embeddings**.
4.  **Aligned Tokens** + **Text Embeddings** $\rightarrow$ `count_vision_proj` $\rightarrow$ **Unified Hidden States**.
5.  **Unified Hidden States** $\rightarrow$ `MiniMind Transformer Layers` $\rightarrow$ **Logits**.

Sources: [model/model_vlm.py:112-154]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_pretrain_vlm.py](trainer/train_pretrain_vlm.py)
- [trainer/train_sft_vlm.py](trainer/train_sft_vlm.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document describes the two-stage training process of MiniMind-V, a lightweight visual language model. The training pipeline consists of pretraining and supervised fine-tuning (SFT) phases, each with different objectives and training strategies.

## Overview of the Training Process

MiniMind-V uses a two-stage training approach that maximizes efficiency by interweaving a frozen visual encoder with a trainable projection layer and a small-scale LLM.

```mermaid
flowchart TD
    subgraph "Pretraining Phase"
        PTD["Pretrain Dataset<br>pretrain_i2t.parquet"] --> PT["Pretraining<br>train_pretrain_vlm.py"]
        PT -->|"Freeze vision_encoder<br>Train vision_proj<br>and LLM last layer"| PTM["Pretrained Model<br>pretrain_vlm_*.pth"]
    end
    
    subgraph "Supervised Fine-tuning Phase"
        SFTD["SFT Dataset<br>sft_i2t.parquet"] --> SFT["Supervised Fine-Tuning<br>train_sft_vlm.py"]
        PTM --> SFT
        SFT -->|"Freeze vision_encoder<br>Train vision_proj<br>and all LLM layers"| SFTM["Fine-tuned Model<br>sft_vlm_*.pth"]
    end
    
    subgraph "Multi-image Fine-tuning (Optional)"
        MID["Multi-image Dataset"] --> MSFT["Multi-image SFT<br>train_sft_vlm.py"]
        SFTM --> MSFT
        MSFT --> FM["Final Model"]
    end
    
    subgraph "Evaluation & Usage"
        SFTM --> EVAL["Evaluation<br>eval_vlm.py"]
        FM --> EVAL
        EVAL --> WEB["Web Interface<br>web_demo_vlm.py"]
    end
```

Sources: [trainer/train_pretrain_vlm.py:108-111](), [trainer/train_sft_vlm.py:108-111](), [trainer/trainer_utils.py:76-92]()

## Training Stages and Parameters

The training process focuses on learning the interconnection between the `vision_encoder` and the `MiniMindVLM` through the `vision_proj` layer.

| Stage | Primary Goal | Trainable Components | Learning Rate | Default Batch Size |
|-------|-------------|----------------------|---------------|-------------------|
| Pretraining | Learn visual-text alignment | `vision_proj` + Last LLM layer | 4e-4 | 16 |
| SFT | Learn instruction following | `vision_proj` + All LLM layers | 5e-6 | 4 |
| Multi-image SFT | Handle multiple images | Same as SFT | 5e-6 | 4 |

Sources: [trainer/train_pretrain_vlm.py:95-96](), [trainer/train_sft_vlm.py:95-96](), [trainer/trainer_utils.py:82-91]()

## Dataset Structure and Preparation

MiniMind-V utilizes `VLMDataset` to process image-text pairs. The datasets are typically stored in `.parquet` or `.jsonl` formats. For details on data formatting and the image tokenization process, see [Dataset Structure & Preparation](#3.1).

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RAW["Raw Image + Text"] --> PAR["Parquet/JSONL File"]
    end

    subgraph "trainer/trainer_utils.py"
        COL["vlm_collate_fn"]
    end

    subgraph "dataset/lm_dataset.py"
        DS["VLMDataset"]
        PROC["Processor / Tokenizer"]
    end
    
    PAR --> DS
    DS --> PROC
    PROC --> COL
    COL -->|"input_ids, labels, pixel_values"| TRAIN["Training Loop"]
```

Sources: [trainer/train_pretrain_vlm.py:19-20](), [trainer/trainer_utils.py:158-166](), [dataset/lm_dataset.py:1-50]()

## Pretraining Process

The pretraining phase focuses on teaching the model basic visual-language connections. This phase uses a strategic parameter freezing approach defined in `init_vlm_model`. For deep technical details, see [Pretraining Process](#3.2).

Key aspects:
1. **Model Initialization**: Loads a base LLM and initializes the `vision_proj` layer.
2. **Parameter Freezing**: The `vision_encoder` is always frozen [trainer/trainer_utils.py:71-72](). In pretraining, `freeze_llm=2` is typically used, meaning only `vision_proj` is trained [trainer/train_pretrain_vlm.py:111]().
3. **Checkpointing**: Saves model state using `vlm_checkpoint`, specifically excluding `vision_encoder` parameters to save space [trainer/trainer_utils.py:111]().

Sources: [trainer/train_pretrain_vlm.py:25-88](), [trainer/trainer_utils.py:66-97]()

## Supervised Fine-Tuning Process

The SFT phase builds upon the pretrained model to teach the model to follow instructions. For differences from pretraining and handling of instruction data, see [Supervised Fine-Tuning](#3.3).

Key aspects:
1. **Initialization**: Loads weights from the pretraining stage [trainer/train_sft_vlm.py:109]().
2. **Parameter Strategy**: Typically uses `freeze_llm=1` (trains first/last layers) or `freeze_llm=0` (trains entire LLM) [trainer/train_sft_vlm.py:111]().
3. **Loss Calculation**: Uses `res.loss` (cross-entropy) plus `res.aux_loss` for MoE architectures [trainer/train_sft_vlm.py:38-39]().

Sources: [trainer/train_sft_vlm.py:25-88](), [trainer/trainer_utils.py:82-90]()

## Training Implementation Details

Both stages share a common training infrastructure in `trainer_utils.py`.

### Loss Function and Optimization
The training loop uses a `torch.cuda.amp.autocast` context for mixed-precision training and a `GradScaler` to manage stability [trainer/train_sft_vlm.py:37-49](). The learning rate follows a cosine decay schedule implemented in `get_lr` [trainer/trainer_utils.py:42-43]().

### Distributed Training
Scripts support Distributed Data Parallel (DDP) via `init_distributed_mode` [trainer/trainer_utils.py:46-53](). Data is partitioned using `DistributedSampler` to ensure unique batches across GPUs [trainer/train_sft_vlm.py:198-200]().

### Checkpointing
The `vlm_checkpoint` function manages saving both the inference-ready weights and the `resume.pth` file containing the `optimizer.state_dict()` and current `step` [trainer/trainer_utils.py:100-144]().

## Multi-Image Training Extension

MiniMind-V supports fine-tuning on datasets with multiple images. This process handles sequences of images by mapping multiple visual tokens into the LLM's sequence. For details on how multiple images are interleaved with text, see [Multi-Image Training](#3.4).

Sources: [trainer/train_sft_vlm.py:28-31](), [trainer/trainer_utils.py:158-166]()

---

# Page: Dataset Structure & Preparation

# Dataset Structure & Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



This page explains the structure and preparation of datasets used for training MiniMind-V. The project has transitioned from separate JSONL/image files to a unified **Parquet** format for more efficient storage and faster loading.

## Dataset Overview

MiniMind-V utilizes a multi-stage data strategy. In the latest version (MiniMind-3V), pretraining and SFT data are often merged into a single-stage SFT for efficiency, though separate stages remain supported.

| Dataset Type | Format | Samples | Purpose |
|--------------|--------|---------|---------|
| **Pretrain** | Parquet | ~1.27M | Image-text alignment (Captions) |
| **SFT** | Parquet | ~2.9M | Instruction following (ALLaVA-4V) |

Sources: [README.md:78-83](), [README.md:239-246]()

## Parquet Data Format

The codebase now uses **Apache Parquet** as the primary storage format. This is a column-oriented storage format that allows for high compression and "image-text integration," meaning images are stored as bytes directly within the same file as the text.

### Table Schema
The Parquet files (e.g., `sft_i2t.parquet`) contain the following columns:
- `conversations`: A JSON-encoded string containing the chat history.
- `image_bytes`: Raw binary data of the image(s).

### Conversation Structure
The `conversations` column follows the standard chat template format:
```json
[
  {"role": "system", "content": "你是一个知识丰富的AI..."},
  {"role": "user", "content": "<image>\n请描述这张图片。"},
  {"role": "assistant", "content": "这张图片展示了一个..."}
]
```
The `<image>` placeholder is used to indicate where visual tokens should be inserted into the text stream.

Sources: [dataset/lm_dataset.py:48-54](), [dataset/lm_dataset.py:92-94](), [README.md:94-96]()

## Data Processing Pipeline

The `VLMDataset` class handles the transformation from raw Parquet rows to tensors ready for the model.

### Code Entity Space Mapping
The following diagram illustrates how the `VLMDataset` class processes data and interacts with the `MiniMindVLM` model logic.

```mermaid
flowchart TD
    subgraph "Data Space"
        PQ["sft_i2t.parquet"]
    end

    subgraph "VLMDataset (dataset/lm_dataset.py)"
        TABLE["pa.Table"]
        PRE["pre_processing_chat"]
        POST["post_processing_chat"]
        PROMPT["create_chat_prompt"]
        LABEL["generate_labels"]
    end

    subgraph "MiniMindVLM (model/model_vlm.py)"
        I2T["image2tensor"]
    end

    PQ -->|"pq.ParquetFile"| TABLE
    TABLE -->|"__getitem__"| PRE
    PRE --> PROMPT
    PROMPT -->|"tokenizer.apply_chat_template"| POST
    POST -->|"tokenizer()"| LABEL
    
    TABLE -->|"image_bytes"| I2T
    
    LABEL -->|"input_ids, labels"| OUT["Model Tensors"]
    I2T -->|"image_data"| OUT
```
Sources: [dataset/lm_dataset.py:47-115](), [model/model_vlm.py:104-108]()

## Key Implementation Details

### 1. Image Token Handling
MiniMind-V uses a specific placeholder token `<|image_pad|>` to represent visual patches in the text sequence.
- **Token Length**: For the SigLIP2 P32 encoder (256x256 resolution), the image is divided into $8 \times 8 = 64$ patches.
- **Expansion**: In `VLMDataset.__init__`, the `image_special_token` is expanded by the `image_token_len` (default 64) to reserve space for visual features.

### 2. Loss Calculation (Labels)
The `generate_labels` function ensures that the model only calculates loss on the assistant's response.
- It scans for the `bos_id` (representing the start of an assistant turn) and `eos_id`.
- Tokens belonging to the "user" or "system" roles are masked with `-100`, which is ignored by PyTorch's `CrossEntropyLoss`.

### 3. Image Preprocessing
Images are converted to tensors using `MiniMindVLM.image2tensor`.
- It utilizes the `SiglipVisionModel`'s preprocessing requirements (fixed 256x256 resolution).
- The resulting tensor typically has the shape `[N, 3, 256, 256]`, where `N` is the number of images.

Sources: [dataset/lm_dataset.py:48-56](), [dataset/lm_dataset.py:74-90](), [dataset/lm_dataset.py:104-108](), [README.md:78-83]()

## Visual to Text Space Alignment

This diagram shows how the raw data from the Parquet file is transformed into the interleaved format required by the `MiniMindVLM` forward pass.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW_CONV["'role': 'user', 'content': '<image> What is this?'"]
        RAW_IMG["Binary Image Data"]
    end

    subgraph "Token & Feature Space"
        TKN_USER["[TokenIDs for 'What is this?']"]
        IMG_PAD["[64x <|image_pad|> Tokens]"]
        SIGLIP["SigLIP2 Encoder"]
    end

    subgraph "Code Entity Space"
        VLM_DATASET["VLMDataset.__getitem__"]
        VLM_MODEL["MiniMindVLM.forward"]
    end

    RAW_CONV --> VLM_DATASET
    RAW_IMG --> VLM_DATASET
    
    VLM_DATASET -->|"replace <image> with pads"| IMG_PAD
    VLM_DATASET --> TKN_USER
    
    IMG_PAD --> VLM_MODEL
    TKN_USER --> VLM_MODEL
    RAW_IMG --> SIGLIP -->|"Visual Embeds"| VLM_MODEL
```
Sources: [dataset/lm_dataset.py:61-72](), [dataset/lm_dataset.py:98-102](), [README.md:78-83]()

## Preparing Custom Data

To prepare data for MiniMind-V, users should convert their data into the Parquet format with the columns `conversations` (JSON string) and `image_bytes` (Binary). 

The `dataset/lm_dataset.py` script includes a utility for visualizing and testing these files:
```bash
# To preview the first 5 entries of a parquet file
python dataset/lm_dataset.py
```
This script will generate a `_preview.png` file showing the images and their corresponding conversation snippets to verify correct alignment.

Sources: [dataset/lm_dataset.py:118-127]()

---

# Page: Pretraining Process

# Pretraining Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/pretrain_loss.jpg](images/pretrain_loss.jpg)
- [trainer/train_pretrain_vlm.py](trainer/train_pretrain_vlm.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document details the pretraining stage of MiniMind-V, the first phase of the two-stage training pipeline. Pretraining aligns the visual feature space with the language model's embedding space using image-caption pairs.

## Overview of Pretraining Purpose

The pretraining stage focuses on teaching the model to understand the relationship between images and their textual descriptions. During this phase:

1.  The model learns to associate visual features with corresponding text.
2.  The `vision_proj` layer is trained to align visual features with the language model's input space [trainer/trainer_utils.py:76-80]().
3.  A specific freezing strategy is applied to maintain the knowledge of the base LLM while enabling cross-modal understanding [trainer/trainer_utils.py:82-92]().

Sources: [trainer/train_pretrain_vlm.py:91-115](), [trainer/trainer_utils.py:66-97]()

## Pretraining Architecture and Parameters

The pretraining process involves three primary components: a frozen Vision Encoder, a trainable Projection Layer, and a selectively frozen/trainable LLM backbone.

### Component Interaction Diagram
This diagram bridges the system logic to the specific code entities used in `trainer/train_pretrain_vlm.py` and `model/model_vlm.py`.

```mermaid
flowchart TB
    subgraph "Natural Language & Visual Space"
        direction TB
        IMG["Input Image (pixel_values)"]
        TXT["Input Text (input_ids)"]
    end

    subgraph "Code Entity Space (MiniMindVLM)"
        direction TB
        VE["vision_encoder (SigLip/CLIP)<br/>FROZEN"]
        VP["vision_proj (Linear/MLP)<br/>TRAINABLE"]
        MM["model (MiniMind LLM)<br/>SELECTIVE FREEZE"]
    end

    IMG --> |"vlm_collate_fn"| VE
    VE --> |"Visual Features"| VP
    VP --> |"Visual Tokens"| MM
    TXT --> |"Embeddings"| MM
    MM --> |"Logits"| Loss["CrossEntropyLoss"]

    subgraph "Training Logic"
        direction LR
        OPT["optimizer (AdamW)"]
        SCL["scaler (GradScaler)"]
        OPT --> |"Update"| VP
        OPT --> |"Update"| MM
    end
```
Sources: [trainer/train_pretrain_vlm.py:28-39](), [trainer/trainer_utils.py:158-166](), [trainer/trainer_utils.py:76-92]()

### Trainable Parameter Strategies
The `init_vlm_model` function implements three freezing strategies controlled by the `--freeze_llm` argument [trainer/train_pretrain_vlm.py:111]():

| Strategy (`freeze_llm`) | Trainable Parameters | Logic in `trainer_utils.py` |
|:---:|:---|:---|
| `0` | Full Model (except Vision Encoder) | [trainer/trainer_utils.py:82-85]() |
| `1` | `vision_proj` + First & Last LLM Layers | [trainer/trainer_utils.py:86-90]() |
| `2` | **Only `vision_proj`** (Standard Pretrain) | [trainer/trainer_utils.py:91-92]() |

Sources: [trainer/trainer_utils.py:81-93]()

## Data Flow & Processing

The pretraining script `train_pretrain_vlm.py` uses a `VLMDataset` to load image-text pairs, typically from a `.parquet` file [trainer/train_pretrain_vlm.py:108]().

```mermaid
flowchart LR
    subgraph "Data Preparation"
        PAR["pretrain_i2t.parquet"] --> DS["VLMDataset"]
        DS --> DL["DataLoader"]
    end

    subgraph "Batch Processing (vlm_collate_fn)"
        DL --> B["Batch"]
        B --> IID["input_ids"]
        B --> LAB["labels"]
        B --> PV["pixel_values"]
    end

    subgraph "Forward Pass"
        IID --> MODEL["MiniMindVLM.forward()"]
        PV --> MODEL
        MODEL --> RES["res.loss + res.aux_loss"]
    end
```
Sources: [trainer/train_pretrain_vlm.py:28-39](), [trainer/trainer_utils.py:158-166]()

## Pretraining Workflow

The training loop in `train_epoch` handles the optimization steps, including mixed precision and gradient accumulation.

1.  **Learning Rate Scheduling**: Uses a cosine decay schedule via `get_lr` [trainer/train_pretrain_vlm.py:33](), [trainer/trainer_utils.py:42-43]().
2.  **Mixed Precision**: Utilizes `torch.cuda.amp.autocast` and `GradScaler` for `bfloat16` or `float16` training [trainer/train_pretrain_vlm.py:37-42](), [trainer/train_pretrain_vlm.py:130]().
3.  **Gradient Accumulation**: Loss is divided by `accumulation_steps` before the backward pass [trainer/train_pretrain_vlm.py:40-42]().
4.  **Gradient Clipping**: Applied via `torch.nn.utils.clip_grad_norm_` with a default threshold of 1.0 [trainer/train_pretrain_vlm.py:46]().

Sources: [trainer/train_pretrain_vlm.py:25-51](), [trainer/trainer_utils.py:42-43]()

## Loss Calculation

MiniMind-V calculates a total loss consisting of the primary language modeling loss and an optional auxiliary loss for Mixture-of-Experts (MoE) configurations.

*   **Primary Loss**: Cross-entropy loss calculated on the `labels` (typically shifted `input_ids`) [trainer/train_pretrain_vlm.py:38-39]().
*   **Auxiliary Loss (`res.aux_loss`)**: Used when `use_moe` is enabled to balance expert utilization [trainer/train_pretrain_vlm.py:39](), [trainer/train_pretrain_vlm.py:65]().

Sources: [trainer/train_pretrain_vlm.py:38-40](), [trainer/train_pretrain_vlm.py:55-57]()

## Checkpoint Management

Checkpoints are saved at regular intervals (`--save_interval`) and at the end of each epoch [trainer/train_pretrain_vlm.py:63]().

### Saving Logic
To optimize storage, the `vision_encoder` parameters (which are frozen and public) are stripped from the saved `.pth` file [trainer/train_pretrain_vlm.py:70-71]().

```python
# Strip vision_encoder to save space
clean_state_dict = {
    key: value for key, value in state_dict.items() if not key.startswith('vision_encoder.')
}
# Save as half-precision on CPU
clean_state_dict = {k: v.half().cpu() for k, v in clean_state_dict.items()}
torch.save(clean_state_dict, ckp)
```
Sources: [trainer/train_pretrain_vlm.py:69-74](), [trainer/trainer_utils.py:109-114]()

### Resume Capability
The `vlm_checkpoint` function also saves a `_resume.pth` file containing the `optimizer.state_dict()`, `epoch`, `step`, and `scaler.state_dict()` to allow seamless recovery from interruptions [trainer/trainer_utils.py:124-143]().

Sources: [trainer/trainer_utils.py:100-155]()

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/sft_loss.jpg](images/sft_loss.jpg)
- [trainer/train_sft_vlm.py](trainer/train_sft_vlm.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page explains the Supervised Fine-Tuning (SFT) process in MiniMind-V. SFT is the second crucial stage in the MiniMind-V training pipeline, occurring after the [Pretraining Process](./3.2) and before optional [Multi-Image Training](./3.4). During SFT, the model learns to follow instructions and engage in conversational interactions with visual input, building upon the general visual-language associations acquired during pretraining.

## SFT in the Training Pipeline

Supervised Fine-Tuning represents a critical phase where the model transitions from generic image-text understanding to instruction-following capabilities with visual context.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        PT["Pretraining Phase<br>(train_pretrain_vlm.py)"] --> SFT["Supervised Fine-Tuning<br>(train_sft_vlm.py)"]
        SFT --> MI["Multi-Image Training<br>(Optional)"]
        MI --> EVAL["Evaluation"]
    end
    
    subgraph "Training Focus"
        PT_FOCUS["Focus: Basic visual-text association<br>Dataset: 595K samples<br>Training: Projection layer + LLM last layer"] -.- PT
        SFT_FOCUS["Focus: Instruction following<br>Dataset: 300K samples<br>Training: All LLM parameters"] -.- SFT
        MI_FOCUS["Focus: Multi-image understanding<br>Dataset: 13.6K samples<br>Training: All trainable parameters"] -.- MI
    end
    
    class SFT,SFT_FOCUS primaryNode;
```

Sources: `[trainer/train_sft_vlm.py:90-115]()`, `[trainer/train_sft_vlm.py:108-111]()`

## SFT vs Pretraining: Key Differences

The SFT process uses the same model architecture as pretraining but differs in several important aspects, particularly in parameter freezing strategies and learning rates.

| Aspect | Pretraining | Supervised Fine-Tuning |
|--------|-------------|------------------------|
| **Purpose** | Learn general image-text associations | Learn to follow instructions with images |
| **Trainable Parameters** | Projection layer + LLM last layer | `freeze_llm` policy (usually all LLM params) |
| **Default Initial LR** | 4e-4 | 5e-6 |
| **Default Sequence Len** | 640 | 768 |
| **Default Batch Size** | 32 | 4 |
| **Input Dataset** | `pretrain_i2t.parquet` | `sft_i2t.parquet` |

Sources: `[trainer/train_sft_vlm.py:93-111]()`, `[trainer/train_sft_vlm.py:124-130]()`

## SFT Model Configuration and Freezing Policies

The SFT stage introduces a configurable `freeze_llm` parameter that determines which parts of the `MiniMindVLM` are updated.

```mermaid
flowchart TD
    subgraph "SFT Model Setup (init_vlm_model)"
        LOAD["Load Weights<br>from_weight"] --> BASE["Freeze All Params<br>except vision_proj"]
        BASE --> POLICY{"Check freeze_llm"}
        
        POLICY -- "0 (Full)" --> UNFREEZE_ALL["Unfreeze all LLM layers<br>Keep vision_encoder frozen"]
        POLICY -- "1 (Partial)" --> UNFREEZE_EXTREME["Unfreeze layer.0 and layer.last<br>Keep vision_encoder frozen"]
        POLICY -- "2 (Proj-Only)" --> PROJ_ONLY["Only vision_proj trainable"]
    end
    
    subgraph "Code Entities"
        M["MiniMindVLM"]
        VE["vision_encoder (Frozen)"]
        VP["vision_proj (Trainable)"]
        LLM["MiniMindLLM (Configurable)"]
    end

    UNFREEZE_ALL -.-> LLM
    PROJ_ONLY -.-> VP
```

Sources: `[trainer/trainer_utils.py:66-97]()`, `[trainer/train_sft_vlm.py:111]()`

## SFT Data Processing Flow

The training script utilizes `VLMDataset` and a custom `vlm_collate_fn` to handle the multimodal inputs.

```mermaid
flowchart TD
    subgraph "Data Pipeline (train_sft_vlm.py)"
        DS["VLMDataset<br>(sft_i2t.parquet)"] --> COLL["vlm_collate_fn"]
        COLL --> DL["DataLoader"]
        DL --> LOOP["train_epoch"]
    end
    
    subgraph "Batch Processing"
        ID["input_ids"]
        LAB["labels"]
        PIX["pixel_values"]
    end

    LOOP --> |"to(device)"| ID
    LOOP --> |"to(device)"| LAB
    LOOP --> |"to(device)"| PIX
    
    PIX -.-> MODEL["MiniMindVLM.forward"]
    ID -.-> MODEL
```

Sources: `[trainer/train_sft_vlm.py:25-32]()`, `[trainer/trainer_utils.py:158-166]()`, `[trainer/train_sft_vlm.py:136-150]()`

## SFT Training Process

The SFT training loop in `train_epoch` handles gradient accumulation, mixed-precision training, and periodic checkpointing.

1. **Forward Pass**: The `MiniMindVLM` model returns a result containing `loss` and `aux_loss` (for MoE).
2. **Loss Aggregation**: Total loss is calculated as `res.loss + res.aux_loss`.
3. **Gradient Scaling**: `torch.cuda.amp.GradScaler` handles stability for `bfloat16` or `float16`.
4. **Checkpointing**: The `vlm_checkpoint` utility saves model weights while stripping the `vision_encoder` to save space.

### Loss Calculation Implementation

```python
with autocast_ctx:
    res = model(input_ids, labels=labels, pixel_values=pixel_values)
    loss = res.loss + res.aux_loss
    loss = loss / args.accumulation_steps

scaler.scale(loss).backward()
```

Sources: `[trainer/train_sft_vlm.py:37-42]()`, `[trainer/train_sft_vlm.py:53-61]()`

## Checkpointing Logic

The SFT process produces `.pth` files. To optimize storage, the `vision_encoder` parameters (which are frozen and typically from SigLIP/CLIP) are excluded from the saved state dictionary.

```mermaid
flowchart LR
    subgraph "vlm_checkpoint (trainer_utils.py)"
        SD["Full state_dict"] --> FILTER["Filter keys starting with<br>'vision_encoder.'"]
        FILTER --> HALF["Convert to Half Precision<br>(.half())"]
        HALF --> SAVE["Save to sft_vlm_*.pth"]
    end
```

Sources: `[trainer/trainer_utils.py:100-115]()`, `[trainer/train_sft_vlm.py:63-78]()`

## Practical Usage

To run the SFT process:

```bash
# SFT with default 768 hidden size and 8 layers
python trainer/train_sft_vlm.py \
    --epochs 2 \
    --batch_size 4 \
    --learning_rate 5e-6 \
    --data_path ./dataset/sft_i2t.parquet \
    --freeze_llm 0
```

Sources: `[trainer/train_sft_vlm.py:91-115]()`

## Next Steps

After completing the SFT process, the model is ready for:

1. Direct evaluation using the evaluation scripts.
2. Further fine-tuning with [Multi-Image Training](./3.4) if handling interleaved image-text sequences is required.
3. Deployment through the Gradio-based web demo.

---

# Page: Multi-Image Training

# Multi-Image Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/lm_dataset.py](dataset/lm_dataset.py)
- [trainer/train_sft_vlm.py](trainer/train_sft_vlm.py)

</details>



This page documents how MiniMind-V handles multi-image training, an optional phase that extends the model's capabilities to process and understand multiple images simultaneously within a single prompt. This training step follows the standard supervised fine-tuning (SFT) phase and builds upon the model's existing visual understanding capabilities.

## Overview of Multi-Image Training

Multi-image training allows MiniMind-V to process multiple images within a single context, enabling more complex visual reasoning tasks such as:

- Comparing images (e.g., "What's the difference between these two pictures?")
- Analyzing sequential images (e.g., simple video understanding)
- Processing images with various viewpoints of the same scene
- Contextual reasoning across multiple images

The implementation in `dataset/lm_dataset.py` natively supports multiple images by detecting lists of image bytes and stacking them into a single tensor batch for the vision encoder.

Sources: [dataset/lm_dataset.py:94-108]()

## Multi-Image Data Flow

The multi-image capability is facilitated by the `VLMDataset` class, which handles the mapping of image placeholders to visual tokens.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Data Preparation (dataset/lm_dataset.py)"
        Raw["Raw Parquet Data"] --> Table["pa.Table"]
        Table --> GetItem["VLMDataset.__getitem__"]
        GetItem --> Conv["Conversations (JSON)"]
        GetItem --> ImgBytes["image_bytes (List/Bytes)"]
    end

    subgraph "Tokenization & Prompting"
        Conv --> CreatePrompt["VLMDataset.create_chat_prompt"]
        CreatePrompt --> Placeholder["Replace &lt;image&gt; with &lt;|image_pad|&gt; * 64"]
        Placeholder --> Tokenize["tokenizer.apply_chat_template"]
    end

    subgraph "Visual Processing"
        ImgBytes --> TensorList["MiniMindVLM.image2tensor"]
        TensorList --> Stacking["torch.stack / torch.cat"]
        Stacking --> ImageData["image_data (Batch, C, H, W)"]
    end

    Tokenize --> Final["Model Input (input_ids, image_data)"]
```

Sources: [dataset/lm_dataset.py:48-54](), [dataset/lm_dataset.py:61-72](), [dataset/lm_dataset.py:92-108]()

## Implementation Details

### Image Placeholder Handling
The dataset logic uses a special token `<|image_pad|>` to represent visual information in the text sequence. For every `<image>` tag in the source data, the `VLMDataset` expands it into a fixed-length sequence of padding tokens (defaulting to 64 tokens).

- **Special Token**: `<|image_pad|>` [dataset/lm_dataset.py:48]()
- **Length**: `image_token_len=64` [dataset/lm_dataset.py:48]()
- **Replacement**: `turn['content'].replace('<image>', self.image_special_token)` [dataset/lm_dataset.py:64]()

### Image Tensor Stacking
When multiple images are provided in the `image_bytes` column of the dataset, they are processed individually and then aggregated into a single batch for the vision encoder.

```mermaid
sequenceDiagram
    participant D as VLMDataset
    participant V as MiniMindVLM
    participant T as Torch

    D->>D: Extract image_bytes list
    loop for each img in image_bytes
        D->>V: image2tensor(img, preprocess)
        V-->>D: image_tensor (1, C, H, W)
    end
    alt is dictionary (e.g. SigLIP)
        D->>T: torch.cat([inp[k] for inp in image_inputs_list])
    else is tensor (e.g. CLIP)
        D->>T: torch.stack(image_inputs_list)
    end
    T-->>D: image_data
```

Sources: [dataset/lm_dataset.py:94-108]()

## Training Process

The multi-image training utilizes the same SFT pipeline as single-image fine-tuning. The `train_sft_vlm.py` script manages the training loop, while the `VLMDataset` handles the multi-modal alignment.

### Training Loop Entities

| Entity | Role | Source |
|:---|:---|:---|
| `VLMDataset` | Loads text and stacks multiple image tensors | [dataset/lm_dataset.py:47]() |
| `vlm_collate_fn` | Handles batching of variable-length data | [trainer/train_sft_vlm.py:20]() |
| `train_epoch` | Executes the forward/backward pass | [trainer/train_sft_vlm.py:25]() |
| `MiniMindVLM` | The model architecture that processes `pixel_values` | [trainer/train_sft_vlm.py:18]() |

### Loss Calculation
During training, the loss is calculated on the `labels` generated by the dataset. The `generate_labels` function ensures that only the assistant's responses (and not the image tokens or user prompts) contribute to the loss by using the `-100` ignore index for non-target tokens.

Sources: [dataset/lm_dataset.py:74-90](), [trainer/train_sft_vlm.py:38-40]()

## Usage and Configuration

To initiate multi-image training, the `--data_path` argument in `train_sft_vlm.py` should point to a Parquet file where the `image_bytes` column contains lists of images rather than single image blobs.

```bash
python trainer/train_sft_vlm.py \
    --data_path ../dataset/multi_image_data.parquet \
    --batch_size 4 \
    --epochs 2 \
    --learning_rate 5e-6
```

### Key Hyperparameters
- **`max_seq_len`**: Must be large enough to accommodate multiple sets of image tokens (64 tokens per image). [trainer/train_sft_vlm.py:106]()
- **`freeze_llm`**: Controls whether the language model backbone is updated alongside the projection layer. [trainer/train_sft_vlm.py:111]()

Sources: [trainer/train_sft_vlm.py:91-115]()

---

# Page: Language Model Architecture

# Language Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page details the architecture of the MiniMind language model, which serves as the foundation for the MiniMind-V visual language model. It covers the transformer-based design, attention mechanisms, feed-forward networks (including Mixture of Experts), and text generation capabilities. For information about how this language model integrates with visual components, see [Core Components](#2.1).

## 1. Overview

The MiniMind LLM is a transformer-based causal language model following a decoder-only architecture. It is defined in `model/model_minimind.py` and implements several optimizations for efficiency, such as RMSNorm, RoPE, and optional Mixture of Experts (MoE).

```mermaid
flowchart TD
    subgraph "MiniMind Architecture [MiniMindModel]"
        input["Input Tokens"] --> embed["tok_embeddings [nn.Embedding]"]
        embed --> blocks["layers [nn.ModuleList of MiniMindBlock]"]
        blocks --> norm["norm [RMSNorm]"]
        norm --> output["output [nn.Linear]"]
        output --> logits["Vocabulary Logits"]
    end
    
    subgraph "Block Structure [MiniMindBlock]"
        in["Input"] --> attn_norm["attention_norm [RMSNorm]"]
        attn_norm --> attn["attention [Attention]"]
        attn --> add1["Residual Add"]
        in --> add1
        add1 --> ffn_norm["ffn_norm [RMSNorm]"]
        ffn_norm --> ffn["feed_forward [FeedForward/MoE]"]
        ffn --> add2["Residual Add"]
        add1 --> add2
        add2 --> out["Output"]
    end
    
    blocks -.-> in
    out -.-> blocks
```

Sources: [model/model_minimind.py:165-190](), [model/model_minimind.py:192-230]()

## 2. Core Components

### 2.1 MiniMindModel Class

The base implementation is the `MiniMindModel` class. It manages the lifecycle of the transformer blocks and the embedding layers. It uses `MiniMindConfig` for parameterization, including `hidden_size`, `num_hidden_layers`, and `vocab_size`.

```mermaid
classDiagram
    class MiniMindModel {
        +tok_embeddings: nn.Embedding
        +layers: nn.ModuleList
        +norm: RMSNorm
        +output: nn.Linear
        +forward(input_ids, labels)
    }
    
    class MiniMindBlock {
        +attention_norm: RMSNorm
        +attention: Attention
        +ffn_norm: RMSNorm
        +feed_forward: FeedForward | MoE
    }
    
    MiniMindModel --> MiniMindBlock : contains layers
```

Sources: [model/model_minimind.py:192-230](), [model/model_minimind.py:10-46]()

### 2.2 Embedding and Weight Tying

The model uses `tok_embeddings` to map token IDs to vectors. By default, `tie_word_embeddings` is set to `True` in `MiniMindConfig`, which allows the input embeddings and output linear layer to share weights, significantly reducing parameter count.

```python
# Weight tying logic in MiniMindModel.__init__
self.tok_embeddings = nn.Embedding(config.vocab_size, config.hidden_size)
self.output = nn.Linear(config.hidden_size, config.vocab_size, bias=False)
if config.tie_word_embeddings:
    self.output.weight = self.tok_embeddings.weight
```

Sources: [model/model_minimind.py:30-30](), [model/model_minimind.py:200-204]()

### 2.3 Attention Mechanisms

The `Attention` class implements Multi-Head Attention (MHA) and Grouped-Query Attention (GQA) based on the ratio between `num_attention_heads` and `num_key_value_heads`. It incorporates Rotary Positional Embeddings (RoPE) and supports Flash Attention for optimized computation.

For a deep dive into RoPE scaling (including YaRN) and Flash Attention integration, see [Attention Mechanisms](#4.1).

Sources: [model/model_minimind.py:91-140](), [model/model_minimind.py:62-78]()

### 2.4 Feed-Forward and MoE

MiniMind supports two types of Feed-Forward Networks (FFN):
1. **Standard FFN**: A `FeedForward` class implementing SwiGLU activation (`SiLU` * `Linear`).
2. **Mixture of Experts (MoE)**: A `MoE` class that routes tokens to a subset of specialized expert layers.

The choice is controlled by the `use_moe` flag in the configuration. For details on routing logic and expert implementation, see [Mixture of Experts](#4.2).

Sources: [model/model_minimind.py:143-152](), [model/model_minimind.py:233-286]()

## 3. Token Processing and Generation

The model handles sequences by processing `input_ids` through successive transformer blocks. During inference, it utilizes Key-Value (KV) caching to avoid redundant computations of previous tokens.

### 3.1 Generation Capabilities

The model provides text generation via `GenerationMixin`. It supports:
- **Streaming**: Incremental token output.
- **Sampling**: Temperature, Top-P, and Top-K techniques.
- **Penalties**: Mechanisms to prevent repetitive text.

For the implementation details of the generation loop and sampling strategies, see [Generation Capabilities](#4.3).

Sources: [model/model_minimind.py:4-5](), [model/model_minimind.py:220-225]()

## 4. Configuration Parameters

The architecture is defined by `MiniMindConfig`. Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hidden_size` | Dimension of the hidden states | 768 |
| `num_hidden_layers` | Number of transformer blocks | 8 |
| `num_attention_heads` | Number of query heads | 8 |
| `num_key_value_heads` | Number of KV heads (GQA) | 4 |
| `use_moe` | Enable Mixture of Experts | False |
| `vocab_size` | Size of the vocabulary | 6400 |
| `flash_attn` | Use Flash Attention optimization | True |

Sources: [model/model_minimind.py:10-46]()

## 5. Vocabulary and Special Tokens

The model uses a vocabulary of 6400 tokens, including special tokens for multimodal processing and chat templates.

| Token ID | Content | Purpose |
|----------|---------|---------|
| 0 | `<|endoftext|>` | End of sequence |
| 1 | `<|im_start|>` | Start of message (ChatML) |
| 2 | `<|im_end|>` | End of message (ChatML) |
| 9 | `<|vision_start|>` | Start of image tokens |
| 10 | `<|vision_end|>` | End of image tokens |
| 12 | `<|image_pad|>` | Padding for image embeddings |

Sources: [model/tokenizer_config.json:5-109](), [model/tokenizer.json:5-122]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This document describes the attention mechanisms implemented in MiniMind-V, a lightweight visual language model. We focus on the technical details of how attention is implemented, including the rotary positional embeddings and Flash Attention optimizations. For information about the overall language model architecture, see [Language Model Architecture](#4).

## Attention Implementation Overview

MiniMind-V implements a self-attention mechanism based on the transformer architecture with several optimizations for efficiency. The core implementation is found in the `Attention` class [model/model_minimind.py:91-137](), which supports:

- Multi-head attention with configurable head count [model/model_minimind.py:95-95]()
- Grouped query attention (GQA) with separate query and key-value head counts [model/model_minimind.py:94-97]()
- Rotary positional embeddings (RoPE) with optional YaRN scaling [model/model_minimind.py:62-84]()
- Flash Attention optimization when available [model/model_minimind.py:109-109]()
- Key-Value caching for efficient incremental decoding [model/model_minimind.py:120-123]()
- Attention and residual dropout for regularization [model/model_minimind.py:106-107]()

### Attention Data Flow (Natural Language to Code Entity Space)
The following diagram maps the mathematical concepts of attention to the specific implementation entities in `model/model_minimind.py`.

```mermaid
flowchart TD
    subgraph "Attention Block Implementation"
        X["Input Tensor x"] --> Q_PROJ["q_proj: nn.Linear"]
        X --> K_PROJ["k_proj: nn.Linear"]
        X --> V_PROJ["v_proj: nn.Linear"]
        
        Q_PROJ --> XQ["xq: Query Heads"]
        K_PROJ --> XK["xk: KV Heads"] 
        V_PROJ --> XV["xv: KV Heads"]
        
        XQ --> Q_NORM["q_norm: RMSNorm"]
        XK --> K_NORM["k_norm: RMSNorm"]
        
        Q_NORM & K_NORM --> ROPE["apply_rotary_pos_emb()"]
        
        ROPE --> |"xq, xk"| KVC["past_key_value Handling"]
        XV --> KVC
        
        KVC --> |"repeat_kv()"| SDPA["F.scaled_dot_product_attention"]
        
        SDPA --> O_PROJ["o_proj: nn.Linear"]
        O_PROJ --> RES_DO["resid_dropout: nn.Dropout"]
    end
```
Sources: [model/model_minimind.py:91-137]()

## Multi-Head Attention with GQA

The attention mechanism uses Grouped Query Attention (GQA), which allows for different numbers of key-value heads versus query heads. This provides a balance between computational efficiency and model capacity.

In MiniMind-V's implementation, the ratio between query heads and key-value heads is determined by `num_attention_heads` and `num_key_value_heads` parameters in `MiniMindConfig` [model/model_minimind.py:22-23]().

```mermaid
flowchart LR
    subgraph "GQA Logic in Attention.__init__"
        direction TB
        NAH["num_attention_heads"] --> NLH["n_local_heads"]
        NKVH["num_key_value_heads"] --> NLKVH["n_local_kv_heads"]
        NLH & NLKVH --> NREP["n_rep = NLH // NLKVH"]
    end
    
    subgraph "repeat_kv Logic"
        direction LR
        KVT["xk/xv Tensor"] --> EXP["Expand dim 3 by n_rep"]
        EXP --> RESH["Reshape to n_local_heads"]
    end
```

The `repeat_kv` function [model/model_minimind.py:86-89]() handles the expansion of key-value pairs to match the number of query heads during the forward pass [model/model_minimind.py:124-124]().

Sources: [model/model_minimind.py:86-89](), [model/model_minimind.py:94-97](), [model/model_minimind.py:124-124]()

## Rotary Position Embeddings (RoPE)

MiniMind-V uses Rotary Position Embeddings (RoPE) to encode sequence position information. The implementation supports **YaRN** (Yet another RoPE extensioN) scaling for long-context inference, configured via `inference_rope_scaling` [model/model_minimind.py:31-39]().

### RoPE Transformation Flow
```mermaid
flowchart TD
    subgraph "Position Embedding Generation"
        PC["precompute_freqs_cis()"] --> |"YaRN Scaling Logic"| RAMP["Ramp Calculation"]
        RAMP --> COS["freqs_cos"]
        RAMP --> SIN["freqs_sin"]
    end

    subgraph "apply_rotary_pos_emb()"
        direction TB
        Q["xq"] & K["xk"] --> RH["rotate_half()"]
        Q & COS --> M1["q * cos"]
        RH & SIN --> M2["rotate_half(q) * sin"]
        M1 & M2 --> Q_OUT["q_embed"]
    end
```

The implementation consists of two main functions:
1. `precompute_freqs_cis`: Precomputes cosine and sine frequencies, including YaRN scaling factors if `rope_scaling` is provided [model/model_minimind.py:62-78]().
2. `apply_rotary_pos_emb`: Applies the rotation to query and key vectors using the precomputed frequencies [model/model_minimind.py:80-84]().

Sources: [model/model_minimind.py:62-84](), [model/model_minimind.py:118-119]()

## Flash Attention Optimization

MiniMind-V includes an optimization to use Flash Attention when available through PyTorch's `scaled_dot_product_attention` function. This is enabled if `config.flash_attn` is True and the environment supports it [model/model_minimind.py:109-109]().

The implementation conditionally uses Flash Attention based on the sequence length and causal requirements:
- **Flash Attention Path**: Used when `self.flash` is true and `seq_len > 1` [model/model_minimind.py:125-131]().
- **Manual Fallback**: If Flash Attention is unavailable, the code performs manual matrix multiplication, scaling, and softmax [model/model_minimind.py:133-136]().

Sources: [model/model_minimind.py:109-109](), [model/model_minimind.py:125-137]()

## KV Caching for Efficient Generation

To enable efficient autoregressive generation, MiniMind-V implements key-value (KV) caching within the `Attention.forward` method. This stores previously computed key and value tensors to avoid recomputing them for each new token.

```python
# kv_cache implementation in forward()
if past_key_value is not None:
    xk = torch.cat([past_key_value[0], xk], dim=1)
    xv = torch.cat([past_key_value[1], xv], dim=1)
past_kv = (xk, xv) if use_cache else None
```

The cache concatenation occurs after the rotary embeddings are applied to the current token's keys but before the `repeat_kv` expansion [model/model_minimind.py:120-124]().

Sources: [model/model_minimind.py:120-123]()

## Configuration Parameters

The attention mechanism is configured through the `MiniMindConfig` class [model/model_minimind.py:10-46]():

| Parameter | Code Reference | Description |
|-----------|----------------|-------------|
| `num_attention_heads` | [model/model_minimind.py:22]() | Total number of attention heads. |
| `num_key_value_heads` | [model/model_minimind.py:23]() | Number of heads for K and V (GQA). |
| `head_dim` | [model/model_minimind.py:24]() | Dimension per head (hidden_size / heads). |
| `flash_attn` | [model/model_minimind.py:21]() | Boolean toggle for Flash Attention. |
| `rope_theta` | [model/model_minimind.py:29]() | Base for RoPE frequency calculation. |
| `inference_rope_scaling`| [model/model_minimind.py:31]() | Toggle for YaRN long-context scaling. |

Sources: [model/model_minimind.py:10-46]()

---

# Page: Mixture of Experts

# Mixture of Experts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/model_vlm.py](model/model_vlm.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page documents the Mixture of Experts (MoE) implementation in MiniMind-V, a performance optimization technique that increases model capacity without proportionally increasing computation costs. MoE replaces standard feed-forward networks in transformer blocks with specialized routing to conditional expert networks.

For information about the overall language model architecture, see [Language Model Architecture]().

## Overview and Purpose

The MoE architecture in MiniMind-V allows the model to selectively activate different specialized neural networks ("experts") for different inputs. This approach:

- Increases model capacity without increasing inference time proportionally.
- Enables more efficient parameter usage through conditional computation.
- Improves performance on diverse tasks by specializing experts.

Sources: [model/model_minimind.py:40-45](), [model/model_minimind.py:168-245]()

## MoE Architecture

MiniMind-V implements MoE as an alternative to standard feed-forward networks in transformer blocks. When enabled via the configuration, each feed-forward layer becomes a collection of expert networks with a routing mechanism.

### Architectural Components

```mermaid
flowchart TD
    subgraph "MOEFeedForward"
        I["Input"] --> G["MoEGate"]
        G -->|"topk_idx<br>topk_weight"| R["Expert Routing"]
        
        subgraph "Experts"
            E1["Expert 0<br>(FeedForward)"]
            E2["Expert 1<br>(FeedForward)"]
            EN["Expert N<br>(FeedForward)"]
        end
        
        R --> E1 & E2 & EN
        I --> E1 & E2 & EN
        
        E1 & E2 & EN -->|"Weighted outputs"| C["Combine Expert Outputs"]
        C --> O["Output"]
        
        G -->|"aux_loss"| AL["Auxiliary Load<br>Balancing Loss"]
    end
```

The `MOEFeedForward` module replaces the standard `FeedForward` module in transformer blocks when `use_moe` is set to `True` in `MiniMindConfig` [model/model_minimind.py:278-281](). It consists of:

1.  **Gating Mechanism** (`MoEGate`): Determines which experts to use for each token [model/model_minimind.py:168-208]().
2.  **Expert Networks**: A `nn.ModuleList` of multiple parallel `FeedForward` networks [model/model_minimind.py:214]().
3.  **Auxiliary Loss**: Encourages balanced usage of experts across the batch to prevent expert collapse [model/model_minimind.py:192-205]().

Sources: [model/model_minimind.py:168-245](), [model/model_minimind.py:278-281]()

## Expert Gating and Selection

The `MoEGate` class handles the routing of tokens to experts. It calculates the probability of each token being processed by specific experts.

```mermaid
flowchart LR
    subgraph "MoEGate Forward Pass"
        I["hidden_states<br>(batch × seq_len × dim)"] --> G["gate_network<br>(Linear)"]
        G --> S["Softmax"]
        S --> TK["Top-k Selection<br>(k=num_experts_per_tok)"]
        TK --> N["Optional Normalization<br>(norm_topk_prob)"]
        
        S -->|"Training"| AL["Compute aux_loss<br>(Load Balancing)"]
        
        N --> O["Output:<br>indices, weights, loss"]
    end
```

The gating mechanism:
1.  Projects input hidden states to a score for each expert using `self.gate_network` [model/model_minimind.py:180]().
2.  Applies a softmax to get a probability distribution over experts [model/model_minimind.py:182]().
3.  Selects the top-k experts based on `num_experts_per_tok` [model/model_minimind.py:183]().
4.  If `norm_topk_prob` is enabled, it re-normalizes the weights of the selected experts so they sum to one [model/model_minimind.py:186-187]().

Sources: [model/model_minimind.py:168-208]()

## Expert Structure and Implementation

Each expert in the MoE layer is a standard `FeedForward` network. The internal architecture uses a SwiGLU-style structure:

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| First Linear Layer | `w1` | Projects from `hidden_size` to `intermediate_size` [model/model_minimind.py:155]() |
| Output Linear Layer | `w2` | Projects back to `hidden_size` [model/model_minimind.py:156]() |
| Gate Linear Layer | `w3` | Parallel projection for SwiGLU gating [model/model_minimind.py:157]() |
| Activation | `F.silu` | SiLU (Swish) activation function [model/model_minimind.py:162]() |

The computation follows the pattern: `(w2(F.silu(w1(x)) * w3(x)))` [model/model_minimind.py:162]().

Sources: [model/model_minimind.py:151-163]()

## Forward Pass and Data Flow

The `MOEFeedForward` forward pass routes tokens to their respective experts and aggregates the results.

```mermaid
flowchart TD
    X["Input x"] --> G["MoEGate"]
    G -->|"topk_idx, topk_weight, aux_loss"| M["Map tokens to Experts"]
    
    subgraph "Parallel Processing"
        E0["Expert 0"]
        E1["Expert 1"]
        EN["Expert N"]
    end
    
    M --> E0 & E1 & EN
    E0 & E1 & EN --> W["Apply topk_weight"]
    W --> Res["Sum results for each token"]
    Res --> Out["Final Output"]
```

During the forward pass, the input `x` is iterated over for each selected expert index. Only the tokens assigned to a specific expert are processed by that expert's `FeedForward` network [model/model_minimind.py:222-226](). The outputs are then scaled by the gating weights and accumulated into the final output tensor [model/model_minimind.py:226]().

Sources: [model/model_minimind.py:210-229]()

## Load Balancing and Auxiliary Loss

To prevent the "rich get richer" problem where a few experts are trained significantly more than others, an auxiliary loss is calculated in `MoEGate`.

1.  **Expert Mask**: A one-hot encoding of the selected expert indices [model/model_minimind.py:192]().
2.  **Density**: The average selection frequency of each expert across the batch [model/model_minimind.py:195]().
3.  **Aux Loss**: The dot product between the gate probabilities and the selection density, scaled by `router_aux_loss_coef` [model/model_minimind.py:198-201]().

In `MiniMindVLM.forward`, the auxiliary losses from all layers are summed and added to the total training loss [model/model_vlm.py:151]().

Sources: [model/model_minimind.py:192-205](), [model/model_vlm.py:151]()

## Configuration Parameters

MoE behavior is controlled by the following fields in `MiniMindConfig`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_moe` | `False` | Main toggle for the MoE architecture [model/model_minimind.py:16]() |
| `num_experts` | `4` | Total number of experts available per layer [model/model_minimind.py:41]() |
| `num_experts_per_tok` | `1` | Number of experts activated for a single token [model/model_minimind.py:42]() |
| `moe_intermediate_size` | `intermediate_size` | The hidden dimension within each expert [model/model_minimind.py:43]() |
| `norm_topk_prob` | `True` | Whether to normalize the weights of selected experts [model/model_minimind.py:44]() |
| `router_aux_loss_coef` | `0.0005` | Weight for the load balancing loss [model/model_minimind.py:45]() |

Sources: [model/model_minimind.py:40-45]()

---

# Page: Generation Capabilities

# Generation Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_vlm.py](eval_vlm.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page documents the text generation capabilities of MiniMind-V, explaining the autoregressive decoding process, visual-text integration during inference, and the implementation of sampling techniques.

## Overview

MiniMind-V provides text generation functionality that integrates visual information from the vision encoder with the language model's autoregressive capabilities. While the core LLM architecture is defined in `MiniMindVLM`, it leverages the `GenerationMixin` from the Transformers library to provide standardized generation interfaces.

Sources: [model/model_vlm.py:10-14](), [model/model_minimind.py:4-5]()

## Generation Methods

### Integrated VLM Generation
The model uses a specialized `generate` method that accepts both text `input_ids` and processed `pixel_values`. This method ensures that image tokens are correctly interleaved with text tokens before the autoregressive process begins.

### Streaming Generation
Streaming is supported via the `transformers.TextStreamer` class. This allows tokens to be displayed in real-time as they are produced by the model, rather than waiting for the entire sequence to complete.

Sources: [eval_vlm.py:49-49](), [eval_vlm.py:68-73]()

## Generation Process Flow

The generation flow in MiniMind-V bridges the visual and textual domains through a projection layer before entering the LLM's transformer blocks.

```mermaid
flowchart TD
    subgraph "Input Preparation"
        A["Image Input"] --> B["Vision Encoder<br>(SigLIP2)"]
        B --> C["Projection Layer<br>(Linear)"]
        D["Text Prompt"] --> E["Tokenizer"]
    end

    subgraph "Generation Loop"
        C --> F["Interleave Image/Text Embeds"]
        E --> F
        F --> G["MiniMind LLM Block"]
        G --> H["Get Logits"]
        H --> I["Apply Temperature & Top-p"]
        I --> J["Sample Next Token"]
        J --> K{"EOS Token or<br>Max Length?"}
        K -- "No" --> L["Append Token to Input"]
        L --> G
    end

    K -- "Yes" --> M["Final Output String"]
```

Sources: [eval_vlm.py:58-73](), [model/model_vlm.py:102-120]()

## Generation Parameters

MiniMind-V supports standard LLM sampling parameters to control the balance between creativity and coherence:

| Parameter | Default (Eval) | Description |
|-----------|----------------|-------------|
| `temperature` | 0.7 | Controls randomness (lower = more deterministic) |
| `top_p` | 0.85 | Nucleus sampling threshold for cumulative probability |
| `max_new_tokens`| 512 | Maximum number of new tokens to generate |
| `do_sample` | True | Whether to use sampling; False uses greedy search |
| `pad_token_id` | tokenizer.pad_token_id | Token used for padding sequences |
| `eos_token_id` | tokenizer.eos_token_id | Token indicating the end of generation |

Sources: [eval_vlm.py:39-41](), [eval_vlm.py:70-72]()

### Temperature and Nucleus Sampling
Temperature scaling is applied to the logits to adjust the probability distribution. A `temperature` of 0.7 provides a balance of variety and logical consistency [eval_vlm.py:40](). Nucleus (`top_p`) sampling restricts the candidate tokens to the top-ranking set whose cumulative probability reaches the threshold (e.g., 0.85), effectively filtering out the "long tail" of low-probability tokens [eval_vlm.py:41]().

## Implementation Details

### Token Space Mapping
MiniMind-V uses a specific vocabulary for special tokens to handle structural elements like chat boundaries and thinking blocks.

| Code Entity (Token) | ID | Purpose |
|---------------------|----|---------|
| `<|im_start|>` | 1 | Start of a chat message |
| `<|im_end|>` | 2 | End of a chat message |
| `` | 26 | End of a reasoning/thinking block |
| `<|image_pad|>` | 12 | Placeholder for visual tokens |

Sources: [model/tokenizer_config.json:14-29](), [model/tokenizer_config.json:102-109](), [model/tokenizer_config.json:206-221]()

### Data Flow: Text to Image Integration
The `MiniMindVLM` class handles the conversion of raw images into the token space expected by the LLM.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        IMG["PIL.Image"] -- "MiniMindVLM.image2tensor" --> TENS["pixel_values (Tensor)"]
        TENS -- "vision_encoder" --> FEAT["Visual Features"]
        FEAT -- "projector (Linear)" --> V_EMB["Visual Embeddings"]
        
        TEXT["Prompt String"] -- "tokenizer" --> T_IDS["input_ids"]
        T_IDS -- "embed_tokens" --> T_EMB["Text Embeddings"]
        
        V_EMB & T_EMB -- "torch.cat" --> COMBINED["Combined Embeddings"]
    end
```

Sources: [eval_vlm.py:58-62](), [model/model_vlm.py:102-120]()

### Adaptive Thinking (Chain-of-Thought)
MiniMind-V supports an `open_thinking` mode. When enabled during inference, the `apply_chat_template` function configures the prompt to encourage the model to generate internal reasoning steps before providing the final answer. This is typically wrapped in `<think>` tokens.

Sources: [eval_vlm.py:45](), [eval_vlm.py:61]()

### Performance Monitoring
The evaluation script tracks generation efficiency by calculating `tokens/s`. This is measured by comparing the time elapsed (`time.time() - st`) against the number of generated tokens (`len(generated_ids[0]) - len(inputs["input_ids"][0])`).

Sources: [eval_vlm.py:74-75]()

---

# Page: Using MiniMind-V

# Using MiniMind-V

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_vlm.py](eval_vlm.py)
- [scripts/convert_vlm.py](scripts/convert_vlm.py)
- [scripts/web_demo_vlm.py](scripts/web_demo_vlm.py)

</details>



This page provides practical guidance on how to use MiniMind-V after model training is complete. It covers model variants, hardware requirements, inference setup, evaluation methods, and how to use the web demo interface. For information about training or fine-tuning MiniMind-V, see [Training Pipeline](#3).

## Model Variants and Requirements

MiniMind-V is available in several variants with different parameter sizes to accommodate various hardware constraints. The system supports both native PyTorch weights (`.pth`) and HuggingFace Transformers formats. 

For detailed comparisons of model sizes, hardware requirements, and the conversion workflow (using `scripts/convert_vlm.py`), see **[Model Variants & Requirements](#5.1)**.

### Model Conversion Logic
The `scripts/convert_vlm.py` script facilitates moving between training and deployment formats:
*   `convert_torch2transformers_minimind`: Converts native `MiniMindVLM` weights to a format compatible with `AutoModelForCausalLM` [scripts/convert_vlm.py:16-40]().
*   `convert_transformers2torch`: Reverts Transformers-formatted models back to standard PyTorch state dicts [scripts/convert_vlm.py:43-46]().

Sources: [scripts/convert_vlm.py:16-53]()

## Inference Workflow

The following diagram illustrates the bridge between the high-level inference process and the specific code entities responsible for execution.

### Inference Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User["User Prompt"]
        Img["Input Image"]
    end

    subgraph "Code Entity Space (eval_vlm.py)"
        INIT["init_model()"] --> |"returns"| MODEL["MiniMindVLM"]
        PROC["MiniMindVLM.image2tensor()"]
        GEN["model.generate()"]
    end

    User --> GEN
    Img --> PROC
    PROC --> GEN
    INIT --> GEN
    GEN --> |"TextStreamer"| Output["Generated Text"]

    style INIT stroke-dasharray: 5 5
    style GEN stroke-width:2px
```
Sources: [eval_vlm.py:13-28](), [eval_vlm.py:58-73]()

### Running Inference
Inference is primarily handled via `eval_vlm.py`. The script supports loading from both local PyTorch checkpoints and HuggingFace repositories [eval_vlm.py:13-25]().

Key parameters for `eval_vlm.py`:
*   `--load_from`: Path to the model. If it contains "model", the script assumes native PyTorch weights [eval_vlm.py:33]().
*   `--image_dir`: Directory containing images for automated batch evaluation [eval_vlm.py:42]().
*   `--open_thinking`: Enables adaptive thinking mode for reasoning tasks [eval_vlm.py:45]().

Sources: [eval_vlm.py:32-46]()

## Evaluation Methods

MiniMind-V includes automated scripts to evaluate model performance across a directory of images. The `eval_vlm.py` script iterates through supported formats (`.png`, `.jpg`, `.jpeg`, `.bmp`) and generates descriptions based on a predefined prompt [eval_vlm.py:51-54]().

For detailed instructions on CLI arguments and structured evaluation, see **[Evaluation Methods](#5.2)**.

Sources: [eval_vlm.py:50-75]()

## Web Demo Interface

The project provides a sophisticated Gradio-based interface for interactive testing. Unlike the basic CLI, the web demo supports dynamic model switching and real-time streaming.

### Web Demo Component Architecture
```mermaid
flowchart TD
    subgraph "Gradio Interface (scripts/web_demo_vlm.py)"
        DROPDOWN["model_dropdown"]
        CHAT["chatbot"]
        INPUT["MultimodalTextbox"]
    end

    subgraph "Backend Logic"
        SCAN["scan_vlm_models()"]
        LOAD["load_vlm_model()"]
        GEN_FUNC["chat()"]
        STREAM["CustomStreamer"]
    end

    DROPDOWN --> |"triggers"| LOAD
    SCAN --> |"populates"| DROPDOWN
    INPUT --> |"submits to"| GEN_FUNC
    GEN_FUNC --> |"yields tokens"| STREAM
    STREAM --> |"updates"| CHAT

    style LOAD stroke-width:2px
    style GEN_FUNC stroke-width:2px
```
Sources: [scripts/web_demo_vlm.py:22-33](), [scripts/web_demo_vlm.py:36-51](), [scripts/web_demo_vlm.py:66-112]()

### Features
*   **Model Scanning**: Automatically detects compatible models in the base directory [scripts/web_demo_vlm.py:22-33]().
*   **Dynamic Loading**: Switches models at runtime using `AutoModelForCausalLM.from_pretrained` with `trust_remote_code=True` [scripts/web_demo_vlm.py:41]().
*   **Multimodal Input**: Handles both text and image uploads via `gr.MultimodalTextbox` [scripts/web_demo_vlm.py:141]().

For a step-by-step guide on setting up the Gradio server, see **[Web Demo Interface](#5.3)**.

Sources: [scripts/web_demo_vlm.py:135-151]()

## Advanced Usage Tips

### Token Processing
When an image is provided, the system prepends visual tokens to the text prompt. The number of tokens is determined by `model.config.image_token_len` [eval_vlm.py:60](). The `apply_chat_template` is then used to format the conversation for the LLM [eval_vlm.py:61]().

### Performance Optimization
The models are typically loaded in half-precision (`.half()`) to reduce VRAM usage during inference [eval_vlm.py:28](), [scripts/web_demo_vlm.py:46]().

Sources: [eval_vlm.py:28](), [scripts/web_demo_vlm.py:46]()

---

# Page: Model Variants & Requirements

# Model Variants & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [model/model_init.md](model/model_init.md)
- [requirements.txt](requirements.txt)
- [scripts/convert_vlm.py](scripts/convert_vlm.py)

</details>



This page documents the available MiniMind-V model variants and their hardware/software requirements for both inference and training. MiniMind-V is a lightweight visual language model (VLM) designed to operate efficiently on personal computers with limited resources.

Sources: [README.md:36-41](), [README.md:55-59]()

## Model Variants

MiniMind-V is available in multiple variants, each optimized for different use cases and hardware constraints. The latest generation (MiniMind-3V) introduces Mixture of Experts (MoE) support and leverages the SigLIP2 vision encoder.

| Model Name | Parameters | Architecture | Release Date | Status |
|------------|------------|--------------|--------------|--------|
| **minimind-3v-moe** | 200M (Total) / 65M (Active) | MoE (768+8) | 2026.04.20 | Latest |
| **minimind-3v** | 65M | Dense (768+8) | 2026.04.20 | Latest |
| MiniMind2-V | 104M | Dense | 2025.02.20 | Legacy |
| MiniMind2-Small-V | 26M | Dense | 2025.02.20 | Legacy |
| minimind-v-v1 | 109M | Dense | 2024.10.04 | Legacy |
| minimind-v-v1-small | 27M | Dense | 2024.10.04 | Legacy |

The "3v" series marks a significant shift to the `SiglipVisionModel` (P32, 256×256) and a simplified projector that removes reshape-based token merging in favor of a `LayerNorm` enhanced MLP.

Sources: [README.md:62-72](), [README.md:76-83](), [README.md:88-95]()

## System Architecture & Data Flow

The following diagram associates the system components with their specific implementation classes and files.

```mermaid
graph TD
    subgraph "Visual Input Pipeline"
        IMG["Input Image (256x256)"] --> SIG["SigLIP2 Vision Encoder<br/>(siglip2-base-p32-256-ve)"]
        SIG --> PROJ["Projector Layer<br/>(MLP + LayerNorm)"]
    end

    subgraph "Language & Multi-modal Core"
        PROJ --> VLM_MODEL["MiniMindVLM Class<br/>(model/model_vlm.py)"]
        TEXT["Text Tokens"] --> LLM_CORE["MiniMind LLM<br/>(model/model_minimind.py)"]
        LLM_CORE --> VLM_MODEL
    end

    subgraph "Model Configuration"
        CONF["VLMConfig Class<br/>(model/model_vlm.py)"] -.-> VLM_MODEL
        LLM_CONF["LMConfig Class<br/>(model/model_minimind.py)"] -.-> LLM_CORE
    end

    VLM_MODEL --> OUT["Multimodal Response"]

    class SIG,VLM_MODEL,LLM_CORE,CONF,LLM_CONF codeEntity;
```

Sources: [model/model_vlm.py:11-12](), [README.md:79-80](), [README.md:163-164](), [scripts/convert_vlm.py:11-11]()

## Hardware Requirements

### Inference Requirements
MiniMind-V is designed to run on consumer-grade hardware. The memory footprint for the 65M variant is approximately 0.6 GB - 1.1 GB depending on the precision (float16 vs bfloat16).

### Training Requirements
Training is highly optimized, with a "3-yuan (RMB), 2-hour" target for SFT.

| Phase | Hardware (Recommended) | Duration (1 Epoch) | Cost Est. |
|-------|------------------------|--------------------|-----------|
| **SFT** | 1x NVIDIA RTX 3090 (24GB) | ~2 Hours | ~$0.50 (3 RMB) |
| **Pretrain** | 1x NVIDIA RTX 3090 (24GB) | ~1-2 Hours | ~$0.50 (3 RMB) |

The project supports `torch.compile` and `bfloat16` mixed precision to accelerate training on modern GPUs.

Sources: [README.md:36-37](), [README.md:43-43](), [README.md:96-97](), [README.md:141-143]()

## Software Requirements

| Component | Requirement | File Reference |
|-----------|-------------|----------------|
| Python | 3.10+ | [README.md:144]() |
| PyTorch | 2.6.0 (recommended) | [requirements.txt:33]() |
| Transformers | 4.57.6 | [requirements.txt:21]() |
| CUDA | 12.2 | [README.md:143]() |
| Datasets | 3.6.0 | [requirements.txt:1]() |

Sources: [README.md:143-145](), [requirements.txt:1-35]()

## Model Conversion Workflow

MiniMind-V supports two primary formats: Native PyTorch (`.pth`) and HuggingFace Transformers. The script `scripts/convert_vlm.py` facilitates bidirectional conversion.

```mermaid
flowchart LR
    subgraph "Native PyTorch Space"
        PTH["sft_vlm_768.pth<br/>(torch.save)"]
    end

    subgraph "Conversion Logic (scripts/convert_vlm.py)"
        T2HF["convert_torch2transformers_minimind"]
        HF2T["convert_transformers2torch"]
    end

    subgraph "HuggingFace Space"
        HF_DIR["minimind-3v Directory<br/>(config.json, model.safetensors)"]
    end

    PTH --> T2HF --> HF_DIR
    HF_DIR --> HF2T --> PTH

    class T2HF,HF2T,PTH,HF_DIR codeEntity;
```

### Conversion Implementation Details
*   **Registration**: The script registers `MiniMindVLM` and `VLMConfig` to the Auto-class registry using `register_for_auto_class()` [scripts/convert_vlm.py:17-18]().
*   **Vision Encoder Handling**: During conversion to Transformers format, the `vision_encoder` is deleted from the state dict to allow the model to load the encoder separately or from a specified path [scripts/convert_vlm.py:26]().
*   **Precision**: Weights are typically cast to `torch.bfloat16` during conversion [scripts/convert_vlm.py:23]().
*   **Compatibility**: For Transformers v5+, the script manually adjusts `rope_theta` and `tokenizer_class` in the JSON configs to ensure backward compatibility [scripts/convert_vlm.py:35-39]().

Sources: [scripts/convert_vlm.py:16-40](), [scripts/convert_vlm.py:43-46]()

## Model Loading & Inference Modes

Users can load models in two ways via `eval_vlm.py`:

1.  **Native PyTorch**: Set `--load_from model`. This loads the weights from `./out/sft_vlm.pth` into a manually instantiated `MiniMindVLM` object.
2.  **Transformers**: Set `--load_from <path_to_hf_dir>`. This uses `AutoModelForCausalLM.from_pretrained` with `trust_remote_code=True`.

Sources: [README.md:196-203](), [scripts/convert_vlm.py:44-44]()

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/eval_images/image-01-golden-dog-balloons.jpg](dataset/eval_images/image-01-golden-dog-balloons.jpg)
- [dataset/eval_images/image-02-rainbow-umbrella-street.jpg](dataset/eval_images/image-02-rainbow-umbrella-street.jpg)
- [eval_vlm.py](eval_vlm.py)

</details>



This page documents the methods and tools for evaluating MiniMind-V's performance. It covers the technical implementation of the evaluation scripts, CLI arguments, and the data flow from image processing to text generation.

## Overview

MiniMind-V evaluation is primarily conducted through `eval_vlm.py`, which automates the process of loading a model and running inference across a directory of test images. The script supports both native PyTorch weights (`.pth`) and HuggingFace-formatted models.

```mermaid
graph TD
    subgraph "Input Space"
        A["image_dir (CLI Arg)"] --> B["PIL.Image.open"]
        C["Prompt Template"] --> D["tokenizer.apply_chat_template"]
    end

    subgraph "Code Entity Space: eval_vlm.py"
        E["init_model()"] --> F["MiniMindVLM Class"]
        B --> G["MiniMindVLM.image2tensor()"]
        D --> H["model.generate()"]
        G --> H
    end

    subgraph "Output Space"
        H --> I["TextStreamer"]
        I --> J["Console Output"]
    end
```
Sources: [eval_vlm.py:13-28](), [eval_vlm.py:48-75]()

## Command-Line Interface (CLI)

The script `eval_vlm.py` uses `argparse` to configure the evaluation environment.

### Core Arguments
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--load_from` | `'model'` | Path to model. If `'model'`, it loads native `.pth` weights. Otherwise, it loads via Transformers `AutoModelForCausalLM`. |
| `--save_dir` | `'out'` | Directory containing the `.pth` weight files. |
| `--weight` | `'sft_vlm'` | Filename prefix for weights (e.g., `pretrain_vlm`, `sft_vlm`). |
| `--image_dir` | `'./dataset/eval_images/'` | Directory containing images for automated evaluation. |
| `--device` | `cuda`/`cpu` | Hardware accelerator for inference. |

### Generation Hyperparameters
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--max_new_tokens` | `512` | Maximum length of the generated response. |
| `--temperature` | `0.7` | Controls randomness (higher = more creative). |
| `--top_p` | `0.85` | Nucleus sampling threshold. |
| `--open_thinking` | `0` | Boolean (0/1) to enable adaptive thinking logic during template application. |

Sources: [eval_vlm.py:32-46]()

## Technical Implementation

### Model Initialization
The `init_model` function handles the polymorphic loading of MiniMind-V. If loading native weights, it constructs a `MiniMindVLM` instance using `VLMConfig` and manually maps the `state_dict`, specifically filtering out `mask` keys which are typically used for training buffers.

```python
# Logic for loading native torch weights
model = MiniMindVLM(
    VLMConfig(hidden_size=args.hidden_size, num_hidden_layers=args.num_hidden_layers, use_moe=bool(args.use_moe)),
    vision_model_path="./model/siglip2-base-p32-256-ve"
)
state_dict = torch.load(ckp, map_location=args.device)
model.load_state_dict({k: v for k, v in state_dict.items() if 'mask' not in k}, strict=False)
```
Sources: [eval_vlm.py:13-23]()

### Image-Text Data Flow
The evaluation loop iterates through the `image_dir`, converting each image into tensors and preparing the chat prompt.

1.  **Image Processing**: Uses `MiniMindVLM.image2tensor` to convert PIL images into the format required by the vision encoder (SigLIP2).
2.  **Prompt Preparation**: The `<image>` placeholder in the prompt is replaced by a sequence of special tokens: `model.config.image_special_token * model.config.image_token_len`.
3.  **Template Application**: `tokenizer.apply_chat_template` formats the user message into the model's specific conversation structure.

```mermaid
sequenceDiagram
    participant S as eval_vlm.py
    participant V as MiniMindVLM
    participant T as Tokenizer
    participant M as Model.generate

    S->>V: image2tensor(image, preprocess)
    V-->>S: pixel_values
    S->>T: apply_chat_template(messages)
    T-->>S: inputs_text
    S->>M: generate(input_ids, pixel_values, ...)
    M-->>S: generated_ids
```
Sources: [eval_vlm.py:53-73]()

## Automated Evaluation Logic

The script is designed for batch processing of local image directories. It automatically filters for common image extensions (`.png`, `.jpg`, `.jpeg`, `.bmp`) and sorts them alphabetically for consistent reporting.

For every image, the script:
1.  Resets the global seed using `setup_seed` to ensure reproducible sampling if needed.
2.  Measures inference speed by calculating `gen_tokens / (time.time() - st)`.
3.  Streams the output to the console in real-time using the `TextStreamer`.

Sources: [eval_vlm.py:49-58](), [eval_vlm.py:67-75]()

## Evaluation Assets

The repository provides a standard set of evaluation images in `dataset/eval_images/` to verify model performance across different visual domains, such as:
- **Objects**: Balloons, umbrellas, bicycles.
- **Scenes**: Streets, grasslands, space.
- **Complexity**: Multiple objects or specific text-visual alignment tasks.

Sources: [dataset/eval_images/image-01-golden-dog-balloons.jpg](), [dataset/eval_images/image-02-rainbow-umbrella-street.jpg]()

---

# Page: Web Demo Interface

# Web Demo Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [scripts/web_demo_vlm.py](scripts/web_demo_vlm.py)

</details>



The Web Demo Interface provides an interactive way to utilize MiniMind-V's visual language model capabilities through a browser-based user interface. This page documents how to set up, use, and customize the Gradio-based web demo for testing and demonstrating MiniMind-V's image understanding and response generation capabilities.

## Setup and Installation

The web demo is implemented in `scripts/web_demo_vlm.py` [scripts/web_demo_vlm.py:1-215](). Unlike basic inference scripts, this demo features dynamic model scanning and a multi-modal chat interface.

### Prerequisites

1.  **Environment**: Ensure `gradio` and `transformers` are installed [requirements.txt:15-32]().
2.  **Vision Encoder**: Download the SigLIP2 vision encoder to `./model/siglip2-base-p32-256-ve` [README.md:163-164]().
3.  **Model Organization**: The script scans for models in the `./scripts/` directory. You must copy or link your Transformers-format model folders there [README.md:209-211]().

### Launching the Web Demo

```bash
# 1. Prepare the model directory
cp -r minimind-v-model ./scripts/minimind-v-model

# 2. Start the interface
cd scripts && python web_demo_vlm.py
```

Sources:
- [scripts/web_demo_vlm.py:208-212]()
- [README.md:206-212]()

## System Architecture

The web demo utilizes a `model_lock` (threading.Lock) to ensure thread-safe inference when multiple users access the Gradio server [scripts/web_demo_vlm.py:19-19](). It bridges the Gradio frontend with the `MiniMindVLM` logic.

### Data Flow and Entity Mapping

The following diagram maps the Natural Language concepts to the specific Code Entities used in the web demo.

```mermaid
flowchart TD
    subgraph "Frontend (Gradio UI)"
        UI["gr.MultimodalTextbox"] -- "message['files']" --> ImgPath["img_path"]
        UI -- "message['text']" --> UserText["text"]
        Dropdown["gr.Dropdown"] -- "on_model_change" --> LoadFn["load_vlm_model"]
    end

    subgraph "Backend Logic (web_demo_vlm.py)"
        LoadFn -- "instantiates" --> VLM["AutoModelForCausalLM"]
        VLM -- "get_vision_model" --> SigLIP["SiglipVisionModel"]
        
        ChatFn["chat()"] -- "image2tensor" --> PixelVals["pixel_values"]
        ChatFn -- "apply_chat_template" --> Prompt["new_prompt"]
        
        Streamer["CustomStreamer"] -- "on_finalized_text" --> Q["queue.Queue"]
    end

    subgraph "Model Core (model_vlm.py)"
        PixelVals --> Fwd["MiniMindVLM.forward"]
        Prompt --> Fwd
    end

    Q -- "yield" --> UI
```

Sources:
- [scripts/web_demo_vlm.py:36-51]()
- [scripts/web_demo_vlm.py:66-112]()
- [scripts/web_demo_vlm.py:141-150]()

## Key Features

### Dynamic Model Scanning
The function `scan_vlm_models(base_dir)` [scripts/web_demo_vlm.py:22-33]() automatically detects valid model directories by looking for `.bin`, `.safetensors`, or index JSON files. This allows users to switch between different trained checkpoints (e.g., `minimind-3v` vs `minimind-3v-moe`) directly from the UI dropdown [scripts/web_demo_vlm.py:143-149]().

### Interactive Model Loading
When a model is selected, `load_vlm_model` [scripts/web_demo_vlm.py:36-51]() performs the following:
1.  Clears existing transformer modules from `sys.modules` [scripts/web_demo_vlm.py:39-39]().
2.  Loads the LLM and Tokenizer using `AutoModelForCausalLM` [scripts/web_demo_vlm.py:40-41]().
3.  Attaches the SigLIP vision encoder and processor via `MiniMindVLM.get_vision_model` [scripts/web_demo_vlm.py:42-42]().
4.  Moves the model to the target device (CUDA) in half-precision (`.half()`) [scripts/web_demo_vlm.py:46-47]().

### Streaming Inference
The demo implements a `CustomStreamer` [scripts/web_demo_vlm.py:54-64]() inheriting from `transformers.TextStreamer`. It uses a `queue.Queue` to pipe generated tokens from a background thread back to the Gradio `yield` generator, enabling real-time response display [scripts/web_demo_vlm.py:105-111]().

## Inference Pipeline Detail

The following sequence diagram illustrates how an image-text pair is transformed into a model response.

```mermaid
sequenceDiagram
    participant U as User (Gradio)
    participant S as scripts/web_demo_vlm.py
    participant M as model/model_vlm.py
    participant V as SiglipVisionModel

    U->>S: Submit Image + Text
    S->>M: image2tensor(image, preprocess)
    M->>S: pixel_values (Tensor)
    S->>S: Append <|image_pad|> tokens to Prompt
    S->>S: tokenizer.apply_chat_template()
    S->>M: model.generate(input_ids, pixel_values)
    
    Note over M,V: Vision Processing
    M->>V: forward(pixel_values)
    V->>M: last_hidden_state
    
    Note over M: LLM Generation
    M-->>S: CustomStreamer.on_finalized_text()
    S-->>U: Stream text chunk to UI
```

Sources:
- [scripts/web_demo_vlm.py:66-86]()
- [scripts/web_demo_vlm.py:92-103]()
- [model/model_vlm.py:118-124]()

## UI Components and Parameters

The interface is built using `gr.Blocks` with custom CSS for a compact, modern chat look [scripts/web_demo_vlm.py:135-136]().

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Chatbot** | `gr.Chatbot` | Displays the conversation history including images [scripts/web_demo_vlm.py:138-140](). |
| **Input** | `gr.MultimodalTextbox` | Handles simultaneous text input and file uploads [scripts/web_demo_vlm.py:141-141](). |
| **Selector** | `gr.Dropdown` | Lists all models found by `scan_vlm_models` [scripts/web_demo_vlm.py:143-143](). |
| **Status** | `gr.Textbox` | Displays the current model name and parameter count [scripts/web_demo_vlm.py:144-144](). |

### Generation Config
The generation behavior is controlled by global parameters initialized from `argparse`:
- **Temperature**: Controls randomness (`do_sample=True`) [scripts/web_demo_vlm.py:95-96]().
- **Top_p**: Nucleus sampling threshold [scripts/web_demo_vlm.py:97-97]().
- **Max Seq Len**: Limits total context length (typically 450 for MiniMind-V v3) [README.md:82-82]().

Sources:
- [scripts/web_demo_vlm.py:114-117]()
- [scripts/web_demo_vlm.py:194-206]()

---

# Page: License & Contributing

# License & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms of the MiniMind-V project and guidelines for contributing to its development. It covers the legal framework governing the use of the codebase, as well as the procedures and expectations for community contributions.

## License

MiniMind-V is licensed under the Apache License 2.0, an open-source license that balances freedom of use with appropriate protections and requirements.

### License Terms Overview

The following diagram illustrates the key aspects of the Apache License 2.0 as applied to MiniMind-V:

**Apache License 2.0 Structure**

```mermaid
graph TD
    subgraph "Apache_License_2.0"
        License["LICENSE File"] --> Permissions["Permissions"]
        License --> Conditions["Conditions"]
        License --> Limitations["Limitations"]
    end
    
    Permissions --> P1["Use for any purpose"]
    Permissions --> P2["Modify source code"]
    Permissions --> P3["Distribute original/modified versions"]
    Permissions --> P4["Use for commercial purposes"]
    
    Conditions --> C1["Include license copy"]
    Conditions --> C2["Document changes made to code"]
    Conditions --> C3["Preserve all notices"]
    
    Limitations --> L1["No trademark rights granted"]
    Limitations --> L2["No warranty provided"]
    Limitations --> L3["No liability accepted"]
```

Sources: [LICENSE:1-176]()

### What This Means for Users

- You are free to use, modify, and distribute MiniMind-V for both personal and commercial purposes [LICENSE:66-88]().
- You must include a copy of the license with any distribution [LICENSE:94-95]().
- You must cause any modified files to carry prominent notices stating that you changed the files [LICENSE:97-98]().
- You must retain all copyright, patent, and trademark notices [LICENSE:100-102]().
- The code is provided "as is" without warranties or guarantees [LICENSE:156-161]().

## Contributing to MiniMind-V

The MiniMind-V project welcomes contributions from the community. All contributors are expected to adhere to the project's technical standards and social guidelines.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Contribution_Process"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Branch"]
        C --> D["Make Changes"]
        D --> E["Test Changes"]
        E --> F["Submit PR"]
        F --> G["Code Review"]
        G --> H["Merge to Main"]
    end

    subgraph "Development_Environment"
        Dev["System Setup"]
        Dev --> Python["Python 3.10.16"]
        Dev --> CUDA["CUDA 12.2"]
        Dev --> OS["Ubuntu 20.04"]
    end
```

Sources: [CODE_OF_CONDUCT.md:46-49]()

### Codebase Entry Points for Contributors

When contributing new features or fixes, it is important to target the correct functional modules:

| Component | Target File(s) | Role |
| :--- | :--- | :--- |
| **Model Definition** | `model/model_vlm.py` | Defines the `MiniMindVLM` class and integration of vision/language components. |
| **Language Backbone** | `model/model.py` | Contains the underlying `Transformer` and `Block` implementations. |
| **Training Logic** | `train_pretrain_vlm.py`, `train_sft_vlm.py` | Handles the training loops, loss calculation, and optimization. |
| **Data Loading** | `model/dataset_vlm.py` | Defines `VLMDataset` for processing image-text pairs. |
| **Inference** | `eval_vlm.py`, `web_demo_vlm.py` | Implementation of generation and interactive interfaces. |

Sources: [model/model_vlm.py:10-15](), [model/dataset_vlm.py:12-20](), [train_sft_vlm.py:1-50]()

## Code of Conduct

The MiniMind-V project follows the Contributor Covenant Code of Conduct (version 2.0), which establishes standards for participation in the community.

### Standards of Behavior

| Encouraged Behaviors | Prohibited Behaviors |
| :--- | :--- |
| Demonstrating empathy and kindness [CODE_OF_CONDUCT.md:20]() | Sexualized language or imagery [CODE_OF_CONDUCT.md:30]() |
| Respecting differing viewpoints [CODE_OF_CONDUCT.md:21]() | Trolling or insulting/derogatory comments [CODE_OF_CONDUCT.md:32]() |
| Giving/accepting constructive feedback [CODE_OF_CONDUCT.md:22]() | Public or private harassment [CODE_OF_CONDUCT.md:33]() |
| Focusing on community best interests [CODE_OF_CONDUCT.md:25-27]() | Publishing others' private information [CODE_OF_CONDUCT.md:34-35]() |

### Enforcement and Responsibilities

Community leaders (maintainers) are responsible for clarifying and enforcing standards of acceptable behavior [CODE_OF_CONDUCT.md:41-43](). They have the right to remove or reject comments, commits, code, and wiki edits that are not aligned with the Code of Conduct [CODE_OF_CONDUCT.md:46-49]().

**Enforcement Escalation**

```mermaid
stateDiagram-v2
    [*] --> Correction
    Correction --> Warning: Repeated behavior
    Warning --> TemporaryBan: Serious violation
    TemporaryBan --> PermanentBan: Pattern of violation
    
    Correction: Private written warning and clarity
    Warning: Warning with interaction restrictions
    TemporaryBan: Temporary exclusion from community
    PermanentBan: Permanent expulsion
```

Sources: [CODE_OF_CONDUCT.md:71-113]()

## Submission Guidelines

1. **Bug Reports**: Use the GitHub Issue tracker. Provide environment details (Python/CUDA versions) and a minimal reproducible example.
2. **Feature Requests**: Open an issue to discuss the proposal before implementation.
3. **Pull Requests**:
    - Ensure code follows existing style (e.g., use of `torch.nn` modules).
    - Update documentation/wiki if the change affects public APIs or configuration parameters.
    - Ensure all tests pass in the specified development environment.

Sources: [CODE_OF_CONDUCT.md:46-49](), [LICENSE:48-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_vlm.py](model/model_vlm.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the MiniMind-V project. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of this lightweight Vision Language Model (VLM).

## Core Model Components

### MiniMindVLM
The primary class representing the multimodal model. It inherits from `MiniMindForCausalLM` and integrates a vision encoder with a language backbone [model/model_vlm.py:36-43]().

### MMVisionProjector
A lightweight Multi-Layer Perceptron (MLP) that maps visual features from the vision encoder's hidden dimension to the LLM's hidden dimension [model/model_vlm.py:23-31](). It consists of a `LayerNorm`, followed by two `Linear` layers with a `GELU` activation.

### Vision Encoder (SigLIP2)
The project uses `SiglipVisionModel` as the frozen visual feature extractor [model/model_vlm.py:42-59](). Specifically, the `siglip2-base-p32-256-ve` variant is used, which processes 256x256 images and produces 64 tokens (P32 patch size) [README.md:79-82]().

### Mixture of Experts (MoE)
An optional architectural feature where the standard Feed-Forward Network (FFN) is replaced by a `MOEFeedForward` layer [model/model_minimind.py:151](). It routes tokens to a subset of specialized "expert" networks to increase model capacity without significantly increasing the computational cost per token.

**Data Flow: Image to LLM Space**

```mermaid
graph TD
    subgraph "Visual Space"
        A["Raw Image (PIL)"] --> B["SiglipImageProcessor"]
        B --> C["Pixel Tensors"]
    end

    subgraph "Encoding Space"
        C --> D["SiglipVisionModel (Frozen)"]
        D --> E["last_hidden_state (Vision Embeds)"]
    end

    subgraph "Alignment Space (Code Entities)"
        E --> F["MMVisionProjector (Trainable)"]
        F --> G["vision_tensors"]
    end

    subgraph "LLM Space"
        H["input_ids (with <|image_pad|>)"] --> I["embed_tokens"]
        I --> J["hidden_states"]
        G --> K["count_vision_proj()"]
        J --> K
        K --> L["Multi-modal hidden_states"]
    end
```
**Sources:** [model/model_vlm.py:23-33](), [model/model_vlm.py:68-73](), [model/model_vlm.py:114-127](), [dataset/lm_dataset.py:104-108]()

---

## Tokenization & Data Terms

### `<|image_pad|>`
A special placeholder token (ID 12) used in the text sequence to indicate where visual embeddings should be injected [model/model_vlm.py:16-18](), [model/tokenizer_config.json:102-109](). During training/inference, the model replaces a sequence of these tokens with the output of the `MMVisionProjector` [model/model_vlm.py:86-92]().

### Image Token Length
The number of visual tokens produced for a single image. For the P32 SigLIP2 model, this is fixed at 64 tokens [model/model_vlm.py:20](), [README.md:79-82]().

### Parquet Dataset
The project uses Apache Parquet for "image-text integrated storage" [README.md:235-237](). Images are stored as `image_bytes` and conversations as JSON strings within the same row to improve I/O performance during training [dataset/lm_dataset.py:93-94]().

---

## Training Strategies

### Freeze Strategy (`freeze_llm`)
A configuration parameter used in `init_vlm_model` to control which parts of the LLM are trainable [trainer/trainer_utils.py:66-92]():
*   **0**: Full LLM training.
*   **1**: Partial training—unfreezes the first and last layers of the LLM while keeping intermediate layers frozen [trainer/trainer_utils.py:86-90]().
*   **2**: Complete LLM freeze—only the `vision_proj` is trained [trainer/trainer_utils.py:91-92]().

### Stage 1: Pretraining (Alignment)
The process of training the `MMVisionProjector` to align visual features with the LLM's text space using image captioning data [README.md:256-261]().

### Stage 2: SFT (Supervised Fine-Tuning)
Fine-tuning the aligned model on instruction-following data. In MiniMind-V, this often involves unfreezing parts of the LLM (`freeze_llm=1`) to adapt the language backbone to visual inputs [README.md:84](), [trainer/trainer_utils.py:86-90]().

**System Architecture: Code Entity Map**

```mermaid
graph LR
    subgraph "trainer/trainer_utils.py"
        INIT["init_vlm_model"]
        SAVE["vlm_checkpoint"]
    end

    subgraph "model/model_vlm.py"
        VLM["MiniMindVLM"]
        PROJ["MMVisionProjector"]
        COUNT["count_vision_proj"]
    end

    subgraph "model/model_minimind.py"
        LLM["MiniMindForCausalLM"]
        ATTN["Attention"]
        MOE["MOEFeedForward"]
    end

    INIT -- "instantiates" --> VLM
    VLM -- "inherits" --> LLM
    VLM -- "contains" --> PROJ
    VLM -- "uses" --> COUNT
    LLM -- "composed of" --> ATTN
    LLM -- "optional" --> MOE
```
**Sources:** [model/model_vlm.py:36-43](), [trainer/trainer_utils.py:66-68](), [model/model_minimind.py:151](), [model/model_minimind.py:228-232]()

---

## Technical Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DDP** | Distributed Data Parallel. Used for multi-GPU training. | [trainer/trainer_utils.py:46-53]() |
| **RoPE** | Rotary Positional Embeddings. Used in the attention mechanism. | [model/model_minimind.py:62-84]() |
| **RMSNorm** | Root Mean Square Layer Normalization. | [model/model_minimind.py:50-60]() |
| **KV Cache** | Key-Value Cache used to speed up autoregressive generation. | [model/model_minimind.py:120-123]() |
| **Flash Attention** | An optimized attention implementation for faster training/inference. | [model/model_minimind.py:109-110]() |
| **YaRN** | Yet another RoPE extensioN. Scaling method for long context. | [model/model_minimind.py:64-73]() |

**Sources:** [model/model_minimind.py:32-39](), [model/model_minimind.py:50-125](), [trainer/trainer_utils.py:46-53]()