# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the moondream repository, a vision-language model system designed for multimodal AI tasks. This overview covers the system's purpose, core capabilities, architectural components, and model variants. For detailed information about specific components, see the Core Architecture section ([2](#2)). For usage examples and practical applications, see Usage Examples ([4](#4)). For model evaluation and performance benchmarking, see Model Evaluation ([5](#5)).

## System Overview

Moondream is a highly efficient open-source vision-language model that combines image understanding capabilities with text generation in a compact architecture. The system is designed to run efficiently across diverse hardware platforms, from edge devices to cloud infrastructure.

**Core Capabilities:**
- Image captioning and description
- Visual question answering (VQA)  
- Object detection and spatial reasoning
- Coordinate-based pointing and region understanding
- Document and chart analysis
- Real-time video processing

**Model Variants:**
- **Moondream 2B**: 2 billion parameter model for general-purpose tasks
- **Moondream 0.5B**: 500 million parameter model optimized for edge deployment

Sources: [README.md:16-21]()

## System Architecture Overview

The moondream system consists of several interconnected components that work together to process multimodal inputs and generate appropriate outputs.

**Core System Architecture**

```mermaid
graph TB
    subgraph "Core Model System"
        MM["MoondreamModel"]
        MM --> VE["Vision Encoder"]
        MM --> TE["Text Encoder/Decoder"] 
        MM --> RE["Region Processor"]
    end
    
    subgraph "Configuration Management"
        CONFIG["MoondreamConfig"]
        WEIGHTS["Weight Loading System"]
        CONFIG --> TEXTCONF["TextConfig"]
        CONFIG --> VISIONCONF["VisionConfig"]
        CONFIG --> REGIONCONF["RegionConfig"]
    end
    
    subgraph "User Interfaces"
        CLI["sample.py CLI"]
        GRADIO["Gradio Web Demos"]
        VIDEO["Video Applications"]
        HF["HfMoondream Wrapper"]
    end
    
    subgraph "Evaluation & Training"
        EVAL["Evaluation Suite"]
        FINETUNE["Finetuning System"]
    end
    
    CONFIG --> MM
    WEIGHTS --> MM
    CLI --> MM
    GRADIO --> MM
    VIDEO --> MM
    HF --> MM
    EVAL --> MM
    FINETUNE --> MM
    
    MM --> ENCODE["encode_image()"]
    MM --> QUERY["query()"]
    MM --> DETECT["detect()"]
    MM --> POINT["point()"]
    MM --> CAPTION["caption()"]
```

Sources: Based on system diagrams and architectural analysis

## Data Flow and Processing Pipeline

The following diagram illustrates how data flows through the system during typical multimodal inference operations.

**Multimodal Processing Pipeline**

```mermaid
graph LR
    subgraph "Input Processing"
        IMG["Input Image"]
        TEXT["Text Prompt"]
        IMG --> PREPROCESS["Image Preprocessing"]
        PREPROCESS --> CROP["overlap_crop_image()"]
        CROP --> PATCHES["Image Patches"]
    end
    
    subgraph "Core Processing"
        PATCHES --> VISIONENC["Vision Encoder"]
        TEXT --> TEXTENC["Text Encoder"]
        VISIONENC --> VISIONPROJ["Vision Projection"]
        TEXTENC --> TEXTDEC["Text Decoder"]
        VISIONPROJ --> FUSION["Multimodal Fusion"]
        TEXTDEC --> FUSION
    end
    
    subgraph "Output Generation"
        FUSION --> GENERATION["Text Generation"]
        FUSION --> DETECTION["Object Detection"]
        FUSION --> POINTING["Spatial Pointing"]
        GENERATION --> ANSWER["Text Answer"]
        DETECTION --> BBOX["Bounding Boxes"]
        POINTING --> COORDS["Coordinates"]
    end
    
    subgraph "Task Modes"
        CAPTION["Caption Mode"]
        QA["Q&A Mode"]
        DETECT["Detect Mode"]
        POINT["Point Mode"]
    end
    
    FUSION --> CAPTION
    FUSION --> QA
    FUSION --> DETECT
    FUSION --> POINT
```

Sources: Based on architectural analysis and processing component relationships

## Component Overview

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| **Core Model** | Primary inference engine | `MoondreamModel`, `encode_image()`, `query()` |
| **Vision Processing** | Image understanding and encoding | Vision encoder, `overlap_crop_image()` |
| **Text Processing** | Language modeling and generation | Text encoder/decoder, transformer blocks |
| **Region Processing** | Spatial reasoning and coordinates | Region encoder, coordinate transformations |
| **Configuration** | Model setup and parameters | `MoondreamConfig`, variant-specific configs |
| **User Interfaces** | Application frontends | `sample.py`, Gradio demos, video apps |
| **Evaluation** | Performance testing | VQA benchmarks, COCO evaluation, scoring utilities |
| **Training** | Model adaptation | Finetuning systems, dataset loaders |

## Key System Capabilities

**Vision-Language Understanding:**
- Process images with text prompts for contextual understanding
- Generate natural language descriptions of visual content
- Answer questions about image content and spatial relationships

**Object Detection and Spatial Reasoning:**
- Detect and localize objects within images
- Provide coordinate-based pointing to specific regions
- Understand spatial relationships and references

**Multimodal Evaluation:**
- Comprehensive benchmark testing across VQA datasets
- Performance measurement on document understanding tasks
- Object detection accuracy assessment using COCO metrics

**Flexible Deployment:**
- Local inference capabilities via CLI and Python API
- Web-based demonstrations using Gradio interface
- HuggingFace transformers integration for broader ecosystem compatibility
- Video processing applications for real-time analysis

Sources: [README.md:1-30](), architectural component analysis

## Getting Started

To begin using moondream, users can choose from several entry points depending on their needs:

