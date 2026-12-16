<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 2 System Architecture · fetched 2026-11-26 -->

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

