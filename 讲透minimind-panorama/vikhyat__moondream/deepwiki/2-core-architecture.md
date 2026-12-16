<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 2 Core Architecture · fetched 2026-11-26 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/config/config_md05.json](moondream/config/config_md05.json)
- [moondream/config/config_md2.json](moondream/config/config_md2.json)
- [moondream/torch/config.py](moondream/torch/config.py)
- [moondream/torch/moondream.py](moondream/torch/moondream.py)
- [moondream/torch/sample.py](moondream/torch/sample.py)

</details>



This document provides an overview of the core architectural components that make up the Moondream vision-language model system. It covers the primary system structure, component relationships, and key interfaces that enable multimodal capabilities.

For detailed implementation of individual components, see [MoondreamModel](#2.1), [Vision Processing](#2.2), [Text Processing](#2.3), and [Region and Coordinate Processing](#2.4). For configuration management, see [Configuration System](#2.6). For weight loading and model serialization, see [Weight Management](#2.5).

## System Overview

The Moondream architecture is built around the central `MoondreamModel` class, which orchestrates three main processing subsystems: vision encoding, text processing, and spatial region understanding. The system supports multiple interaction modes including image captioning, visual question answering, object detection, spatial pointing, and gaze detection.

**Core Architecture Components**
```mermaid
graph TB
    subgraph "Core Model Layer"
        MM["MoondreamModel"]
        KVC["KVCache"]
        EI["EncodedImage"]
    end
    
    subgraph "Processing Subsystems"
        VISION["Vision Processing"]
        TEXT["Text Processing"] 
        REGION["Region Processing"]
    end
    
    subgraph "Configuration System"
        MC["MoondreamConfig"]
        TC["TextConfig"]
        VC["VisionConfig"]
        RC["RegionConfig"]
        TKC["TokenizerConfig"]
    end
    
    subgraph "External Interfaces"
        TOK["Tokenizer"]
        WEIGHTS["Weight Loading"]
        LORA["LoRA Variants"]
    end
    
    MM --> VISION
    MM --> TEXT
    MM --> REGION
    MM --> KVC
    MM --> EI
    
    MC --> TC
    MC --> VC
    MC --> RC
    MC --> TKC
    
    MC --> MM
    TOK --> MM
    WEIGHTS --> MM
    LORA --> MM
    
    VISION --> VC
    TEXT --> TC
    REGION --> RC
```

Sources: [moondream/torch/moondream.py:81-151](), [moondream/torch/config.py:68-95]()

## Core Model Implementation

The `MoondreamModel` class serves as the primary orchestrator, implementing the complete multimodal pipeline. It manages three distinct neural network subsystems and provides unified interfaces for different interaction modes.

**MoondreamModel Class Structure**
```mermaid
graph TB
    subgraph "MoondreamModel Methods"
        INIT["__init__"]
        COMPILE["compile"]
        SETUP["_setup_caches"]
    end
    
    subgraph "Vision Methods"
        VIS_ENC["_vis_enc"]
        VIS_PROJ["_vis_proj"] 
        RUN_VIS["_run_vision_encoder"]
        ENC_IMG["encode_image"]
    end
    
    subgraph "Text Generation Methods"
        PREFILL["_prefill"]
        DECODE_TOK["_decode_one_tok"]
        GEN_ANSWER["_generate_answer"]
        GEN_REASON["_generate_reasoning"]
        PREFILL_PROMPT["_prefill_prompt"]
    end
    
    subgraph "Public API Methods"
        QUERY["query"]
        CAPTION["caption"]
        DETECT["detect"]
        POINT["point"]
        DETECT_GAZE["detect_gaze"]
    end
    
    subgraph "Region Processing Methods"
        GEN_POINTS["_generate_points"]
        DETECT_GAZE_INT["_detect_gaze"]
    end
    
    INIT --> VIS_ENC
    INIT --> TEXT
    INIT --> REGION
    INIT --> SETUP
    
    ENC_IMG --> RUN_VIS
    RUN_VIS --> VIS_ENC
    RUN_VIS --> VIS_PROJ
    
    QUERY --> PREFILL_PROMPT
    QUERY --> GEN_ANSWER
    QUERY --> GEN_REASON
    
    DETECT --> GEN_POINTS
    POINT --> GEN_POINTS
    DETECT_GAZE --> DETECT_GAZE_INT
    
    CAPTION --> GEN_ANSWER
```

Sources: [moondream/torch/moondream.py:81-987]()

## Processing Pipeline Data Flow

The system processes multimodal inputs through a coordinated pipeline that transforms images and text into shared representational spaces before generating responses.

**Data Flow Through Processing Pipeline**
```mermaid
graph LR
    subgraph "Input Layer"
        IMG["PIL.Image"]
        TEXT_INPUT["Text Prompt"]
        SPATIAL["SpatialRefs"]
    end
    
    subgraph "Vision Pipeline"
        PREP_CROPS["prepare_crops"]
        VIS_ENC_FUNC["vision_encoder"]
        VIS_PROJ_FUNC["vision_projection"]
        RECONSTRUCT["reconstruct_from_crops"]
    end
    
    subgraph "Text Pipeline"  
        TEXT_ENC["text_encoder"]
        TEXT_DEC["text_decoder"]
        LM_HEAD["lm_head"]
        TOKENIZER["Tokenizer"]
    end
    
    subgraph "Region Pipeline"
        ENC_COORD["encode_coordinate"]
        DEC_COORD["decode_coordinate"]
        ENC_SIZE["encode_size"]
        DEC_SIZE["decode_size"]
        ENC_SPATIAL["encode_spatial_refs"]
    end
    
    subgraph "Output Generation"
        LOGITS["Logits"]
        SAMPLING["Sampling"]
        RESPONSE["Response"]
    end
    
    IMG --> PREP_CROPS
    PREP_CROPS --> VIS_ENC_FUNC
    VIS_ENC_FUNC --> RECONSTRUCT
    RECONSTRUCT --> VIS_PROJ_FUNC
    
    TEXT_INPUT --> TOKENIZER
    TOKENIZER --> TEXT_ENC
    TEXT_ENC --> TEXT_DEC
    
    SPATIAL --> ENC_SPATIAL
    ENC_SPATIAL --> ENC_COORD
    ENC_SPATIAL --> ENC_SIZE
    
    VIS_PROJ_FUNC --> TEXT_DEC
    TEXT_DEC --> LM_HEAD
    LM_HEAD --> LOGITS
    LOGITS --> SAMPLING
    SAMPLING --> RESPONSE
    
    TEXT_DEC --> DEC_COORD
    TEXT_DEC --> DEC_SIZE
```

Sources: [moondream/torch/moondream.py:206-269](), [moondream/torch/moondream.py:280-432]()

## Configuration Architecture

The configuration system uses a hierarchical structure with dedicated config classes for each subsystem. This allows independent scaling and modification of different components while maintaining system coherence.

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `MoondreamConfig` | Root configuration container | Combines all subsystem configs |
| `TextConfig` | Text processing parameters | `dim`, `n_layers`, `vocab_size`, `max_context` |
| `VisionConfig` | Vision encoding parameters | `enc_dim`, `crop_size`, `max_crops`, `proj_out_dim` |
| `RegionConfig` | Spatial processing parameters | `coord_feat_dim`, `size_feat_dim`, `inner_dim` |
| `TokenizerConfig` | Token definitions and templates | `bos_id`, `eos_id`, `templates` |

Sources: [moondream/torch/config.py:1-95]()

## Key System Interfaces

The system exposes several primary interfaces that correspond to different vision-language tasks:

**Task-Specific Method Interfaces**
```mermaid
graph TB
    subgraph "Image Understanding"
        ENC_IMG_INT["encode_image(image, settings)"]
        CAPTION_INT["caption(image, length, stream, settings)"]
    end
    
    subgraph "Visual Question Answering"
        QUERY_INT["query(image, question, reasoning, spatial_refs, stream, settings)"]
    end
    
    subgraph "Spatial Understanding"
        DETECT_INT["detect(image, object, settings)"]
        POINT_INT["point(image, object, settings)"] 
        GAZE_INT["detect_gaze(image, eye, face, unstable_settings)"]
    end
    
    subgraph "Supporting Components"
        LOAD_ENC["load_encoded_image(encoded_image)"]
        APPLY_TOP_P["_apply_top_p(probs, top_p)"]
        COMPILE_INT["compile()"]
    end
    
    ENC_IMG_INT --> CAPTION_INT
    ENC_IMG_INT --> QUERY_INT
    ENC_IMG_INT --> DETECT_INT
    ENC_IMG_INT --> POINT_INT
    ENC_IMG_INT --> GAZE_INT
    
    LOAD_ENC --> QUERY_INT
    LOAD_ENC --> CAPTION_INT
    LOAD_ENC --> DETECT_INT
    LOAD_ENC --> POINT_INT
```

Sources: [moondream/torch/moondream.py:230-269](), [moondream/torch/moondream.py:541-619](), [moondream/torch/moondream.py:625-651](), [moondream/torch/moondream.py:735-829]()

## Caching and Performance Architecture

The system implements sophisticated caching mechanisms to optimize repeated operations and support efficient inference patterns. The `KVCache` system maintains attention states across generation steps, while the `EncodedImage` structure enables reuse of expensive vision encoding computations.

**Caching System Structure**
```mermaid
graph TB
    subgraph "KVCache Components"
        KC["k_cache"]
        VC["v_cache"] 
        UPDATE["update(pos_ids, k, v)"]
    end
    
    subgraph "EncodedImage Structure"
        POS["pos: int"]
        CACHES["caches: List[Tuple[Tensor, Tensor]]"]
    end
    
    subgraph "Cache Management"
        SETUP_CACHES["_setup_caches()"]
        LOAD_ENC_IMG["load_encoded_image()"]
    end
    
    KC --> UPDATE
    VC --> UPDATE
    
    POS --> LOAD_ENC_IMG
    CACHES --> LOAD_ENC_IMG
    
    SETUP_CACHES --> KC
    SETUP_CACHES --> VC
```

Sources: [moondream/torch/moondream.py:56-79](), [moondream/torch/moondream.py:152-163](), [moondream/torch/moondream.py:620-624]()

---

