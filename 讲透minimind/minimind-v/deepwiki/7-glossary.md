<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 7 Glossary · fetched 2026-11-26 -->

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