# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This document provides a technical introduction to the Qwen2.5-VL and Qwen3-VL repository, a vision-language model system that enables multimodal understanding across images, documents, and videos. This generation delivers comprehensive upgrades across text understanding, visual perception, and agent interaction capabilities [README.md:17-21]().

For details about specific model components, see [Model Architecture](#2). For deployment options, see [Deployment](#5).

## System Architecture

The repository follows a modular architecture designed to process various visual inputs alongside text. The system consists of core model components, preprocessing utilities (`qwen-vl-utils`), and interfaces for different usage scenarios ranging from local inference to containerized serving.

```mermaid
graph TD
    subgraph "Core Components (transformers)"
        A["Qwen2_5_VLForConditionalGeneration"]
        B["Qwen3_VLForConditionalGeneration"]
        C["AutoProcessor"]
    end
    
    subgraph "Vision Processing (qwen-vl-utils)"
        D["fetch_image()"]
        E["fetch_video()"]
        F["process_vision_info()"]
        G["smart_resize()"]
    end
    
    subgraph "User Interfaces & Deployment"
        H["web_demo_mm.py"]
        I["vLLM Serving"]
        J["Cookbooks/Notebooks"]
        K["Dockerfile-qwen3vl-cu128"]
    end
    
    C --- F
    F --> D
    F --> E
    D --> G
    H --> A
    H --> B
    I --> A
    K --> H
```

Sources: [README.md:17-46](), [docker/Dockerfile-qwen3vl-cu128:2-14]()

## Key Capabilities

The Qwen-VL series, particularly Qwen3-VL, extends capabilities with several key enhancements:

1.  **Visual Agent**: Operates PC/mobile GUIs by recognizing elements and invoking tools [README.md:26-26]().
2.  **Advanced Spatial Perception**: Provides 2D grounding and enables 3D grounding for spatial reasoning and embodied AI [README.md:30-30]().
3.  **Long Context & Video Understanding**: Native 256K context (expandable to 1M) with second-level indexing for hours-long video [README.md:32-32]().
4.  **Enhanced Multimodal Reasoning**: Excels in STEM/Math via causal analysis and evidence-based answers [README.md:34-34]().
5.  **Expanded OCR**: Supports 32 languages with improved structure parsing for long documents [README.md:38-38]().

For details, see [Key Features and Capabilities](#1.1).

Sources: [README.md:24-42]()

## Inference Pipeline

The diagram below illustrates the data flow from raw media to model generation, highlighting the relationship between the `qwen-vl-utils` processing layer and the `transformers` model layer.

```mermaid
flowchart LR
    subgraph "Input Preprocessing"
        A["Raw Media (URL/Path/B64)"] --> B["fetch_image / fetch_video"]
        B --> C["smart_resize / smart_nframes"]
        C --> D["process_vision_info"]
    end
    
    subgraph "Model Execution"
        D --> E["AutoProcessor.apply_chat_template"]
        E --> F["Qwen2_5_VLForConditionalGeneration.generate"]
        F --> G["Qwen3_VLForConditionalGeneration.generate"]
    end
    
    subgraph "Output Generation"
        F --> H["batch_decode"]
        G --> H
        H --> I["Text/JSON/HTML Response"]
    end
```

Sources: [README.md:136-197]()

## Core Components

### Model Classes
The primary interfaces are managed through the Hugging Face `transformers` library:
*   `Qwen2_5_VLForConditionalGeneration` / `Qwen3_VLForConditionalGeneration`: The main model classes handling the vision encoder and LLM backbone.
*   `AutoProcessor`: Manages the end-to-end processing of text tokenization and visual feature preparation.

### Vision Processing Utilities
The `qwen-vl-utils` package is a mandatory dependency for the inference pipeline [docker/Dockerfile-qwen3vl-cu128:7-7]().

| Function | Purpose |
|----------|---------|
| `fetch_image()` | Loads image data from URLs, local paths, or Base64 strings. |
| `fetch_video()` | Handles video decoding using backends like `torchcodec`, `decord`, or `torchvision`. |
| `process_vision_info()` | High-level wrapper to extract visual features from conversation messages. |
| `smart_resize()` | Resizes inputs to align with the model's patch-based requirements while maintaining aspect ratio. |

Sources: [README.md:107-115](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

## Model Architecture Highlights

Qwen3-VL introduces several architectural updates to improve temporal and spatial reasoning:

1.  **Interleaved-MRoPE**: Full-frequency allocation over time, width, and height via robust positional embeddings [README.md:50-50]().
2.  **DeepStack**: Fuses multi-level ViT features to capture fine-grained details and sharpen alignment [README.md:52-52]().
3.  **Text–Timestamp Alignment**: Replaces T-RoPE with precise, timestamp-grounded event localization for video [README.md:54-54]().
4.  **Thinking Models**: Reasoning-enhanced editions available for complex tasks [README.md:21-21]().

Sources: [README.md:43-56]()

## Deployment and Integration

The repository supports various deployment patterns to accommodate different hardware constraints:

*   **Local Inference**: Direct use via `transformers` with support for `flash_attention_2` [README.md:136-197]().
*   **vLLM Serving**: High-performance OpenAI-compatible API serving [README.md:631-687]().
*   **Web Demo**: A Gradio-based interface (`web_demo_mm.py`) for interactive testing [docker/Dockerfile-qwen3vl-cu128:14-14]().
*   **Docker**: Standardized environments using `Dockerfile-qwen3vl-cu128` [docker/Dockerfile-qwen3vl-cu128:1-2]().

For hardware requirements and environment setup, see [System Requirements](#1.2).

Sources: [README.md:631-687](), [docker/Dockerfile-qwen3vl-cu128:1-14]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/assets/agent_function_call/mobile_en_example.png](cookbooks/assets/agent_function_call/mobile_en_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/computer_use.ipynb](cookbooks/computer_use.ipynb)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This page details the primary capabilities of the Qwen2.5-VL and Qwen3-VL series. These models represent a significant advancement in multimodal vision-language modeling, offering unified processing for images, long-form videos, and complex document structures.

## Overview of Capabilities

Qwen3-VL delivers comprehensive upgrades in visual perception, spatial reasoning, and agentic interaction. It is available in **Dense** and **MoE (Mixture-of-Experts)** architectures, with specialized **Thinking** editions for enhanced reasoning [README.md:16-22]().

```mermaid
flowchart TB
    subgraph "Core Capabilities"
        direction TB
        A["Universal Recognition"] --> B["Document Parsing"]
        A --> C["Spatial Understanding"]
        A --> D["Video Understanding"]
        A --> E["Agent Capabilities"]
    end

    subgraph "Technical Foundations"
        direction TB
        F["Interleaved-MRoPE"] --> G["Long Context (up to 1M)"]
        H["DeepStack Fusion"] --> I["Fine-grained Alignment"]
        J["Thinking Models"] --> K["Logical Visual Reasoning"]
    end

    A -.-> F
    A -.-> H
```
Sources: [README.md:17-31](), [README.md:43-56]()

## Document Parsing and OCR

Qwen2.5-VL and Qwen3-VL provide industry-leading document parsing, supporting 32 languages [README.md:38]().

*   **Qwenvl HTML Format**: Outputs document contents with positional information (via `data-bbox` attributes) for precise reconstruction [cookbooks/document_parsing.ipynb:10-15]().
*   **Qwenvl Markdown Format**: Converts images to Markdown, representing tables in LaTeX with coordinate-based placeholders for layout accuracy [cookbooks/document_parsing.ipynb:10-15]().
*   **Robust Recognition**: High accuracy in low light, blur, or tilt, including support for ancient characters and technical jargon [README.md:38-39]().

### Position-Aware Parsing Flow
```mermaid
flowchart LR
    subgraph "Code Entity Space"
        P["AutoProcessor"]
        M["Qwen2_5_VLForConditionalGeneration"]
        U["clean_and_format_html"]
    end

    subgraph "Data Flow"
        direction LR
        A["Doc Image"] --> P
        P --> M
        M --> B["Raw HTML Output"]
        B --> U
        U --> C["Structured Position Data"]
    end
```
Sources: [cookbooks/document_parsing.ipynb:10-15](), [cookbooks/ocr.ipynb:106-154]()

## Object Grounding and Spatial Reasoning

The models move beyond simple detection to "Embodied AI" reasoning, understanding affordances and 3D spatial layouts [cookbooks/spatial_understanding.ipynb:8-12]().

*   **2D Grounding**: Identifies objects using a normalized `[y1, x1, y2, x2]` coordinate system (0-999) [cookbooks/ocr.ipynb:112-114]().
*   **3D Grounding**: Judges viewpoints, occlusions, and 3D positions for spatial reasoning [README.md:30-31]().
*   **Point-based Localization**: Pinpoints specific coordinates for actions (e.g., `point_2d` for clicking) [cookbooks/spatial_understanding.ipynb:104-106]().

Sources: [README.md:25-26](), [cookbooks/spatial_understanding.ipynb:8-12](), [cookbooks/ocr.ipynb:106-154]()

## Video Understanding and Temporal Grounding

Qwen3-VL introduces **Text–Timestamp Alignment**, moving beyond T-RoPE to precise, second-level event localization [README.md:53-54]().

*   **Long Context**: Native 256K context, expandable to 1M, supporting hours-long video [README.md:32-33]().
*   **Temporal mRoPE**: Full-frequency allocation over time, width, and height for robust long-horizon reasoning [README.md:50-51]().
*   **Second-level Indexing**: Ability to ground specific queries to exact timestamps in video streams [README.md:32-33]().

Sources: [README.md:32-36](), [README.md:50-54]()

## Agent Capabilities (GUI Interaction)

Qwen3-VL acts as a visual agent capable of operating PC and mobile GUIs [README.md:26-27]().

*   **Tool Use**: Invokes tools like `computer_use` and `mobile_use` via XML-style `<tool_call>` tags [cookbooks/computer_use.ipynb:157-168](), [cookbooks/mobile_agent.ipynb:1]().
*   **Coordinate Mapping**: Translates model-predicted normalized coordinates (1000x1000 grid) to absolute screen pixels for execution [cookbooks/mobile_agent.ipynb:35-37]().
*   **Logic Preprocessing**: Uses `NousFnCallPrompt` from `qwen_agent` to format system messages for function calling [cookbooks/computer_use.ipynb:162-168]().

### Agent Interaction Sequence
```mermaid
sequenceDiagram
    participant User
    participant Model as Qwen3-VL-Thinking
    participant Agent as ComputerUse Tool
    
    User->>Model: "Open the search bar and type Musk"
    Model->>Model: Reasoning (Thought Process)
    Model->>User: <tool_call>{"name": "mobile_use", "action": "click", "coordinate": [447, 81]}</tool_call>
    Note over Model, Agent: Coordinate [447, 81] mapped to Screen Pixels
    Agent->>User: Action Executed
```
Sources: [cookbooks/computer_use.ipynb:157-193](), [cookbooks/mobile_agent.ipynb:1]()

## Thinking Model Support

Qwen3-VL includes **Thinking** editions designed for complex STEM, math, and causal analysis [README.md:21, 34]().

*   **Evidence-based Reasoning**: The model generates internal "Thoughts" before providing a final answer, visible in the `web_demo_mm.py` interface [README.md:21]().
*   **Lossless Fusion**: Seamless text-vision integration allows the model to reason about visual evidence with the same logical depth as pure LLMs [README.md:40]().

Sources: [README.md:21-40](), [README.md:63-66]()

## Model Variants

| Model Series | Architecture | Size | Key Feature |
| :--- | :--- | :--- | :--- |
| **Qwen3-VL-2B/4B/8B** | Dense | 2B, 4B, 8B | Edge/Mobile Deployment [README.md:63-64]() |
| **Qwen3-VL-32B** | Dense | 32B | High-performance Reasoning [README.md:63]() |
| **Qwen3-VL-30B-A3B** | MoE | 30B (3B active) | Efficient Throughput [README.md:65]() |
| **Qwen3-VL-235B-A22B** | MoE | 235B (22B active) | Cloud-scale SOTA [README.md:66]() |

Sources: [README.md:63-66]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/requirements.lock](qwen-vl-utils/requirements.lock)

</details>



This page outlines the hardware and software prerequisites for running Qwen2.5-VL and Qwen3-VL models. It covers compute resources, memory requirements, software dependencies, and discusses deployment options for the latest generation of vision-language models.

## Overview

The QwenVL series includes models ranging from edge-optimized dense architectures to large-scale Mixture-of-Experts (MoE) variants. Qwen3-VL introduces new capabilities such as precise timestamp-grounded event localization and **DeepStack** multi-level feature fusion, which place specific demands on the software stack.

### System Architecture to Code Mapping

The following diagram bridges high-level system components to the specific code entities responsible for their execution.

**Diagram: System Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Multimodal Input"]
        Hardware["Hardware Selection"]
        Inference["Inference Engine"]
    end

    subgraph "Code Entity Space"
        Input --> |"Processes"| Proc["AutoProcessor [transformers]"]
        Proc --> |"Uses"| Utils["qwen-vl-utils"]
        Utils --> |"Calls"| PV["process_vision_info() [qwen_vl_utils.vision_process:44]"]
        
        Hardware --> |"Requires"| FA2["FlashAttention2 [flash_attn]"]
        Hardware --> |"Requires"| CUDA["CUDA 12.x"]
        
        Inference --> |"Dense/MoE"| Model["Qwen2_5_VLForConditionalGeneration"]
        Inference --> |"High Throughput"| VLLM["vLLM Serve [vllm.entrypoints.openai.api_server]"]
    end

    subgraph "Data Flow"
        PV --> |"TCHW Tensor"| Model
        FA2 --> |"Optimizes"| Model
    end
```
Sources: [README.md:17-40](), [README.md:43-55](), [qwen-vl-utils/requirements.lock:12-30]()

## Hardware Requirements

### GPU Memory Requirements

The primary hardware constraint is GPU memory (VRAM). Qwen3-VL introduces several new sizes, including MoE architectures like the 30B-A3B and 235B-A22B.

| Model Size | Precision | Estimated Min VRAM | Recommended VRAM |
| :--- | :--- | :--- | :--- |
| **Qwen3-VL-2B** | BF16 | 5 GB | 8 GB |
| **Qwen3-VL-4B** | BF16 | 9 GB | 12 GB |
| **Qwen3-VL-8B** | BF16 | 17 GB | 24 GB |
| **Qwen3-VL-32B** | BF16 | 65 GB | 80 GB |
| **Qwen3-VL-30B-A3B** (MoE) | BF16 | 12 GB (Active) | 24 GB |
| **Qwen3-VL-235B-A22B** (MoE) | FP8 | 240 GB+ | 320 GB+ (Multi-GPU) |

> **Note**: For Qwen3-VL, FP8 versions are officially released to optimize deployment for H100/H200 and similar architectures [README.md:65-66]().

### Hardware Acceleration
*   **Flash Attention 2**: Highly recommended for long-context video understanding (up to 256K-1M tokens) [README.md:32-33]().
*   **CUDA**: The provided Docker environments utilize CUDA 12.8 for Qwen3-VL to support the latest kernels [docker/Dockerfile-qwen3vl-cu128:1-2]().

Sources: [README.md:61-73](), [README.md:200-211]()

## Software Requirements

### Core Dependencies
The software stack relies on `transformers` and `qwen-vl-utils` for preprocessing.

**Diagram: Software Dependency Graph**
```mermaid
graph TD
    subgraph "Environment [rye-managed]"
        Base["Python 3.10+"]
        Base --> Torch["torch==2.4.0 [requirements-dev.lock:76]"]
        Torch --> TV["torchvision==0.19.0 [requirements-dev.lock:78]"]
        Base --> Transformers["transformers [latest git]"]
    end

    subgraph "Vision Backends [qwen-vl-utils]"
        Utils["qwen-vl-utils==0.0.14"]
        Utils --> AV["av==12.3.0 [requirements.lock:13]"]
        Utils --> Decord["decord==0.6.0 [requirements.lock:19]"]
        Utils --> TCodec["torchcodec==0.7 [Dockerfile-qwen3vl-cu128:8]"]
    end

    Transformers --> Utils
```
Sources: [qwen-vl-utils/requirements-dev.lock:1-85](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

### Video Processing Backends
Qwen3-VL's advanced video temporal modeling (Text-Timestamp Alignment) requires robust decoding backends [README.md:54-55]().

1.  **torchcodec (Recommended)**: Best for performance and compatibility. Installed as version `0.7` in official Docker images [docker/Dockerfile-qwen3vl-cu128:8]().
2.  **decord**: Fast, but supports HTTP only. Version `0.6.0` is specified in the lockfiles [qwen-vl-utils/requirements.lock:19]().
3.  **torchvision**: Default fallback, requires version `≥0.19.0` for full URL support [qwen-vl-utils/requirements-dev.lock:78]().

Sources: [README.md:110-115](), [qwen-vl-utils/requirements.lock:19-20]()

## Deployment Environment

### Docker Environment
For Qwen3-VL, a specialized Dockerfile is provided that builds upon `vllm-openai` to provide an out-of-the-box serving environment.

**Key Components in `Dockerfile-qwen3vl-cu128`:**
*   **Base Image**: `vllm/vllm-openai:v0.11.0` [docker/Dockerfile-qwen3vl-cu128:2]().
*   **Core Libraries**: `transformers`, `qwen-vl-utils==0.0.14`, `torchcodec==0.7` [docker/Dockerfile-qwen3vl-cu128:6-8]().
*   **Web Demo Support**: `gradio==5.49.1` and `transformers-stream-generator` [docker/Dockerfile-qwen3vl-cu128:9-10]().

### Serving with vLLM
Production serving of Qwen3-VL requires `vLLM > 0.7.2` to support the specific multimodal architectures and `Interleaved-MRoPE` implementation [README.md:50-51](), [README.md:692-703]().

**Recommended vLLM Command for Qwen3-VL:**
```bash
vllm serve Qwen/Qwen3-VL-8B-Instruct \
  --port 8000 \
  --dtype bfloat16 \
  --limit-mm-per-prompt image=10,video=5
```
Sources: [README.md:692-798](), [docker/Dockerfile-qwen3vl-cu128:1-14]()

---

# Page: Model Architecture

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

# Page: Vision Encoder

# Vision Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



## Purpose and Scope
This document describes the Vision Encoder component of the Qwen2.5-VL and Qwen3-VL architectures. The Vision Encoder is responsible for processing visual inputs (images and videos) into high-dimensional embeddings. Key advancements include the **DeepStack** multi-level feature fusion, **Interleaved-MRoPE** for spatial-temporal grounding, and optimized Transformer blocks featuring **Window Attention**, **SwiGLU**, and **RMSNorm**.

## Architecture Overview

The Vision Encoder utilizes a Vision Transformer (ViT) backbone optimized for multimodal alignment. In Qwen3-VL, this is represented by classes such as `Qwen3VLVisionModel` [qwen-vl-finetune/qwenvl/train/trainer.py:20]() and `Qwen3VLMoeVisionModel` [qwen-vl-finetune/qwenvl/train/trainer.py:25]().

### Vision Pipeline and Feature Fusion
The architecture moves beyond simple linear projections by implementing **DeepStack**, which fuses multi-level ViT features to capture fine-grained details [README.md:52-53]().

```mermaid
graph TD
    subgraph "Vision_Processing_Pipeline"
        Input["Image/Video Input"] --> Patchify["Patch Embedding"]
        Patchify --> ViTBlocks["ViT Transformer Blocks"]
        
        subgraph "DeepStack_Fusion"
            ViTBlocks -- "Level 1 Features" --> Fusion["Feature Fusion Module"]
            ViTBlocks -- "Level n Features" --> Fusion
        end
        
        Fusion --> Proj["MLP Projector"]
        Proj --> VisualTokens["Visual Tokens (T, H, W)"]
    end
```
Sources: [README.md:43-53](), [qwen-vl-finetune/qwenvl/train/trainer.py:19-27]()

## Technical Implementation Details

### Window Attention Mechanism
To handle high-resolution inputs without the quadratic memory cost of global attention, the encoder partitions the image into non-overlapping windows. Self-attention is computed locally within these windows [README.md:43-46](). This is particularly critical for the large context windows supported by the model (up to 1M tokens) [README.md:32]().

### Normalization and Activation
The Vision Encoder blocks mirror the LLM backbone's architecture to ensure feature compatibility:
*   **RMSNorm**: Used for layer normalization to improve training stability and computational efficiency [qwen-vl-finetune/qwenvl/train/trainer.py:71]().
*   **SwiGLU**: Implemented in the feed-forward networks (FFN) to provide better gradient flow compared to standard GELU [README.md:43-46]().
*   **Q/K Norm**: In Qwen3-VL, query and key states are normalized (`q_norm`, `k_norm`) before computing attention to prevent training instability at scale [qwen-vl-finetune/qwenvl/train/trainer.py:175-176]().

### Flash Attention Integration
For training and high-throughput inference, the Vision Encoder utilizes `flash_attn_varlen_func` to handle the variable-length sequences generated by dynamic resolution patches [qwen-vl-finetune/qwenvl/train/trainer.py:95-104]().

## Visual Token Generation

Visual inputs are converted into tokens based on a grid defined by Temporal (T), Height (H), and Width (W) dimensions.

### Grid Representation (`THW`)
The `image_grid_thw` and `video_grid_thw` tensors define the layout of visual tokens [qwen-vl-finetune/qwenvl/data/rope2d.py:8-9](). 
*   **Images**: Typically have $T=1$.
*   **Videos**: $T$ represents the number of sampled frames.
*   **Spatial Merging**: Tokens are often merged (e.g., `spatial_merge_size=2`) to reduce the total token count before entering the LLM [qwen-vl-finetune/qwenvl/data/rope2d.py:78-79]().

### Positional Embedding (Interleaved-MRoPE)
Qwen3-VL introduces **Interleaved-MRoPE**, which allocates frequency components across time, width, and height [README.md:50](). Unlike Qwen2-VL, Qwen3-VL uses **timestamps** for temporal grounding instead of absolute position IDs for video frames [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserPrompt["'Describe the red car in this video'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        Processor["AutoProcessor"]
        ViT["Qwen3VLVisionModel"]
        RoPE["get_rope_index_3"]
        Trainer["flash_attention_forward"]
    end

    UserPrompt --> Processor
    Processor -- "image_grid_thw" --> ViT
    ViT -- "hidden_states" --> RoPE
    RoPE -- "position_embeddings" --> Trainer
```
Sources: [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/train/trainer.py:163-180]()

## Configuration and Token Budgeting

The Vision Encoder's output is dynamically scaled using the `min_pixels` and `max_pixels` parameters.

| Parameter | Function | Source |
| :--- | :--- | :--- |
| `min_pixels` | Minimum resolution (e.g., $256 \times 28 \times 28$) | [README.md:157]() |
| `max_pixels` | Maximum resolution (e.g., $1280 \times 28 \times 28$) | [README.md:158]() |
| `fps` | Temporal sampling rate for video | [README.md:290]() |

### Token Count Calculation
The number of visual tokens is determined by the total pixels divided by the patch size (typically $14 \times 14$ or $28 \times 28$ after merging). For example, a setting of `max_pixels = 1280 * 28 * 28` results in approximately 1280 visual tokens [README.md:158]().

## Summary
The Qwen2.5-VL and Qwen3-VL Vision Encoders provide a robust foundation for multimodal tasks by combining high-resolution spatial perception with precise temporal grounding. Through innovations like DeepStack and Interleaved-MRoPE, the encoder enables the model to "recognize everything" from fine-grained OCR to complex 3D spatial reasoning [README.md:30-38]().

---

# Page: Language Model

# Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



This document describes the language model component of Qwen2.5-VL and Qwen3-VL, explaining how it processes text, integrates visual inputs, and utilizes advanced positional encoding systems like Interleaved-MRoPE and YaRN.

## Purpose and Architecture

The language model (LLM) acts as the reasoning backbone of the system. It receives fused multimodal embeddings and generates text responses based on combined visual and textual context. In the codebase, the LLM is represented by classes such as `Qwen2_5_VLModel` [qwen-vl-finetune/qwenvl/train/trainer.py:17]() and `Qwen3VLModel` [qwen-vl-finetune/qwenvl/train/trainer.py:21]().

### Model Variants and Architectures

The Qwen series supports two primary architectural styles:
1.  **Dense Models**: Standard transformer architecture (e.g., Qwen2.5-VL-7B, Qwen3-VL-8B).
2.  **Mixture-of-Experts (MoE)**: Utilizes sparse activation to scale parameters while maintaining inference efficiency (e.g., Qwen3-VL-30B-A3B). These are implemented via `Qwen3VLMoeModel` [qwen-vl-finetune/qwenvl/train/trainer.py:26]().

### Architecture Entity Map

This diagram maps high-level conceptual components to the specific classes and functions used in the implementation.

```mermaid
graph TD
    subgraph "Language Model Backbone"
        A["Qwen2_5_VLModel / Qwen3VLModel"] -- "Inherits" --> B["Qwen2VLModel"]
        C["Qwen3VLMoeModel"] -- "Sparse Variant" --> B
    end

    subgraph "Attention Mechanism"
        D["qwen2vl_forward / qwen3vl_forward"] -- "Calls" --> E["flash_attention_forward"]
        E -- "Executes" --> F["flash_attn_varlen_func"]
    end

    subgraph "Positional Encoding"
        G["apply_multimodal_rotary_pos_emb"] -- "Used by" --> D
        H["apply_rotary_pos_emb"] -- "Used by" --> D
    end
    
    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:10-27](), [qwen-vl-finetune/qwenvl/train/trainer.py:95-104]()

## Interleaved-MRoPE Positional Encoding

Qwen3-VL introduces **Interleaved-MRoPE**, which provides full-frequency allocation over time, width, and height dimensions [README.md:50-51](). Unlike standard RoPE, Multimodal Rotary Positional Embedding (mRoPE) decomposes the embedding space to represent 3D grid structures (Temporal, Height, Width).

### Positional Index Calculation
The logic for generating these indices is found in `rope2d.py`. 
- **Qwen2.5-VL**: Uses `get_rope_index_25` [qwen-vl-finetune/qwenvl/data/rope2d.py:125](), which calculates 3D rotary indices for vision and 1D for text.
- **Qwen3-VL**: Uses `get_rope_index_3` [qwen-vl-finetune/qwenvl/data/rope2d.py:5](), which transitions from absolute time IDs to **timestamps** for temporal grounding [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

### mRoPE Data Flow

```mermaid
flowchart TD
    subgraph "Positional Indexing (rope2d.py)"
        A["Input IDs & Grid THW"] --> B{"Model Version?"}
        B -- "Qwen2.5" --> C["get_rope_index_25"]
        B -- "Qwen3" --> D["get_rope_index_3"]
        
        C --> E["3D RoPE Indices"]
        D --> F["Timestamp-based Indices"]
    end

    subgraph "Forward Pass (trainer.py)"
        E --> G["apply_multimodal_rotary_pos_emb"]
        F --> H["apply_rotary_pos_emb"]
        G --> I["Attention Q/K States"]
        H --> I
    end
```
Sources: [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/data/rope2d.py:125-132](), [qwen-vl-finetune/qwenvl/train/trainer.py:135-137](), [qwen-vl-finetune/qwenvl/train/trainer.py:180-181]()

## Context Extension and YaRN

To handle long-context multimodal inputs (up to 256K native, expandable to 1M), the models support **YaRN** (Yet another RoPE extensioN) [README.md:32](). 

YaRN scales the rotary frequencies to allow the model to extrapolate beyond its original training sequence length. In the configuration, this is defined by `mrope_section` and a scaling `factor` [README.md:575-580](). 

**Note**: While YaRN extends context, it may impact fine-grained spatial and temporal localization accuracy [README.md:588-591]().

## Text-Timestamp Alignment

A significant update in Qwen3-VL is the move beyond `T-RoPE` to precise **Text-Timestamp Alignment** [README.md:54-55](). 
- The model uses specific timestamp tokens (e.g., `<t1>`, `<t2>`) to separate video frames [qwen-vl-finetune/qwenvl/data/rope2d.py:15]().
- In `get_rope_index_3`, the temporal index (`t_index`) for visual tokens is often set to 0 because the temporal information is now explicitly encoded via these timestamps in the text stream [qwen-vl-finetune/qwenvl/data/rope2d.py:86-87]().

## Training and Inference Integration

The LLM integrates with the `FlashAttention2` mechanism for efficiency during training and inference. The `flash_attention_forward` function handles variable-length sequences (`flash_attn_varlen_func`) by using an `attention_mask` to derive `cu_seqlens` [qwen-vl-finetune/qwenvl/train/trainer.py:85-104]().

### Forward Pass Execution
1.  **Projection**: Hidden states are projected to Q, K, V using `q_proj`, `k_proj`, and `v_proj` [qwen-vl-finetune/qwenvl/train/trainer.py:126-128]().
2.  **Positional Embedding**: `apply_multimodal_rotary_pos_emb` (for Qwen2.5) or `apply_rotary_pos_emb` (for Qwen3) is applied to Q and K [qwen-vl-finetune/qwenvl/train/trainer.py:135-137, 180-181]().
3.  **Attention**: The `flash_attention_forward` utility computes the weighted representation [qwen-vl-finetune/qwenvl/train/trainer.py:143-154]().
4.  **Output**: Results are projected back through `o_proj` [qwen-vl-finetune/qwenvl/train/trainer.py:157]().

Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:112-159](), [qwen-vl-finetune/qwenvl/train/trainer.py:163-195]()

---

# Page: Vision Processing Utilities

# Vision Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/.python-version](qwen-vl-utils/.python-version)
- [qwen-vl-utils/README.md](qwen-vl-utils/README.md)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py](qwen-vl-utils/src/qwen_vl_utils/__init__.py)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



## Purpose and Scope

The Vision Processing Utilities component consists of a specialized package called `qwen-vl-utils` that serves as the critical bridge between raw visual inputs and the Qwen2.5-VL/Qwen3-VL models. This package provides essential functions to process images and videos from various sources and transform them into the appropriate format required by the model. It abstracts away the complexity of vision processing, letting developers focus on building applications rather than handling the intricacies of visual data preparation.

For information about how these utilities are used in the inference pipeline, see [Usage](#4). For details about the model architecture that processes these visual inputs, see [Model Architecture](#2).

## Package Overview

```mermaid
graph TD
    [qwen_vl_utils_Package] --> [Vision_Processing_Functions]
    [Vision_Processing_Functions] --> [fetch_image]
    [Vision_Processing_Functions] --> [fetch_video]
    [Vision_Processing_Functions] --> [process_vision_info]
    [Vision_Processing_Functions] --> [smart_resize]
    [Vision_Processing_Functions] --> [extract_vision_info]
    
    [Input_Sources] --> [Vision_Processing_Functions]
    [Input_Sources] --> [Local_Files]
    [Input_Sources] --> [URLs]
    [Input_Sources] --> [Base64_encoded]
    [Input_Sources] --> [PIL_Image_Objects]
    
    [Output_Formats] --> [Processed_Images]
    [Output_Formats] --> [Processed_Videos]
    [Output_Formats] --> [Video_Parameters]
```

The `qwen-vl-utils` package provides a concise set of functions that handle different types of visual inputs, process them according to model requirements, and convert them into formats suitable for the Qwen-VL series.

Sources:
- [qwen-vl-utils/README.md:1-4]()
- [qwen-vl-utils/pyproject.toml:1-15]()
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py:1-7]()

## Core Functions

The package centers around several key functions that work together to process visual information:

| Function | Purpose |
|----------|---------|
| `process_vision_info()` | Main function that extracts and processes visual content from messages [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]() |
| `fetch_image()` | Retrieves and processes images from various sources, including resizing [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]() |
| `fetch_video()` | Retrieves and processes videos from files or frame collections [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:182-205]() |
| `smart_resize()` | Intelligently resizes visual content to optimal dimensions based on token limits [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]() |
| `extract_vision_info()` | Low-level utility to parse media URLs and types from message lists [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:287-313]() |

### Processing Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PVI as "process_vision_info()"
    participant FI as "fetch_image()"
    participant FV as "fetch_video()"
    participant SR as "smart_resize()"
    participant Proc as "AutoProcessor"
    participant Model as "Qwen2_5_VLForConditionalGeneration"
    
    App->>PVI: messages
    PVI->>FI: Extract image references
    FI->>SR: Raw images
    SR->>FI: Resized dimensions
    FI->>PVI: Processed PIL.Image
    
    PVI->>FV: Extract video references
    FV->>SR: Video frames
    SR->>FV: Resized dimensions
    FV->>PVI: Processed TCHW Tensors
    
    PVI->>App: images, videos, video_kwargs
    App->>Proc: text, images, videos, video_kwargs
    Proc->>Model: model inputs
    Model->>App: generated response
```

This diagram illustrates how the functions in `qwen-vl-utils` work together to process visual content before it's passed to the model. For Qwen2.5-VL and Qwen3-VL, `process_vision_info` returns additional `video_kwargs` such as `video_grid_thw` for temporal grounding [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:277-284]().

Sources:
- [qwen-vl-utils/README.md:16-50]()
- [qwen-vl-utils/README.md:86-94]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]()

## Supported Input Formats

The package is designed to handle visual inputs from a variety of sources:

### Image Inputs
- Local file paths (`file:///path/to/your/image.jpg`)
- URLs (`http://path/to/your/image.jpg`)
- Base64-encoded images (`data:image;base64,/9j/...`)
- PIL Image objects (`PIL.Image.Image`)
- Custom dimensions via parameters (`resized_height`, `resized_width`)

### Video Inputs
- Local video files (`file:///path/to/video1.mp4`)
- Collections of frame images (`["file:///path/to/frame1.jpg", "file:///path/to/frame2.jpg"]`)
- Customization options:
  - Frame rate (`fps`) or specific frame count (`nframes`) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()
  - Frame dimensions (`resized_height`, `resized_width`)
  - Maximum video tokens (configurable via `VIDEO_MAX_PIXELS` environment variable) [qwen-vl-utils/README.md:59-61]()

Sources:
- [qwen-vl-utils/README.md:20-40]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-120]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

