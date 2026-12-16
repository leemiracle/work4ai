<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VL · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [TUTORIAL_ja.md](TUTORIAL_ja.md)
- [assets/logo.jpg](assets/logo.jpg)
- [assets/wechat.png](assets/wechat.png)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical introduction to Qwen-VL, a Large Vision Language Model (LVLM) developed by Alibaba Cloud. Qwen-VL is a multimodal extension of the Qwen language model series, designed to process both visual and textual information. The system accepts images, text, and bounding box coordinates as inputs and produces text and bounding box annotations as outputs.

This page covers the core architecture, model variants, and key capabilities of the Qwen-VL system. For detailed usage instructions, see [Getting Started](#3) and for fine-tuning procedures, see [Fine-tuning](#5).

Sources: [README.md:152-159]()

## Model Variants

The Qwen-VL repository includes several model variants with increasing capabilities:

| Model | Description | Parameters | Key Features |
|-------|-------------|------------|--------------|
| Qwen-VL | Base pre-trained model | 7B | Vision-language foundation model |
| Qwen-VL-Chat | Aligned conversation model | 7B | Chat interface, multi-round QA |
| Qwen-VL-Chat-Int4 | Quantized model | 7B (Int4) | Lower memory, faster inference |
| Qwen-VL-Plus | Enhanced visual model | - | Improved detail recognition, high-res images |
| Qwen-VL-Max | Most capable model | - | Advanced visual reasoning, optimal performance |

The base models (Qwen-VL and Qwen-VL-Chat) are open-sourced with code and weights, while Plus and Max variants are currently accessible through web interfaces and APIs.

Sources: [README.md:39-55](), [README.md:169-171]()

## System Architecture

### Core Components

Qwen-VL combines a large language model with a vision encoder connected through a cross-attention mechanism:

```mermaid
flowchart TD
    subgraph "Core Architecture"
        ViT["OpenClip ViT-bigG Vision Encoder"] --> CrossAttn["Cross-Attention Layer"]
        CrossAttn --> Qwen7B["Qwen-7B LLM"]
        
        ViT -->|Image Embeddings| CrossAttn
        CrossAttn -->|Multi-modal Features| Qwen7B
        Qwen7B -->|Text Generation| Output
    end
```

The architecture consists of three primary components:
- **Vision Encoder**: Uses OpenClip ViT-bigG to process images at 448×448 resolution (higher than the 224×224 used by most other LVLMs)
- **Language Model**: Builds on the Qwen-7B language model for text understanding and generation
- **Cross-Attention Layer**: Connects the vision and language components, enabling multimodal reasoning

The model operates at the intersection of vision and language, allowing for complex visual reasoning, image description, and grounding operations.

Sources: [README.md:169-170]()

### Input/Output Processing

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "Tokenizer"
    participant Model as "Qwen-VL Model"
    
    User->>Tokenizer: Image + Text Query
    Tokenizer->>Tokenizer: Process Special Tokens <img>, <box>, <ref>
    Tokenizer->>Model: Tokenized Input
    Model->>Model: Process through Vision Encoder
    Model->>Model: Cross-modal Attention
    Model->>Model: LLM Processing
    Model->>User: Generated Text Response
    Note over Model,User: May include bounding box annotations
```

The system handles several specialized input/output formats:
- **Images**: Embedded using `<img>path/url</img>` format
- **Bounding Boxes**: Represented as `<box>(x1,y1),(x2,y2)</box>` with coordinates normalized to [0, 1000) range
- **References**: Text descriptions for boxes using `<ref>description</ref>`

The tokenizer processes these special formats and the vision encoder converts images into embeddings that can interact with text through the cross-attention mechanism.

Sources: [README.md:693-697](), [README.md:951-954]()

## Key Capabilities

Qwen-VL supports a range of multimodal tasks that differentiate it from text-only models:

```mermaid
mindmap
    root(("Qwen-VL Capabilities"))
        Visual Understanding
            Zero-shot Image Captioning
            Visual Question Answering
            Document Understanding
            Chart/Table Analysis
        Spatial Reasoning
            Object Grounding
            Bounding Box Generation
            Referring Expression Comprehension
        Multilingual Support
            English
            Chinese
            Bilingual OCR
        Advanced Interactions
            Multi-image Processing
            Multi-round Visual Dialog
            Creative Visual Content Generation
```

The model excels particularly in:
1. **Fine-grained recognition** - Enabled by higher resolution (448×448) image processing
2. **Text-in-image understanding** - Superior performance on document QA and text recognition tasks
3. **Object grounding** - Ability to localize objects in images based on textual descriptions
4. **Multi-image reasoning** - Can process and compare multiple images in a single conversation

Sources: [README.md:155-159](), [README.md:197-200]()

## Usage Patterns

```mermaid
flowchart LR
    subgraph "Input Methods"
        ImageInput["Image Input"]
        TextInput["Text Input"]
        MultiImageInput["Multi-Image Input"]
    end
    
    subgraph "Processing Approaches"
        ZeroShot["Zero-shot Inference"]
        Chat["Conversational Mode"]
        FineTuned["Fine-tuned Models"]
    end
    
    subgraph "Output Types"
        TextOutput["Text Generation"]
        BoxOutput["Bounding Box Annotation"]
        VQA["Visual Question Answering"]
        Reasoning["Visual Reasoning"]
    end
    
    ImageInput --> ZeroShot & Chat
    TextInput --> ZeroShot & Chat
    MultiImageInput --> Chat
    
    ZeroShot --> TextOutput & BoxOutput
    Chat --> TextOutput & BoxOutput & VQA & Reasoning
    FineTuned --> TextOutput & BoxOutput & VQA & Reasoning
```

The system can be used through several interfaces:
- **Transformers API**: For direct model loading and inference
- **ModelScope API**: Alternative model loading for users in regions with limited access to HuggingFace
- **Chat Interface**: Interactive conversation with the model, supporting multi-turn dialogues

Basic usage typically involves:
1. Loading the model and tokenizer
2. Preparing inputs with special tokens for images and references
3. Generating outputs through model inference
4. Processing outputs to extract text and bounding box information

Sources: [README.md:668-709](), [README.md:782-828]()

## Deployment and Integration

Qwen-VL can be deployed in various ways to meet different requirements:

```mermaid
flowchart TD
    subgraph "Model Variants"
        Base["Qwen-VL Base"]
        Chat["Qwen-VL-Chat"]
        Int4["Qwen-VL-Chat-Int4"]
    end
    
    subgraph "Deployment Options"
        HF["HuggingFace Transformers"]
        MS["ModelScope"]
        Docker["Docker Containers"]
        API["OpenAI-compatible API"]
        WebUI["Web Demo"]
    end
    
    subgraph "Hardware Configurations"
        GPU["CUDA GPU (24GB+)"]
        QuantGPU["CUDA GPU (12GB+)"]
        CPU["CPU (32GB+)"]
    end
    
    Base --> HF & MS
    Chat --> HF & MS & Docker & API & WebUI
    Int4 --> HF & MS & Docker
    
    HF & MS --> GPU
    Int4 --> QuantGPU
    HF & MS --> CPU
```

Key deployment considerations:
- **Memory Requirements**: Base models require ~24GB VRAM, Int4 quantized version reduces to ~12GB
- **Speed vs Quality**: Int4 quantization offers ~30% faster inference with minimal quality degradation
- **API Compatibility**: Deployable with OpenAI-compatible API for easy integration into existing systems
- **Docker Support**: Containerized deployment with configuration files in the repository

The repository includes Docker configuration files and scripts for web demo deployment, API servers, and quantized model deployment.

Sources: [README.md:843-900]()

## Fine-tuning Capabilities

The system supports multiple fine-tuning approaches to adapt the model to specific domains or tasks:

```mermaid
flowchart LR
    subgraph "Fine-tuning Methods"
        Full["Full-parameter Fine-tuning"]
        LoRA["LoRA Fine-tuning"]
        QLoRA["Q-LoRA Fine-tuning"]
    end
    
    subgraph "Data Preparation"
        JSON["JSON Conversation Format"]
        Images["Image Paths/URLs"]
        Boxes["Bounding Box Annotations"]
    end
    
    subgraph "Optimization"
        DS["DeepSpeed"]
        BF16["BF16 Mixed Precision"]
        FP16["FP16 Mixed Precision"]
        CPU["CPU Offloading"]
    end
    
    JSON --> Full & LoRA & QLoRA
    Images --> Full & LoRA & QLoRA
    Boxes --> Full & LoRA & QLoRA
    
    Full --> DS
    LoRA --> DS
    QLoRA --> DS
    
    DS --> BF16 & FP16
```

Fine-tuning requires preparing data in a specific JSON format that includes conversations with both user and assistant messages. The system supports special tokens for handling images and bounding boxes in the fine-tuning data.

The repository provides shell scripts for different fine-tuning approaches, with options for distributed training using DeepSpeed.

Sources: [README.md:904-962]()

## Performance and Benchmarks

Qwen-VL has been evaluated on multiple benchmarks to assess its capabilities across different tasks:

| Task Category | Benchmarks | Performance |
|---------------|------------|-------------|
| Zero-shot Captioning | NoCaps, Flickr30K | SOTA on Flickr30K |
| General VQA | VQAv2, OK-VQA, GQA | Strong performance across all |
| Text-oriented VQA | TextVQA, DocVQA, ChartQA | Superior to other generalist models |
| Referring Expression | RefCOCO, RefCOCO+, RefCOCOg | SOTA across multiple datasets |
| Alignment Assessment | TouchStone | Best results in both English and Chinese |

The model demonstrates strong capabilities across vision-language tasks, with particular strengths in fine-grained recognition and grounding.

Sources: [README.md:196-200](), [README.md:202-233]()

---

