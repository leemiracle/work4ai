<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 3 HunyuanVideo System · fetched 2026-11-22 -->

# HunyuanVideo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/hyvideo/constants.py](eval/HunyuanVideo/hyvideo/constants.py)
- [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py](eval/HunyuanVideo/hyvideo/text_encoder/__init__.py)
- [eval/HunyuanVideo/hyvideo/utils/data_utils.py](eval/HunyuanVideo/hyvideo/utils/data_utils.py)

</details>



This document provides comprehensive documentation of the HunyuanVideo video generation system, which integrates XAttention for efficient long-context video processing. The system implements a complete video generation pipeline including text encoding, diffusion modeling, and attention optimization.

For details about the core XAttention framework that powers the attention mechanisms, see [XAttention Framework](#2). For specific evaluation procedures and benchmarks, see [HunyuanVideo Evaluation](#4.2).

## System Overview

HunyuanVideo is a transformer-based video generation system that leverages multiple text encoders and a diffusion pipeline to generate videos from text prompts or images. The system is designed to handle long sequences efficiently by integrating XAttention's block sparse attention mechanism.

```mermaid
graph TD
    subgraph "Input Processing"
        TEXT_INPUT["Text Prompts"]
        IMG_INPUT["Image Input"] 
        TEMPLATES["Prompt Templates"]
    end
    
    subgraph "Text Encoding Pipeline"
        CLIP_ENC["CLIPTextModel"]
        LLM_ENC["LlavaForConditionalGeneration"]
        TOKENIZERS["Tokenizers"]
        TEXT_PROJECTION["Text Projection"]
    end
    
    subgraph "Core Generation"
        DIFFUSION["Diffusion Pipeline"]
        VAE["3D VAE (884-16c-hy)"]
        TRANSFORMER["Transformer Model"]
    end
    
    subgraph "Attention Layer"
        XATTN["XAttention Integration"]
        FLASH_ATTN["Flash Attention"]
        VANILLA_ATTN["Vanilla Attention"]
    end
    
    subgraph "Output"
        VIDEO_OUTPUT["Generated Video"]
        GRADIO_UI["Gradio Interface"]
    end
    
    TEXT_INPUT --> TEMPLATES
    IMG_INPUT --> TEMPLATES
    TEMPLATES --> CLIP_ENC
    TEMPLATES --> LLM_ENC
    CLIP_ENC --> TOKENIZERS
    LLM_ENC --> TOKENIZERS
    TOKENIZERS --> TEXT_PROJECTION
    
    TEXT_PROJECTION --> DIFFUSION
    DIFFUSION --> VAE
    DIFFUSION --> TRANSFORMER
    
    TRANSFORMER --> XATTN
    TRANSFORMER --> FLASH_ATTN
    TRANSFORMER --> VANILLA_ATTN
    
    VAE --> VIDEO_OUTPUT
    VIDEO_OUTPUT --> GRADIO_UI
```

Sources: [eval/HunyuanVideo/hyvideo/constants.py:1-91](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:1-360]()

## Core Components

### Text Encoding System

The system employs a dual text encoder architecture supporting both CLIP and LLM-based text encoding:

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| CLIP Encoder | `CLIPTextModel` | Short text understanding |
| LLM Encoder | `LlavaForConditionalGeneration` | Long-form text comprehension |
| Tokenizers | `CLIPTokenizer`, `AutoTokenizer` | Text tokenization |
| Text Encoder Wrapper | `TextEncoder` | Unified interface |

The `TextEncoder` class provides a unified interface for both encoder types:

```mermaid
graph LR
    subgraph "TextEncoder Class"
        INIT["__init__()"]
        TEXT2TOKENS["text2tokens()"]
        ENCODE["encode()"]
        FORWARD["forward()"]
    end
    
    subgraph "Encoder Backends"
        CLIP["CLIPTextModel"]
        LLM["LlavaForConditionalGeneration.language_model.model"]
    end
    
    subgraph "Tokenizer Backends"
        CLIP_TOK["CLIPTokenizer"]
        LLM_TOK["AutoTokenizer"]
    end
    
    INIT --> CLIP
    INIT --> LLM
    INIT --> CLIP_TOK
    INIT --> LLM_TOK
    
    TEXT2TOKENS --> CLIP_TOK
    TEXT2TOKENS --> LLM_TOK
    
    ENCODE --> CLIP
    ENCODE --> LLM
    
    FORWARD --> TEXT2TOKENS
    FORWARD --> ENCODE
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:104-360]()

### Configuration System

The system uses a centralized configuration approach with constants defined in `constants.py`:

| Constant Group | Key Constants | Purpose |
|----------------|---------------|---------|
| Model Paths | `MODEL_BASE`, `VAE_PATH`, `TEXT_ENCODER_PATH` | Model loading |
| Precision | `PRECISIONS`, `PRECISION_TO_TYPE` | Data type configuration |
| Templates | `PROMPT_TEMPLATE`, `PROMPT_TEMPLATE_ENCODE` | Text formatting |
| Data Types | `DATA_TYPE`, `NORMALIZATION_TYPE` | Processing configuration |

Sources: [eval/HunyuanVideo/hyvideo/constants.py:19-91]()

### Model Architecture Constants

```mermaid
graph TD
    subgraph "Precision Configuration"
        PRECISION_TYPES["PRECISIONS: fp32, fp16, bf16"]
        PRECISION_MAP["PRECISION_TO_TYPE mapping"]
    end
    
    subgraph "Model Paths"
        MODEL_BASE["MODEL_BASE environment variable"]
        VAE_PATH["VAE_PATH: 884-16c-hy"]
        TEXT_ENC_PATH["TEXT_ENCODER_PATH: clipL, llm"]
        TOK_PATH["TOKENIZER_PATH: clipL, llm"]
    end
    
    subgraph "Processing Constants"
        DATA_TYPES["DATA_TYPE: image, video, image_video"]
        NORM_TYPES["NORMALIZATION_TYPE: layer, rms"]
        ACTIVATION_TYPES["ACTIVATION_TYPE: relu, silu, gelu, gelu_tanh"]
    end
    
    PRECISION_TYPES --> PRECISION_MAP
    MODEL_BASE --> VAE_PATH
    MODEL_BASE --> TEXT_ENC_PATH
    MODEL_BASE --> TOK_PATH
```

Sources: [eval/HunyuanVideo/hyvideo/constants.py:19-91]()

## Text Processing Pipeline

### Prompt Template System

The system uses structured prompt templates for different data types:

```mermaid
graph LR
    subgraph "Prompt Templates"
        IMG_TEMPLATE["PROMPT_TEMPLATE_ENCODE"]
        VID_TEMPLATE["PROMPT_TEMPLATE_ENCODE_VIDEO"]
    end
    
    subgraph "Template Structure"
        SYSTEM_HEADER["system header"]
        INSTRUCTION["instruction text"]
        USER_HEADER["user header"]
        PLACEHOLDER["text placeholder {}"]
    end
    
    subgraph "Template Application"
        APPLY_FUNC["apply_text_to_template()"]
        TEXT2TOKENS["text2tokens()"]
    end
    
    IMG_TEMPLATE --> SYSTEM_HEADER
    VID_TEMPLATE --> SYSTEM_HEADER
    SYSTEM_HEADER --> INSTRUCTION
    INSTRUCTION --> USER_HEADER
    USER_HEADER --> PLACEHOLDER
    
    PLACEHOLDER --> APPLY_FUNC
    APPLY_FUNC --> TEXT2TOKENS
```

The templates include specific instructions for image and video description:
- Image template: Focus on "color, shape, size, texture, quantity, text, spatial relationships"
- Video template: Additional focus on "actions, events, behaviors temporal relationships, physical movement changes"

Sources: [eval/HunyuanVideo/hyvideo/constants.py:33-59](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:219-271]()

### Text Encoder Loading and Configuration

The `load_text_encoder()` and `load_tokenizer()` functions provide standardized loading:

```mermaid
graph TD
    subgraph "Loading Functions"
        LOAD_ENC["load_text_encoder()"]
        LOAD_TOK["load_tokenizer()"]
    end
    
    subgraph "Encoder Selection"
        CLIP_BRANCH["text_encoder_type == 'clipL'"]
        LLM_BRANCH["text_encoder_type == 'llm'"]
    end
    
    subgraph "Model Initialization"
        CLIP_MODEL["CLIPTextModel.from_pretrained()"]
        LLM_MODEL["LlavaForConditionalGeneration.from_pretrained()"]
        FINAL_NORM["final_layer_norm assignment"]
    end
    
    subgraph "Configuration"
        PRECISION["dtype conversion"]
        REQUIRES_GRAD["requires_grad_(False)"]
        DEVICE["device placement"]
    end
    
    LOAD_ENC --> CLIP_BRANCH
    LOAD_ENC --> LLM_BRANCH
    CLIP_BRANCH --> CLIP_MODEL
    LLM_BRANCH --> LLM_MODEL
    
    CLIP_MODEL --> FINAL_NORM
    LLM_MODEL --> FINAL_NORM
    FINAL_NORM --> PRECISION
    PRECISION --> REQUIRES_GRAD
    REQUIRES_GRAD --> DEVICE
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:20-77]()