## Integration with the Model Pipeline

```mermaid
graph TD
    [User_Messages] --> [process_vision_info]
    [process_vision_info] --> [Processed_Images]
    [process_vision_info] --> [Processed_Videos]
    [process_vision_info] --> [video_kwargs]
    
    [Chat_Template] --> [Text_Input]
    
    [Processed_Images] --> [AutoProcessor]
    [Processed_Videos] --> [AutoProcessor]
    [video_kwargs] --> [AutoProcessor]
    [Text_Input] --> [AutoProcessor]
    
    [AutoProcessor] --> [Model_Inputs]
    [Model_Inputs] --> [Qwen2_5_VLForConditionalGeneration]
    [Qwen2_5_VLForConditionalGeneration] --> [Generated_Response]
```

The `process_vision_info()` function extracts and processes visual information from the user's messages, while the processor's `apply_chat_template()` method prepares the text. The processed visual and textual information is then combined by the `AutoProcessor` to create the inputs for the model.

Sources:
- [qwen-vl-utils/README.md:86-94]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-285]()

## Dependencies

The package maintains minimal core dependencies to ensure lightweight integration:

| Dependency | Purpose |
|------------|---------|
| `requests` | Fetching images and videos from URLs |
| `pillow` | Image processing and manipulation |
| `av` | Audio/video processing library |
| `packaging` | Package version and metadata handling |
| `decord` (optional) | Enhanced video processing capabilities [qwen-vl-utils/pyproject.toml:35-38]() |

Development dependencies managed via `rye` include `torch` and `torchvision` for tensor operations [qwen-vl-utils/pyproject.toml:44-49]().

Sources:
- [qwen-vl-utils/pyproject.toml:8-13]()
- [qwen-vl-utils/pyproject.toml:44-49]()

## Installation

The package can be installed via pip:

```bash
pip install qwen-vl-utils
```

It requires Python 3.8 or higher [qwen-vl-utils/pyproject.toml:15]() and is currently in Beta development status (version 0.0.14) [qwen-vl-utils/pyproject.toml:3]().

Sources:
- [qwen-vl-utils/README.md:5-9]()
- [qwen-vl-utils/pyproject.toml:2-3]()
- [qwen-vl-utils/pyproject.toml:15]()

## Position in System Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        [Web_Demo]
        [API_Service]
        [Cookbooks]
    end
    
    subgraph "Processing_Layer_qwen_vl_utils"
        [fetch_image]
        [fetch_video] 
        [process_vision_info]
        [smart_resize]
    end
    
    subgraph "Model Layer"
        [AutoProcessor]
        [Qwen_VL_Model]
    end
    
    [Web_Demo] --> [process_vision_info]
    [API_Service] --> [process_vision_info]
    [Cookbooks] --> [process_vision_info]
    
    [process_vision_info] --> [AutoProcessor]
    [AutoProcessor] --> [Qwen_VL_Model]
```

The Vision Processing Utilities serve as a critical middleware component. All user interfaces rely on these utilities to prepare visual inputs (like resizing via `smart_resize` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]()) before they reach the model layer.

Sources:
- [qwen-vl-utils/README.md:1-125]()
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:1-313]()

## Further Information

For more detailed information about specific aspects of the Vision Processing Utilities, refer to:

- [Image and Video Processing](#3.1) — Detailed explanation of image and video processing functions, including `smart_resize` and `smart_nframes`.
- [Vision Information Extraction](#3.2) — How to extract and process vision information from conversations using `process_vision_info`.
- [Package Dependencies](#3.3) — Comprehensive list of dependencies, optional backends, and environment management.

---

# Page: Image and Video Processing

# Image and Video Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This document provides technical details on the image and video processing systems in the Qwen2.5-VL repository. It explains the implementation of functions for fetching, resizing, and sampling visual content to prepare it for inference. The logic is primarily housed within the `qwen-vl-utils` package, which acts as a preprocessing bridge between raw media and model-ready tensors.

## 1. Overview

The image and video processing capabilities are implemented in `qwen-vl-utils`, specifically within `vision_process.py`. These utilities handle:

- **Multi-format Loading**: Support for local file paths, HTTP(S) URLs, Base64 strings, and PIL Image objects [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-117]().
- **Dynamic Token Budgeting**: Scaling images and videos to fit within model token constraints (`IMAGE_MAX_TOKEN_NUM`, `VIDEO_MAX_TOKEN_NUM`) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:27-29]().
- **Smart Resizing**: Maintaining aspect ratios while ensuring dimensions are compatible with the model's patch size and spatial merging [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]().
- **Video Backend Abstraction**: Automated selection between `decord`, `torchcodec`, and `torchvision` based on environment availability [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:370-390]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:1-38](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-117]()

## 2. Processing Constants and Token Budgeting

The system defines constants that govern the visual-to-token transformation. Visual tokens are derived from patches, typically scaled by a `SPATIAL_MERGE_SIZE` of 2 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

| Constant | Value | Purpose |
|----------|-------|---------|
| `SPATIAL_MERGE_SIZE` | 2 | Scaling factor for spatial token reduction |
| `IMAGE_MIN_TOKEN_NUM` | 4 | Minimum visual tokens for an image |
| `IMAGE_MAX_TOKEN_NUM` | 16384 | Maximum visual tokens for an image |
| `VIDEO_MIN_TOKEN_NUM` | 128 | Minimum visual tokens for a video |
| `VIDEO_MAX_TOKEN_NUM` | 768 | Maximum visual tokens for a video |
| `FRAME_FACTOR` | 2 | Ensures frame counts are divisible by 2 for temporal RoPE |
| `FPS` | 2.0 | Default sampling rate for videos |
| `MODEL_SEQ_LEN` | 128000 | Default sequence length for token budgeting |

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-37]()

## 3. Implementation Details

### Image and Video Processing Pipeline

The following diagram associates high-level processing steps with specific functions in `vision_process.py`.

```mermaid
flowchart TD
    subgraph "Input Handling"
        A["Raw Input (URL/Path/B64)"] --> B["fetch_image()"]
        A --> C["fetch_video()"]
    end
    
    subgraph "Preprocessing Logic"
        B --> D["smart_resize()"]
        C --> E["smart_nframes()"]
        E --> F["get_video_reader_backend()"]
        F --> G["_read_video_decord() / _read_video_torchcodec()"]
    end
    
    subgraph "Token Preparation"
        D --> H["PIL.Image / Tensors"]
        G --> H
        H --> I["process_vision_info()"]
    end
    
    I --> J["Model Inference"]
```
Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-186](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:370-390](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:450-493]()

## 4. Image Processing

### 4.1 Smart Resizing Implementation
The `smart_resize` function calculates target dimensions $(h_{bar}, w_{bar})$ such that the total pixels $h_{bar} \times w_{bar}$ stay within `min_pixels` and `max_pixels` while remaining divisible by a `factor` (usually `patch_size * SPATIAL_MERGE_SIZE`) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-65]().

- **Aspect Ratio Check**: If $max(h, w) / min(h, w) > 200$, a `ValueError` is raised [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:67-70]().
- **Scaling**: If the rounded dimensions exceed `max_pixels`, a scaling factor $\beta = \sqrt{(h \times w) / max\_pixels}$ is applied [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:73-76]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]()

### 4.2 Image Fetching
`fetch_image` handles the extraction of `PIL.Image` objects from the `ele` dictionary. It automatically converts images to RGB, handling RGBA transparency by pasting onto a white background [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:84-90]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## 5. Video Processing

### 5.1 Temporal Budgeting (`smart_nframes`)
The `smart_nframes` function determines how many frames to sample from a video [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-148]().
- If `nframes` is explicitly provided in the input, it rounds to the nearest `FRAME_FACTOR` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:168-169]().
- If `fps` is provided, it calculates `nframes = total_frames / video_fps * fps`, constrained by `min_frames` and `max_frames` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:171-178]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-186]()

### 5.2 Video Backend Selection
The utility selects the most efficient backend available for decoding.

```mermaid
graph TD
    Start["get_video_reader_backend()"] --> Env{"FORCE_QWENVL_VIDEO_READER set?"}
    Env -- "Yes" --> Selected["Return env value"]
    Env -- "No" --> TryTC{"torchcodec available?"}
    TryTC -- "Yes" --> TC["Return 'torchcodec'"]
    TryTC -- "No" --> TryDecord{"decord available?"}
    TryDecord -- "Yes" --> Decord["Return 'decord'"]
    TryDecord -- "No" --> TV["Return 'torchvision'"]
```
Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:370-390]()

### 5.3 Fetching and Sampling
`fetch_video` coordinates the backend selection and frame extraction. For local paths, it calls internal readers like `_read_video_decord` or `_read_video_torchcodec`, which sample frames at calculated indices to match the target `nframes` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:393-418]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:232-287](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:393-447]()

## 6. Integration with `process_vision_info`

The `process_vision_info` function is the top-level API for users. It iterates through chat messages, identifies `image` or `video` types, and invokes the respective fetchers [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:450-485]().

- **Output**: Returns a tuple of `(images, videos)` or `(images, videos, video_kwargs)` if `return_video_kwargs` is enabled [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:487-493]().
- **Concurrency**: Image fetching for videos (when provided as a list of frame paths) can be parallelized using `ThreadPoolExecutor` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:423-431]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:450-493]()

## 7. Package Dependencies

The `qwen-vl-utils` package relies on standard imaging and video libraries.

| Dependency | Purpose |
|------------|---------|
| `pillow` | Core image loading and manipulation [qwen-vl-utils/pyproject.toml:10]() |
| `av` | PyAV for video stream handling [qwen-vl-utils/pyproject.toml:11]() |
| `decord` | Optional high-performance video loader [qwen-vl-utils/pyproject.toml:36-38]() |
| `torchvision` | Fallback video loader and tensor transforms [qwen-vl-utils/pyproject.toml:48]() |

Sources: [qwen-vl-utils/pyproject.toml:8-13](), [qwen-vl-utils/requirements-dev.lock:13-20]()

---

# Page: Vision Information Extraction

# Vision Information Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/.python-version](qwen-vl-utils/.python-version)
- [qwen-vl-utils/README.md](qwen-vl-utils/README.md)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py](qwen-vl-utils/src/qwen_vl_utils/__init__.py)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



## Overview

The vision information extraction module within the `qwen-vl-utils` package serves as the primary interface for converting multimodal conversation data into tensors and image objects compatible with the Qwen2.5-VL and Qwen3-VL models. This process involves identifying vision-related content (images and videos) within message payloads, fetching the raw data from various sources (URLs, local paths, base64), and applying sophisticated resizing and sampling logic to fit model constraints.

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:3-38](), [qwen-vl-utils/README.md:1-12]()

## Vision Information Extraction Process

The extraction workflow bridges the "Natural Language Space" (messages containing URLs or paths) to the "Code Entity Space" (PIL Images and PyTorch Tensors).

### Data Flow Architecture

The diagram below illustrates how `process_vision_info` orchestrates the extraction and transformation of vision data.

**Vision Processing Pipeline**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["messages: list[dict]"]
    end
    
    subgraph "qwen_vl_utils Space"
        B["extract_vision_info(messages)"]
        C["process_vision_info(messages)"]
        D["fetch_image(ele)"]
        E["fetch_video(ele)"]
        F["smart_resize()"]
        G["smart_nframes()"]
    end
    
    subgraph "Tensor / Object Space"
        H["image_inputs: list[Image.Image]"]
        I["video_inputs: list[torch.Tensor]"]
        J["video_kwargs: dict"]
    end
    
    A --> B
    B --> |"vision_infos"| C
    C --> D
    C --> E
    D --> F
    E --> G
    F -.-> H
    G -.-> I
    C --> J
```
Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:450-493](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Key Functions

### extract_vision_info
This utility traverses the conversation structure to find content blocks where `type` is either `image` or `video`. It supports both single conversation lists and batched conversation lists.

*   **Implementation**: It iterates through the `content` list of each message, checking for keys like `image`, `image_url`, or `video`.
*   **Source Logic**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:450-465]()

### process_vision_info
The main entry point for inference scripts. It wraps `extract_vision_info` and dispatches elements to specific fetchers.

*   **Video Metadata**: For Qwen3-VL and Qwen2.5-VL, setting `return_video_kwargs=True` is critical. It extracts temporal information required for grounding tasks.
*   **Signature**: `process_vision_info(conversations, return_video_kwargs=False)`
*   **Implementation**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:468-493]()

### fetch_image
Handles the resolution of image sources. It supports:
1.  **PIL.Image**: Direct object passing.
2.  **URLs**: Fetched via `requests`.
3.  **Local Paths**: Support for `file://` prefix or raw paths.
4.  **Base64**: Data URIs (e.g., `data:image;base64,...`).

**Image Normalization Flow**
```mermaid
flowchart LR
    subgraph "Input Formats"
        URL["URL / Path"]
        B64["Base64"]
        PIL["PIL.Image"]
    end

    subgraph "fetch_image() Logic"
        RGB["to_rgb()"]
        SR["smart_resize()"]
    end

    URL --> RGB
    B64 --> RGB
    PIL --> RGB
    RGB --> SR
    SR --> OUT["Resized PIL Image"]
```
Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:84-90]()

## Tensor Formats and Constraints

### TCHW Format
For video processing, the system outputs tensors in **TCHW** (Time, Channel, Height, Width) format. This is achieved by stacking processed frames.
*   The `fetch_video` function returns a `torch.Tensor` when processing video files.
*   **Implementation**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:393-447]()

### Video Metadata for Qwen3-VL
Qwen3-VL introduces advanced temporal grounding. The `process_vision_info` function can return `video_kwargs` which include `video_sample_fps`. This allows the model to map visual tokens back to specific timestamps in the original video.

**Usage Pattern:**
```python
images, videos, video_kwargs = process_vision_info(messages, return_video_kwargs=True)
inputs = processor(text=text, images=images, videos=videos, **video_kwargs)
```
Sources: [qwen-vl-utils/README.md:89-90](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:489-493]()

### Resizing Constraints
All vision inputs are subjected to `smart_resize` to ensure they are compatible with the model's patch-based architecture.
*   **Factor**: Dimensions must be divisible by `patch_factor` (calculated as `image_patch_size * SPATIAL_MERGE_SIZE`).
*   **Token Budget**: Images are constrained between `IMAGE_MIN_TOKEN_NUM` (4) and `IMAGE_MAX_TOKEN_NUM` (16384).
*   **Implementation**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-27]()

## Integration with AutoProcessor

The extracted information is fed directly into the HuggingFace `AutoProcessor`. The processor handles the final conversion into the `pixel_values` and `image_grid_thw` / `video_grid_thw` tensors used by the model backbone.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `process_vision_info` | Extracts raw media objects from chat history | [vision_process.py:468]() |
| `AutoProcessor` | Converts objects to model-specific tensors | [README.md:90]() |
| `image_grid_thw` | Metadata describing the 3D structure of visual tokens | [README.md:91]() |

Sources: [qwen-vl-utils/README.md:86-94](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:468-493]()

---

# Page: Package Dependencies

# Package Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/requirements.lock](qwen-vl-utils/requirements.lock)

</details>



This page details the dependencies required by the `qwen-vl-utils` package, which serves as the preprocessing bridge for the Qwen2.5-VL and Qwen3-VL models. It covers the core requirements, optional features for video processing, and the rye-based environment management approach.

## Core Dependencies Overview

The `qwen-vl-utils` package is designed to be lightweight, relying on a small set of core libraries for media fetching and basic image/video manipulation.