- **Command Line Usage**: See CLI documentation ([4.1](#4.1))
- **Web Interface**: See Gradio demos ([4.2](#4.2)) 
- **Python Integration**: See HuggingFace integration ([3.1](#3.1))
- **Custom Applications**: See video redaction example ([4.3](#4.3))
- **Model Evaluation**: See evaluation suite ([5](#5))
- **Model Customization**: See finetuning guides ([6](#6))

For detailed installation and setup instructions, refer to the project's Getting Started documentation.

Sources: [README.md:23-25]()

---

# Page: Core Architecture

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

# Page: MoondreamModel

# MoondreamModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/moondream.py](moondream/torch/moondream.py)
- [moondream/torch/sample.py](moondream/torch/sample.py)

</details>



The `MoondreamModel` class serves as the central interface for the Moondream vision-language model system. This document covers the core model class, its public methods, internal architecture, and the integration of vision, text, and region processing components. For detailed information about individual processing components, see [Vision Processing](#2.2), [Text Processing](#2.3), and [Region and Coordinate Processing](#2.4).

## Core Architecture

The `MoondreamModel` class in [moondream/torch/moondream.py:81-987]() orchestrates multiple neural network components to provide multimodal capabilities. It combines vision encoding, text processing, and spatial reasoning into a unified interface.

### Component Overview

```mermaid
graph TD
    MoondreamModel["MoondreamModel"] --> VisionSystem["vision (build_vision_model)"]
    MoondreamModel --> TextSystem["text (build_text_model)"]
    MoondreamModel --> RegionSystem["region (ModuleDict)"]
    MoondreamModel --> TokenizerComponent["tokenizer (Tokenizer)"]
    MoondreamModel --> ConfigComponent["config (MoondreamConfig)"]
    
    VisionSystem --> VisionEncoder["vision_encoder"]
    VisionSystem --> VisionProjection["vision_projection"]
    
    TextSystem --> TextEncoder["text_encoder"]
    TextSystem --> TextDecoder["text_decoder"]
    TextSystem --> LMHead["lm_head"]
    
    RegionSystem --> CoordEncoder["coord_encoder"]
    RegionSystem --> CoordDecoder["coord_decoder"]
    RegionSystem --> SizeEncoder["size_encoder"]
    RegionSystem --> SizeDecoder["size_decoder"]
    
    subgraph "KV Cache System"
        KVCache["KVCache modules"]
    end
    
    TextSystem --> KVCache
```

**Component Initialization Flow**

The model initializes its components in [moondream/torch/moondream.py:83-151]():

| Component | Initialization | Purpose |
|-----------|---------------|---------|
| `tokenizer` | `Tokenizer.from_pretrained("moondream/starmie-v1")` | Text tokenization |
| `vision` | `build_vision_model(config.vision, dtype)` | Image processing |
| `text` | `build_text_model(config.text, dtype)` | Language modeling |
| `region` | Custom `ModuleDict` with encoders/decoders | Spatial coordinate processing |

Sources: [moondream/torch/moondream.py:83-151]()

## Public Interface Methods

### Image Encoding

The `encode_image` method in [moondream/torch/moondream.py:230-268]() processes images into cached representations for efficient reuse across multiple queries:

```mermaid
graph LR
    ImageInput["PIL.Image"] --> PrepCrops["prepare_crops"]
    PrepCrops --> VisionEnc["_vis_enc"]
    VisionEnc --> VisionProj["_vis_proj"]
    VisionProj --> TextEnc["text_encoder (BOS)"]
    TextEnc --> Prefill["_prefill"]
    Prefill --> EncodedImage["EncodedImage(pos, caches)"]
```

**Key Features:**
- Supports both `PIL.Image` and `EncodedImage` inputs
- Returns `EncodedImage` dataclass with position and KV cache states
- Processes image through vision encoder, projection, and initial text encoding
- Enables efficient reuse for multiple queries on the same image

Sources: [moondream/torch/moondream.py:230-268]()

### Question Answering

The `query` method in [moondream/torch/moondream.py:541-618]() provides flexible question-answering capabilities:

**Method Signature and Options:**
- `image`: Optional image input (can be None for text-only queries)
- `question`: Required text question
- `reasoning`: Boolean to enable chain-of-thought reasoning
- `spatial_refs`: Optional spatial reference coordinates
- `stream`: Boolean for token streaming
- `settings`: Optional `TextSamplingSettings`

**Query Processing Flow:**
1. Encode image if provided via `encode_image()`
2. Load cached representations with `load_encoded_image()`
3. Construct prompt tokens using tokenizer templates
4. Generate response using `_generate_answer()` or `_generate_reasoning()`

Sources: [moondream/torch/moondream.py:541-618]()

### Object Detection and Pointing

The model provides two spatial understanding methods:

| Method | Purpose | Return Format | Implementation |
|--------|---------|---------------|----------------|
| `detect()` | Object detection with bounding boxes | `{"objects": [{"x_min", "y_min", "x_max", "y_max"}]}` | [moondream/torch/moondream.py:735-781]() |
| `point()` | Object pointing with center coordinates | `{"points": [{"x", "y"}]}` | [moondream/torch/moondream.py:783-829]() |

Both methods use the internal `_generate_points()` function in [moondream/torch/moondream.py:653-733]() which decodes spatial coordinates from the model's hidden states.

Sources: [moondream/torch/moondream.py:735-781](), [moondream/torch/moondream.py:783-829]()

### Caption Generation

The `caption` method in [moondream/torch/moondream.py:625-651]() generates image descriptions with configurable length:

- **Length options**: `"normal"`, `"short"`, `"long"`
- **Template-based**: Uses `config.tokenizer.templates["caption"]`
- **Streaming support**: Optional token-by-token generation

Sources: [moondream/torch/moondream.py:625-651]()

## Internal Processing Architecture

### Text Generation Pipeline

```mermaid
graph TB
    subgraph "Prompt Processing"
        PromptTokens["prompt_tokens"] --> PrefillPrompt["_prefill_prompt"]
        PrefillPrompt --> InitialLogits["logits_BV"]
        PrefillPrompt --> InitialHidden["hidden_BC"]
        PrefillPrompt --> NextToken["next_token"]
    end
    
    subgraph "Generation Loop"
        NextToken --> TokenCheck{"token == eos_id?"}
        TokenCheck -->|No| ProcessToken["Process Token"]
        ProcessToken --> CoordCheck{"token == coord_id?"}
        CoordCheck -->|Yes| DecodeCoord["decode_coordinate"]
        CoordCheck -->|No| TextEncoder["text_encoder"]
        DecodeCoord --> EncodeCoord["encode_coordinate"]
        EncodeCoord --> DecodeOneTok["_decode_one_tok"]
        TextEncoder --> DecodeOneTok
        DecodeOneTok --> Sampling["Temperature/Top-p Sampling"]
        Sampling --> NextToken
        TokenCheck -->|Yes| Complete["Generation Complete"]
    end
    
    subgraph "Output Processing"
        Complete --> DecodeTokens["tokenizer.decode"]
        Complete --> ExtractGrounding["Extract grounding info"]
    end
```

The generation process in [moondream/torch/moondream.py:323-432]() handles both regular text tokens and special coordinate tokens, enabling spatial reasoning capabilities.

Sources: [moondream/torch/moondream.py:323-432](), [moondream/torch/moondream.py:434-539]()

### KV Cache Management

The `KVCache` class in [moondream/torch/moondream.py:62-78]() provides efficient attention caching:

**Cache Structure:**
- `k_cache` and `v_cache` tensors with shape `(1, n_kv_heads, max_context, dim // n_heads)`
- Position-indexed updates via `update(pos_ids, k, v)`
- Persistent across multiple generations for the same image

**Cache Lifecycle:**
1. **Setup**: `_setup_caches()` in [moondream/torch/moondream.py:152-162]()
2. **Population**: During `encode_image()` prefill phase
3. **Reuse**: Loaded via `load_encoded_image()` for subsequent queries
4. **Updates**: Incremental updates during generation

Sources: [moondream/torch/moondream.py:62-78](), [moondream/torch/moondream.py:152-162]()

## Configuration and Settings

### Settings TypedDicts

The model defines several configuration interfaces:

| Setting Type | Fields | Purpose |
|-------------|---------|----------|
| `ImageEncodingSettings` | `variant` | Control image encoding behavior |
| `TextSamplingSettings` | `max_tokens`, `temperature`, `top_p`, `variant` | Text generation parameters |
| `ObjectSamplingSettings` | `max_objects`, `variant` | Object detection limits |

### Default Values

```python
DEFAULT_MAX_TOKENS = 768
DEFAULT_TEMPERATURE = 0.5
DEFAULT_TOP_P = 0.3
DEFAULT_MAX_OBJECTS = 50
```

Sources: [moondream/torch/moondream.py:26-53]()

## Compilation and Optimization

The `compile()` method in [moondream/torch/moondream.py:194-204]() applies PyTorch compilation optimizations:

- **Quantized layer unpacking**: Converts `QuantizedLinear` layers for compilation
- **Compiled methods**: `_vis_enc`, `_prefill`, `_decode_one_tok`
- **Compilation modes**: Full graph compilation with reduced overhead for decoding

Sources: [moondream/torch/moondream.py:194-204]()

## Specialized Features

### Gaze Detection

The `detect_gaze` method in [moondream/torch/moondream.py:884-973]() provides advanced gaze direction detection with two accuracy modes:

- **Standard mode**: Single detection from provided eye coordinates
- **High accuracy mode**: Multiple detections with outlier removal and averaging

### Spatial Reference Processing

The model supports spatial references in queries through:
- `SpatialRefs` type for coordinate input
- `encode_spatial_refs()` function for embedding spatial information
- Integration with coordinate and size tokens in prompts

Sources: [moondream/torch/moondream.py:884-973](), [moondream/torch/moondream.py:293-301]()

---

# Page: Vision Processing

# Vision Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [moondream/torch/hf_release.py](moondream/torch/hf_release.py)
- [moondream/torch/image_crops.py](moondream/torch/image_crops.py)
- [moondream/torch/vision.py](moondream/torch/vision.py)
- [requirements.txt](requirements.txt)
- [tests/test_image_crops.py](tests/test_image_crops.py)

</details>



## Purpose and Scope

This document covers the vision processing components of the Moondream architecture, which handle image preprocessing, feature extraction, and multimodal representation preparation. The vision processing system transforms input images into feature representations that can be consumed by the text processing components for multimodal understanding tasks.

For information about text processing and language modeling components, see [Text Processing](#2.3). For coordinate and spatial processing, see [Region and Coordinate Processing](#2.4).

## Vision Processing Pipeline Overview

The vision processing system implements a multi-stage pipeline that transforms input images into feature representations suitable for multimodal fusion:

```mermaid
graph TD
    InputImage["Input PIL Image"] --> PrepareCrops["prepare_crops()"]
    PrepareCrops --> OverlapCrops["overlap_crop_image()"]
    OverlapCrops --> GlobalCrop["Global Crop (Index 0)"]
    OverlapCrops --> LocalCrops["Local Overlapping Crops"]
    
    GlobalCrop --> CreatePatches1["create_patches()"]
    LocalCrops --> CreatePatches2["create_patches()"]
    
    CreatePatches1 --> VisionEncoder1["vision_encoder()"]
    CreatePatches2 --> VisionEncoder2["vision_encoder()"]
    
    VisionEncoder1 --> GlobalFeatures["Global Features"]
    VisionEncoder2 --> LocalFeatures["Local Features"]
    
    GlobalFeatures --> Reconstruct["reconstruct_from_crops()"]
    LocalFeatures --> Reconstruct
    
    Reconstruct --> ReconstructedFeatures["Reconstructed Feature Map"]
    GlobalFeatures --> VisionProjection["vision_projection()"]
    ReconstructedFeatures --> VisionProjection
    
    VisionProjection --> FinalFeatures["Final Vision Features"]
```

**Vision Processing Data Flow**

Sources: [moondream/torch/vision.py:25-41](), [moondream/torch/vision.py:64-74](), [moondream/torch/vision.py:77-89]()

## Image Preprocessing and Cropping Strategy

### Overlap Cropping Algorithm

The vision system uses an sophisticated overlap cropping strategy to handle high-resolution images while maintaining computational efficiency. The `overlap_crop_image` function implements a tiling approach with configurable overlap margins:

```mermaid
graph TB
    subgraph "Input Parameters"
        InputImg["Input Image (H×W×C)"]
        MaxCrops["max_crops"]
        OverlapMargin["overlap_margin"]
        BaseSize["base_size (378×378)"]
        PatchSize["patch_size (14)"]
    end
    
    subgraph "Tiling Calculation"
        SelectTiling["select_tiling()"]
        TilingLogic["Calculate optimal h_tiles × w_tiles"]
        AspectRatio["Consider aspect ratio constraints"]
    end
    
    subgraph "Crop Generation"
        GlobalResize["Global crop via resize"]
        LocalCrops["Overlapping local crops"]
        MarginHandling["Margin pixel calculations"]
    end
    
    subgraph "Output"
        CropsArray["crops array [n_crops, 378, 378, 3]"]
        TilingInfo["tiling tuple (h_tiles, w_tiles)"]
    end
    
    InputImg --> SelectTiling
    MaxCrops --> SelectTiling
    SelectTiling --> TilingLogic
    TilingLogic --> AspectRatio
    AspectRatio --> GlobalResize
    AspectRatio --> LocalCrops
    OverlapMargin --> MarginHandling
    MarginHandling --> LocalCrops
    
    GlobalResize --> CropsArray
    LocalCrops --> CropsArray
    TilingLogic --> TilingInfo
```

**Overlap Cropping Strategy Components**

The system supports two image processing backends:

| Backend | Library | Usage |
|---------|---------|-------|
| **Primary** | PyVIPS | High-performance image processing via `pyvips` |
| **Fallback** | PIL | Standard Python image processing when PyVIPS unavailable |

Key algorithms:

- **Tiling Selection**: The `select_tiling` function optimally distributes crops while respecting `max_crops` constraints and maintaining aspect ratios
- **Margin Calculation**: Overlap margins are specified in patch units and converted to pixels via `margin_pixels = patch_size * overlap_margin`
- **Reconstruction Support**: Crops maintain positional metadata enabling seamless reconstruction via `reconstruct_from_crops`

Sources: [moondream/torch/image_crops.py:58-167](), [moondream/torch/image_crops.py:17-50](), [moondream/torch/vision.py:25-41]()

### Image Preprocessing Pipeline

The `prepare_crops` function orchestrates the complete preprocessing pipeline:

```mermaid
graph LR
    PILImage["PIL Image"] --> Convert["Convert to RGB"]
    Convert --> NumpyArray["NumPy Array"]
    NumpyArray --> OverlapCrop["overlap_crop_image()"]
    OverlapCrop --> Transpose["Transpose (0,3,1,2)"]
    Transpose --> TorchTensor["PyTorch Tensor"]
    TorchTensor --> Normalize["Normalize to [-1,1]"]
    
    subgraph "Normalization Steps"
        Div255["÷ 255.0"]
        Sub05["- 0.5"] 
        Div05["÷ 0.5"]
        Div255 --> Sub05
        Sub05 --> Div05
    end
    
    Normalize --> Div255
    Div05 --> FinalTensor["Final Tensor (bfloat16)"]
```

**Image Preprocessing Steps**

Sources: [moondream/torch/vision.py:25-41]()

## Patch Creation and Tokenization

### Patch Extraction Algorithm

The `create_patches` function converts image crops into patch sequences suitable for transformer processing:

```mermaid
graph TD
    InputTensor["Input Tensor [B, C, H, W]"] --> Reshape1["Reshape to [B, C, H/P1, P1, W/P2, P2]"]
    Reshape1 --> Permute["Permute to [B, H/P1, W/P2, C, P1, P2]"]
    Permute --> Reshape2["Reshape to [B, (H/P1)×(W/P2), C×P1×P2]"]
    Reshape2 --> PatchSequence["Patch Sequence"]
    
    subgraph "Parameters"
        P1["P1 = patch_size"]
        P2["P2 = patch_size"] 
        GridSize["Grid Size = H/P1 × W/P2"]
        PatchDim["Patch Dim = C × P1 × P2"]
    end
```

**Patch Creation Process**

The patch creation process transforms spatial image data into sequential tokens:

- **Patch Size**: Configurable via `VisionConfig.enc_patch_size` (typically 14×14 pixels)
- **Grid Calculation**: Number of patches = `(H // patch_size) × (W // patch_size)`
- **Patch Dimension**: Each patch becomes a vector of size `channels × patch_size²`

Sources: [moondream/torch/vision.py:44-61]()

## Vision Encoder Architecture

### Transformer-Based Encoding

The `vision_encoder` function implements a standard Vision Transformer (ViT) architecture:

```mermaid
graph TD
    Patches["Patch Sequence [B, N, D]"] --> PatchEmb["patch_emb (Linear)"]
    PatchEmb --> AddPosEmb["+ pos_emb"]
    AddPosEmb --> TransformerBlocks["Transformer Blocks"]
    
    subgraph "Transformer Block (×enc_n_layers)"
        LayerNorm1["layer_norm(ln1)"]
        Attention["attn (Multi-Head)"]
        Add1["+ Residual"]
        LayerNorm2["layer_norm(ln2)"]
        MLP["mlp (Feed-Forward)"]
        Add2["+ Residual"]
        
        LayerNorm1 --> Attention
        Attention --> Add1
        Add1 --> LayerNorm2
        LayerNorm2 --> MLP
        MLP --> Add2
    end
    
    TransformerBlocks --> PostLN["post_ln (LayerNorm)"]
    PostLN --> EncodedFeatures["Encoded Features"]
```

**Vision Encoder Architecture**

### Model Components

The vision encoder consists of the following key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **`patch_emb`** | Projects patches to embedding dimension | `Linear(patch_dim, enc_dim)` |
| **`pos_emb`** | Learnable positional embeddings | `Parameter([1, num_patches, enc_dim])` |
| **`blocks`** | Transformer encoder layers | Count determined by `enc_n_layers` |
| **`post_ln`** | Final layer normalization | `LayerNorm(enc_dim)` |

Each transformer block contains:
- **Multi-head attention** with `enc_n_heads` heads
- **Feed-forward MLP** with hidden dimension `enc_ff_dim`
- **Residual connections** and layer normalization

Sources: [moondream/torch/vision.py:64-74](), [moondream/torch/vision.py:92-147]()

## Vision Projection and Feature Fusion

### Multi-Scale Feature Integration

The `vision_projection` function combines global and reconstructed local features:

```mermaid
graph TD
    GlobalFeatures["Global Features [N, D]"] --> Concat["torch.cat()"]
    ReconstructedFeatures["Reconstructed Features [729, D]"] --> Permute["Permute (2,0,1)"]
    Permute --> AdaptivePool["adaptive_avg_pool2d()"]
    AdaptivePool --> Reshape["Reshape to [729, enc_dim]"]
    Reshape --> Concat
    
    Concat --> CombinedFeatures["Combined Features [N, 2×D]"]
    CombinedFeatures --> ProjectionMLP["proj_mlp"]
    
    subgraph "Projection MLP"
        FC1["fc1: Linear(2×enc_dim, proj_inner_dim)"]
        FC2["fc2: Linear(proj_inner_dim, proj_out_dim)"]
        FC1 --> FC2
    end
    
    ProjectionMLP --> FinalFeatures["Final Vision Features"]
```

**Vision Projection Pipeline**

### Feature Dimensions

The projection system handles specific tensor dimensions:

- **Global Features**: Direct output from vision encoder
- **Reconstructed Features**: Spatially arranged as `(enc_n_layers × enc_n_layers)` grid
- **Combined Features**: Concatenation doubles the feature dimension
- **Final Output**: Projects to `proj_out_dim` for multimodal fusion

The `adaptive_avg_pool2d` operation includes MPS device compatibility handling for non-divisible input sizes.

Sources: [moondream/torch/vision.py:77-89](), [moondream/torch/vision.py:13-20]()

## Vision Model Construction

### Model Architecture Definition

The `build_vision_model` function constructs the complete vision processing module:

```mermaid
graph TB
    Config["VisionConfig"] --> Calculations["Calculate Dimensions"]
    
    subgraph "Dimension Calculations"
        PatchDim["patch_dim = patch_size² × in_channels"]
        GridSize["grid_size = crop_size ÷ patch_size"]
        NumPatches["num_patches = grid_size²"]
    end
    
    Calculations --> ModuleDict["nn.ModuleDict"]
    
    subgraph "Vision Module Components"
        PatchEmbedding["patch_emb: Linear"]
        TransformerBlocks["blocks: ModuleList"]
        PostLayerNorm["post_ln: LayerNorm"]
        ProjectionMLP["proj_mlp: ModuleDict"]
        PositionalEmbedding["pos_emb: Parameter"]
    end
    
    ModuleDict --> PatchEmbedding
    ModuleDict --> TransformerBlocks
    ModuleDict --> PostLayerNorm
    ModuleDict --> ProjectionMLP
    ModuleDict --> PositionalEmbedding
```

**Vision Model Construction Process**

### Configuration Parameters

The vision model construction uses the following `VisionConfig` parameters:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| **`enc_patch_size`** | Patch size in pixels | 14 |
| **`crop_size`** | Input crop dimensions | 378 |
| **`in_channels`** | Input image channels | 3 (RGB) |
| **`enc_dim`** | Encoder embedding dimension | Model-specific |
| **`enc_n_layers`** | Number of transformer layers | Model-specific |
| **`enc_n_heads`** | Multi-head attention heads | Model-specific |
| **`enc_ff_dim`** | Feed-forward hidden dimension | Model-specific |
| **`proj_inner_dim`** | Projection MLP hidden size | Model-specific |
| **`proj_out_dim`** | Final output dimension | Model-specific |

The model is constructed with specified `dtype` (typically `torch.bfloat16`) for memory efficiency.

Sources: [moondream/torch/vision.py:92-147]()

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/text.py](moondream/torch/text.py)

</details>



## Purpose and Scope

This document covers the text processing components of the Moondream system, which handle the natural language understanding and generation capabilities. The text processing system includes the text encoder for input embeddings, transformer-based attention mechanisms, text decoder blocks, and the language modeling head for generating output tokens.

For information about how text processing integrates with vision processing, see [Vision Processing](#2.2). For details about the overall model architecture, see [MoondreamModel](#2.1). For region and coordinate processing capabilities, see [Region and Coordinate Processing](#2.4).

## Text Model Architecture Overview

The text processing system follows a transformer-based architecture with several key components working together to process natural language inputs and generate outputs.

**Text Processing Pipeline**
```mermaid
graph TD
    INPUT["Input Token IDs"] --> EMBED["text_encoder()"]
    EMBED --> DECODER["text_decoder()"]
    DECODER --> LM["lm_head()"]
    LM --> OUTPUT["Output Logits"]
    
    subgraph "Decoder Block Components"
        LAYERNORM["layer_norm()"]
        ATTENTION["attn()"]
        MLP["mlp()"]
    end
    
    DECODER --> LAYERNORM
    LAYERNORM --> ATTENTION
    LAYERNORM --> MLP
    ATTENTION --> ADD["Residual Add"]
    MLP --> ADD
    ADD --> DECODER
    
    subgraph "Attention Details"
        QKV["qkv projection"]
        ROPE["apply_rotary_emb()"]
        SDPA["scaled_dot_product_attention"]
        PROJ["proj layer"]
    end
    
    ATTENTION --> QKV
    QKV --> ROPE
    ROPE --> SDPA
    SDPA --> PROJ
```

Sources: [moondream/torch/text.py:12-222]()

## Text Encoder

The text encoder converts input token IDs into embeddings that serve as the foundation for all subsequent text processing operations.

**Text Encoder Implementation**
```mermaid
graph LR
    TOKENS["input_ids"] --> EMBEDDING["F.embedding()"]
    WTE["w.wte weights"] --> EMBEDDING
    EMBEDDING --> EMBEDS["Token Embeddings"]
```

The `text_encoder` function performs a simple embedding lookup using PyTorch's `F.embedding` function. The embedding weights are stored in the `wte` (word token embeddings) parameter of the model.

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| Token Embedding | `text_encoder()` | Token IDs (long tensor) | Dense embeddings (float tensor) |
| Embedding Matrix | `w.wte` | Vocabulary size × embedding dimension | Learned parameters |

Sources: [moondream/torch/text.py:12-13]()

## Attention Mechanism

The attention mechanism is the core of the transformer architecture, implementing multi-head attention with several advanced features including rotary positional embeddings, grouped query attention, and LoRA support.

**Attention Architecture**
```mermaid
graph TD
    INPUT["x: input tensor"] --> QKV["w.qkv projection"]
    QKV --> SPLIT["Split into Q, K, V"]
    
    SPLIT --> Q["Query heads"]
    SPLIT --> K["Key heads"] 
    SPLIT --> V["Value heads"]
    
    Q --> ROPE_Q["apply_rotary_emb(q)"]
    K --> ROPE_K["apply_rotary_emb(k)"]
    
    ROPE_Q --> ATTENTION["F.scaled_dot_product_attention"]
    ROPE_K --> ATTENTION
    V --> ATTENTION
    
    FREQS["freqs_cis"] --> ROPE_Q
    FREQS --> ROPE_K
    MASK["attn_mask"] --> ATTENTION
    
    ATTENTION --> RESHAPE["Reshape output"]
    RESHAPE --> PROJ["w.proj"]
    PROJ --> OUTPUT["Attention output"]
    
    subgraph "Optional Components"
        CACHE["kv_cache.update()"]
        LORA["LoRA adaptation"]
    end
    
    K --> CACHE
    V --> CACHE
    PROJ --> LORA
```

The attention mechanism supports several key features:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Multi-head Attention | `n_heads` parameter | Parallel attention computation |
| Grouped Query Attention | `n_kv_heads` parameter | Efficient attention with shared K/V |
| Rotary Position Embedding | `apply_rotary_emb()` | Position-aware attention |
| KV Caching | `kv_cache.update()` | Efficient inference |
| LoRA Adaptation | Optional LoRA parameters | Fine-tuning support |

Sources: [moondream/torch/text.py:16-60](), [moondream/torch/text.py:63-99]()

## Text Decoder

The text decoder processes embeddings through multiple transformer blocks, each containing layer normalization, attention, and MLP components with residual connections.

**Decoder Block Flow**
```mermaid
graph TD
    INPUT["Input embeddings"] --> BLOCK0["Block 0"]
    BLOCK0 --> BLOCK1["Block 1"]
    BLOCK1 --> DOTS["..."]
    DOTS --> BLOCKN["Block N"]
    
    subgraph "Single Transformer Block"
        X["x"] --> LN["layer_norm(x, block.ln)"]
        LN --> ATTN["attn()"]
        LN --> MLP_FUNC["mlp()"]
        ATTN --> ADD["x + l_attn + l_mlp"]
        MLP_FUNC --> ADD
        X --> ADD
        ADD --> NEXT["Next block input"]
    end
    
    subgraph "LoRA Support"
        LORA_CHECK{"lora is not None?"}
        LORA_ATTN["attn_lora"]
        LORA_MLP["mlp_lora"]
    end
    
    ATTN --> LORA_CHECK
    MLP_FUNC --> LORA_CHECK
```

The decoder iterates through `config.n_layers` transformer blocks, where each block:

1. Applies layer normalization to the input
2. Computes attention using the normalized input
3. Computes MLP transformation using the normalized input  
4. Adds attention and MLP outputs to the original input (residual connection)

| Component | Function | Configuration |
|-----------|----------|---------------|
| Layer Normalization | `layer_norm()` | Applied before attention and MLP |
| Attention | `attn()` | Multi-head with rotary embeddings |
| MLP | `mlp()` | Two-layer feedforward network |
| Residual Connection | Element-wise addition | Preserves gradient flow |

Sources: [moondream/torch/text.py:128-160]()

## Language Modeling Head

The language modeling head converts the final hidden states into vocabulary logits for next-token prediction or text generation.

**LM Head Processing**
```mermaid
graph LR
    HIDDEN["hidden_BTC"] --> LAST["[:, -1, :]"]
    LAST --> POSTNORM["layer_norm(hidden_BC, w.post_ln)"]
    POSTNORM --> LMHEAD["w.lm_head(hidden_BC)"]
    LMHEAD --> LOGITS["Vocabulary logits"]
    
    subgraph "Alternative: Full Sequence"
        HIDDEN_FULL["hidden_BTC"] --> POSTNORM_FULL["layer_norm(hidden_BTC, w.post_ln)"]
        POSTNORM_FULL --> LMHEAD_FULL["w.lm_head(hidden_BTC)"]
        LMHEAD_FULL --> LOGITS_FULL["Full sequence logits"]
    end
```

Two variants of the language modeling head are implemented:

| Function | Input Processing | Output | Use Case |
|----------|------------------|--------|----------|
| `lm_head()` | Last token only `[:, -1, :]` | Single token logits | Autoregressive generation |
| `_lm_head()` | Full sequence | All token logits | Training/evaluation |

Both functions apply post-layer normalization before the final linear projection to vocabulary size.

Sources: [moondream/torch/text.py:163-173]()

## Model Construction

The `build_text_model` function constructs the complete text model architecture based on the provided configuration.

**Model Building Process**
```mermaid
graph TD
    CONFIG["TextConfig"] --> COMPUTE["Compute dimensions"]
    COMPUTE --> QKV_DIM["qkv_dim calculation"]
    COMPUTE --> LINEAR_CLS["Choose Linear class"]
    
    LINEAR_CLS --> QUANTIZED{"config.group_size?"}
    QUANTIZED -->|"Not None"| QUANT["QuantizedLinear"]
    QUANTIZED -->|"None"| STANDARD["nn.Linear"]
    
    BLOCKS["Create n_layers blocks"] --> ATTN_LAYERS["Attention layers"]
    BLOCKS --> MLP_LAYERS["MLP layers"]
    BLOCKS --> NORM_LAYERS["LayerNorm layers"]
    
    ATTN_LAYERS --> QKV["qkv projection"]
    ATTN_LAYERS --> PROJ["proj layer"]
    
    MLP_LAYERS --> FC1["fc1 layer"]
    MLP_LAYERS --> FC2["fc2 layer"]
    
    WTE["Word token embeddings"] --> EMBED_PARAM["nn.Parameter"]
    FREQS["Rotary frequencies"] --> BUFFER["register_buffer"]
    
    FINAL["ModuleDict assembly"] --> TEXT_MODEL["Complete text model"]
```

The model construction process:

1. **Dimension Calculation**: Computes QKV dimensions based on multi-head configuration
2. **Layer Selection**: Chooses between standard and quantized linear layers
3. **Block Creation**: Builds transformer blocks with attention and MLP components
4. **Parameter Initialization**: Sets up embedding weights and rotary frequency buffer
5. **Model Assembly**: Combines all components into a `nn.ModuleDict`

| Component | Configuration Parameter | Implementation |
|-----------|------------------------|----------------|
| Model Dimension | `config.dim` | Hidden state size |
| Attention Heads | `config.n_heads`, `config.n_kv_heads` | Multi-head attention |
| Layers | `config.n_layers` | Number of transformer blocks |
| Vocabulary | `config.vocab_size` | Output vocabulary size |
| Context Length | `config.max_context` | Maximum sequence length |
| Quantization | `config.group_size` | Optional weight quantization |

Sources: [moondream/torch/text.py:176-221]()

## Integration with Multimodal System

The text processing components integrate with the broader Moondream multimodal system through several key interfaces:

**System Integration Points**
```mermaid
graph LR
    subgraph "Vision System"
        VISION["Vision encoder"]
        VISION_PROJ["Vision projection"]
    end
    
    subgraph "Text System"
        TEXT_ENC["text_encoder()"]
        TEXT_DEC["text_decoder()"]
        LM_HEAD["lm_head()"]
    end
    
    subgraph "Multimodal Fusion"
        CONCAT["Concatenation"]
        CROSS_ATTN["Cross attention"]
    end
    
    VISION_PROJ --> CONCAT
    TEXT_ENC --> CONCAT
    CONCAT --> TEXT_DEC
    TEXT_DEC --> LM_HEAD
    
    CONFIG["TextConfig"] --> TEXT_ENC
    CONFIG --> TEXT_DEC
    CONFIG --> LM_HEAD
```

The text processing system receives:
- **Input tokens** from user queries and prompts
- **Vision embeddings** from the vision processing pipeline
- **Configuration parameters** defining model architecture

And produces:
- **Text embeddings** for multimodal fusion
- **Generated tokens** for natural language responses
- **Hidden states** for downstream tasks

Sources: [moondream/torch/text.py:12-222]()

---

# Page: Region and Coordinate Processing

# Region and Coordinate Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/region.py](moondream/torch/region.py)

</details>



This document covers the spatial reference encoding, coordinate transformations, and region-based understanding components of the Moondream system. The region processing module enables the model to understand and generate spatial information including point coordinates, bounding boxes, and size measurements within images.

For information about text processing capabilities, see [Text Processing](#2.3). For vision processing components, see [Vision Processing](#2.2).

## Overview

The region processing system converts between spatial coordinate representations and neural network hidden states, enabling the Moondream model to understand and generate spatial references in natural language. The system handles two primary spatial primitives: points (x, y coordinates) and rectangular regions (bounding boxes with x_min, y_min, x_max, y_max coordinates).

```mermaid
graph TD
    subgraph "Input Processing"
        SPATIAL["`SpatialRefs
        List of tuples`"] --> PARSE["`Parse References
        Points vs Boxes`"]
        PARSE --> COORDS["`Extract Coordinates
        Normalize to [0,1]`"]
        PARSE --> SIZES["`Extract Sizes
        Width/Height`"]
    end
    
    subgraph "Encoding Pipeline"
        COORDS --> FOURIER_COORD["`fourier_features()
        Coordinate Mapping`"]
        SIZES --> FOURIER_SIZE["`fourier_features()
        Size Mapping`"]
        FOURIER_COORD --> COORD_ENC["`encode_coordinate()
        MLP Encoding`"]
        FOURIER_SIZE --> SIZE_ENC["`encode_size()
        MLP Encoding`"]
    end
    
    subgraph "Model Integration"
        COORD_ENC --> HIDDEN["`Hidden States
        Text Model Input`"]
        SIZE_ENC --> HIDDEN
        HIDDEN --> TEXT_MODEL["`Text Model
        Processing`"]
    end
    
    subgraph "Decoding Pipeline"
        TEXT_MODEL --> DECODE_COORD["`decode_coordinate()
        Single Logit`"]
        TEXT_MODEL --> DECODE_SIZE["`decode_size()
        1024 Bins`"]
        DECODE_COORD --> COORD_OUT["`Coordinate
        Prediction`"]
        DECODE_SIZE --> SIZE_OUT["`Size Prediction
        Log-scale Bins`"]
    end
```

Sources: [moondream/torch/region.py:1-137]()

## Fourier Feature Encoding

The region processing system uses Fourier feature mapping to combat spectral bias in neural networks. Spectral bias refers to the tendency of neural networks to learn low-frequency functions more easily than high-frequency patterns.

```mermaid
graph LR
    INPUT["`Input Tensor x
    Coordinate Values`"] --> MULTIPLY["`Matrix Multiply
    2π * x @ w`"]
    MULTIPLY --> COS["`Cosine Transform
    cos(2π * x @ w)`"]
    MULTIPLY --> SIN["`Sine Transform
    sin(2π * x @ w)`"]
    COS --> CONCAT["`Concatenate
    [cos, sin]`"]
    SIN --> CONCAT
    CONCAT --> OUTPUT["`Fourier Features
    Higher Dimensional`"]
    
    FREQ_MATRIX["`Frequency Matrix w
    Learned Parameters`"] --> MULTIPLY
```

The `fourier_features()` function takes an input tensor and applies sinusoidal transformations using a learned frequency matrix. This explicit mapping to higher frequencies enables better learning of fine spatial details.

Sources: [moondream/torch/region.py:12-29]()

## Coordinate Processing

Individual coordinate values (x or y positions) are processed through a dedicated encoding and decoding pipeline that converts between normalized floating-point coordinates and hidden state representations.

### Coordinate Encoding

The `encode_coordinate()` function processes single coordinate values through the following steps:

1. Apply Fourier feature mapping using the coordinate frequency matrix
2. Pass through a coordinate encoder MLP to generate hidden states
3. Return encoded representation for text model input

### Coordinate Decoding  

The `decode_coordinate()` function converts text model hidden states back to coordinate predictions:

1. Take the final hidden state from the text model
2. Apply coordinate decoder MLP 
3. Output a single logit representing the predicted coordinate value

Sources: [moondream/torch/region.py:32-57]()

## Size Processing

The system handles width and height dimensions using a logarithmic binning approach with 1024 discrete bins per dimension.

### Size Encoding

The `encode_size()` function processes width and height values:

1. Apply Fourier feature mapping using the size frequency matrix  
2. Pass through size encoder MLP to generate hidden states
3. Return encoded representation for text model input

### Size Decoding

The `decode_size()` function uses logarithmic binning for size predictions:

| Property | Value |
|----------|--------|
| Number of bins | 1024 per dimension |
| Binning formula | `bin = (log2(size) + 10.0) / 10.0 * 1023.0` |
| Size recovery | `size = 2^((bin / 1023.0) * 10.0 - 10.0)` |
| Minimum size | 1/1024 (clamped) |
| Output shape | `(2, 1024)` for width and height |

Sources: [moondream/torch/region.py:60-93]()

## Spatial Reference Processing

The `encode_spatial_refs()` function handles lists of mixed spatial references, supporting both point coordinates and bounding box regions.

```mermaid
graph TD
    SPATIAL_REFS["`SpatialRefs Input
    List[Union[Point, Box]]`"] --> CHECK_LEN{"`Check Length
    len(ref) == 2?`"}
    
    CHECK_LEN -->|"Yes"| POINT["`Point Processing
    (x, y)`"]
    CHECK_LEN -->|"No"| BOX["`Box Processing
    (x_min, y_min, x_max, y_max)`"]
    
    POINT --> COORDS_LIST["`Coordinates List
    [x, y, ...]`"]
    
    BOX --> CENTER["`Calculate Center
    x_c = (x_min + x_max) / 2
    y_c = (y_min + y_max) / 2`"]
    CENTER --> DIMS["`Calculate Dimensions
    width = x_max - x_min
    height = y_max - y_min`"]
    CENTER --> COORDS_LIST
    DIMS --> SIZES_LIST["`Sizes List
    [[width, height], ...]`"]
    
    COORDS_LIST --> TENSOR_COORDS["`Convert to Tensor
    Reshape to (-1, 1)`"]
    SIZES_LIST --> TENSOR_SIZES["`Convert to Tensor
    Keep 2D Shape`"]
    
    TENSOR_COORDS --> ENC_COORDS["`encode_coordinate()
    Process All Coordinates`"]
    TENSOR_SIZES --> ENC_SIZES["`encode_size()
    Process All Sizes`"]
    
    ENC_COORDS --> RESULT["`Return Dictionary
    {'coords': tensor, 'sizes': tensor}`"]
    ENC_SIZES --> RESULT
```

### Processing Rules

The function handles different spatial reference types according to these rules:

| Input Type | Length | Processing |
|------------|--------|------------|
| Point | 2 elements | Extract (x, y) coordinates directly |
| Bounding Box | 4 elements | Convert to center point (x_c, y_c) and dimensions (width, height) |

### Output Format

The function returns a dictionary with the following structure:

```python
{
    "coords": torch.Tensor,  # Encoded coordinates for all references
    "sizes": torch.Tensor    # Encoded sizes (None if only points)
}
```

Sources: [moondream/torch/region.py:96-136]()

## Type Definitions

The module defines the `SpatialRefs` type alias to represent lists of spatial references:

```python
SpatialRefs = List[Union[Tuple[float, float], Tuple[float, float, float, float]]]
```

This type supports:
- **Points**: `Tuple[float, float]` representing (x, y) coordinates
- **Bounding Boxes**: `Tuple[float, float, float, float]` representing (x_min, y_min, x_max, y_max)

All coordinate values are expected to be normalized to the range [0, 1] relative to the image dimensions.

Sources: [moondream/torch/region.py:9]()

---

# Page: Weight Management

# Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/layers.py](moondream/torch/layers.py)
- [moondream/torch/rope.py](moondream/torch/rope.py)
- [moondream/torch/weights.py](moondream/torch/weights.py)

</details>



This document explains how the Moondream model manages its weights during loading, initialization, and quantization. It covers the internal mechanisms for loading weights from different file formats (SafeTensors and PyTorch), quantized layer implementations, and how weights are mapped to the model's architecture components.

For information about the overall architecture of the model, see [Core Architecture](#2), and for details about specific components like vision and text processing, refer to [Vision Processing](#2.2) and [Text Processing](#2.3) respectively.

## Weight Loading Process

Moondream provides a unified interface for loading weights from different file formats into the model. The primary entry point is the `load_weights_into_model` function, which handles both SafeTensors and PyTorch format files.

```mermaid
flowchart TD
    subgraph "Weight Loading Process"
        A["load_weights_into_model()"] -->|".safetensors"| B["load_weights_from_safetensors()"]
        A -->|".pt"| C["load_weights_from_pt()"]
        
        B -->|"use safetensors_open"| D["_load_weights()"]
        C -->|"prepare tensor dict"| D
        
        D --> E["Map tensors to model components"]
        E --> F["Make parameters contiguous"]
        F --> G["Optional: Apply quantization"]
        G --> H["Ready for inference"]
    end
```

Sources: [moondream/torch/weights.py:156-172]()

The loading process involves several steps:
1. Determining the file format based on file extension
2. Loading the weights using the appropriate format-specific function
3. Mapping the weights to the correct model components
4. Making all parameters contiguous for optimal performance
5. Optional quantization for memory efficiency

The system supports two primary weight file formats:
- **SafeTensors**: A safe serialization format that is memory-efficient
- **PyTorch**: Native PyTorch serialization format (`.pt` files)

Sources: [moondream/torch/weights.py:120-154]()

## Weight Structure and Mapping

The Moondream model architecture consists of three key components, each with its own set of weights organized using structured dataclasses:

```mermaid
flowchart LR
    subgraph "Model Weight Structure"
        M["MoondreamModel"] --> V["Vision Encoder/Projection"]
        M --> T["Text Model"]
        M --> R["Region Model"]
        
        V --> VB["Vision Blocks"]
        V --> VP["Projection Layers"]
        
        T --> TW["Word Embeddings (wte)"]
        T --> TB["Text Blocks"]
        T --> TL["LM Head"]
        
        R --> RC["Coordinate Encoder/Decoder"]
        R --> RS["Size Encoder/Decoder"]
        R --> RF["coord_features & size_features"]
    end
    
    subgraph "Weight Dataclasses"
        LW["LinearWeights"] --> LWW["weight"]
        LW --> LWB["bias"]
        
        MW["MLPWeights"] --> MFC1["fc1: LinearWeights"]
        MW --> MFC2["fc2: LinearWeights"]
        
        AW["AttentionWeights"] --> AWQKV["qkv: LinearWeights"]
        AW --> AWP["proj: LinearWeights"]
        
        LNW["LayerNormWeights"] --> LNWW["weight"]
        LNW --> LNWB["bias"]
    end
```

Sources: [moondream/torch/weights.py:30-118](), [moondream/torch/layers.py:28-167]()

### Weight Mapping Dictionary

The internal `_load_weights` function defines a comprehensive mapping between keys in the saved weights file and the corresponding model components. This mapping handles the translation between the serialized weight names and their destinations in the model architecture.

The mapping includes:
- Vision encoder components (patch embeddings, positional embeddings, normalization layers)
- Vision projection components (MLP layers)
- Text model components (token embeddings, LM head, normalization layers)
- Region model components (coordinate and size encoders/decoders)

For each block in both the vision and text models, the weights are mapped individually, including attention components (QKV, projection), MLP layers, and normalization layers. The region model's `coord_features` and `size_features` receive special handling with tensor transposition during loading.

Sources: [moondream/torch/weights.py:36-118]()

## Quantized Weight Management

Moondream supports quantized layers for memory-efficient inference through the `QuantizedLinear` class. This system uses 4-bit quantization with grouping to reduce memory usage while maintaining model performance.

### QuantizedLinear Architecture

```mermaid
flowchart TD
    subgraph "QuantizedLinear System"
        QL["QuantizedLinear"] --> QW["Quantized Weights"]
        QW --> QWP["packed: uint8 tensor"]
        QW --> QWS["scale: float tensor"]
        QW --> QWZ["zero_point: float tensor"]
        
        QL --> UNP["unpack() method"]
        UNP --> DQ["dequantize_tensor()"]
        DQ --> TQ["torchao quantize_()"]
        TQ --> I4["int4_weight_only(group_size=128)"]
        
        QL --> FWD["forward()"]
        FWD -->|"first call"| UNP
        FWD --> LIN["self.linear()"]
    end
```

The quantization process involves:
1. **Storage**: Weights stored as packed uint8 tensors with scale and zero-point
2. **Unpacking**: On first use, weights are dequantized back to bfloat16
3. **Quantization**: Re-quantized using torchao's int4_weight_only with 128-element groups
4. **Caching**: Maintains unpacked state to avoid repeated dequantization

Sources: [moondream/torch/layers.py:47-110]()

### Dequantization Process

```mermaid
flowchart LR
    subgraph "Dequantization Process"
        PW["Packed Weights (uint8)"] --> EX["Extract nibbles"]
        EX --> U4["Upper 4 bits"]
        EX --> L4["Lower 4 bits"]
        
        U4 --> SUB1["Subtract zero_point"]
        L4 --> SUB2["Subtract zero_point"]
        
        SUB1 --> MUL1["Multiply by scale"]
        SUB2 --> MUL2["Multiply by scale"]
        
        MUL1 --> RES["Reshape to original"]
        MUL2 --> RES
        RES --> BF16["Convert to bfloat16"]
    end
```

The `dequantize_tensor` function reconstructs full-precision weights from the quantized representation by extracting 4-bit values from packed uint8 storage and applying the stored scale and zero-point values.

Sources: [moondream/torch/layers.py:38-44]()

## Detailed Weight Loading Implementation

The weight loading system has several components that work together:

```mermaid
flowchart TD
    subgraph "Weight Loading Implementation"
        L["load_weights_into_model()"] --> F["Format Detection"]
        F -->|".safetensors"| S["safetensors_open() Context Manager"]
        F -->|".pt"| P["torch.load()"]
        
        S --> K["Get Tensor Keys"]
        P --> K
        
        K --> C["Check Key Format"]
        C -->|"Direct mapping possible"| D["Direct state_dict loading"]
        C -->|"Requires key translation"| W["_load_weights() Translation"]
        
        W --> M1["Map Vision Weights"]
        W --> M2["Map Text Weights"]
        W --> M3["Map Region Weights"]
        
        D --> CP["Copy Tensors"]
        M1 --> CP
        M2 --> CP
        M3 --> CP
        
        CP --> CT["Make Tensors Contiguous"]
        CT --> OPT["Optional Quantization"]
    end
```

Sources: [moondream/torch/weights.py:10-29](), [moondream/torch/weights.py:120-172]()

### SafeTensors Helper

The `safetensors_open` context manager simplifies interacting with SafeTensors files by wrapping the `safetensors.safe_open` function and adding convenience methods:

```python
@contextmanager
def safetensors_open(safetensors_file: str):
    """
    Simplify interfacing with safetensors files. Eliminates the need to ignore
    type errors when using the `safe_open` function.
    """
    with safetensors.safe_open(
        safetensors_file, framework="pt"
    ) as st:
        def get_tensor(name: str) -> torch.Tensor:
            return st.get_tensor(name)

        def get_keys() -> List[str]:
            return st.keys()

        get_tensor.keys = get_keys
        
        yield get_tensor
```

This wrapper provides:
- A clean interface to get tensors by name
- Access to the list of keys in the file
- Proper type hinting for better developer experience

Sources: [moondream/torch/weights.py:10-27]()

## Format Compatibility

Moondream's weight loading system handles different naming conventions between files, enabling compatibility with various weight formats.

### Key Normalization

The system implements two main strategies for key normalization:

1. **Direct State Dict Loading**: When weights follow the expected naming convention, they can be loaded directly using PyTorch's `load_state_dict` method
2. **Key Translation**: When weights use a different naming convention, the `_load_weights` function provides a mapping to translate between formats

The system detects the appropriate strategy by checking for the presence of specific key patterns in the weights file.

Sources: [moondream/torch/weights.py:124-137]()

### Weight Preparation

Before loading into the model:
- Weights are converted to float16 precision for memory efficiency
- For PyTorch files, keys containing `._orig_mod` are normalized to remove this suffix
- When using SafeTensors, a mapping is created to normalize keys between the file and the expected format

Sources: [moondream/torch/weights.py:120-151]()

## Weight Dataclasses and Utilities

Moondream uses structured dataclasses to organize weights and provide functional interfaces for layer operations:

### Core Weight Dataclasses

| Dataclass | Fields | Purpose |
|-----------|--------|---------|
| `LinearWeights` | `weight`, `bias` | Standard linear layer weights |
| `LayerNormWeights` | `weight`, `bias` | Layer normalization parameters |
| `MLPWeights` | `fc1`, `fc2`, `act` | Multi-layer perceptron with activation |
| `AttentionWeights` | `qkv`, `proj` | Self-attention mechanism weights |

### Functional Layer Operations

The system provides functional interfaces that operate on weight dataclasses:

```mermaid
flowchart LR
    subgraph "Functional Layer Operations"
        LIN["linear(x, LinearWeights)"] --> LINOUT["Linear transformation"]
        LN["layer_norm(x, LayerNormWeights)"] --> LNOUT["Normalized output"]
        MLP["mlp(x, MLPWeights, lora?)"] --> MLPOUT["MLP with optional LoRA"]
        ATT["attn(x, AttentionWeights, n_heads)"] --> ATTOUT["Self-attention output"]
        
        MLPOUT --> GELU["gelu_approx(x)"]
        ATTOUT --> SDPA["F.scaled_dot_product_attention"]
    end
```

The functional approach allows for:
- **Consistent interfaces**: All layers use the same pattern
- **LoRA support**: MLP function includes optional LoRA adaptations
- **Memory efficiency**: Avoids creating unnecessary module objects
- **Performance**: Direct tensor operations without module overhead

Sources: [moondream/torch/layers.py:28-167]()

## Model Component Weight Distribution

The weight distribution across model components follows this structure:

| Component | Sub-Component | Weight Types | Purpose |
|-----------|---------------|--------------|---------|
| Vision | Patch Embedding | `LinearWeights` | Convert image patches to embeddings |
| Vision | Positional Embedding | `torch.Tensor` | Add position information to patches |
| Vision | Blocks | `AttentionWeights`, `MLPWeights`, `LayerNormWeights` | Process visual features |
| Vision | Projection | `MLPWeights` | Project vision features to text space |
| Text | Word Embeddings (`wte`) | `torch.Tensor` | Convert tokens to embeddings |
| Text | Blocks | `AttentionWeights`, `MLPWeights`, `LayerNormWeights` | Process text features |
| Text | LM Head | `LinearWeights`, `LayerNormWeights` | Generate output logits |
| Region | Coordinate Encoder/Decoder | `LinearWeights` | Process spatial coordinates |
| Region | Size Encoder/Decoder | `LinearWeights` | Process object sizes |
| Region | Features | `coord_features`, `size_features` | Fourier-based position encoding |

Sources: [moondream/torch/weights.py:36-117](), [moondream/torch/layers.py:28-167]()

## Usage in Practice

The weight management system is designed to be used both internally and externally:

```mermaid
flowchart LR
    subgraph "Weight Management Usage"
        U["User Code"] --> L["load_weights_into_model()"]
        
        H["HuggingFace Integration"] --> HF["Moondream.from_pretrained()"]
        HF -->|"internal use"| L
        
        T["Torch Model Creation"] --> TL["MoondreamModel()"]
        TL -->|"manual loading"| L
        
        O["ONNX Conversion"] -->|"requires"| L
    end
```

Sources: [hf_release.py:1-28](), [batch_generate_example.py:1-36]()

### Example Weight Loading

When creating a model instance, weights can be loaded like this:

```python
from moondream.torch import MoondreamModel
from moondream.torch.weights import load_weights_into_model

# Create model instance
model = MoondreamModel()

# Load weights
weights_file = "path/to/moondream-v1.0.safetensors"  # or .pt file
load_weights_into_model(weights_file, model)

# Model is now ready for inference
```

## Special Considerations

1. **Contiguous Parameters**: After loading, all parameters are made contiguous to ensure optimal performance during inference and training
2. **Type Conversion**: Weights are loaded in float16 precision by default to reduce memory usage
3. **Region Model Special Handling**: The region model's coordinate and size features receive special handling during loading due to their internal structure

Sources: [moondream/torch/weights.py:114-117](), [moondream/torch/weights.py:167-169]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/config/config_md05.json](moondream/config/config_md05.json)
- [moondream/config/config_md2.json](moondream/config/config_md2.json)
- [moondream/torch/config.py](moondream/torch/config.py)

</details>



## Purpose and Scope

The Configuration System manages all model parameters, architectural settings, and operational configurations for the Moondream vision-language model. This system provides a centralized, typed approach to defining model variants and component specifications through dataclasses and JSON configuration files.

For information about how these configurations are used during model initialization, see [Weight Management](#2.5). For details about how individual components use their respective configurations, see [MoondreamModel](#2.1), [Vision Processing](#2.2), [Text Processing](#2.3), and [Region and Coordinate Processing](#2.4).

## Configuration Architecture Overview

The configuration system is built around a hierarchical structure of frozen dataclasses that define parameters for each major component of the Moondream model.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        MoondreamConfig["MoondreamConfig"]
        MoondreamConfig --> TextConfig["TextConfig"]
        MoondreamConfig --> VisionConfig["VisionConfig"] 
        MoondreamConfig --> RegionConfig["RegionConfig"]
        MoondreamConfig --> TokenizerConfig["TokenizerConfig"]
    end
    
    subgraph "JSON Configuration Files"
        MD2JSON["config_md2.json"]
        MD05JSON["config_md05.json"]
    end
    
    subgraph "Configuration Loading"
        from_dict["from_dict()"]
        to_dict["to_dict()"]
    end
    
    MD2JSON --> from_dict
    MD05JSON --> from_dict
    from_dict --> MoondreamConfig
    MoondreamConfig --> to_dict
    
    subgraph "Model Components"
        TextEncoder["Text Encoder/Decoder"]
        VisionEncoder["Vision Encoder"]
        RegionProcessor["Region Processor"]
        Tokenizer["Tokenizer"]
    end
    
    TextConfig --> TextEncoder
    VisionConfig --> VisionEncoder
    RegionConfig --> RegionProcessor
    TokenizerConfig --> Tokenizer
```

Sources: [moondream/torch/config.py:1-95](), [moondream/config/config_md2.json:1-90](), [moondream/config/config_md05.json:1-90]()

## Configuration Components

### Text Configuration

The `TextConfig` class defines parameters for the text encoder and decoder components, including transformer architecture specifications.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 2048 | Hidden dimension size |
| `ff_dim` | int | 8192 | Feed-forward network dimension |
| `n_layers` | int | 24 | Number of transformer layers |
| `vocab_size` | int | 51200 | Vocabulary size |
| `max_context` | int | 2048 | Maximum context length |
| `n_heads` | int | 32 | Number of attention heads |
| `n_kv_heads` | int | 32 | Number of key-value heads for GQA |
| `prefix_attn` | int | 730 | Prefix attention length |
| `group_size` | Optional[int] | None | Quantization group size |

Sources: [moondream/torch/config.py:5-16]()

### Vision Configuration

The `VisionConfig` class specifies parameters for the vision encoder and image processing pipeline.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enc_dim` | int | 1152 | Vision encoder hidden dimension |
| `enc_patch_size` | int | 14 | Vision transformer patch size |
| `enc_n_layers` | int | 27 | Number of vision transformer layers |
| `enc_ff_dim` | int | 4304 | Vision encoder feed-forward dimension |
| `enc_n_heads` | int | 16 | Number of vision attention heads |
| `proj_out_dim` | int | 2048 | Vision projection output dimension |
| `crop_size` | int | 378 | Image crop size for processing |
| `in_channels` | int | 3 | Number of input image channels |
| `max_crops` | int | 12 | Maximum number of image crops |
| `overlap_margin` | int | 4 | Overlap margin for image cropping |
| `proj_inner_dim` | int | 8192 | Vision projection inner dimension |

Sources: [moondream/torch/config.py:18-31]()

### Region Configuration

The `RegionConfig` class defines parameters for spatial and coordinate processing components.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | 2048 | Region encoder hidden dimension |
| `coord_feat_dim` | int | 256 | Coordinate feature dimension |
| `coord_out_dim` | int | 1024 | Coordinate output dimension |
| `size_feat_dim` | int | 512 | Size feature dimension |
| `size_out_dim` | int | 2048 | Size output dimension |
| `inner_dim` | int | 8192 | Inner projection dimension |
| `group_size` | Optional[int] | None | Quantization group size |

Sources: [moondream/torch/config.py:33-42]()

### Tokenizer Configuration

The `TokenizerConfig` class manages special token IDs and prompt templates for different model operations.

```mermaid
graph LR
    subgraph "Special Token IDs"
        bos_id["bos_id: 0"]
        eos_id["eos_id: 0"] 
        answer_id["answer_id: 3"]
        thinking_id["thinking_id: 4"]
        coord_id["coord_id: 5"]
        size_id["size_id: 6"]
        start_ground_points_id["start_ground_points_id: 7"]
        end_ground_id["end_ground_id: 9"]
    end
    
    subgraph "Template Categories"
        caption_templates["caption templates"]
        query_templates["query templates"]
        detect_templates["detect templates"]
        point_templates["point templates"]
    end
    
    subgraph "Caption Variants"
        short_caption["short caption"]
        normal_caption["normal caption"]
        long_caption["long caption"]
    end
    
    caption_templates --> short_caption
    caption_templates --> normal_caption
    caption_templates --> long_caption
```

The template system provides token sequences for different model operations:

- **Caption templates**: Support different caption lengths (short, normal, long)
- **Query templates**: Define prefix and suffix tokens for question-answering
- **Detect templates**: Structure prompts for object detection tasks
- **Point templates**: Format spatial pointing operations

Sources: [moondream/torch/config.py:44-66]()

## Model Variants

The configuration system supports multiple model variants through JSON configuration files that override default parameters.

### MD2 Configuration

The MD2 variant represents the larger, full-scale model configuration:

```mermaid
graph TB
    subgraph "MD2 Model Scale"
        MD2Text["Text: 2048 dim, 24 layers"]
        MD2Vision["Vision: 1152 dim, 27 layers"]
        MD2Region["Region: 2048 dim"]
    end
    
    subgraph "MD05 Model Scale"
        MD05Text["Text: 1024 dim, 24 layers"]
        MD05Vision["Vision: 720 dim, 27 layers"] 
        MD05Region["Region: 1024 dim"]
    end
    
    subgraph "Key Differences"
        DimScale["Dimension Scaling"]
        HeadCount["Attention Head Count"]
        FFScale["Feed-Forward Scaling"]
    end
    
    MD2Text --> DimScale
    MD05Text --> DimScale
    MD2Vision --> HeadCount
    MD05Vision --> HeadCount
```

| Component | MD2 | MD05 | Scaling Factor |
|-----------|-----|------|----------------|
| Text dimension | 2048 | 1024 | 0.5x |
| Vision encoder dimension | 1152 | 720 | ~0.63x |
| Vision attention heads | 16 | 10 | 0.625x |
| Vision feed-forward | 4304 | 2690 | ~0.63x |
| Region dimension | 2048 | 1024 | 0.5x |

Sources: [moondream/config/config_md2.json:1-90](), [moondream/config/config_md05.json:1-90]()

## Configuration Loading and Usage

The `MoondreamConfig` class provides methods for loading configurations from dictionaries and serializing back to dictionaries.

```mermaid
graph LR
    subgraph "Configuration Flow"
        JSONFile["JSON Config File"]
        ConfigDict["Python Dict"]
        from_dict_method["MoondreamConfig.from_dict()"]
        MoondreamConfigInstance["MoondreamConfig Instance"]
        to_dict_method["to_dict()"]
        SerializedDict["Serialized Dict"]
    end
    
    JSONFile --> ConfigDict
    ConfigDict --> from_dict_method
    from_dict_method --> MoondreamConfigInstance
    MoondreamConfigInstance --> to_dict_method
    to_dict_method --> SerializedDict
    
    subgraph "Component Configs"
        TextConfigInstance["TextConfig"]
        VisionConfigInstance["VisionConfig"] 
        RegionConfigInstance["RegionConfig"]
        TokenizerConfigInstance["TokenizerConfig"]
    end
    
    MoondreamConfigInstance --> TextConfigInstance
    MoondreamConfigInstance --> VisionConfigInstance
    MoondreamConfigInstance --> RegionConfigInstance
    MoondreamConfigInstance --> TokenizerConfigInstance
```

The configuration loading process:

1. **Dictionary Creation**: JSON files or manual dictionary creation with configuration parameters
2. **Component Instantiation**: The `from_dict` method [moondream/torch/config.py:76-86]() creates individual component configurations
3. **Validation**: Frozen dataclasses ensure immutability and type safety
4. **Model Integration**: Component configurations are passed to respective model components

The `to_dict` method [moondream/torch/config.py:88-94]() enables configuration serialization for model saving and sharing.

Sources: [moondream/torch/config.py:75-95]()

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/hf_moondream.py](moondream/torch/hf_moondream.py)
- [moondream/torch/utils.py](moondream/torch/utils.py)

</details>



This document provides an overview of the client libraries and interfaces available for the Moondream vision language model. These libraries enable developers to integrate Moondream's vision-language capabilities into their applications through standardized interfaces. For detailed information about the underlying model architecture, refer to [Core Architecture](#2).

## Overview

The Moondream system provides client interfaces that wrap the core `MoondreamModel` to integrate with popular machine learning frameworks and deployment patterns:

```mermaid
graph TD
    UserApp["User Application"] --> ClientLibs["Client Libraries"]
    
    ClientLibs --> HfMoondream["HfMoondream"]
    ClientLibs --> Utils["Utility Functions"]
    
    HfMoondream --> HfConfig["HfConfig"]
    HfMoondream --> CoreModel["MoondreamModel"]
    
    HfConfig --> PretrainedConfig["PretrainedConfig"]
    HfMoondream --> PreTrainedModel["PreTrainedModel"]
    
    CoreModel --> EncodeImage["encode_image"]
    CoreModel --> Query["query"]
    CoreModel --> Caption["caption"]
    CoreModel --> Detect["detect"]
    CoreModel --> Point["point"]
    CoreModel --> DetectGaze["detect_gaze"]
    
    Utils --> RemoveOutlierPoints["remove_outlier_points"]
```

Sources: [moondream/torch/hf_moondream.py:1-184](), [moondream/torch/utils.py:1-42]()

## Client Library Components

The Moondream client libraries consist of the following key components:

| Component | Purpose | Integration Target |
|-----------|---------|-------------------|
| `HfMoondream` | Hugging Face compatible wrapper | Transformers ecosystem |
| `HfConfig` | Configuration management | AutoConfig system |
| Utility functions | Point filtering and processing | General purpose |

Sources: [moondream/torch/hf_moondream.py:28-184](), [moondream/torch/utils.py:4-42]()

## Hugging Face Integration Architecture

The `HfMoondream` class provides a Hugging Face Transformers-compatible wrapper around the core `MoondreamModel`:

```mermaid
graph TD
    subgraph "HfMoondream Wrapper"
        HfMoondream["HfMoondream"]
        HfConfig["HfConfig"]
        
        HfMoondream --> SetupCaches["_setup_caches()"]
        HfMoondream --> CoreModel["MoondreamModel"]
        
        HfConfig --> PretrainedConfig["PretrainedConfig"]
        HfMoondream --> PreTrainedModel["PreTrainedModel"]
    end
    
    subgraph "Core Model Interface"
        CoreModel --> EncodeImage["encode_image"]
        CoreModel --> Query["query"]
        CoreModel --> Caption["caption"]
        CoreModel --> Detect["detect"]
        CoreModel --> Point["point"]
        CoreModel --> DetectGaze["detect_gaze"]
    end
    
    subgraph "Backward Compatibility"
        HfMoondream --> Generate["generate()"]
        HfMoondream --> AnswerQuestion["answer_question()"]
        HfMoondream --> BatchAnswer["batch_answer()"]
    end
    
    subgraph "HF Integration"
        HfMoondream --> GetInputEmbeddings["get_input_embeddings()"]
        HfMoondream --> SetInputEmbeddings["set_input_embeddings()"]
        HfMoondream --> InputEmbeds["input_embeds()"]
    end
```

Sources: [moondream/torch/hf_moondream.py:37-184]()

## Configuration System

The `HfConfig` class provides Hugging Face-compatible configuration management:

```mermaid
graph TD
    HfConfig["HfConfig"] --> PretrainedConfig["PretrainedConfig"]
    HfConfig --> AutoClass["_auto_class = 'AutoConfig'"]
    HfConfig --> ModelType["model_type = 'moondream1'"]
    HfConfig --> ConfigDict["config = {}"]
    
    HfMoondream["HfMoondream"] --> HfConfig
    HfMoondream --> AutoModelClass["_auto_class = 'AutoModelForCausalLM'"]
    HfMoondream --> ConfigClass["config_class = HfConfig"]
```

Sources: [moondream/torch/hf_moondream.py:28-44]()

## Core Methods

The `HfMoondream` class exposes the following core methods as properties that automatically handle cache setup:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `encode_image` | Process image for efficient reuse | Encoded image object |
| `query` | Answer questions about images | Model query response |
| `caption` | Generate image descriptions | Model caption response |
| `detect` | Identify and locate objects | Model detection response |
| `point` | Find coordinates of objects | Model pointing response |
| `detect_gaze` | Detect gaze direction | Model gaze detection response |

Sources: [moondream/torch/hf_moondream.py:54-81]()

## Backward Compatibility Methods

The `HfMoondream` class provides several methods for backward compatibility with older API versions:

```mermaid
graph TD
    subgraph "Backward Compatibility Layer"
        Generate["generate()"]
        AnswerQuestion["answer_question()"]
        BatchAnswer["batch_answer()"]
        ExtractQuestion["extract_question()"]
    end
    
    Generate --> ExtractQuestion
    ExtractQuestion --> QueryMethod["model.query()"]
    ExtractQuestion --> GenerateAnswer["model._generate_answer()"]
    
    AnswerQuestion --> QueryMethod
    BatchAnswer --> QueryMethod
    
    QueryMethod --> CoreModel["MoondreamModel"]
    GenerateAnswer --> CoreModel
```

Sources: [moondream/torch/hf_moondream.py:18-141]()

## HfMoondream Usage Flow

The following diagram illustrates the typical usage flow with the `HfMoondream` wrapper:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant HfMoondream as "HfMoondream"
    participant SetupCaches as "_setup_caches()"
    participant CoreModel as "MoondreamModel"
    participant KVCache as "KV Cache"
    
    User->>HfMoondream: Initialize with HfConfig
    HfMoondream->>CoreModel: Create MoondreamModel
    
    User->>HfMoondream: Call encode_image
    HfMoondream->>SetupCaches: Setup caches if needed
    SetupCaches->>CoreModel: model._setup_caches()
    SetupCaches->>KVCache: Initialize KV cache
    HfMoondream->>CoreModel: model.encode_image()
    CoreModel->>HfMoondream: Return encoded image
    HfMoondream->>User: Return encoded image
    
    User->>HfMoondream: Call query/caption/detect
    HfMoondream->>CoreModel: Forward to model method
    CoreModel->>HfMoondream: Return model response
    HfMoondream->>User: Return formatted response
```

Sources: [moondream/torch/hf_moondream.py:41-81]()

## Input Embeddings Integration

The `HfMoondream` class provides methods to integrate with Hugging Face's input embeddings system:

```mermaid
graph TD
    subgraph "Input Embeddings System"
        GetInputEmbeddings["get_input_embeddings()"]
        SetInputEmbeddings["set_input_embeddings()"]
        InputEmbeds["input_embeds()"]
    end
    
    GetInputEmbeddings --> LazyWrapper["Lazy nn.Embedding wrapper"]
    GetInputEmbeddings --> TextWte["model.text.wte"]
    
    SetInputEmbeddings --> UpdateWte["Update model.text.wte"]
    SetInputEmbeddings --> CacheEmbeddings["Cache embeddings reference"]
    
    InputEmbeds --> TokenIds["Convert token IDs"]
    InputEmbeds --> EmbeddingLookup["Embedding lookup"]
    
    LazyWrapper --> NNEmbedding["nn.Embedding.from_pretrained()"]
    TextWte --> NNEmbedding
```

Sources: [moondream/torch/hf_moondream.py:142-183]()

## Utility Functions

The client libraries include utility functions for processing model outputs:

### Point Filtering

The `remove_outlier_points` function provides robust outlier detection for coordinate points:

```mermaid
graph TD
    PointsTuples["points_tuples: List[(x,y)]"] --> RemoveOutlierPoints["remove_outlier_points()"]
    
    RemoveOutlierPoints --> PairwiseDistances["Calculate pairwise distances"]
    PairwiseDistances --> KNearest["Find k nearest neighbors"]
    KNearest --> MedianDistance["Calculate median distance"]
    MedianDistance --> ThresholdFilter["Apply threshold filter"]
    ThresholdFilter --> FilteredPoints["Filtered points"]
    ThresholdFilter --> Mask["Boolean mask"]
    
    RemoveOutlierPoints --> FilteredPoints
    RemoveOutlierPoints --> Mask
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `points_tuples` | `List[(x,y)]` | List of coordinate tuples |
| `k_nearest` | `int` | Number of neighbors to consider (default: 2) |
| `threshold` | `float` | Multiplier for median distance (default: 2.0) |

Sources: [moondream/torch/utils.py:4-42]()

## Integration with Other Libraries

For information about integrating Moondream with Hugging Face Transformers, see [Hugging Face Integration](#3.4).

For details on how to use the ONNX runtime for optimized CPU inference, see [ONNX Integration](#3.3).

For more specific information about using the individual clients, refer to:
- [Python Client](#3.1)
- [Node.js Client](#3.2)

Sources: [clients/python/README.md:174-188]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/hf_moondream.py](moondream/torch/hf_moondream.py)
- [moondream/torch/utils.py](moondream/torch/utils.py)

</details>



This document covers the integration layer that enables Moondream models to work seamlessly with the Hugging Face `transformers` library ecosystem. The integration provides a standard `PreTrainedModel` interface while maintaining access to all core Moondream capabilities.

For information about the underlying core model architecture, see [Core Architecture](#2). For practical usage examples using the HuggingFace interface, see [Usage Examples](#4).

## Purpose and Architecture

The Hugging Face integration consists of two main components that bridge the gap between Moondream's native architecture and the standardized transformers library interface:

### Integration Architecture

```mermaid
graph TB
    subgraph "HuggingFace Ecosystem"
        AutoModel["AutoModelForCausalLM"]
        AutoConfig["AutoConfig"]
        PreTrainedModel["PreTrainedModel"]
        PretrainedConfig["PretrainedConfig"]
    end
    
    subgraph "Moondream HF Integration"
        HfMoondream["HfMoondream"]
        HfConfig["HfConfig"]
    end
    
    subgraph "Core Moondream"
        MoondreamModel["MoondreamModel"]
        MoondreamConfig["MoondreamConfig"]
    end
    
    AutoModel --> HfMoondream
    AutoConfig --> HfConfig
    PreTrainedModel --> HfMoondream
    PretrainedConfig --> HfConfig
    
    HfMoondream --> MoondreamModel
    HfConfig --> MoondreamConfig
    
    HfMoondream --> HfConfig
```

**Sources:** [moondream/torch/hf_moondream.py:1-184]()

### Class Hierarchy and Registration

The integration registers with HuggingFace's auto-model system through specific class attributes:

```mermaid
graph TD
    subgraph "Auto-Registration System"
        HfConfig_auto["HfConfig._auto_class = 'AutoConfig'"]
        HfMoondream_auto["HfMoondream._auto_class = 'AutoModelForCausalLM'"]
        model_type["model_type = 'moondream1'"]
    end
    
    subgraph "Class Definitions"
        HfConfig["HfConfig(PretrainedConfig)"]
        HfMoondream["HfMoondream(PreTrainedModel)"]
    end
    
    HfConfig_auto --> HfConfig
    HfMoondream_auto --> HfMoondream
    model_type --> HfConfig
    
    HfConfig --> config_class["config_class relationship"]
    config_class --> HfMoondream
```

**Sources:** [moondream/torch/hf_moondream.py:28-39]()

## Configuration Integration

### HfConfig Class

The `HfConfig` class provides a minimal wrapper around `PretrainedConfig` to enable compatibility with HuggingFace's configuration system:

| Attribute | Value | Purpose |
|-----------|--------|---------|
| `_auto_class` | `"AutoConfig"` | Enables auto-registration with `AutoConfig` |
| `model_type` | `"moondream1"` | Identifies the model type for HF ecosystem |
| `config` | `{}` | Contains the actual Moondream configuration dictionary |

The configuration is stored as a dictionary that gets converted to a `MoondreamConfig` object when initializing the actual model.

**Sources:** [moondream/torch/hf_moondream.py:28-35]()

## Model Wrapper Implementation

### HfMoondream Class Structure

The `HfMoondream` class serves as the primary integration point, inheriting from `PreTrainedModel` and wrapping the core `MoondreamModel`:

```mermaid
graph LR
    subgraph "Initialization Flow"
        HfMoondream_init["HfMoondream.__init__(config)"]
        MoondreamModel_create["MoondreamModel(MoondreamConfig.from_dict(config.config))"]
        setup_caches_false["setup_caches=False"]
    end
    
    subgraph "Lazy Cache Setup"
        _setup_caches["_setup_caches()"]
        _is_kv_cache_setup["_is_kv_cache_setup flag"]
        model_setup_caches["self.model._setup_caches()"]
    end
    
    HfMoondream_init --> MoondreamModel_create
    setup_caches_false --> MoondreamModel_create
    _setup_caches --> _is_kv_cache_setup
    _setup_caches --> model_setup_caches
```

**Sources:** [moondream/torch/hf_moondream.py:41-51]()

### Method Delegation Pattern

The wrapper delegates core functionality through property-based access that ensures proper cache initialization:

| Property | Underlying Method | Description |
|----------|------------------|-------------|
| `encode_image` | `self.model.encode_image` | Image encoding functionality |
| `query` | `self.model.query` | Question-answering interface |
| `caption` | `self.model.caption` | Image captioning |
| `detect` | `self.model.detect` | Object detection |
| `point` | `self.model.point` | Spatial pointing |
| `detect_gaze` | `self.model.detect_gaze` | Gaze detection |

Each property automatically calls `_setup_caches()` before returning the underlying method to ensure proper initialization.

**Sources:** [moondream/torch/hf_moondream.py:54-81]()

## Backward Compatibility Layer

### Legacy Method Support

The integration maintains backward compatibility with older API versions through several methods:

```mermaid
graph TD
    subgraph "Legacy Methods"
        answer_question["answer_question()"]
        batch_answer["batch_answer()"]
        generate["generate()"]
    end
    
    subgraph "Modern API"
        query_method["self.query()"]
        extract_question["extract_question()"]
        _generate_answer["self.model._generate_answer()"]
    end
    
    answer_question --> query_method
    batch_answer --> query_method
    generate --> extract_question
    generate --> _generate_answer
```

**Sources:** [moondream/torch/hf_moondream.py:83-140]()

### Question Extraction Utility

The `extract_question` function handles backward compatibility for prompt formats:

```mermaid
graph LR
    input_text["Input Text"]
    check_format["Check for '<image>\\n\\nQuestion: ... \\n\\nAnswer:' format"]
    extract["Extract question portion"]
    return_question["Return extracted question"]
    return_none["Return None"]
    
    input_text --> check_format
    check_format -->|"Format matches"| extract
    check_format -->|"Format doesn't match"| return_none
    extract --> return_question
```

**Sources:** [moondream/torch/hf_moondream.py:18-25]()

## Input Embeddings Management

### Embedding Layer Integration

The wrapper provides proper integration with HuggingFace's embedding management system:

```mermaid
graph TD
    subgraph "Embedding Methods"
        get_input_embeddings["get_input_embeddings()"]
        set_input_embeddings["set_input_embeddings()"]
        input_embeds["input_embeds()"]
    end
    
    subgraph "Internal State"
        _input_embeddings["_input_embeddings cache"]
        model_text_wte["self.model.text.wte"]
        nn_embedding["nn.Embedding.from_pretrained()"]
    end
    
    get_input_embeddings --> _input_embeddings
    get_input_embeddings --> nn_embedding
    nn_embedding --> model_text_wte
    
    set_input_embeddings --> model_text_wte
    set_input_embeddings --> _input_embeddings
    
    input_embeds --> get_input_embeddings
```

The embedding layer is created lazily and shares the weight tensor with the underlying model to avoid unnecessary copying.

**Sources:** [moondream/torch/hf_moondream.py:142-183]()

### Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Lazy Creation | Created only when first accessed | Memory efficiency |
| Weight Sharing | `nn.Embedding.from_pretrained()` with shared tensor | Avoids duplication |
| HF Compatibility | Supports `resize_token_embeddings()` and similar functions | Standard HF workflows |
| Freeze Control | `freeze=True` by default | Prevents accidental training |

**Sources:** [moondream/torch/hf_moondream.py:142-163]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_demo.py](gradio_demo.py)
- [sample.py](sample.py)
- [webcam_gradio_demo.py](webcam_gradio_demo.py)

</details>



This document demonstrates practical applications and usage patterns for the Moondream vision-language model system. It covers the primary interfaces for interacting with Moondream models, including command-line tools, web-based demos, and streaming applications. These examples show how to integrate Moondream's multimodal capabilities into different application contexts.

For detailed information about the underlying model architecture, see [Core Architecture](#2). For finetuning and customization approaches, see [Finetuning](#6).

## Command Line Interface Usage

The primary command-line interface is provided through `sample.py`, which demonstrates basic image captioning and interactive question-answering workflows.

### Basic Image Captioning

The simplest usage pattern involves generating captions for static images using the `--caption` flag:

```bash
python sample.py --image path/to/image.jpg --caption
```

This mode loads the model, processes the image, and outputs a descriptive caption. The implementation uses the `Moondream.from_pretrained()` method to load the model and the `moondream.caption()` method for generation [sample.py:32-44]().

### Interactive Question Answering

For interactive sessions, the CLI provides a prompt-based interface where users can ask multiple questions about a single image:

```bash
python sample.py --image path/to/image.jpg
```

This initiates an interactive loop where users can type questions and receive streaming responses. The system maintains chat history to enable follow-up questions [sample.py:48-80]().

### CLI Architecture Flow

```mermaid
flowchart TD
    CLI["sample.py CLI"] --> ARG["argparse.ArgumentParser"]
    ARG --> DEVICE["detect_device()"]
    ARG --> MODEL["Moondream.from_pretrained()"]
    
    MODEL --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    MODEL --> MOON["moondream instance"]
    
    MOON --> CAPTION["moondream.caption()"]
    MOON --> ENCODE["moondream.encode_image()"]
    
    ENCODE --> QA["moondream.answer_question()"]
    QA --> STREAM["TextIteratorStreamer"]
    STREAM --> THREAD["Threading for async output"]
    
    THREAD --> QUEUE["result_queue.get()"]
    QUEUE --> HISTORY["chat_history update"]
```

Sources: [sample.py:1-85]()

## Web Interface Demonstrations

The Gradio-based demos provide interactive web interfaces for demonstrating Moondream's capabilities through browser-based applications.

### Standard Gradio Demo

The main web demo (`gradio_demo.py`) offers a complete interface for image upload and question answering with visual annotation capabilities:

| Component | Function | Implementation |
|-----------|----------|----------------|
| Image Upload | `gr.Image(type="pil")` | PIL image processing |
| Text Input | `gr.Textbox(label="Input Prompt")` | Question/prompt entry |
| Response Display | `gr.Markdown(label="Response")` | Streaming text output |
| Bbox Annotation | `gr.Image(visible=False)` | Object detection visualization |

The demo includes bounding box extraction and visualization when the model outputs coordinate arrays [gradio_demo.py:55-84]().

### Webcam Streaming Demo

The webcam demo (`webcam_gradio_demo.py`) provides real-time processing of camera input:

```mermaid
flowchart LR
    WEBCAM["gr.Image(streaming=True)"] --> CHANGE["@img.change"]
    CHANGE --> GLOBAL["latest_img global"]
    
    PROMPT["gr.Textbox"] --> PCHANGE["@prompt.change"]  
    PCHANGE --> PGLOBAL["latest_prompt global"]
    
    LOAD["@demo.load"] --> LOOP["while True loop"]
    LOOP --> CHECK["latest_img check"]
    CHECK --> ANSWER["answer_question()"]
    ANSWER --> YIELD["yield text chunks"]
```

This architecture enables continuous processing of webcam frames with configurable prompts [webcam_gradio_demo.py:90-99]().

Sources: [gradio_demo.py:1-107](), [webcam_gradio_demo.py:1-102]()

## Core Integration Patterns

### Model Loading and Device Management

All usage examples follow a consistent pattern for model initialization and device detection:

```mermaid
graph TD
    ARGS["Command Line Args"] --> CPU["--cpu flag check"]
    CPU --> DETECT["detect_device()"]
    DETECT --> DEVICE["torch.device selection"]
    DETECT --> DTYPE["dtype assignment"]
    
    DEVICE --> LOAD["Moondream.from_pretrained()"]
    DTYPE --> LOAD
    LOAD --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    LOAD --> EVAL["moondream.eval()"]
    
    EVAL --> READY["Model Ready for Inference"]
```

The device detection automatically selects optimal hardware (CUDA, MPS, or CPU) and corresponding data types [sample.py:19-39](), [gradio_demo.py:17-32]().

### Streaming Response Handling

Both CLI and web interfaces implement streaming responses using the `TextIteratorStreamer` pattern:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `TextIteratorStreamer` | Token-by-token output | `transformers.TextIteratorStreamer` |
| `Thread` | Async model execution | `threading.Thread` |
| `Queue` | Result collection | `queue.Queue` (CLI only) |
| Buffer management | Partial text handling | String concatenation |

This pattern enables responsive user interfaces that display partial results as they're generated [sample.py:54-80](), [gradio_demo.py:35-53]().

### Image Encoding and Question Processing

The core workflow across all interfaces follows this pattern:

```mermaid
sequenceDiagram
    participant USER as "User Interface"
    participant MODEL as "moondream instance" 
    participant ENCODE as "encode_image()"
    participant QA as "answer_question()"
    participant STREAM as "TextIteratorStreamer"
    
    USER->>MODEL: Load image
    MODEL->>ENCODE: Process PIL Image
    ENCODE->>MODEL: Return image_embeds
    
    USER->>MODEL: Submit question
    MODEL->>QA: image_embeds + question + tokenizer
    QA->>STREAM: Generate tokens
    STREAM->>USER: Yield text chunks
```

This sequence demonstrates the separation between image encoding (computationally expensive, done once) and question answering (can be repeated with the same image embeddings) [sample.py:46-84](), [gradio_demo.py:35-53]().

Sources: [sample.py:1-85](), [gradio_demo.py:1-107](), [webcam_gradio_demo.py:1-102]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample.py](sample.py)

</details>



The Command Line Interface (CLI) provides a straightforward way to interact with Moondream models for image captioning and question answering tasks. The CLI is implemented in `sample.py` and serves as both a demonstration tool and a practical interface for single-image inference tasks.

For information about the underlying Moondream model architecture, see [Core Architecture](#2). For web-based interfaces, see [Gradio Web Demos](#4.2).

## Purpose and Scope

The CLI supports two primary use cases:
- **Image Captioning**: Generate descriptive captions for images using the `--caption` flag
- **Interactive Question Answering**: Ask questions about images either as single queries or in an interactive chat session

The interface handles device detection, model loading, and provides streaming output for real-time interaction.

## Command Line Arguments

The CLI accepts the following arguments through the `argparse` module:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--image` | string | Yes | Path to the input image file |
| `--prompt` | string | No | Single question to ask about the image |
| `--caption` | flag | No | Generate a caption instead of answering questions |
| `--cpu` | flag | No | Force CPU usage instead of automatic device detection |

Sources: [sample.py:12-17]()

## Operational Modes

### Caption Mode

When the `--caption` flag is provided, the CLI generates a descriptive caption for the input image.

```mermaid
graph TD
    START["CLI Start"] --> ARGS["Parse Arguments"]
    ARGS --> CAPTION_CHECK["args.caption == True?"]
    CAPTION_CHECK -->|Yes| LOAD_MODEL["Load Moondream Model"]
    LOAD_MODEL --> LOAD_IMAGE["Load PIL Image"]
    LOAD_IMAGE --> GENERATE_CAPTION["moondream.caption()"]
    GENERATE_CAPTION --> OUTPUT["Print Caption"]
    OUTPUT --> END["Exit"]
    
    CAPTION_CHECK -->|No| QA_MODE["Question Answering Mode"]
```

The caption generation uses the `Moondream.caption()` method with the loaded tokenizer and returns a single descriptive string.

Sources: [sample.py:43-44]()

### Question Answering Mode

When no `--caption` flag is provided, the CLI enters question answering mode with two sub-modes:

#### Single Question Mode
If a `--prompt` argument is provided, the CLI answers the specific question and exits.

#### Interactive Chat Mode  
If no prompt is provided, the CLI enters an interactive loop where users can ask multiple questions about the same image.

```mermaid
graph TD
    QA_START["Question Answering Mode"] --> ENCODE["moondream.encode_image()"]
    ENCODE --> PROMPT_CHECK["prompt provided?"]
    
    PROMPT_CHECK -->|Yes| SINGLE_Q["Single Question Mode"]
    SINGLE_Q --> ANSWER_DIRECT["moondream.answer_question()"]
    ANSWER_DIRECT --> PRINT_ANSWER["Print Answer"]
    PRINT_ANSWER --> EXIT["Exit"]
    
    PROMPT_CHECK -->|No| INTERACTIVE["Interactive Chat Mode"]
    INTERACTIVE --> CHAT_LOOP["while True loop"]
    CHAT_LOOP --> INPUT_Q["input('> ')"]
    INPUT_Q --> SETUP_STREAM["Setup TextIteratorStreamer"]
    SETUP_STREAM --> CREATE_THREAD["Create Thread for answer_question()"]
    CREATE_THREAD --> STREAM_OUTPUT["Stream and Print Response"]
    STREAM_OUTPUT --> UPDATE_HISTORY["Update chat_history"]
    UPDATE_HISTORY --> CHAT_LOOP
```

The interactive mode maintains a `chat_history` string that accumulates previous questions and answers to provide context for subsequent interactions.

Sources: [sample.py:46-84]()

## Streaming Implementation

The interactive mode uses `TextIteratorStreamer` from the transformers library to provide real-time output as the model generates responses.

```mermaid
graph LR
    MAIN_THREAD["Main Thread"] --> SETUP_STREAM["Setup TextIteratorStreamer"]
    SETUP_STREAM --> CREATE_WORKER["Create Worker Thread"]
    CREATE_WORKER --> WORKER_THREAD["Worker Thread"]
    
    WORKER_THREAD --> CALL_MODEL["moondream.answer_question()"]
    CALL_MODEL --> STREAM_TOKENS["Stream tokens via streamer"]
    STREAM_TOKENS --> RESULT_QUEUE["Put result in Queue"]
    
    MAIN_THREAD --> ITERATE_STREAM["for new_text in streamer"]
    ITERATE_STREAM --> BUFFER_LOGIC["Buffer Management"]
    BUFFER_LOGIC --> PRINT_REAL_TIME["Print streaming output"]
    PRINT_REAL_TIME --> GET_FINAL["result_queue.get()"]
```

The streaming implementation uses a separate thread to call `moondream.answer_question()` while the main thread consumes the streamer output. A `Queue` is used to retrieve the final complete answer for chat history.

Sources: [sample.py:54-80]()

## Device and Model Configuration

### Device Detection
The CLI uses automatic device detection unless the `--cpu` flag is specified:

```mermaid
graph TD
    DEVICE_START["Device Configuration"] --> CPU_FLAG["args.cpu flag?"]
    CPU_FLAG -->|Yes| FORCE_CPU["device = torch.device('cpu')<br/>dtype = torch.float32"]
    CPU_FLAG -->|No| AUTO_DETECT["detect_device()"]
    AUTO_DETECT --> DEVICE_DTYPE["device, dtype = detect_device()"]
    DEVICE_DTYPE --> GPU_CHECK["device != cpu?"]
    GPU_CHECK -->|Yes| PRINT_WARNING["Print GPU usage warning"]
    GPU_CHECK -->|No| CONTINUE["Continue"]
    FORCE_CPU --> CONTINUE
    PRINT_WARNING --> CONTINUE
```

Sources: [sample.py:19-28]()

### Model Loading
The CLI loads the Moondream model using the HuggingFace integration:

| Component | Configuration |
|-----------|---------------|
| `model_id` | `"vikhyatk/moondream2"` |
| `revision` | `LATEST_REVISION` from `moondream.hf` |
| `torch_dtype` | Auto-detected or `torch.float32` for CPU |
| Tokenizer | `AutoTokenizer.from_pretrained()` |
| Model | `Moondream.from_pretrained()` |

The model is set to evaluation mode with `moondream.eval()` after loading.

Sources: [sample.py:32-39]()

## Integration Points

The CLI integrates with several core components:

- **`moondream.hf.Moondream`**: Main model class for inference
- **`moondream.hf.detect_device`**: Automatic device detection utility  
- **`moondream.hf.LATEST_REVISION`**: Version management
- **`transformers.AutoTokenizer`**: Text tokenization
- **`transformers.TextIteratorStreamer`**: Real-time output streaming
- **`PIL.Image`**: Image loading and preprocessing

Sources: [sample.py:1-10]()

---

# Page: Gradio Web Demos

# Gradio Web Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_demo.py](gradio_demo.py)
- [webcam_gradio_demo.py](webcam_gradio_demo.py)

</details>



This page documents the interactive web demonstrations built using Gradio for the Moondream vision-language model. These demos provide user-friendly interfaces for testing model capabilities including image question answering, object detection with bounding box visualization, and real-time webcam processing.

For command-line usage examples, see [Command Line Interface](#4.1). For the advanced video redaction application, see [Video Redaction Application](#4.3).

## Demo Applications

The repository includes two distinct Gradio-based demonstrations, each serving different use cases and interaction patterns.

### Standard Web Demo

The main demonstration interface is implemented in `gradio_demo.py` and provides a comprehensive testing environment for Moondream's multimodal capabilities. This demo supports both text generation and visual object detection with bounding box annotation.

**Key Features:**
- Image upload interface for static image analysis
- Text prompt input for question answering
- Streaming text generation for real-time response display
- Automatic bounding box detection and visualization
- Support for both CPU and GPU execution

The demo initializes the model using the HuggingFace integration wrapper and configures device detection automatically [gradio_demo.py:17-31]().

### Webcam Streaming Demo

The webcam demonstration in `webcam_gradio_demo.py` enables real-time processing of camera input, making it suitable for live demonstrations and interactive applications.

**Key Features:**
- Live webcam feed processing
- Continuous inference on streaming video frames
- Real-time text output updates
- Simplified interface optimized for live interaction

This implementation uses the direct AutoModelForCausalLM interface rather than the custom wrapper [webcam_gradio_demo.py:27-30]().

## Architecture Overview

The following diagram illustrates the high-level architecture of both Gradio demonstrations and their integration with the core Moondream system:

```mermaid
graph TB
    subgraph "Standard Demo (gradio_demo.py)"
        UPLOAD["gr.Image Upload"]
        PROMPT["gr.Textbox Prompt"]
        SUBMIT["gr.Button Submit"]
        OUTPUT["gr.Markdown Output"]
        BBOX["gr.Image Annotated"]
    end
    
    subgraph "Webcam Demo (webcam_gradio_demo.py)"
        STREAM["gr.Image Streaming"]
        LIVEPROMPT["gr.Textbox Live Prompt"]
        LIVEOUT["gr.Markdown Live Output"]
    end
    
    subgraph "Core Processing Functions"
        ANSWER["answer_question()"]
        EXTRACT["extract_bbox()"]
        PROCESS["process_answer()"]
    end
    
    subgraph "Moondream Integration"
        HFMODEL["Moondream.from_pretrained()"]
        AUTOMODEL["AutoModelForCausalLM.from_pretrained()"]
        ENCODE["encode_image()"]
        MODELANSWER["answer_question()"]
    end
    
    UPLOAD --> ANSWER
    PROMPT --> ANSWER
    SUBMIT --> ANSWER
    STREAM --> ANSWER
    LIVEPROMPT --> ANSWER
    
    ANSWER --> EXTRACT
    ANSWER --> PROCESS
    EXTRACT --> BBOX
    PROCESS --> BBOX
    
    ANSWER --> ENCODE
    ANSWER --> MODELANSWER
    HFMODEL --> ENCODE
    HFMODEL --> MODELANSWER
    AUTOMODEL --> ENCODE
    AUTOMODEL --> MODELANSWER
    
    ANSWER --> OUTPUT
    ANSWER --> LIVEOUT
```

**Sources:** [gradio_demo.py:1-107](), [webcam_gradio_demo.py:1-102]()

## Core Processing Pipeline

The text generation and response processing flow demonstrates how user inputs are transformed into model outputs with optional visual annotations:

```mermaid
graph LR
    subgraph "Input Processing"
        IMG["PIL Image"]
        PROMPT["Text Prompt"]
    end
    
    subgraph "Model Inference (answer_question)"
        ENCODE["moondream.encode_image()"]
        STREAMER["TextIteratorStreamer"]
        THREAD["Thread.target=answer_question"]
        BUFFER["Text Buffer"]
    end
    
    subgraph "Response Processing"
        EXTRACT["extract_floats()"]
        BBOX["extract_bbox()"]
        DRAW["ImageDraw.rectangle()"]
        UPDATE["gr.update()"]
    end
    
    subgraph "Output Display"
        TEXTOUT["Markdown Text Output"]
        IMGOUT["Annotated Image Output"]
    end
    
    IMG --> ENCODE
    PROMPT --> THREAD
    ENCODE --> THREAD
    THREAD --> STREAMER
    STREAMER --> BUFFER
    BUFFER --> TEXTOUT
    BUFFER --> EXTRACT
    EXTRACT --> BBOX
    BBOX --> DRAW
    DRAW --> UPDATE
    UPDATE --> IMGOUT
```

**Sources:** [gradio_demo.py:35-53](), [gradio_demo.py:55-84]()

## Model Integration and Device Management

Both demonstrations implement automatic device detection and model loading with support for CPU fallback. The standard demo uses the custom `Moondream` wrapper class, while the webcam demo uses the direct transformers interface.

### Device Configuration

Device detection follows a consistent pattern across both demos:
- Automatic GPU detection with dtype optimization
- CPU fallback option via command-line flag
- Device capability warnings for troubleshooting

[gradio_demo.py:17-25]() and [webcam_gradio_demo.py:15-23]() implement identical device detection logic using the `detect_device()` utility from the HuggingFace integration module.

### Model Loading Strategies

| Demo Type | Model Interface | Loading Method | Key Characteristics |
|-----------|----------------|----------------|-------------------|
| Standard | `Moondream` | `Moondream.from_pretrained()` | Custom wrapper with enhanced functionality |
| Webcam | `AutoModelForCausalLM` | `AutoModelForCausalLM.from_pretrained()` | Direct transformers integration |

**Sources:** [gradio_demo.py:27-32](), [webcam_gradio_demo.py:25-30]()

## Bounding Box Detection and Visualization

The standard demo includes sophisticated bounding box detection capabilities that automatically identify coordinate arrays in model responses and render visual annotations.

### Coordinate Extraction

The `extract_floats()` function uses regular expressions to identify coordinate arrays in the format `[x1, y1, x2, y2]` within generated text [gradio_demo.py:55-62](). This enables automatic detection of object localization responses without requiring special formatting.

### Visual Annotation Pipeline

When bounding box coordinates are detected, the `process_answer()` function:
1. Resizes the input image to 768 pixels for consistent display
2. Converts normalized coordinates to pixel coordinates
3. Draws red rectangles using PIL's ImageDraw functionality
4. Updates the Gradio interface with the annotated image

[gradio_demo.py:73-84]() implements this annotation pipeline with dynamic visibility control for the annotated image component.

## Streaming and Real-Time Processing

Both demonstrations implement streaming text generation for responsive user interaction, but with different architectural approaches.

### Text Streaming Implementation

The `answer_question()` function creates a `TextIteratorStreamer` instance and executes model inference in a separate thread to prevent UI blocking [gradio_demo.py:35-52](). This approach enables real-time text generation display as the model produces tokens.

### Webcam Live Processing

The webcam demo implements continuous processing through a global state management system:
- Global variables track the latest image and prompt [webcam_gradio_demo.py:77-88]()
- The `live_video()` function runs continuously, processing new frames when available [webcam_gradio_demo.py:90-99]()
- Event handlers update global state when inputs change

**Sources:** [gradio_demo.py:35-53](), [webcam_gradio_demo.py:80-99]()

## Interface Components and Event Handling

The Gradio interfaces utilize component-based layouts with event-driven interactions connecting user inputs to model processing functions.

### Standard Demo Interface

The main demo employs a two-column layout:
- Left column: Image upload and prompt input with submit button
- Right column: Text output and optional annotated image display

Event bindings connect user interactions to processing functions:
- Submit button triggers `answer_question()` [gradio_demo.py:102]()
- Text prompt supports Enter key submission [gradio_demo.py:103]()
- Output changes automatically trigger bounding box processing [gradio_demo.py:104]()

### Webcam Demo Interface

The streaming demo uses a simplified single-column layout optimized for continuous interaction:
- Top row: Prompt input with default value
- Bottom row: Streaming image input and live text output

The interface includes custom CSS styling for enhanced readability of markdown output [webcam_gradio_demo.py:56-65]().

**Sources:** [gradio_demo.py:87-106](), [webcam_gradio_demo.py:53-101]()

---

# Page: Video Redaction Application

# Video Redaction Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/promptable-video-redaction/.gitignore](recipes/promptable-video-redaction/.gitignore)
- [recipes/promptable-video-redaction/README.md](recipes/promptable-video-redaction/README.md)
- [recipes/promptable-video-redaction/app.py](recipes/promptable-video-redaction/app.py)
- [recipes/promptable-video-redaction/main.py](recipes/promptable-video-redaction/main.py)
- [recipes/promptable-video-redaction/packages.txt](recipes/promptable-video-redaction/packages.txt)
- [recipes/promptable-video-redaction/requirements.txt](recipes/promptable-video-redaction/requirements.txt)

</details>



This document covers the promptable video redaction application, a complete video processing system that uses Moondream's object detection capabilities to identify and visually redact objects in video streams. The application provides both web and command-line interfaces for processing videos with natural language object detection prompts.

For information about the core Moondream model architecture, see [Core Architecture](#2). For details about Moondream's object detection capabilities specifically, see [MoondreamModel](#2.1).

## System Overview

The video redaction application is a standalone recipe that demonstrates advanced usage of Moondream for real-world video processing tasks. It combines Moondream's vision-language capabilities with video processing infrastructure to create a complete object detection and redaction pipeline.

```mermaid
graph TB
    subgraph "User Interfaces"
        WEB["app.py - Gradio Web Interface"]
        CLI["main.py CLI - Command Line"]
    end
    
    subgraph "Core Processing Pipeline"
        LOAD["load_moondream()"]
        PROCESS["process_video()"]
        DESCRIBE["describe_frames()"]
        CREATE["create_detection_video()"]
    end
    
    subgraph "Detection Engine"
        FRAMEDET["detect_ads_in_frame()"]
        SINGLEDET["detect_ads_in_frame_single()"]
        TILEDET["split_frame_into_tiles()"]
        MERGE["merge_tile_detections()"]
    end
    
    subgraph "Visualization Renderers"
        CENSOR["Censor Style"]
        BBOX["Bounding Box Style"]
        HITMARKER["Hitmarker Style"]
        DRAW["draw_ad_boxes()"]
    end
    
    subgraph "Moondream Integration"
        MODEL["AutoModelForCausalLM"]
        TOKENIZER["AutoTokenizer"]
        DETECT["model.detect()"]
    end
    
    WEB --> PROCESS
    CLI --> PROCESS
    PROCESS --> DESCRIBE
    PROCESS --> CREATE
    DESCRIBE --> FRAMEDET
    FRAMEDET --> SINGLEDET
    FRAMEDET --> TILEDET
    TILEDET --> MERGE
    CREATE --> DRAW
    DRAW --> CENSOR
    DRAW --> BBOX
    DRAW --> HITMARKER
    LOAD --> MODEL
    LOAD --> TOKENIZER
    FRAMEDET --> DETECT
```

Sources: [recipes/promptable-video-redaction/app.py:1-198](), [recipes/promptable-video-redaction/main.py:1-741]()

## Core Processing Pipeline

The video redaction system follows a structured pipeline that processes videos frame-by-frame, applies object detection, and generates output videos with visual redactions.

### Video Processing Flow

```mermaid
graph LR
    subgraph "Input Processing"
        VIDEO["Input Video File"]
        PROPS["get_video_properties()"]
        CAP["cv2.VideoCapture"]
    end
    
    subgraph "Frame Analysis"
        FRAME["Frame Extraction"]
        GRID["Grid Splitting (Optional)"]
        DETECT["Object Detection"]
        FILTER["filter_temporal_outliers()"]
    end
    
    subgraph "Detection Methods"
        SINGLE["detect_ads_in_frame_single()"]
        MULTI["Grid-based Detection"]
        TILES["split_frame_into_tiles()"]
        COORDS["convert_tile_coords_to_frame()"]
        NMS["merge_tile_detections()"]
    end
    
    subgraph "Output Generation"
        RENDER["draw_ad_boxes()"]
        WRITER["cv2.VideoWriter"]
        FFMPEG["FFmpeg Conversion"]
        OUTPUT["Web-compatible MP4"]
    end
    
    VIDEO --> PROPS
    PROPS --> CAP
    CAP --> FRAME
    FRAME --> GRID
    FRAME --> DETECT
    GRID --> TILES
    TILES --> COORDS
    COORDS --> NMS
    DETECT --> SINGLE
    DETECT --> MULTI
    MULTI --> NMS
    DETECT --> FILTER
    FILTER --> RENDER
    RENDER --> WRITER
    WRITER --> FFMPEG
    FFMPEG --> OUTPUT
```

Sources: [recipes/promptable-video-redaction/main.py:455-501](), [recipes/promptable-video-redaction/main.py:503-615](), [recipes/promptable-video-redaction/main.py:617-655]()

### Frame Detection Architecture

The system supports two detection modes: single-frame detection for simpler cases and grid-based detection for improved accuracy on complex scenes.

| Detection Mode | Function | Use Case | Performance Impact |
|---|---|---|---|
| Single Frame | `detect_ads_in_frame_single()` | Basic object detection | Low overhead |
| Grid-based | `detect_ads_in_frame()` with rows/cols | Complex scenes, small objects | Higher compute cost |

#### Grid-based Detection Process

```mermaid
graph TD
    subgraph "Grid Processing Pipeline"
        FRAME["Original Frame"]
        SPLIT["split_frame_into_tiles(frame, rows, cols)"]
        TILES["Individual Tiles"]
        PROCESS["Process Each Tile"]
        CONVERT["convert_tile_coords_to_frame()"]
        MERGE["merge_tile_detections()"]
        RESULT["Final Detections"]
    end
    
    subgraph "Tile Coordinate System"
        TILECOORDS["Tile-relative Coordinates"]
        FRAMECOORDS["Frame-absolute Coordinates"]
        NORMALIZE["Normalized Coordinates [0,1]"]
    end
    
    FRAME --> SPLIT
    SPLIT --> TILES
    TILES --> PROCESS
    PROCESS --> TILECOORDS
    TILECOORDS --> CONVERT
    CONVERT --> FRAMECOORDS
    FRAMECOORDS --> NORMALIZE
    NORMALIZE --> MERGE
    MERGE --> RESULT
```

Sources: [recipes/promptable-video-redaction/main.py:72-122](), [recipes/promptable-video-redaction/main.py:124-179](), [recipes/promptable-video-redaction/main.py:181-223]()

## User Interface Components

### Gradio Web Interface

The web interface provides an interactive way to process videos with real-time parameter adjustment and progress feedback.

#### Interface Structure

```mermaid
graph TB
    subgraph "Gradio Components in app.py"
        UPLOAD["gr.Video - video_input"]
        DETECT["gr.Textbox - detect_input"]
        PROCESS["gr.Button - process_btn"]
        OUTPUT["gr.Video - video_output"]
        
        subgraph "Advanced Settings"
            STYLE["gr.Radio - box_style_input"]
            PRESET["gr.Dropdown - preset_input"]
            GRID["gr.Slider - rows_input, cols_input"]
            TEST["gr.Checkbox - test_mode_input"]
        end
    end
    
    subgraph "Backend Processing"
        HANDLER["process_video_file()"]
        COPY["File Copy to inputs/"]
        MAIN["process_video()"]
        CLEANUP["File Cleanup"]
    end
    
    UPLOAD --> HANDLER
    DETECT --> HANDLER
    STYLE --> HANDLER
    PRESET --> HANDLER
    GRID --> HANDLER
    TEST --> HANDLER
    PROCESS --> HANDLER
    HANDLER --> COPY
    COPY --> MAIN
    MAIN --> OUTPUT
    MAIN --> CLEANUP
```

Sources: [recipes/promptable-video-redaction/app.py:94-197](), [recipes/promptable-video-redaction/app.py:22-92]()

### Command Line Interface

The CLI provides batch processing capabilities with comprehensive argument parsing.

| Argument | Function | Default | Description |
|---|---|---|---|
| `--test` | Limits processing duration | False | Process first 3 seconds only |
| `--preset` | FFmpeg encoding preset | "medium" | Quality vs speed tradeoff |
| `--detect` | Object detection prompt | "face" | Natural language object description |
| `--rows` | Grid rows | 1 | Vertical grid divisions |
| `--cols` | Grid columns | 1 | Horizontal grid divisions |
| `--box-style` | Visualization style | "censor" | Output rendering method |

Sources: [recipes/promptable-video-redaction/main.py:657-737]()

## Detection and Visualization Methods

### Object Detection Integration

The system integrates with Moondream through the HuggingFace transformers interface, using the `model.detect()` method for object detection.

```mermaid
graph LR
    subgraph "Moondream Integration"
        LOAD["load_moondream()"]
        MODEL["AutoModelForCausalLM.from_pretrained()"]
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        CUDA["device_map: cuda"]
    end
    
    subgraph "Detection Pipeline"
        PIL["PIL.Image Conversion"]
        DETECT["model.detect(image, keyword)"]
        RESPONSE["Detection Response"]
        OBJECTS["objects List"]
        COORDS["x_min, y_min, x_max, y_max"]
    end
    
    subgraph "Validation"
        VALID["is_valid_box()"]
        SIZE["Size Constraints"]
        BOUNDS["Boundary Checks"]
    end
    
    LOAD --> MODEL
    LOAD --> TOKENIZER
    MODEL --> CUDA
    PIL --> DETECT
    DETECT --> RESPONSE
    RESPONSE --> OBJECTS
    OBJECTS --> COORDS
    COORDS --> VALID
    VALID --> SIZE
    VALID --> BOUNDS
```

Sources: [recipes/promptable-video-redaction/main.py:35-42](), [recipes/promptable-video-redaction/main.py:225-247](), [recipes/promptable-video-redaction/main.py:55-70]()

### Visualization Styles

The application supports three distinct visualization approaches for detected objects.

#### Style Implementation Details

```mermaid
graph TB
    subgraph "draw_ad_boxes() Implementation"
        INPUT["Frame + Detections"]
        COORDS["Coordinate Conversion"]
        BOUNDS["Boundary Validation"]
        STYLE["Style Selection"]
    end
    
    subgraph "Censor Style"
        CENSOR["cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,0), -1)"]
        BLACK["Solid Black Fill"]
    end
    
    subgraph "Bounding Box Style"
        BBOX["cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 3)"]
        LABEL["cv2.putText() with Background"]
        RED["Red Border + White Text"]
    end
    
    subgraph "Hitmarker Style"
        CENTER["Calculate Center Point"]
        CROSS["draw_hitmarker(frame, center_x, center_y)"]
        LINES["Four Diagonal Lines with Gap"]
        SHADOW["Shadow Effect"]
    end
    
    INPUT --> COORDS
    COORDS --> BOUNDS
    BOUNDS --> STYLE
    STYLE --> CENSOR
    STYLE --> BBOX
    STYLE --> CENTER
    CENSOR --> BLACK
    BBOX --> LABEL
    BBOX --> RED
    CENTER --> CROSS
    CROSS --> LINES
    CROSS --> SHADOW
```

Sources: [recipes/promptable-video-redaction/main.py:350-425](), [recipes/promptable-video-redaction/main.py:250-348]()

## Video Processing Infrastructure

### File Management System

The application maintains a structured file organization with automatic directory creation and cleanup.

| Directory | Purpose | Managed By |
|---|---|---|
| `inputs/` | Temporary uploaded videos | `process_video_file()` |
| `outputs/` | Final processed videos | `create_detection_video()` |

#### Video Properties and Constraints

```mermaid
graph LR
    subgraph "Video Analysis"
        PROPS["get_video_properties()"]
        FPS["Frame Rate"]
        COUNT["Frame Count"]
        DIMS["Width x Height"]
    end
    
    subgraph "Processing Constraints"
        TEST["TEST_MODE_DURATION = 3 seconds"]
        THRESH["IOU_THRESHOLD = 0.5"]
        FILTER["filter_temporal_outliers()"]
    end
    
    subgraph "Output Generation"
        TEMP["Temporary .mp4v File"]
        CONVERT["FFmpeg H.264 Conversion"]
        FAST["movflags +faststart"]
        WEB["Web-compatible Output"]
    end
    
    PROPS --> FPS
    PROPS --> COUNT
    PROPS --> DIMS
    FPS --> TEST
    COUNT --> TEST
    FILTER --> THRESH
    TEMP --> CONVERT
    CONVERT --> FAST
    FAST --> WEB
```

Sources: [recipes/promptable-video-redaction/main.py:44-53](), [recipes/promptable-video-redaction/main.py:8-33](), [recipes/promptable-video-redaction/main.py:577-615]()

### Performance Considerations

The system includes several optimizations for handling video processing workloads:

- **Test Mode**: Processes only first 3 seconds for parameter tuning [recipes/promptable-video-redaction/main.py:462-464]()
- **Temporal Filtering**: Removes unrealistic detections covering >90% of frame [recipes/promptable-video-redaction/main.py:427-453]()
- **IoU-based Merging**: Prevents duplicate detections in grid mode [recipes/promptable-video-redaction/main.py:124-179]()
- **GPU Acceleration**: Automatic CUDA device mapping for Moondream [recipes/promptable-video-redaction/main.py:37-39]()

Sources: [recipes/promptable-video-redaction/main.py:8-33](), [recipes/promptable-video-redaction/main.py:427-453](), [recipes/promptable-video-redaction/main.py:35-42](), [recipes/promptable-video-redaction/app.py:11-19]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/eval/coco_map.py](moondream/eval/coco_map.py)
- [moondream/eval/docvqa.py](moondream/eval/docvqa.py)
- [moondream/eval/eval_all.py](moondream/eval/eval_all.py)
- [moondream/eval/naturalbench.py](moondream/eval/naturalbench.py)
- [moondream/eval/pope.py](moondream/eval/pope.py)
- [moondream/eval/tallyqa.py](moondream/eval/tallyqa.py)
- [moondream/eval/utils.py](moondream/eval/utils.py)

</details>



This document covers the comprehensive evaluation framework for testing Moondream model performance across multiple vision-language benchmarks. The evaluation system measures capabilities including document understanding, visual question answering, object detection, counting, and hallucination detection.

For information about model training and finetuning, see [Finetuning](#6). For core model architecture details, see [Core Architecture](#2).

## Overview

The Moondream evaluation framework consists of modular benchmark implementations that test different aspects of vision-language understanding. The system is orchestrated through the `eval_all` function and supports both individual benchmark execution and comprehensive evaluation suites.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Orchestration Layer"
        EVALALL["eval_all()"]
        CREATE["create_model()"]
    end
    
    subgraph "VQA Benchmarks"
        DOCVQA["eval_docvqa()"]
        TEXTVQA["eval_textvqa()"] 
        CHARTQA["eval_chartqa()"]
        REALWORLD["eval_realworldqa()"]
        MMSTAR["eval_mmstar()"]
        NATURAL["eval_naturalbench()"]
        TALLY["eval_tallyqa()"]
    end
    
    subgraph "Object Detection"
        COCO["eval_coco_map()"]
    end
    
    subgraph "Hallucination Detection"  
        POPE["evaluate_pope()"]
    end
    
    subgraph "Specialized Tasks"
        COUNT["eval_countbenchqa()"]
    end
    
    subgraph "Core Model"
        MODEL["MoondreamModel"]
        ENCODE["encode_image()"]
        QUERY["query()"]
        DETECT["detect()"]
    end
    
    EVALALL --> CREATE
    CREATE --> MODEL
    EVALALL --> DOCVQA
    EVALALL --> TEXTVQA
    EVALALL --> CHARTQA
    EVALALL --> REALWORLD
    EVALALL --> MMSTAR
    EVALALL --> NATURAL
    EVALALL --> TALLY
    EVALALL --> COCO
    EVALALL --> POPE
    EVALALL --> COUNT
    
    DOCVQA --> MODEL
    TEXTVQA --> MODEL
    CHARTQA --> MODEL
    REALWORLD --> MODEL
    MMSTAR --> MODEL
    NATURAL --> MODEL
    TALLY --> MODEL
    COCO --> MODEL
    POPE --> MODEL
    COUNT --> MODEL
    
    MODEL --> ENCODE
    MODEL --> QUERY
    MODEL --> DETECT
```

**Sources:** [moondream/eval/eval_all.py:1-67]()

### Evaluation Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        IMG["Image"]
        QUESTION["Question/Prompt"]
        DATASET["Dataset Loader"]
    end
    
    subgraph "Model Inference"
        ENCODEIMG["model.encode_image()"]
        QUERYMODEL["model.query()"]
        DETECTMODEL["model.detect()"]
    end
    
    subgraph "Scoring"
        VQASCORER["VQAScorer"]
        ANLS["get_anls()"]
        IOU["calculate_iou()"]
        MAP["calculate_map()"]
    end
    
    subgraph "Results"
        METRICS["Accuracy/ANLS/mAP"]
        DETAILS["Detailed Results"]
    end
    
    DATASET --> IMG
    DATASET --> QUESTION
    IMG --> ENCODEIMG
    ENCODEIMG --> QUERYMODEL
    ENCODEIMG --> DETECTMODEL
    QUESTION --> QUERYMODEL
    
    QUERYMODEL --> VQASCORER
    QUERYMODEL --> ANLS
    DETECTMODEL --> IOU
    IOU --> MAP
    
    VQASCORER --> METRICS
    ANLS --> METRICS
    MAP --> METRICS
    METRICS --> DETAILS
```

**Sources:** [moondream/eval/utils.py:1-257](), [moondream/eval/docvqa.py:14-19](), [moondream/eval/coco_map.py:116-129]()

## Document Understanding Evaluation

### DocVQA Benchmark

The `eval_docvqa` function evaluates document understanding capabilities using the DocVQA dataset. It measures the model's ability to answer questions about document images using the ANLS (Average Normalized Levenshtein Similarity) metric.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Dataset | DocVQA validation split | `load_dataset("vikhyatk/docvqa-val", split="validation")` |
| Metric | ANLS scoring | `get_anls()` function with edit distance |
| Prompt Suffix | Constrain answer format | `" The answer should be a short text span taken verbatim from the document."` |

The evaluation process:

1. Load document images and question-answer pairs
2. Encode each image using `model.encode_image()`
3. Query the model with question + suffix prompt
4. Calculate ANLS score against ground truth answers
5. Return average ANLS and detailed results

```mermaid
graph TD
    subgraph "DocVQA Pipeline"
        DOCDATA["DocVQA Dataset"]
        IMGENC["Image Encoding"]
        PROMPT["Question + SUFFIX"]
        QUERY["model.query()"]
        ANLS["get_anls()"]
        RESULT["ANLS Score"]
    end
    
    DOCDATA --> IMGENC
    DOCDATA --> PROMPT
    IMGENC --> QUERY
    PROMPT --> QUERY
    QUERY --> ANLS
    ANLS --> RESULT
```

**Sources:** [moondream/eval/docvqa.py:22-63]()

### ANLS Metric Implementation

The ANLS metric normalizes edit distance between predicted and ground truth answers:

```python
def get_anls(s1, s2):
    s1 = s1.lower().strip()
    s2 = s2.lower().strip()
    iou = 1 - editdistance.eval(s1, s2) / max(len(s1), len(s2))
    anls = iou if iou >= 0.5 else 0.0
    return anls
```

**Sources:** [moondream/eval/docvqa.py:14-19]()

## Object Detection Evaluation

### COCO mAP Evaluation

The `eval_coco_map` function evaluates object detection performance using the COCO validation dataset. It calculates mean Average Precision (mAP) at IoU threshold 0.5.

| Component | Value | Description |
|-----------|-------|-------------|
| Dataset | `moondream/coco-val-2017-bbox-cleaned` | Cleaned COCO validation set |
| Classes | 108 COCO classes | Defined in `coco_classes` list |
| IoU Threshold | 0.5 | Intersection over Union threshold |
| Confidence | 1.0 | Default confidence for all detections |

```mermaid
graph TB
    subgraph "COCO mAP Pipeline"
        COCODATA["COCO Dataset"]
        GTBOXES["Ground Truth Boxes"]
        MODELDET["model.detect()"]
        PREDBOXES["Predicted Boxes"]
        IOUMATCH["IoU Matching"]
        MAP["calculate_map()"]
        TOTALMAP["Total mAP"]
    end
    
    COCODATA --> GTBOXES
    COCODATA --> MODELDET
    MODELDET --> PREDBOXES
    GTBOXES --> IOUMATCH
    PREDBOXES --> IOUMATCH
    IOUMATCH --> MAP
    MAP --> TOTALMAP
```

**Sources:** [moondream/eval/coco_map.py:222-291]()

### IoU and mAP Calculation

The evaluation implements standard object detection metrics:

- **IoU Calculation**: Intersection over Union between predicted and ground truth boxes
- **mAP Calculation**: Average Precision across confidence thresholds and recall levels
- **Box Matching**: Greedy matching of predictions to ground truth based on IoU threshold

**Sources:** [moondream/eval/coco_map.py:116-208]()

## Hallucination Detection

### POPE Evaluation

The POPE (Polling-based Object Probing Evaluation) benchmark tests the model's tendency to hallucinate objects that are not present in images. It uses yes/no questions across three difficulty levels.

| Split | Description | Evaluation Focus |
|-------|-------------|------------------|
| Random | Randomly selected objects | Basic hallucination detection |
| Popular | Frequently occurring objects | Common object hallucination |
| Adversarial | Objects likely to be hallucinated | Challenging hallucination cases |

The evaluation measures binary accuracy for each split:

```python
prompt = f"{question}\nAnswer yes or no."
model_answer = model.query(encoded_image, prompt)["answer"].strip()
correct = model_answer.lower() == answer.lower()
```

**Sources:** [moondream/eval/pope.py:11-55]()

## Counting and Numerical Reasoning

### TallyQA Evaluation

The `eval_tallyqa` function evaluates counting capabilities using questions that require precise numerical answers. It distinguishes between simple and complex counting scenarios.

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Simple Accuracy | Performance on straightforward counting | Exact match on simple questions |
| Full Accuracy | Overall counting performance | Exact match on all questions |

The evaluation uses a specific prompt prefix to constrain the answer format:

```python
PREFIX = "Look at the image carefully and count the objects. Answer with just a number, without any additional text. "
```

**Sources:** [moondream/eval/tallyqa.py:14-61]()

## Natural Language Understanding

### NaturalBench Evaluation

The `eval_naturalbench` function evaluates natural language understanding across different image-question combinations. It measures accuracy at multiple granularities:

| Accuracy Type | Description | Evaluation Method |
|---------------|-------------|-------------------|
| Overall | All individual answers | Per-answer accuracy |
| Image | Consistency across images | Both questions correct per image |
| Question | Consistency across questions | Both images correct per question |
| Group | Complete consistency | All four combinations correct |

**Sources:** [moondream/eval/naturalbench.py:10-83]()

## VQA Scoring Infrastructure

### VQAScorer Class

The `VQAScorer` class implements standardized VQA evaluation logic with text preprocessing and scoring:

```mermaid
graph LR
    subgraph "VQAScorer Processing"
        INPUT["Input Answer"]
        PUNCT["process_punctuation()"]
        DIGIT["process_digit_article()"]
        CONTRACTS["Contractions Handling"]
        SCORE["compute_score()"]
        OUTPUT["VQA Score"]
    end
    
    INPUT --> PUNCT
    PUNCT --> DIGIT
    DIGIT --> CONTRACTS
    CONTRACTS --> SCORE
    SCORE --> OUTPUT
```

Key preprocessing steps:
- Punctuation normalization
- Article removal (`a`, `an`, `the`)
- Number word conversion (`one` → `1`)
- Contraction expansion

**Sources:** [moondream/eval/utils.py:5-257]()

## Running Evaluations

### Individual Benchmark Execution

Each evaluation module can be run independently:

```bash
python -m moondream.eval.docvqa --model /path/to/model --debug
python -m moondream.eval.pope --model /path/to/model
python -m moondream.eval.coco_map --model /path/to/model --debug
```

### Comprehensive Evaluation Suite

The `eval_all` function orchestrates all benchmarks:

```python
def eval_all(model, skip=[]):
    evals = {
        "countbenchqa": eval_countbenchqa,
        "pope": evaluate_pope,
        "realworldqa": eval_realworldqa,
        "chartqa": eval_chartqa,
        "mmstar": eval_mmstar,
        "docvqa": eval_docvqa,
        "coco_map": eval_coco_map,
        "textvqa": eval_textvqa,
        "naturalbench": eval_naturalbench,
        "tallyqa": eval_tallyqa,
    }
```

**Sources:** [moondream/eval/eval_all.py:30-52]()

### Device Configuration

All evaluation scripts include automatic device selection:

```python
if torch.cuda.is_available():
    torch.set_default_device("cuda")
elif torch.backends.mps.is_available():
    torch.set_default_device("mps")
```

**Sources:** [moondream/eval/docvqa.py:71-74](), [moondream/eval/pope.py:64-67]()

---

# Page: Document and Text VQA Evaluation

# Document and Text VQA Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/eval/docvqa.py](moondream/eval/docvqa.py)
- [moondream/eval/pope.py](moondream/eval/pope.py)
- [moondream/eval/tallyqa.py](moondream/eval/tallyqa.py)
- [moondream/eval/textvqa.py](moondream/eval/textvqa.py)

</details>



This document covers the evaluation framework for document understanding and text-based visual question answering (VQA) tasks. The system provides specialized evaluation pipelines for DocVQA and TextVQA benchmarks, which test the model's ability to read and understand text within images and documents.

For evaluation on other VQA benchmarks like ChartQA and RealWorldQA, see [Chart QA and Real-World QA](#5.2). For the complete evaluation orchestration system, see [Comprehensive Evaluation Suite](#5.3).

## Evaluation Framework Overview

The document and text VQA evaluation system consists of two primary benchmark evaluations that test different aspects of text understanding in visual contexts:

```mermaid
graph TD
    subgraph "Document & Text VQA Evaluation"
        DOCVQA["eval_docvqa()"]
        TEXTVQA["eval_textvqa()"]
    end
    
    subgraph "Data Sources"
        DOCVQADS["vikhyatk/docvqa-val"]
        TEXTVQADS["vikhyatk/textvqa_val"]
    end
    
    subgraph "Model Interface"
        MODEL["MoondreamModel"]
        ENCODE["encode_image()"]
        QUERY["query()"]
    end
    
    subgraph "Scoring Systems"
        ANLS["get_anls()"]
        VQASCORER["VQAScorer"]
    end
    
    subgraph "Results"
        DOCRESULT["ANLS Score + Details"]
        TEXTRESULT["VQA Score + Details"]
    end
    
    DOCVQADS --> DOCVQA
    TEXTVQADS --> TEXTVQA
    
    DOCVQA --> MODEL
    TEXTVQA --> MODEL
    
    MODEL --> ENCODE
    MODEL --> QUERY
    
    DOCVQA --> ANLS
    TEXTVQA --> VQASCORER
    
    ANLS --> DOCRESULT
    VQASCORER --> TEXTRESULT
```

Sources: [moondream/eval/docvqa.py:1-84](), [moondream/eval/textvqa.py:1-73]()

## DocVQA Evaluation

The DocVQA evaluation tests the model's ability to answer questions about documents by extracting specific text spans. The evaluation uses the ANLS (Average Normalized Levenshtein Similarity) metric to measure how accurately the model can locate and extract relevant information from document images.

### DocVQA Implementation Details

| Component | Description | Location |
|-----------|-------------|----------|
| Dataset | `vikhyatk/docvqa-val` validation split | [moondream/eval/docvqa.py:23]() |
| Metric | ANLS (Average Normalized Levenshtein Similarity) | [moondream/eval/docvqa.py:14-19]() |
| Question Suffix | "The answer should be a short text span taken verbatim from the document." | [moondream/eval/docvqa.py:11]() |
| Function | `eval_docvqa(model, debug=False)` | [moondream/eval/docvqa.py:22]() |

The ANLS metric calculation uses edit distance to measure similarity:

```mermaid
graph LR
    subgraph "ANLS Calculation"
        S1["Model Answer"]
        S2["Ground Truth"]
        EDITDIST["editdistance.eval()"]
        IOU["IoU = 1 - edit_distance/max_length"]
        ANLS["ANLS = IoU if IoU >= 0.5 else 0.0"]
    end
    
    S1 --> EDITDIST
    S2 --> EDITDIST
    EDITDIST --> IOU
    IOU --> ANLS
```

Sources: [moondream/eval/docvqa.py:14-19]()

### DocVQA Evaluation Loop

The evaluation processes each document image and its associated question-answer pairs:

```mermaid
graph TD
    subgraph "DocVQA Evaluation Process"
        DATASET["docvqa_val dataset"]
        IMAGE["row['image']"]
        ENCODE["model.encode_image()"]
        QALOOP["For each QA pair"]
        QUESTION["qa['question'] + SUFFIX"]
        QUERY["model.query()"]
        SCORE["get_anls()"]
        AGGREGATE["Average ANLS"]
    end
    
    DATASET --> IMAGE
    IMAGE --> ENCODE
    ENCODE --> QALOOP
    QALOOP --> QUESTION
    QUESTION --> QUERY
    QUERY --> SCORE
    SCORE --> AGGREGATE
    
    QALOOP --> QALOOP
```

Sources: [moondream/eval/docvqa.py:28-62]()

## TextVQA Evaluation

The TextVQA evaluation focuses on reading and understanding text within natural images, requiring the model to process visual text and answer questions about it. This evaluation uses the `VQAScorer` utility for more flexible answer matching.

### TextVQA Implementation Details

| Component | Description | Location |
|-----------|-------------|----------|
| Dataset | `vikhyatk/textvqa_val` validation split | [moondream/eval/textvqa.py:16]() |
| Metric | VQAScorer (flexible text matching) | [moondream/eval/textvqa.py:10,18]() |
| Question Prefix | "Read the text in the image and provide a brief lowercase answer. Respond 'unanswerable' only if there is no plausible answer." | [moondream/eval/textvqa.py:12]() |
| Function | `eval_textvqa(model, debug=False)` | [moondream/eval/textvqa.py:15]() |

### TextVQA Evaluation Flow

```mermaid
graph TD
    subgraph "TextVQA Evaluation Process"
        DATASET["textvqa_val dataset"]
        IMAGE["row['image']"]
        ENCODE["model.encode_image()"]
        QUESTION["PREFIX + row['question']"]
        QUERY["model.query()"]
        SCORER["VQAScorer.compute_score()"]
        RESULT["Score & Results"]
    end
    
    DATASET --> IMAGE
    IMAGE --> ENCODE
    ENCODE --> QUESTION
    QUESTION --> QUERY
    QUERY --> SCORER
    SCORER --> RESULT
```

Sources: [moondream/eval/textvqa.py:24-51]()

## Common Evaluation Patterns

Both DocVQA and TextVQA evaluations follow similar architectural patterns:

### Model Initialization Pattern

```mermaid
graph TD
    subgraph "Model Setup Pattern"
        DEVICE["Device Detection (CUDA/MPS)"]
        CONFIG["MoondreamConfig()"]
        MODEL["MoondreamModel(config)"]
        WEIGHTS["load_weights_into_model()"]
        COMPILE["model.compile()"]
    end
    
    DEVICE --> CONFIG
    CONFIG --> MODEL
    MODEL --> WEIGHTS
    WEIGHTS --> COMPILE
```

Sources: [moondream/eval/docvqa.py:71-79](), [moondream/eval/textvqa.py:60-68]()

### Evaluation Result Structure

Both evaluations return structured results containing:

| Field | DocVQA | TextVQA |
|-------|--------|---------|
| Primary Score | `anls` (float) | `score` (float) |
| Detailed Results | `results` (list of dicts) | `results` (list of dicts) |
| Individual Fields | `question`, `ground_truth`, `model_answer`, `anls` | `question`, `ground_truth`, `model_answer`, `score` |

Sources: [moondream/eval/docvqa.py:59-62](), [moondream/eval/textvqa.py:51]()

## Debug and Interactive Features

Both evaluation modules support debug mode for detailed inspection:

```mermaid
graph LR
    subgraph "Debug Mode Features"
        PRINT["Print Questions/Answers"]
        SCORE["Show Individual Scores"]
        AVERAGE["Running Average Display"]
        PROGRESS["Disable Progress Bar"]
    end
    
    PRINT --> SCORE
    SCORE --> AVERAGE
    AVERAGE --> PROGRESS
```

Sources: [moondream/eval/docvqa.py:50-56](), [moondream/eval/textvqa.py:43-49]()

## Usage Examples

### Command Line Usage

Both evaluations can be run as standalone scripts:

```bash
# DocVQA evaluation
python -m moondream.eval.docvqa --model /path/to/model [--debug]

# TextVQA evaluation  
python -m moondream.eval.textvqa --model /path/to/model [--debug]
```

### Programmatic Usage

```python
from moondream.eval.docvqa import eval_docvqa
from moondream.eval.textvqa import eval_textvqa

# Run evaluations
docvqa_result = eval_docvqa(model, debug=False)
textvqa_result = eval_textvqa(model, debug=False)

print(f"DocVQA ANLS: {docvqa_result['anls']:.4f}")
print(f"TextVQA Score: {textvqa_result['score']:.2f}")
```

Sources: [moondream/eval/docvqa.py:65-84](), [moondream/eval/textvqa.py:54-73]()

---

# Page: Chart QA and Real-World QA

# Chart QA and Real-World QA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/eval/chartqa.py](moondream/eval/chartqa.py)
- [moondream/eval/realworldqa.py](moondream/eval/realworldqa.py)

</details>



This page covers the evaluation of Moondream models on two specific visual question answering benchmarks: ChartQA and RealWorldQA. These evaluations test the model's ability to understand and reason about charts/graphs and real-world images respectively.

For document and text-based VQA evaluation, see [Document and Text VQA Evaluation](#5.1). For the complete evaluation orchestration system, see [Comprehensive Evaluation Suite](#5.3).

## Purpose and Scope

The ChartQA and RealWorldQA evaluations assess different aspects of visual reasoning:

- **ChartQA**: Tests the model's ability to analyze charts, graphs, and data visualizations, requiring both visual perception and numerical reasoning
- **RealWorldQA**: Evaluates understanding of everyday real-world images with practical question-answering scenarios

Both evaluations are implemented as standalone Python modules that can be run independently or as part of the broader evaluation suite.

## Evaluation Overview

Both benchmarks follow a similar evaluation pattern but differ in their complexity and scoring mechanisms:

```mermaid
graph TB
    subgraph "ChartQA Evaluation Flow"
        CQA_DS["vikhyatk/chartqa Dataset"]
        CQA_IMG["Chart Image"]
        CQA_QA["Question-Answer Pairs"]
        CQA_PREFIX["Analysis Prefix"]
        CQA_RELAX["Relaxed Correctness Metric"]
        
        CQA_DS --> CQA_IMG
        CQA_DS --> CQA_QA
        CQA_QA --> CQA_PREFIX
        CQA_PREFIX --> CQA_RELAX
    end
    
    subgraph "RealWorldQA Evaluation Flow"
        RWQ_DS["lmms-lab/RealWorldQA Dataset"]
        RWQ_IMG["Real-world Image"]
        RWQ_Q["Single Question"]
        RWQ_EXACT["Exact Match Evaluation"]
        
        RWQ_DS --> RWQ_IMG
        RWQ_DS --> RWQ_Q
        RWQ_Q --> RWQ_EXACT
    end
    
    subgraph "Common Model Interface"
        MODEL["MoondreamModel"]
        ENCODE["encode_image()"]
        QUERY["query()"]
        
        MODEL --> ENCODE
        MODEL --> QUERY
    end
    
    CQA_PREFIX --> QUERY
    RWQ_Q --> QUERY
    CQA_IMG --> ENCODE
    RWQ_IMG --> ENCODE
```

**Sources:** [moondream/eval/chartqa.py:59-131](), [moondream/eval/realworldqa.py:12-53]()

## ChartQA Evaluation

### Dataset and Preprocessing

ChartQA uses the `vikhyatk/chartqa` dataset and applies a specific prefix to enhance model performance on chart analysis tasks:

| Component | Details |
|-----------|---------|
| Dataset | `vikhyatk/chartqa` (test split) |
| Prefix | "Analyze the chart carefully, consider both visual features and data values, and provide a precise answer without any additional explanation or formatting." |
| Question Sources | Human-generated and augmented questions |
| Answer Types | Single values and JSON lists |

### Relaxed Correctness Metric

ChartQA implements a sophisticated scoring mechanism that accounts for minor numerical inaccuracies:

```mermaid
graph LR
    subgraph "Answer Processing"
        TARGET["Target Answer"]
        PREDICTION["Model Prediction"]
        
        TARGET --> PARSE_T["_to_float()"]
        PREDICTION --> PARSE_P["_to_float()"]
    end
    
    subgraph "Evaluation Logic"
        PARSE_T --> IS_NUMERIC{"Both Numeric?"}
        PARSE_P --> IS_NUMERIC
        
        IS_NUMERIC -->|Yes| REL_CHANGE["Calculate Relative Change"]
        IS_NUMERIC -->|No| EXACT_MATCH["Exact String Match"]
        
        REL_CHANGE --> TOLERANCE{"≤ 5% Tolerance?"}
        TOLERANCE -->|Yes| CORRECT["Correct"]
        TOLERANCE -->|No| INCORRECT["Incorrect"]
        EXACT_MATCH --> RESULT["String Comparison Result"]
    end
    
    subgraph "Special Handling"
        PERCENTAGE["Percentage Conversion"]
        JSON_LIST["JSON List Parsing"]
        MULTI_ANSWER["Multi-part Answers"]
        
        PERCENTAGE --> PARSE_T
        JSON_LIST --> MULTI_ANSWER
    end
```

**Sources:** [moondream/eval/chartqa.py:16-57](), [moondream/eval/chartqa.py:78-104]()

### Implementation Details

The `eval_chartqa` function processes each chart image and its associated question-answer pairs:

- **Image Encoding**: Uses `model.encode_image()` for efficient batch processing
- **Question Processing**: Prepends the analysis prefix to each question
- **Multi-answer Support**: Handles both single answers and JSON lists
- **Source Tracking**: Separately tracks human vs. augmented question performance

The function returns accuracy metrics for both human-generated questions and the total dataset, along with detailed results for each question-answer pair.

**Sources:** [moondream/eval/chartqa.py:59-131]()

## RealWorldQA Evaluation

### Dataset and Approach

RealWorldQA provides a simpler evaluation framework focused on practical real-world scenarios:

| Component | Details |
|-----------|---------|
| Dataset | `lmms-lab/RealWorldQA` (test split) |
| Question Format | Single question per image |
| Evaluation Method | Case-insensitive exact match |
| Answer Processing | String comparison with whitespace trimming |

### Evaluation Process

```mermaid
graph TB
    subgraph "RealWorldQA Pipeline"
        DATASET["RealWorldQA Dataset"]
        IMAGE["Real-world Image"]
        QUESTION["Question Text"]
        GROUND_TRUTH["Ground Truth Answer"]
        
        DATASET --> IMAGE
        DATASET --> QUESTION  
        DATASET --> GROUND_TRUTH
        
        IMAGE --> MODEL_QUERY["model.query(image, question)"]
        QUESTION --> MODEL_QUERY
        
        MODEL_QUERY --> MODEL_ANSWER["Model Answer"]
        
        MODEL_ANSWER --> NORMALIZE_M["strip().lower()"]
        GROUND_TRUTH --> NORMALIZE_G["strip().lower()"]
        
        NORMALIZE_M --> COMPARE["String Comparison"]
        NORMALIZE_G --> COMPARE
        
        COMPARE --> RESULT["is_correct Boolean"]
    end
    
    subgraph "Result Collection"
        RESULT --> ACCURACY["Overall Accuracy"]
        RESULT --> DETAILS["Detailed Results"]
        DETAILS --> DEBUG_INFO["Debug Information"]
    end
```

**Sources:** [moondream/eval/realworldqa.py:12-53]()

## Model Integration

Both evaluation scripts follow the same model initialization pattern:

```mermaid
graph LR
    subgraph "Model Setup"
        CONFIG["MoondreamConfig()"]
        MODEL_INIT["MoondreamModel(config)"]
        WEIGHTS["load_weights_into_model()"]
        COMPILE["model.compile()"]
        
        CONFIG --> MODEL_INIT
        MODEL_INIT --> WEIGHTS
        WEIGHTS --> COMPILE
    end
    
    subgraph "Device Selection"
        CUDA_CHECK{"CUDA Available?"}
        MPS_CHECK{"MPS Available?"}
        CPU_FALLBACK["CPU"]
        
        CUDA_CHECK -->|Yes| CUDA_DEVICE["cuda"]
        CUDA_CHECK -->|No| MPS_CHECK
        MPS_CHECK -->|Yes| MPS_DEVICE["mps"]
        MPS_CHECK -->|No| CPU_FALLBACK
    end
    
    subgraph "Evaluation Execution"
        COMPILE --> EVAL_FUNC["eval_chartqa() / eval_realworldqa()"]
        EVAL_FUNC --> RESULTS["Evaluation Results"]
    end
```

**Sources:** [moondream/eval/chartqa.py:140-148](), [moondream/eval/realworldqa.py:62-70]()

## Results Structure

Both evaluations return structured results that can be consumed by the broader evaluation framework:

### ChartQA Results

| Field | Type | Description |
|-------|------|-------------|
| `human_acc` | float | Accuracy on human-generated questions (%) |
| `total_acc` | float | Overall accuracy across all questions (%) |
| `results` | list | Detailed per-question results |

### RealWorldQA Results

| Field | Type | Description |
|-------|------|-------------|
| `acc` | float | Overall accuracy (%) |
| `correct_count` | int | Number of correct answers |
| `total_count` | int | Total number of questions |
| `results` | list | Detailed per-question results |

Each detailed result entry contains the question, ground truth answer, model answer, correctness flag, and additional metadata specific to the benchmark.

**Sources:** [moondream/eval/chartqa.py:127-131](), [moondream/eval/realworldqa.py:48-53]()

---

# Page: Comprehensive Evaluation Suite

# Comprehensive Evaluation Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/eval/coco_map.py](moondream/eval/coco_map.py)
- [moondream/eval/eval_all.py](moondream/eval/eval_all.py)
- [moondream/eval/naturalbench.py](moondream/eval/naturalbench.py)
- [moondream/eval/utils.py](moondream/eval/utils.py)

</details>



## Purpose and Scope

This document covers the comprehensive evaluation orchestration system and supporting utilities that enable systematic testing of Moondream models across multiple benchmarks. The evaluation suite provides centralized coordination of all benchmark evaluations, standardized VQA scoring utilities, and specialized evaluation modules for additional tasks beyond basic document and chart understanding.

For specific benchmark implementations like DocVQA and TextVQA, see [Document and Text VQA Evaluation](#5.1). For ChartQA and RealWorldQA details, see [Chart QA and Real-World QA](#5.2).

## Evaluation Orchestration System

The central evaluation orchestrator is implemented in `eval_all` function, which coordinates execution of all available benchmark evaluations in a unified workflow.

```mermaid
graph TD
    subgraph "Evaluation Orchestration"
        EvalAll["eval_all()"]
        CreateModel["create_model()"]
        ModelInstance["MoondreamModel instance"]
    end
    
    subgraph "Benchmark Registry"
        EvalDict["evals dictionary"]
        CountBench["eval_countbenchqa"]
        Pope["evaluate_pope"] 
        RealWorld["eval_realworldqa"]
        ChartQA["eval_chartqa"]
        MMStar["eval_mmstar"]
        DocVQA["eval_docvqa"]
        CocoMap["eval_coco_map"]
        TextVQA["eval_textvqa"]
        NaturalBench["eval_naturalbench"]
        TallyQA["eval_tallyqa"]
    end
    
    subgraph "Model Loading"
        Config["MoondreamConfig"]
        LoadWeights["load_weights_into_model()"]
        Compile["model.compile()"]
    end
    
    CreateModel --> Config
    CreateModel --> ModelInstance
    CreateModel --> LoadWeights
    CreateModel --> Compile
    
    EvalAll --> EvalDict
    EvalDict --> CountBench
    EvalDict --> Pope
    EvalDict --> RealWorld
    EvalDict --> ChartQA
    EvalDict --> MMStar
    EvalDict --> DocVQA
    EvalDict --> CocoMap
    EvalDict --> TextVQA
    EvalDict --> NaturalBench
    EvalDict --> TallyQA
    
    ModelInstance --> EvalAll
```

**Sources:** [moondream/eval/eval_all.py:22-52]()

The orchestrator maintains a registry of evaluation functions and executes them sequentially, collecting results for comprehensive model assessment.

| Function | Purpose | Output Metrics |
|----------|---------|----------------|
| `eval_countbenchqa` | Counting benchmark evaluation | Accuracy scores |
| `evaluate_pope` | Hallucination detection | Binary classification metrics |
| `eval_realworldqa` | Real-world question answering | VQA accuracy |
| `eval_chartqa` | Chart understanding | ANLS and accuracy scores |
| `eval_mmstar` | Multi-modal reasoning | Accuracy across categories |
| `eval_docvqa` | Document VQA | ANLS scores |
| `eval_coco_map` | Object detection | mAP scores |
| `eval_textvqa` | Text-based VQA | VQA accuracy |
| `eval_naturalbench` | Natural image understanding | Multi-dimensional accuracy |
| `eval_tallyqa` | Counting in natural images | Accuracy scores |

**Sources:** [moondream/eval/eval_all.py:31-42]()

## VQA Scoring Utilities

The `VQAScorer` class provides standardized answer processing and scoring for Visual Question Answering tasks, implementing the official VQA evaluation protocol.

```mermaid
graph TD
    subgraph "VQAScorer Pipeline"
        Input["Raw Answer Text"]
        ProcessPunct["process_punctuation()"]
        ProcessDigit["process_digit_article()"]
        ProcessAnswer["process_answer()"]
        ComputeScore["compute_score()"]
        Output["VQA Score"]
    end
    
    subgraph "Text Normalization"
        Contractions["contractions dict"]
        ManualMap["manualMap dict"]
        Articles["articles list"]
        PunctRegex["punctuation regex"]
    end
    
    subgraph "Scoring Logic"
        GTAnswers["Ground Truth Answers"]
        MatchingLogic["Matching Logic"]
        ScoreCalc["Score Calculation"]
    end
    
    Input --> ProcessAnswer
    ProcessAnswer --> ProcessPunct
    ProcessAnswer --> ProcessDigit
    ProcessPunct --> PunctRegex
    ProcessDigit --> Contractions
    ProcessDigit --> ManualMap
    ProcessDigit --> Articles
    
    ProcessAnswer --> ComputeScore
    GTAnswers --> ComputeScore
    ComputeScore --> MatchingLogic
    MatchingLogic --> ScoreCalc
    ScoreCalc --> Output
```

**Sources:** [moondream/eval/utils.py:5-257]()

### Text Processing Pipeline

The VQA scorer implements comprehensive text normalization:

1. **Punctuation Processing**: Removes or normalizes punctuation marks while preserving numeric formatting
2. **Contraction Expansion**: Standardizes contractions using a comprehensive mapping dictionary
3. **Digit/Article Normalization**: Converts spelled-out numbers to digits and removes articles
4. **Answer Matching**: Implements VQA-style scoring where answers need 3+ annotator agreement

**Sources:** [moondream/eval/utils.py:175-199](), [moondream/eval/utils.py:225-256]()

## NaturalBench Evaluation

The NaturalBench evaluation assesses model performance on natural image understanding with multi-dimensional accuracy metrics.

```mermaid
graph LR
    subgraph "NaturalBench Dataset"
        Dataset["BaiqiL/NaturalBench"]
        Image0["Image_0"]
        Image1["Image_1"] 
        Question0["Question_0"]
        Question1["Question_1"]
    end
    
    subgraph "Question Processing"
        YesNo["yes_no questions"]
        Suffix["Answer yes or no suffix"]
        Prompts["4 prompt combinations"]
    end
    
    subgraph "Model Inference"
        EncodeImage["model.encode_image()"]
        Query["model.query()"]
        Answers["4 answer outputs"]
    end
    
    subgraph "Accuracy Calculation"
        OverallAcc["overall_acc"]
        ImageAcc["image_acc"] 
        QuestionAcc["question_acc"]
        GroupAcc["group_acc"]
    end
    
    Dataset --> Image0
    Dataset --> Image1
    Dataset --> Question0
    Dataset --> Question1
    
    YesNo --> Suffix
    Question0 --> Prompts
    Question1 --> Prompts
    
    Image0 --> EncodeImage
    Image1 --> EncodeImage
    Prompts --> Query
    EncodeImage --> Query
    Query --> Answers
    
    Answers --> OverallAcc
    Answers --> ImageAcc
    Answers --> QuestionAcc
    Answers --> GroupAcc
```

**Sources:** [moondream/eval/naturalbench.py:10-83]()

The evaluation computes four distinct accuracy metrics:
- **Overall Accuracy**: Individual question-answer pair accuracy
- **Image Accuracy**: Accuracy across questions for the same image
- **Question Accuracy**: Accuracy across images for the same question
- **Group Accuracy**: Perfect accuracy across all four combinations

**Sources:** [moondream/eval/naturalbench.py:53-69]()

## Object Detection Evaluation (COCO mAP)

The COCO mAP evaluation assesses object detection performance using Intersection over Union (IoU) and mean Average Precision (mAP) calculations.

```mermaid
graph TD
    subgraph "COCO Dataset Processing"
        CocoDataset["COCO validation dataset"]
        ImageData["Image + bbox annotations"]
        ObjectLabels["COCO class labels"]
    end
    
    subgraph "Ground Truth Processing" 
        GTBoxes["Ground truth bboxes"]
        LabelMapping["label → bbox mapping"]
        CocoClasses["coco_classes list"]
    end
    
    subgraph "Model Detection"
        ModelDetect["model.detect()"]
        PredBoxes["Predicted bboxes"]
        Confidence["Confidence scores"]
    end
    
    subgraph "mAP Calculation"
        CalcIoU["calculate_iou()"]
        CalcMAP["calculate_map()"]
        IoUThreshold["IoU threshold (0.5)"]
        APScoring["Average Precision"]
    end
    
    CocoDataset --> ImageData
    ImageData --> GTBoxes
    GTBoxes --> LabelMapping
    CocoClasses --> ObjectLabels
    
    ImageData --> ModelDetect
    ModelDetect --> PredBoxes
    PredBoxes --> Confidence
    
    GTBoxes --> CalcMAP
    PredBoxes --> CalcMAP
    CalcMAP --> CalcIoU
    IoUThreshold --> CalcIoU
    CalcIoU --> APScoring
```

**Sources:** [moondream/eval/coco_map.py:15-291]()

### mAP Calculation Pipeline

The mAP calculation follows standard object detection evaluation protocols:

1. **IoU Computation**: Calculates intersection over union between predicted and ground truth boxes
2. **Confidence Ranking**: Sorts predictions by confidence scores
3. **True/False Positive Assignment**: Matches predictions to ground truth using IoU threshold
4. **Precision-Recall Curve**: Computes precision at different recall levels
5. **Average Precision**: Integrates precision-recall curve using 11-point interpolation

**Sources:** [moondream/eval/coco_map.py:116-207]()

## Integration and Usage Patterns

The evaluation suite supports both standalone benchmark execution and comprehensive model assessment through the unified interface.

```mermaid
graph LR
    subgraph "CLI Usage"
        MainScript["python -m moondream.eval.eval_all"]
        ModelArg["--model path/to/model"]
        DeviceSetup["Device setup (CUDA/MPS)"]
    end
    
    subgraph "Programmatic Usage"
        CreateModelFunc["create_model()"]
        EvalAllFunc["eval_all()"]
        SkipParam["skip parameter"]
        ResultsDict["results dictionary"]
    end
    
    subgraph "Individual Benchmarks"
        SingleEval["python -m moondream.eval.naturalbench"]
        DebugMode["--debug flag"]
        DetailedOutput["Detailed evaluation output"]
    end
    
    MainScript --> ModelArg
    MainScript --> DeviceSetup
    MainScript --> CreateModelFunc
    CreateModelFunc --> EvalAllFunc
    
    EvalAllFunc --> SkipParam
    EvalAllFunc --> ResultsDict
    
    SingleEval --> DebugMode
    SingleEval --> DetailedOutput
```

**Sources:** [moondream/eval/eval_all.py:55-66](), [moondream/eval/naturalbench.py:86-109]()

The evaluation framework provides flexible execution modes:
- **Comprehensive Evaluation**: Run all benchmarks through `eval_all`
- **Selective Evaluation**: Skip specific benchmarks using the `skip` parameter
- **Individual Benchmark**: Execute single evaluations with detailed debugging
- **Debug Mode**: Enable verbose output for development and analysis

**Sources:** [moondream/eval/eval_all.py:30-52](), [moondream/eval/naturalbench.py:45-76]()

---

# Page: Finetuning

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [moondream/eval/waste_detection.py](moondream/eval/waste_detection.py)
- [moondream/finetune/README.md](moondream/finetune/README.md)
- [moondream/finetune/__init__.py](moondream/finetune/__init__.py)
- [moondream/finetune/finetune_region.py](moondream/finetune/finetune_region.py)
- [moondream/finetune/finetune_text.py](moondream/finetune/finetune_text.py)

</details>



This document covers the finetuning capabilities of the Moondream system, which allows adaptation of pre-trained models for specific tasks and domains. The finetuning system supports two primary modes: text encoder finetuning for improved image description and question answering, and region encoder finetuning for object detection and spatial understanding tasks.

For information about model evaluation after finetuning, see [Model Evaluation](#5). For details about the core model architecture being finetuned, see [Core Architecture](#2).

## System Overview

The finetuning system operates on the pre-trained `MoondreamModel` by selectively training specific components while keeping others frozen. The system supports two distinct finetuning pathways that can be executed independently.

```mermaid
graph TB
    subgraph "Input Models and Data"
        BASEMODEL["model.safetensors<br/>(Base Model)"]
        DOCCIDATA["DocciDataset<br/>(google/docci)"]
        WASTEDATA["WasteDetection<br/>(moondream/waste_detection)"]
    end
    
    subgraph "Finetuning Orchestration"
        TEXTFT["finetune_text.py"]
        REGIONFT["finetune_region.py"]
        CONFIG["MoondreamConfig"]
        WEIGHTS["load_weights_into_model"]
    end
    
    subgraph "Core Model Components"
        MODEL["MoondreamModel"]
        TEXTENC["model.text<br/>(Text Encoder)"]
        REGIONENC["model.region<br/>(Region Encoder)"]
        VISIONENC["model.vision<br/>(Vision Encoder)"]
    end
    
    subgraph "Training Infrastructure"
        WANDB["Weights & Biases<br/>(wandb)"]
        OPTIM["AdamW/AdamW8bit<br/>(Optimizers)"]
        SCHED["lr_schedule<br/>(Learning Rate)"]
        LOSS["text_loss / region_loss"]
    end
    
    subgraph "Output"
        FINETUNED["*.safetensors<br/>(Finetuned Model)"]
        EVAL["Evaluation Scripts"]
    end
    
    BASEMODEL --> WEIGHTS
    WEIGHTS --> MODEL
    CONFIG --> MODEL
    
    DOCCIDATA --> TEXTFT
    WASTEDATA --> REGIONFT
    
    TEXTFT --> TEXTENC
    REGIONFT --> REGIONENC
    
    MODEL --> TEXTENC
    MODEL --> REGIONENC
    MODEL --> VISIONENC
    
    TEXTFT --> WANDB
    REGIONFT --> WANDB
    TEXTFT --> OPTIM
    REGIONFT --> OPTIM
    
    OPTIM --> SCHED
    TEXTFT --> LOSS
    REGIONFT --> LOSS
    
    TEXTFT --> FINETUNED
    REGIONFT --> FINETUNED
    FINETUNED --> EVAL
    
    style TEXTFT fill:#ffeeee
    style REGIONFT fill:#eeffee
    style MODEL fill:#eeeeff
```

Sources: [moondream/finetune/finetune_text.py:1-164](), [moondream/finetune/finetune_region.py:1-265](), [moondream/finetune/README.md:1-112]()

## Training Infrastructure Components

The finetuning system utilizes a common infrastructure for both text and region encoder training, built around several key components that handle optimization, monitoring, and model persistence.

```mermaid
graph TD
    subgraph "Optimization Layer"
        ADAMW8["AdamW8bit<br/>bitsandbytes.optim"]
        ADAMW["AdamW<br/>bitsandbytes.optim"]
        LRSCHED["lr_schedule<br/>(Cosine with Warmup)"]
        GRADACCUM["Gradient Accumulation<br/>(GRAD_ACCUM_STEPS)"]
    end
    
    subgraph "Monitoring and Logging"
        WANDBINIT["wandb.init<br/>(project='moondream-ft')"]
        WANDBLOG["wandb.log<br/>(loss/train, lr)"]
        TQDM["tqdm<br/>(Progress Tracking)"]
    end
    
    subgraph "Model Persistence"
        SAFETENSOR["save_file<br/>(safetensors.torch)"]
        STATEDICT["model.state_dict()"]
        MODELPATH["MODEL_PATH<br/>(Input Model)"]
        LOADWEIGHTS["load_weights_into_model"]
    end
    
    subgraph "Device Management"
        CUDA["torch.cuda.is_available()"]
        MPS["torch.backends.mps.is_available()"]
        DEVICE["torch.set_default_device"]
    end
    
    MODELPATH --> LOADWEIGHTS
    LOADWEIGHTS --> STATEDICT
    
    ADAMW8 --> LRSCHED
    ADAMW --> LRSCHED
    LRSCHED --> GRADACCUM
    
    WANDBINIT --> WANDBLOG
    GRADACCUM --> TQDM
    GRADACCUM --> WANDBLOG
    
    STATEDICT --> SAFETENSOR
    
    CUDA --> DEVICE
    MPS --> DEVICE
    
    style ADAMW8 fill:#ffeeee
    style ADAMW fill:#eeffee
    style WANDBINIT fill:#eeeeff
```

Sources: [moondream/finetune/finetune_text.py:73-99](), [moondream/finetune/finetune_region.py:105-131](), [moondream/finetune/finetune_text.py:26-31](), [moondream/finetune/finetune_region.py:30-35]()

## Text Encoder Finetuning

Text encoder finetuning adapts the language modeling capabilities of `MoondreamModel` for improved image description tasks. The process uses the `DocciDataset` and focuses on training only the text encoder parameters while keeping vision components frozen.

### Text Finetuning Pipeline

```mermaid
graph TD
    subgraph "Data Processing"
        DOCCI["DocciDataset<br/>(google/docci)"]
        SAMPLE["sample['image']<br/>sample['description']"]
        QAFORMAT["Question-Answer Format<br/>('Describe this image')"]
    end
    
    subgraph "Embedding Generation"
        IMGENC["model._run_vision_encoder<br/>(Image Embedding)"]
        BOSEMB["text_encoder<br/>(BOS Token)"]
        QEMB["text_encoder<br/>(Question Embedding)"]
        AEMB["text_encoder<br/>(Answer Embedding)"]
    end
    
    subgraph "Loss Computation"
        INPUTSEMB["torch.cat<br/>(inputs_embeds)"]
        HIDDEN["_produce_hidden<br/>(Hidden States)"]
        LMHEAD["_lm_head<br/>(Language Model Head)"]
        TEXTLOSS["text_loss<br/>(CrossEntropyLoss)"]
    end
    
    subgraph "Training Loop"
        BACKWARD["loss.backward()"]
        OPTIMIZER["AdamW8bit<br/>(Text Parameters Only)"]
        LRUPDATE["lr_schedule<br/>(Learning Rate Update)"]
    end
    
    DOCCI --> SAMPLE
    SAMPLE --> QAFORMAT
    
    SAMPLE --> IMGENC
    QAFORMAT --> BOSEMB
    QAFORMAT --> QEMB
    QAFORMAT --> AEMB
    
    IMGENC --> INPUTSEMB
    BOSEMB --> INPUTSEMB
    QEMB --> INPUTSEMB
    AEMB --> INPUTSEMB
    
    INPUTSEMB --> HIDDEN
    HIDDEN --> LMHEAD
    LMHEAD --> TEXTLOSS
    
    TEXTLOSS --> BACKWARD
    BACKWARD --> OPTIMIZER
    OPTIMIZER --> LRUPDATE
    
    style TEXTLOSS fill:#ffeeee
    style OPTIMIZER fill:#eeffee
```

The `DocciDataset` class wraps the Google DOCCI dataset and formats it for training:

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `DocciDataset` | Dataset wrapper for image description training | [moondream/finetune/finetune_text.py:54-71]() |
| `text_loss` | Cross-entropy loss function for language modeling | [moondream/finetune/finetune_text.py:34-51]() |
| `text_encoder` | Embedding generation for tokenized text | [moondream/finetune/finetune_text.py:112-125]() |

Sources: [moondream/finetune/finetune_text.py:54-71](), [moondream/finetune/finetune_text.py:108-135](), [moondream/finetune/finetune_text.py:34-51]()

### Hyperparameters and Configuration

The text finetuning uses specific hyperparameter settings optimized for image description tasks:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `LR` | `3e-6` | Base learning rate |
| `EPOCHS` | `3` | Training epochs |
| `GRAD_ACCUM_STEPS` | `128` | Gradient accumulation steps |
| `ANSWER_EOS` | `"<|endoftext|>"` | End-of-sequence token |

Sources: [moondream/finetune/finetune_text.py:18-23]()

## Region Encoder Finetuning

Region encoder finetuning specializes the model for object detection tasks by training the region encoder component. This process uses the `WasteDetection` dataset and implements coordinate and size encoding for bounding box prediction.

### Region Finetuning Pipeline

```mermaid
graph TD
    subgraph "Dataset Processing"
        WASTEDATA["WasteDetection<br/>(moondream/waste_detection)"]
        BOXLABELS["boxes, labels<br/>(Bounding Box Data)"]
        CLASSGROUP["boxes_by_class<br/>(Group by Class)"]
    end
    
    subgraph "Coordinate Encoding"
        ENCCOORD["encode_coordinate<br/>(model.region)"]
        ENCSIZE["encode_size<br/>(model.region)"]
        COORDLABELS["coord_labels<br/>(Binned Coordinates)"]
        SIZELABELS["s_log2_bins<br/>(Log-scale Size Bins)"]
    end
    
    subgraph "Embedding Assembly"
        INSTRUCTION["Detect: class_name<br/>(Instruction Format)"]
        CSEMB["cs_emb<br/>(Coordinate/Size Embeddings)"]
        INPUTSEMB["inputs_embeds<br/>(BOS + IMG + INSTR + CS + EOS)"]
    end
    
    subgraph "Loss Computation"
        HIDDEN["_produce_hidden<br/>(Hidden States)"]
        DECCOORD["decode_coordinate<br/>(Coordinate Logits)"]
        DECSIZE["decode_size<br/>(Size Logits)"]
        REGIONLOSS["region_loss<br/>(c_loss + s_loss)"]
    end
    
    WASTEDATA --> BOXLABELS
    BOXLABELS --> CLASSGROUP
    
    CLASSGROUP --> ENCCOORD
    CLASSGROUP --> ENCSIZE
    ENCCOORD --> COORDLABELS
    ENCSIZE --> SIZELABELS
    
    CLASSGROUP --> INSTRUCTION
    ENCCOORD --> CSEMB
    ENCSIZE --> CSEMB
    INSTRUCTION --> INPUTSEMB
    CSEMB --> INPUTSEMB
    
    INPUTSEMB --> HIDDEN
    HIDDEN --> DECCOORD
    HIDDEN --> DECSIZE
    DECCOORD --> REGIONLOSS
    DECSIZE --> REGIONLOSS
    
    style REGIONLOSS fill:#ffeeee
    style ENCCOORD fill:#eeffee
    style ENCSIZE fill:#eeffee
```

The `WasteDetection` dataset provides specialized object detection training data:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `WasteDetection.__getitem__` | Loads image and bounding box data | [moondream/finetune/finetune_region.py:77-102]() |
| `encode_coordinate` | Converts coordinates to embedding space | [moondream/finetune/finetune_region.py:179-180]() |
| `encode_size` | Converts size values to embedding space | [moondream/finetune/finetune_region.py:181-182]() |
| `region_loss` | Combined coordinate and size loss | [moondream/finetune/finetune_region.py:38-64]() |

Sources: [moondream/finetune/finetune_region.py:67-102](), [moondream/finetune/finetune_region.py:157-229](), [moondream/finetune/finetune_region.py:38-64]()

### Coordinate and Size Encoding

The region encoder uses a binning strategy for coordinate and size prediction:

```mermaid
graph LR
    subgraph "Coordinate Processing"
        RAWCOORD["Raw Coordinates<br/>(bb[0], bb[1])"]
        COORDBIN["Coordinate Bins<br/>(0-1023)"]
        COORDLOSS["Coordinate Loss<br/>(CrossEntropyLoss)"]
    end
    
    subgraph "Size Processing"
        RAWSIZE["Raw Size<br/>(bb[2:4])"]
        LOG2["Log2 Transform<br/>(math.log2)"]
        SIZEBIN["Size Bins<br/>(0-1023)"]
        SIZELOSS["Size Loss<br/>(CrossEntropyLoss)"]
    end
    
    RAWCOORD --> COORDBIN
    COORDBIN --> COORDLOSS
    
    RAWSIZE --> LOG2
    LOG2 --> SIZEBIN
    SIZEBIN --> SIZELOSS
    
    style COORDBIN fill:#ffeeee
    style SIZEBIN fill:#eeffee
```

Sources: [moondream/finetune/finetune_region.py:188-204]()

## Model Saving and Evaluation

Both finetuning pipelines conclude with model serialization using SafeTensors format and support for evaluation workflows.

| Operation | Implementation | File Location |
|-----------|----------------|---------------|
| Model State Saving | `save_file(model.state_dict(), path)` | [moondream/finetune/finetune_text.py:152-155]() |
| Region Model Saving | `save_file(model.state_dict(), path)` | [moondream/finetune/finetune_region.py:253-256]() |
| Waste Detection Eval | `WasteDetection` evaluation class | [moondream/eval/waste_detection.py:54-79]() |

The evaluation infrastructure supports metrics calculation for object detection tasks including precision, recall, and F1 scores using IoU-based matching.

Sources: [moondream/finetune/finetune_text.py:152-155](), [moondream/finetune/finetune_region.py:253-256](), [moondream/eval/waste_detection.py:81-111]()

---

# Page: Text Encoder Finetuning

# Text Encoder Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/finetune/README.md](moondream/finetune/README.md)
- [moondream/finetune/__init__.py](moondream/finetune/__init__.py)
- [moondream/finetune/finetune_text.py](moondream/finetune/finetune_text.py)

</details>



The text encoder finetuning system enables customization of Moondream's text generation capabilities for improved image description and question answering tasks. This process specifically targets the text encoder and decoder components while keeping the vision encoder frozen, allowing the model to learn better language patterns for specific domains or response styles.

For information about finetuning the region encoder for object detection tasks, see [Region Encoder Finetuning](#6.2).

## Overview

Text encoder finetuning modifies Moondream's language generation capabilities by training only the text components of the model while keeping vision processing frozen. The system uses a teacher-forcing approach with cross-entropy loss to optimize the model's ability to generate coherent, detailed image descriptions.

The finetuning process centers around the `DocciDataset` which provides rich image descriptions, teaching the model to generate more detailed captions than the base model when given the prompt format: `"\n\nQuestion: Describe this image.\n\nAnswer:"`.

Sources: [moondream/finetune/README.md:46-53](), [moondream/finetune/finetune_text.py:54-71]()

## Training Data and Format

### DocciDataset Structure

The training uses the Google DOCCI (Descriptions of Connected and Contrasting Images) dataset, accessed through the HuggingFace datasets library. Each training sample contains an image paired with a detailed human-written description.

| Component | Format | Purpose |
|-----------|--------|---------|
| Image | PIL Image | Visual input for vision encoder |
| Question | `"\n\nQuestion: Describe this image.\n\nAnswer:"` | Fixed prompt template |
| Answer | `"{description}<\|endoftext\|>"` | Target text with EOS token |

The `DocciDataset` class transforms the raw DOCCI data into the required question-answer format for training:

```mermaid
graph LR
    subgraph "DocciDataset Processing"
        RAW["Raw DOCCI Sample"]
        TRANSFORM["__getitem__ Transform"]
        QA["Q&A Format"]
        
        RAW --> TRANSFORM
        TRANSFORM --> QA
    end
    
    subgraph "Output Structure"
        IMAGE["sample['image']"]
        QUESTION["sample['qa']['question']"]
        ANSWER["sample['qa']['answer']"]
        
        QA --> IMAGE
        QA --> QUESTION
        QA --> ANSWER
    end
```

Sources: [moondream/finetune/finetune_text.py:54-71]()

## Training Architecture

### Model Components and Flow

The text finetuning process involves several key components working together to process multimodal inputs and compute training loss:

```mermaid
graph TD
    subgraph "Input Processing"
        IMG["Input Image"]
        QUESTION["Question Text"]
        ANSWER["Answer Text"]
    end
    
    subgraph "Embedding Generation"
        VISION_ENC["model._run_vision_encoder"]
        TEXT_ENC["text_encoder function"]
        BOS_EMB["BOS Token Embedding"]
        IMG_EMB["Image Embeddings"]
        Q_EMB["Question Embeddings"]
        A_EMB["Answer Embeddings"]
        
        IMG --> VISION_ENC
        VISION_ENC --> IMG_EMB
        
        QUESTION --> TEXT_ENC
        TEXT_ENC --> Q_EMB
        
        ANSWER --> TEXT_ENC
        TEXT_ENC --> A_EMB
        
        TEXT_ENC --> BOS_EMB
    end
    
    subgraph "Sequence Construction"
        CONCAT["torch.cat concatenation"]
        INPUT_EMBEDS["inputs_embeds tensor"]
        
        BOS_EMB --> CONCAT
        IMG_EMB --> CONCAT
        Q_EMB --> CONCAT
        A_EMB --> CONCAT
        CONCAT --> INPUT_EMBEDS
    end
    
    subgraph "Loss Computation"
        TEXT_LOSS["text_loss function"]
        CROSS_ENTROPY["CrossEntropyLoss"]
        
        INPUT_EMBEDS --> TEXT_LOSS
        TEXT_LOSS --> CROSS_ENTROPY
    end
```

### Loss Computation Details

The `text_loss` function implements a shifted prediction task where the model learns to predict the next token in the answer sequence:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `inputs_embeds` | `torch.Tensor` | Concatenated embeddings sequence |
| `w` | `nn.Module` | Text encoder weights |
| `labels` | `torch.Tensor` | Target answer tokens |
| `config` | `TextConfig` | Text encoder configuration |

The loss computation uses a shift operation to align predictions with targets, ensuring the model learns to generate the answer portion given the context of BOS + image + question.

Sources: [moondream/finetune/finetune_text.py:34-51](), [moondream/finetune/finetune_text.py:110-134]()

## Training Procedure

### Optimization and Scheduling

The training loop implements several key optimizations:

- **Optimizer**: `AdamW8bit` from bitsandbytes for memory efficiency
- **Learning Rate Scheduling**: Custom cosine annealing with warmup
- **Gradient Accumulation**: Configurable steps for effective batch sizing

The learning rate schedule implements a warmup phase followed by cosine decay:

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        WARMUP["Warmup Phase (0-10%)"]
        COSINE["Cosine Decay (10-100%)"]
        
        WARMUP --> COSINE
    end
    
    subgraph "Schedule Function"
        STEP["Current Step"]
        MAX_STEPS["Total Steps"]
        LR_CALC["lr_schedule calculation"]
        
        STEP --> LR_CALC
        MAX_STEPS --> LR_CALC
    end
```

### Training Loop Structure

The main training loop processes samples individually with gradient accumulation:

1. **Vision Processing**: Run image through frozen vision encoder with `torch.no_grad()`
2. **Text Embedding**: Generate embeddings for BOS, question, and answer tokens
3. **Sequence Assembly**: Concatenate all embeddings in order
4. **Loss Computation**: Calculate cross-entropy loss on answer predictions
5. **Optimization**: Accumulate gradients and update weights periodically

Sources: [moondream/finetune/finetune_text.py:26-31](), [moondream/finetune/finetune_text.py:92-149]()

## Configuration and Hyperparameters

### Default Training Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `MODEL_PATH` | `""` | Path to base model weights |
| `LR` | `3e-6` | Base learning rate |
| `EPOCHS` | `3` | Training epochs |
| `GRAD_ACCUM_STEPS` | `128` | Gradient accumulation steps |
| `ANSWER_EOS` | `"<\|endoftext\|>"` | End-of-sequence token |

### Weights & Biases Integration

The system integrates with Weights & Biases for experiment tracking:

- **Project**: `"moondream-ft"`
- **Logged Metrics**: Training loss (`loss/train`) and learning rate (`lr`)
- **Configuration Tracking**: All hyperparameters logged automatically

Sources: [moondream/finetune/finetune_text.py:18-24](), [moondream/finetune/finetune_text.py:79-86]()

## Model Saving and Output

### SafeTensors Export

The finetuned model is saved using the SafeTensors format for secure model serialization:

```python
save_file(
    model.state_dict(),
    "moondream_finetune.safetensors",
)
```

The default save path should be updated to a meaningful location (e.g., `"models/moondream_text_finetuned.safetensors"`). The saved model contains the complete state dictionary including both the original frozen vision components and the newly trained text components.

### Testing Finetuned Models

The finetuned model can be tested using the command-line interface with the specific prompt format used during training:

```bash
python -m moondream.torch.sample \
  --model [FINETUNED_MODEL_PATH] \
  --image "[IMAGE_PATH]" \
  --prompt "\n\nQuestion: Describe this image.\n\nAnswer:"
```

Sources: [moondream/finetune/finetune_text.py:152-155](), [moondream/finetune/README.md:72-81]()

---

# Page: Region Encoder Finetuning

# Region Encoder Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [moondream/eval/waste_detection.py](moondream/eval/waste_detection.py)
- [moondream/finetune/finetune_region.py](moondream/finetune/finetune_region.py)

</details>



This page covers the finetuning process for Moondream's region encoder component, which enables the model to perform object detection and spatial understanding tasks. The region encoder learns to map visual spatial information to coordinate and size representations that can be decoded into bounding boxes.

For information about finetuning the text components of Moondream, see [Text Encoder Finetuning](#6.1). For general model evaluation including object detection benchmarks, see [Model Evaluation](#5).

## Overview

The region encoder finetuning process trains the spatial understanding capabilities of Moondream by teaching it to predict bounding box coordinates and sizes for objects in images. The system uses a specialized loss function that combines coordinate prediction and size estimation losses, optimizing only the region-specific parameters while keeping the vision and text encoders frozen.

```mermaid
graph TD
    subgraph "Finetuning Components"
        WasteDataset["WasteDetection Dataset"]
        RegionLoss["region_loss Function"]
        AdamWOpt["AdamW Optimizer"]
        LRScheduler["lr_schedule Function"]
    end
    
    subgraph "Model Architecture"
        VisionEnc["Vision Encoder (Frozen)"]
        TextEnc["Text Encoder (Frozen)"] 
        RegionEnc["Region Encoder (Trainable)"]
        RegionDec["Region Decoder"]
    end
    
    subgraph "Training Pipeline"
        ImageInput["Input Image"]
        BboxLabels["Bounding Box Labels"]
        CoordEncode["encode_coordinate"]
        SizeEncode["encode_size"]
        CoordDecode["decode_coordinate"]
        SizeDecode["decode_size"]
    end
    
    ImageInput --> VisionEnc
    BboxLabels --> CoordEncode
    BboxLabels --> SizeEncode
    
    VisionEnc --> RegionEnc
    TextEnc --> RegionEnc
    RegionEnc --> CoordDecode
    RegionEnc --> SizeDecode
    
    CoordDecode --> RegionLoss
    SizeDecode --> RegionLoss
    RegionLoss --> AdamWOpt
    LRScheduler --> AdamWOpt
    
    WasteDataset --> ImageInput
    WasteDataset --> BboxLabels
```

**Sources:** [moondream/finetune/finetune_region.py:1-265]()

## Dataset and Data Processing

The finetuning process uses the `WasteDetection` dataset class, which loads data from the "moondream/waste_detection" dataset. This dataset contains images with object bounding boxes and labels for waste detection tasks.

### WasteDetection Dataset

| Component | Description | Data Type |
|-----------|-------------|-----------|
| Images | Input images for object detection | PIL Images |
| Boxes | Bounding box coordinates in (x_center, y_center, width, height) format | `torch.float16` tensors |
| Labels | Object class names | Strings |
| Image IDs | Unique identifiers for tracking | `torch.int64` tensors |

The dataset preprocessing groups bounding boxes by class name and converts coordinates to the format expected by the region encoder:

```mermaid
graph LR
    subgraph "Data Flow"
        RawBoxes["Raw Boxes (x_c, y_c, w, h)"]
        GroupByClass["Group by Class Name"]
        CoordLabels["Coordinate Labels (x, y)"]
        SizeLabels["Size Labels (w, h)"] 
        BinMapping["Bin Mapping (0-1023)"]
    end
    
    RawBoxes --> GroupByClass
    GroupByClass --> CoordLabels
    GroupByClass --> SizeLabels
    CoordLabels --> BinMapping
    SizeLabels --> BinMapping
```

**Sources:** [moondream/finetune/finetune_region.py:67-102](), [moondream/finetune/finetune_region.py:187-204]()

## Training Architecture and Loss Functions

### Region Loss Function

The `region_loss` function combines two types of losses for spatial understanding:

1. **Coordinate Loss**: Cross-entropy loss for predicting x,y coordinates
2. **Size Loss**: Cross-entropy loss for predicting width and height

The loss function operates on hidden states from the text decoder and uses specialized decoding functions:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `decode_coordinate` | Maps hidden states to coordinate predictions | Hidden states, region weights | Coordinate logits |
| `decode_size` | Maps hidden states to size predictions | Hidden states, region weights | Size logits |
| `encode_coordinate` | Converts coordinate values to embeddings | Coordinate values, region weights | Coordinate embeddings |
| `encode_size` | Converts size values to embeddings | Size values, region weights | Size embeddings |

**Sources:** [moondream/finetune/finetune_region.py:38-64](), [moondream/finetune/finetune_region.py:15-20]()

### Coordinate and Size Encoding

The system uses a binning approach where coordinates and sizes are mapped to discrete bins:

- **Coordinates**: Values are mapped to 1024 bins (0-1023) representing positions
- **Sizes**: Values undergo log-scale mapping to handle the wide range of possible sizes

**Sources:** [moondream/finetune/finetune_region.py:188-204]()

## Training Procedure

### Optimizer Configuration

The training uses the `AdamW` optimizer from bitsandbytes, configured to optimize only the region encoder parameters:

```mermaid
graph TD
    subgraph "Training Configuration"
        ModelParams["model.region.parameters()"]
        AdamWConfig["AdamW Optimizer"]
        LRConfig["Learning Rate: 1e-5"]
        BetasConfig["Betas: (0.9, 0.95)"]
        EpsConfig["Epsilon: 1e-6"]
    end
    
    subgraph "Training Loop"
        VisionProcess["_run_vision_encoder"]
        TextProcess["text_encoder (BOS/EOS)"]
        InstructEmbed["Instruction Embedding"]
        HiddenProd["_produce_hidden"]
        LossCalc["region_loss"]
        BackProp["Backward Pass"]
        OptStep["Optimizer Step"]
    end
    
    ModelParams --> AdamWConfig
    LRConfig --> AdamWConfig
    BetasConfig --> AdamWConfig
    EpsConfig --> AdamWConfig
    
    VisionProcess --> HiddenProd
    TextProcess --> HiddenProd
    InstructEmbed --> HiddenProd
    HiddenProd --> LossCalc
    LossCalc --> BackProp
    BackProp --> OptStep
```

**Sources:** [moondream/finetune/finetune_region.py:124-130](), [moondream/finetune/finetune_region.py:218-249]()

### Learning Rate Scheduling

The system implements a custom learning rate scheduler with warmup and cosine annealing:

- **Warmup Phase**: 10% of total steps with linear increase from 0.1×LR to LR
- **Cosine Annealing**: Remaining 90% of steps with cosine decay from LR to 0.1×LR

**Sources:** [moondream/finetune/finetune_region.py:30-35]()

### Training Hyperparameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `LR` | 1e-5 | Base learning rate |
| `EPOCHS` | 1 | Number of training epochs |
| `GRAD_ACCUM_STEPS` | 128 | Gradient accumulation steps |

**Sources:** [moondream/finetune/finetune_region.py:25-27]()

## Evaluation Framework

The evaluation system measures object detection performance using standard metrics:

### Evaluation Metrics

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        TestDataset["WasteDetection(test)"]
        ModelDetect["model.detect()"]
        IoUCalc["IoU Calculation"]
        MatchAlg["Greedy Matching"]
        MetricsCalc["Metrics Calculation"]
    end
    
    subgraph "Metrics Output"
        Precision["Precision = TP/(TP+FP)"]
        Recall["Recall = TP/(TP+FN)"]
        F1Score["F1 = 2*P*R/(P+R)"]
        Counts["TP, FP, FN Counts"]
    end
    
    TestDataset --> ModelDetect
    ModelDetect --> IoUCalc
    IoUCalc --> MatchAlg
    MatchAlg --> MetricsCalc
    MetricsCalc --> Precision
    MetricsCalc --> Recall
    MetricsCalc --> F1Score
    MetricsCalc --> Counts
```

**Sources:** [moondream/eval/waste_detection.py:81-111]()

### IoU-based Matching

The evaluation uses Intersection over Union (IoU) for matching predicted and ground truth bounding boxes:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `iou` | Calculates IoU between two boxes | Corner-format IoU with zero-area handling |
| `match` | Performs greedy one-to-one matching | Takes predictions in model output order |

**Sources:** [moondream/eval/waste_detection.py:18-51]()

## Usage and Integration

### Running Region Finetuning

The finetuning script can be executed as a module:

```bash
python -m moondream.finetune.finetune_region
```

### Weight Management

The system integrates with Moondream's weight management:

- **Loading**: Uses `load_weights_into_model` to initialize the model
- **Saving**: Exports finetuned weights using SafeTensors format
- **Integration**: Saved weights can be loaded back into MoondreamModel instances

**Sources:** [moondream/finetune/finetune_region.py:122](), [moondream/finetune/finetune_region.py:253-256]()

### Weights & Biases Integration

The training process includes comprehensive logging through Weights & Biases:

- Training loss tracking
- Learning rate monitoring  
- Hyperparameter configuration logging

**Sources:** [moondream/finetune/finetune_region.py:111-118](), [moondream/finetune/finetune_region.py:244-249]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [moondream/torch/image_crops.py](moondream/torch/image_crops.py)
- [requirements.txt](requirements.txt)
- [tests/test_image_crops.py](tests/test_image_crops.py)

</details>



This page provides essential information for developers who want to contribute to or extend the Moondream project. It covers the development environment setup, code standards, testing frameworks, continuous integration process, and contribution guidelines.

For specific information about finetuning the Moondream model on custom datasets, see page 6.

## Development Environment Setup

### Core Dependencies

The Moondream development environment requires specific versions of PyTorch, Transformers, and image processing libraries. The project uses a carefully managed set of dependencies to ensure compatibility across different systems.

**Development Environment Setup**

```mermaid
graph TD
    subgraph "Moondream Development Setup"
        Clone["`git clone repository`"] --> Python["`Python 3.9-3.12`"]
        Python --> InstallDeps["`pip install -r requirements.txt`"]
        
        InstallDeps --> CoreDeps["`Core Dependencies`"]
        InstallDeps --> EvalDeps["`Evaluation Dependencies`"]
        InstallDeps --> ImageDeps["`Image Processing`"]
        
        CoreDeps --> Torch["`torch==2.5.1`"]
        CoreDeps --> Transformers["`transformers==4.44.0`"]
        CoreDeps --> HfHub["`huggingface-hub==0.24.0`"]
        CoreDeps --> Accelerate["`accelerate==0.32.1`"]
        
        ImageDeps --> Pillow["`Pillow==10.4.0`"]
        ImageDeps --> Pyvips["`pyvips==2.2.3`"]
        ImageDeps --> PyvipsBinary["`pyvips-binary==8.16.0`"]
        
        EvalDeps --> Datasets["`datasets==3.2.0`"]
        EvalDeps --> EditDistance["`editdistance==0.8.1`"]
        
        InstallDeps --> Gradio["`gradio==4.38.1`"]
    end
```

**Setup Steps:**

1. Clone the repository:
   ```bash
   git clone https://github.com/vikhyat/moondream.git
   cd moondream
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Verify installation:
   ```bash
   python -c "import torch; import transformers; print('Setup complete')"
   ```

Sources: [requirements.txt:1-13]()

## Code Standards and Style

Moondream maintains high code quality standards through automated formatting and linting tools. All contributed code must adhere to these standards before being merged.

### Python Code Standards

The project enforces code quality using two primary tools:

| Tool | Purpose | Command |
|------|---------|---------|
| `autoflake` | Remove unused imports | `autoflake -c -r .` |
| `black` | Code formatting | `black --check .` |

**Linting Workflow Process:**

```mermaid
graph TD
    subgraph "Code Quality Pipeline"
        PR["`Pull Request`"] --> Checkout["`actions/checkout@v4`"]
        Checkout --> SetupPython["`setup-python@v4`"]
        SetupPython --> InstallTools["`pip install autoflake black`"]
        
        InstallTools --> AutoflakeCheck["`autoflake -c -r .`"]
        InstallTools --> BlackCheck["`black --check .`"]
        
        AutoflakeCheck --> UnusedImports{"`Unused imports found?`"}
        BlackCheck --> FormatIssues{"`Format issues found?`"}
        
        UnusedImports -->|Yes| FailCI["`CI Failure`"]
        FormatIssues -->|Yes| FailCI
        UnusedImports -->|No| PassCI["`CI Success`"]
        FormatIssues -->|No| PassCI
    end
```

**To check your code locally:**

```bash
# Check for unused imports
autoflake -c -r .

# Check code formatting  
black --check .

# Fix formatting automatically
black .
```

The linting workflow runs on Python 3.12 and triggers on pushes to main and all pull requests.

Sources: [.github/workflows/pylint.yml:1-35]()

## Testing Framework

Moondream uses `pytest` for testing core functionality, particularly focusing on image processing components and model utilities. The testing infrastructure validates critical image cropping and reconstruction algorithms.

**Testing Architecture:**

```mermaid
graph TD
    subgraph "Moondream Testing Infrastructure"
        TestSuite["`pytest Test Suite`"] --> ImageCropTests["`test_image_crops.py`"]
        
        ImageCropTests --> BasicCrop["`test_overlap_crop_basic`"]
        ImageCropTests --> SmallImage["`test_overlap_crop_small_image`"] 
        ImageCropTests --> Reconstruction["`test_reconstruction`"]
        
        BasicCrop --> OverlapCropImage["`overlap_crop_image()`"]
        SmallImage --> OverlapCropImage
        Reconstruction --> OverlapCropImage
        Reconstruction --> ReconstructFromCrops["`reconstruct_from_crops()`"]
        
        OverlapCropImage --> SelectTiling["`select_tiling()`"]
        OverlapCropImage --> VipsProcessing["`pyvips backend`"]
        OverlapCropImage --> PillowFallback["`PIL fallback`"]
    end
```

**Test Coverage:**

| Test Function | Purpose | Key Validations |
|---------------|---------|-----------------|
| `test_overlap_crop_basic` | Standard image cropping | Crop dimensions (378x378), tiling output |
| `test_overlap_crop_small_image` | Small image handling | Proper padding, single tile output |
| `test_reconstruction` | Crop reconstruction | Pattern preservation, seamless stitching |

### Running Tests

**Local Test Execution:**
```bash
# Run all image processing tests
python -m pytest tests/test_image_crops.py -v

# Run specific test
python -m pytest tests/test_image_crops.py::test_reconstruction -v
```

**CI Test Matrix:**
The automated testing runs on Python versions 3.9, 3.10, 3.11, and 3.12 to ensure compatibility across environments.

```mermaid
graph LR
    subgraph "CI Test Matrix"
        Python39["`Python 3.9`"] --> InstallDeps["`Install requirements.txt`"]
        Python310["`Python 3.10`"] --> InstallDeps
        Python311["`Python 3.11`"] --> InstallDeps  
        Python312["`Python 3.12`"] --> InstallDeps
        
        InstallDeps --> RunTests["`pytest tests/test_image_crops.py -v`"]
    end
```

Sources: [tests/test_image_crops.py:1-58](), [.github/workflows/test.yml:1-29]()

## Continuous Integration

Moondream uses GitHub Actions for continuous integration with two primary workflows that automatically run on pull requests and pushes to the main branch.

**CI/CD Pipeline Overview:**

```mermaid
graph TD
    subgraph "Moondream CI/CD Pipeline"
        Event["`Push/PR to main`"] --> LintWorkflow["`Lint Workflow (pylint.yml)`"]
        Event --> TestWorkflow["`Test Workflow (test.yml)`"]
        
        LintWorkflow --> SetupPython312["`setup-python@v4 (3.12)`"]
        SetupPython312 --> InstallLintTools["`pip install autoflake black`"]
        InstallLintTools --> AutoflakeCheck["`autoflake -c -r .`"]
        InstallLintTools --> BlackCheck["`black --check .`"]
        
        TestWorkflow --> TestMatrix["`Python Matrix: 3.9, 3.10, 3.11, 3.12`"]
        TestMatrix --> InstallPytest["`pip install pytest`"]
        InstallPytest --> InstallRequirements["`pip install -r requirements.txt`"]
        InstallRequirements --> RunTests["`pytest tests/test_image_crops.py -v`"]
        
        AutoflakeCheck --> LintSuccess["`Lint Success`"]
        BlackCheck --> LintSuccess
        RunTests --> TestSuccess["`Test Success`"]
        
        LintSuccess --> ReadyForMerge["`Ready for Review/Merge`"]
        TestSuccess --> ReadyForMerge
    end
```

### CI Workflows

**1. Lint Workflow (`pylint.yml`)**
- **Trigger**: Push and PR events on main branch
- **Python Version**: 3.12 only (optimized for speed)
- **Checks**: Code formatting and unused imports
- **Permissions**: Read-only access to repository contents

**2. Test Workflow (`test.yml`)**  
- **Trigger**: Push and PR events on main branch
- **Python Matrix**: 3.9, 3.10, 3.11, 3.12 (comprehensive compatibility)
- **Test Target**: `tests/test_image_crops.py` (core image processing functionality)
- **Dependencies**: Full `requirements.txt` installation

| Workflow | Runtime | Purpose | Python Versions |
|----------|---------|---------|-----------------|
| `pylint.yml` | Fast | Code quality | 3.12 |
| `test.yml` | Comprehensive | Functionality | 3.9-3.12 |

Both workflows must pass for pull requests to be merged, ensuring code quality and functionality across supported Python versions.

Sources: [.github/workflows/pylint.yml:1-35](), [.github/workflows/test.yml:1-29]()
</old_str>

<old_str>
## Contribution Process

Contributing to Moondream follows a standard GitHub workflow with specific requirements for code quality and testing.

**Contribution Workflow:**

```mermaid
graph TD
    subgraph "Moondream Contribution Flow"
        Fork["`Fork Repository`"] --> Clone["`Clone Your Fork`"]
        Clone --> Branch["`Create Feature Branch`"]
        Branch --> Develop["`Make Code Changes`"]
        
        Develop --> LocalTest["`Run Local Tests`"]
        LocalTest --> LocalLint["`Run Linting Tools`"]
        
        LocalTest --> TestImageCrops["`pytest tests/test_image_crops.py -v`"]
        LocalLint --> AutoflakeLocal["`autoflake -c -r .`"]
        LocalLint --> BlackLocal["`black --check .`"]
        
        TestImageCrops --> PR["`Create Pull Request`"]
        AutoflakeLocal --> PR
        BlackLocal --> PR
        
        PR --> CILint["`CI: Lint Workflow`"]
        PR --> CITest["`CI: Test Matrix (Py 3.9-3.12)`"]
        
        CILint --> AllCheckPass{"`All CI Checks Pass?`"}
        CITest --> AllCheckPass
        
        AllCheckPass -->|No| FixIssues["`Fix Issues`"]
        FixIssues --> Develop
        AllCheckPass -->|Yes| Review["`Maintainer Review`"]
        
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["`PR Merged`"]
    end
```

### PR Requirements

**All pull requests must:**

| Requirement | Validation Method | Workflow |
|-------------|-------------------|----------|
| Code formatting | `black --check .` | `pylint.yml` |
| No unused imports | `autoflake -c -r .` | `pylint.yml` |
| Tests pass | `pytest tests/test_image_crops.py -v` | `test.yml` |
| Python compatibility | Matrix testing on 3.9-3.12 | `test.yml` |

**Pre-submission Checklist:**
```bash
# 1. Run tests locally
python -m pytest tests/test_image_crops.py -v

# 2. Check code style
autoflake -c -r .
black --check .

# 3. Fix formatting if needed
black .

# 4. Verify dependencies
pip install -r requirements.txt
```

The automated CI will run the same checks, ensuring consistency between local development and the integration pipeline.

Sources: [.github/workflows/pylint.yml:3-8](), [.github/workflows/test.yml:3-8](), [tests/test_image_crops.py:1-58]()
</old_str>
<new_str>
## Development Utilities and Tools

Moondream includes specialized image processing utilities that are essential for development and testing of the vision components.

### Image Processing Utilities

**Core Image Processing Pipeline:**

```mermaid
graph TD
    subgraph "Image Processing Utilities (moondream/torch/image_crops.py)"
        InputImage["`Input Image (H,W,C)`"] --> SelectTiling["`select_tiling()`"]
        InputImage --> OverlapCrop["`overlap_crop_image()`"]
        
        SelectTiling --> TilingParams["`Calculate h_tiles, w_tiles`"]
        TilingParams --> CropParams["`crop_size, max_crops, overlap_margin`"]
        
        OverlapCrop --> ImageBackend{"`Image Backend Available?`"}
        ImageBackend -->|Yes| PyVips["`pyvips Processing`"]
        ImageBackend -->|No| PillowFallback["`PIL Fallback`"]
        
        PyVips --> CreateCrops["`Generate overlapping crops`"]
        PillowFallback --> CreateCrops
        
        CreateCrops --> CropOutput["`OverlapCropOutput`"]
        CropOutput --> CropsArray["`crops: np.ndarray`"]
        CropOutput --> TilingInfo["`tiling: tuple[int, int]`"]
        
        CropsArray --> Reconstruct["`reconstruct_from_crops()`"]
        TilingInfo --> Reconstruct
        Reconstruct --> ReconstructedImage["`Seamless reconstructed image`"]
    end
```

**Key Utility Functions:**

| Function | Purpose | Input/Output |
|----------|---------|--------------|
| `select_tiling()` | Optimize tile layout | `(height, width, crop_size, max_crops)` → `(h_tiles, w_tiles)` |
| `overlap_crop_image()` | Create overlapping crops | `image, overlap_margin, max_crops` → `OverlapCropOutput` |
| `reconstruct_from_crops()` | Stitch crops back together | `crops, tiling, overlap_margin` → `reconstructed_image` |

**Image Backend Support:**
- **Primary**: `pyvips` for high-performance image processing (`HAS_VIPS = True`)
- **Fallback**: `PIL.Image` when pyvips is unavailable (`HAS_VIPS = False`)

The utilities handle:
- Aspect ratio preservation during tiling
- Seamless overlap management with configurable margins
- Memory-efficient crop generation with pre-allocation
- Cross-platform image processing backend selection

### Dependencies and Backend Selection

**Image Processing Backend Logic:**

```mermaid
graph TD
    subgraph "Backend Selection (image_crops.py:7-14)"
        TryImport["`try: import pyvips`"] --> VipsAvailable{"`Import successful?`"}
        VipsAvailable -->|Yes| SetVipsTrue["`HAS_VIPS = True`"]
        VipsAvailable -->|No| ImportPIL["`from PIL import Image`"]
        ImportPIL --> SetVipsFalse["`HAS_VIPS = False`"]
        
        SetVipsTrue --> VipsResize["`pyvips.Image.resize()`"]
        SetVipsFalse --> PILResize["`Image.resize()`"]
    end
```

This dual-backend approach ensures compatibility across different deployment environments while providing optimal performance when `pyvips` is available.

Sources: [moondream/torch/image_crops.py:1-232](), [requirements.txt:3-5]()

## Contribution Process

Contributing to Moondream follows a standard GitHub workflow. The process is designed to maintain code quality while making it accessible for contributors to participate.

```mermaid
graph TD
    subgraph "Moondream Contribution Flow"
        Fork["Fork Repository"] --> Clone["Clone Your Fork"]
        Clone --> Branch["Create Feature Branch"]
        Branch --> Develop["Make Code Changes"]
        Develop --> Test["Run Local Tests"]
        Test --> Lint["Run Linting Tools"]
        Lint --> PR["Create Pull Request"]
        PR --> CI["Automated CI Checks Run"]
        CI --> Review["Maintainer Review"]
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["PR Merged"]
        Merge --> Release["Included in Next Release"]
    end
```

### Key Steps for Contributors

1. **Fork and Clone**: Fork the Moondream repository and clone it locally
2. **Create Branch**: Create a feature branch for your changes
3. **Develop**: Make your code changes, following project standards
4. **Test Locally**: Run tests to ensure your changes work correctly
5. **Create PR**: Submit a pull request to the main repository
6. **Address Feedback**: Respond to review comments and make requested changes
7. **Merge**: Once approved, your changes will be merged

### PR Requirements

All pull requests must:
- Pass all CI checks
- Include appropriate tests for new functionality
- Follow code style guidelines
- Include clear descriptions of the changes made

Sources: [.github/workflows/pylint.yml:3-7](), [.github/workflows/python-client-tests.yml:3-8](), [.github/workflows/node-client-tests.yml:3-8]()

## Repository Structure

Understanding the repository structure helps developers contribute effectively to the right components.

```mermaid
graph TD
    subgraph "Moondream Repository Structure"
        Root["moondream/"] --> Core["Core Model Files"]
        Root --> Clients["clients/"]
        Root --> Evals["evaluation/"]
        Root --> Demos["demos/"]
        Root --> CI[".github/workflows/"]
        
        Clients --> PyClient["python/"]
        Clients --> NodeClient["node/"]
        
        PyClient --> PySource["moondream/"]
        PyClient --> PyTests["tests/"]
        
        NodeClient --> NodeSource["src/"]
        NodeClient --> NodeTests["src/__tests__/"]
        
        CI --> Lint["pylint.yml"]
        CI --> PyTest["python-client-tests.yml"]
        CI --> NodeTest["node-client-tests.yml"]
    end
```

This structure separates the core model implementation from client libraries and evaluation scripts, allowing for focused development in specific areas.

Sources: [README.md:1-98]()

## Versioning and Release Process

Moondream follows semantic versioning principles for its releases. The release process is managed through the official GitHub repository and distributed through package managers like pip and npm for the client libraries.

### Release Channels

- **Model Releases**: Published on Hugging Face Hub
- **Python Client**: Released via PyPI
- **Node.js Client**: Released via npm

Current releases are documented in the main README, which shows the stable versions available for use.

Sources: [README.md:25-32]()

## Development Resources

- **GitHub Repository**: [https://github.com/vikhyat/moondream](https://github.com/vikhyat/moondream)
- **Website**: [https://moondream.ai/](https://moondream.ai/)
- **Demo**: [https://moondream.ai/playground](https://moondream.ai/playground)

For questions about development, open issues on the GitHub repository or contribute to existing discussions.

Sources: [README.md:1-9]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)

</details>



This document outlines the continuous integration (CI), continuous deployment (CD), and testing infrastructure used in the Moondream repository. It covers the automated workflows that ensure code quality, functionality, and reliability across the codebase.

For information about development dependencies and utilities, see [Dependencies and Utilities](#7.2).

## 1. Overview of CI/CD Infrastructure

Moondream employs GitHub Actions as its primary CI/CD platform. The workflows are designed to automatically run upon specific repository events, such as pull requests and pushes to the main branch. These workflows perform various checks and tests to maintain code quality and ensure new contributions don't break existing functionality.

### GitHub Actions Workflow Architecture

```mermaid
flowchart TD
    subgraph "Repository Events"
        PR["Pull Request"] 
        Push["Push to main"] 
    end
    
    subgraph "GitHub Actions Workflows"
        pylint_yml["pylint.yml"]
        test_infrastructure["Test Infrastructure"]
    end
    
    subgraph "Code Quality Gates"
        autoflake_check["autoflake -c -r ."]
        black_check["black --check ."]
        status_check["Status Checks on PR"]
    end
    
    PR --> pylint_yml
    Push --> pylint_yml
    
    pylint_yml --> autoflake_check
    pylint_yml --> black_check
    autoflake_check --> status_check
    black_check --> status_check
    
    status_check -->|"Pass"| merge_allowed["Can Merge"]
    status_check -->|"Fail"| merge_blocked["Blocks Merge"]
```

Sources: [.github/workflows/pylint.yml:3-7]()

## 2. Code Quality Enforcement

### 2.1 Linting Workflow Implementation

The `pylint.yml` workflow runs automatically on push to main branch and pull requests targeting main. It ensures code formatting consistency and checks for common issues using Python 3.12.

### Linting Pipeline Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions Runner"
        ubuntu_latest["ubuntu-latest"]
        python_312["Python 3.12"]
    end
    
    subgraph "Dependency Installation"
        pip_upgrade["python -m pip install --upgrade pip"]
        install_tools["pip install autoflake black"]
    end
    
    subgraph "Code Quality Checks"
        autoflake_cmd["autoflake -c -r ."]
        black_cmd["black --check ."]
    end
    
    subgraph "Build Results"
        success["Build Passes"]
        failure["Build Fails"]
    end
    
    ubuntu_latest --> python_312
    python_312 --> pip_upgrade
    pip_upgrade --> install_tools
    install_tools --> autoflake_cmd
    autoflake_cmd --> black_cmd
    black_cmd -->|"Pass"| success
    black_cmd -->|"Fail"| failure
```

### Code Quality Tools

| Tool | Purpose | Command | Function |
|------|---------|---------|----------|
| `autoflake` | Unused import detection | `autoflake -c -r .` | Checks for unused imports recursively |
| `black` | Code formatting | `black --check .` | Verifies code style compliance |

The workflow specifically targets:
- Unused imports using `autoflake -c -r .`
- Code style compliance using `black --check .`

Sources: [.github/workflows/pylint.yml:12-34]()

## 3. Testing Infrastructure

### 3.1 Core Model Testing

The testing infrastructure for Moondream focuses on validating the core model functionality and ensuring code quality across the codebase. The primary testing mechanisms are integrated into the CI/CD pipeline through GitHub Actions.

### Testing Architecture Overview

```mermaid
flowchart TD
    subgraph "Test Triggers"
        code_push["Code Push"]
        pull_request["Pull Request"]
    end
    
    subgraph "pylint.yml Workflow"
        checkout["actions/checkout@v4"]
        setup_python["actions/setup-python@v4"]
        install_deps["Install Dependencies"]
        run_tests["Run Quality Checks"]
    end
    
    subgraph "Quality Validation"
        import_check["Unused Import Detection"]
        style_check["Code Style Validation"]
        test_results["Test Results"]
    end
    
    code_push --> checkout
    pull_request --> checkout
    checkout --> setup_python
    setup_python --> install_deps
    install_deps --> run_tests
    run_tests --> import_check
    run_tests --> style_check
    import_check --> test_results
    style_check --> test_results
```

### GitHub Actions Test Configuration

The testing workflow uses a matrix strategy limited to Python 3.12 for lint checks, optimizing CI resource usage while maintaining code quality standards.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `runs-on` | `ubuntu-latest` | Consistent Linux environment |
| `python-version` | `"3.12"` | Latest Python version for linting |
| `permissions` | `contents: read` | Minimal required permissions |

Sources: [.github/workflows/pylint.yml:12-24]()

## 4. Testing Strategy and Implementation

### 4.1 Test Types and Coverage

The Moondream repository implements a focused testing strategy that emphasizes code quality and maintainability:

| Test Type | Implementation | Scope | Command |
|-----------|---------------|-------|---------|
| Import Validation | `autoflake` | Unused imports detection | `autoflake -c -r .` |
| Code Formatting | `black` | Python code style compliance | `black --check .` |
| Static Analysis | GitHub Actions | Continuous integration | `pylint.yml` workflow |

### 4.2 Workflow Execution Environment

The testing environment is configured for consistency and reliability across all builds:

### Test Environment Configuration

```mermaid
flowchart TD
    subgraph "GitHub Actions Environment"
        runner["ubuntu-latest"]
        python_setup["Python 3.12 Setup"]
        permissions["contents: read"]
    end
    
    subgraph "Dependency Management"
        pip_upgrade["pip install --upgrade pip"]
        tool_install["pip install autoflake black"]
    end
    
    subgraph "Test Execution"
        autoflake_test["autoflake -c -r ."]
        black_test["black --check ."]
        result_aggregation["Test Results"]
    end
    
    runner --> python_setup
    python_setup --> pip_upgrade
    pip_upgrade --> tool_install
    tool_install --> autoflake_test
    tool_install --> black_test
    autoflake_test --> result_aggregation
    black_test --> result_aggregation
```

The workflow operates with minimal permissions (`contents: read`) and uses standardized GitHub Actions for Python environment setup.

Sources: [.github/workflows/pylint.yml:9-34]()

## 5. Event-Based Workflow Triggering

The CI/CD system uses GitHub Actions event triggers to optimize resource usage and ensure code quality on critical branches:

### Trigger Configuration

```mermaid
flowchart TD
    subgraph "GitHub Events"
        push_main["push: branches: [main]"]
        pr_main["pull_request: branches: [main]"]
    end
    
    subgraph "pylint.yml Workflow"
        workflow_trigger["Workflow Activation"]
        ubuntu_runner["ubuntu-latest Runner"]
        python_matrix["Python 3.12 Matrix"]
    end
    
    subgraph "Quality Gates"
        autoflake_gate["autoflake Check"]
        black_gate["black Check"]
        status_update["PR Status Update"]
    end
    
    push_main --> workflow_trigger
    pr_main --> workflow_trigger
    workflow_trigger --> ubuntu_runner
    ubuntu_runner --> python_matrix
    python_matrix --> autoflake_gate
    python_matrix --> black_gate
    autoflake_gate --> status_update
    black_gate --> status_update
```

### Workflow Trigger Events

| Event Type | Branch Target | Purpose |
|------------|---------------|---------|
| `push` | `main` | Validates code pushed to main branch |
| `pull_request` | `main` | Validates proposed changes before merge |

This targeted approach ensures that the `pylint.yml` workflow runs on all changes to the main branch while providing immediate feedback on pull requests.

Sources: [.github/workflows/pylint.yml:3-7]()

## 6. Development Workflow Integration

The CI/CD system integrates with the broader development workflow to ensure code quality and maintain consistent standards across the Moondream codebase.

### Developer Workflow Integration

```mermaid
flowchart TD
    subgraph "Local Development"
        dev_code["Code Changes"]
        local_test["Local Quality Checks"]
        git_push["Git Push/PR"]
    end
    
    subgraph "CI Pipeline"
        pylint_workflow["pylint.yml Workflow"]
        runner_setup["ubuntu-latest + Python 3.12"]
        quality_checks["autoflake + black"]
    end
    
    subgraph "Quality Gates"
        import_validation["Import Validation"]
        style_validation["Style Validation"]
        merge_decision["Merge Decision"]
    end
    
    dev_code --> local_test
    local_test --> git_push
    git_push --> pylint_workflow
    pylint_workflow --> runner_setup
    runner_setup --> quality_checks
    quality_checks --> import_validation
    quality_checks --> style_validation
    import_validation --> merge_decision
    style_validation --> merge_decision
```

## 7. Best Practices for Contributors

### 7.1 Pre-Commit Quality Checks

Before submitting code to the repository, contributors should run the same quality checks locally that are enforced by the CI system:

```bash
# Install required tools
pip install autoflake black

# Check for unused imports
autoflake -c -r .

# Verify code formatting
black --check .
```

### 7.2 Code Formatting Standards

To ensure your code passes the `black --check .` validation:

```bash
# Format code automatically
black .

# Verify formatting compliance
black --check .
```

### 7.3 Import Management

The `autoflake -c -r .` command checks for unused imports. To clean up imports automatically:

```bash
# Remove unused imports (without -c flag)
autoflake -r --remove-all-unused-imports .
```

### 7.4 CI/CD Compliance Checklist

- [ ] Code passes `autoflake -c -r .` check
- [ ] Code passes `black --check .` formatting check
- [ ] Changes target appropriate branch (main)
- [ ] PR includes relevant code changes only

Sources: [.github/workflows/pylint.yml:25-34]()

## 8. CI/CD and Code Integration Diagram

```mermaid
graph TD
    subgraph "Development Workflow"
        Dev["Developer"] -->|"Creates"| PR["Pull Request"]
        PR -->|"Triggers"| CI["CI Workflows"]
        
        subgraph "CI Workflows"
            Lint["Linting\npylint.yml"]
            PyClient["Python Client Tests\npython-client-tests.yml"]
            NodeClient["Node.js Client Tests\nnode-client-tests.yml"]
        end
        
        CI -->|"Results"| Status["PR Status"]
        Status -->|"Passes"| Review["Code Review"]
        Review -->|"Approved"| Merge["Merge to main"]
    end
    
    subgraph "Code Organization"
        Main["Main Model Code"] --- PyClientCode["Python Client\nclients/python/"]
        Main --- NodeClientCode["Node.js Client\nclients/node/"]
        
        PyClientCode --- PyTest["Python Tests\nclients/python/tests/"]
        NodeClientCode --- NodeTest["Node.js Tests\nclients/node/src/__tests__/"]
    end
    
    PR -.->|"Changes"| Code["Repository Code"]
    Code --- Main
```

Sources: [.github/workflows/pylint.yml](), [.github/workflows/python-client-tests.yml](), [.github/workflows/node-client-tests.yml]()

---

# Page: Dependencies and Utilities

# Dependencies and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [moondream/torch/image_crops.py](moondream/torch/image_crops.py)
- [requirements.txt](requirements.txt)
- [tests/test_image_crops.py](tests/test_image_crops.py)

</details>



This page documents the project dependencies and core utility functions that support the Moondream vision-language model system. It covers the external libraries required for operation, image processing utilities for handling large images through overlap cropping strategies, and development infrastructure for testing and CI/CD.

For information about the core model architecture, see [Core Architecture](#2). For details about development workflows and testing infrastructure, see [CI/CD and Testing](#7.1).

## Project Dependencies

The Moondream project relies on several key external libraries defined in [requirements.txt:1-13](). These dependencies are organized into core runtime requirements and evaluation-specific packages.

### Core Runtime Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.5.1 | Core tensor operations and neural network framework |
| `transformers` | 4.44.0 | Hugging Face transformers for language model components |
| `Pillow` | 10.4.0 | Primary image processing library |
| `pyvips-binary` | 8.16.0 | High-performance image processing backend |
| `pyvips` | 2.2.3 | Python bindings for libvips image processing |
| `accelerate` | 0.32.1 | Hardware acceleration and distributed training |
| `huggingface-hub` | 0.24.0 | Model downloading and hub integration |
| `gradio` | 4.38.1 | Web interface for demos |

### Evaluation Dependencies

Additional packages required for running evaluations include:
- `datasets` (3.2.0) for benchmark dataset loading
- `editdistance` (0.8.1) for text similarity metrics

**Dual Image Processing Backend**

The system supports two image processing backends with automatic fallback:
- **Primary**: `pyvips` for high-performance operations [moondream/torch/image_crops.py:7-14]()
- **Fallback**: `Pillow` when pyvips is unavailable [moondream/torch/image_crops.py:12-14]()

Sources: [requirements.txt:1-13](), [moondream/torch/image_crops.py:7-14]()

## Image Processing Utilities

The image processing utilities in [moondream/torch/image_crops.py]() provide sophisticated overlap cropping and reconstruction capabilities for handling large images that exceed the model's input resolution.

### Overlap Cropping Strategy

```mermaid
graph TD
    INPUT["Input Image"] --> SELECT["select_tiling()"]
    SELECT --> PARAMS["Tiling Parameters"]
    PARAMS --> RESIZE["Image Resizing"]
    RESIZE --> GLOBAL["Global Crop Creation"]
    RESIZE --> LOCAL["Local Crops Generation"]
    
    subgraph "Tiling Calculation"
        SELECT --> MINDIM["Calculate Minimum Tiles"]
        MINDIM --> MAXCHECK["Check max_crops Constraint"]
        MAXCHECK --> ASPECT["Optimize Aspect Ratio"]
        ASPECT --> FINAL["Final Tiling (h_tiles, w_tiles)"]
    end
    
    subgraph "Crop Generation"
        GLOBAL --> GLOBALOUT["crops[0]"]
        LOCAL --> OVERLAP["Overlapping Regional Crops"]
        OVERLAP --> LOCALOUT["crops[1:n]"]
    end
    
    GLOBALOUT --> OUTPUT["OverlapCropOutput"]
    LOCALOUT --> OUTPUT
    PARAMS --> OUTPUT
```

**Key Functions:**

- `select_tiling()` [moondream/torch/image_crops.py:17-51]() - Determines optimal tile layout
- `overlap_crop_image()` [moondream/torch/image_crops.py:58-167]() - Main cropping function
- `reconstruct_from_crops()` [moondream/torch/image_crops.py:170-231]() - Reconstructs seamless images

### Overlap Crop Configuration

The `overlap_crop_image` function accepts these key parameters [moondream/torch/image_crops.py:58-92]():

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `image` | `np.ndarray` | - | Input image (H,W,C) |
| `overlap_margin` | `int` | - | Margin size in patch units |
| `max_crops` | `int` | - | Maximum number of crops allowed |
| `base_size` | `tuple[int, int]` | (378, 378) | Target crop dimensions |
| `patch_size` | `int` | 14 | Patch size in pixels |

### Reconstruction Pipeline

```mermaid
graph LR
    CROPS["torch.Tensor crops"] --> TILING["Extract Tiling Info"]
    TILING --> CALC["Calculate Output Dimensions"]
    CALC --> ALLOC["Allocate Output Tensor"]
    
    subgraph "Per-Crop Processing"
        ALLOC --> ITER["Iterate Crops"]
        ITER --> MARGINS["Determine Margin Handling"]
        MARGINS --> COORDS["Calculate Output Coordinates"]
        COORDS --> PLACE["Place Crop Region"]
    end
    
    PLACE --> SEAMLESS["Seamless Reconstructed Image"]
    
    subgraph "Margin Logic"
        MARGINS --> LEFTMARGIN["Keep Left Margin (first column)"]
        MARGINS --> RIGHTMARGIN["Keep Right Margin (last column)"]  
        MARGINS --> TOPMARGIN["Keep Top Margin (first row)"]
        MARGINS --> BOTTOMMARGIN["Keep Bottom Margin (last row)"]
    end
```

The reconstruction function handles overlapping regions by keeping margins only for boundary tiles [moondream/torch/image_crops.py:213-221](), ensuring seamless stitching without artifacts.

Sources: [moondream/torch/image_crops.py:17-231]()

## Development Setup and Testing

### Testing Infrastructure

The image processing utilities are tested through comprehensive unit tests in [tests/test_image_crops.py](). The test suite covers:

**Core Test Functions:**
- `test_overlap_crop_basic()` [tests/test_image_crops.py:6-19]() - Basic cropping functionality
- `test_overlap_crop_small_image()` [tests/test_image_crops.py:21-30]() - Edge case handling
- `test_reconstruction()` [tests/test_image_crops.py:32-58]() - Roundtrip reconstruction validation

### CI/CD Integration

```mermaid
graph TD
    TRIGGER["Push/PR to main"] --> MATRIX["Python Version Matrix"]
    MATRIX --> PY39["Python 3.9"]
    MATRIX --> PY310["Python 3.10"] 
    MATRIX --> PY311["Python 3.11"]
    MATRIX --> PY312["Python 3.12"]
    
    subgraph "Test Pipeline"
        PY39 --> SETUP39["setup-python@v5"]
        PY310 --> SETUP310["setup-python@v5"]
        PY311 --> SETUP311["setup-python@v5"] 
        PY312 --> SETUP312["setup-python@v5"]
        
        SETUP39 --> DEPS39["Install requirements.txt"]
        SETUP310 --> DEPS310["Install requirements.txt"]
        SETUP311 --> DEPS311["Install requirements.txt"]
        SETUP312 --> DEPS312["Install requirements.txt"]
        
        DEPS39 --> TEST39["pytest tests/test_image_crops.py"]
        DEPS310 --> TEST310["pytest tests/test_image_crops.py"] 
        DEPS311 --> TEST311["pytest tests/test_image_crops.py"]
        DEPS312 --> TEST312["pytest tests/test_image_crops.py"]
    end
```

The GitHub Actions workflow [.github/workflows/test.yml:1-29]() runs automated tests across multiple Python versions on every push and pull request to the main branch.

**Workflow Configuration:**
- **Trigger Events**: Push and PR to main branch [.github/workflows/test.yml:3-7]()
- **Python Versions**: 3.9, 3.10, 3.11, 3.12 [.github/workflows/test.yml:14]()
- **Test Command**: `python -m pytest tests/test_image_crops.py -v` [.github/workflows/test.yml:29]()

### Development Dependencies Installation

For local development, install dependencies using:
```bash
pip install -r requirements.txt
pip install pytest  # For running tests
```

The installation process [.github/workflows/test.yml:22-26]() includes upgrading pip and installing both runtime and testing dependencies.

Sources: [tests/test_image_crops.py:1-58](), [.github/workflows/test.yml:1-29]()

## Utility Function Integration

### Backend Selection Logic

The image processing utilities implement automatic backend selection with graceful fallback:

```mermaid
graph TD
    START["Import Phase"] --> TRYIMPORT["try: import pyvips"]
    TRYIMPORT --> SUCCESS["HAS_VIPS = True"]
    TRYIMPORT --> FAIL["except: from PIL import Image"]
    FAIL --> FALLBACK["HAS_VIPS = False"]
    
    subgraph "Runtime Execution"
        EXECUTE["overlap_crop_image()"] --> CHECK["if HAS_VIPS"]
        CHECK --> VIPS["Use pyvips.Image operations"]
        CHECK --> PIL["Use PIL.Image operations"]
        
        VIPS --> VIPSRESIZE["vips_image.resize()"]
        PIL --> PILRESIZE["pil_img.resize()"]
        
        VIPSRESIZE --> VIPSARRAY["resized.numpy()"]
        PILRESIZE --> PILARRAY["np.asarray(resized)"]
    end
    
    SUCCESS --> EXECUTE
    FALLBACK --> EXECUTE
```

This design ensures the system works in environments where the high-performance `pyvips` library may not be available, falling back to the more universally available `Pillow` library [moondream/torch/image_crops.py:124-151]().

### Type Definitions

The module defines structured return types for better code clarity:

```python
class OverlapCropOutput(TypedDict):
    crops: np.ndarray
    tiling: tuple[int, int]
```

This `TypedDict` [moondream/torch/image_crops.py:53-56]() provides type hints for the overlap cropping output, ensuring proper handling of the crops array and tiling metadata.

Sources: [moondream/torch/image_crops.py:7-14](), [moondream/torch/image_crops.py:53-56](), [moondream/torch/image_crops.py:124-151]()