## Data Processing Utilities

The system includes utility functions for data alignment and processing:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `align_to()` | Align dimensions to specified boundaries | `math.ceil(value / alignment) * alignment` |

Sources: [eval/HunyuanVideo/hyvideo/utils/data_utils.py:5-16]()

## Integration Points

### XAttention Integration

HunyuanVideo integrates with the XAttention framework through its transformer attention layers, enabling efficient processing of long video sequences. The integration allows switching between different attention mechanisms:

- XAttention for memory-efficient sparse attention
- Flash Attention for optimized dense attention  
- Vanilla PyTorch attention as fallback

### Model Output Format

The `TextEncoderModelOutput` dataclass standardizes text encoder outputs:

```mermaid
graph LR
    subgraph "TextEncoderModelOutput"
        HIDDEN_STATE["hidden_state: FloatTensor"]
        ATTENTION_MASK["attention_mask: LongTensor"]
        HIDDEN_STATES_LIST["hidden_states_list: Tuple"]
        TEXT_OUTPUTS["text_outputs: list"]
    end
    
    subgraph "Usage Context"
        ENCODE_FUNC["TextEncoder.encode()"]
        FORWARD_FUNC["TextEncoder.forward()"]
    end
    
    ENCODE_FUNC --> HIDDEN_STATE
    ENCODE_FUNC --> ATTENTION_MASK
    FORWARD_FUNC --> HIDDEN_STATE
    FORWARD_FUNC --> ATTENTION_MASK
```

Sources: [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:80-102](), [eval/HunyuanVideo/hyvideo/text_encoder/__init__.py:336-340]()

---