```mermaid
flowchart TD
    subgraph "qwen-vl-utils Package"
        VisionUtils["qwen_vl_utils"]
    end

    subgraph "Core Dependencies"
        Requests["requests (2.28.1)"]
        Pillow["pillow (10.2.0)"]
        AV["av (12.3.0)"]
        Packaging["packaging (24.1)"]
    end

    subgraph "Optional Feature: decord"
        Decord["decord (0.6.0)"]
        Numpy["numpy (1.24.4)"]
    end

    VisionUtils --> Requests
    VisionUtils --> Pillow
    VisionUtils --> AV
    VisionUtils --> Packaging
    VisionUtils -.->|"feature: decord"| Decord
    Decord --> Numpy
```

Sources: [qwen-vl-utils/requirements.lock:13-32](), [qwen-vl-utils/requirements-dev.lock:1-85]()

## Core Dependencies Detail

The following table lists the mandatory dependencies required for the basic operation of the utility package.

| Dependency | Version | Purpose in Codebase |
|------------|---------|---------------------|
| `requests` | 2.28.1  | Used for fetching remote image/video assets via URL. |
| `pillow`   | 10.2.0  | Primary library for image decoding and `smart_resize` logic. |
| `av`       | 12.3.0  | Default backend for video frame extraction and metadata parsing. |
| `packaging`| 24.1    | Used for internal version checks and compatibility management. |

Sources: [qwen-vl-utils/requirements.lock:13-32]()

### Functional Mapping to Code Entities

The diagram below bridges the natural language requirements to the specific functions within `qwen-vl-utils` that utilize these dependencies.

```mermaid
flowchart LR
    subgraph "External Libraries"
        LIB_AV["PyAV (av)"]
        LIB_PIL["Pillow (PIL)"]
        LIB_REQ["Requests"]
    end

    subgraph "qwen_vl_utils Entities"
        FUNC_FV["fetch_video()"]
        FUNC_FI["fetch_image()"]
        FUNC_SR["smart_resize()"]
        FUNC_PV["process_vision_info()"]
    end

    LIB_AV --> FUNC_FV
    LIB_REQ --> FUNC_FI
    LIB_REQ --> FUNC_FV
    LIB_PIL --> FUNC_FI
    LIB_PIL --> FUNC_SR
    FUNC_SR -.-> FUNC_PV
```

Sources: [qwen-vl-utils/requirements.lock:13-32]()

## Optional Video Backends (decord)

While `av` is the default, `qwen-vl-utils` supports `decord` as an optional backend for high-performance video decoding. This is particularly relevant for large-scale video inference where `decord`'s GPU-accelerated potential or efficient CPU indexing is required.

| Feature | Dependency | Version | Notes |
|---------|------------|---------|-------|
| `decord`| `decord`   | 0.6.0   | Requires `numpy` as a sub-dependency. |

When the `decord` feature is enabled, the environment includes:
*   `decord==0.6.0` [qwen-vl-utils/requirements.lock:19]()
*   `numpy==1.24.4` [qwen-vl-utils/requirements.lock:23]()

Sources: [qwen-vl-utils/requirements.lock:1-11](), [qwen-vl-utils/requirements-dev.lock:6]()

## Development and Inference Environment

For full model inference (local execution), additional heavy dependencies are managed in the development lockfile. These are not required if using the utilities solely for API-based preprocessing.

| Dependency | Version | Role |
|------------|---------|------|
| `torch`    | 2.4.0   | Tensor operations and model backend. |
| `torchvision`| 0.19.0 | Image transformations and alternative video backends. |
| `triton`   | 3.0.0   | GPU kernel acceleration (via torch). |

Sources: [qwen-vl-utils/requirements-dev.lock:76-80]()

### Environment Management with Rye

The project utilizes `rye` for reproducible environment management. The dependencies are locked using specific flags to ensure consistency across different developer machines.

```mermaid
graph TD
    Rye["Rye CLI"] --> Lock["rye lock"]
    Lock --> RL["requirements.lock (Production)"]
    Lock --> RDL["requirements-dev.lock (Development)"]
    
    subgraph "Lock Flags"
        F1["pre: false"]
        F2["features: ['decord']"]
        F3["universal: false"]
    end
    
    F1 & F2 & F3 --> Lock
```

Sources: [qwen-vl-utils/requirements.lock:1-10](), [qwen-vl-utils/requirements-dev.lock:1-10]()

## Sub-dependency Tree

The core dependencies pull in several utility libraries for networking and data handling.

*   **`requests` sub-tree:**
    *   `certifi==2022.12.7` [qwen-vl-utils/requirements.lock:15]()
    *   `charset-normalizer==2.1.1` [qwen-vl-utils/requirements.lock:17]()
    *   `idna==3.4` [qwen-vl-utils/requirements.lock:21]()
    *   `urllib3==1.26.13` [qwen-vl-utils/requirements.lock:31]()
*   **`torch` sub-tree (Dev only):**
    *   `nvidia-cuda-runtime-cu12` [qwen-vl-utils/requirements-dev.lock:47]()
    *   `jinja2` [qwen-vl-utils/requirements-dev.lock:28]()
    *   `networkx` [qwen-vl-utils/requirements-dev.lock:34]()

Sources: [qwen-vl-utils/requirements.lock:13-33](), [qwen-vl-utils/requirements-dev.lock:39-66]()

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This page provides an overview of how to use Qwen2.5-VL and Qwen3-VL, including model setup, inference methods, input handling, and deployment options. It covers the essential information needed to start working with the model for different visual-language tasks.

For information about the model architecture, see [Model Architecture](#2). For deployment details, see [Deployment](#5).

## Basic Setup

To use Qwen2.5-VL and Qwen3-VL, you need to install the required dependencies. The primary requirements include `transformers`, `accelerate`, and the dedicated utility package `qwen-vl-utils`.

```bash
pip install git+https://github.com/huggingface/transformers accelerate
pip install qwen-vl-utils[decord]  # [decord] recommended for faster video loading
```

The core components for using the models are:
1. The model itself (e.g., `Qwen2_5_VLForConditionalGeneration`) [README.md:143-146]()
2. The processor (`AutoProcessor`) [README.md:149-149]()
3. Vision processing utilities (`qwen-vl-utils`) [README.md:140-140]()

Sources: [README.md:133-154](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

## Inference Methods

### Local Inference

Local inference involves loading the model weights onto your hardware (typically NVIDIA GPUs) using the HuggingFace `transformers` library. This method offers the most control over model parameters and data privacy.

The standard pipeline follows these steps:
1. **Message Formatting**: Constructing a list of dictionaries containing text and media (image/video).
2. **Vision Processing**: Using `process_vision_info` to convert media into tensors.
3. **Template Application**: Using `processor.apply_chat_template` to format the prompt.
4. **Generation**: Calling `model.generate` with the prepared inputs.

For detailed code examples and configuration for images and video, see [Local Inference](#4.1).

Sources: [README.md:162-197](), [README.md:254-336]()

### API-based Inference

For users who prefer not to manage local hardware, Qwen models are available via cloud APIs.
*   **DashScope**: Alibaba Cloud's platform providing `qwen-vl-max`, `qwen-vl-plus`, and specific versioned models. [README.md:594-627]()
*   **OpenAI-Compatible Endpoints**: Local servers (like vLLM) or other providers that implement the OpenAI Chat Completions schema. [README.md:729-760]()

For details on API configuration and sampling parameters, see [API-based Inference](#4.2).

### Inference Pipeline Diagram

This diagram illustrates the flow from raw input to generated response, mapping the logical steps to the specific code entities used in the repository.

```mermaid
flowchart TD
    subgraph "Input Preparation"
        A["User Input (Images/Text)"] --> B["messages: list[dict]"]
        B --> C["processor.apply_chat_template()"]
        B --> D["qwen_vl_utils.process_vision_info()"]
    end
    
    subgraph "Tensor Processing"
        C --> E["AutoProcessor"]
        D --> E
        E --> F["inputs: dict[torch.Tensor]"]
        F --> G["inputs.to(model.device)"]
    end
    
    subgraph "Execution"
        G --> H["Qwen2_5_VLForConditionalGeneration.generate()"]
        H --> I["generated_ids: torch.Tensor"]
        I --> J["processor.batch_decode()"]
    end
    
    J --> K["Final Text Response"]
```

Sources: [README.md:162-197](), [README.md:377-401]()

## Input Handling

### Image and Video Formats

The models support a wide variety of input types via the `qwen-vl-utils` bridge:
*   **Images**: Local file paths (`file://`), web URLs (`http://`), and Base64 strings. [README.md:410-443]()
*   **Videos**: Local video files, URLs, or pre-extracted lists of image frames. [README.md:254-300]()

### Resolution and Token Control

One of the key features of the Qwen-VL series is the ability to control the visual token budget. Users can specify:
*   `min_pixels` and `max_pixels`: Defines the range for resizing images to balance detail vs. memory. [README.md:447-494]()
*   `fps` and `total_pixels`: Controls temporal and spatial sampling for video inputs. [README.md:302-336]()

### Input Processing Flow

```mermaid
flowchart LR
    subgraph "Media Sources"
        A["Local File Path"]
        B["URL (HTTP/HTTPS)"]
        C["Base64 Data"]
    end
    
    subgraph "qwen_vl_utils Logic"
        A --> D["fetch_image() / fetch_video()"]
        B --> D
        C --> D
        D --> E["smart_resize()"]
        D --> F["smart_nframes()"]
    end
    
    subgraph "Model Constraints"
        G["max_pixels"] -.-> E
        H["total_pixels"] -.-> F
    end
    
    E --> I["Visual Tensors (TCHW)"]
    F --> I
    I --> J["Model Vision Tower"]
```

Sources: [README.md:315-325](), [README.md:465-480]()

## Memory Requirements

The following table outlines the approximate VRAM required to load the models at different precisions. Note that actual usage during inference (especially with high-resolution images or long videos) will be higher.

| Precision | Qwen2.5-VL-3B | Qwen2.5-VL-7B | Qwen2.5-VL-72B |
|-----------|---------------|---------------|----------------|
| FP32      | 11.5 GB       | 26.34 GB      | 266.21 GB      |
| BF16      | 5.75 GB       | 13.17 GB      | 133.11 GB      |
| INT8      | 2.87 GB       | 6.59 GB       | 66.5 GB        |
| INT4      | 1.44 GB       | 3.29 GB       | 33.28 GB       |

Sources: [README.md:199-211]()

## Usage Patterns Summary

```mermaid
graph TD
    subgraph "Initialization Patterns"
        A["Standard Loading"] --> |"torch_dtype='auto'"| F
        B["Flash Attention 2"] --> |"attn_implementation='flash_attention_2'"| F
        C["Quantized Loading"] --> |"AWQ / GPTQ"| F
    end
    
    F["Model Instance"] --> H["Inference Pipeline"]
    
    subgraph "Interface Options"
        L["Local Python Script"] --> H
        M["vLLM Serving"] --> H
        N["Gradio Web Demo"] --> H
    end
    
    H --> O["Multimodal Output"]
```

Sources: [README.md:143-154](), [README.md:554-566](), [README.md:688-700]()

For more specialized usage such as fine-tuning or performance optimization, refer to the [Advanced Topics](#7) section.

---

# Page: Local Inference

# Local Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page explains how to perform inference using Qwen2.5-VL and Qwen3-VL models locally. It covers setting up the environment, basic inference examples for images and video, and optimization techniques like Flash Attention 2 and resolution control.

## Setup Requirements

Before performing local inference, you need to install the required packages. The Qwen series requires the latest Hugging Face Transformers library and the `qwen-vl-utils` package for handling visual inputs.

```bash
pip install git+https://github.com/huggingface/transformers accelerate
pip install qwen-vl-utils[decord]  # [decord] is optional but recommended for video
```

For video processing, the following backends are supported via `qwen-vl-utils`:
- **decord**: Fast but may have stability issues in certain environments.
- **torchcodec**: High-performance backend (requires FFmpeg).
- **torchvision**: Default fallback option.

Sources: [README.md:106-115](), [qwen-vl-utils/pyproject.toml:8-13]()

## Basic Inference Flow

The local inference process involves preparing a conversation structure, processing visual information into tensors, and generating a response using the language model backbone.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        MSG["List[Dict] (Messages)"]
        TMPL["apply_chat_template()"]
    end

    subgraph "Code Entity Space: Processing"
        PVI["process_vision_info()"]
        PROC["AutoProcessor"]
        IMG_T["image_inputs (TCHW)"]
        VID_T["video_inputs (TCHW)"]
    end

    subgraph "Code Entity Space: Model"
        MODEL["Qwen2_5_VLForConditionalGeneration"]
        GEN["model.generate()"]
        OUT["batch_decode()"]
    end

    MSG --> TMPL
    MSG --> PVI
    PVI --> IMG_T
    PVI --> VID_T
    TMPL --> PROC
    IMG_T --> PROC
    VID_T --> PROC
    PROC --> GEN
    MODEL --> GEN
    GEN --> OUT

    style MSG fill:#f9f9f9
    style MODEL fill:#f9f9f9
```
Sources: [README.md:132-197](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Loading the Model and Processor

Load the model using `AutoModelForImageTextToText` (or the specific class) and the corresponding `AutoProcessor`.

```python
from transformers import Qwen2_5_VLForConditionalGeneration, AutoProcessor
import torch

# Load the model with Flash Attention 2 for efficiency
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-VL-7B-Instruct",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto",
)

# Load the processor
processor = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-7B-Instruct")
```

Sources: [README.md:140-151](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

## Image Inference

Local file paths, URLs, and PIL images are supported. The `process_vision_info` utility handles the conversion from the message format to raw image/video data.

```python
from qwen_vl_utils import process_vision_info

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg",
            },
            {"type": "text", "text": "Describe this image."},
        ],
    }
]

# 1. Apply chat template
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

# 2. Process vision information
image_inputs, video_inputs = process_vision_info(messages)

# 3. Prepare model inputs
inputs = processor(
    text=[text],
    images=image_inputs,
    videos=video_inputs,
    padding=True,
    return_tensors="pt",
).to(model.device)

# 4. Generate
generated_ids = model.generate(**inputs, max_new_tokens=128)
output_text = processor.batch_decode(generated_ids, skip_special_tokens=True)
```

Sources: [README.md:162-197](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-121]()

## Video Inference

Qwen2.5-VL and Qwen3-VL support native video processing. You can pass a video file path or a list of image frames.

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "file:///path/to/video.mp4",
                "max_pixels": 360 * 420,
                "fps": 1.0,
            },
            {"type": "text", "text": "What is happening in this video?"},
        ],
    }
]

# Extract video metadata if needed (required for Qwen3-VL temporal grounding)
image_inputs, video_inputs, video_kwargs = process_vision_info(messages, return_video_kwargs=True)

inputs = processor(
    text=[text],
    images=image_inputs,
    videos=video_inputs,
    padding=True,
    return_tensors="pt",
    **video_kwargs,
).to(model.device)
```

Sources: [README.md:258-348](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

## Vision Processing Logic

The `qwen-vl-utils` package performs several key operations to prepare media for the model:

1.  **Smart Resize**: Rescales images so dimensions are divisible by the patch factor (typically 28) while staying within `min_pixels` and `max_pixels`.
2.  **Smart nFrames**: Calculates the optimal number of frames to extract from a video based on `fps` or a target `nframes` budget.
3.  **TCHW Format**: Converts media into a 4D tensor (Temporal, Channel, Height, Width).

### Vision Preprocessing Diagram

```mermaid
graph TD
    subgraph "smart_resize (vision_process.py)"
        IN_DIM["Input Height/Width"] --> FACTOR["Apply factor (28)"]
        FACTOR --> PX_LIMIT["Check min/max pixels"]
        PX_LIMIT --> OUT_DIM["Resized Dimensions"]
    end

    subgraph "smart_nframes (vision_process.py)"
        V_FPS["Video FPS"] --> TARGET_FPS["Target FPS (default 2.0)"]
        TARGET_FPS --> FRAME_LIMIT["Check min/max frames"]
        FRAME_LIMIT --> OUT_N["Final nframes"]
    end

    OUT_DIM --> TENSOR["TCHW Tensor Output"]
    OUT_N --> TENSOR
```
Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

## Performance Optimization

### Resolution Control
You can control the visual token budget by setting `min_pixels` and `max_pixels` in the message or global processor config. This directly impacts VRAM usage and inference speed.

```python
# In the processor
processor = AutoProcessor.from_pretrained("Qwen/Qwen2.5-VL-7B-Instruct", min_pixels=256*28*28, max_pixels=1280*28*28)

# Or per image in the message
{"type": "image", "image": "...", "max_pixels": 50176}
```

### Memory Requirements (Approximate)

| Model Size | Precision | Min VRAM (Inference) |
| :--- | :--- | :--- |
| 3B | BF16 | ~6 GB |
| 7B | BF16 | ~14 GB |
| 72B | BF16 | ~134 GB |

Sources: [README.md:203-211](), [README.md:447-494]()

## Long Context Handling
For long videos or documents, the model uses **Interleaved-MRoPE** and **YaRN** to extend context. While the default is 32K, it can be extended to 1M tokens by modifying the `config.json` with appropriate YaRN factors.

Sources: [README.md:50-55](), [README.md:569-591]()

---

# Page: API-based Inference

# API-based Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This document explains how to use Qwen2.5-VL and Qwen3-VL models through API-based inference methods, as opposed to running inference locally. For local execution details, see [Local Inference](#4.1).

API-based inference is recommended when:
- Accessing large-scale models (e.g., Qwen2.5-VL-72B or Qwen3-VL-235B) without high-end local GPUs.
- Integrating multimodal capabilities into production applications via standardized protocols.
- Utilizing specialized editions like the **Thinking** models for complex reasoning [README.md:21-22]().
- Offloading vision preprocessing and tokenization to a managed or dedicated service.

## API Architecture and Options

The repository supports two primary API pathways: Alibaba Cloud's **DashScope** (managed) and **vLLM** (self-hosted OpenAI-compatible).

### System Data Flow

The following diagram illustrates the lifecycle of an API request, bridging the high-level API call to the underlying codebase entities.

**Diagram: API Request Data Flow**
```mermaid
graph TD
    subgraph "Client Space"
        User["User Application"] -->|"POST /v1/chat/completions"| Req["OpenAI/DashScope Request"]
    end

    subgraph "Server Space (vLLM / DashScope)"
        Req --> Route["API Route Handler"]
        Route --> Processor["AutoProcessor"]
        
        subgraph "Vision Utility Layer"
            Processor --> PVI["process_vision_info()"]
            PVI --> EV["extract_vision_info()"]
            EV --> Fetch["fetch_image() / fetch_video()"]
        end

        subgraph "Model Execution"
            Fetch --> InputTensors["TCHW Tensors"]
            InputTensors --> Model["Qwen2_5_VLForConditionalGeneration"]
            Model --> Gen["generate()"]
        end
    end

    Gen --> Response["JSON Response"]
    Response --> User
```
Sources: [README.md:716-827](), [cookbooks/ocr.ipynb:168-193](), [cookbooks/spatial_understanding.ipynb:185-218]()

## DashScope API Service

DashScope provides managed access to the most powerful models, including the Qwen3-VL-235B-A22B-Instruct [README.md:66]().

### Configuration and Basic Usage

Users interact with DashScope using the `OpenAI` SDK or the `dashscope` library. The endpoint is compatible with the OpenAI format [cookbooks/spatial_understanding.ipynb:188-191]().

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
)

# Example for Qwen3-VL-235B
response = client.chat.completions.create(
    model="qwen3-vl-235b-a22b-instruct",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}},
                {"type": "text", "text": "Identify the objects in this image."}
            ]
        }
    ]
)
```
Sources: [cookbooks/spatial_understanding.ipynb:185-218](), [README.md:600-623]()

## Self-hosted API with vLLM

vLLM allows hosting Qwen2.5-VL/Qwen3-VL models locally while exposing an OpenAI-compatible interface. This is ideal for private deployments of 3B, 7B, or 32B models.

### Deployment Command
To serve a model with support for multiple multimodal inputs:
```bash
vllm serve Qwen/Qwen2.5-VL-7B-Instruct \
  --port 8000 \
  --host 0.0.0.0 \
  --limit-mm-per-prompt image=5,video=5
```
Sources: [README.md:706-710]()

## Input Handling: Images and Videos

### Base64 Image Encoding
For local files, images must be converted to Base64 strings before being sent to the API [cookbooks/spatial_understanding.ipynb:180-182]().

```python
import base64

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

base64_image = encode_image("local_image.jpg")
# Format: f"data:image/jpeg;base64,{base64_image}"
```
Sources: [cookbooks/spatial_understanding.ipynb:180-182](), [cookbooks/ocr.ipynb:343-350]()

### Video API Requests
Videos are handled via the `video_url` type. The system automatically processes frames based on the provided URL [README.md:800-826]().

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video_url",
                "video_url": {"url": "https://example.com/video.mp4"},
            },
            {"type": "text", "text": "Summarize this video."},
        ],
    }
]
```
Sources: [README.md:800-826]()

## Sampling and Vision Parameters

API calls allow fine-grained control over how the vision encoder processes inputs and how the LLM generates text.

### Vision Configuration Parameters
These parameters control the token budget for visual inputs, impacting both accuracy and latency.

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `min_pixels` | Minimum resolution for resizing. | [README.md:448]() |
| `max_pixels` | Maximum resolution for resizing. | [README.md:449]() |
| `total_pixels` | Total pixel budget across all frames (useful for long videos). | [README.md:350-352]() |

### Sampling Configuration
Standard LLM sampling parameters are supported via the API:

```python
completion = client.chat.completions.create(
    model="qwen3-vl-8b-instruct",
    messages=messages,
    temperature=0.7,
    top_p=0.9,
    max_tokens=1024
)
```
Sources: [cookbooks/ocr.ipynb:168-193](), [README.md:730-760]()

## Specialized Task Examples

### OCR and JSON Extraction
The models can output structured data like bounding boxes (`bbox_2d`) or points (`point_2d`). The API response often requires parsing to remove Markdown fencing [cookbooks/ocr.ipynb:157-165]().

**Diagram: Output Parsing Logic**
```mermaid
graph LR
    API["API Response"] --> RawText["Raw String"]
    RawText --> Parse["parse_json()"]
    Parse --> CleanJSON["Cleaned JSON"]
    CleanJSON --> Bbox["bbox_2d: [x1, y1, x2, y2]"]
    CleanJSON --> Point["point_2d: [x, y]"]
```
Sources: [cookbooks/ocr.ipynb:124-152](), [cookbooks/spatial_understanding.ipynb:91-116]()

### Mobile Agent and Tool Calling
Qwen3-VL supports agentic capabilities via API, where the model generates `<tool_call>` tags for actions like `click` or `type` on a coordinate grid [cookbooks/mobile_agent.ipynb:75-80]().

```json
{
  "name": "mobile_use",
  "arguments": {"action": "click", "coordinate": [447, 81]}
}
```
Sources: [cookbooks/mobile_agent.ipynb:75-80]()

## Summary of API Endpoints

| Service | Model Identifier Example | Features |
| :--- | :--- | :--- |
| **DashScope** | `qwen3-vl-235b-a22b-instruct` | Managed, high-scale, 235B support. |
| **DashScope** | `qwen3-vl-32b-thinking` | Enhanced reasoning for complex STEM tasks. |
| **vLLM** | `Qwen/Qwen2.5-VL-7B-Instruct` | Self-hosted, privacy-focused, custom sampling. |

Sources: [README.md:63-70](), [README.md:594-627]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page provides a high-level overview of deployment options for the Qwen2.5-VL and Qwen3-VL models. It covers containerized deployment, high-performance serving with vLLM, and interactive web interfaces. For implementation details, please refer to the specific child pages linked in each section.

## 1. Deployment Options Overview

The Qwen-VL ecosystem supports multiple deployment paths depending on the hardware environment and throughput requirements.

```mermaid
flowchart TB
    subgraph "Natural Language Space (User Input)"
        Input["User Request (Image/Video/Text)"]
    end

    subgraph "Code Entity Space (Deployment Layer)"
        Docker["Docker Container<br/>(Dockerfile-qwen3vl-cu128)"]
        vLLM["vLLM Serve Engine<br/>(vllm.LLM)"]
        WebDemo["Gradio Interface<br/>(web_demo_mm.py)"]
    end

    subgraph "Code Entity Space (Backend Logic)"
        HF["HuggingFace Transformers<br/>(AutoModelForImageTextToText)"]
        VLLM_BE["vLLM Backend<br/>(SamplingParams)"]
        Utils["Vision Processing<br/>(qwen_vl_utils.process_vision_info)"]
    end

    Input --> Docker
    Docker --> WebDemo
    WebDemo --> HF
    WebDemo --> VLLM_BE
    vLLM --> VLLM_BE
    HF --> Utils
    VLLM_BE --> Utils
```
Sources: [web_demo_mm.py:15-21](), [docker/Dockerfile-qwen3vl-cu128:1-14](), [README.md:697-704]()

## 2. Docker Deployment

Docker deployment provides a pre-configured environment with all necessary CUDA and Python dependencies, ensuring consistency across different host machines.

*   **Official Images**: The project provides images based on `vllm/vllm-openai` to support both Qwen2.5-VL and Qwen3-VL [docker/Dockerfile-qwen3vl-cu128:1-2]().
*   **Automated Scripts**: The `docker_web_demo.sh` script automates the process of pulling images, mounting model checkpoints, and exposing ports [docker/docker_web_demo.sh:5-8]().
*   **Checkpoint Mounting**: Models are typically mounted into the container at `/data/shared/Qwen/checkpoint` to avoid large image sizes [docker/docker_web_demo.sh:58-60]().

For detailed instructions, see [Docker Deployment](#5.1).

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14](), [docker/docker_web_demo.sh:1-64]()

## 3. Web Demo

The Gradio-based web demo (`web_demo_mm.py`) serves as an interactive playground for testing model capabilities, including multi-image and video reasoning.

*   **Dual Backends**: Supports both HuggingFace (`hf`) and `vllm` backends via the `--backend` CLI argument [web_demo_mm.py:48-52]().
*   **Resource Management**: Includes automatic garbage collection and GPU cache clearing logic to maintain stability during long sessions [web_demo_mm.py:150-155]().
*   **Multimodal Support**: Handles file type detection for images and videos, automatically routing them to the appropriate processing pipeline [web_demo_mm.py:145-147]().

For configuration options and setup steps, see [Web Demo](#5.2).

Sources: [web_demo_mm.py:24-63](), [web_demo_mm.py:150-155](), [requirements_web_demo.txt:1-12]()

## 4. vLLM Serving

For production environments requiring high throughput and low latency, `vLLM` is the recommended serving engine.

```mermaid
flowchart LR
    subgraph "Client"
        C["API Request"]
    end

    subgraph "vLLM Serving Logic"
        S["vllm serve"]
        TP["Tensor Parallelism<br/>(tensor_parallel_size)"]
        MM["Multi-modal Controller<br/>(limit_mm_per_prompt)"]
    end

    subgraph "Qwen-VL Processing"
        P["AutoProcessor"]
        U["qwen_vl_utils"]
    end

    C --> S
    S --> TP
    S --> MM
    MM --> P
    P --> U
```
Sources: [README.md:709-711](), [web_demo_mm.py:72-84]()

*   **Scalability**: Supports tensor parallelism (`--tensor-parallel-size`) to distribute large models like Qwen3-VL-235B across multiple GPUs [web_demo_mm.py:57-60]().
*   **Optimization**: Leverages FP8 quantization and specialized multi-modal encoder modes for improved inference speed [README.md:65-66]().
*   **API Compatibility**: Provides an OpenAI-compatible interface, allowing easy integration with existing LLM clients [README.md:730-735]().

For advanced flags and performance tuning, see [vLLM Deployment](#5.3).

Sources: [README.md:709-761](), [web_demo_mm.py:66-88]()

## 5. Performance and Hardware Considerations

Deployment strategy is heavily influenced by the model size and available hardware.

| Model Size | Precision | Typical VRAM Requirement | Recommended Backend |
| :--- | :--- | :--- | :--- |
| 2B / 3B | BF16 / INT4 | 2GB - 6GB | HF / vLLM |
| 7B / 8B | BF16 | 14GB - 16GB | vLLM |
| 32B / 72B | BF16 / FP8 | 70GB - 140GB | vLLM (Multi-GPU) |
| 235B (MoE) | FP8 | 200GB+ | vLLM (Multi-Node/GPU) |

Sources: [README.md:200-210](), [web_demo_mm.py:30-31]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page provides comprehensive information about deploying Qwen2.5-VL and Qwen3-VL using Docker containers. Docker simplifies the deployment process by providing pre-built environments with all necessary dependencies, including specialized vision processing utilities and inference engines.

## Overview of Docker Deployment Options

The repository offers official Docker configurations designed for high-performance multimodal inference. These images support interactive usage, Gradio-based web demos, and vLLM-backed API services.

### Natural Language to Code Entity Space: Deployment Flow
The following diagram maps deployment concepts to the specific scripts and files used in the Docker environment.

```mermaid
flowchart TD
    subgraph "User Requirements"
        A["Run Web UI"] 
        B["Serve OpenAI API"]
        C["Custom Development"]
    end

    subgraph "Code Entities (Scripts & Configs)"
        D["docker/docker_web_demo.sh"]
        E["docker/Dockerfile-qwen3vl-cu128"]
        F["web_demo_mm.py"]
        G["vllm serve"]
    end

    subgraph "System Execution"
        H["[Docker Container]"]
    end

    A --> D
    D -- "executes" --> F
    B -- "ENTRYPOINT/CMD" --> G
    C -- "interactive" --> H
    E -- "builds" --> H
    F -- "uses" --> H
```
Sources: [docker/docker_web_demo.sh:1-64](), [docker/Dockerfile-qwen3vl-cu128:1-14]()

## Available Docker Images

The latest deployment environment is centered around the Qwen3-VL configuration, which utilizes CUDA 12.8 and vLLM for optimized throughput.

| Image Name / Tag | CUDA Version | Base Image | Key Libraries |
|-----------|--------------|---------|----------------|
| `qwenllm/qwenvl:qwen3vl-cu128` | 12.8 | `vllm/vllm-openai:v0.11.0` | `transformers`, `qwen-vl-utils`, `torchcodec`, `gradio` |

Sources: [docker/Dockerfile-qwen3vl-cu128:1-11](), [docker/docker_web_demo.sh:5]()

## Docker Image Architecture

The official Docker images integrate the model's multi-modal processing stack with high-performance inference backends.

```mermaid
flowchart TB
    subgraph "External Resources"
        Checkpoint["Model Checkpoint (Host Path)"]
    end

    subgraph "qwen3vl-cu128 Container"
        subgraph "Python Runtime"
            Processor["AutoProcessor"]
            Model["AutoModelForImageTextToText"]
            VLLM["vLLM sync engine (LLM class)"]
        end

        subgraph "Vision Stack"
            Utils["qwen-vl-utils (process_vision_info)"]
            Codec["torchcodec (Video decoding)"]
        end

        subgraph "Application Layer"
            Demo["web_demo_mm.py"]
            Gradio["Gradio Server"]
        end
    end

    Checkpoint -- "bind mount" --> Processor
    Checkpoint -- "bind mount" --> Model
    Utils -- "prepares tensors" --> VLLM
    Codec -- "decodes frames" --> Utils
    Demo -- "calls" --> Gradio
    Demo -- "manages" --> Processor
```
Sources: [docker/Dockerfile-qwen3vl-cu128:1-14](), [web_demo_mm.py:66-105](), [web_demo_mm.py:178-186]()

The Docker image `Dockerfile-qwen3vl-cu128` includes:
- **Base Engine**: `vllm/vllm-openai:v0.11.0` for optimized LLM serving [docker/Dockerfile-qwen3vl-cu128:2]().
- **Vision Utilities**: `qwen-vl-utils==0.0.14` for handling multimodal inputs [docker/Dockerfile-qwen3vl-cu128:7]().
- **Video Decoding**: `torchcodec==0.7` for efficient video frame extraction [docker/Dockerfile-qwen3vl-cu128:8]().
- **Interface**: `gradio==5.49.1` and `web_demo_mm.py` [docker/Dockerfile-qwen3vl-cu128:9-14]().

## Running the Web Demo

The `docker_web_demo.sh` script automates the deployment of the multimodal web interface.

### Deployment Script Workflow
The script performs validation and environment setup before launching the container:
1. **Checkpoint Validation**: Checks for `config.json` in the provided path [docker/docker_web_demo.sh:46-49]().
2. **Image Acquisition**: Pulls the specified image from DockerHub [docker/docker_web_demo.sh:51-54]().
3. **Resource Mapping**: 
    - Maps host port to container port 80 [docker/docker_web_demo.sh:57]().
    - Mounts the local model checkpoint to `/data/shared/Qwen/checkpoint` using a bind mount [docker/docker_web_demo.sh:58]().
4. **Execution**: Launches `web_demo_mm.py` inside the container [docker/docker_web_demo.sh:60]().

### Usage Command
```bash
bash docker/docker_web_demo.sh -c /path/to/Qwen3-VL-Instruct --port 8901
```

| Parameter | Description |
|-----------|-------------|
| `-i, --image-name` | Target Docker image (Default: `qwenllm/qwenvl:qwen3vl-cu128`) |
| `-c, --checkpoint` | **Required.** Path to the local model checkpoint directory |
| `-n, --container-name` | Name for the Docker container (Default: `qwen3vl`) |
| `--port` | Host port to expose the Gradio interface |

Sources: [docker/docker_web_demo.sh:5-34](), [docker/docker_web_demo.sh:56-60]()

## Internal Container Execution

When the container starts, it executes `web_demo_mm.py`. This script handles backend selection and memory management.

### Backend Selection Logic
The demo supports two backends, configurable via CLI arguments passed through the Docker run command:
- **vLLM Backend**: Default. Uses the `LLM` class for high-throughput inference [web_demo_mm.py:77-84](). It automatically detects GPU count for `tensor_parallel_size` [web_demo_mm.py:72-74]().
- **HuggingFace (HF) Backend**: Uses `AutoModelForImageTextToText`. Supports `flash_attention_2` if specified [web_demo_mm.py:96-102]().

### Memory Management
To ensure stability during long sessions, the demo includes a garbage collection utility `_gc()` that calls `gc.collect()` and `torch.cuda.empty_cache()` [web_demo_mm.py:150-155]().

Sources: [web_demo_mm.py:66-105](), [web_demo_mm.py:150-155]()

## System Requirements for Docker

To run the provided Docker images, the host system must meet these specifications:

1. **GPU Drivers**: NVIDIA drivers supporting CUDA 12.8 (or compatible with the specific image tag).
2. **Container Toolkit**: `nvidia-container-toolkit` must be installed to enable the `--gpus all` flag [docker/docker_web_demo.sh:56]().
3. **Memory**: 
    - vLLM backend defaults to `gpu_memory_utilization=0.70` [web_demo_mm.py:55-56]().
    - Shared memory (`--ipc=host`) is recommended for multi-GPU tensor parallelism.

Sources: [web_demo_mm.py:53-56](), [docker/docker_web_demo.sh:56]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



The Qwen2.5-VL Web Demo provides an interactive browser-based interface for interacting with Qwen2.5-VL and Qwen3-VL models. It supports multimodal inputs including text, images, and videos, offering a choice between HuggingFace (HF) and vLLM backends for inference.

## Overview of Web Demo

The primary implementation is `web_demo_mm.py`, a Gradio-based application that handles multimodal message transformation, vision information extraction, and streaming response generation.

### Backend Selection
The demo supports two execution backends selectable via CLI:
*   **vLLM (Default)**: Optimized for high-throughput and memory efficiency using the `vllm.LLM` engine [web_demo_mm.py:51-52](), [web_demo_mm.py:77-84]().
*   **HuggingFace (HF)**: Standard implementation using `transformers.AutoModelForImageTextToText` [web_demo_mm.py:97-102]().

### Data Flow and Code Entities

The following diagram bridges the high-level user interaction with the internal code functions and classes.

**Diagram: UI to Model Pipeline**
```mermaid
flowchart TD
    subgraph "Frontend (Gradio)"
        A["gr.ChatInterface"] -- "Submit Message" --> B["predict()"]
    end

    subgraph "Backend Logic (web_demo_mm.py)"
        B --> C["_transform_messages()"]
        C --> D{"Backend Check"}
        
        D -- "vllm" --> E["_prepare_inputs_for_vllm()"]
        D -- "hf" --> F["call_local_model()"]
        
        E --> G["process_vision_info()"]
        F --> H["TextIteratorStreamer"]
    end

    subgraph "Inference Engines"
        G --> I["vllm.LLM.generate()"]
        H --> J["transformers.AutoModel.generate()"]
    end

    I -- "Yield Token" --> K["_parse_text()"]
    J -- "Yield Token" --> K
    K -- "Render HTML" --> A
```
Sources: [web_demo_mm.py:108-137](), [web_demo_mm.py:157-175](), [web_demo_mm.py:178-186](), [web_demo_mm.py:228-261]()

## Setup and Requirements

### Dependencies
The demo requires specific versions of Gradio and the `transformers` library. The `qwen-vl-utils` package is required for the vLLM backend to process vision metadata.

| Category | Package | Source |
| :--- | :--- | :--- |
| Core UI | `gradio==5.49.1` | [requirements_web_demo.txt:2]() |
| Model Utils | `qwen-vl-utils` | [web_demo_mm.py:17]() |
| Transformers | `transformers (dev branch)` | [requirements_web_demo.txt:5]() |
| Streaming | `transformers-stream-generator` | [requirements_web_demo.txt:4]() |

### Memory Management
To prevent GPU Out-of-Memory (OOM) errors, the script includes a `_gc()` utility that calls `gc.collect()` and `torch.cuda.empty_cache()` [web_demo_mm.py:150-155](). For vLLM, the `--gpu-memory-utilization` flag (default 0.70) controls the fraction of GPU memory allocated for the KV cache [web_demo_mm.py:53-56]().

## CLI Arguments and Configuration

The demo is configured via `ArgumentParser` in `_get_args()` [web_demo_mm.py:24-63]().

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `-c`, `--checkpoint-path` | `str` | `Qwen/Qwen3-VL-235B-A22B-Instruct` | Path to model weights [web_demo_mm.py:27-31]() |
| `--backend` | `str` | `vllm` | Choice of `hf` or `vllm` [web_demo_mm.py:48-52]() |
| `--flash-attn2` | `bool` | `False` | Enable Flash Attention 2 for HF backend [web_demo_mm.py:34-37]() |
| `--tensor-parallel-size`| `int` | `None` | TP degree for vLLM; defaults to GPU count [web_demo_mm.py:57-60]() |
| `--cpu-only` | `bool` | `False` | Force HF model onto CPU [web_demo_mm.py:32]() |

Sources: [web_demo_mm.py:24-63]()

## Implementation Details

### Multimodal Input Handling
The function `_transform_messages()` reformats Gradio's chat history into a standardized dictionary format compatible with `AutoProcessor` and `vLLM` [web_demo_mm.py:157-175](). It specifically identifies:
*   **Images**: Mapped to `{'type': 'image', 'image': ...}` [web_demo_mm.py:163]()
*   **Videos**: Detected via extension check in `_is_video_file()` and mapped to `{'type': 'video', 'video': ...}` [web_demo_mm.py:145-147](), [web_demo_mm.py:167]()

### Vision Processing for vLLM
When using the vLLM backend, the demo utilizes `qwen_vl_utils.process_vision_info` to handle visual token budgeting and metadata [web_demo_mm.py:181-186](). It retrieves:
1.  `image_inputs`: Preprocessed image tensors.
2.  `video_inputs`: Preprocessed video frames.
3.  `video_kwargs`: Metadata including temporal grounding info for Qwen3-VL models [web_demo_mm.py:184-185]().

### Response Formatting
The `_parse_text()` function converts model-generated Markdown and special tokens into browser-safe HTML [web_demo_mm.py:108-137](). It performs:
*   **Code Block Escaping**: Replaces Markdown triple backticks with `<pre><code class="language-...">` [web_demo_mm.py:117]().
*   **Character Sanitization**: Escapes special characters like `<`, `>`, and `$` within code segments to prevent rendering issues [web_demo_mm.py:124-134]().
*   **Grounding Cleanup**: `_remove_image_special()` strips `<ref>` and `<box>` tags from the final output for cleaner display [web_demo_mm.py:140-142]().

## Docker Deployment

A helper script `docker/docker_web_demo.sh` is provided to automate containerized deployment [docker/docker_web_demo.sh:1-64]().

**Diagram: Docker Deployment Flow**
```mermaid
graph LR
    subgraph "Host System"
        A["docker_web_demo.sh"] -- "Pulls" --> B["Image: qwenllm/qwenvl"]
        C["Local Checkpoint"] -- "Bind Mount" --> D["/data/shared/Qwen/checkpoint"]
    end

    subgraph "Container (qwen3vl)"
        B --> E["web_demo_mm.py"]
        D --> E
        E -- "Port Map" --> F["Port 8901 (Host)"]
    end
```

The script performs the following:
1.  **Validation**: Checks for `config.json` in the checkpoint path [docker/docker_web_demo.sh:46-49]().
2.  **Mounting**: Uses `--mount type=bind` to map local weights to the container's internal `/data/shared/Qwen/checkpoint` [docker/docker_web_demo.sh:58]().
3.  **Execution**: Launches `web_demo_mm.py` inside the container with `--server-name 0.0.0.0` [docker/docker_web_demo.sh:60]().

Sources: [docker/docker_web_demo.sh:5-8](), [docker/docker_web_demo.sh:56-60]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page explains how to deploy Qwen2.5-VL and Qwen3-VL using vLLM, a high-performance inference engine. vLLM enables efficient serving of multimodal models with support for both image and video inputs, utilizing advanced features like Tensor Parallelism and specialized multimodal encoder modes.

For Docker-based deployments, refer to [Docker Deployment](5.1).

## vLLM Deployment Architecture

The following diagram illustrates the data flow from client requests through the vLLM serving infrastructure to the model backbone.

```mermaid
graph TD
    subgraph "Service Layer"
        A["vllm.entrypoints.openai.api_server"] -->|serves| B["OpenAI-compatible API"]
        C["Local Python Script"] -->|instantiates| D["vllm.LLM"]
    end
    
    subgraph "Processing Layer"
        B -->|calls| E["qwen_vl_utils.process_vision_info"]
        D -->|calls| E
        E -->|extracts| F["image_inputs (TCHW)"]
        E -->|extracts| G["video_inputs (TCHW)"]
        E -->|calculates| H["video_kwargs (fps/metadata)"]
    end
    
    subgraph "Engine Layer"
        F --> I["vLLM Multi-Modal Engine"]
        G --> I
        H --> I
        I -->|distributes| J["Tensor Parallel Workers"]
    end
    
    subgraph "Model Space"
        J --> K["Qwen2_5_VLForConditionalGeneration"]
        K --> L["Vision Encoder (ViT)"]
        K --> M["LLM Backbone"]
    end
```
Sources: [web_demo_mm.py:77-84](), [web_demo_mm.py:181-186](), [README.md:887-900]()

## Prerequisites

Ensure the following environment is prepared for high-performance serving:

```bash
# Install specific transformers version for Qwen2.5/3-VL support
pip install git+https://github.com/huggingface/transformers.git@7aa888b7fa477d13153ffbfe107dfbd6c696014a
pip install accelerate
pip install qwen-vl-utils==0.0.14
pip install vllm>=0.7.2
```
Sources: [requirements_web_demo.txt:1-8](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

## Starting an OpenAI-compatible API Service

vLLM provides an entry point that mimics the OpenAI API, allowing integration with existing toolchains.

### Serving Flags and Parameters

Run the following command to start the service:

```bash
vllm serve Qwen/Qwen3-VL-32B-Instruct \
    --port 8000 \
    --host 0.0.0.0 \
    --dtype bfloat16 \
    --limit-mm-per-prompt image=5,video=5 \
    --tensor-parallel-size 4 \
    --mm-encoder-tp-mode WARP
```

| Flag | Description |
| :--- | :--- |
| `--tensor-parallel-size` | Number of GPUs to shard the model across. [web_demo_mm.py:72-74]() |
| `--mm-encoder-tp-mode` | Controls how the vision encoder is sharded. `WARP` is often used for better efficiency in multimodal tasks. |
| `--limit-mm-per-prompt` | Constrains the number of multimodal items to prevent OOM. [README.md:706-711]() |
| `--gpu-memory-utilization` | Fraction of GPU memory to reserve (default 0.9, recommended 0.7-0.8 for VL). [web_demo_mm.py:53-56]() |

Sources: [README.md:706-711](), [web_demo_mm.py:53-60]()

## Interacting with the API Service

### Processing Local Images (Base64)
The API supports standard OpenAI `image_url` formats, including Base64 strings.

```python
import base64
from openai import OpenAI

client = OpenAI(api_key="EMPTY", base_url="http://localhost:8000/v1")

# Encode local image
with open("image.png", "rb") as f:
    base64_str = base64.b64encode(f.read()).decode("utf-8")

response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-32B-Instruct",
    messages=[{
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_str}"}},
            {"type": "text", "text": "Describe this image."}
        ]
    }]
)
```
Sources: [README.md:764-798]()

### Processing Videos
For video, vLLM requires frames to be extracted and passed via the `video_url` type or via `mm_processor_kwargs` for metadata like FPS.

```python
# Use qwen_vl_utils to extract frames and metadata
from qwen_vl_utils import process_vision_info

messages = [{
    "role": "user",
    "content": [{"type": "video", "video": "path/to/video.mp4"}]
}]

image_inputs, video_inputs, video_kwargs = process_vision_info(
    messages, return_video_kwargs=True, return_video_metadata=True
)

# Call API with extra_body for metadata
response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-32B-Instruct",
    messages=vllm_formatted_messages,
    extra_body={"mm_processor_kwargs": video_kwargs}
)
```
Sources: [web_demo_mm.py:181-193](), [README.md:800-885]()

## Local Inference with vLLM Class

For internal applications, use the `LLM` class directly to avoid HTTP overhead.

```python
from vllm import LLM, SamplingParams
from transformers import AutoProcessor

# Initialize Engine
llm = LLM(
    model="Qwen/Qwen3-VL-8B-Instruct",
    tensor_parallel_size=1,
    limit_mm_per_prompt={"image": 10, "video": 10}
)

# Prepare Inputs
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-8B-Instruct")
prompt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

# Generate
outputs = llm.generate({
    "prompt": prompt,
    "multi_modal_data": {"image": image_inputs, "video": video_inputs},
    "mm_processor_kwargs": video_kwargs,
}, sampling_params=SamplingParams(temperature=0.7))
```
Sources: [web_demo_mm.py:77-84](), [README.md:887-973]()

## Advanced Configuration

### Tensor Parallelism (TP)
For large models like `Qwen3-VL-235B-A22B`, Tensor Parallelism is mandatory. The `web_demo_mm.py` script automatically detects available GPUs if `tensor_parallel_size` is not specified.

```python
# Auto-detection logic in web_demo_mm.py
tensor_parallel_size = args.tensor_parallel_size
if tensor_parallel_size is None:
    tensor_parallel_size = torch.cuda.device_count()
```
Sources: [web_demo_mm.py:72-74]()

### FP8 Quantization
Qwen3-VL models are available in FP8 versions for reduced memory footprint and faster inference on H100/A100 GPUs.
- Use the FP8 checkpoint from the [HuggingFace collection](https://huggingface.co/collections/Qwen/qwen3-vl-68d2a7c1b8a8afce4ebd2dbe).
- Ensure vLLM is started with `--dtype float16` or `bfloat16` as the weights will be cast appropriately during loading.

Sources: [README.md:65](), [README.md:69]()

### Alternative Engine: SGLang
SGLang is another supported high-performance engine for Qwen-VL models. It provides similar OpenAI-compatible APIs and is often used for complex prompting workflows.

```bash
python -m sglang.launch_server --model-path Qwen/Qwen3-VL-7B-Instruct --port 30000
```
Sources: [README.md:985-989]()

## Troubleshooting

| Issue | Root Cause | Solution |
| :--- | :--- | :--- |
| `VLLM_WORKER_MULTIPROC_METHOD` | Multiprocessing conflicts in Gradio/vLLM | Set `os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'` before initializing `LLM`. [web_demo_mm.py:71]() |
| `ImportError: vLLM not available` | Missing package | Install via `pip install vllm`. [web_demo_mm.py:15-21]() |
| `KeyError: 'qwen2_5_vl'` | Outdated Transformers | Install the specific commit hash `7aa888b7...`. [requirements_web_demo.txt:5]() |

Sources: [web_demo_mm.py:71](), [web_demo_mm.py:15-21](), [requirements_web_demo.txt:5]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/agent_function_call/mobile_en_example.png](cookbooks/assets/agent_function_call/mobile_en_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/computer_use.ipynb](cookbooks/computer_use.ipynb)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [cookbooks/video_understanding.ipynb](cookbooks/video_understanding.ipynb)

</details>



This section provides an overview of the example applications included in the `cookbooks` directory. These notebooks demonstrate the practical capabilities of the Qwen2.5-VL and Qwen3-VL models across various multimodal domains, providing technical implementations for both local and API-based workflows.

## Overview of Example Cookbooks

The `cookbooks` directory contains a collection of Jupyter notebooks that serve as technical templates for developers. They demonstrate how to handle different media types, construct prompts for specific tasks, and parse structured model outputs.

```mermaid
flowchart TD
    subgraph "Cookbooks (Codebase Entities)"
        A["omni_recognition.ipynb"]
        B["document_parsing.ipynb"]
        C["spatial_understanding.ipynb"]
        D["ocr.ipynb"]
        E["video_understanding.ipynb"]
        F["mobile_agent.ipynb"]
        G["computer_use.ipynb"]
    end
    
    subgraph "Capability Areas"
        U["Universal Recognition"]
        V["Document Understanding"]
        W["Spatial Reasoning"]
        X["Temporal Logic"]
        Y["GUI Grounding"]
        Z["Tool Calling"]
    end
    
    A --> U
    B --> V
    B --> W
    C --> W
    D --> V
    E --> X
    F --> Y
    F --> Z
    G --> Y
    G --> Z
```

Sources: [cookbooks/universal_recognition.ipynb:8-15](), [cookbooks/document_parsing.ipynb:8-15](), [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/ocr.ipynb:10-12](), [cookbooks/video_understanding.ipynb:8-10](), [cookbooks/mobile_agent.ipynb:1-5](), [cookbooks/computer_use.ipynb:8-10]()

## Capability Areas

### Universal Recognition
The universal recognition capability covers fine-grained identification across diverse domains such as food, bird species, celebrities, and anime characters. It demonstrates the model's extensive world knowledge and ability to perform zero-shot classification via natural language queries. For details, see [Universal Recognition](#6.1).

Sources: [cookbooks/universal_recognition.ipynb:8-15]()

### Document Parsing
This area focuses on converting document images into structured formats. It introduces specific Qwenvl formats:
- **Qwenvl HTML**: Includes `data-bbox` attributes for precise component reconstruction [cookbooks/document_parsing.ipynb:10-12]().
- **Qwenvl Markdown**: Handles tables via LaTeX and images via coordinate-based placeholders [cookbooks/document_parsing.ipynb:13-15]().
For details, see [Document Parsing](#6.2).

### Spatial Understanding
Spatial understanding enables the model to perceive object layouts and affordances. It uses a normalized coordinate system (typically 0-1000) for tasks like 2D/3D grounding and autonomous driving reasoning. For details, see [Spatial Understanding](#6.3).

Sources: [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/spatial_understanding.ipynb:138-146]()

### OCR
The OCR cookbook showcases text extraction and recognition, particularly using the `bbox_2d` output format. It includes visualization utilities like `plot_text_bounding_boxes` [cookbooks/ocr.ipynb:106-154]() and parsing logic to strip Markdown fencing from JSON responses [cookbooks/ocr.ipynb:157-165](). For details, see [OCR](#6.4).

### Agent Capabilities
Agentic workflows demonstrate the model's ability to act as a controller for digital interfaces.
- **Mobile Agent**: Uses `mobile_use` tool schemas to interact with mobile OS [cookbooks/mobile_agent.ipynb:1-5]().
- **Computer Use**: Implements `ComputerUse` classes [cookbooks/computer_use.ipynb:157-159]() to interpret desktop screenshots and generate XML-based `<tool_call>` actions [cookbooks/computer_use.ipynb:162-168]().
For details, see [Agent Capabilities](#6.5).

### Video Understanding and Multimodal Coding
Video understanding covers temporal reasoning and timestamp-grounded queries using frame sampling and metadata extraction [cookbooks/video_understanding.ipynb:105-134](). Multimodal coding examples (e.g., `mmcode.ipynb`) demonstrate converting visual sketches or charts directly into executable code. For details, see [Video Understanding and Multimodal Coding](#6.6).

## Common Implementation Patterns

The cookbooks bridge high-level user queries to the underlying `transformers` and `qwen-vl-utils` libraries.

```mermaid
sequenceDiagram
    participant User
    participant Notebook as Cookbook Notebook
    participant Utils as qwen_vl_utils
    participant Model as Qwen-VL Model

    User->>Notebook: Provide Image/Video + Query
    Notebook->>Utils: process_vision_info()
    Utils-->>Notebook: Return TCHW Tensors
    Notebook->>Model: model.generate(**inputs)
    Model-->>Notebook: Return Tokens (e.g. bbox_2d, point_2d)
    Notebook->>Notebook: Visualization (e.g. draw_point)
    Notebook-->>User: Annotated Image + Text
```

### Key Visualization Utilities
Most cookbooks implement variations of drawing functions to map model-predicted coordinates back to image pixels:
- `draw_point`: Used in agent tasks to mark click locations [cookbooks/computer_use.ipynb:45-75]().
- `rescale_coordinates`: Maps the model's 1000x1000 grid to absolute display dimensions [cookbooks/mobile_agent.ipynb:35-37]().
- `plot_text_bounding_boxes`: Renders OCR results with labels [cookbooks/ocr.ipynb:106-154]().

Sources: [cookbooks/computer_use.ipynb:45-75](), [cookbooks/mobile_agent.ipynb:35-37](), [cookbooks/ocr.ipynb:106-154]()

---

# Page: Universal Recognition

# Universal Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/omni_recognition/sample-anime-result.jpg](cookbooks/assets/omni_recognition/sample-anime-result.jpg)
- [cookbooks/assets/omni_recognition/sample-anime.jpeg](cookbooks/assets/omni_recognition/sample-anime.jpeg)
- [cookbooks/omni_recognition.ipynb](cookbooks/omni_recognition.ipynb)

</details>



Universal Recognition refers to the ability of the Qwen-VL series (specifically demonstrated via `omni_recognition.ipynb`) to identify and describe a vast array of visual entities. This includes celebrities, anime characters, food, landmarks, animals, and plants, bridging everyday recognition with professional domain knowledge [cookbooks/omni_recognition.ipynb:8-12]().

## Architecture and Data Flow

The recognition pipeline leverages the multimodal capabilities of the model to interpret user queries against visual inputs. The implementation supports both local inference using HuggingFace `transformers` and API-based inference via DashScope or OpenAI-compatible endpoints [cookbooks/omni_recognition.ipynb:61-68]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level recognition requests are translated into specific code entities and data structures within the inference pipeline.

**Recognition Inference Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Query: 'Identify this anime character'"]
        B["Input Image: sample-anime.jpeg"]
    end

    subgraph "Code Entity Space (omni_recognition.ipynb)"
        C["messages list"]
        D["dash_call() / client.chat.completions.create()"]
        E["model: 'qwen3-vl-235b-a22b-instruct'"]
        F["min_pixels / max_pixels"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    F --> D
```
Sources: [cookbooks/omni_recognition.ipynb:93-114](), [cookbooks/omni_recognition.ipynb:123-159]()

## Implementation Patterns

### API Inference (DashScope & OpenAI)
The codebase provides two primary patterns for API-based recognition. The `dash_call` function handles raw HTTP requests to the DashScope endpoint, including retry logic and error handling [cookbooks/omni_recognition.ipynb:70-91](). The `inference_with_openai_api` function uses the standard OpenAI SDK to interact with the model, supporting Base64 encoding for local files [cookbooks/omni_recognition.ipynb:123-159]().

**API Recognition Flow**
```mermaid
graph LR
    subgraph "Input Handling"
        URL["Image URL/Path"] --> B64["base64.b64encode"]
    end

    subgraph "Request Construction"
        B64 --> MSG["messages structure"]
        PROMPT["User Prompt"] --> MSG
        MSG --> COMP["client.chat.completions.create"]
    end

    subgraph "Model Processing"
        COMP --> MODEL["qwen3-vl-235b-a22b-instruct"]
    end

    subgraph "Response"
        MODEL --> OUT["completion.choices[0].message.content"]
    end
```
Sources: [cookbooks/omni_recognition.ipynb:135-159]()

### Local Inference
While the notebook focuses on API patterns, it references the standard local loading pattern using `Qwen2_5_VLForConditionalGeneration` and `AutoProcessor`. This allows for local execution on hardware supporting `flash_attention_2` and `bfloat16` [cookbooks/omni_recognition.ipynb:20-22]().

## Recognition Categories

The "Omni Recognition" capability is demonstrated across several specialized domains:

| Category | Sample Asset | Implementation Logic |
| :--- | :--- | :--- |
| **Anime** | `sample-anime.jpeg` | Recognizes specific characters and art styles [cookbooks/assets/omni_recognition/sample-anime.jpeg:1-2](). |
| **Celebrity** | N/A | Identifies public figures and provides contextual background [cookbooks/omni_recognition.ipynb:10-12](). |
| **Food** | N/A | Identifies dishes and can describe ingredients or origins [cookbooks/omni_recognition.ipynb:10-12](). |
| **Biological** | N/A | Identifies bird species, animals, and plants [cookbooks/omni_recognition.ipynb:10-12](). |

## Key Functions and Parameters

- **`dash_call(**kwargs)`**: A wrapper for the DashScope API that manages authentication headers and `requests.post` execution with a 10-time retry limit [cookbooks/omni_recognition.ipynb:70-91]().
- **`inference_with_openai_api`**: A higher-level utility that takes `img_url` and `prompt`. It automatically handles the conversion of local file paths or web URLs into Base64 strings for the `image_url` payload [cookbooks/omni_recognition.ipynb:123-134]().
- **Visual Constraints**: The API calls allow specifying `min_pixels` and `max_pixels` (defaulting to a range of $64 \times 32^2$ to $9800 \times 32^2$) to control the visual token budget during recognition [cookbooks/omni_recognition.ipynb:123-150]().

Sources: [cookbooks/omni_recognition.ipynb:61-160]()

---

# Page: Document Parsing

# Document Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/german_document_ocr.ipynb](cookbooks/german_document_ocr.ipynb)
- [cookbooks/long_document_understanding.ipynb](cookbooks/long_document_understanding.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)

</details>



Document parsing in Qwen2.5-VL and Qwen3-VL refers to the model's advanced capability to understand, extract, and reconstruct information from various document types. This page details the specialized output formats (HTML/Markdown), layout preservation via bounding boxes, and utilities for handling long-form documents.

## Specialized Output Formats

Qwen-VL models introduce unique formats designed for precise document reconstruction and manipulation. These formats allow the model to output not just text, but the structural and spatial relationships of document elements.

| Format | Description | Key Features |
| :--- | :--- | :--- |
| **Qwenvl HTML** | A structured HTML representation of the document. | Includes `data-bbox` attributes for every component (text, tables, images). |
| **Qwenvl Markdown** | A standard Markdown output optimized for LLM consumption. | Tables are rendered in LaTeX with coordinates; images use coordinate-based placeholders. |

Sources: [cookbooks/document_parsing.ipynb:10-15]()

### Qwenvl HTML Implementation
The HTML output utilizes a `data-bbox` attribute to store normalized coordinates `[x1, y1, x2, y2]` in a 1000x1000 grid. This enables precise mapping of extracted text back to the original image pixels.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Prompt: 'Parse as HTML'"]
    end
    
    subgraph "Code Entity Space"
        B["Qwen3VLForConditionalGeneration"]
        C["clean_and_format_html()"]
        D["data-bbox Attribute"]
    end

    A --> B
    B --> D
    D --> C
    C --> E["Structured HTML Document"]
```
Sources: [cookbooks/document_parsing.ipynb:10-13](), [cookbooks/long_document_understanding.ipynb:72-77]()

## Long Document Understanding

Qwen3-VL supports processing documents with hundreds of pages by treating them as a sequence of images. The `pdf2image` library is typically used to convert PDF pages into a format the vision encoder can process.

### Multi-page Processing Pipeline
1. **Conversion**: PDF pages are converted to images using `convert_from_path` with a specific DPI (e.g., 144). [cookbooks/long_document_understanding.ipynb:166-166]()
2. **Resizing**: Images are resized to ensure the maximum side does not exceed a threshold (e.g., 1500 pixels) to manage memory. [cookbooks/long_document_understanding.ipynb:173-177]()
3. **Inference**: The `AutoProcessor` applies chat templates to the sequence of images. [cookbooks/long_document_understanding.ipynb:78-78]()

```mermaid
sequenceDiagram
    participant P as pdf2image
    participant Proc as AutoProcessor
    participant M as Qwen3VL Model
    
    P->>P: convert_from_path(pdf_path, dpi=144)
    P->>Proc: List of PIL Images
    Proc->>Proc: apply_chat_template(messages)
    Proc->>M: Tensors (input_ids, pixel_values)
    M->>M: generate(max_new_tokens=4096)
    M->>Proc: generated_ids
    Proc->>User: Parsed Text/HTML/Markdown
```
Sources: [cookbooks/long_document_understanding.ipynb:67-78](), [cookbooks/long_document_understanding.ipynb:165-185]()

## Multilingual and Domain-Specific OCR

The models excel at documents with specific linguistic or formatting requirements, such as German business documents which require handling of Umlauts (ä, ö, ü) and specific date/currency formats.

### German Document OCR Capabilities
- **Invoices (Rechnungen)**: Extraction of `Rechnungsnummer`, `IBAN`, and tax details. [cookbooks/german_document_ocr.ipynb:181-190]()
- **Structured JSON**: Prompts are engineered to force the model to return valid JSON blocks, which are then parsed using regex and `json.loads`. [cookbooks/german_document_ocr.ipynb:115-128]()

Sources: [cookbooks/german_document_ocr.ipynb:9-21](), [cookbooks/german_document_ocr.ipynb:199-216]()

## Utility Functions

Several utility functions facilitate the parsing and visualization of document elements:

### Coordinate Mapping
Coordinates in document parsing are normalized to a range of [0, 999] or [0, 1000]. To map these back to original image dimensions, the following logic is applied:
- `abs_x = int(normalized_x / 999 * width)`
- `abs_y = int(normalized_y / 999 * height)`

Sources: [cookbooks/ocr.ipynb:133-136](), [cookbooks/mobile_agent.ipynb:35-37]()

### JSON and HTML Cleanup
When the model generates structured output within Markdown blocks, utilities are used to strip the fencing:
- `parse_json()`: Extracts content between ` ```json ` and ` ``` ` tags. [cookbooks/ocr.ipynb:157-165]()
- `extract_json()`: A similar utility used in the German OCR cookbook that handles potential `JSONDecodeError`. [cookbooks/german_document_ocr.ipynb:115-128]()

## Technical Performance

Qwen2.5-VL and Qwen3-VL models are benchmarked extensively on document tasks:

| Benchmark | Task | Metric (72B) |
| :--- | :--- | :--- |
| **DocVQA** | Document VQA | 96.4% |
| **InfoVQA** | Info Extraction | 87.3% |
| **OCRBenchV2** | General OCR | 63.7% |

Sources: [README.md:66-69]()

---

# Page: Spatial Understanding

# Spatial Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/2d_grounding.ipynb](cookbooks/2d_grounding.ipynb)
- [cookbooks/assets/agent_function_call/mobile_zh_example.png](cookbooks/assets/agent_function_call/mobile_zh_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)

</details>



## Overview

Spatial Understanding in Qwen2.5-VL and Qwen3-VL enables the model to perceive and interpret the spatial layout of objects, identify specific points, and understand physical affordances. These capabilities allow the model to act as an embodied agent, reasoning about interactions in the physical world and autonomous driving environments.

Sources: [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/2d_grounding.ipynb:8-10]()

## Coordinate Systems

The models utilize normalized coordinate systems to ensure consistency across different image resolutions and aspect ratios.

| Model Version | Coordinate System Type | Range | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **Qwen2.5-VL** | Absolute / Scaled | 0-999 | Requires `resized_w` and `resized_h` for mapping. |
| **Qwen3-VL** | Relative / Normalized | 0-1000 | Default system; no manual resizing calculation needed. |

In agentic scenarios, such as mobile device interaction, coordinates are mapped from the 1000x1000 grid back to absolute pixel values for execution.
Sources: [cookbooks/2d_grounding.ipynb:12-14](), [cookbooks/mobile_agent.ipynb:35-37]()

## Core Capabilities

### 1. 2D Grounding and Object Detection
The model identifies objects and provides bounding box coordinates in a structured JSON format. Qwen3-VL specifically features improved multi-target grounding.
Sources: [cookbooks/2d_grounding.ipynb:10-14]()

### 2. Point Localization and Affordance Reasoning
Beyond bounding boxes, the model can identify specific interaction points (e.g., the handle of a mug or a button on a UI). This is critical for "affordance" reasoning—understanding what actions are possible at specific locations.
Sources: [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/spatial_understanding.ipynb:103-111]()

### 3. Autonomous Driving Scenarios
The model can process driving scenes to identify traffic participants (vehicles, pedestrians) and infrastructure, outputting coordinates to assist in spatial reasoning for navigation.
Sources: [cookbooks/spatial_understanding.ipynb:554-558]()

## Implementation Architecture

The spatial understanding pipeline bridges natural language queries with structured geometric data.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserQuery["'Find the traffic light'"]
        SystemPrompt["'You are a helpful assistant.'"]
    end

    subgraph "Code Entity Space"
        Proc["AutoProcessor.apply_chat_template"]
        Model["Qwen2_5_VLForConditionalGeneration"]
        OutputParser["decode_json_points()"]
    end

    subgraph "Geometric Space"
        PointData["point_2d: [x, y]"]
        BBoxData["bbox_2d: [x1, y1, x2, y2]"]
    end

    UserQuery --> Proc
    SystemPrompt --> Proc
    Proc --> Model
    Model -->|"Raw Text Response"| OutputParser
    OutputParser --> PointData
    OutputParser --> BBoxData
```
Sources: [cookbooks/spatial_understanding.ipynb:91-116](), [cookbooks/ocr.ipynb:168-188]()

## Data Formats

### Bounding Box (JSON)
Used for object detection and OCR. The `bbox_2d` format follows `[x1, y1, x2, y2]` where coordinates are normalized.
Sources: [cookbooks/ocr.ipynb:132-136](), [cookbooks/2d_grounding.ipynb:188-192]()

### Point Data (JSON)
Used for specific interaction points or affordances.
```json
[
  {"point_2d": [447, 81], "label": "search bar"}
]
```
Sources: [cookbooks/spatial_understanding.ipynb:103-110](), [cookbooks/mobile_agent.ipynb:75-77]()

## Visualization and Coordinate Mapping

To render model outputs onto images, utility functions map normalized coordinates back to image dimensions.

### Key Functions
*   `rescale_coordinates(point, width, height)`: Maps a 0-999 coordinate to absolute pixels [cookbooks/mobile_agent.ipynb:35-37]().
*   `plot_points(im, text)`: Parses JSON point data and draws ellipses using `ImageDraw.Draw.ellipse` [cookbooks/spatial_understanding.ipynb:119-146]().
*   `plot_text_bounding_boxes(image_path, bounding_boxes)`: Specifically for OCR, draws rectangles and overlays recognized text [cookbooks/ocr.ipynb:106-154]().

### Coordinate Rescaling Logic
```mermaid
sequenceDiagram
    participant M as Model Output
    participant P as Parser (decode_json_points)
    participant V as Visualizer (plot_points)
    participant I as Image (PIL)

    M->>P: String: '{"point_2d": [500, 500]}'
    P->>V: List: [500, 500]
    V->>I: Get Image Size (W, H)
    V->>V: abs_x = (500 / 1000) * W
    V->>V: abs_y = (500 / 1000) * H
    V->>I: Draw at (abs_x, abs_y)
```
Sources: [cookbooks/spatial_understanding.ipynb:138-143](), [cookbooks/ocr.ipynb:132-136]()

## Agent Capabilities

Spatial understanding is the foundation for the `mobile_use` and `computer_use` tools. The model generates a `Thought` and an `Action`, then provides a `tool_call` with precise coordinates.

**Example Tool Call:**
```json
<tool_call>
{"name": "mobile_use", "arguments": {"action": "click", "coordinate": [447, 81]}}
</tool_call>
```
Sources: [cookbooks/mobile_agent.ipynb:75-77](), [cookbooks/mobile_agent.ipynb:35-37]()

## Sources:
* [cookbooks/spatial_understanding.ipynb:8-146]()
* [cookbooks/2d_grounding.ipynb:8-192]()
* [cookbooks/mobile_agent.ipynb:35-77]()
* [cookbooks/ocr.ipynb:106-188]()

---

# Page: OCR

# OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/ocr/ocr_example2.jpg](cookbooks/assets/ocr/ocr_example2.jpg)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)

</details>



This document covers the Optical Character Recognition (OCR) capabilities of Qwen2.5-VL and Qwen3-VL, explaining how to use the model for extracting text from images and documents. Qwen-VL models integrate OCR directly into their vision-language architecture, allowing for contextual understanding and multi-format output.

## 1. Overview of OCR Capabilities

Qwen-VL models feature advanced OCR capabilities that allow them to accurately capture and interpret text content even in complex scenarios [cookbooks/ocr.ipynb:10-12](). The models support:

*   **Multilingual OCR**: Recognition of various languages including Japanese, Chinese, and English [cookbooks/ocr.ipynb:89-92]().
*   **Spatial Grounding**: Outputting text alongside `bbox_2d` coordinates for precise localization [cookbooks/ocr.ipynb:106-114]().
*   **Structured Output**: Generating OCR results in formats like JSON, Markdown, or HTML [cookbooks/document_parsing.ipynb:8-15]().

Sources: [cookbooks/ocr.ipynb:10-12](), [cookbooks/ocr.ipynb:89-92](), [cookbooks/document_parsing.ipynb:8-15]()

## 2. OCR Architecture and Data Flow

OCR in Qwen-VL is treated as a multimodal generation task. The `AutoProcessor` handles the transformation of images and text prompts into tensors, which are then processed by the model to generate text tokens that may include spatial tags.

### System to Code Entity Mapping

The following diagram bridges the natural language concept of OCR to the specific code entities responsible for the process.

**OCR Inference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Extract text with bboxes'"]
        InputImage["Raw Image File"]
    end

    subgraph "Code Entity Space (transformers/qwen-vl-utils)"
        Processor["AutoProcessor.apply_chat_template"]
        VisionInfo["process_vision_info"]
        ModelGen["Qwen2_5_VLForConditionalGeneration.generate"]
        Decode["processor.batch_decode"]
    end

    UserPrompt --> Processor
    InputImage --> VisionInfo
    Processor --> ModelGen
    VisionInfo --> ModelGen
    ModelGen --> Decode
    Decode --> FinalOutput["JSON/Text String"]
```
Sources: [cookbooks/ocr.ipynb:168-192](), [cookbooks/ocr.ipynb:423-431]()

## 3. Key Implementation Functions

### 3.1. Spatial Visualization: `plot_text_bounding_boxes`
This utility visualizes the model's OCR output by drawing rectangles and text labels onto the original image. It uses a normalized coordinate system (0-999) which is then scaled to the image's absolute pixel dimensions [cookbooks/ocr.ipynb:106-154]().

**Coordinate Scaling Logic**
```mermaid
flowchart LR
    subgraph "Model Space"
        MCoord["bbox_2d: [x1, y1, x2, y2]<br/>(Range: 0-999)"]
    end

    subgraph "Visualization Logic"
        ScaleX["abs_x = (x / 999) * width"]
        ScaleY["abs_y = (y / 999) * height"]
    end

    subgraph "Image Space"
        Draw["PIL.ImageDraw.rectangle"]
    end

    MCoord --> ScaleX
    MCoord --> ScaleY
    ScaleX --> Draw
    ScaleY --> Draw
```
Sources: [cookbooks/ocr.ipynb:133-147](), [cookbooks/mobile_agent.ipynb:35-37]()

### 3.2. Utility: `parse_json`
Since the model often outputs responses wrapped in Markdown code blocks, the `parse_json` function is used to strip Markdown fencing (e.g., ` ```json ` and ` ``` `) to extract the raw JSON string for parsing [cookbooks/ocr.ipynb:157-165]().

```python
def parse_json(json_output):
    lines = json_output.splitlines()
    for i, line in enumerate(lines):
        if line == "```json":
            json_output = "\n".join(lines[i+1:])
            json_output = json_output.split("```")[0]
            break
    return json_output
```
Sources: [cookbooks/ocr.ipynb:157-165](), [cookbooks/spatial_understanding.ipynb:95-99]()

## 4. OCR Output Formats

Qwen-VL models support several structured formats for OCR:

| Format | Description | Key Features |
| :--- | :--- | :--- |
| **JSON** | Standard object-based output. | Includes `text_content` and `bbox_2d` [cookbooks/ocr.ipynb:129-151](). |
| **Qwenvl HTML** | Positional HTML format. | Adds positional information for each component for reconstruction [cookbooks/document_parsing.ipynb:12-12](). |
| **Qwenvl Markdown** | Enhanced Markdown. | Tables in LaTeX with coordinates; images replaced with placeholders [cookbooks/document_parsing.ipynb:13-13](). |

Sources: [cookbooks/ocr.ipynb:129-151](), [cookbooks/document_parsing.ipynb:12-15]()

## 5. Multilingual Support

The model handles diverse character sets, including CJK (Chinese, Japanese, Korean). For visualization, the system requires specific fonts like `NotoSansCJK-Regular.ttc` to render these characters correctly on the image canvas [cookbooks/ocr.ipynb:91-98]().

*   **Font Installation**: `apt-get install fonts-noto-cjk` [cookbooks/ocr.ipynb:91]().
*   **Implementation**: The `ImageFont.truetype` function is used within `plot_text_bounding_boxes` to load the CJK-compatible font [cookbooks/ocr.ipynb:126-126]().

Sources: [cookbooks/ocr.ipynb:91-98](), [cookbooks/ocr.ipynb:126-126]()

## 6. Usage Example: Bounding Box Extraction

To perform OCR with spatial grounding, the prompt must explicitly request coordinates. The model then returns a list of dictionaries.

```python
# Example of expected JSON output from model
[
  {"text_content": "Qwen2.5-VL", "bbox_2d": [100, 200, 300, 250]},
  {"text_content": "OCR Capabilities", "bbox_2d": [100, 260, 400, 310]}
]
```

The `inference` function handles the conversation template application and token generation [cookbooks/ocr.ipynb:168-192]().

Sources: [cookbooks/ocr.ipynb:129-151](), [cookbooks/ocr.ipynb:180-188]()

---

# Page: Agent Capabilities

# Agent Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/agent_function_call/mobile_en_example.png](cookbooks/assets/agent_function_call/mobile_en_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/computer_use.ipynb](cookbooks/computer_use.ipynb)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [cookbooks/utils/agent_function_call.py](cookbooks/utils/agent_function_call.py)

</details>



Qwen2.5-VL and Qwen3-VL feature advanced agentic capabilities that allow them to interact with digital interfaces. By combining visual grounding with structured function calling, the models can act as autonomous agents for mobile devices and desktop computers.

## Overview

The agentic workflow in Qwen2.5-VL/Qwen3-VL relies on a closed-loop system where the model perceives a screenshot, reasons about the next step, and outputs a tool call. The key components include:

1.  **Tool Schemas**: Defined JSON structures for `mobile_use` and `computer_use`.
2.  **NousFnCallPrompt**: A preprocessing utility from the `qwen_agent` library to format system prompts for function calling [cookbooks/computer_use.ipynb:112-116]().
3.  **Coordinate Mapping**: Translation between the model's internal 1000x1000 normalized grid and the device's absolute pixel resolution [cookbooks/mobile_agent.ipynb:35-37]().
4.  **XML Tool Format**: The specific `<tool_call>` syntax used for model responses [cookbooks/mobile_agent.ipynb:217-219]().

### Natural Language to Code Entity Space

The following diagram illustrates how high-level user instructions are transformed into executable code entities within the agent framework.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Search for Musk on X'"]
        Thought["'I need to click the search bar'"]
    end

    subgraph "Code Entity Space"
        direction TB
        BaseTool["BaseTool (qwen_agent.tools.base)"]
        MobileUse["MobileUse (cookbooks/utils/agent_function_call.py)"]
        ComputerUse["ComputerUse (cookbooks/utils/agent_function_call.py)"]
        
        NousPrompt["NousFnCallPrompt.preprocess_fncall_messages"]
        SmartResize["smart_resize (transformers.models.qwen2_vl.image_processing_qwen2_vl_fast)"]
        
        ToolCallXML["&lt;tool_call&gt; XML Output"]
    end

    UserQuery --> NousPrompt
    NousPrompt --> MobileUse
    MobileUse -- "Inherits" --> BaseTool
    Thought --> ToolCallXML
    ToolCallXML -- "Contains JSON for" --> MobileUse
    SmartResize -- "Prepares Image for" --> MobileUse
```
**Diagram: Mapping Intent to Code Entities**
Sources: [cookbooks/utils/agent_function_call.py:3-7](), [cookbooks/computer_use.ipynb:112-117](), [cookbooks/computer_use.ipynb:162-168]()

---

## Tool Schemas and Implementation

Agent capabilities are implemented as classes inheriting from `BaseTool` in the `qwen_agent` framework [cookbooks/utils/agent_function_call.py:3-7]().

### Mobile Use (`mobile_use`)
The `MobileUse` tool is designed for touchscreen interactions. It supports actions like `click`, `swipe`, `type`, and `system_button` [cookbooks/utils/agent_function_call.py:22-34]().

**Key Parameters:**
*   **action**: The specific interaction (e.g., `long_press`, `open`, `wait`) [cookbooks/utils/agent_function_call.py:35-46]().
*   **coordinate**: An `[x, y]` array representing the target point [cookbooks/utils/agent_function_call.py:48-51]().
*   **button**: Enum for system buttons: `Back`, `Home`, `Menu`, `Enter` [cookbooks/utils/agent_function_call.py:64-73]().

### Computer Use (`computer_use`)
The `ComputerUse` tool emulates mouse and keyboard interactions for desktop GUIs [cookbooks/utils/agent_function_call.py:147-158](). It emphasizes that the model must consult screenshots to determine coordinates before moving the cursor [cookbooks/utils/agent_function_call.py:155-157]().

---

## Data Flow and Preprocessing

The agent pipeline involves specific preprocessing steps to ensure the model understands the available tools and the visual context.

```mermaid
graph LR
    subgraph "Preprocessing"
        IMG["Raw Screenshot"] -- "smart_resize" --> R_IMG["Resized Image"]
        TOOLS["Tool Instances"] -- "NousFnCallPrompt" --> SYS_MSG["System Message with XML Tools"]
    end

    subgraph "Inference"
        SYS_MSG & R_IMG & USER_Q["User Query"] --> MODEL["Qwen2.5-VL / Qwen3-VL"]
        MODEL --> THOUGHT["Thought String"]
        MODEL --> TC["&lt;tool_call&gt;...&lt;/tool_call&gt;"]
    end

    subgraph "Execution"
        TC -- "JSON Parse" --> PARSED["Action & Coordinates"]
        PARSED -- "rescale_coordinates" --> ABS_PIXELS["Absolute Pixel Command"]
    end
```
**Diagram: Agent Data Flow and Execution**
Sources: [cookbooks/computer_use.ipynb:148-154](), [cookbooks/computer_use.ipynb:162-168](), [cookbooks/mobile_agent.ipynb:35-37]()

### Coordinate Mapping
The model operates on a normalized coordinate system (0-999 or 0-1000). To interact with a real device, these must be mapped to absolute pixels:
*   **Normalization**: The model outputs coordinates relative to a 1000x1000 grid.
*   **Rescaling**: The function `rescale_coordinates` calculates the absolute position using the formula: `round(point[0]/999 * width)` [cookbooks/mobile_agent.ipynb:35-37]().

### Tool Call Format
The model generates structured output following the `NousFnCallPrompt` format. A typical response includes a `Thought` followed by an XML-wrapped JSON tool call:

```text
Thought: To search for Musk in X, I need to click on the search bar...
Action: "I tapped on the search bar..."
<tool_call>
{"name": "mobile_use", "arguments": {"action": "click", "coordinate": [447, 81]}}
</tool_call>
```
Sources: [cookbooks/mobile_agent.ipynb:217-219]()

---

## Performance Benchmarks

Qwen2.5-VL has been benchmarked across various agentic environments to measure its grounding and reasoning accuracy.

| Benchmark | Focus | Qwen2.5-VL-72B Score |
| :--- | :--- | :--- |
| **ScreenSpot** | GUI Element Grounding | 87.1 |
| **Android Control** | Mobile Interaction | 67.36 / 93.7 |
| **AndroidWorld** | Complex Task Completion | 35.0 |
| **OSWorld** | Desktop OS Interaction | 8.83 |

Sources: [README.md:80-84]()

## Technical Requirements
To utilize these agent capabilities, the following packages are required:
*   `qwen-agent`: Provides tool base classes and prompt templates [cookbooks/computer_use.ipynb:32]().
*   `qwen-vl-utils`: Handles image/video preprocessing for the vision encoder [cookbooks/computer_use.ipynb:31]().
*   `transformers`: Core model implementation [cookbooks/computer_use.ipynb:30]().

Sources: [cookbooks/computer_use.ipynb:30-33]()

---

# Page: Video Understanding and Multimodal Coding

# Video Understanding and Multimodal Coding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/mmcode.ipynb](cookbooks/mmcode.ipynb)
- [cookbooks/think_with_images.ipynb](cookbooks/think_with_images.ipynb)
- [cookbooks/video_understanding.ipynb](cookbooks/video_understanding.ipynb)

</details>



This section details the advanced application of Qwen2.5-VL and Qwen3-VL in temporal video reasoning and specialized coding tasks. It covers the implementation of timestamp-grounded queries and the transformation of visual inputs (charts and sketches) into executable code.

## Video Understanding and Temporal Reasoning

Qwen2.5-VL and Qwen3-VL extend multimodal understanding into the temporal domain, allowing for complex reasoning over time. Unlike static images, video processing involves managing frame sequences and associated timestamps to support "grounded" queries—where the model identifies not just *what* happened, but *when* it happened.

### Implementation Logic

The video understanding pipeline relies on `qwen_vl_utils` to handle frame sampling and metadata extraction. For Qwen3-VL specifically, the model utilizes temporal grounding to map visual events to specific start and end times.

**Data Flow for Video Inference:**
1.  **Video Loading**: The `decord` backend is typically used to sample frames at a specific FPS or a fixed count (e.g., 128 frames) [cookbooks/video_understanding.ipynb:124-129]().
2.  **Preprocessing**: Frames are resized based on `total_pixels` and `min_pixels` constraints to manage the visual token budget [cookbooks/video_understanding.ipynb:170-181]().
3.  **Metadata Extraction**: The `process_vision_info` function extracts the `video` tensor (TCHW) and, for Qwen3-VL, retrieves `video_metadata` containing precise timestamps for each sampled frame [cookbooks/video_understanding.ipynb:203-206]().
4.  **Prompting**: The model accepts prompts like "What is the person doing at 00:05?" or "Identify the time range when the car turns left."

### System Architecture: Video Reasoning
The following diagram illustrates the transition from the raw video file to the model's temporal reasoning output.

**Video-to-Temporal Reasoning Flow**
```mermaid
graph TD
    subgraph "Natural Language & Media Space"
        A["User Prompt (e.g., 'When does the action start?')"]
        B["Video File (.mp4/.mkv)"]
    end

    subgraph "Vision Processing (qwen_vl_utils)"
        C["decord.VideoReader"]
        D["get_video_frames()"]
        E["process_vision_info()"]
    end

    subgraph "Code Entity Space"
        F["TCHW Tensor"]
        G["video_metadata (Timestamps)"]
        H["AutoModelForVision2Seq"]
        I["generate()"]
    end

    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    A --> H
    F --> H
    G --> H
    H --> I
    I --> J["Grounded Response (e.g., '<|video_start|>00:12<|video_end|>')"]
```
Sources: [cookbooks/video_understanding.ipynb:105-134](), [cookbooks/video_understanding.ipynb:203-210]()

---

## Multimodal Coding

The multimodal coding capabilities focus on bridging visual design and logical implementation. The `mmcode.ipynb` cookbook demonstrates how the model acts as a frontend engineer or data scientist by interpreting visual artifacts.

### Key Tasks and Implementation

| Task | Input | Model Output | Key Logic |
| :--- | :--- | :--- | :--- |
| **Sketch-to-Code** | Hand-drawn UI sketch | Functional HTML/CSS | Interprets layout structures and handwriting into structured tags [cookbooks/mmcode.ipynb:111-115](). |
| **Chart-to-Code** | PNG/JPG Chart image | Python (Matplotlib/Seaborn) | Reconstructs the underlying data points and styling to recreate the chart [cookbooks/mmcode.ipynb:12-13](). |
| **Visual Logic** | Programming puzzle image | Code Solution | Combines OCR with logical reasoning to solve visually presented problems [cookbooks/mmcode.ipynb:13-14](). |

### Coding Pipeline: Visual-to-Code Entity
This diagram shows how visual inputs are processed through the `OpenAI` compatible API or local `transformers` pipeline to produce code entities.

**Visual-to-Code Pipeline**
```mermaid
graph LR
    subgraph "Visual Input Space"
        IMG["Image (Sketch/Chart)"]
        B64["base64_str"]
    end

    subgraph "Processing Logic"
        ENC["encode_image()"]
        CL["OpenAI Client / DashScope"]
    end

    subgraph "Code Entity Space"
        OUT["Model Response Text"]
        EXT["extract_last_code_block()"]
        HTML["HTML/CSS Entity"]
        PY["Python Matplotlib Code"]
    end

    IMG --> ENC
    ENC --> B64
    B64 --> CL
    CL --> OUT
    OUT --> EXT
    EXT --> HTML
    EXT --> PY
```
Sources: [cookbooks/mmcode.ipynb:58-61](), [cookbooks/mmcode.ipynb:97-103]()

---

## Agentic "Thinking" with Images

Qwen3-VL introduces an agentic workflow where the model can "think" by iteratively zooming into specific parts of an image to answer complex questions.

### Tool Integration
The model utilizes a specialized tool called `image_zoom_in_tool` [cookbooks/think_with_images.ipynb:43-45](). 
- **BBox Coordinates**: The tool uses a normalized coordinate system [0, 1000] for `bbox_2d` [cookbooks/think_with_images.ipynb:45]().
- **Iterative Loop**: The agent (via `Qwen-Agent`) follows a loop: **Look closely** -> **Find information (Zoom)** -> **Review findings** [cookbooks/think_with_images.ipynb:89-99]().

### Configuration for Agentic Vision
The `llm_cfg` for these tasks typically uses `model_type: 'qwenvl_oai'` to connect to a vLLM or DashScope endpoint [cookbooks/think_with_images.ipynb:76-79]().

**Agent Thinking Process**
```mermaid
sequenceDiagram
    participant U as User
    participant A as Assistant (Qwen-Agent)
    participant T as image_zoom_in_tool
    participant M as Qwen3-VL Model

    U->>A: "Where was this picture taken?"
    A->>M: Analyze full image
    M->>A: "I see a sign, but it's blurry. I need to zoom."
    A->>T: Call image_zoom_in_tool(bbox_2d=[574, 301, 660, 468])
    T-->>A: Return high-res crop of the sign
    A->>M: Analyze crop + original context
    M->>A: "The sign says 'Hop Inn, London'."
    A->>U: "The picture was taken at the Hop Inn in London."
```
Sources: [cookbooks/think_with_images.ipynb:102-107](), [cookbooks/think_with_images.ipynb:138-145]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)

</details>



## Purpose and Scope

This document covers advanced configurations and optimizations for Qwen2.5-VL and Qwen3-VL, focusing on performance optimization techniques and fine-tuning approaches. The information presented here is intended for users who are already familiar with basic usage and deployment. This page serves as a high-level entry point to deeper technical topics.

Sources: [README.md:16-41](), [qwen-vl-finetune/README.md:1-8]()

## Performance Optimization

Qwen2.5-VL and Qwen3-VL support several optimization techniques to improve inference speed, reduce memory usage, and enable deployment on hardware with limited resources.

### Quantization and Precision
The models support various quantization methods to reduce memory footprint:
*   **AWQ (Activation-aware Weight Quantization)**: Available for 3B, 7B, and 72B sizes [README.md:69]().
*   **GPTQ (Group-wise Projective Tensor Quantization)**: Available in INT4 and INT8 variants [README.md:72]().
*   **FP8 Inference**: Native support for FP8 on H100/H200 GPUs [README.md:65]().

### Efficiency Mechanisms
*   **Flash Attention 2**: Highly optimized attention mechanism that reduces memory usage and increases speed. It requires `torch.bfloat16` or `torch.float16` [README.md:546-566]().
*   **Dynamic Resolution**: Controlled via `min_pixels` and `max_pixels` in the `AutoProcessor` or `DataArguments` [qwen-vl-finetune/qwenvl/train/argument.py:19-20]().
*   **YaRN**: Used for context extension, though it may impact spatial/temporal localization tasks [README.md:568-592]().

For detailed optimization techniques, see [Performance Optimization](#7.1).

Sources: [README.md:65-72](), [README.md:546-592](), [qwen-vl-finetune/qwenvl/train/argument.py:19-24]()

## Fine-tuning

The repository provides a comprehensive SFT (Supervised Fine-Tuning) framework for adapting models to specific tasks.

### Training Framework
The training system is built on `transformers.Trainer` and supports:
*   **LoRA (Low-Rank Adaptation)**: Configurable via `lora_enable`, `lora_r`, and `lora_alpha` [qwen-vl-finetune/qwenvl/train/argument.py:42-44]().
*   **DeepSpeed**: Support for ZeRO-2 and ZeRO-3 strategies to handle large models [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:8-11]().
*   **Component Selection**: Ability to selectively tune the `vision_tower`, `mm_mlp` (projector), or the `llm` backbone [qwen-vl-finetune/qwenvl/train/argument.py:9-11]().

### Data Handling
Fine-tuning requires specific JSON structures for images, multi-image sets, and videos [qwen-vl-finetune/README.md:44-104](). The framework includes utilities for data packing (`data_packing`) and flattening (`data_flatten`) to optimize training throughput [qwen-vl-finetune/qwenvl/train/argument.py:16-17]().

For detailed fine-tuning instructions, see [Fine-tuning](#7.2).

Sources: [qwen-vl-finetune/README.md:1-156](), [qwen-vl-finetune/qwenvl/train/argument.py:7-46](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:32-63]()

## mRoPE and Positional Encoding

Qwen models utilize a sophisticated Multimodal Rotary Positional Embedding (mRoPE) system to handle the complex spatial and temporal dimensions of multimodal data.

### Architectural Innovations
*   **Interleaved-MRoPE**: Allocates frequency over time, width, and height to enhance long-horizon video reasoning [README.md:50]().
*   **Grid THW**: Input is represented as a grid of Temporal, Height, and Width dimensions to maintain spatial-temporal relationships [README.md:50]().
*   **Text-Timestamp Alignment**: Qwen3-VL moves beyond traditional T-RoPE to precise, timestamp-grounded event localization for stronger video modeling [README.md:54]().

For a deep dive into positional embeddings, see [mRoPE and Positional Encoding](#7.3).

Sources: [README.md:50-54](), [qwen-vl-finetune/qwenvl/data/rope2d.py:20]()

## Advanced System Mapping

### Inference and Optimization Space
The following diagram maps high-level optimization concepts to the specific code entities that implement them.

Title: Optimization Entity Mapping
```mermaid
graph TD
    subgraph "Optimization Strategies"
        [attn_implementation] --> ["Flash Attention 2"]
        [min_pixels/max_pixels] --> ["Dynamic Resolution"]
        [quantization_config] --> ["AWQ/GPTQ/FP8"]
        [yarn_config] --> ["Context Extension"]
    end

    subgraph "Code Implementation"
        ["Flash Attention 2"] --- [Qwen2_5_VLForConditionalGeneration]
        ["Dynamic Resolution"] --- [DataArguments]
        ["AWQ/GPTQ/FP8"] --- [AutoModelForImageTextToText]
        ["Context Extension"] --- [mrope_section]
    end
```
Sources: [README.md:546-592](), [qwen-vl-finetune/qwenvl/train/argument.py:19-24]()

### Fine-tuning Component Space
The following diagram associates training configurations with the model components they modify.

Title: Fine-tuning Component Mapping
```mermaid
graph LR
    subgraph "Training Config (argument.py)"
        T1["tune_mm_vision"]
        T2["tune_mm_mlp"]
        T3["tune_mm_llm"]
        T4["lora_enable"]
    end

    subgraph "Model Architecture"
        T1 --> V["Vision Tower (ViT)"]
        T2 --> P["MLP Projector"]
        T3 --> L["LLM Backbone"]
        T4 --> L
    end

    subgraph "Data Pipeline"
        D1["data_packing"]
        D2["data_flatten"]
        D1 --> DP["pack_data.py"]
        D2 --> TR["train_qwen.py"]
    end
```
Sources: [qwen-vl-finetune/qwenvl/train/argument.py:7-46](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:22](), [qwen-vl-finetune/tools/pack_data.py:24]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page documents performance optimization techniques available for Qwen2.5-VL and Qwen3-VL to accelerate inference, reduce memory usage, and improve overall efficiency. These optimizations are critical for deploying the model in resource-constrained environments or when handling complex inputs like long videos or large image batches.

## Overview of Optimization Techniques

Qwen-VL models support several optimization techniques targeting different aspects of the pipeline:

| Optimization Category | Techniques |
|----------------------|------------|
| **Memory Efficiency** | Quantization (AWQ, GPTQ, FP8), Multi-GPU Tensor Parallelism |
| **Computation Speed** | Flash Attention 2, vLLM Serving, DeepStack Feature Fusion |
| **Input Processing**  | Dynamic Resolution (max_pixels), Frame Rate Control (fps), Token Budgeting (total_pixels) |
| **Context Length**    | YaRN (Yet another RoPE extension), Interleaved-MRoPE |

```mermaid
flowchart TD
    subgraph "Performance Optimization Architecture"
        A["Model Initialization"]
        B["Vision Processing"]
        C["Inference Engine"]
        D["Memory Management"]

        A --> A1["Flash Attention 2"]
        A --> A2["Quantization (AWQ/GPTQ/FP8)"]
        A --> A3["Tensor Parallelism"]
        
        B --> B1["Dynamic Resolution (max_pixels)"]
        B --> B2["Temporal Sampling (fps)"]
        B --> B3["Token Budget (total_pixels)"]
        
        C --> C1["vLLM Backend"]
        C --> C2["DeepStack Feature Fusion"]
        
        D --> D1["YaRN Context Extension"]
        D --> D2["Interleaved-MRoPE"]
    end
```

Sources: [README.md:50-54](), [README.md:65-72](), [README.md:211-231](), [README.md:368-375](), [web_demo_mm.py:34-60]()

## Flash Attention 2

Flash Attention 2 is a memory-efficient attention implementation that significantly improves inference speed and reduces memory usage, especially for long-context tasks.

### Implementation
In the HuggingFace `hf` backend, Flash Attention 2 is enabled by passing `attn_implementation="flash_attention_2"` during model initialization [web_demo_mm.py:96-100](). It requires the model to be loaded in `torch.bfloat16` or `torch.float16` [web_demo_mm.py:97-98]().

```python
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-32B-Instruct",
    torch_dtype='auto',
    attn_implementation='flash_attention_2',
    device_map="auto"
)
```

Sources: [web_demo_mm.py:96-100](), [requirements_web_demo.txt:11-12]()

## Quantization and FP8 Inference

Quantization reduces model precision to decrease VRAM footprint and increase throughput.

### AWQ and GPTQ
Qwen2.5-VL and Qwen2-VL provide official AWQ (Activation-aware Weight Quantization) and GPTQ versions [README.md:69-72](). These are optimized for 4-bit and 8-bit weights while maintaining high accuracy.

### FP8 Inference (H100/H200)
For the latest hardware like NVIDIA H100/H200, Qwen3-VL supports native **FP8 precision** [README.md:65](). FP8 offers a significant speedup over BF16 while utilizing less memory than standard 16-bit formats.

```mermaid
graph TD
    subgraph "Quantization Pipeline"
        Q["Quantization Type"]
        Q --> AWQ["AWQ (4-bit)"]
        Q --> GPTQ["GPTQ (4/8-bit)"]
        Q --> FP8["FP8 (E4M3/E5M2)"]
        
        AWQ --> M1["Reduced VRAM"]
        GPTQ --> M2["Faster Decoding"]
        FP8 --> M3["H100/H200 Optimized"]
    end
```

Sources: [README.md:65-72]()

## Visual Token Budget Management

The `qwen-vl-utils` package allows fine-grained control over the number of visual tokens generated, which is the primary driver of computation cost.

### Key Parameters
- `max_pixels`: Sets the maximum resolution for a single image/frame [README.md:368-375]().
- `total_pixels`: For videos, this limits the aggregate token count across all sampled frames [README.md:368-375]().
- `fps`: Controls the temporal sampling rate for video inputs [README.md:368-375]().

### Code Entity Association
The function `process_vision_info` in `qwen_vl_utils` handles the application of these constraints before the tensors reach the model [web_demo_mm.py:181-186]().

```mermaid
sequenceDiagram
    participant U as User Input
    participant P as process_vision_info
    participant V as Vision Encoder
    participant L as LLM Backbone

    U->>P: Image/Video + max_pixels/fps
    Note over P: Resizing & Frame Sampling
    P->>V: Optimized TCHW Tensors
    V->>L: Visual Tokens (Budgeted)
```

Sources: [web_demo_mm.py:181-186](), [README.md:368-375]()

## Multi-GPU Tensor Parallelism (vLLM)

For large models like the 32B or 235B variants, single-GPU memory is insufficient. The repository integrates with **vLLM** to support Tensor Parallelism (TP).

### Configuration
- **TP Size**: Managed via `--tensor-parallel-size` [web_demo_mm.py:57-60]().
- **GPU Memory**: Controlled via `--gpu-memory-utilization` [web_demo_mm.py:53-56]().
- **Multi-Modal TP**: vLLM allows specific TP modes for the vision encoder via `--mm-encoder-tp-mode` (noted in deployment docs).

In the web demo, vLLM is initialized using the `LLM` class with `tensor_parallel_size` [web_demo_mm.py:77-84]().

Sources: [web_demo_mm.py:53-84](), [docker/Dockerfile-qwen3vl-cu128:2-7]()

## Long Context and YaRN

Qwen-VL uses **Interleaved-MRoPE** for robust positional embeddings over time, width, and height [README.md:50]().

### YaRN Context Extension
For context lengths beyond the default (e.g., 256K to 1M), the models support **YaRN** (Yet another RoPE extension) [README.md:32](). This allows the model to handle massive documents or hours-long videos by scaling the frequency components of the Rotary Positional Embeddings.

Sources: [README.md:32-33](), [README.md:50]()

## Performance Summary Table

| Feature | Entity/Parameter | Impact |
| :--- | :--- | :--- |
| **Attention** | `attn_implementation="flash_attention_2"` | Reduces memory/time complexity from $O(N^2)$ to $O(N)$ |
| **Quantization** | `AWQ`, `GPTQ`, `FP8` | Reduces VRAM usage by 50-75% |
| **Parallelism** | `tensor_parallel_size` | Enables multi-GPU scaling for large models |
| **Vision Scaling** | `max_pixels`, `total_pixels` | Directly controls the number of input tokens |
| **Video Sampling** | `fps`, `return_video_metadata` | Balances temporal resolution vs computation |

Sources: [web_demo_mm.py:34-105](), [README.md:50-72]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/data/__init__.py](qwen-vl-finetune/qwenvl/data/__init__.py)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)
- [qwen-vl-finetune/scripts/sft_30a3b.sh](qwen-vl-finetune/scripts/sft_30a3b.sh)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)
- [qwen-vl-finetune/scripts/sft_qwen3_4b.sh](qwen-vl-finetune/scripts/sft_qwen3_4b.sh)
- [qwen-vl-finetune/tools/pack_data.py](qwen-vl-finetune/tools/pack_data.py)

</details>



This page provides comprehensive documentation on fine-tuning Qwen2.5-VL and Qwen3-VL models for specific tasks and domains. Fine-tuning allows you to adapt the pre-trained model to perform better on specific use cases, whether they involve document parsing, video understanding, object grounding, or GUI interaction.

## Overview of Fine-tuning Framework

The fine-tuning framework is built upon the HuggingFace `Trainer` and supports standard Supervised Fine-tuning (SFT), Parameter-Efficient Fine-tuning (PEFT) via LoRA, and distributed training using DeepSpeed ZeRO-2/3.

```mermaid
flowchart TD
    subgraph "Training Entry"
        A["train_qwen.py"] --> B["HfArgumentParser"]
        B --> C["ModelArguments"]
        B --> D["DataArguments"]
        B --> E["TrainingArguments"]
    end

    subgraph "Model Initialization"
        F["Qwen2_5_VLForConditionalGeneration"]
        G["Qwen3VLForConditionalGeneration"]
        H["Qwen3VLMoeForConditionalGeneration"]
    end

    A -->|"Load Model"| F
    A -->|"Load Model"| G
    A -->|"Load Model"| H

    subgraph "Component Selection"
        I["set_model()"]
        I --> J["tune_mm_vision"]
        I --> K["tune_mm_mlp"]
        I --> L["tune_mm_llm"]
    end

    A --> I
    A --> M["make_supervised_data_module"]
    M --> N["DataCollator"]
    N --> O["Trainer.train()"]
```

Sources: [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-135](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-46]()

## Data Preparation

### JSON Data Format
The framework expects a JSON or JSONL file where each entry contains media paths and a conversation list.

- **Single Image**: Use the `image` key with a string path.
- **Multi-Image**: Use the `image` key with a list of paths.
- **Video**: Use the `video` key with a string path.
- **Placeholders**: The text must contain `<image>` or `<video>` tokens corresponding to the media provided.

Sources: [qwen-vl-finetune/README.md:41-104](), [qwen-vl-finetune/qwenvl/data/data_processor.py:140-181]()

### Dataset Registration
Datasets are registered in `qwenvl/data/__init__.py` within the `data_dict`. You can specify a sampling rate by appending `%X` to the dataset name in the training launch script (e.g., `my_dataset%50` for 50% sampling).

Sources: [qwen-vl-finetune/qwenvl/data/__init__.py:29-56](), [qwen-vl-finetune/README.md:163-184]()

## Component-Selective Tuning

The framework allows you to freeze or unfreeze specific components of the multimodal architecture. This is controlled via `ModelArguments`.

| Argument | Code Entity | Targeted Component |
| :--- | :--- | :--- |
| `tune_mm_vision` | `model.visual` | The ViT Vision Tower |
| `tune_mm_mlp` | `model.visual.merger` | The MLP Projector (Resampler) |
| `tune_mm_llm` | `model.language_model` | The LLM Backbone & `lm_head` |

Sources: [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-11]()

## Fine-tuning Techniques

### LoRA (Low-Rank Adaptation)
When `lora_enable` is set to `True`, the model parameters are frozen, and LoRA adapters are added to the attention layers.
- **Target Modules**: `["q_proj", "k_proj", "v_proj", "o_proj"]`
- **Configuration**: Managed via `lora_r`, `lora_alpha`, and `lora_dropout`.

Sources: [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178](), [qwen-vl-finetune/qwenvl/train/argument.py:42-46]()

### Data Packing and Flattening
To improve training efficiency, the framework supports:
- **Data Packing**: Grouping multiple short sequences into a single fixed-length bucket to minimize padding. The `tools/pack_data.py` script uses `binpacking` to calculate token counts and group data.
- **Data Flattening**: When `data_flatten` or `data_packing` is enabled, the model switches to a specialized attention implementation using `flash_attn_varlen_func` to handle variable-length sequences without padding tokens.

Sources: [qwen-vl-finetune/tools/pack_data.py:106-122](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142](), [qwen-vl-finetune/qwenvl/train/trainer.py:95-104]()

## Implementation Flow: Data to Tensors

The following diagram bridges the high-level data processing concepts to the specific code entities that handle them.

```mermaid
flowchart LR
    subgraph "Data Space"
        JSON["JSON Annotation"]
        IMG["Image/Video Files"]
    end

    subgraph "Processing Space (data_processor.py)"
        PROC["make_supervised_data_module"]
        BUILD["_build_messages"]
        UP["update_processor_pixels"]
    end

    subgraph "Model Space (train_qwen.py)"
        TRAIN["Trainer"]
        MODEL["Qwen2_5_VL / Qwen3VL"]
    end

    JSON --> PROC
    IMG --> PROC
    PROC --> BUILD
    UP --> PROC
    PROC --> TRAIN
    TRAIN --> MODEL
```

Sources: [qwen-vl-finetune/qwenvl/data/data_processor.py:44-137](), [qwen-vl-finetune/qwenvl/data/data_processor.py:140-181](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:186-189]()

## Training Execution

### DeepSpeed Configuration
- **ZeRO-2**: Recommended for MoE models (e.g., Qwen3-VL-30B-A3B).
- **ZeRO-3**: Recommended for standard dense models to maximize memory efficiency.

Sources: [qwen-vl-finetune/scripts/sft_30a3b.sh:9-11](), [qwen-vl-finetune/scripts/sft_qwen3_4b.sh:9]()

### Example Launch Script
A typical SFT launch uses `torchrun` to manage distributed processes. Key arguments include resolution control (`max_pixels`, `min_pixels`) and video sampling settings (`video_max_frames`, `video_fps`).

```bash
torchrun --nproc_per_node=${NPROC_PER_NODE} \
         qwenvl/train/train_qwen.py \
         --deepspeed ./scripts/zero3.json \
         --model_name_or_path "Qwen/Qwen2.5-VL-7B-Instruct" \
         --dataset_use "my_dataset%100" \
         --tune_mm_llm True \
         --data_flatten True \
         --bf16 True \
         --max_pixels 50176 \
         --video_max_frames 8 \
         --learning_rate 1e-5 \
         --gradient_checkpointing True
```

Sources: [qwen-vl-finetune/scripts/sft_qwen3_4b.sh:30-60](), [qwen-vl-finetune/README.md:222-266]()

## Positional Encoding (mRoPE)
During fine-tuning, the model calculates Multimodal Rotary Positional Embeddings (mRoPE). 
- **Qwen2.5-VL**: Uses 3D rotary position IDs (temporal, height, width).
- **Qwen3-VL**: Differs by using **timestamps** instead of absolute temporal position IDs to separate video frames.

Sources: [qwen-vl-finetune/qwenvl/data/rope2d.py:5-15](), [qwen-vl-finetune/qwenvl/data/rope2d.py:125-149]()

---

# Page: mRoPE and Positional Encoding

# mRoPE and Positional Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



Multimodal Rotary Positional Embedding (mRoPE) is a specialized positional encoding system designed to handle interleaved multimodal inputs by decomposing positional information into temporal and spatial dimensions. Unlike standard 1D RoPE used in text-only models, mRoPE allows Qwen2.5-VL and Qwen3-VL to represent the 3D structure of visual data (Time, Height, Width) while maintaining compatibility with 1D text sequences.

## Multimodal Rotary Positional Embedding (mRoPE)

The mRoPE system enables the model to perceive visual tokens as structured grids rather than flat sequences. It achieves this by splitting the hidden dimension of each attention head into three sections, each corresponding to a different dimension: Temporal ($T$), Height ($H$), and Width ($W$) `[qwen-vl-finetune/qwenvl/train/trainer.py:135-137]()`.

### Grid THW Representation
Visual inputs (images and videos) are represented by a `grid_thw` tensor, which defines the number of patches in the Temporal, Height, and Width dimensions after visual processing `[qwen-vl-finetune/qwenvl/data/rope2d.py:58-62]()`. 
*   **Images:** Treated as videos with a single frame ($T=1$).
*   **Videos:** Composed of $T$ frames, each with $H \times W$ patches.
*   **Spatial Merging:** The actual indices used in the LLM backbone are adjusted by a `spatial_merge_size` (typically 2) because the vision encoder output is merged before entering the language model `[qwen-vl-finetune/qwenvl/data/rope2d.py:76-80]()`.

### Logic Flow: From Input to mRoPE Indices
The following diagram illustrates how the data processing pipeline converts interleaved multimodal tokens into 3D position IDs.

**mRoPE Index Generation Pipeline**
```mermaid
graph TD
    subgraph "Data Preparation Space"
        InputIDs["input_ids (Interleaved)"]
        GridTHW["image_grid_thw / video_grid_thw"]
    end

    subgraph "Code Entity Space"
        DataProcessor["data_processor.py"]
        GetRopeIndex["get_rope_index_25 / get_rope_index_3"]
        ApplyMRoPE["apply_multimodal_rotary_pos_emb"]
    end

    InputIDs --> GetRopeIndex
    GridTHW --> GetRopeIndex
    GetRopeIndex --> |"position_ids (3, SeqLen)"| ApplyMRoPE
    ApplyMRoPE --> |"Rotary Transformation"| Qwen2VLModel["Qwen2VLModel / Qwen3VLModel"]
```
Sources: `[qwen-vl-finetune/qwenvl/data/rope2d.py:5-12]()`, `[qwen-vl-finetune/qwenvl/train/trainer.py:10-27]()`.

## Key Implementation Functions

The repository provides different versions of RoPE index calculation depending on the model generation:

### `get_rope_index_25`
Used for Qwen2.5-VL, this function calculates 3D rotary position embeddings for the vision part and 1D for the text part. For text tokens, the $T, H, W$ indices are identical (effectively 1D), whereas for vision tokens, they represent the patch's coordinates in the $T \times H \times W$ grid `[qwen-vl-finetune/qwenvl/data/rope2d.py:125-149]()`.

### `get_rope_index_3`
Used for Qwen3-VL, this function introduces a significant architectural change regarding temporal encoding. In Qwen3-VL, the temporal dimension ($T$) for videos is handled via **timestamps** rather than absolute temporal position IDs `[qwen-vl-finetune/qwenvl/data/rope2d.py:14-19]()`.
*   The `t_index` is always set to 0 `[qwen-vl-finetune/qwenvl/data/rope2d.py:86-87]()`.
*   Temporal information is instead injected through special timestamp tokens (e.g., `<t1>`, `<t2>`) that precede visual frames.
*   The `video_grid_thw` is split such that each frame is treated as a separate spatial unit with its own timestamp `[qwen-vl-finetune/qwenvl/data/rope2d.py:16-18]()`.

### Summary of mRoPE Functions
| Function | Model | Temporal Handling | Spatial Handling |
| :--- | :--- | :--- | :--- |
| `get_rope_index_2` | Qwen2-VL | Absolute $T$ index | $H, W$ grid indices |
| `get_rope_index_25` | Qwen2.5-VL | Absolute $T$ index | $H, W$ grid indices |
| `get_rope_index_3` | Qwen3-VL | **Timestamps** ($T=0$) | $H, W$ grid indices |

Sources: `[qwen-vl-finetune/qwenvl/data/rope2d.py:5-12]()`, `[qwen-vl-finetune/qwenvl/data/rope2d.py:125-132]()`.

## Integration in Model Forward Pass

During training and inference, the `position_ids` generated by the functions above are used to rotate the query and key states in the attention mechanism.

**Attention Integration Diagram**
```mermaid
sequenceDiagram
    participant P as Processor
    participant M as Qwen2VLModel
    participant A as Qwen2VLAttention
    participant R as apply_multimodal_rotary_pos_emb

    P->>M: input_ids + grid_thw
    M->>M: Call get_rope_index_25
    M->>A: hidden_states + position_ids
    A->>A: q_proj, k_proj, v_proj
    A->>R: query_states, key_states, cos, sin
    Note over R: Applies RoPE to T, H, W sections
    R->>A: Rotated query/key states
    A->>A: Compute Flash Attention
```
Sources: `[qwen-vl-finetune/qwenvl/train/trainer.py:124-142]()`, `[qwen-vl-finetune/qwenvl/train/trainer.py:172-181]()`.

### mRoPE Section Configuration
The model configuration includes an `mrope_section` parameter (typically `[16, 16, 32]` for a 64-dim head). This determines how many dimensions of the head are allocated to the $T, H$, and $W$ rotary components respectively `[qwen-vl-finetune/qwenvl/train/trainer.py:135-137]()`.

## Implementation Details

### Handling Interleaved Content
The logic in `get_rope_index_x` iterates through `input_ids` to identify `vision_start_token_id`. It maintains separate counters for `image_index` and `video_index` to pull the correct dimensions from the `grid_thw` tensors `[qwen-vl-finetune/qwenvl/data/rope2d.py:35-63]()`.

### Position Deltas
The functions return `mrope_position_deltas`, which are used to ensure that the total sequence length perceived by the RoPE mechanism accounts for the compression of visual tokens into a 3D grid, preventing the position IDs from exceeding the model's context window limits `[qwen-vl-finetune/qwenvl/data/rope2d.py:100-102]()`.

Sources: `[qwen-vl-finetune/qwenvl/data/rope2d.py:5-122]()`, `[qwen-vl-finetune/qwenvl/train/trainer.py:10-27]()`.

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/MathVision/README.md](evaluation/MathVision/README.md)
- [evaluation/ODinW-13/README.md](evaluation/ODinW-13/README.md)
- [evaluation/RealWorldQA/README.md](evaluation/RealWorldQA/README.md)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/common_utils.py](evaluation/mmmu/common_utils.py)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [evaluation/mmmu/requirements.txt](evaluation/mmmu/requirements.txt)
- [evaluation/mmmu/run_mmmu.py](evaluation/mmmu/run_mmmu.py)

</details>



The Qwen2.5-VL and Qwen3-VL evaluation framework provides a standardized infrastructure for benchmarking multimodal models across a wide array of tasks, including image understanding, video reasoning, mathematical visual logic, and object detection. The framework is designed for high-throughput evaluation using the **vLLM** inference engine and employs a two-stage pipeline: large-scale batch inference followed by automated metric calculation or GPT-based judging.

### Two-Stage Evaluation Pipeline

The evaluation process is decoupled into two distinct phases to maximize efficiency and reproducibility.

1.  **Inference Phase**: The model processes the dataset using vLLM to generate raw responses. This phase supports both **Instruct** models (standard output) and **Thinking** models (outputs containing `` tags) [evaluation/mmmu/README.md:204-230](). Results are saved in `.jsonl` format, preserving the raw generation (`gen_raw`) and the prompt metadata [evaluation/mmmu/README.md:161-183]().
2.  **Evaluation Phase**: The generated outputs are parsed to extract final answers. For multiple-choice tasks, this often involves a rule-based extractor with a fallback to a GPT-based judge (e.g., `gpt-4o` or `gpt-3.5-turbo`) to resolve complex reasoning strings [evaluation/mmmu/eval_utils.py:158-186]().

#### System Interaction Diagram

This diagram illustrates how the evaluation scripts interact with the vLLM engine and external APIs.

```mermaid
graph TD
    subgraph "Inference Space"
        A["run_*.py (infer mode)"] --> B["vllm.LLM"]
        B --> C["qwen_vl_utils.process_vision_info"]
        C --> D["Model Forward Pass"]
        D --> E["predictions.jsonl"]
    end

    subgraph "Evaluation Space"
        E --> F["run_*.py (eval mode)"]
        F --> G["eval_utils.can_infer_option"]
        G -- "Fallback" --> H["OpenAIWrapper / DashScopeWrapper"]
        H --> I["External Judge API (GPT-4o)"]
        G --> J["Final Metrics (CSV/JSON)"]
        I --> J
    end
```
**Sources:** [evaluation/mmmu/run_mmmu.py:109-181](), [evaluation/mmmu/eval_utils.py:13-102](), [evaluation/mmmu/eval_utils.py:171-186]()

---

### Core Benchmarks

The framework includes dedicated pipelines for several industry-standard benchmarks:

#### Image Understanding
Evaluates the model on general multimodal tasks and real-world scenarios.
*   **MMMU**: Massive Multi-discipline Multimodal Understanding across diverse academic subjects [evaluation/mmmu/README.md:7-12]().
*   **RealWorldQA**: Focuses on spatial reasoning and understanding in real-world physical environments [evaluation/RealWorldQA/README.md:7-12]().

For details, see [Image Understanding Benchmarks](#8.1).

#### Video and Math Reasoning
Benchmarks that test temporal understanding and complex symbolic logic.
*   **VideoMME**: Evaluates video understanding across short, medium, and long durations, supporting subtitle integration [evaluation/VideoMME/README.md:7-13]().
*   **MathVision**: A visual math benchmark requiring LaTeX parsing and symbolic reasoning [evaluation/MathVision/README.md:7-12]().

For details, see [Video and Math Benchmarks](#8.2).

#### Object Detection
*   **ODinW-13**: Evaluates the model's grounding and localization capabilities across 13 diverse detection datasets using COCO-style mAP metrics [evaluation/ODinW-13/README.md:7-12]().

For details, see [Object Detection Benchmark](#8.3).

---

### Implementation Components

The evaluation infrastructure is modularized to ensure consistency across different tasks.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Main Entry** | `run_*.py` | Handles CLI arguments for `infer` or `eval` modes [evaluation/mmmu/run_mmmu.py:109]() |
| **Data Loader** | `dataset_utils.py` | Manages dataset downloading, TSV/JSONL parsing, and image decoding [evaluation/mmmu/dataset_utils.py:10-51]() |
| **Inference Engine** | `vllm.LLM` | Provides high-speed batch inference with tensor parallelism support [evaluation/mmmu/run_mmmu.py:172-180]() |
| **Judge Wrappers** | `OpenAIWrapper` / `DashScopeWrapper` | Standardizes API calls to external models for answer extraction [evaluation/mmmu/eval_utils.py:13-156]() |
| **Vision Prep** | `process_vision_info` | Prepares multimodal tensors for the model backbone [evaluation/mmmu/run_mmmu.py:90-95]() |

#### Code Entity Mapping

This diagram maps the logical evaluation steps to the specific classes and functions in the repository.

```mermaid
sequenceDiagram
    participant CLI as "run_mmmu.py"
    participant DL as "dataset_utils.load_dataset"
    participant VLLM as "vllm.LLM"
    participant PROC as "transformers.AutoProcessor"
    participant UTIL as "qwen_vl_utils.process_vision_info"

    CLI->>DL: Fetch & Parse TSV
    DL-->>CLI: DataFrame
    CLI->>PROC: apply_chat_template
    CLI->>UTIL: Extract Tensors (image/video)
    CLI->>VLLM: generate(SamplingParams)
    VLLM-->>CLI: RequestOutput
```
**Sources:** [evaluation/mmmu/run_mmmu.py:76-107](), [evaluation/mmmu/run_mmmu.py:137-145](), [evaluation/mmmu/dataset_utils.py:10-51]()

---

### Configuration and Environment

Evaluation requires setting up API keys for the judge models if rule-based extraction fails. The framework supports two primary API backends:
*   **DashScope**: Set `CHATGPT_DASHSCOPE_API_KEY` and `DASHSCOPE_API_BASE` [evaluation/mmmu/README.md:52-57]().
*   **OpenAI-Compatible**: Set `MIT_SPIDER_TOKEN` and `MIT_SPIDER_URL` [evaluation/mmmu/README.md:60-61]().

Inference parameters such as `temperature`, `top_p`, and `max_new_tokens` are configurable via CLI to accommodate different model types, such as the increased token requirements for **Thinking** models [evaluation/mmmu/README.md:217-230]().

---

# Page: Image Understanding Benchmarks

# Image Understanding Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/RealWorldQA/README.md](evaluation/RealWorldQA/README.md)
- [evaluation/RealWorldQA/run_realworldqa.py](evaluation/RealWorldQA/run_realworldqa.py)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/common_utils.py](evaluation/mmmu/common_utils.py)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_instruct.sh](evaluation/mmmu/eval_instruct.sh)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [evaluation/mmmu/infer_instruct.sh](evaluation/mmmu/infer_instruct.sh)
- [evaluation/mmmu/requirements.txt](evaluation/mmmu/requirements.txt)
- [evaluation/mmmu/run_mmmu.py](evaluation/mmmu/run_mmmu.py)

</details>



The Qwen2.5-VL and Qwen3-VL models are evaluated on comprehensive image understanding benchmarks including **MMMU** (Massive Multi-discipline Multimodal Understanding) and **RealWorldQA**. These evaluations utilize a high-speed inference pipeline powered by **vLLM** and a robust two-stage answer extraction process to ensure accuracy across diverse disciplines and real-world scenarios.

## Evaluation Pipeline Overview

The evaluation framework is structured as a two-stage process:
1.  **Inference Stage**: Uses `vllm` for high-throughput generation across the dataset.
2.  **Evaluation Stage**: Extracts the final answer from the model's raw output using rule-based logic, falling back to a GPT-based judge for complex reasoning or thinking model outputs.

### Data Flow and Code Entity Mapping

The following diagram illustrates how natural language tasks are mapped to specific code entities within the evaluation sub-systems.

**Diagram: Evaluation System Architecture**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw Dataset (TSV)"] --> B["dataset_utils.load_dataset"]
        B --> C["dataset_utils.dump_image"]
    end

    subgraph "Inference (vLLM Space)"
        D["run_mmmu.py / run_realworldqa.py"] --> E["build_mmmu_prompt"]
        E --> F["prepare_inputs_for_vllm"]
        F --> G["vllm.LLM.generate"]
    end

    subgraph "Evaluation & Extraction"
        G --> H["JSONL Predictions"]
        H --> I["eval_utils.eval_single_sample"]
        I --> J["eval_utils.can_infer_option (Rules)"]
        J -- "Fail" --> K["eval_utils.OpenAIWrapper / DashScopeWrapper"]
        K -- "GPT Judge" --> L["Final Results (CSV/JSON)"]
    end

    style G stroke-width:4px
    style K stroke-width:4px
```
**Sources:** [evaluation/mmmu/run_mmmu.py:109-203](), [evaluation/mmmu/eval_utils.py:171-185](), [evaluation/RealWorldQA/run_realworldqa.py:59-186]()

---

## Inference Implementation

Inference is optimized for speed using the `vllm` engine, which handles automatic batching and tensor parallelism [evaluation/mmmu/README.md:9-12]().

### Prompt Construction
Prompts are built into a standard conversation format using `AutoProcessor.apply_chat_template` [evaluation/mmmu/run_mmmu.py:87-88](). For MMMU, the `build_mmmu_prompt` function extracts questions, hints, and options (A-D) to construct the final user message [evaluation/mmmu/run_mmmu.py:27-74]().

### Vision Processing
The `process_vision_info` utility from `qwen_vl_utils` is used to transform image paths into the required tensor inputs for the model [evaluation/mmmu/run_mmmu.py:90-95]().
*   **Resolution Control**: MMMU defaults to `min_pixels=1003520` (~1M) and `max_pixels=4014080` (~4M) [evaluation/mmmu/run_mmmu.py:30-31]().
*   **Multi-modal Data**: The `mm_data` dictionary passed to vLLM contains the processed image inputs [evaluation/mmmu/run_mmmu.py:97-107]().

### Model Configurations
| Parameter | Instruct Models | Thinking Models |
| :--- | :--- | :--- |
| `max_new_tokens` | 32768 | 40960 |
| `temperature` | 0.7 | 1.0 |
| `top_p` | 0.8 | 0.95 |
| `presence_penalty` | 1.5 | 0.0 |

**Sources:** [evaluation/mmmu/README.md:204-230](), [evaluation/mmmu/run_mmmu.py:137-160]()

---

## Answer Extraction and Evaluation

The evaluation stage converts raw model text into a structured choice (e.g., "A", "B", "C").

### Two-Stage Extraction
1.  **Rule-based (`can_infer_option`)**: The system first attempts to find the answer using regex and string matching (e.g., looking for "The answer is A") [evaluation/mmmu/eval_utils.py:171-190]().
2.  **GPT-based Judge**: If rules fail, the `OpenAIWrapper` or `DashScopeWrapper` sends the question and model response to a judge model (e.g., `gpt-4o`) to identify the intended choice [evaluation/mmmu/eval_utils.py:13-82]().

### Thinking Model Handling
For models like `Qwen3-VL-4B-Thinking`, the output contains a `` tag and evaluates only the content following the reasoning steps [evaluation/RealWorldQA/run_realworldqa.py:196-198]().

**Diagram: Answer Extraction Flow**
```mermaid
flowchart TD
    Start["Raw Model Output"] --> ThinkCheck{"Contains </think>?"}
    ThinkCheck -- "Yes" --> Split["Split by </think> and take suffix"]
    ThinkCheck -- "No" --> RuleBase["eval_utils.can_infer_option"]
    Split --> RuleBase
    RuleBase -- "Match Found" --> Success["Return Choice (A/B/C/D)"]
    RuleBase -- "No Match" --> Judge{"Judge Model Enabled?"}
    Judge -- "Yes" --> GPT["API Call to Judge Model"]
    GPT --> Success
    Judge -- "No" --> Fail["Return 'Z' (Failure)"]
```
**Sources:** [evaluation/mmmu/eval_utils.py:171-200](), [evaluation/RealWorldQA/run_realworldqa.py:196-198]()

---

## Output File Formats

The pipeline generates three primary artifacts:

### 1. Prediction File (`.jsonl`)
Contains the raw generation and metadata for every sample.
```json
{
  "question_id": 123,
  "annotation": { "answer": "A", "question": "..." },
  "result": {
    "gen": "The final answer is A",
    "gen_raw": " The final answer is A"
  }
}
```
**Sources:** [evaluation/mmmu/README.md:165-183]()

### 2. Evaluation Results (`.csv`)
A per-sample breakdown of extraction success and correctness. Columns include `extracted_answer`, `extraction_method` (rule vs. model), and `hit` (0 or 1) [evaluation/mmmu/README.md:189-190]().

### 3. Accuracy Summary (`.json`)
Final metrics including `overall_accuracy` and split-specific performance [evaluation/mmmu/README.md:192-200]().

---

## Execution Commands

### MMMU Inference
```bash
python run_mmmu.py infer \
    --model-path /path/to/model \
    --data-dir /path/to/data \
    --output-file results/predictions.jsonl \
    --tensor-parallel-size 4
```
**Sources:** [evaluation/mmmu/infer_instruct.sh:6-16](), [evaluation/mmmu/run_mmmu.py:109-181]()

### RealWorldQA Evaluation
```bash
python run_realworldqa.py eval \
    --input-file results/predictions.jsonl \
    --output-file results/eval.csv \
    --api-type dash \
    --eval-model gpt-4o
```
**Sources:** [evaluation/RealWorldQA/README.md:124-132](), [evaluation/RealWorldQA/run_realworldqa.py:21-22]()

---

# Page: Video and Math Benchmarks

# Video and Math Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/MathVision/README.md](evaluation/MathVision/README.md)
- [evaluation/MathVision/run_mathv.py](evaluation/MathVision/run_mathv.py)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/VideoMME/dataset_utils.py](evaluation/VideoMME/dataset_utils.py)
- [evaluation/VideoMME/run_videomme.py](evaluation/VideoMME/run_videomme.py)

</details>



This page documents the evaluation pipelines for **VideoMME** (Video Multi-Modal Evaluation) and **MathVision** (mathematical visual reasoning). These benchmarks leverage the `vLLM` engine for high-speed batch inference and utilize specialized preprocessing for temporal and mathematical data.

## 1. VideoMME Evaluation Pipeline

The VideoMME benchmark evaluates the model's ability to process long-form video content and subtitles to answer multiple-choice questions across diverse domains [evaluation/VideoMME/README.md:5-13]().

### 1.1 Video Processing and Frame Sampling
Video frames are extracted using the `decord` backend. The number of frames is dynamically calculated based on the video duration and a target Frames Per Second (FPS) parameter [evaluation/VideoMME/dataset_utils.py:42-50]().

*   **Target FPS:** Default is 2 FPS [evaluation/VideoMME/dataset_utils.py:29]().
*   **Frame Constraints:** The system enforces `min_frames` (default 4) and `max_frames` (default 512) to stay within the model's context limits [evaluation/VideoMME/dataset_utils.py:50]().
*   **Sampling Logic:** Frame indices are generated using `torch.linspace` to ensure uniform coverage across the entire video duration [evaluation/VideoMME/dataset_utils.py:53]().

### 1.2 Subtitle Integration
The pipeline supports `.srt` subtitle files using the `pysubs2` library. Subtitles are matched to specific video frames based on timestamps [evaluation/VideoMME/dataset_utils.py:60-71]().

1.  **Timestamp Matching:** For each extracted frame, the system checks if a subtitle's start/end range covers that frame's timestamp [evaluation/VideoMME/dataset_utils.py:79-81]().
2.  **Prompt Construction:** Matched subtitles are concatenated and prepended to the user prompt with the header: `"This video's subtitles are listed below:"` [evaluation/VideoMME/dataset_utils.py:137-140]().

### 1.3 Inference Flow
The `run_videomme.py` script manages the transition from raw data to model predictions.

| Step | Entity | Responsibility |
| :--- | :--- | :--- |
| **Data Loading** | `load_videomme_dataset` | Filters HF datasets by duration (`short`, `medium`, `long`) [evaluation/VideoMME/dataset_utils.py:8-27](). |
| **Prompt Building** | `build_videomme_prompt` | Combines video path, subtitle text, and MCQ options into a message list [evaluation/VideoMME/dataset_utils.py:89-190](). |
| **vLLM Prep** | `prepare_inputs_for_vllm` | Uses `processor.apply_chat_template` and `process_vision_info` to generate tensors [evaluation/VideoMME/run_videomme.py:27-58](). |
| **Generation** | `llm.generate` | Executes batch inference with `SamplingParams` [evaluation/VideoMME/run_videomme.py:175](). |

### 1.4 Natural Language to Code Entity Space: VideoMME
The following diagram maps high-level video evaluation concepts to the specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Video Duration Groups"]
        B["Temporal Subtitles"]
        C["Visual Tokens"]
        D["MCQ Selection"]
    end

    subgraph "Code Entity Space (evaluation/VideoMME/)"
        A --> E["load_videomme_dataset(duration)"]
        B --> F["load_subtitles(subtitle_path, frame_timestamps)"]
        C --> G["extract_video_frames_with_timestamps(video_path, fps)"]
        D --> H["build_videomme_prompt(data, data_dir, use_subtitle)"]
    end

    E -.-> |"dataset_utils.py:8"| E
    F -.-> |"dataset_utils.py:60"| F
    G -.-> |"dataset_utils.py:29"| G
    H -.-> |"dataset_utils.py:89"| H
```
**Sources:** [evaluation/VideoMME/dataset_utils.py:8-190](), [evaluation/VideoMME/run_videomme.py:27-58]()

---

## 2. MathVision Evaluation Pipeline

MathVision focuses on mathematical visual reasoning, requiring the model to interpret complex diagrams and formulas to solve math problems [evaluation/MathVision/README.md:5-7]().

### 2.1 Image and LaTeX Handling
*   **Resolution Scaling:** MathVision uses specific pixel constraints: `MIN_PIXELS = 768*28*28` (~0.6M) and `MAX_PIXELS = 5120*28*28` (~4M) [evaluation/MathVision/run_mathv.py:46-47]().
*   **Symbolic Conversion:** The environment supports `latex2sympy2` for converting LaTeX strings to symbolic math objects, facilitating more accurate answer comparison than raw string matching [evaluation/MathVision/README.md:44]().

### 2.2 Two-Stage Evaluation Logic
The evaluation process uses a hybrid approach to verify correctness:
1.  **Rule-based Extraction:** Initial attempt to parse the answer using regular expressions and symbolic math tools [evaluation/MathVision/README.md:10]().
2.  **LLM-based Judge:** If rules fail, the system employs a judge model (e.g., `gpt-4o`) to extract the final answer from the model's reasoning trace [evaluation/MathVision/README.md:98-114]().

### 2.3 Data Preparation and Inference
The `run_mathv.py` script implements the inference loop using `vLLM` [evaluation/MathVision/run_mathv.py:186-195]().

*   **CoT Prompting:** Supports Chain-of-Thought reasoning via the `--use-cot` flag, which appends `" Let's think step by step."` to the question [evaluation/MathVision/run_mathv.py:145-147]().
*   **Excel Sanitization:** Results are cleaned for Excel compatibility by removing control characters (0x00-0x1F) before saving to `.xlsx` files [evaluation/MathVision/run_mathv.py:27-39]().

### 2.4 Natural Language to Code Entity Space: MathVision
The following diagram maps mathematical reasoning concepts to the specific implementation entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Visual Math Problem"]
        J["Reasoning Chain"]
        K["Mathematical Correctness"]
        L["Category Scoring"]
    end

    subgraph "Code Entity Space (evaluation/MathVision/)"
        I --> M["build_mathv_prompt(line, dump_image_func)"]
        J --> N["run_inference(args) --use-cot"]
        K --> O["eval_single_sample() via GPT-4o"]
        L --> P["MATH_V_acc(results_df)"]
    end

    M -.-> |"run_mathv.py:41"| M
    N -.-> |"run_mathv.py:116"| N
    O -.-> |"eval_utils.py:22"| O
    P -.-> |"eval_utils.py:22"| P
```
**Sources:** [evaluation/MathVision/run_mathv.py:27-210](), [evaluation/MathVision/README.md:5-114]()

---

## 3. Shared Evaluation Configuration

Both pipelines share a common set of generation and vLLM parameters to ensure reproducibility.

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `max_new_tokens` | 32768 | Budget for model generation (crucial for Thinking models) [evaluation/VideoMME/README.md:164](). |
| `presence_penalty` | 1.5 | Used to reduce repetition in long reasoning chains [evaluation/VideoMME/README.md:169](). |
| `gpu_memory_utilization`| 0.9 | Percentage of VRAM allocated to vLLM [evaluation/VideoMME/README.md:159](). |
| `tensor_parallel_size` | auto | Distributed inference across multiple GPUs [evaluation/VideoMME/README.md:158](). |

**Sources:** [evaluation/VideoMME/README.md:157-170](), [evaluation/MathVision/README.md:130-141]()

---

# Page: Object Detection Benchmark

# Object Detection Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/ODinW-13/README.md](evaluation/ODinW-13/README.md)
- [evaluation/ODinW-13/dataset_utils.py](evaluation/ODinW-13/dataset_utils.py)
- [evaluation/ODinW-13/eval_utils.py](evaluation/ODinW-13/eval_utils.py)
- [evaluation/ODinW-13/run_odinw.py](evaluation/ODinW-13/run_odinw.py)

</details>



The Object Detection Benchmark (ODinW-13) evaluation pipeline is designed to assess the zero-shot and grounding capabilities of Qwen-VL models across 13 diverse "Object Detection in the Wild" datasets. This pipeline utilizes **vLLM** for high-speed batch inference and **pycocotools** for standardized COCO-style metric computation.

## Pipeline Architecture

The evaluation follows a two-stage process: **Inference** (generating raw model predictions) and **Evaluation** (parsing results and computing mAP).

### Natural Language Space to Code Entity Space

The following diagram illustrates how high-level benchmark concepts map to specific Python entities and data structures within the repository.

**ODinW Evaluation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Dataset Config"]
        B["Visual Prompting"]
        C["Model Reasoning"]
        D["Detection Metrics"]
    end

    subgraph "Code Entity Space"
        A1["odinw13_config.py"]
        A2["load_odinw_config()"]
        B1["generate_odinw_jobs()"]
        B2["prepare_inputs_for_vllm()"]
        C1["SamplingParams"]
        C2["response_final = response.split('</think>')[-1]"]
        D1["compute_metrics()"]
        D2["COCOeval"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C --> C2
    D --> D1
    D1 --> D2
```
Sources: [evaluation/ODinW-13/dataset_utils.py:69-87](), [evaluation/ODinW-13/run_odinw.py:28-50](), [evaluation/ODinW-13/run_odinw.py:137-137](), [evaluation/ODinW-13/eval_utils.py:66-150]()

## Dataset Configuration

The benchmark requires a specific directory structure and a configuration file named `odinw13_config.py`. This file acts as the registry for the 13 datasets, including their metadata and paths.

### Supported Datasets
The ODinW-13 suite includes:
*   **Aerial/Surveillance**: AerialMaritimeDrone, Pothole, Vehicles OpenImages.
*   **Nature/Biological**: NorthAmerica Mushrooms, Cottontail Rabbits, Raccoon, ShellfishOpenImages.
*   **Human/Daily**: EgoHands, Packages, Pistols, Aquarium, Pascal VOC, Thermal Dogs and People.

### Configuration Structure
The `odinw13_config.py` must define:
1.  `datasets`: A list of dictionaries containing `metainfo` (classes), `data_root`, `ann_file`, and `data_prefix`. [evaluation/ODinW-13/dataset_utils.py:119-127]()
2.  `dataset_prefixes`: A list of dataset names used for indexing. [evaluation/ODinW-13/dataset_utils.py:81-81]()

Sources: [evaluation/ODinW-13/README.md:48-75](), [evaluation/ODinW-13/dataset_utils.py:69-87]()

## Inference Implementation

The inference stage uses the `run_inference` function in `run_odinw.py`. It leverages vLLM's `LLM.generate` for high-throughput processing.

### Data Flow and Transformation
The following diagram describes the transformation of raw image data into model-ready tensors and finally into structured JSONL predictions.

**Inference Data Flow**
```mermaid
sequenceDiagram
    participant D as Data Directory
    participant U as dataset_utils.py
    participant V as vLLM (run_odinw.py)
    participant M as Qwen2.5-VL Model

    D->>U: Provide odinw13_config.py
    U->>U: load_odinw_config()
    U->>U: generate_odinw_jobs()
    Note right of U: Calculate resized_h, resized_w<br/>via smart_resize()
    U->>V: question_list (JSON)
    V->>V: prepare_inputs_for_vllm()
    Note right of V: apply_chat_template<br/>process_vision_info
    V->>M: llm.generate(all_inputs)
    M-->>V: Raw text response
    V->>V: Extract content after </think>
    V->>D: Save odinw_predictions.jsonl
```
Sources: [evaluation/ODinW-13/dataset_utils.py:90-191](), [evaluation/ODinW-13/run_odinw.py:28-50](), [evaluation/ODinW-13/run_odinw.py:121-121](), [evaluation/ODinW-13/run_odinw.py:137-137]()

### Key Functions
*   **`smart_resize`**: Ensures images meet the model's architectural constraints (divisible by factor 28/32) while preserving aspect ratio and staying within token budgets. [evaluation/ODinW-13/dataset_utils.py:25-66]()
*   **`generate_odinw_jobs`**: Iterates through COCO annotations and builds the visual prompts. The prompt format is: `Locate every instance that belongs to the following categories: '{obj_names}'. Report bbox coordinates in JSON format.` [evaluation/ODinW-13/dataset_utils.py:156-156]()
*   **`prepare_inputs_for_vllm`**: Bridges the HuggingFace `processor` with vLLM's multi-modal data format. [evaluation/ODinW-13/run_odinw.py:28-50]()

## Evaluation and Metrics

The evaluation stage parses the JSON strings generated by the model into bounding box coordinates and compares them against ground truth using the COCO API.

### bbox_2d Output Format
The model is expected to output detections in a JSON list format:
`[{"bbox_2d": [x1, y1, x2, y2], "label": "category_name"}, ...]` [evaluation/ODinW-13/README.md:176-176]()

### Metric Computation
The `compute_metrics` function in `eval_utils.py` handles the integration with `pycocotools`.

| Metric | Description |
| :--- | :--- |
| **mAP** | Mean Average Precision at IoU 0.50:0.95 (Primary Metric). |
| **mAP_50** | mAP at Intersection over Union (IoU) threshold 0.50. |
| **mAP_75** | mAP at IoU threshold 0.75 (Strict). |
| **mAP_s/m/l** | mAP for small (<32²), medium, and large (>96²) objects. |

Sources: [evaluation/ODinW-13/eval_utils.py:66-150](), [evaluation/ODinW-13/README.md:207-213]()

### Handling Thinking Models
For "Thinking" model variants (e.g., Qwen2.5-VL-7B-Instruct-Thinking), the model generates internal reasoning steps. The evaluation script handles this by:
1.  Allowing a large `max_new_tokens` (default 32768). [evaluation/ODinW-13/README.md:235-235]()
2.  Using a specific split logic: `response_final = str(response).split("</think>")[-1].strip()`. [evaluation/ODinW-13/run_odinw.py:137-137]()
3.  Adjusting `presence_penalty` to `0.0` to allow the model to freely generate reasoning tokens. [evaluation/ODinW-13/README.md:240-240]()

## Execution Commands

### Inference
To run inference for an instruct model:
```bash
python run_odinw.py infer \
    --model-path /path/to/model \
    --data-dir /path/to/odinw_data \
    --output-file results/odinw_predictions.jsonl
```
Sources: [evaluation/ODinW-13/README.md:89-99]()

### Evaluation
To compute metrics from existing predictions:
```bash
python run_odinw.py eval \
    --data-dir /path/to/odinw_data \
    --input-file results/odinw_predictions.jsonl \
    --output-file results/odinw_eval_results.json
```
Sources: [evaluation/ODinW-13/README.md:118-122]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts used in the Qwen2.5-VL and Qwen3-VL repository.

## Core Architectural Terms

### DeepStack
A multi-level feature fusion mechanism introduced in the Qwen3-VL architecture. It fuses features from multiple levels of the Vision Transformer (ViT) backbone to capture both fine-grained details and high-level semantic information, improving image-text alignment [README.md:52-53]().

### Interleaved-MRoPE
An upgraded Multimodal Rotary Positional Embedding (mRoPE) system. It performs full-frequency allocation over three dimensions: time (T), width (W), and height (H). This robust positional embedding enhances reasoning for long-horizon videos [README.md:50-51]().

### TCHW
The standard tensor format used for vision inputs in the pipeline, representing **T**ime (frames), **C**hannels, **H**eight, and **W**idth [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:207-208]().

### Vision Merger
A component (often an MLP) that projects visual features from the ViT encoder into the language model's input space. In fine-tuning, this is referenced via `model.visual.merger` [qwen-vl-finetune/qwenvl/train/train_qwen.py:75-77]().

---

## Positional Encoding & Indexing

### mRoPE (Multimodal Rotary Positional Embedding)
A 3D positional encoding scheme that allows the model to understand the spatial and temporal relationships of visual tokens. Unlike standard 1D RoPE in LLMs, mRoPE processes three sets of position IDs (T, H, W) [qwen-vl-finetune/qwenvl/data/rope2d.py:133-147]().

### Grid THW
A representation of visual data dimensions after patching and spatial merging. 
*   **T**: Number of temporal patches (frames).
*   **H**: Number of vertical patches.
*   **W**: Number of horizontal patches.
These values are used to calculate the 3D rope indices in functions like `get_rope_index_25` [qwen-vl-finetune/qwenvl/data/rope2d.py:125-132]().

### Text-Timestamp Alignment
A Qwen3-VL specific enhancement that moves beyond T-RoPE (Temporal RoPE). It uses precise, timestamp-grounded event localization (e.g., `<t1>`, `<t2>` tokens) to improve temporal modeling in videos [README.md:54-55](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

### Diagram: Positional Indexing Data Flow
"Mapping Grid THW to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language / Media Space"
        A["Input Video/Image"] --> B["Spatial/Temporal Dimensions"]
    end

    subgraph "Code Entity Space (rope2d.py)"
        B --> C["image_grid_thw / video_grid_thw"]
        C --> D["get_rope_index_3 (Qwen3)"]
        C --> E["get_rope_index_25 (Qwen2.5)"]
        
        D --> F["position_ids (3, Batch, Seq)"]
        E --> F
        
        F --> G["apply_rotary_pos_emb"]
    end
```
**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/data/rope2d.py:125-132](), [qwen-vl-finetune/qwenvl/train/trainer.py:13-23]()

---

## Vision Preprocessing Concepts

### Smart Resize
A logic implemented in `smart_resize` that rescales images while maintaining aspect ratio and ensuring the total pixel count falls within a specific token budget (`min_pixels` to `max_pixels`). It also ensures dimensions are divisible by a specific `factor` (patch size * spatial merge size) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]().

### Smart Nframes
A utility to calculate the optimal number of frames to extract from a video based on target FPS or a fixed frame count, constrained by `min_frames` and `max_frames` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]().

### Spatial Merge Size
A factor (defaulting to 2) used to pool neighboring visual tokens, reducing the sequence length processed by the LLM backbone [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

---

## Agent & Grounding Terms

### 2D Grounding
The model's ability to locate objects in an image and return coordinates. Qwen-VL uses a normalized coordinate system from `[0, 0]` to `[999, 999]` [cookbooks/mobile_agent.ipynb:35-37]().

### Bbox_2d
A specific JSON output format used for OCR and object detection, typically representing a bounding box as `[x1, y1, x2, y2]` in the normalized 1000-unit grid [cookbooks/ocr.ipynb:133-136]().

### Point_2d
A coordinate format used for "click" actions or pointing tasks, represented as `[x, y]` [cookbooks/spatial_understanding.ipynb:104-106]().

### Tool Call (XML Format)
The structured output generated by the model to interact with external tools (e.g., `mobile_use`). It uses `<tool_call>` tags containing a JSON object with `name` and `arguments` [cookbooks/mobile_agent.ipynb:75-79]().

### Diagram: Grounding and Tool Interaction
"From Visual Coordinate to Agent Action"
```mermaid
graph LR
    subgraph "Model Output Space"
        A["Generated Text"] --> B["&lt;tool_call&gt; XML"]
        B --> C["JSON: {'action': 'click', 'coordinate': [447, 81]}"]
    end

    subgraph "Processing Logic (mobile_agent.ipynb)"
        C --> D["rescale_coordinates function"]
        D --> E["Absolute Pixel (Width, Height)"]
    end

    subgraph "Environment Execution"
        E --> F["Mobile/PC GUI Interaction"]
    end
```
**Sources:** [cookbooks/mobile_agent.ipynb:35-37](), [cookbooks/mobile_agent.ipynb:75-79]()

---

## Training & Deployment Jargon

### Data Flattening / Packing
Techniques used during fine-tuning to optimize GPU utilization. **Packing** concatenates multiple short sequences into a single block, while **Flattening** involves specific attention mask adjustments handled by `replace_qwen2_vl_attention_class` [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

### Thinking Model
A reasoning-enhanced version of the model (e.g., `Qwen3-VL-32B-Thinking`) designed to perform complex logical analysis and evidence-based reasoning before providing a final answer [README.md:21](), [README.md:63]().

### FP8 Inference
A high-performance execution mode supported on modern hardware (H100/H200) using 8-bit floating-point precision, significantly reducing memory bandwidth requirements [README.md:65]().

---

## Important File Pointers

| Term | Relevant File | Key Code Entity |
| :--- | :--- | :--- |
| **mRoPE Indexing** | `qwenvl/data/rope2d.py` | `get_rope_index_3` |
| **Vision Resizing** | `vision_process.py` | `smart_resize` |
| **Video Decoding** | `vision_process.py` | `fetch_video_torchcodec` |
| **Fine-tuning Entry** | `train_qwen.py` | `train` |
| **Attention Patch** | `trainer.py` | `flash_attention_forward` |
| **Docker Config** | `docker/Dockerfile-qwen3vl-cu128` | `FROM vllm/vllm-openai` |

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-finetune/qwenvl/data/rope2d.py:5-12](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-98](), [qwen-vl-finetune/qwenvl/train/trainer.py:33-44](), [docker/Dockerfile-qwen3vl-cu128:2]()