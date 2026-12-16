# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/minicpm-o-45-framework.pdf](assets/minicpm-o-45-framework.pdf)
- [assets/minicpm-o-45-framework.png](assets/minicpm-o-45-framework.png)
- [assets/minicpm-o-45-radar.png](assets/minicpm-o-45-radar.png)
- [assets/minicpm-v-4dot5-framework.png](assets/minicpm-v-4dot5-framework.png)
- [assets/minicpm_o_45_main_exp_table.png](assets/minicpm_o_45_main_exp_table.png)
- [assets/minicpm_v_and_minicpm_o_title.png](assets/minicpm_v_and_minicpm_o_title.png)
- [assets/minicpmv4_5/MiniCPM-V 4.5-8.26_img.jpeg](assets/minicpmv4_5/MiniCPM-V 4.5-8.26_img.jpeg)
- [assets/minicpmv4_5/en_case1.png](assets/minicpmv4_5/en_case1.png)
- [assets/minicpmv4_5/en_case2.png](assets/minicpmv4_5/en_case2.png)
- [assets/minicpmv4_5/en_case3.jpeg](assets/minicpmv4_5/en_case3.jpeg)
- [assets/radar_minicpm_v45.png](assets/radar_minicpm_v45.png)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



The MiniCPM-V repository provides a series of end-side multimodal large language models (MLLMs) that accept images, videos, text, and audio as inputs and produce text and speech outputs. The repository contains model implementations, training frameworks, inference engines, and deployment tools for research and production use.

The MiniCPM system includes two primary model families:
- **MiniCPM-V**: Vision-language models for image, multi-image, and video understanding.
- **MiniCPM-o**: Omni-modal models that add audio input and speech output capabilities for real-time interaction.

The repository is organized around model implementations (multiple variants), training infrastructure (including LoRA and full parameter fine-tuning), inference engines (transformers, llama.cpp, vLLM, Ollama), and deployment targets (cloud GPUs, mobile devices, CPUs).

Related pages: Training and Fine-tuning ([Training and Fine-tuning](#3)), Deployment and APIs ([Deployment and APIs](#4)), Performance and Benchmarks ([Performance and Benchmarks](#1.3)).

## Repository Structure

The repository is organized into distinct components for models, training, inference, and evaluation.

### Repository Organization

```mermaid
graph TB
    subgraph "Model Definitions"
        V46["openbmb/MiniCPM-V-4.6"] --> V46Arch["Qwen3-1.3B + SigLIP2"]
        V45["openbmb/MiniCPM-V-4.5"] --> V45Arch["Qwen3-8B + SigLIP2-400M"]
        O45["openbmb/MiniCPM-o-4.5"] --> O45Arch["9B Omni-modal Backbone"]
    end
    
    subgraph "Training Code"
        FinetunePath["finetune/"] --> CPMTrainer["CPMTrainer class"]
        FinetunePath --> SupervisedDataset["SupervisedDataset class"]
        LLaMAFactory["LLaMA-Factory integration"] --> FactoryDoc["docs/llamafactory_train_and_infer.md"]
    end
    
    subgraph "Inference Methods"
        AutoModel["AutoModel.from_pretrained"] --> TransformersAPI["model.chat()"]
        LlamaCpp["llama.cpp"] --> GGUF["GGUF format models"]
        VLLMEngine["vLLM"] --> HighThroughput["batch processing"]
        OllamaEngine["Ollama"] --> LocalServe["ollama serve"]
    end
    
    subgraph "Evaluation Scripts"
        EvalPath["vqaeval/"] --> VQAEval["VQA evaluation"]
        EvalPath --> VideoEval["video benchmarks"]
    end
    
    V46 --> FinetunePath
    V45 --> FinetunePath
    O45 --> FinetunePath
    
    CPMTrainer --> AutoModel
    CPMTrainer --> LlamaCpp
    
    AutoModel --> EvalPath
```

**Directory Structure**:
- `finetune/`: Training scripts and dataset processing.
- `vqaeval/`: Evaluation scripts for VQA and document benchmarks.
- `docs/`: Documentation including training guides and API references.

Sources: [README.md:29-35](), [README.md:147-154](), [docs/api.md:1-169]()

### Model Architecture

**MiniCPM-V 4.5/4.6 Data Flow**

```mermaid
graph LR
    ImageInput["Image/Video"] --> VisionEncoder["SigLIP2 Encoder"]
    VisionEncoder --> Resampler["3D-Resampler / LLaVA-UHD v4"]
    Resampler --> LLM["Qwen3 LLM Backbone"]
    TextPrompt["Text Prompt"] --> LLM
    LLM --> TextOutput["Text Response"]
```

**MiniCPM-o 4.5 Omni-modal Flow**

```mermaid
graph TB
    AudioIn["Audio Input"] --> OmniEnc["Omni-modal Encoder"]
    VideoIn["Video Input"] --> OmniEnc
    TextIn["Text Input"] --> OmniEnc
    
    OmniEnc --> FullDuplex["Full-Duplex Processing"]
    
    FullDuplex --> QwenLLM["Omni-LLM Backbone"]
    
    QwenLLM --> TextOut["Text Output"]
    QwenLLM --> SpeechOut["Speech Output"]
```

The **3D-Resampler** in MiniCPM-V 4.5 achieves a 96x compression rate for video tokens, allowing 6 video frames to be jointly compressed into 64 tokens [docs/minicpm_v4dot5_en.md:10-10](). MiniCPM-V 4.6 utilizes **intra-ViT early compression** from LLaVA-UHD v4 to reduce visual encoding cost by over 50% [README.md:32-32](). MiniCPM-o 4.5 supports **full-duplex multimodal live streaming**, enabling the model to see, listen, and speak simultaneously [README.md:34-34]().

Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:10-12](), [docs/minicpm_v4dot5_en.md:29-29]()

## Model Variants

The repository provides multiple model variants with different capabilities and sizes. For details, see [Model Variants and Capabilities](#1.1).

### MiniCPM-V 4.6
**Model ID**: `openbmb/MiniCPM-V-4.6`  
**Parameters**: 1.3B  
The most efficient model in the series, optimized for mobile platforms including iOS, Android, and HarmonyOS. It supports mixed 4x/16x visual token compression [README.md:32-32]().

### MiniCPM-o 4.5
**Model ID**: `openbmb/MiniCPM-o-4_5`  
**Parameters**: 9B  
The most capable omni-modal model, matching Gemini 2.5 Flash in vision, speech, and live streaming capabilities. It features proactive interaction [README.md:34-34]().

### MiniCPM-V 4.5
**Model ID**: `openbmb/MiniCPM-V-4_5`  
**Parameters**: 8B (Qwen3-8B + SigLIP2-400M)  
Focuses on state-of-the-art vision-language capability and efficient long video understanding via a unified 3D-Resampler [docs/minicpm_v4dot5_en.md:5-10]().

### Model Comparison Summary

| Model | Parameters | Primary Modalities | Key Feature |
|-------|-----------|--------------------|-------------|
| **MiniCPM-V 4.6** | 1.3B | Image, Video, Text | Edge-friendly, 1.5x throughput vs Qwen3.5-0.8B |
| **MiniCPM-o 4.5** | 9B | Image, Video, Audio, Text | Full-duplex live streaming, Proactive interaction |
| **MiniCPM-V 4.5** | 8B | Image, Video, Text | 96x video compression, Leading OCR |
| **MiniCPM-V 2.6** | 8B | Image, Video, Text | Multi-image reasoning, 2822 pixels/token |

Sources: [README.md:29-34](), [docs/minicpm_v4dot5_en.md:5-15]()

## Training and Fine-tuning

The repository provides training infrastructure in the `finetune/` directory. For details, see [Training and Fine-tuning](#3).

### Dataset Format
Training data is formatted as JSON/JSONL with conversation structures. The `SupervisedDataset` class handles image preprocessing, slicing, and multi-image support [README_zh.md:62-62]().

### Training Methods
- **LoRA Fine-tuning**: Supported for parameter-efficient adaptation [README_zh.md:69-69]().
- **Full Parameter Training**: Integrated with DeepSpeed ZeRO-2/ZeRO-3 for distributed training.
- **Third-party Frameworks**: Official support in LLaMA-Factory, SWIFT, and Align-Anything [README_zh.md:53-63]().

Sources: [README_zh.md:53-70](), [docs/minicpm_v4dot5_en.md:19-19]()

## Inference and Deployment

The models support multiple backends for high-performance serving. For details, see [Deployment and APIs](#4).

### Deployment Ecosystem
- **Cloud/Server**: Supported by **vLLM**, **SGLang**, and **Transformers** [docs/minicpm_v4dot5_en.md:19-19]().
- **Local/CPU**: Optimized via **llama.cpp** and **Ollama** using GGUF formats [README.md:59-61]().
- **Mobile**: Native iOS, Android, and HarmonyOS deployment with NPU/GPU acceleration [README.md:32-32]().

### Quantization
Models are available in multiple quantized formats to reduce memory footprint:
- **INT4**: Standard GPU quantization.
- **GGUF**: 16 sizes available for llama.cpp.
- **AWQ**: Optimized for vLLM high-throughput serving.

Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:19-19](), [docs/api.md:1-169]()

## Evaluation and Benchmarks

MiniCPM models are evaluated across a wide range of benchmarks. For details, see [Performance and Benchmarks](#1.3).

- **Vision**: MMMU, MMBench, MathVista, MMVet.
- **OCR**: OCRBench (leading performance for 8B models), OmniDocBench.
- **Video**: Video-MME (efficient processing with 3D-Resampler).
- **Omni**: StreamingBench for real-time interaction.

Sources: [docs/minicpm_v4dot5_en.md:8-15](), [README.md:34-34]()

---

# Page: Model Variants and Capabilities

# Model Variants and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/api.md](docs/api.md)
- [docs/minicpm-llama-v-2-5_languages.md](docs/minicpm-llama-v-2-5_languages.md)
- [docs/minicpm_llama3_v2dot5.md](docs/minicpm_llama3_v2dot5.md)
- [docs/minicpm_o2dot6_en.md](docs/minicpm_o2dot6_en.md)
- [docs/minicpm_v2.md](docs/minicpm_v2.md)
- [docs/minicpm_v2dot6_en.md](docs/minicpm_v2dot6_en.md)
- [docs/minicpm_v2dot6_zh.md](docs/minicpm_v2dot6_zh.md)
- [docs/minicpm_v4_en.md](docs/minicpm_v4_en.md)
- [docs/minicpm_v4_zh.md](docs/minicpm_v4_zh.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the MiniCPM model family, detailing each variant's specifications, capabilities, and use cases. It covers the architectural differences, supported modalities, performance characteristics, and guidance for selecting the appropriate model for specific applications.

For information about training and fine-tuning these models, see [Training and Fine-tuning](#3). For deployment options, see [Deployment and APIs](#4). For performance benchmarks, see [Performance and Benchmarks](#1.3).

---

## Model Family Overview

The MiniCPM-V and MiniCPM-o series represent a family of multimodal LLMs optimized for edge deployment and high performance. The lineup ranges from lightweight 1.3B models to powerful 9B parameter variants.

| Model | LLM Backbone | Vision Encoder | Audio Components | Total Params | Key Strengths |
|-------|--------------|----------------|------------------|--------------|---------------|
| **MiniCPM-V 4.6** | Qwen3.5-0.8B | SigLIP2 | None | 1.3B | Ultra-efficient, edge-friendly, 50% reduced visual cost |
| **MiniCPM-o 4.5** | Qwen3-8B | SigLIP2 | Whisper + ChatTTS | 9B | Full-duplex omni-modal, Gemini 2.5 Flash level |
| **MiniCPM-V 4.5** | Qwen3-8B | SigLIP2 | None | 8.7B | Vision-language, high-FPS video, OCR, fast/deep thinking |
| **MiniCPM-o 2.6** | Qwen2.5-7B | SigLip | Whisper + ChatTTS | 8B | Omni-modal (vision+audio+text), voice interaction, streaming |
| **MiniCPM-V 2.6** | Qwen2-7B | SigLip | None | 8B | Vision-language, multi-image, video understanding |
| **MiniCPM-Llama3-V 2.5** | Llama3-8B | SigLip | None | 8B | OCR, multilingual (30+ languages) |

**Sources:** [README.md:32-34](), [README.md:139-154](), [README.md:295-314](), [README_zh.md:30-31]()

---

## Model Evolution Timeline

```mermaid
graph LR
    V20["MiniCPM-V 2.0<br/>Feb 2024<br/>First release"]
    V25["MiniCPM-Llama3-V 2.5<br/>May 2024<br/>Llama3-8B<br/>OCR + Multilingual"]
    V26["MiniCPM-V 2.6<br/>Aug 2024<br/>Qwen2-7B<br/>Multi-image + Video"]
    O26["MiniCPM-o 2.6<br/>Jan 2025<br/>Qwen2.5-7B<br/>Audio I/O"]
    V45["MiniCPM-V 4.5<br/>Aug 2025<br/>Qwen3-8B<br/>96x Video Compression"]
    O45["MiniCPM-o 4.5<br/>Feb 2026<br/>9B Parameter<br/>Full-Duplex Omni"]
    V46["MiniCPM-V 4.6<br/>May 2026<br/>1.3B Parameter<br/>Intra-ViT Compression"]
    
    V20 --> V25
    V25 --> V26
    V26 --> O26
    V26 --> V45
    V45 --> O45
    V45 --> V46
    
    style V46 fill:#e6f2ff
    style O45 fill:#ffe6f2
```

**Evolution Pattern:** The model family progresses through improved LLM backbones (Llama3 → Qwen2 → Qwen3.5), enhanced visual encoders (SigLip → SigLIP2), and expanded modality support. Recent versions emphasize token compression (V 4.6) and full-duplex real-time interaction (o 4.5).

**Sources:** [README.md:32-34](), [README.md:41-45](), [README_zh.md:35-43]()

---

## MiniCPM-V 4.6: The Edge Efficiency Leader

### Overview
`MiniCPM-V 4.6` is the most edge-deployment-friendly model in the series. With only 1.3B parameters, it achieves higher throughput than larger models while maintaining competitive performance.

### Key Features
- **Intra-ViT Early Compression:** Utilizes [LLaVA-UHD v4](https://huggingface.co/papers/2605.08985) techniques to reduce visual encoding computation cost by over 50%.
- **Mixed Compression Rate:** Supports mixed 4x/16x visual token compression for flexible performance-efficiency trade-offs.
- **High Throughput:** Achieves ~1.5x token throughput compared to Qwen3.5-0.8B.
- **Mobile Optimized:** Targeted at iOS, Android, and HarmonyOS platforms.

**Sources:** [README.md:32](), [README_zh.md:30]()

---

## MiniCPM-o 4.5: Full-Duplex Omni-modal

### Overview
`MiniCPM-o 4.5` is a 9B parameter model that supports end-to-end real-time interaction across vision, speech, and text.

### Capabilities
- **Full-Duplex Interaction:** Output streams (speech/text) and real-time input streams (video/audio) do not block each other.
- **Simultaneous Processing:** The model can "see, listen, and speak" simultaneously.
- **Proactive Interaction:** Supports proactive reminders and context-aware interruptions.
- **Performance:** Approaches Gemini 2.5 Flash in vision and speech benchmarks.

**Sources:** [README.md:34](), [README_zh.md:31]()

---

## MiniCPM-V 4.5: High-Density Vision Understanding

### Architecture and Data Flow

```mermaid
graph TB
    subgraph InputProcessing["Input Processing [minicpm_v4dot5_en.md]"]
        IMG["Image Input<br/>up to 1.8M pixels"]
        VID["Video Input<br/>up to 10 FPS"]
        DOC["Document Parsing<br/>OCR Knowledge"]
    end
    
    subgraph ArchitectureLayer["Architecture [minicpm_v4dot5_en.md:29-34]"]
        VENC["SigLIP2-400M<br/>Vision Encoder"]
        RES3D["Unified 3D-Resampler<br/>96x compression"]
    end
    
    subgraph LLMBackbone["LLM Backbone"]
        QWEN3["Qwen3-8B<br/>Language Core"]
        RLHF["Hybrid Fast/Deep Thinking<br/>Multimodal RL"]
    end
    
    IMG --> VENC
    VID --> VENC
    DOC --> VENC
    VENC --> RES3D
    RES3D --> QWEN3
    QWEN3 --> RLHF
```

### Key Capabilities
- **96x Video Compression:** Groups 6 frames (448x448) into 64 tokens using the Unified 3D-Resampler.
- **Hybrid Thinking:** Switchable modes between "Fast Thinking" (efficient) and "Deep Thinking" (complex reasoning).
- **OCR Superiority:** Achieves 897 on OCRBench, surpassing GPT-4o-latest.
- **Document Knowledge:** Uses a unified learning approach for OCR and document knowledge by dynamically corrupting text regions during pre-training.

**Sources:** [docs/minicpm_v4dot5_en.md:5-15](), [docs/minicpm_v4dot5_en.md:29-34]()

---

## MiniCPM-o 2.6: The Omni-modal Foundation

### Omni-modal Architecture

```mermaid
graph TB
    subgraph ModalityEncoders["Encoders [minicpm_o2dot6_en.md:27-29]"]
        SIGLIP["SigLip-400M<br/>Vision"]
        WHISPER["Whisper-medium-300M<br/>Audio"]
    end
    
    subgraph Processing["Processing Mechanisms"]
        TDM["Time-Division Multiplexing<br/>(TDM)"]
        RESAMP["Resampler<br/>Token Compression"]
    end
    
    subgraph LLMCore["LLM Backbone"]
        QWEN25["Qwen2.5-7B"]
        PROMPT["Multimodal System Prompt<br/>(Audio Prompt for Voice)"]
    end
    
    subgraph Decoders["Decoders"]
        CHAT["ChatTTS-200M<br/>Speech Output"]
        TEXT["Text Generator"]
    end
    
    SIGLIP --> RESAMP
    WHISPER --> TDM
    RESAMP --> QWEN25
    TDM --> QWEN25
    PROMPT --> QWEN25
    QWEN25 --> CHAT
    QWEN25 --> TEXT
```

### Capabilities
- **Real-time Speech:** Supports bilingual (EN/CN) conversation with configurable voices and emotion control.
- **StreamingBench:** State-of-the-art performance in real-time video and omni-source understanding.
- **End-to-End Training:** All modality encoders and decoders are connected and trained in an end-to-end fashion using CE loss.

**Sources:** [docs/minicpm_o2dot6_en.md:5-12](), [docs/minicpm_o2dot6_en.md:27-29]()

---

## Model Selection Guide

### Use Case Recommendations

| Use Case | Recommended Model | Reason |
|----------|------------------|---------|
| **Mobile App Integration** | MiniCPM-V 4.6 | 1.3B scale, 50% lower visual cost, high throughput. |
| **Real-time Voice Assistant** | MiniCPM-o 4.5 | Full-duplex interaction, proactive reminders. |
| **Document OCR & Parsing** | MiniCPM-V 4.5 | OCRBench score 897, OmniDocBench PDF parsing. |
| **Long Video Analysis** | MiniCPM-V 4.5 | 96x compression rate via 3D-Resampler. |
| **Multilingual (30+ languages)** | MiniCPM-Llama3-V 2.5 | Strong Llama3 backbone, VisCPM generalization. |
| **Desktop Web Demos** | MiniCPM-V 2.6 | Stable, multi-image support, well-supported by vLLM. |

**Sources:** [README.md:32-34](), [docs/minicpm_v4dot5_en.md:10-15](), [docs/minicpm_o2dot6_en.md:5-16]()

---

## Technical Specifications Summary

### Token Efficiency and Resolution

MiniCPM models utilize a state-of-the-art token density approach, minimizing the tokens required to represent high-resolution images.

| Model | Max Pixels | Token Density (Pixels/Token) | Tokens for 1.8M Pixels |
|-------|------------|-----------------------------|------------------------|
| **MiniCPM-V 4.6** | 1.8M | Variable (Mixed 4x/16x) | Optimized for Edge |
| **MiniCPM-V 4.5** | 1.8M | ~2822 | 640 |
| **MiniCPM-o 2.6** | 1.8M | 2822 | 640 |
| **MiniCPM-V 2.6** | 1.8M | 2822 | 640 |
| **GPT-4o (Ref)** | - | 1088 | ~1600+ |

**Sources:** [README.md:32](), [docs/minicpm_v4dot5_en.md:15](), [docs/minicpm_o2dot6_en.md:20]()

### Supported Modalities

- **Text:** 30+ languages including English, Chinese, German, French, Korean, etc. [docs/minicpm-llama-v-2-5_languages.md:1-176]()
- **Vision:** Single image, multi-image (V 2.6+), and video (V 2.6+). [docs/minicpm_v2dot6_en.md:10-12]()
- **Audio:** Real-time speech input (o 2.6+) and speech output via ChatTTS (o 2.6+). [docs/minicpm_o2dot6_en.md:10-12]()

**Sources:** [README.md:29](), [docs/minicpm_o2dot6_en.md:5]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/minicpm-o-26-framework-v2.png](assets/minicpm-o-26-framework-v2.png)
- [assets/minicpm-o-45-framework.pdf](assets/minicpm-o-45-framework.pdf)
- [assets/minicpm-o-45-framework.png](assets/minicpm-o-45-framework.png)
- [assets/minicpm-o-45-radar.png](assets/minicpm-o-45-radar.png)
- [assets/minicpm_o_45_main_exp_table.png](assets/minicpm_o_45_main_exp_table.png)
- [docs/MiniCPM_o_45_technical_report.pdf](docs/MiniCPM_o_45_technical_report.pdf)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [omnilmm/model/omnilmm.py](omnilmm/model/omnilmm.py)

</details>



This page explains the technical architecture and design principles of the MiniCPM-V and MiniCPM-o model families. It covers the modular components (vision encoders, LLM backbones, resamplers), key architectural innovations (3D-Resampler, Time-Division Multiplexing), and the `OmniLMM` base model implementation.

## Purpose and Scope

The MiniCPM-V repository implements a family of multimodal large language models designed for efficient deployment on end-side devices while achieving state-of-the-art performance. The architecture emphasizes:

- **Modular design**: Separate encoders for vision (SigLIP2, Eva), audio (Whisper), and speech synthesis (ChatTTS) connected to LLM backbones.
- **Token efficiency**: High compression ratios (up to 96x for video) to reduce inference costs.
- **Omni-modal interaction**: Support for real-time full-duplex conversation with streaming video and audio inputs.
- **High Resolution**: Processing up to 1.8 million pixels using the LLaVA-UHD approach.

## Model Family Overview

The MiniCPM series utilizes diverse backbones and encoders to balance performance and efficiency:

| Model | LLM Backbone | Vision Encoder | Audio Encoder | Speech Decoder | Params |
|-------|--------------|----------------|---------------|----------------|--------------|
| **MiniCPM-V 4.6** | Qwen3.5-0.8B | SigLIP2-400M | - | - | 1.3B |
| **MiniCPM-V 4.5** | Qwen3-8B | SigLIP2-400M | - | - | 8.7B |
| **MiniCPM-o 4.5** | Qwen3-8B | SigLIP2-400M | Whisper-medium | ChatTTS | 9B |
| **MiniCPM-o 2.6** | Qwen2.5-7B | SigLip-400M | Whisper-medium | ChatTTS | 8B |
| **MiniCPM-V 2.6** | Qwen2-7B | SigLip-400M | - | - | 8B |

Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:5-10](), [README_zh.md:30-31]()

## Core Architectural Components

### OmniLMM Base Model

The `OmniLMMModel` class serves as a foundational architecture for multimodal integration, extending `MistralModel` to handle vision modules.

```mermaid
graph TD
    subgraph "omnilmm/model/omnilmm.py"
        OmniConfig["OmniLMMConfig<br/>(MistralConfig)"]
        OmniModel["OmniLMMModel<br/>(MistralModel)"]
        CreateVis["create_vision_module()"]
    end

    subgraph "Vision Stack"
        EvaTower["Eva02-ViT<br/>(timm)"]
        ResamplerMod["Resampler<br/>(Cross-Attention)"]
    end

    OmniConfig --> OmniModel
    OmniModel -->|"initialize_vision_modules"| CreateVis
    CreateVis --> EvaTower
    CreateVis --> ResamplerMod
    OmniModel -->|"get_vision_embedding"| ResamplerMod
```

- **Vision Tower**: Uses `eva02_enormous_patch14_clip_224` via `timm.create_model` [omnilmm/model/omnilmm.py:32-37]().
- **Embedding Flow**: `get_vision_embedding` extracts features from the vision tower and passes them through the `Resampler` [omnilmm/model/omnilmm.py:108-121]().
- **Token Replacement**: `get_vllm_embedding` handles the insertion of visual tokens into the text sequence by identifying `<im_patch>`, `<im_start>`, and `<im_end>` tokens [omnilmm/model/omnilmm.py:123-171]().

Sources: [omnilmm/model/omnilmm.py:23-53](), [omnilmm/model/omnilmm.py:56-121]()

### Resampler Mechanism

The `Resampler` is a bridge that compresses dense visual feature maps into a fixed number of tokens.

```mermaid
graph TD
    Features["Vision Encoder Output<br/>(Dense Feature Map)"]
    Queries["Learnable Queries<br/>(config.num_query)"]
    
    subgraph "omnilmm/model/resampler.py"
        ResamplerClass["class Resampler(nn.Module)"]
        Attn["Multihead Attention<br/>(Query=Queries, Key/Value=Features)"]
    end

    Features --> Attn
    Queries --> Attn
    Attn --> Compressed["Compressed Tokens"]
```

- **Implementation**: It utilizes multi-head attention where learnable query embeddings interact with the visual encoder's output [omnilmm/model/omnilmm.py:47-52]().
- **Compression**: In MiniCPM-V 4.5, a unified 3D-Resampler achieves a **96x compression rate** for video tokens [docs/minicpm_v4dot5_en.md:10-12]().

Sources: [omnilmm/model/omnilmm.py:46-53](), [docs/minicpm_v4dot5_en.md:29-30]()

## Key Design Innovations

### 3D-Resampler for Video Understanding

Introduced in MiniCPM-V 4.5, the 3D-Resampler overcomes the efficiency bottleneck in video processing by grouping frames.

- **Temporal Joint Compression**: Up to 6 consecutive 448x448 video frames are jointly compressed into just 64 tokens [docs/minicpm_v4dot5_en.md:10-12]().
- **Unified Encoding**: The same architecture supports single images, multi-images, and video inputs, ensuring knowledge transfer across modalities [docs/minicpm_v4dot5_en.md:29-30]().

Sources: [docs/minicpm_v4dot5_en.md:10-12](), [docs/minicpm_v4dot5_en.md:29-30]()

### Time-Division Multiplexing (TDM)

The TDM approach is central to the "Omni" models (MiniCPM-o), enabling real-time interaction.

```mermaid
graph LR
    Video["Streaming Video"]
    Audio["Streaming Audio"]
    
    subgraph "TDM Processing"
        Slice["Periodic Time Slicing"]
        Mux["Sequential Multiplexing"]
    end
    
    LLM["Unified LLM Backbone"]
    
    Video --> Slice
    Audio --> Slice
    Slice --> Mux
    Mux --> LLM
```

- **Omni-modal Processing**: TDM divides continuous streams into discrete periods and interleaves modality tokens sequentially [README.md:29-30]().
- **Full-Duplex**: This enables the model to "see, listen, and speak" simultaneously without the output stream blocking the input stream [README.md:34]().

Sources: [README.md:29-34](), [README.md:56-57]()

### LLaVA-UHD High-Resolution Architecture

MiniCPM-V models use the LLaVA-UHD approach to handle high-resolution images with any aspect ratio.

- **Intra-ViT Early Compression**: MiniCPM-V 4.6 uses early compression within the ViT to reduce visual encoding costs by over 50% [README.md:32]().
- **Mixed Compression Rates**: Supports 4x/16x visual token compression for flexible performance-efficiency trade-offs [README.md:32]().
- **Pixel Density**: Processes up to 1.8 million pixels (e.g., 1344x1344) while using 4x fewer visual tokens than standard MLLMs [docs/minicpm_v4dot5_en.md:15]().

Sources: [README.md:32](), [docs/minicpm_v4dot5_en.md:15]()

## Thinking Mechanisms

MiniCPM-V 4.5 and 4.6 introduce controllable thinking modes:

- **Fast Thinking**: Optimized for efficient, low-latency usage [docs/minicpm_v4dot5_en.md:12]().
- **Deep Thinking**: Uses multimodal Reinforcement Learning (RL) to enhance complex problem-solving and reasoning skills [docs/minicpm_v4dot5_en.md:33-34]().
- **Switchable**: These modes can be toggled via API (e.g., `MiniCPM-V-4.6-Thinking`) [docs/api.md:24-29]().

Sources: [docs/minicpm_v4dot5_en.md:12-15](), [docs/api.md:24-29]()

---

# Page: Performance and Benchmarks

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/llavabench_compare_3.png](assets/llavabench_compare_3.png)
- [assets/llavabench_compare_phi3.png](assets/llavabench_compare_phi3.png)
- [assets/minicpmo4_5/en_doc.png](assets/minicpmo4_5/en_doc.png)
- [assets/minicpmo4_5/video_play.png](assets/minicpmo4_5/video_play.png)
- [assets/minicpmo4_5/zh_doc.png](assets/minicpmo4_5/zh_doc.png)
- [assets/minicpmv4.6/throughput-zh.png](assets/minicpmv4.6/throughput-zh.png)
- [assets/minicpmv4.6/throughput.png](assets/minicpmv4.6/throughput.png)
- [assets/minicpmv4.6/ttft-zh.png](assets/minicpmv4.6/ttft-zh.png)
- [assets/minicpmv4.6/ttft.png](assets/minicpmv4.6/ttft.png)
- [assets/minicpmv_4_5_evaluation_result.png](assets/minicpmv_4_5_evaluation_result.png)
- [assets/phi3_vision_comparison.jpg](assets/phi3_vision_comparison.jpg)
- [assets/radar_minicpmo4.5.png](assets/radar_minicpmo4.5.png)
- [docs/api.md](docs/api.md)
- [docs/compare_with_phi-3_vision.md](docs/compare_with_phi-3_vision.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



This document covers the performance characteristics, benchmark results, and efficiency metrics for the MiniCPM-V and MiniCPM-o series. It includes detailed comparisons with competing models, memory requirements, throughput measurements, and multilingual capabilities, with a focus on the latest iterations (v4.5 and v4.6).

## Model Performance Comparison

MiniCPM models demonstrate state-of-the-art (SOTA) performance across multiple benchmarks while maintaining significant efficiency advantages over larger models. The evaluation framework encompasses vision-language understanding, reasoning, OCR, and high-FPS video understanding.

### Comparative Analysis Framework

```mermaid
graph TB
    subgraph "Benchmark_Categories"
        A["Vision-Language_Understanding"]
        B["Reasoning_&_Thinking"]
        C["Video_Understanding"]
        D["OCR_&_Document_Parsing"]
    end
    
    subgraph "Evaluation_Targets"
        E["MiniCPM-V_4.6_1.3B"]
        F["MiniCPM-V_4.5_8B"]
        G["MiniCPM-o_4.5_9B"]
        H["Competitors_GPT-4o_Gemini_2.5_Flash"]
    end
    
    subgraph "Code_Entity_Space"
        direction LR
        M1["OpenCompass_Eval"]
        M2["Video-MME"]
        M3["OCRBench"]
        M4["vqaeval_scripts"]
    end
    
    E --> A
    F --> B
    F --> C
    G --> A
    
    A --> M1
    C --> M2
    D --> M3
    A --> M4
```

Sources: [docs/minicpm_v4dot5_en.md:7-15](), [README.md:32-34]()

## SOTA Vision-Language Capability (MiniCPM-V 4.5)

MiniCPM-V 4.5, with 8B parameters, achieves an average score of **77.0 on OpenCompass**, surpassing proprietary models like GPT-4o-latest and Gemini-2.0 Pro. It is currently the most performant MLLM under 30B parameters. [docs/minicpm_v4dot5_en.md:7-9]()

### Video Understanding Efficiency
Powered by a unified **3D-Resampler**, MiniCPM-V 4.5 achieves a **96x compression rate** for video tokens. It can jointly compress 6 video frames (448x448) into just 64 tokens, compared to the ~1,536 tokens required by standard MLLMs. [docs/minicpm_v4dot5_en.md:10-10](), [docs/minicpm_v4dot5_en.md:29-29]()

| Model | Size | Video-MME Avg Score | Total Inference Time | GPU Memory |
| :--- | :--- | :--- | :--- | :--- |
| Qwen2.5-VL-7B-Instruct | 8.3B | 71.6 | 3h | 60G |
| GLM-4.1V-9B-Thinking | 10.3B | **73.6** | 2.63h | 32G |
| **MiniCPM-V 4.5** | 8.7B | 73.5 | **0.26h** | **28G** |

Sources: [docs/minicpm_v4dot5_zh.md:82-118]()

## Efficiency and Throughput (MiniCPM-V 4.6)

MiniCPM-V 4.6 (1.3B) focuses on edge deployment. It utilizes **intra-ViT early compression** from LLaVA-UHD v4, reducing visual encoding costs by over 50%. [README.md:32-32]()

### Throughput vs. Competitors
MiniCPM-V 4.6 demonstrates superior efficiency compared to smaller models like Qwen3.5-0.8B, achieving approximately **1.5x token throughput**. [README.md:32-32](), [README.md:42-42]()

```mermaid
graph LR
    subgraph "Inference_Pipeline_Optimization"
        direction TB
        A["Input_Image/Video"]
        B["ViT_Encoder_SigLIP2"]
        C["Intra-ViT_Compression"]
        D["Mixed_4x/16x_Resampler"]
        E["LLM_Backbone_Qwen3"]
    end
    
    subgraph "Metrics_Code_Entities"
        F["Token_Throughput_tokens/s"]
        G["TTFT_Time_to_First_Token"]
    end
    
    C -->|Reduce_Cost_50%| B
    D -->|Token_Compression| E
    E --> F
    E --> G
```

Sources: [README.md:32-32](), [assets/minicpmv4.6/throughput.png](), [assets/minicpmv4.6/ttft.png]()

## Multilingual and OCR Performance

### OCR and Document Parsing
MiniCPM-V 4.5 achieves leading performance on **OCRBench**, surpassing GPT-4o-latest and Gemini 2.5. It also provides SOTA PDF parsing via **OmniDocBench**. [docs/minicpm_v4dot5_en.md:14-15]()

### Multilingual Capabilities
The series supports over **30 languages**. In LLaVA Bench evaluations, MiniCPM-Llama3-V 2.5 consistently outperformed Phi-3-vision-128K-Instruct in multilingual reasoning and conversation. [docs/minicpm_v4dot5_en.md:15-15](), [docs/compare_with_phi-3_vision.md:14-19]()

| Benchmark | MiniCPM-Llama3-V 2.5 | Phi-3-vision-128K |
| :--- | :--- | :--- |
| LLaVA Bench (Multilingual) | **Higher Accuracy** | Baseline |
| OCRBench | **SOTA** | Competitive |
| MMHal-Bench (Hallucination) | **Superior to GPT-4o** | - |

Sources: [docs/compare_with_phi-3_vision.md:1-28](), [docs/minicpm_v4dot5_en.md:14-15]()

## Hardware Requirements and Quantization

MiniCPM models are optimized for consumer-grade hardware. With **int4 quantization**, MiniCPM-Llama3-V 2.5 can perform smooth inference with only **8GB of GPU memory**. [docs/compare_with_phi-3_vision.md:4-6]()

| Model Version | Parameters | Precision | GPU Memory (Inference) |
| :--- | :--- | :--- | :--- |
| MiniCPM-V 4.6 | 1.3B | BF16 | ~4GB |
| MiniCPM-V 4.5 | 8B | BF16 | ~18-20GB |
| MiniCPM-V 4.5 | 8B | int4 | ~8-10GB |
| MiniCPM-o 4.5 | 9B | BF16 | ~20GB+ |

Sources: [docs/compare_with_phi-3_vision.md:4-6](), [docs/minicpm_v4dot5_zh.md:115-115](), [README.md:32-34]()

## Evaluation Methodology

Benchmarks are conducted using standard evaluation toolkits:
1.  **OpenCompass**: Comprehensive evaluation across 8 popular benchmarks. [docs/minicpm_v4dot5_en.md:8-8]()
2.  **Video-MME**: Evaluation of long video and high-FPS understanding. [docs/minicpm_v4dot5_en.md:10-10]()
3.  **LLaVA Bench**: Multilingual dialogue and reasoning. [docs/compare_with_phi-3_vision.md:17-19]()
4.  **RLAIF-V / MMHal-Bench**: Reliability and hallucination reduction metrics. [docs/minicpm_v4dot5_en.md:15-15]()

Sources: [docs/minicpm_v4dot5_en.md:1-35](), [docs/compare_with_phi-3_vision.md:1-28]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [requirements.txt](requirements.txt)

</details>



This document provides quick-start instructions for performing inference with MiniCPM-V and MiniCPM-o models. It covers environment setup, basic single-GPU inference patterns, and multi-GPU inference for users with limited VRAM. For training and fine-tuning, see [Training and Fine-tuning](#3). For production deployment and API serving, see [Deployment and APIs](#4).

---

## Quick Start Overview

The typical inference workflow consists of three steps:

```mermaid
graph LR
    A["Install Dependencies"] --> B["Load Model"]
    B --> C["Run Inference"]
    
    C --> D["model.chat()"]
    C --> E["Multi-turn Context"]
    C --> F["Multi-modal Input"]
```

**Inference Entry Points**

```mermaid
graph TB
    subgraph "Code Entry Points"
        AUTO["AutoModel.from_pretrained()"]
        CHAT["MiniCPMVChat class<br/>chat.py"]
        TRANS["transformers.AutoModel"]
    end
    
    subgraph "Model Classes"
        V26["MiniCPMV2_6<br/>chat.py:186-257"]
        V25["MiniCPMV2_5<br/>chat.py:163-184"]
        VCHAT["MiniCPMVChat<br/>chat.py:259-275"]
    end
    
    subgraph "Inference Methods"
        CHATM["model.chat()<br/>Image + Text → Text"]
        CTX["context parameter<br/>Multi-turn tracking"]
    end
    
    AUTO --> V26
    AUTO --> V25
    CHAT --> VCHAT
    TRANS --> AUTO
    
    VCHAT --> V26
    VCHAT --> V25
    
    V26 --> CHATM
    V25 --> CHATM
    
    CHATM --> CTX
```

Sources: [chat.py:139-275](), [README.md:120-130]()

---

## Installation and Dependencies

### Core Requirements

Install the essential packages for inference. The repository provides a standard `requirements.txt` [requirements.txt:1-36]() for environment setup.

```bash
pip install torch==2.1.2 torchvision==0.16.2
pip install transformers==4.40.0
pip install Pillow==10.1.0
pip install accelerate==0.30.1
pip install timm==0.9.10
```

For specific model versions, additional dependencies may be required:

| Model | Additional Packages | Notes |
|-------|-------------------|-------|
| MiniCPM-V 4.5 | `decord` (video) | Video understanding support [requirements.txt:35]() |
| MiniCPM-o 4.5 | `decord`, audio packages | Omni-modal (audio + video) [README.md:34]() |
| All models | `flash_attn` (optional) | Faster attention, requires CUDA [requirements.txt:28]() |

**Complete Dependency Installation**

```bash
# Clone repository
git clone https://github.com/OpenBMB/MiniCPM-V.git
cd MiniCPM-V

# Install from requirements.txt
pip install -r requirements.txt

# Optional: Flash Attention 2 for performance
pip install flash_attn==2.3.4  # Requires CUDA toolkit
```

**Dependency Resolution Diagram**

```mermaid
graph TD
    BASE["Base Dependencies<br/>requirements.txt:1-31"]
    
    TORCH["torch==2.1.2<br/>requirements.txt:20"]
    TRANS["transformers==4.40.0<br/>requirements.txt:24"]
    ACC["accelerate==0.30.1<br/>requirements.txt:30"]
    PIL["Pillow==10.1.0<br/>requirements.txt:14"]
    TIMM["timm==0.9.10<br/>requirements.txt:19"]
    
    OPT["Optional Dependencies"]
    FLASH["flash_attn<br/>requirements.txt:28"]
    DECORD["decord<br/>requirements.txt:35"]
    
    BASE --> TORCH
    BASE --> TRANS
    BASE --> ACC
    BASE --> PIL
    BASE --> TIMM
    
    OPT --> FLASH
    OPT --> DECORD
    
    FLASH -.->|"Faster inference"| TRANS
    DECORD -.->|"Video support"| BASE
```

Sources: [requirements.txt:1-36](), [README.md:120-130]()

---

## Basic Inference

### Loading Models

Models are loaded using the Transformers `AutoModel` API. The repository provides wrapper classes in [chat.py:139-275]() for convenient access to different versions like `MiniCPMV2_6` [chat.py:186-187]() and `MiniCPMV2_5` [chat.py:163-164]().

**Model Loading Pattern**

```mermaid
graph LR
    subgraph "Model Identifiers"
        HF["HuggingFace Hub<br/>openbmb/MiniCPM-V-4_6<br/>openbmb/MiniCPM-o-4_5<br/>openbmb/MiniCPM-V-2_6"]
        LOCAL["Local Path<br/>/path/to/model"]
    end
    
    subgraph "Loading Code"
        FROM["AutoModel.from_pretrained()<br/>trust_remote_code=True<br/>torch_dtype=torch.bfloat16"]
        WRAPPER["MiniCPMVChat(model_path)<br/>chat.py:259-275"]
    end
    
    subgraph "Model Instance"
        INST["model.eval().cuda()<br/>Ready for inference"]
    end
    
    HF --> FROM
    LOCAL --> FROM
    HF --> WRAPPER
    LOCAL --> WRAPPER
    
    FROM --> INST
    WRAPPER --> INST
```

**Loading MiniCPM-V 2.6 (8B)**

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_path = 'openbmb/MiniCPM-V-2_6'

# Load model and tokenizer
model = AutoModel.from_pretrained(
    model_path, 
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
)
model = model.eval().cuda() # chat.py:143

tokenizer = AutoTokenizer.from_pretrained(
    model_path, 
    trust_remote_code=True
)
```

For details, see [Basic Inference](#2.2).

### Running Chat Inference

The `model.chat()` method is the primary inference interface. It accepts images and conversation history in a structured format [chat.py:153-160]().

**Chat Method Signature**

```mermaid
graph TB
    CHAT["model.chat()"]
    
    subgraph "Input Parameters"
        IMG["image: PIL.Image or None<br/>Single image input"]
        MSGS["msgs: List[Dict]<br/>Conversation format"]
        TOK["tokenizer: AutoTokenizer"]
        SAMP["sampling: bool = True<br/>temperature: float = 0.7"]
    end
    
    subgraph "Message Format"
        MSG1["{'role': 'user',<br/>'content': 'text or [mixed]'}"]
        MSG2["{'role': 'assistant',<br/>'content': 'response'}"]
    end
    
    OUTPUT["Returns: str<br/>Model response text"]
    
    IMG --> CHAT
    MSGS --> CHAT
    TOK --> CHAT
    SAMP --> CHAT
    
    MSG1 --> MSGS
    MSG2 --> MSGS
    
    CHAT --> OUTPUT
```

**Single Image Example**

```python
from PIL import Image

# Load image
image = Image.open('example.jpg').convert('RGB')

# Prepare conversation
msgs = [{'role': 'user', 'content': 'Describe this image in detail.'}]

# Generate response
response = model.chat(
    image=image,
    msgs=msgs,
    tokenizer=tokenizer,
    sampling=True,
    temperature=0.7
)
```

Sources: [chat.py:145-161](), [chat.py:169-184](), [README.md:850-950]()

---

## Multi-GPU Inference

For systems with multiple GPUs but limited per-GPU VRAM, the model can be distributed using `accelerate` [chat.py:190-219]().

### Device Mapping Strategy

The `MiniCPMV2_6` class supports a `multi_gpus` flag [chat.py:187]() which triggers `load_checkpoint_and_dispatch` [chat.py:214-219]().

**Device Placement Constraints**

```mermaid
graph TD
    subgraph "Must Be Co-located"
        SAME["Same Device Requirements"]
        EMB["llm.model.embed_tokens"]
        HEAD["llm.lm_head"]
        VIS["vpm (vision encoder)"]
        RES["resampler"]
    end
    
    subgraph "Distributable"
        LAYERS["llm.model.layers.0-27"]
    end
    
    subgraph "Atomic Modules"
        ATOMIC["no_split_module_classes<br/>chat.py:210"]
        SIGLIP["SiglipVisionTransformer"]
        QWEN["Qwen2DecoderLayer"]
    end
    
    SAME --> EMB
    SAME --> HEAD
    SAME --> VIS
    SAME --> RES
    
    LAYERS -.->|"Split across GPUs"| SAME
```

**Multi-GPU Usage**

```python
from chat import MiniCPMV2_6

# Enable multi-GPU mode
model = MiniCPMV2_6(
    model_path='openbmb/MiniCPM-V-2_6',
    multi_gpus=True # chat.py:190
)
```

For details, see [Multi-GPU Inference](#2.3).

Sources: [chat.py:186-221](), [README_zh.md:68]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [finetune/requirements.txt](finetune/requirements.txt)
- [requirements.txt](requirements.txt)
- [requirements_o2.6.txt](requirements_o2.6.txt)
- [web_demos/minicpm-o_2.6/model_server.py](web_demos/minicpm-o_2.6/model_server.py)

</details>



This page documents the installation process and dependency management for the MiniCPM-V repository. It covers the required Python packages, environment setup, and hardware prerequisites for different use cases including inference, training, and deployment.

For information about training configuration and distributed training setup, see [Distributed Training with DeepSpeed](). For deployment-specific installation, see [Deployment Options Overview]().

## Overview

The repository provides three distinct requirements files tailored to different operational modes. The dependencies vary significantly based on whether you are performing basic inference, training models, or deploying the MiniCPM-o 2.6 omni-modal variant.

```mermaid
graph TB
    subgraph "Requirements Files"
        REQ_BASE["requirements.txt<br/>Basic Inference"]
        REQ_O26["requirements_o2.6.txt<br/>MiniCPM-o 2.6"]
        REQ_FINETUNE["finetune/requirements.txt<br/>Training & Fine-tuning"]
    end
    
    subgraph "Use Cases"
        INFERENCE["Basic Inference<br/>MiniCPM-V 2.6, 4.5"]
        OMNI["Omni-modal Inference<br/>Audio + Vision + Text"]
        TRAINING["Model Training<br/>LoRA/Full Fine-tuning"]
    end
    
    subgraph "Key Dependencies"
        TORCH["torch==2.1.2 / 2.3.1"]
        TRANSFORMERS["transformers==4.40.0 / 4.44.2"]
        ACCELERATE["accelerate==0.30.1 / 1.2.1"]
        DEEPSPEED["deepspeed"]
        AUDIO_LIBS["torchaudio<br/>librosa<br/>soundfile"]
        FLASH_ATTN["flash-attn"]
    end
    
    REQ_BASE --> INFERENCE
    REQ_O26 --> OMNI
    REQ_FINETUNE --> TRAINING
    
    INFERENCE --> TORCH
    INFERENCE --> TRANSFORMERS
    INFERENCE --> ACCELERATE
    
    OMNI --> AUDIO_LIBS
    OMNI --> TRANSFORMERS
    
    TRAINING --> DEEPSPEED
    TRAINING --> FLASH_ATTN
    TRAINING --> ACCELERATE
```

**Dependencies Structure: Relationship between requirements files and operational modes**

Sources: [requirements.txt:1-36](), [requirements_o2.6.txt:1-24](), [finetune/requirements.txt:1-48]()

## Core Dependencies

### Essential Packages

The following table lists the core dependencies required across all operational modes:

| Package | Version (Inference) | Version (MiniCPM-o 2.6) | Version (Training) | Purpose |
|---------|--------------------|-----------------------|-------------------|---------|
| `torch` | 2.1.2 | 2.3.1 | 2.2.0 | Core tensor operations, GPU acceleration |
| `torchvision` | 0.16.2 | 0.18.1 | 0.17.0 | Vision preprocessing utilities |
| `transformers` | 4.40.0 | 4.44.2 | 4.51.2 | HuggingFace model loading and tokenization |
| `accelerate` | 0.30.1 | 1.2.1 | 0.30.1 | Multi-GPU inference and distributed training |
| `timm` | 0.9.10 | 0.9.10 | 0.9.10 | Vision model components |
| `Pillow` | 10.1.0 | 10.1.0 | 10.1.0 | Image loading and processing |
| `einops` | 0.7.0 | - | 0.8.0 | Tensor shape manipulation |

Sources: [requirements.txt:14-30](), [requirements_o2.6.txt:1-13](), [finetune/requirements.txt:14-30]()

### Vision and Multimodal Dependencies

```mermaid
graph LR
    subgraph "Image Processing Pipeline"
        PIL["Pillow==10.1.0<br/>Image.open()"]
        OPENCV["opencv_python_headless<br/>==4.5.5.64"]
        TIMM["timm==0.9.10<br/>Vision encoders"]
    end
    
    subgraph "Video Processing"
        DECORD["decord<br/>Video frame extraction"]
        MOVIEPY["moviepy<br/>Video manipulation"]
    end
    
    subgraph "Model Components"
        SIGLIP["SigLIP Vision Encoder"]
        RESAMPLER["Resampler Module"]
        QWEN["Qwen2/3 LLM Backbone"]
    end
    
    PIL --> SIGLIP
    TIMM --> SIGLIP
    DECORD --> RESAMPLER
    SIGLIP --> RESAMPLER
    RESAMPLER --> QWEN
```

**Image and Video Processing Dependencies: How packages map to model components**

Sources: [requirements.txt:12-35](), [requirements_o2.6.txt:13-14](), [chat.py:4-8]()

### MiniCPM-o 2.6 Audio Dependencies

For the omni-modal MiniCPM-o 2.6 variant, additional audio processing libraries are required:

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `torchaudio` | 2.3.1 | Audio tensor operations | Audio encoding |
| `librosa` | 0.9.0 | Audio loading, resampling | [web_demos/minicpm-o_2.6/model_server.py:9]() |
| `soundfile` | 0.12.1 | WAV file I/O | [web_demos/minicpm-o_2.6/model_server.py:10]() |
| `vocos` | 0.1.0 | Neural vocoder | TTS generation |
| `vector-quantize-pytorch` | 1.18.5 | Audio tokenization | ChatTTS component |

Sources: [requirements_o2.6.txt:2-12](), [web_demos/minicpm-o_2.6/model_server.py:9-10]()

## Inference-Only Setup

### Basic Installation

For basic inference with MiniCPM-V 2.6 or 4.5 models:

```bash
pip install -r requirements.txt
```

This installs the minimal dependency set required for the `MiniCPMVChat` class and basic model inference.

### Key Components Installed

```mermaid
graph TB
    subgraph "AutoModel Loading"
        TRANSFORMERS_LIB["transformers.AutoModel"]
        TOKENIZER["transformers.AutoTokenizer"]
        TRUST_REMOTE["trust_remote_code=True"]
    end
    
    subgraph "Inference Classes"
        CHAT_BASE["chat.py:<br/>MiniCPMVChat"]
        MINICPM_V26["chat.py:<br/>MiniCPMV2_6"]
        MINICPM_V25["chat.py:<br/>MiniCPMV2_5"]
        OMNILMM_12B["chat.py:<br/>OmniLMM12B"]
    end
    
    subgraph "Multi-GPU Support"
        ACCELERATE_LIB["accelerate"]
        LOAD_CKPT["load_checkpoint_and_dispatch"]
        DEVICE_MAP["device_map='auto'"]
    end
    
    TRANSFORMERS_LIB --> CHAT_BASE
    TOKENIZER --> CHAT_BASE
    CHAT_BASE --> MINICPM_V26
    CHAT_BASE --> MINICPM_V25
    CHAT_BASE --> OMNILMM_12B
    
    ACCELERATE_LIB --> LOAD_CKPT
    LOAD_CKPT --> MINICPM_V26
    LOAD_CKPT --> OMNILMM_12B
```

**Inference Dependency Graph: Mapping packages to chat.py classes**

Sources: [chat.py:7-8](), [chat.py:86-131](), [chat.py:139-271](), [requirements.txt:24-30]()

### Optional Performance Dependencies

The following dependencies are commented out by default but can be installed for improved performance:

- `xformers==0.0.22.post7` - Memory-efficient attention mechanisms
- `flash_attn==2.3.4` - Flash Attention 2 for faster inference

These are referenced in [requirements.txt:27-28]() as commented lines. To enable:

```bash
pip install xformers==0.0.22.post7
pip install flash_attn==2.3.4
```

Sources: [requirements.txt:27-28]()

## MiniCPM-o 2.6 Setup

For the omni-modal model with audio input/output capabilities:

```bash
pip install -r requirements_o2.6.txt
```

### Additional Web Demo Dependencies

The MiniCPM-o 2.6 web demo server requires additional packages:

| Package | Version | Purpose | Used In |
|---------|---------|---------|---------|
| `fastapi` | - | REST API framework | [web_demos/minicpm-o_2.6/model_server.py:19]() |
| `uvicorn` | - | ASGI server | [web_demos/minicpm-o_2.6/model_server.py:18]() |
| `aiofiles` | 23.2.1 | Async file operations | [web_demos/minicpm-o_2.6/model_server.py:8]() |
| `gradio` | 4.44.1 | Web UI framework | Demo interfaces |
| `pydantic` | 2.10.6 | Data validation | Request/response models |
| `onnxruntime` | 1.20.1 | VAD model inference | Voice activity detection |

Sources: [requirements_o2.6.txt:16-23](), [web_demos/minicpm-o_2.6/model_server.py:1-24]()

### Model Server Import Dependencies

The `model_server.py` imports demonstrate the complete dependency chain:

```python
# Core ML frameworks
torch, transformers.AutoModel, transformers.AutoTokenizer, transformers.AutoProcessor

# Audio processing
librosa, soundfile, wave, numpy

# Web framework
fastapi, uvicorn

# Async operations
asyncio, aiofiles

# Custom modules
vad_utils (VAD functionality)
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:1-24]()

## Training and Fine-tuning Setup

### Installation

For training and fine-tuning capabilities:

```bash
cd finetune
pip install -r requirements.txt
```

### Training-Specific Dependencies

```mermaid
graph TB
    subgraph "Distributed Training"
        DEEPSPEED["deepspeed<br/>ZeRO optimization"]
        PEFT["peft==0.14.0<br/>LoRA implementation"]
        NINJA["ninja==1.11.1.1<br/>C++ compilation"]
    end
    
    subgraph "Optimization"
        FLASH_ATTN_TRAIN["flash-attn<br/>Efficient attention"]
        GRADIENT_CKPT["Gradient checkpointing<br/>via transformers"]
    end
    
    subgraph "Monitoring"
        TENSORBOARD["tensorboard<br/>Training logs"]
        GRADIO_TRAIN["gradio<br/>Training UI"]
    end
    
    subgraph "Training Components"
        CPM_TRAINER["CPMTrainer class"]
        LORA_CONFIG["LoraConfig"]
        DS_CONFIG["DeepSpeed config files"]
    end
    
    DEEPSPEED --> CPM_TRAINER
    PEFT --> LORA_CONFIG
    LORA_CONFIG --> CPM_TRAINER
    DEEPSPEED --> DS_CONFIG
    DS_CONFIG --> CPM_TRAINER
    
    FLASH_ATTN_TRAIN --> CPM_TRAINER
    GRADIENT_CKPT --> CPM_TRAINER
    TENSORBOARD --> CPM_TRAINER
```

**Training Dependencies: How packages enable training infrastructure**

Sources: [finetune/requirements.txt:36-47]()

### Key Training Packages

| Package | Version | Purpose | Critical For |
|---------|---------|---------|-------------|
| `deepspeed` | - | Distributed training, ZeRO optimization | Multi-GPU training |
| `peft` | 0.14.0 | Parameter-Efficient Fine-Tuning (LoRA) | LoRA adapters |
| `flash-attn` | - | Flash Attention 2 implementation | Memory efficiency |
| `tensorboard` | - | Training metrics visualization | Monitoring |
| `ninja` | 1.11.1.1 | Fast C++ compilation | Building extensions |

Sources: [finetune/requirements.txt:37-46]()

### Audio Training Support

For training models with audio modalities:

```python
# Audio processing for training
librosa==0.9.0         # Audio loading and preprocessing
soundfile==0.12.1      # WAV file I/O
vector-quantize-pytorch==1.18.5  # Audio token quantization
vocos==0.1.0          # Neural vocoder for TTS
moviepy                # Video with audio track processing
```

Sources: [finetune/requirements.txt:40-47]()

## Hardware Requirements

### GPU Memory Requirements

| Configuration | Minimum VRAM | Recommended Setup | Use Case |
|--------------|--------------|-------------------|----------|
| Inference (FP16) | 19 GB | Single A100 40GB | Full precision inference |
| Inference (int4) | 8 GB | RTX 3090/4090 | Quantized inference |
| Multi-GPU Inference | 10 GB per GPU | 2x RTX 3090 | Distributed inference |
| LoRA Training | 13-14 GB per GPU | 2x A100 40GB | Parameter-efficient training |
| Full Training | 40 GB per GPU | 4x A100 80GB | Full parameter tuning |

Sources: [chat.py:189-219]()

### CPU Requirements

For CPU inference using `llama.cpp` or `Ollama`, no GPU is required, but performance will be significantly slower. This is covered in [CPU and Edge Deployment]().

## Installation Steps

### Step 1: Environment Setup

Create a clean Python environment:

```bash
conda create -n minicpm python=3.10
conda activate minicpm
```

### Step 2: Install PyTorch

Install PyTorch with CUDA support (adjust CUDA version as needed):

```bash
# For CUDA 11.8
pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch==2.3.1 torchvision==0.18.1 --index-url https://download.pytorch.org/whl/cu121
```

### Step 3: Install Base Requirements

For basic inference:

```bash
pip install -r requirements.txt
```

For MiniCPM-o 2.6:

```bash
pip install -r requirements_o2.6.txt
```

For training:

```bash
cd finetune
pip install -r requirements.txt
```

### Step 4: Install ModelScope Studio (Optional)

Both requirements files include a custom wheel from OSS:

```bash
pip install http://thunlp.oss-cn-qingdao.aliyuncs.com/multi_modal/never_delete/modelscope_studio-0.4.0.9-py3-none-any.whl
```

This package provides the `modelscope_studio` module for enhanced Gradio integration.

Sources: [requirements.txt:34](), [requirements_o2.6.txt:22](), [finetune/requirements.txt:34]()

### Step 5: Verify Installation

Test the installation:

```python
import torch
import transformers
from transformers import AutoModel, AutoTokenizer

print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Transformers: {transformers.__version__}")
```

## Dependency Compatibility Matrix

### PyTorch and Transformers Compatibility

| PyTorch Version | Transformers Version | Use Case | Compatible |
|----------------|---------------------|----------|-----------|
| 2.1.2 | 4.40.0 | Inference (V 2.6, 4.5) | ✓ |
| 2.3.1 | 4.44.2 | MiniCPM-o 2.6 | ✓ |
| 2.2.0 | 4.51.2 | Training | ✓ |
| 2.1.2 | 4.51.2 | Training (alternative) | ✓ |

### Attention Implementation Compatibility

The codebase uses different attention implementations based on availability:

```python
# From chat.py - SDPA attention for MiniCPMV2_6
self.model = AutoModel.from_pretrained(
    model_path, 
    trust_remote_code=True,
    attn_implementation='sdpa',  # Scaled Dot Product Attention
    torch_dtype=torch.bfloat16
)
```

```python
# From model_server.py - SDPA for MiniCPM-o 2.6
self.minicpmo_model = AutoModel.from_pretrained(
    self.minicpmo_model_path, 
    trust_remote_code=True, 
    torch_dtype=self.target_dtype, 
    attn_implementation='sdpa'
)
```

Sources: [chat.py:194](), [chat.py:218](), [web_demos/minicpm-o_2.6/model_server.py:96]()

## Common Installation Issues

### Missing C++ Compiler for Ninja

If `ninja` installation fails, ensure you have a C++ compiler:

```bash
# Ubuntu/Debian
sudo apt-get install build-essential

# CentOS/RHEL
sudo yum groupinstall "Development Tools"
```

### Flash Attention Build Failures

Flash Attention requires CUDA and a compatible GPU architecture:

```bash
# Check CUDA version
nvcc --version

# Ensure compute capability >= 7.0 (V100, A100, RTX 20xx+)
```

### Decord Installation Issues

If `decord` fails to install, try installing from conda-forge:

```bash
conda install -c conda-forge decord
```

Sources: [requirements.txt:35](), [requirements_o2.6.txt:13](), [finetune/requirements.txt:35]()

## Next Steps

After completing the installation:

- For basic inference usage, see [Basic Inference]()
- For multi-GPU setup, see [Multi-GPU Inference]()
- For training setup, see [Dataset Preparation]() and [Training with CPMTrainer]()
- For deployment options, see [Deployment Options Overview]()

---

# Page: Basic Inference

# Basic Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/api.md](docs/api.md)
- [docs/best_practice_summary.md](docs/best_practice_summary.md)
- [docs/best_practice_summary_zh.md](docs/best_practice_summary_zh.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [requirements.txt](requirements.txt)

</details>



This document covers performing basic inference with MiniCPM models using the standard Python API and chat interface. It focuses on single-GPU inference scenarios for text, image, and multimodal inputs.

## Model Architecture Overview

The MiniCPM codebase supports multiple model variants through a unified inference interface. The primary entry point is the `MiniCPMVChat` class which automatically selects the appropriate model implementation based on the model path.

### Code-to-System Mapping
The following diagram maps high-level model names to their specific implementation classes and initialization functions.

```mermaid
graph TB
    subgraph "Model Implementations"
        A["MiniCPMV"]
        B["MiniCPMV2_5"] 
        C["MiniCPMV2_6"]
        D["OmniLMM12B"]
    end
    
    subgraph "Unified Interface"
        E["MiniCPMVChat"]
    end
    
    subgraph "Core Initialization Functions"
        F["AutoModel.from_pretrained"]
        G["AutoTokenizer.from_pretrained"]
        H["init_omni_lmm"]
        I["OmniLMMForCausalLM"]
    end
    
    E -- "Instantiates" --> A
    E -- "Instantiates" --> B  
    E -- "Instantiates" --> C
    E -- "Instantiates" --> D
    
    A -- "calls" --> F
    B -- "calls" --> F
    C -- "calls" --> F
    D -- "calls" --> H
    H -- "calls" --> I
    H -- "calls" --> G
```

Sources: [chat.py:259-271](), [chat.py:139-256](), [chat.py:22-60](), [chat.py:86-134]()

## Key Classes and Initialization

### MiniCPMVChat Dispatcher
The `MiniCPMVChat` class serves as the main entry point, automatically detecting the model type from the `model_path` string during `__init__`.

```mermaid
graph LR
    subgraph "Path Detection Logic"
        A["model_path"] --> B["MiniCPMVChat.__init__"]
        B --> C{"String Match?"}
        C -->|"'12B'"| D["OmniLMM12B"]
        C -->|"'MiniCPM-Llama3-V'"| E["MiniCPMV2_5"] 
        C -->|"'MiniCPM-V-2_6'"| F["MiniCPMV2_6"]
        C -->|"Default"| G["MiniCPMV"]
    end
```

Sources: [chat.py:260-268]()

### Model-Specific Implementations
Each model class handles its own loading logic and device placement.

| Class | Model Type | Implementation Detail |
|-------|------------|-----------------------|
| `MiniCPMV` | Base MiniCPM-V | Uses `torch.bfloat16` and `AutoModel` [chat.py:141-143]() |
| `MiniCPMV2_5` | MiniCPM-V 2.5 | Uses `torch.float16` and `AutoModel` [chat.py:165-167]() |
| `MiniCPMV2_6` | MiniCPM-V 2.6 | Supports `multi_gpus` logic with `accelerate` [chat.py:187-219]() |
| `OmniLMM12B` | OmniLMM 12B | Uses custom `OmniLMMForCausalLM` class [chat.py:11-33]() |

Sources: [chat.py:86-256]()

## Input Processing Pipeline

### Data Flow and Preparation
The system expects images to be base64 encoded and questions to be formatted as JSON message lists.

```mermaid
graph TD
    subgraph "Data Flow: Python to Model"
        A["Image File"] -- "img2base64" --> B["Base64 String"]
        C["Text Prompt"] -- "Construct List" --> D["msgs: list[dict]"]
        B --> E["input_dict: {'image': ..., 'question': ...}"]
        D -- "json.dumps" --> E
        E -- "chat_model.chat()" --> F["Model Processing"]
    end

    subgraph "Code Entity Space"
        F --> G["PIL.Image.open"]
        F --> H["json.loads"]
        H --> I["self.model.chat()"]
    end
```

Sources: [chat.py:134-137](), [chat.py:145-161](), [chat.py:223-256]()

### Multimodal Content Handling
For `MiniCPMV2_6`, the input processing includes sophisticated content type detection to handle mixed text and image sequences within the same message [chat.py:233-248]().

## Core Inference Workflow

### Standard Inference Pattern
The standard workflow for most MiniCPM-V models involves calling the `chat` method which handles decoding internally.

```python
# Initialize model
chat_model = MiniCPMVChat(model_path)

# Prepare image
image_b64 = img2base64('./path/to/image.jpg')

# Create message format
msgs = [{"role": "user", "content": "Describe this image."}]
input_data = {"image": image_b64, "question": json.dumps(msgs)}

# Run inference
response = chat_model.chat(input_data)
```

Sources: [chat.py:274-293]()

### OmniLMM Specific Preprocessing
`OmniLMM12B` requires specific token expansions to bridge the gap between text prompts and visual tokens.

*   **`expand_question_into_multimodal`**: Replaces the `<image>` placeholder with a sequence of `<im_start>`, `<im_patch>` (repeated `image_token_len` times), and `<im_end>` tokens [chat.py:62-69]().
*   **`omni_preprocess`**: Converts the expanded conversation into `input_ids` and `labels` [chat.py:76-82]().

Sources: [chat.py:62-82](), [chat.py:15-18]()

## Model Configuration and Generation

### Generation Parameters
Generation behavior is controlled by several parameters passed to the underlying model's `generate` or `chat` methods.

| Parameter | MiniCPMV (Default) | MiniCPMV2_5/2_6 | OmniLMM12B |
|-----------|----------|-----------------|------------|
| `temperature` | 0.7 [chat.py:159]() | 0.7 [chat.py:182]() | 0.6 [chat.py:100]() |
| `sampling` | True [chat.py:158]() | True [chat.py:181]() | `do_sample=True` [chat.py:103]() |
| `max_new_tokens` | - | - | 1024 [chat.py:101]() |
| `top_p` | - | - | 0.9 [chat.py:108]() |

### Multi-GPU Support
The `MiniCPMV2_6` implementation includes a specialized initialization for multi-GPU environments using `accelerate` [chat.py:190-219](). It utilizes `load_checkpoint_and_dispatch` with a custom `device_map` to handle the model's architecture across multiple devices [chat.py:214-219]().

## Dependencies
The inference API relies on several key libraries:
*   `torch`: Backend for tensor operations and model execution [requirements.txt:20]().
*   `transformers`: Used for `AutoModel` and `AutoTokenizer` interfaces [requirements.txt:24]().
*   `accelerate`: Required for device mapping and multi-GPU dispatch [requirements.txt:30]().
*   `Pillow`: For image manipulation before model input [requirements.txt:14]().

Sources: [requirements.txt:1-35]()

---

# Page: Multi-GPU Inference

# Multi-GPU Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/inference_on_multiple_gpus.md](docs/inference_on_multiple_gpus.md)
- [requirements.txt](requirements.txt)

</details>



This document covers advanced inference setup for distributing MiniCPM model layers across multiple GPUs to handle memory constraints when a single GPU lacks sufficient VRAM.

## Purpose and Scope

Multi-GPU inference enables running large MiniCPM models that exceed single GPU memory capacity by distributing model layers across multiple GPUs. This approach is essential when working with models like MiniCPM-Llama3-V-2_5 (approx. 18 GiB weights) on systems with GPUs that have limited memory (e.g., 12-16 GiB per GPU) [docs/inference_on_multiple_gpus.md:1-3]().

The implementation primarily leverages the `accelerate` library to automatically determine optimal layer distribution while maintaining compatibility with the standard chat interface [docs/inference_on_multiple_gpus.md:7-9]().

## Memory Constraints and Layer Distribution

### Problem Overview

MiniCPM models require substantial GPU memory for both static weights and dynamic activations:

```mermaid
graph TB
    subgraph "Single GPU Limitation"
        A["MiniCPM-Llama3-V-2_5<br/>Model Size: 18 GiB"]
        B["GPU 0<br/>Available: 12-16 GiB"]
        C["Memory Overflow<br/>CUDA OOM Error"]
        
        A --> B
        B --> C
    end
    
    subgraph "Multi-GPU Solution"
        D["Layer Distribution<br/>via accelerate"]
        E["GPU 0<br/>Layers 0-15 + I/O Components"]
        F["GPU 1<br/>Layers 16-31"]
        G["Successful Inference<br/>Balanced VRAM Usage"]
        
        D --> E
        D --> F
        E --> G
        F --> G
    end
```

Sources: [docs/inference_on_multiple_gpus.md:1-6]()

### Architecture Components and Code Entities

The multi-GPU distribution system involves several key functions from the `accelerate` library and specific model classes:

```mermaid
graph LR
    subgraph "Initialization Space"
        A["init_empty_weights()"]
        B["AutoModel.from_config()"]
        C["OmniLMMForCausalLM"]
        
        A --> B
        B --> C
    end
    
    subgraph "Mapping Space"
        D["infer_auto_device_map()"]
        E["max_memory dict"]
        F["no_split_module_classes"]
        G["device_map (OrderedDict)"]
        
        D --> G
        E --> D
        F --> D
    end
    
    subgraph "Execution Space"
        H["load_checkpoint_in_model()"]
        I["dispatch_model()"]
        J["model.chat()"]
        
        G --> H
        H --> I
        I --> J
    end
```

Sources: [docs/inference_on_multiple_gpus.md:23-82](), [chat.py:32-36]()

## Implementation Process

### Required Dependencies

The multi-GPU inference requires the `accelerate` library (version 0.30.1 recommended) in addition to standard MiniCPM dependencies [requirements.txt:30](), [docs/inference_on_multiple_gpus.md:9-13]().

### Configuration Parameters

Key configuration parameters control the distribution behavior:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `max_memory_each_gpu` | Memory limit per GPU (Weights + Activations) | `'10GiB'` |
| `gpu_device_ids` | List of target GPU indices | `[0, 1]` |
| `no_split_module_classes` | Modules that must reside on a single device | `["LlamaDecoderLayer"]` or `["MistralDecoderLayer"]` |

Sources: [docs/inference_on_multiple_gpus.md:39-47](), [chat.py:35-36]()

### Device Mapping Strategy

While `infer_auto_device_map` provides a baseline, manual overrides are often required for MiniCPM-V models to ensure the vision processing and input/output heads are co-located on the primary device to avoid script modifications [docs/inference_on_multiple_gpus.md:73-81]().

```mermaid
graph TB
    subgraph "MiniCPMV2_6 / Llama3-V-2_5 Logic"
        A["infer_auto_device_map"]
        B["Manual Override"]
        
        A --> B
        B --> C["GPU 0: vpm (Vision)"]
        B --> D["GPU 0: resampler"]
        B --> E["GPU 0: llm.model.embed_tokens"]
        B --> F["GPU 0: llm.lm_head"]
        B --> G["GPU 1+: Remaining LLM Layers"]
    end
```

Sources: [docs/inference_on_multiple_gpus.md:75-81](), [chat.py:190-200]()

## Model Loading and Dispatch

The loading process follows a specific sequence to handle large weights without crashing system RAM:

1.  **Initialize Shell**: Use `init_empty_weights()` to create the model structure without allocating actual memory [docs/inference_on_multiple_gpus.md:59-64]().
2.  **Calculate Map**: Define `max_memory` and identify `no_split_module_classes` (e.g., `LlamaDecoderLayer` for Llama-based models or `Eva`/`Resampler` for OmniLMM) [docs/inference_on_multiple_gpus.md:66-69](), [chat.py:35-36]().
3.  **Load Weights**: Use `load_checkpoint_in_model()` or `load_checkpoint_and_dispatch()` to stream weights into the correct devices [docs/inference_on_multiple_gpus.md:94-97](), [chat.py:34-36]().
4.  **Dispatch**: Call `dispatch_model()` to move model segments to their assigned GPUs [docs/inference_on_multiple_gpus.md:99-102]().

## Memory Management and Monitoring

### Performance Characteristics

Tested performance benchmarks for the multi-GPU setup indicate stability for high-load scenarios:

- **Context Length**: Works well for `3000` text input tokens and `1000` output tokens [docs/inference_on_multiple_gpus.md:132]().
- **Vision**: Supports high-resolution input image processing across devices [docs/inference_on_multiple_gpus.md:133]().
- **Strategy**: It is recommended to use a balanced `max_memory` value (e.g., 10GiB on a 16GiB card) because intermediate activations also consume significant VRAM during the forward pass [docs/inference_on_multiple_gpus.md:39]().

### Monitoring and Troubleshooting

Use `nvidia-smi` to monitor memory usage. If an Out-of-Memory (OOM) error occurs, reduce the `max_memory_each_gpu` parameter to force more layers onto subsequent GPUs [docs/inference_on_multiple_gpus.md:147-151]().

## Integration with Standard Interface

Once dispatched, the model object (whether an `AutoModel` or `OmniLMMForCausalLM`) exposes the same `chat` or `generate` interface used in single-GPU mode [docs/inference_on_multiple_gpus.md:116-125](), [chat.py:97-109]().

```python
# Standard chat call works regardless of layer distribution
response = model.chat(
    image=Image.open(image_path).convert("RGB"),
    msgs=[{"role": "user", "content": "Describe this image."}],
    tokenizer=tokenizer
)
```

Sources: [docs/inference_on_multiple_gpus.md:116-128](), [chat.py:153-161]()

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)

</details>



This document covers the training and fine-tuning infrastructure for MiniCPM models, including data preparation, configuration options, training methods, and distributed optimization. The system supports both full-parameter and Low-Rank Adaptation (LoRA) approaches for adapting pretrained MiniCPM-V and MiniCPM-o models to downstream tasks.

For detailed guides on specific components, see the following child pages:
- [Dataset Preparation](#3.1) — Data formats, `SupervisedDataset` class, and image slicing.
- [Training with CPMTrainer](#3.2) — Training scripts, loss computation, and the `CPMTrainer` class.
- [LoRA Fine-tuning](#3.3) — Parameter-efficient fine-tuning and adapter management.
- [Distributed Training with DeepSpeed](#3.4) — ZeRO optimization and multi-GPU scaling.
- [Third-party Training Frameworks](#3.5) — Integration with SWIFT, LLaMA-Factory, and more.

## Training Architecture Overview

The MiniCPM training system is built around a modular architecture that separates concerns between data processing, model configuration, and training execution:

```mermaid
graph TB
    subgraph "Data Pipeline"
        A["SupervisedDataset"] --> B["data_collator"]
        C["JSON Training Data"] --> A
        D["Image Files"] --> A
        E["Conversation Format"] --> A
    end
    
    subgraph "Configuration System"
        F["ModelArguments"] --> G["AutoModel.from_pretrained"]
        H["DataArguments"] --> I["make_supervised_data_module"]
        J["TrainingArguments"] --> K["CPMTrainer"]
        L["LoraArguments"] --> M["LoraConfig"]
    end
    
    subgraph "Training Execution"
        G --> N["Model Setup"]
        M --> O["get_peft_model"]
        O --> N
        N --> K
        I --> K
        K --> P["trainer.train()"]
        P --> Q["safe_save_model_for_hf_trainer"]
    end
    
    subgraph "Model Components"
        R["model.llm"] --> N
        S["model.vpm"] --> N
        T["model.resampler"] --> N
    end
    
    B --> I
    Q --> Y["Checkpoint Output"]
```

**Training Architecture Diagram**

Sources: [finetune/finetune.py:21-24](), [finetune/finetune.py:84-134](), [finetune/finetune.py:167-302]()

## Supported Models and Components

The training system supports multiple MiniCPM model variants. The `llm_type` parameter in training scripts ensures compatibility with different base architectures:

| Model | LLM Type | Key Features |
|-------|----------|--------------|
| MiniCPM-o 2.6 | `qwen` | Omni-modal (Vision/Audio) |
| MiniCPM-V 2.6 | `qwen` | High-res vision-language |
| MiniCPM-Llama3-V 2.5 | `llama3` | Llama3-based architecture |
| MiniCPM-V 2.0 | `minicpm` | Original MiniCPM base |

Each model contains trainable components that can be selectively fine-tuned using flags like `tune_vision` and `tune_llm`:

```mermaid
graph LR
    subgraph "Model Components"
        A["model.llm"] --> B["Language Model Layers"]
        C["model.vpm"] --> D["Vision Processing Module"]
        E["model.resampler"] --> F["Cross-modal Alignment"]
    end
    
    subgraph "Training Control"
        I["tune_llm"] --> A
        J["tune_vision"] --> C
        K["LoRA modules_to_save"] --> E
        K --> G["embed_tokens"]
    end
    
    subgraph "LLM Type Logic"
        L["minicpm"] --> M["MiniCPM-V 2.0"]
        N["llama3"] --> O["MiniCPM-Llama3-V 2.5"]
        P["qwen"] --> Q["MiniCPM-V/o 2.6"]
    end
```

**Model Component Architecture**

Sources: [finetune/finetune.py:51-54](), [finetune/finetune.py:214-217](), [finetune/readme.md:99-103]()

## Data Format and Preparation

Training data must be structured as JSON files where each sample is a dictionary containing an `id`, an image path (or dictionary for multiple images), and a list of `conversations`. 

For vision-language tasks, the system relies on placeholders like `<image>` or `<image_XX>` to determine where image embeddings are inserted into the text sequence. If placeholders are omitted, images are prepended to the conversation by default.

For more details on formatting, image slicing (`max_slice_nums`), and the `SupervisedDataset` class, see [Dataset Preparation](#3.1).

Sources: [finetune/readme.md:6-92](), [finetune/dataset.py:23-85]()

## Training Configuration

The training system uses four primary configuration classes to manage hyperparameters and model settings:

- **ModelArguments**: Handles model paths and identifiers. [finetune/finetune.py:27-29]()
- **DataArguments**: Defines paths for training and evaluation datasets. [finetune/finetune.py:32-39]()
- **TrainingArguments**: Extends `transformers.TrainingArguments` to include MiniCPM-specific flags like `model_max_length`, `tune_vision`, and `max_slice_nums`. [finetune/finetune.py:42-56]()
- **LoraArguments**: Contains rank (`lora_r`), alpha, and target module patterns for LoRA fine-tuning. [finetune/finetune.py:59-71]()

## Training Methods

### Full-Parameter Fine-tuning
Full-parameter training updates all model weights, including the LLM and Vision Tower. This method is triggered by setting `tune_llm=True` and `tune_vision=True` in the training script. It requires significant GPU memory, typically necessitating DeepSpeed ZeRO-3 for larger models.

For implementation details, see [Training with CPMTrainer](#3.2).

### LoRA Fine-tuning
LoRA (Low-Rank Adaptation) allows for lightweight tuning by freezing the base model and training small adapter matrices. In the MiniCPM-V repository, LoRA is implemented via the `peft` library. 

**Note**: The system prevents simultaneous full-parameter LLM tuning and LoRA application. [finetune/finetune.py:220-221]()

For configuration and adapter merging, see [LoRA Fine-tuning](#3.3).

Sources: [finetune/readme.md:94-140](), [finetune/finetune.py:219-249]()

## Distributed Training and Performance

### DeepSpeed Integration
MiniCPM-V supports DeepSpeed ZeRO-2 and ZeRO-3 to optimize memory usage across multiple GPUs. Training scripts like `finetune_ds.sh` and `finetune_lora.sh` reference configuration files such as `ds_config_zero2.json`.

| Method | 2 GPUs (A100 80G) | 8 GPUs (A100 80G) |
|--------|-------------------|-------------------|
| LoRA | 14.4 GiB | 13.1 GiB |
| Full-Parameter | 16.0 GiB | 15.63 GiB |

For setup and optimization tips, see [Distributed Training with DeepSpeed](#3.4).

Sources: [finetune/readme.md:142-155](), [finetune/finetune_lora.sh:67]()

### Third-party Frameworks
Beyond the official scripts, MiniCPM models are supported by several community frameworks including:
- **SWIFT**: Scalable lightWeight Infrastructure for Fine-Tuning.
- **LLaMA-Factory**: A unified efficient fine-tuning framework.

For usage examples with these tools, see [Third-party Training Frameworks](#3.5).

Sources: [finetune/readme.md:214-277]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)

</details>



This document covers the preparation and formatting of datasets for training and fine-tuning MiniCPM models. It explains the data structures, preprocessing pipelines, and configuration options used by the training system to convert raw multimodal data into the format required by the models.

For information about training configuration and execution, see [Training with CPMTrainer](#3.2). For distributed training setup, see [Distributed Training with DeepSpeed](#3.4).

## Purpose and Scope

The dataset preparation system handles the conversion of raw conversation data and images into the tokenized format required for training MiniCPM models. The system supports:

- Single and multi-image conversations.
- Multiple LLM backbone types (MiniCPM, Llama3, Qwen2).
- Dynamic image slicing for high-resolution inputs.
- Conversation formatting with proper token boundaries.
- Batch processing with padding and collation.

## Data Format Requirements

Training data must be provided as a JSON file containing a list of conversation objects. Each conversation follows this structure:

| Field | Type | Description |
|-------|------|-------------|
| `image` | string or dict | Path to single image or dict mapping image placeholders to paths. [finetune/dataset.py:54-58]() |
| `conversations` | list | List of message objects with `role` and `content` fields. [finetune/dataset.py:129-130]() |

### Single Image Example
For single-image tasks, use the `<image>` placeholder. If no placeholder is provided, the image is placed at the front by default. [finetune/readme.md:10-13]()

```json
{
  "id": "0",
  "image": "path/to/image_0.jpg",
  "conversations": [
    {
      "role": "user", 
      "content": "<image>\nHow many desserts are on the white plate?"
    }, 
    {
      "role": "assistant", 
      "content": "There are three desserts on the white plate."
    }
  ]
}
```
Sources: [finetune/readme.md:19-51]()

### Multiple Images Example
For multi-image tasks, use unique placeholders like `<image_00>`, `<image_01>`. [finetune/readme.md:55-58]()

```json
{
  "id": "0",
  "image": {
    "<image_00>": "path/to/image_0.jpg",
    "<image_01>": "path/to/image_1.jpg"
  },
  "conversations": [
    {
      "role": "user", 
      "content": "Compare <image_00> and <image_01>."
    }
  ]
}
```
Sources: [finetune/readme.md:69-91]()

## Core Dataset Processing Pipeline

The dataset processing pipeline transforms raw conversation data through several stages to produce training-ready tensors.

### Dataset Processing Flow

```mermaid
graph TD
    A["Raw JSON Data"] --> B["SupervisedDataset.__getitem__()"]
    B --> C["Image Loading<br/>PIL.Image.open()"]
    C --> D["preprocess() Function"]
    
    D --> E["Image Processing"]
    D --> F["Conversation Processing"]
    
    E --> G["slice_image()<br/>Dynamic Slicing"]
    E --> H["transform()<br/>Vision Transform"]
    
    F --> I["conversation_to_ids()<br/>Tokenization"]
    
    G --> J["Image Patches +<br/>Source Image"]
    H --> K["Processed Tensors"]
    I --> L["Input IDs +<br/>Labels + Masks"]
    
    J --> M["Pixel Values"]
    K --> M
    L --> N["Training Batch"]
    M --> N
    
    N --> O["data_collator()<br/>Padding & Batching"]
    O --> P["Final Training Tensors"]
```

The `SupervisedDataset` class serves as the main entry point, implementing PyTorch's `Dataset` interface. For each training sample, it loads images, applies preprocessing via `preprocess`, and returns a dictionary of tensors. [finetune/dataset.py:23-85]()

### Key Components

| Component | Function | Purpose |
|-----------|----------|---------|
| `SupervisedDataset` | Main dataset class | Implements `__getitem__` and `__len__` for PyTorch training. [finetune/dataset.py:23-50]() |
| `preprocess` | Data preprocessing | Handles image slicing, placeholder replacement, tokenization. [finetune/dataset.py:310-424]() |
| `conversation_to_ids` | Text processing | Converts conversations to token sequences with proper masking. [finetune/dataset.py:126-196]() |
| `data_collator` | Batch formation | Pads sequences and creates training batches. [finetune/dataset.py:88-123]() |

Sources: [finetune/dataset.py:23-123](), [finetune/dataset.py:310-424]()

## Conversation Formatting by LLM Type

The system supports three different LLM backbone types, each requiring specific conversation formatting and tokenization approaches.

### LLM Type Processing Pipeline

```mermaid
graph TD
    A["conversations"] --> B["conversation_to_ids()"]
    B --> C{LLM Type?}
    
    C -->|"minicpm"| D["conversation_to_ids_minicpm()"]
    C -->|"llama3"| E["conversation_to_ids_llama3()"]
    C -->|"qwen"| F["conversation_to_ids_qwen2()"]
    
    D --> G["<用户> / <AI> prefixes"]
    E --> H["<|start_header_id|> / <|end_header_id|><br/>chat template"]
    F --> I["<|im_start|> / <|im_end|><br/>chat template"]
    
    G --> J["Token IDs + Context Mask"]
    H --> J
    I --> J
    
    J --> K["Target Labels<br/>(-100 for context)"]
    J --> L["Image Boundaries<br/>(im_start/im_end positions)"]
```

### Conversation Processing Details

| LLM Type | Prefix Format | Template Method | Special Tokens |
|----------|---------------|-----------------|----------------|
| `minicpm` | `<用户>` / `<AI>` | Manual formatting | `eos_token` [finetune/dataset.py:271-307]() |
| `llama3` | Header tags | `apply_chat_template` | `<|start_header_id|>`, `<|eot_id|>` [finetune/dataset.py:199-228]() |
| `qwen` | System roles | `apply_chat_template` | `<|im_start|>`, `<|im_end|>` [finetune/dataset.py:231-268]() |

The context masking ensures that only assistant responses contribute to the training loss, while user inputs and system tokens are masked with `-100` labels. [finetune/dataset.py:157-166]()

Sources: [finetune/dataset.py:126-307]()

## Image Processing and Dynamic Slicing

The system implements dynamic slicing to handle high-resolution images efficiently. In version 2.6, a single image is represented by 64 tokens; with `slice=9`, a high-res image can consume up to 640 tokens. [finetune/readme.md:58]()

### Image Slicing Pipeline

```mermaid
graph TD
    A["Input Image"] --> B["slice_image()"]
    B --> C["Calculate aspect ratio<br/>and resolution"]
    C --> D{Multiple slices needed?}
    
    D -->|No| E["find_best_resize()<br/>Single image resize"]
    D -->|Yes| F["find_best_resize()<br/>Source image downscale"]
    
    E --> G["Source Image Only"]
    F --> H["Generate candidate grids"]
    
    H --> I["Select best grid<br/>(minimize aspect ratio error)"]
    I --> J["get_refine_size()<br/>Calculate patch dimensions"]
    J --> K["split_to_patches()<br/>Create image patches"]
    
    K --> L["Source Image +<br/>Grid Patches"]
    G --> M["Image Transform"]
    L --> M
    
    M --> N["Tensor Format"]
```

### Slicing Configuration

The slicing behavior is controlled by parameters in `DataArguments` and `TrainingArguments`:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max_slice_nums` | Maximum number of patches for slicing. [finetune/finetune.py:55]() | 9 |
| `scale_resolution` | Target resolution for patches. [finetune/dataset.py:431]() | 448 |
| `patch_size` | Vision encoder patch size. [finetune/finetune.py:91]() | 14 |

Sources: [finetune/dataset.py:427-565](), [finetune/finetune.py:55-91]()

## Multi-Image Support

The system supports training with multiple images per conversation using placeholder-based referencing.

### Multi-Image Processing Flow

```mermaid
graph TD
    A["images_dict<br/>{placeholder: path}"] --> B["Load each image<br/>PIL.Image.open()"]
    B --> C["Process each image<br/>(slicing if enabled)"]
    C --> D["Generate placeholders<br/>for each image"]
    
    D --> E["Single image<br/><image>"] 
    D --> F["Multi-image<br/><image_XX>"]
    
    E --> G["Replace in conversation[0]"]
    F --> H["Pattern matching<br/>r'<image_\\d+>'"]
    
    H --> I["Replace all placeholders<br/>in conversation content"]
    
    G --> J["Updated conversations"]
    I --> J
    
    J --> K["conversation_to_ids()<br/>Tokenization"]
```

For multi-image scenarios, the system uses regex pattern matching to find and replace image placeholders (`<image_00>`, `<image_01>`, etc.) with the appropriate token sequences. [finetune/dataset.py:387-402]()

Sources: [finetune/dataset.py:56-58](), [finetune/dataset.py:342-404]()

## Configuration Parameters

The `SupervisedDataset` class and `make_supervised_data_module` accept several parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `llm_type` | str | "minicpm" | LLM backbone type (minicpm, llama3, qwen). [finetune/finetune.py:53]() |
| `patch_size` | int | 14 | Vision encoder patch size. [finetune/finetune.py:91]() |
| `query_nums` | int | 64 | Number of query tokens per image. [finetune/finetune.py:92]() |
| `max_length` | int | 2048 | Maximum sequence length for truncation. [finetune/finetune.py:46]() |
| `batch_vision` | bool | False | Whether to use batch vision processing. [finetune/finetune.py:93]() |

### Batch Vision Processing
When `batch_vision=True`, images are reshaped using `reshape_by_patch()` to create representations suitable for batch processing in vision transformers. [finetune/dataset.py:568-581]()

Sources: [finetune/finetune.py:41-94](), [finetune/dataset.py:26-47]()

## Data Collation and Batching

The `data_collator` function handles the final step of creating training batches by padding sequences to uniform lengths. [finetune/dataset.py:88-123]()

### Collation Process

| Tensor | Padding Value | Purpose |
|--------|---------------|---------|
| `input_ids` | 0 | Token sequences. |
| `position_ids` | 0 | Position embeddings. |
| `labels` | -100 | Training targets (masked). |
| `attention_mask` | 0 | Attention masking. |
| `pixel_values` | N/A | Image tensors. |
| `image_bound` | N/A | Image token boundaries. |

The collator truncates sequences that exceed `max_length` and pads shorter sequences to create uniform batch dimensions. [finetune/dataset.py:89-90]()

Sources: [finetune/dataset.py:88-123]()

---

# Page: Training with CPMTrainer

# Training with CPMTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_ds.sh](finetune/finetune_ds.sh)
- [finetune/readme.md](finetune/readme.md)
- [finetune/trainer.py](finetune/trainer.py)

</details>



## Purpose and Scope

This document details the `CPMTrainer` class and training scripts used to fine-tune MiniCPM-V and MiniCPM-o models. It covers the trainer architecture, configuration options, script structure, and the training execution flow. The codebase leverages the Hugging Face `transformers` Trainer and DeepSpeed to facilitate full-parameter and parameter-efficient fine-tuning (LoRA).

**Sources:** [finetune/readme.md:1-5](), [finetune/trainer.py:12-250](), [finetune/finetune.py:1-303]()

---

## CPMTrainer Class Architecture

The `CPMTrainer` class extends the Hugging Face `transformers.Trainer` to provide custom loss computation and training logic specific to MiniCPM multimodal models. It handles both standard fine-tuning and LoRA-based parameter-efficient fine-tuning.

### System to Code Entity Mapping

```mermaid
graph TB
    subgraph "Transformers Framework"
        BaseTrainer["transformers.Trainer<br/>Base Training Loop"]
    end
    
    subgraph "CPMTrainer Implementation"
        CPMTrainer["CPMTrainer<br/>finetune/trainer.py"]
        ComputeLoss["compute_loss()<br/>Custom loss calculation<br/>Lines 13-43"]
        PredictionStep["prediction_step()<br/>Evaluation logic<br/>Lines 45-171"]
        TrainingStep["training_step()<br/>Single training iteration<br/>Lines 173-212"]
        SaveModel["_save()<br/>Checkpoint saving<br/>Lines 214-250"]
    end
    
    subgraph "Model Handling"
        StandardForward["Standard Forward<br/>model(data=inputs)"]
        LoRAForward["LoRA Forward<br/>model._enable_peft_forward_hooks"]
        BaseModel["model.base_model()"]
    end
    
    subgraph "Loss Computation"
        CrossEntropy["nn.CrossEntropyLoss()<br/>Token-level loss"]
        LogitsFlattening["Flatten logits<br/>vocab_size dimension"]
        LabelProcessing["Process labels<br/>Align with logits"]
    end
    
    BaseTrainer --> CPMTrainer
    CPMTrainer --> ComputeLoss
    CPMTrainer --> PredictionStep
    CPMTrainer --> TrainingStep
    CPMTrainer --> SaveModel
    
    ComputeLoss --> StandardForward
    ComputeLoss --> LoRAForward
    LoRAForward --> BaseModel
    
    ComputeLoss --> CrossEntropy
    CrossEntropy --> LogitsFlattening
    CrossEntropy --> LabelProcessing
    
    TrainingStep --> ComputeLoss
    PredictionStep --> ComputeLoss
    
    style CPMTrainer fill:#f9f9f9
    style ComputeLoss fill:#f9f9f9
```

**CPMTrainer Class Overview**

The `CPMTrainer` class provides three key customizations:

1. **Custom Loss Computation** - The `compute_loss()` method handles both standard and LoRA training modes. It flattens logits and labels before applying `nn.CrossEntropyLoss()` [finetune/trainer.py:13-43]().
2. **Evaluation Support** - The `prediction_step()` method supports both SageMaker MP and DeepSpeed backends for evaluation, ensuring correct loss and logit gathering [finetune/trainer.py:45-171]().
3. **Memory Management** - The `training_step()` method includes explicit `torch.cuda.empty_cache()` calls to reduce memory footprint during backward passes [finetune/trainer.py:201-201]().

**Sources:** [finetune/trainer.py:12-250]()

---

## Training Configuration System

Training is configured through four dataclass-based argument groups that define model paths, data locations, training hyperparameters, and LoRA settings.

### Configuration Dataclasses

```mermaid
graph LR
    subgraph "Argument Parsing"
        HfParser["transformers.HfArgumentParser<br/>CLI argument parsing"]
    end
    
    subgraph "Configuration Dataclasses"
        ModelArgs["ModelArguments<br/>finetune/finetune.py:27"]
        DataArgs["DataArguments<br/>finetune/finetune.py:32"]
        TrainArgs["TrainingArguments<br/>finetune/finetune.py:42"]
        LoraArgs["LoraArguments<br/>finetune/finetune.py:59"]
    end
    
    subgraph "Model Configuration"
        ModelPath["model_name_or_path"]
    end
    
    subgraph "Data Configuration"
        DataPath["data_path"]
        EvalPath["eval_data_path"]
    end
    
    subgraph "Training Configuration"
        MaxLength["model_max_length"]
        TuneVision["tune_vision"]
        TuneLLM["tune_llm"]
        UseLora["use_lora"]
        MaxSlice["max_slice_nums"]
        LLMType["llm_type"]
    end
    
    subgraph "LoRA Configuration"
        LoraR["lora_r"]
        LoraAlpha["lora_alpha"]
        LoraTarget["lora_target_modules"]
        LoraDropout["lora_dropout"]
    end
    
    HfParser --> ModelArgs
    HfParser --> DataArgs
    HfParser --> TrainArgs
    HfParser --> LoraArgs
    
    ModelArgs --> ModelPath
    DataArgs --> DataPath
    DataArgs --> EvalPath
    
    TrainArgs --> MaxLength
    TrainArgs --> TuneVision
    TrainArgs --> TuneLLM
    TrainArgs --> UseLora
    TrainArgs --> MaxSlice
    TrainArgs --> LLMType
    
    LoraArgs --> LoraR
    LoraArgs --> LoraAlpha
    LoraArgs --> LoraTarget
    LoraArgs --> LoraDropout
    
    style TrainArgs fill:#f9f9f9
    style LoraArgs fill:#f9f9f9
```

**Sources:** [finetune/finetune.py:26-70]()

### Key Training Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | `"openbmb/MiniCPM-V-2"` | Path or HuggingFace model ID [finetune/finetune.py:28](). |
| `data_path` | str | None | Path to training JSON file [finetune/finetune.py:33](). |
| `eval_data_path` | str | None | Path to evaluation JSON file [finetune/finetune.py:36](). |
| `model_max_length` | int | 2048 | Maximum sequence length (set 4096 for multi-image) [finetune/finetune.py:45](). |
| `tune_vision` | bool | True | Whether to train vision encoder (VPM) [finetune/finetune.py:51](). |
| `tune_llm` | bool | True | Whether to train LLM backbone [finetune/finetune.py:52](). |
| `llm_type` | str | `"minicpm"` | LLM type: `minicpm`, `llama3`, `llama`, or `qwen` [finetune/finetune.py:53](). |
| `use_lora` | bool | False | Enable LoRA parameter-efficient training [finetune/finetune.py:54](). |
| `max_slice_nums` | int | 9 | Maximum image slices for high-res encoding [finetune/finetune.py:55](). |

**Sources:** [finetune/finetune.py:27-55](), [finetune/readme.md:60-60](), [finetune/readme.md:99-103]()

### LoRA Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_r` | int | 64 | LoRA rank [finetune/finetune.py:60](). |
| `lora_alpha` | int | 64 | LoRA scaling factor [finetune/finetune.py:61](). |
| `lora_dropout` | float | 0.05 | Dropout probability for LoRA layers [finetune/finetune.py:62](). |
| `lora_target_modules` | str | `r"llm\..*layers\.\d+\.self_attn\.(q_proj\|k_proj\|v_proj)"` | Regex for target modules [finetune/finetune.py:63](). |
| `lora_bias` | str | `"none"` | Bias training strategy [finetune/finetune.py:65](). |
| `q_lora` | bool | False | Enable QLoRA (quantized LoRA) [finetune/finetune.py:66](). |

**Sources:** [finetune/finetune.py:59-70]()

---

## Training Script Execution Flow

The `finetune.py` script orchestrates the complete training pipeline, from loading the pretrained model to saving fine-tuned checkpoints.

```mermaid
graph TD
    Start["train() Entry Point<br/>finetune/finetune.py:167"]
    
    subgraph "Argument Parsing"
        ParseArgs["HfArgumentParser.parse_args_into_dataclasses()<br/>Lines 169-178"]
        SetupDist["Configure DistributedType<br/>Lines 180-181"]
        ComputeDtype["Set compute_dtype<br/>fp16/bf16/fp32<br/>Lines 183-187"]
    end
    
    subgraph "Model Loading"
        LoadModel["AutoModel.from_pretrained()<br/>Lines 200-208"]
        LoadTokenizer["AutoTokenizer.from_pretrained()<br/>Lines 210-212"]
        InitVision["init_vision=True<br/>init_audio=False<br/>init_tts=False"]
    end
    
    subgraph "Parameter Freezing"
        CheckTuneVision{"tune_vision?<br/>Line 214"}
        FreezeVision["vpm.requires_grad_(False)<br/>Line 215"]
        CheckTuneLLM{"tune_llm?<br/>Line 216"}
        FreezeLLM["llm.requires_grad_(False)<br/>Line 217"]
    end
    
    subgraph "LoRA Setup"
        CheckLora{"use_lora?<br/>Line 219"}
        ValidateLora["Validate not tune_llm<br/>Lines 220-221"]
        FreezeForLora["Freeze all LLM params<br/>Lines 224-225"]
        CreateLoraConfig["LoraConfig()<br/>Lines 229-237"]
        ApplyPeft["get_peft_model()<br/>Line 246"]
    end
    
    subgraph "Data Module Setup"
        ExtractSliceConfig["Extract slice_config<br/>Lines 258-263"]
        BuildTransform["build_transform()<br/>Line 270"]
        CreateDataModule["make_supervised_data_module()<br/>Lines 271-282"]
        LoadTrainData["SupervisedDataset(train_json)<br/>Lines 101-112"]
    end
    
    subgraph "Trainer Initialization"
        CreateTrainer["CPMTrainer()<br/>Lines 285-290"]
    end
    
    subgraph "Training Execution"
        RunTrain["trainer.train()<br/>Line 292"]
        SaveModel["safe_save_model_for_hf_trainer()<br/>Lines 295-298"]
    end
    
    Start --> ParseArgs
    ParseArgs --> SetupDist
    SetupDist --> ComputeDtype
    ComputeDtype --> LoadModel
    LoadModel --> InitVision
    InitVision --> LoadTokenizer
    
    LoadTokenizer --> CheckTuneVision
    CheckTuneVision -->|False| FreezeVision
    CheckTuneVision -->|True| CheckTuneLLM
    FreezeVision --> CheckTuneLLM
    CheckTuneLLM -->|False| FreezeLLM
    CheckTuneLLM -->|True| CheckLora
    FreezeLLM --> CheckLora
    
    CheckLora -->|True| ValidateLora
    ValidateLora --> FreezeForLora
    FreezeForLora --> CreateLoraConfig
    CreateLoraConfig --> ApplyPeft
    ApplyPeft --> ExtractSliceConfig
    CheckLora -->|False| ExtractSliceConfig
    
    ExtractSliceConfig --> BuildTransform
    BuildTransform --> CreateDataModule
    CreateDataModule --> LoadTrainData
    LoadTrainData --> CreateTrainer
    
    CreateTrainer --> RunTrain
    RunTrain --> SaveModel
    
    style CreateTrainer fill:#f9f9f9
    style RunTrain fill:#f9f9f9
```

**Sources:** [finetune/finetune.py:167-302]()

### Key Script Components

**Model Initialization** - The script loads the pretrained model using `AutoModel.from_pretrained()` with specific initialization flags for vision (`init_vision=True`), audio, and TTS components (`init_audio=False`, `init_tts=False`) [finetune/finetune.py:200-208]().

**Parameter Freezing Strategy** - Based on `tune_vision` and `tune_llm` flags, the script selectively freezes model components. When `use_lora=True`, the LLM is always frozen and LoRA adapters are applied [finetune/finetune.py:214-248]().

**Data Module Creation** - The `make_supervised_data_module()` function creates training and evaluation datasets using `SupervisedDataset`, applying transformations and configuring the `data_collator` [finetune/finetune.py:84-134]().

**Sources:** [finetune/finetune.py:167-302]()

---

## Launching Training Jobs

Training is launched using the provided shell scripts that configure distributed training with `torchrun` and specify hyperparameters.

### DeepSpeed Training Script

The `finetune_ds.sh` script configures multi-GPU training with DeepSpeed optimization:

```bash
#!/bin/bash
GPUS_PER_NODE=8
NNODES=1
NODE_RANK=0
MASTER_ADDR=localhost
MASTER_PORT=6001

MODEL="openbmb/MiniCPM-o-2_6"
DATA="path/to/training_data.json"
EVAL_DATA="path/to/test_data.json"
LLM_TYPE="qwen"
MODEL_MAX_Length=2048

torchrun $DISTRIBUTED_ARGS finetune.py \
    --model_name_or_path $MODEL \
    --llm_type $LLM_TYPE \
    --data_path $DATA \
    --bf16 true \
    --do_train \
    --tune_vision true \
    --tune_llm false \
    --model_max_length $MODEL_MAX_Length \
    --max_slice_nums 9 \
    --deepspeed ds_config_zero3.json
```

**Sources:** [finetune/finetune_ds.sh:1-68]()

### Configuration Requirements by Model

| Model | `LLM_TYPE` | Recommended `MODEL_MAX_Length` |
|-------|-----------|-------------------------------|
| `openbmb/MiniCPM-V-2` | `minicpm` | 2048 |
| `openbmb/MiniCPM-Llama3-V-2_5` | `llama3` | 2048 |
| `openbmb/MiniCPM-V-2_6` | `qwen` | 2048 (4096 for multi-image) |
| `openbmb/MiniCPM-o-2_6` | `qwen` | 2048 (4096 for multi-image) |

**Sources:** [finetune/finetune_ds.sh:16-19](), [finetune/readme.md:99-103]()

---

## Training Loop Mechanics

The training loop is orchestrated by `CPMTrainer`, which extends the standard Transformers training loop with custom loss computation and memory management.

### Training Step Execution

```mermaid
sequenceDiagram
    participant TL as "trainer.train()<br/>Trainer Loop"
    participant TS as "training_step()<br/>CPMTrainer.training_step"
    participant CL as "compute_loss()<br/>CPMTrainer.compute_loss"
    participant M as "Model<br/>Forward Pass"
    participant LF as "Loss Function<br/>CrossEntropyLoss"
    participant BW as "Backward Pass<br/>accelerator.backward"
    
    TL->>TS: Call with batch inputs
    TS->>CL: compute_loss(model, inputs)
    
    alt LoRA Mode
        CL->>M: model._enable_peft_forward_hooks(**inputs)
        CL->>M: base_model(data=inputs, use_cache=False)
    else Standard Mode
        CL->>M: model(data=inputs, use_cache=False)
    end
    
    M-->>CL: Return outputs with logits
    CL->>LF: Flatten logits and labels
    LF-->>CL: Return cross-entropy loss
    CL-->>TS: Return loss
    
    TS->>TS: del inputs
    TS->>TS: torch.cuda.empty_cache()
    TS->>BW: accelerator.backward(loss)
    TS-->>TL: Return detached loss
```

**Sources:** [finetune/trainer.py:173-212](), [finetune/trainer.py:13-43]()

### Custom Loss Computation

The `compute_loss()` method implements the following logic:

1. **Extract Labels** - Pop `labels` from the input dictionary [finetune/trainer.py:14-17]().
2. **Forward Pass** - Execute model forward pass. If LoRA is enabled, it uses `_enable_peft_forward_hooks` and calls `model.base_model` [finetune/trainer.py:19-23]().
3. **Flatten Outputs** - Reshape logits to `(batch_size * sequence_length, vocab_size)` and labels to a single dimension [finetune/trainer.py:28-30]().
4. **Compute Loss** - Apply `nn.CrossEntropyLoss()` over flattened tensors [finetune/trainer.py:27-33]().

**Sources:** [finetune/trainer.py:13-43]()

### Memory Optimization

The `training_step()` method includes explicit memory management to mitigate OOM issues by deleting inputs and clearing the CUDA cache before the backward pass [finetune/trainer.py:200-201]().

**Sources:** [finetune/trainer.py:200-201]()

---

## Model Saving and Checkpointing

The `CPMTrainer` implements custom checkpoint saving logic through the `_save()` method to handle both standard models and PEFT (LoRA) models.

### Checkpoint Logic

```mermaid
graph TD
    SaveCall["trainer.save_model()<br/>Called by Trainer"]
    
    subgraph "CPMTrainer._save()<br/>finetune/trainer.py:214"
        CheckOutput["Create output_dir<br/>Line 217"]
        CheckModelType{"Is PreTrainedModel<br/>or PeftModel?<br/>Line 223"}
        
        subgraph "Manual State Dict Path"
            GetStateDict["Get state_dict<br/>Lines 224-225"]
            UnwrapSave["unwrap_model().save_pretrained()<br/>Lines 228-230"]
            StateDictSave["Save state_dict only<br/>safetensors or .pt<br/>Lines 232-238"]
        end
        
        subgraph "Standard Model Path"
            StandardSave["model.save_pretrained()<br/>Lines 241-243"]
        end
        
        SaveTokenizer["Save tokenizer<br/>Lines 245-246"]
    end
    
    SaveCall --> CheckOutput
    CheckOutput --> CheckModelType
    
    CheckModelType -->|No| GetStateDict
    GetStateDict --> UnwrapSave
    GetStateDict --> StateDictSave
    UnwrapSave --> SaveTokenizer
    StateDictSave --> SaveTokenizer
    
    CheckModelType -->|Yes| StandardSave
    StandardSave --> SaveTokenizer
```

**Sources:** [finetune/trainer.py:214-250]()

### Safe Saving Function

The `safe_save_model_for_hf_trainer()` wrapper in `finetune.py` ensures models are only saved on rank 0 in distributed training:

```python
def safe_save_model_for_hf_trainer(trainer, output_dir: str, bias="none"):
    if trainer.args.should_save and trainer.args.local_rank == 0:
        trainer.save_model(output_dir,)
```

**Sources:** [finetune/finetune.py:78-82]()

---

## Training Strategies and Memory Usage

The training system supports full-parameter fine-tuning and LoRA.

### Memory Usage Statistics (NVIDIA A100 80GiB)

| Fine-tuning Method | GPUs: 2 | GPUs: 4 | GPUs: 8 |
|--------------------|---------|---------|---------|
| LoRA Fine-tuning   | 14.4 GiB| 13.6 GiB| 13.1 GiB|
| Full Parameters    | 16.0 GiB| 15.8 GiB| 15.6 GiB|

*Note: Statistics assume DeepSpeed ZeRO-3, Gradient Checkpointing, and CPU offloading.*

**Sources:** [finetune/readme.md:142-155]()

### Parameter Count Tracking

The `get_parameter_number()` function computes trainable vs total parameters, specifically handling DeepSpeed ZeRO-3's `ds_numel` attribute for partitioned parameters [finetune/finetune.py:149-161]().

**Sources:** [finetune/finetune.py:149-161]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)
- [finetune/trainer.py](finetune/trainer.py)

</details>



## Purpose and Scope

This page documents the Low-Rank Adaptation (LoRA) fine-tuning implementation for MiniCPM-V models. LoRA enables parameter-efficient fine-tuning by training only a small subset of adapter parameters while freezing the base model weights. This approach significantly reduces memory requirements and training costs compared to full-parameter fine-tuning.

For general training configuration and full-parameter fine-tuning, see [Training with CPMTrainer](#3.2). For dataset preparation details, see [Dataset Preparation](#3.1). For distributed training optimizations, see [Distributed Training with DeepSpeed](#3.4).

---

## LoRA Overview

LoRA (Low-Rank Adaptation) decomposes weight updates into low-rank matrices, allowing efficient fine-tuning with minimal parameter overhead. In the MiniCPM-V implementation, LoRA is applied to the LLM backbone's attention layers while optionally training the vision encoder and resampler modules.

### Key Benefits

| Aspect | LoRA Fine-tuning | Full Fine-tuning |
|--------|------------------|------------------|
| **GPU Memory (2 GPUs)** | 14.4 GiB | 16.0 GiB |
| **Trainable Parameters** | ~1-2% of total | 100% of total |
| **Checkpoint Size** | ~13-14 GiB | ~19 GiB |
| **Training Speed** | Faster | Slower |
| **Flexibility** | Multiple adapters per base model | Single model |

**Sources:** [finetune/readme.md:142-155]()

---

## LoRA Configuration

### LoraArguments Dataclass

The `LoraArguments` dataclass defines all LoRA-specific hyperparameters:

```python
@dataclass
class LoraArguments:
    lora_r: int = 64                      # Rank of LoRA decomposition
    lora_alpha: int = 64                  # Scaling factor (α/r determines effective learning rate)
    lora_dropout: float = 0.05            # Dropout probability for LoRA layers
    lora_target_modules: str = ...        # Regex pattern for target modules
    lora_weight_path: str = ""            # Path to pretrained LoRA weights
    lora_bias: str = "none"               # Bias training strategy
    q_lora: bool = False                  # Enable QLoRA (quantized LoRA)
    lora_modules_to_save: str = ""        # Additional modules to save
    lora_layer_replication: Optional[...] # Layer replication strategy
    lora_layers_to_transform: Optional[...] # Specific layers to transform
    lora_layers_pattern: Optional[str]    # Pattern for layer selection
```

**Sources:** [finetune/finetune.py:58-71]()

### Target Modules Configuration

The default target modules pattern applies LoRA to attention projection layers in the LLM:

```
llm\..*layers\.\d+\.self_attn\.(q_proj|k_proj|v_proj|o_proj)
```

This regex matches:
- **q_proj**: Query projection
- **k_proj**: Key projection  
- **v_proj**: Value projection
- **o_proj**: Output projection

Modules **always saved** regardless of LoRA configuration:
- `embed_tokens`: Token embeddings
- `resampler`: Vision-language token resampler
- `vpm`: Vision encoder (if `tune_vision=true`)

**Sources:** [finetune/finetune.py:226-236](), [finetune/finetune_lora.sh:45]()

---

## LoRA Setup Flow

### Diagram: LoRA Configuration Pipeline

```mermaid
graph TD
    subgraph "Argument Parsing"
        ARGS["HfArgumentParser<br/>parse_args_into_dataclasses()"]
        MODEL_ARGS["ModelArguments<br/>model_name_or_path"]
        TRAIN_ARGS["TrainingArguments<br/>use_lora=True<br/>tune_vision/tune_llm"]
        LORA_ARGS["LoraArguments<br/>lora_r, lora_alpha<br/>lora_target_modules"]
    end
    
    subgraph "Model Loading"
        LOAD_MODEL["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
        BASE_MODEL["Base Model<br/>LLM + VPM + Resampler"]
    end
    
    subgraph "Parameter Freezing"
        CHECK_FLAGS{"Check Flags"}
        FREEZE_LLM["model.llm.requires_grad_(False)"]
        FREEZE_VPM["model.vpm.requires_grad_(False)<br/>if not tune_vision"]
        CHECK_LORA{"use_lora?"}
    end
    
    subgraph "LoRA Application"
        BUILD_CONFIG["LoraConfig<br/>r, alpha, target_modules<br/>dropout, bias"]
        ADD_METHOD["Add get_input_embeddings()<br/>if not exists"]
        Q_LORA{"q_lora?"}
        PREPARE_KBIT["prepare_model_for_kbit_training()"]
        GET_PEFT["get_peft_model()<br/>Apply LoRA adapters"]
        PEFT_MODEL["PeftModel<br/>Base + LoRA Adapters"]
    end
    
    subgraph "Training Setup"
        TRAINER["CPMTrainer<br/>model, tokenizer, args"]
    end
    
    ARGS --> MODEL_ARGS
    ARGS --> TRAIN_ARGS
    ARGS --> LORA_ARGS
    
    MODEL_ARGS --> LOAD_MODEL
    LOAD_MODEL --> BASE_MODEL
    
    BASE_MODEL --> CHECK_FLAGS
    CHECK_FLAGS --> FREEZE_VPM
    CHECK_FLAGS --> CHECK_LORA
    
    CHECK_LORA -->|True| FREEZE_LLM
    FREEZE_LLM --> BUILD_CONFIG
    BUILD_CONFIG --> ADD_METHOD
    ADD_METHOD --> Q_LORA
    
    Q_LORA -->|True| PREPARE_KBIT
    Q_LORA -->|False| GET_PEFT
    PREPARE_KBIT --> GET_PEFT
    
    GET_PEFT --> PEFT_MODEL
    CHECK_LORA -->|False| TRAINER
    PEFT_MODEL --> TRAINER
```

**Sources:** [finetune/finetune.py:167-246]()

### Implementation Details

#### Step 1: Argument Parsing

The training script parses four argument dataclasses using `transformers.HfArgumentParser`:

```python
parser = transformers.HfArgumentParser(
    (ModelArguments, DataArguments, TrainingArguments, LoraArguments)
)
model_args, data_args, training_args, lora_args = parser.parse_args_into_dataclasses()
```

**Sources:** [finetune/finetune.py:169-178]()

#### Step 2: Model Loading

Load the base model with vision initialization via `AutoModel.from_pretrained`:

```python
model = AutoModel.from_pretrained(
    model_args.model_name_or_path,
    trust_remote_code=True,
    torch_dtype=compute_dtype,
    device_map=device_map,
    init_vision=True,
    init_audio=False,
    init_tts=False,
)
```

**Sources:** [finetune/finetune.py:200-208]()

#### Step 3: Parameter Freezing

When `use_lora=True`, all parameters in `model.llm` are frozen. The system enforces that `tune_llm` must be `False` when LoRA is active:

```python
if training_args.use_lora:
    if training_args.use_lora and training_args.tune_llm:
        raise ValueError("The model cannot simultaneously adjust LLM parameters and apply LoRA.")
    
    for name, param in model.llm.named_parameters():
        param.requires_grad = False
```

**Sources:** [finetune/finetune.py:219-225]()

#### Step 4: LoRA Configuration

Build the `LoraConfig` using parameters from `LoraArguments`. Note that `embed_tokens` and `resampler` are added to `modules_to_save` to ensure they remain trainable:

```python
modules_to_save = ['embed_tokens', 'resampler']
if training_args.tune_vision:
    modules_to_save.append('vpm')

lora_config = LoraConfig(
    r=lora_args.lora_r,
    lora_alpha=lora_args.lora_alpha,
    target_modules=lora_args.lora_target_modules,
    lora_dropout=lora_args.lora_dropout,
    bias=lora_args.lora_bias,
    layers_to_transform=lora_args.lora_layers_to_transform,
    modules_to_save=modules_to_save,
)
```

**Sources:** [finetune/finetune.py:226-237]()

#### Step 5: Apply PEFT

Apply LoRA adapters using the `peft` library's `get_peft_model` function:

```python
# Add required method if missing for peft compatibility
if not hasattr(model, 'get_input_embeddings'):
    def get_input_embeddings(self):
        return self.llm.get_input_embeddings()
    model.get_input_embeddings = MethodType(get_input_embeddings, model)

# Prepare for quantized LoRA if enabled
if lora_args.q_lora:
    model = prepare_model_for_kbit_training(
        model, use_gradient_checkpointing=training_args.gradient_checkpointing
    )

# Apply LoRA
model = get_peft_model(model, lora_config)
```

**Sources:** [finetune/finetune.py:238-248]()

---

## Running LoRA Training

### Training Script

The `finetune_lora.sh` script configures and launches LoRA training using `torchrun`:

```bash
#!/bin/bash
MODEL="openbmb/MiniCPM-o-2_6"
DATA="path/to/training_data.json"
LLM_TYPE="qwen" 

torchrun $DISTRIBUTED_ARGS finetune.py \
    --model_name_or_path $MODEL \
    --llm_type $LLM_TYPE \
    --data_path $DATA \
    --use_lora true \
    --tune_vision true \
    --tune_llm false \
    --lora_target_modules "llm\..*layers\.\d+\.self_attn\.(q_proj|k_proj|v_proj|o_proj)" \
    --model_max_length 2048 \
    --deepspeed ds_config_zero2.json \
    --output_dir output/output_lora
```

**Sources:** [finetune/finetune_lora.sh:1-68]()

### Key Arguments

| Argument | Value | Purpose |
|----------|-------|---------|
| `--use_lora` | `true` | Enable LoRA fine-tuning logic in `finetune.py` |
| `--tune_vision` | `true` | Set `model.vpm.requires_grad_(True)` |
| `--tune_llm` | `false` | Required to be false when using LoRA |
| `--lora_target_modules` | Regex | Specify which LLM modules receive adapters |
| `--deepspeed` | JSON path | Use DeepSpeed ZeRO-2 or ZeRO-3 config |

**Sources:** [finetune/finetune.py:214-225](), [finetune/finetune_lora.sh:42-67]()

---

## Loading LoRA Adapters

### Diagram: LoRA Inference Pipeline

```mermaid
graph LR
    subgraph "Checkpoint Structure"
        ADAPTER["LoRA Adapter Directory<br/>adapter_config.json<br/>adapter_model.bin"]
        BASE_PATH["Base Model Path<br/>'base_model_name_or_path'"]
    end
    
    subgraph "Loading Logic"
        AUTO_MODEL["AutoModel.from_pretrained()<br/>(Base Model)"]
        PEFT_LOAD["PeftModel.from_pretrained()<br/>(Apply Adapters)"]
    end
    
    subgraph "Final Entity"
        LORA_MODEL["lora_model<br/>PeftModel instance"]
    end
    
    ADAPTER --> PEFT_LOAD
    BASE_PATH --> AUTO_MODEL
    AUTO_MODEL --> PEFT_LOAD
    PEFT_LOAD --> LORA_MODEL
```

**Sources:** [finetune/readme.md:120-139]()

### Manual Loading Implementation

Load the base model first, then wrap it with the adapter using `PeftModel`:

```python
from peft import PeftModel
from transformers import AutoModel

model_type = "openbmb/MiniCPM-o-2_6"
path_to_adapter = "path_to_your_fine_tuned_checkpoint"

model = AutoModel.from_pretrained(
    model_type,
    trust_remote_code=True
)

lora_model = PeftModel.from_pretrained(
    model,
    path_to_adapter,
    device_map="auto",
    trust_remote_code=True
).eval().cuda()
```

**Sources:** [finetune/readme.md:120-139]()

---

## Memory Requirements

### GPU Memory Comparison

Training memory usage on NVIDIA A100 (80GiB) GPUs with DeepSpeed Zero-3 and gradient checkpointing:

| Method | 2 GPUs | 4 GPUs | 8 GPUs |
|--------|--------|--------|--------|
| **LoRA Fine-tuning** | 14.4 GiB | 13.6 GiB | 13.1 GiB |
| **Full Fine-tuning** | 16.0 GiB | 15.8 GiB | 15.63 GiB |

**Sources:** [finetune/readme.md:142-150]()

### Memory Optimization Strategies

If encountering OOM errors:
1. **Reduce `max_slice_nums`**: Slicing consumes significant tokens. Reducing this in `TrainingArguments` saves memory.
2. **Decrease `model_max_length`**: Sequences are right-padded or truncated to this length in `data_collator`.
3. **Disable `tune_vision`**: Freezing the vision encoder (`model.vpm`) reduces trainable parameters.

**Sources:** [finetune/readme.md:58-60](), [finetune/readme.md:159-209](), [finetune/dataset.py:88-90]()

---

## Training and Data Flow

### Diagram: LoRA Data and Loss Flow

```mermaid
graph TD
    subgraph "Data Preparation"
        DATA["Raw JSON Data"]
        DS["SupervisedDataset<br/>__getitem__"]
        PROC["preprocess()<br/>Image Slicing & Tokenization"]
    end
    
    subgraph "Forward Pass"
        COLLATOR["data_collator()<br/>Batch Padding"]
        CPMTRAINER["CPMTrainer.compute_loss()"]
        PEFT_HOOKS["_enable_peft_forward_hooks()"]
        BASE_FWD["model.base_model(data=inputs)"]
    end
    
    subgraph "Loss Computation"
        LOGITS["outputs.logits"]
        LABELS["inputs['labels']"]
        CE_LOSS["nn.CrossEntropyLoss()"]
    end
    
    DATA --> DS
    DS --> PROC
    PROC --> COLLATOR
    COLLATOR --> CPMTRAINER
    CPMTRAINER --> PEFT_HOOKS
    PEFT_HOOKS --> BASE_FWD
    BASE_FWD --> LOGITS
    LOGITS --> CE_LOSS
    LABELS --> CE_LOSS
```

**Sources:** [finetune/dataset.py:23-85](), [finetune/trainer.py:12-43]()

### Loss Computation in CPMTrainer

The `CPMTrainer` class overrides `compute_loss` to handle LoRA-specific forward passes:

```python
def compute_loss(self, model, inputs, return_outputs=False):
    if not self.args.use_lora:
        outputs = self.model(data = inputs, use_cache=False)
    else:
        # Enable PEFT hooks for adapter activation
        with self.model._enable_peft_forward_hooks(**inputs):
            outputs = self.model.base_model(data = inputs, use_cache=False)
            
    # Standard CrossEntropy on flattened logits
    loss_fct = nn.CrossEntropyLoss()
    logits = outputs.logits.view(-1, self.model.config.vocab_size)
    labels = labels.view(-1).long()
    loss = loss_fct(logits, labels)
    return (loss, outputs) if return_outputs else loss
```

**Sources:** [finetune/trainer.py:12-43]()

---

## Best Practices for LoRA

1. **Target Modules**: Always include `q_proj`, `k_proj`, and `v_proj`. Adding `o_proj` often improves convergence for multimodal tasks.
2. **Modules to Save**: Ensure `embed_tokens` and `resampler` are in `modules_to_save`. The resampler is critical for mapping visual features to the LLM space.
3. **Absolute Paths**: Always use absolute paths for the base model during training and inference to avoid path resolution errors in `adapter_config.json`.
4. **Multi-Image SFT**: For multi-image training, set `MODEL_MAX_LENGTH=4096` in `finetune_lora.sh` to accommodate multiple image tokens.

**Sources:** [finetune/finetune.py:226-236](), [finetune/finetune_lora.sh:18-45](), [finetune/readme.md:60-120]()

---

# Page: Distributed Training with DeepSpeed

# Distributed Training with DeepSpeed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/__init__.py](finetune/__init__.py)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [finetune/ds_config_zero3.json](finetune/ds_config_zero3.json)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_ds.sh](finetune/finetune_ds.sh)
- [finetune/readme.md](finetune/readme.md)

</details>



This document covers the distributed training setup for MiniCPM-V models, focusing on multi-GPU and multi-node training configurations using DeepSpeed and PyTorch's `torchrun`. The integration leverages DeepSpeed's ZeRO (Zero Redundancy Optimizer) technology to handle large-scale multimodal models like MiniCPM-V 2.6 and MiniCPM-o 2.6.

## Overview

The MiniCPM-V repository provides distributed training capabilities through integration with DeepSpeed ZeRO optimization stages (ZeRO-2 and ZeRO-3) and the `transformers.Trainer` ecosystem [finetune/readme.md:4-4](). This architecture supports both full-parameter fine-tuning and Parameter-Efficient Fine-Tuning (LoRA) across distributed clusters [finetune/readme.md:94-118]().

## Distributed Training Architecture

The following diagram illustrates the flow from the shell entry point to the distributed execution environment.

**Training Launch Flow**
```mermaid
graph TD
    subgraph "Execution Layer"
        A["finetune_ds.sh"] -->|executes| B["torchrun"]
        B -->|spawns| C["finetune.py (Process 0...N)"]
    end

    subgraph "Code Entity Space"
        C --> D["transformers.HfArgumentParser"]
        D --> E["ModelArguments/DataArguments/TrainingArguments"]
        E --> F["AutoModel.from_pretrained"]
        F --> G["CPMTrainer"]
    end

    subgraph "DeepSpeed Integration"
        G --> H["ds_config_zero3.json / ds_config_zero2.json"]
        H --> I["DeepSpeed Engine"]
        I --> J["ZeRO Stage 2/3 Partitioning"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style G stroke-width:2px
    style I stroke-width:2px
```
Sources: [finetune/finetune_ds.sh:29-68](), [finetune/finetune.py:167-208](), [finetune/trainer.py:22-22]()

## DeepSpeed ZeRO Configuration

MiniCPM-V utilizes DeepSpeed ZeRO to optimize memory by partitioning states across distributed GPUs.

### ZeRO Stage 2 (ds_config_zero2.json)
ZeRO-2 partitions optimizer states and gradients. It is suitable for scenarios where the model parameters fit within a single GPU's memory but optimizer states do not.

*   **Key Features**: Contiguous gradients, overlap communication, and reduced bucket sizes for synchronization [finetune/ds_config_zero2.json:34-46]().
*   **Offloading**: Supports `offload_optimizer` to CPU to further save VRAM [finetune/ds_config_zero2.json:36-39]().

### ZeRO Stage 3 (ds_config_zero3.json)
ZeRO-3 partitions model parameters in addition to gradients and optimizer states. This is mandatory for full-parameter fine-tuning of larger MiniCPM variants on hardware with limited VRAM.

*   **Parameter Persistence**: Includes thresholds and max live parameters to balance memory and communication overhead [finetune/ds_config_zero3.json:48-50]().
*   **Weight Gathering**: Automatically gathers 16-bit weights on model save for HuggingFace compatibility [finetune/ds_config_zero3.json:51-51]().

**DeepSpeed State Mapping**
```mermaid
graph LR
    subgraph "DeepSpeed Configuration Entities"
        DS_CFG["ds_config_zero3.json"]
        ZERO["zero_optimization"]
        OFFLOAD["offload_param / offload_optimizer"]
    end

    subgraph "finetune.py Implementation"
        TRAIN_FUNC["train()"]
        INIT_MODEL["AutoModel.from_pretrained"]
        DS_CHECK["deepspeed.is_deepspeed_zero3_enabled()"]
    end

    DS_CFG --> ZERO
    ZERO --> OFFLOAD
    TRAIN_FUNC --> DS_CHECK
    DS_CHECK -.->|Controls| INIT_MODEL
```
Sources: [finetune/ds_config_zero3.json:33-52](), [finetune/finetune.py:195-208]()

## Implementation Details

### Distributed Initialization
The script uses `torchrun` to set up the distributed environment. Inside `finetune.py`, the `TrainingArguments` class (inherited from `transformers.TrainingArguments`) detects the DeepSpeed configuration [finetune/finetune.py:42-56]().

```python
if getattr(training_args, "deepspeed", None): 
    training_args.distributed_state.distributed_type = DistributedType.DEEPSPEED
```
Sources: [finetune/finetune.py:180-181]()

### Memory Optimization Techniques

1.  **Gradient Checkpointing**: Enabled via `--gradient_checkpointing true` in the launch script to trade compute for memory [finetune/finetune_ds.sh:65-65]().
2.  **Precision**: Supports `bf16` or `fp16` training. `bf16` is recommended for newer hardware (A100/H100) to maintain numerical stability [finetune/finetune_ds.sh:37-40]().
3.  **Vision/LLM Tuning Toggles**: Memory can be saved by freezing components using `--tune_vision false` or `--tune_llm false` [finetune/finetune_ds.sh:43-44](). In `finetune.py`, this calls `requires_grad_(False)` on `model.vpm` or `model.llm` [finetune/finetune.py:214-217]().

### Memory Usage Statistics (A100 80GB)
Fine-tuning with ZeRO-3, Gradient Checkpointing, and CPU Offloading:

| Fine-tuning Method | GPUs: 2 | GPUs: 4 | GPUs: 8 |
| :--- | :--- | :--- | :--- |
| **LoRA** | 14.4 GiB | 13.6 GiB | 13.1 GiB |
| **Full Parameters** | 16.0 GiB | 15.8 GiB | 15.63 GiB |

Sources: [finetune/readme.md:142-150]()

## Multi-Image Memory Management
When training on multi-image datasets, memory consumption increases significantly due to the number of visual tokens.
*   **Token Calculation**: In version 2.6, one image is 64 tokens. With `slice=9`, a 1344x1344 image uses ~640 tokens [finetune/readme.md:58-58]().
*   **Optimization**: Users should reduce `max_slice_nums` (e.g., to 1) or set `MODEL_MAX_LENGTH=4096` to avoid truncation in multi-image SFT [finetune/readme.md:58-60]().

## Practical Launch Command

The `finetune_ds.sh` script provides a template for launching distributed jobs:

```bash
torchrun --nproc_per_node $GPUS_PER_NODE \
    --nnodes $NNODES \
    --node_rank $NODE_RANK \
    --master_addr $MASTER_ADDR \
    --master_port $MASTER_PORT \
    finetune.py \
    --model_name_or_path $MODEL \
    --deepspeed ds_config_zero3.json \
    --bf16 true \
    --gradient_checkpointing true \
    --per_device_train_batch_size 1
```
Sources: [finetune/finetune_ds.sh:22-67]()

---

# Page: Third-party Training Frameworks

# Third-party Training Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/xinferenc_demo_image/xinference_register_model1.png](assets/xinferenc_demo_image/xinference_register_model1.png)
- [assets/xinferenc_demo_image/xinference_register_model2.png](assets/xinferenc_demo_image/xinference_register_model2.png)
- [assets/xinferenc_demo_image/xinference_search_box.png](assets/xinferenc_demo_image/xinference_search_box.png)
- [assets/xinferenc_demo_image/xinference_webui_button.png](assets/xinferenc_demo_image/xinference_webui_button.png)
- [docs/llamafactory_train_and_infer.md](docs/llamafactory_train_and_infer.md)
- [docs/swift_train_and_infer.md](docs/swift_train_and_infer.md)
- [docs/xinference_infer.md](docs/xinference_infer.md)

</details>



This document covers the integration and usage of external training and inference frameworks with MiniCPM models. These frameworks provide alternative approaches to the native training pipeline, offering different optimization strategies, user interfaces, and deployment options.

The frameworks documented here focus on training, fine-tuning, and inference capabilities. For information about the native MiniCPM training pipeline, see [Training Configuration]() and [Distributed Training]().

## Framework Overview

The MiniCPM ecosystem supports integration with several established third-party frameworks that extend the model's training and inference capabilities beyond the native implementation.

```mermaid
graph TB
    subgraph "MiniCPM Core"
        A["MiniCPM Models"]
        B["Native CPMTrainer"]
        C["Model Checkpoints"]
    end
    
    subgraph "Third-party Frameworks"
        D["SWIFT Framework"]
        E["Xinference Platform"]
        F["LLaMA-Factory"]
    end
    
    subgraph "Framework Functions"
        D1["swift.llm.inference"]
        D2["swift sft"]
        E1["xinference CLI"]
        F1["llamafactory-cli train"]
        F2["llamafactory-cli export"]
    end
    
    A --> D
    A --> E
    A --> F
    
    D --> D1
    D --> D2
    E --> E1
    F --> F1
    F --> F2
    
    C --> D
    C --> E
    C --> F
```

**Third-party Framework Integration Architecture**

Sources: [docs/swift_train_and_infer.md:1-135](), [docs/xinference_infer.md:1-67](), [docs/llamafactory_train_and_infer.md:1-305]()

## LLaMA-Factory

LLaMA-Factory provides a standardized workflow for fine-tuning MiniCPM models, including the `MiniCPM-V-4`, `MiniCPM-o-2_6`, and `MiniCPM-V-2_6` variants [docs/llamafactory_train_and_infer.md:15-19]().

### Installation

```bash
git clone --depth 1 https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e ".[torch,metrics,deepspeed,minicpm_v]"
```
Sources: [docs/llamafactory_train_and_infer.md:24-29]()

### Dataset Preparation

LLaMA-Factory uses a message-based JSON format for image, video, and audio datasets [docs/llamafactory_train_and_infer.md:31-34]().

*   **Image**: Uses `<image>` placeholder in `messages` and an `images` list [docs/llamafactory_train_and_infer.md:44-68]().
*   **Video**: Uses `<video>` placeholder and a `videos` list [docs/llamafactory_train_and_infer.md:130-146]().
*   **Audio**: Uses `<audio>` placeholder and an `audios` list (specifically for `MiniCPM-o-2_6`) [docs/llamafactory_train_and_infer.md:182-207]().

### Training and Export

Training is managed via YAML configurations and the `llamafactory-cli` [docs/llamafactory_train_and_infer.md:243-249]().

| Parameter | Value Example | Description |
| :--- | :--- | :--- |
| `finetuning_type` | `lora` | Adaptation method [docs/llamafactory_train_and_infer.md:264]() |
| `lora_target` | `q_proj,v_proj` | Targeted attention modules [docs/llamafactory_train_and_infer.md:265]() |
| `template` | `minicpm_o` / `minicpm_v` | Model-specific prompt template [docs/llamafactory_train_and_infer.md:269]() |

To merge and export the model:
```shell
llamafactory-cli export configs/minicpmo_2_6_lora_sft_export.yaml
```
Sources: [docs/llamafactory_train_and_infer.md:300-305]()

## SWIFT Framework

SWIFT (Scalable lightWeight Infrastructure for Fine-Tuning) supports both LoRA and full parameter training for models like `MiniCPM-Llama3-V-2_5` [docs/swift_train_and_infer.md:17-20]().

### SWIFT Python API

The programmatic interface allows direct integration into Python workflows.

```mermaid
graph LR
    subgraph "SWIFT Entity Mapping"
        M["ModelType.minicpm_v_v2_5_chat"]
        T["get_template"]
        I["inference"]
        S["inference_stream"]
    end
    
    subgraph "Code Execution"
        M -->|"Loaded by"| G["get_model_tokenizer"]
        T -->|"Used by"| I
        I -->|"Returns"| R["response, history"]
    end
```

**SWIFT Code Entity Workflow**

Key functions:
*   `get_model_tokenizer()`: Loads the model and tokenizer with specific `dtype` and `device_map` [docs/swift_train_and_infer.md:65-67]().
*   `get_template()`: Constructs the template for special tokens and image processing [docs/swift_train_and_infer.md:69]().
*   `inference()`: Standard response generation [docs/swift_train_and_infer.md:74]().
*   `inference_stream()`: Streaming output for real-time applications [docs/swift_train_and_infer.md:80]().

Sources: [docs/swift_train_and_infer.md:53-89]()

### Training Configuration

SWIFT requires training data in JSONL format with `query`, `response`, and `images` fields [docs/swift_train_and_infer.md:92-98]().

*   **LoRA**: Targets `k` and `v` weights by default [docs/swift_train_and_infer.md:101]().
*   **Full Parameter**: Triggered by setting `--lora_target_modules ALL` [docs/swift_train_and_infer.md:111-116]().
*   **Merging**: Use `swift infer --merge_lora true` to combine adapters with the base model [docs/swift_train_and_infer.md:131-134]().

## Xinference Platform

Xinference is a unified inference platform providing a Web UI and API for serving MiniCPM models [docs/xinference_infer.md:1-2]().

### Deployment Workflow

```mermaid
graph TD
    subgraph "Xinference Process Space"
        CLI["'xinference' command"]
        WEB["Web UI Interface"]
        REG["'Register Model' Button"]
    end
    
    subgraph "Model Configuration"
        ENG["Engine: Transformers"]
        FMT["Format: pytorch"]
        GPU["N-GPU: auto"]
    end
    
    CLI --> WEB
    WEB --> REG
    REG --> ENG
    REG --> FMT
    REG --> GPU
```

**Xinference Deployment Mapping**

1.  **Launch**: Start the server via `xinference` CLI [docs/xinference_infer.md:15]().
2.  **Model Selection**: Search for "MiniCPM-Llama3-V-2_5" in the Web UI [docs/xinference_infer.md:18-22]().
3.  **Local Registration**: If models are pre-downloaded, use the "Register Model" workflow to point to local paths [docs/xinference_infer.md:38-48]().
4.  **Inference**: Once launched, the "Chat" button opens an interface for image uploads and text queries [docs/xinference_infer.md:60-62]().

Sources: [docs/xinference_infer.md:1-67]()

## Framework Comparison

| Feature | LLaMA-Factory | SWIFT | Xinference |
| :--- | :--- | :--- | :--- |
| **Training Support** | LoRA, Full Parameter | LoRA, Full Parameter | Inference Only |
| **Data Modalities** | Image, Video, Audio | Image | Image |
| **Interface** | CLI / YAML | CLI / Python API | Web UI / CLI |
| **LoRA Merging** | `llamafactory-cli export` | `swift infer --merge_lora` | N/A |
| **Primary Use Case** | Flexible Fine-tuning | Training & Python Integration | Unified Serving/API |

Sources: [docs/llamafactory_train_and_infer.md:1-305](), [docs/swift_train_and_infer.md:1-135](), [docs/xinference_infer.md:1-67]()

---

# Page: Deployment and APIs

# Deployment and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a high-level overview of the deployment options and API interfaces available for the MiniCPM-V and MiniCPM-o model series. The repository supports a wide range of serving methods, from local Python scripts and Gradio demos to high-performance streaming servers and edge-optimized mobile applications.

For specific implementation details, refer to the child pages linked in each section.

## Deployment Options Overview

MiniCPM models are designed for "ultra-efficient" deployment across diverse hardware. The ecosystem supports several high-performance backends and community-driven deployment paths:

*   **Cloud & Server-side**: High-throughput serving via [vLLM](https://github.com/vllm-project/vllm/pull/23586), [SGLang](https://github.com/sgl-project/sglang/pull/9610), and [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory/pull/9022).
*   **Local & CPU**: Efficient inference on consumer hardware using [llama.cpp](https://github.com/ggml-org/llama.cpp/pull/15575) and [Ollama](https://github.com/ollama/ollama/pull/12078).
*   **Mobile & Edge**: Specialized support for iOS (iPhone/iPad), Android, and HarmonyOS, utilizing on-device NPU/GPU acceleration.

For details, see [Deployment Options Overview](#4.1).

Sources: [README.md:29-32](), [README.md:59-61](), [docs/minicpm_v4dot5_en.md:19-19]()

## Python API and Gradio Demos

The repository provides direct Python interfaces and interactive web demos for rapid prototyping. The core inference logic is often encapsulated in classes like `MiniCPMVChat`, `MiniCPMV2_5`, and `MiniCPMV2_6`.

```mermaid
graph LR
    subgraph "Python Interface"
        A[chat.py] --> B[MiniCPMV2_6 Class]
        A --> C[MiniCPMV2_5 Class]
        A --> D[OmniLMM12B Class]
    end

    subgraph "Web Demos"
        E[web_demo_2.6.py] --> B
        F[web_demo_2.5.py] --> C
    end

    B --> G[AutoModel.chat]
    C --> G
    D --> H[OmniLMMForCausalLM]
```

These demos support features like multi-image input, video understanding, and multi-GPU inference using `accelerate` for device mapping.

For details, see [Python API and Gradio Demos](#4.2).

Sources: [chat.py:163-163](), [chat.py:186-186](), [chat.py:86-86](), [README_zh.md:68-68]()

## Streaming API Server

For real-time applications, particularly the omnimodal **MiniCPM-o** series, a FastAPI-based `model_server.py` is provided. This server handles full-duplex interactions where input and output streams (video, audio, text, speech) do not block each other.

### Server Architecture
```mermaid
graph TB
    subgraph "FastAPI Server"
        A["model_server.py"] --> B["StreamManager"]
        B --> C["VadOptions"]
    end

    subgraph "Endpoints"
        D["/chat/completions (REST)"]
        E["/ws/stream (WebSocket)"]
    end

    subgraph "Omni-modal Logic"
        B --> F["minicpmo_model.init_tts"]
        B --> G["vad_utils.VadOptions"]
    end

    D --> A
    E --> A
```

The server supports session management, Voice Activity Detection (VAD), and integration with a Vue.js frontend for live multimodal "calls."

For details, see [Streaming API Server](#4.3).

Sources: [docs/api.md:7-16](), [docs/api.md:166-168](), [README.md:34-34]()

## CPU and Edge Deployment

MiniCPM-V 4.6 and 4.5 are highly optimized for edge devices. Through the use of **GGUF** formats and frameworks like **llama.cpp**, models can run efficiently on mobile CPUs and GPUs.

*   **iOS/iPadOS**: Native apps are available that leverage the unified 3D-Resampler for high-FPS video understanding on mobile hardware.
*   **Ollama**: One-click deployment for local models on Mac, Linux, and Windows.

For details, see [CPU and Edge Deployment](#4.4).

Sources: [README.md:32-32](), [README.md:60-61](), [docs/minicpm_v4dot5_en.md:10-10]()

## Quantization and Optimization

To reduce memory footprint and improve Time-to-First-Token (TTFT), the repository supports various quantization methods:
*   **Standard Quantization**: `int4`, `int8` (via BitsAndBytes).
*   **Format-Specific**: `GGUF` for llama.cpp, `AWQ` for high-throughput GPU serving.
*   **Techniques**: Intra-ViT early compression in MiniCPM-V 4.6 reduces visual encoding costs by over 50%.

| Method | Target Hardware | Key Benefit |
| :--- | :--- | :--- |
| **INT4** | Mobile/Consumer GPU | Significant VRAM reduction |
| **GGUF** | CPU / Apple Silicon | Portability and local speed |
| **AWQ** | Data Center GPU | High throughput serving |

For details, see [Quantization and Optimization](#4.5).

Sources: [README.md:32-32](), [docs/minicpm_v4dot5_en.md:19-19](), [README_zh.md:59-59]()

---

# Page: Deployment Options Overview

# Deployment Options Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4_en.md](docs/minicpm_v4_en.md)
- [docs/minicpm_v4_zh.md](docs/minicpm_v4_zh.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the deployment pathways available for the MiniCPM-V and MiniCPM-o model series. It covers model format options, inference frameworks, hardware targets, and application interfaces. The MiniCPM series is specifically designed for **strong performance and efficient deployment on devices**, ranging from high-end cloud GPUs to mobile platforms like iOS, Android, and HarmonyOS [README.md:29-32]().

For detailed information about specific deployment methods, see:
- Python API and Gradio demos: **4.2**
- Streaming API server implementation: **4.3**
- CPU and edge deployment details: **4.4**
- Quantization techniques: **4.5**

---

## Deployment Pathways Architecture

The MiniCPM ecosystem supports multiple pathways from model storage to end-user applications. The following diagram bridges the conceptual deployment space with specific code entities and repositories.

### Deployment Flow: From Source to Hardware
```mermaid
graph TB
    subgraph "Model Source"
        HF["Hugging Face Hub<br/>openbmb/MiniCPM-V-4.6<br/>openbmb/MiniCPM-o-4_5"]
        MS["ModelScope<br/>Mirror Repository"]
    end
    
    subgraph "Model Formats & Entities"
        FP16["Full Precision<br/>(BF16/FP16)"]
        INT4["int4 Quantized<br/>(openbmb/MiniCPM-V-4_6-int4)"]
        GGUF["GGUF Format<br/>(16 size variants)"]
        AWQ["AWQ Quantized<br/>(AutoAWQ)"]
    end
    
    subgraph "Inference Frameworks"
        TRANS["transformers<br/>AutoModel.from_pretrained"]
        VLLM["vLLM<br/>High-throughput<br/>(vllm-project/vllm)"]
        SGLANG["SGLang<br/>Memory efficient<br/>(sgl-project/sglang)"]
        LLAMACPP["llama.cpp<br/>CPU/Metal inference"]
        OLLAMA["Ollama<br/>(ollama.com/openbmb)"]
    end
    
    subgraph "Application Layer"
        CHAT_PY["chat.py<br/>MiniCPMVChat class"]
        SERVER["model_server.py<br/>FastAPI / WebSocket"]
        WEB_DEMO["web_demo_2.6.py<br/>Gradio UI"]
        MOBILE["MiniCPM-V-Apps<br/>iOS/Android/HarmonyOS"]
    end
    
    HF --> FP16
    HF --> INT4
    HF --> GGUF
    HF --> AWQ
    
    FP16 --> TRANS
    FP16 --> VLLM
    FP16 --> SGLANG
    INT4 --> TRANS
    GGUF --> LLAMACPP
    GGUF --> OLLAMA
    AWQ --> VLLM
    
    TRANS --> CHAT_PY
    TRANS --> SERVER
    TRANS --> WEB_DEMO
    LLAMACPP --> MOBILE
    
    CHAT_PY --> CLOUD["Cloud GPU (A100/H100)"]
    SERVER --> CLOUD
    MOBILE --> EDGE["Edge (iPhone/iPad/Android)"]
```
**Sources:** [README.md:24-34](), [README.md:59-65](), [docs/minicpm_v4dot5_en.md:19-21]()

---

## Model Format Options

MiniCPM models are available in multiple formats optimized for different deployment scenarios. The latest **MiniCPM-V 4.6** introduces an **intra-ViT early compression technique** that reduces visual encoding costs by 50% and supports mixed 4x/16x visual token compression [README.md:32]().

### Format Selection Matrix

| Format | Parameters | VRAM (Approx) | Hardware Target | Loading Entity |
| :--- | :--- | :--- | :--- | :--- |
| **BF16/FP16** | 1.3B - 9B | 4GB - 19GB | Cloud GPU | `AutoModel.from_pretrained(..., torch_dtype=torch.bfloat16)` |
| **int4** | 1.3B - 9B | 2GB - 8GB | Consumer GPU | `AutoModel.from_pretrained(..., load_in_4bit=True)` |
| **GGUF** | 1.3B - 9B | 2GB - 8GB | CPU / Mobile | `llama.cpp` / `Ollama` |
| **AWQ** | 8B - 9B | 8GB - 10GB | High-throughput GPU | `vLLM` / `AutoAWQ` |

**Sources:** [README.md:32-34](), [docs/minicpm_v4dot5_en.md:19](), [docs/minicpm_v4_en.md:5-11]()

---

## Inference Framework Comparison

### Framework Feature Matrix

| Framework | Primary Backend | Throughput | Best For | Code Entry Point |
| :--- | :--- | :--- | :--- | :--- |
| **Transformers** | PyTorch | Moderate | Research / Prototyping | `model.chat()` [README.md:154]() |
| **vLLM** | Custom CUDA | Very High | Multi-user / API Serving | `vllm.LLM` [README.md:59]() |
| **SGLang** | Custom | High | Structured Generation | `sglang.Runtime` [README.md:59]() |
| **llama.cpp** | C++/Metal | Moderate | CPU / Apple Silicon | `minicpmv-cli` [README.md:61]() |
| **Ollama** | llama.cpp | Moderate | Local CLI Usage | `ollama run` [README.md:61]() |

### Code Entity Association
The following diagram maps high-level framework names to the specific classes and files within the ecosystem.

```mermaid
graph LR
    subgraph "Natural Language Space"
        VLLM_SERV["vLLM Deployment"]
        TRANS_SERV["Transformers API"]
        EDGE_SERV["Edge/Mobile Deployment"]
        STREAM_SERV["Real-time Streaming"]
    end

    subgraph "Code Entity Space"
        VLLM_CODE["vLLM Integration<br/>(vllm/model_executor/models/minicpmv.py)"]
        CHAT_CLASS["MiniCPMVChat Class<br/>(chat.py)"]
        APP_CODE["MiniCPM-V-Apps<br/>(iOS/Android Native)"]
        FASTAPI_CODE["model_server.py<br/>(FastAPI/WebSocket)"]
    end

    VLLM_SERV -.-> VLLM_CODE
    TRANS_SERV -.-> CHAT_CLASS
    EDGE_SERV -.-> APP_CODE
    STREAM_SERV -.-> FASTAPI_CODE
```
**Sources:** [README.md:41-43](), [README.md:59-64](), [docs/api.md:118-120]()

---

## Hardware Target Architecture

### 1. Cloud & Desktop GPU
*   **MiniCPM-V 4.5/4.6**: Optimized for high-throughput using `vLLM` and `SGLang`. V4.5 (8B) surpasses Qwen2.5-VL 72B in efficiency while V4.6 (1.3B) achieves ~1.5x throughput compared to Qwen3.5-0.8B [README.md:32](), [docs/minicpm_v4dot5_en.md:8]().
*   **MiniCPM-o 4.5**: Supports **full-duplex multimodal live streaming** on GPUs, enabling simultaneous vision, audio, and speech processing [README.md:34]().

### 2. Edge & Mobile (NPU/GPU/CPU)
*   **iOS/Android/HarmonyOS**: MiniCPM-V 4.6 and 4.0 are specifically optimized for mobile platforms. On an iPhone 16 Pro Max, MiniCPM-V 4.0 delivers <2s first token delay and >17 tokens/s decoding [README.md:32](), [docs/minicpm_v4_en.md:11]().
*   **Apple Silicon**: Supported via `llama.cpp` with Metal acceleration, running efficiently on iPad M4 and Mac [docs/minicpm_v4dot5_zh.md:142-155]().

### 3. CPU-Only
*   Utilizes **GGUF** format and `llama.cpp` for efficient inference on standard desktop or server CPUs without requiring dedicated GPUs [docs/minicpm_v4dot5_en.md:19]().

**Sources:** [README.md:32-34](), [docs/minicpm_v4dot5_en.md:10-12](), [docs/minicpm_v4_en.md:10-11]()

---

## Application Interface Options

### API and Server Entry Points
MiniCPM provides several ways to interface with the models programmatically:

1.  **Chat Completions API**: Hosted endpoint at `https://api.modelbest.cn/v1/chat/completions` supporting both text and vision-language requests for V4.6 and o4.5 [docs/api.md:11-16]().
2.  **Streaming Server (`model_server.py`)**: A FastAPI-based server supporting WebSockets for real-time interaction, particularly for the MiniCPM-o series' full-duplex capabilities [README.md:43](), [docs/api.md:166-169]().
3.  **Local Demos**:
    *   `web_demo_2.6.py`: Gradio interface for image and video understanding [README.md:49]().
    *   `web_demo_o.py`: Specifically for MiniCPM-o real-time interaction [README.md:43]().

### Integration Checklist
*   **For High Throughput**: Use `vLLM` or `SGLang` [README.md:59]().
*   **For Mobile Apps**: Use the `MiniCPM-V-Apps` repository for native iOS/Android implementation [README.md:32]().
*   **For Quick Prototyping**: Use the `transformers` library with `model.chat()` [README.md:154]().
*   **For Real-time Audio/Video**: Use the `MiniCPM-o 4.5` Realtime API [docs/api.md:168]().

**Sources:** [README.md:32-34](), [README.md:41-43](), [docs/api.md:3-30](), [docs/minicpm_v4dot5_en.md:19]()

---

# Page: Python API and Gradio Demos

# Python API and Gradio Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/gif_cases/ticket.gif](assets/gif_cases/ticket.gif)
- [assets/worldmap_ck.jpg](assets/worldmap_ck.jpg)
- [chat.py](chat.py)
- [requirements.txt](requirements.txt)
- [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py](web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py)
- [web_demos/minicpm-o_2.6/web_server/src/views/home/index.vue](web_demos/minicpm-o_2.6/web_server/src/views/home/index.vue)

</details>



This document covers the direct Python API for programmatic inference with MiniCPM-V models and the setup of interactive Gradio web demonstrations. These interfaces provide straightforward ways to integrate MiniCPM-V models into applications or quickly test model capabilities through a web UI.

For high-throughput production deployment with streaming support, see [Streaming API Server](#4.3). For optimized CPU and mobile deployment, see [CPU and Edge Deployment](#4.4).

## Overview

The repository provides two primary interfaces for local model inference:

1.  **Python API** - Direct programmatic access via `chat.py` module, suitable for integrating models into Python applications.
2.  **Gradio Demos** - Interactive web UI for testing and demonstration purposes, including specialized versions for MiniCPM-V 2.5, 2.6, and MiniCPM-o 2.6.

Both interfaces support the full range of MiniCPM-V model capabilities including single-image, multi-image, and video understanding.

**Sources:** [chat.py:1-280](), [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:1-220]()

## Python API Architecture

### Core Class Hierarchy

The Python API is structured around a unified `MiniCPMVChat` wrapper class that automatically selects the appropriate model-specific implementation based on the model path.

Title: "MiniCPMVChat Class Selection and Model Mapping"
```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"]
    end
    
    subgraph "chat.py API Layer"
        MiniCPMVChat["MiniCPMVChat<br/>(Unified Wrapper)<br/>line 259"]
    end
    
    subgraph "Model-Specific Implementations"
        OmniLMM12B["OmniLMM12B<br/>(12B params)<br/>line 86"]
        MiniCPMV25["MiniCPMV2_5<br/>(Llama3-V 2.5)<br/>line 163"]
        MiniCPMV26["MiniCPMV2_6<br/>(V 2.6 + multi-GPU)<br/>line 186"]
        MiniCPMV["MiniCPMV<br/>(V 2.0)<br/>line 139"]
    end
    
    subgraph "Transformers Layer"
        AutoModel["transformers.AutoModel"]
        AutoTokenizer["transformers.AutoTokenizer"]
    end
    
    subgraph "Hardware"
        GPU["CUDA Device"]
        MultiGPU["Multiple GPUs"]
    end
    
    User --> MiniCPMVChat
    MiniCPMVChat -->|"'12B' in path"| OmniLMM12B
    MiniCPMVChat -->|"'Llama3-V' in path"| MiniCPMV25
    MiniCPMVChat -->|"'V-2_6' in path"| MiniCPMV26
    MiniCPMVChat -->|"default"| MiniCPMV
    
    OmniLMM12B --> AutoModel
    MiniCPMV25 --> AutoModel
    MiniCPMV26 --> AutoModel
    MiniCPMV --> AutoModel
    
    AutoModel --> AutoTokenizer
    AutoModel --> GPU
    MiniCPMV26 -->|"multi_gpus=True"| MultiGPU
```

**Model Selection Logic:** The `MiniCPMVChat.__init__` method examines the model path string to determine which implementation to instantiate:
*   Paths containing `'12B'` → `OmniLMM12B` [chat.py:265-266]()
*   Paths containing `'MiniCPM-Llama3-V'` → `MiniCPMV2_5` [chat.py:267-268]()
*   Paths containing `'MiniCPM-V-2_6'` → `MiniCPMV2_6` [chat.py:269-270]()
*   Otherwise → `MiniCPMV` (base implementation) [chat.py:271-272]()

**Sources:** [chat.py:259-280]()

### Input/Output Data Flow

Title: "Natural Language Space to Code Entity Space: Inference Pipeline"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'What is in this image?'"]
        UserImg["Binary Image Data"]
    end

    subgraph "Code Entity Space (chat.py)"
        InputDict["input dict<br/>{image, question}"]
        Base64Decode["base64.b64decode<br/>line 227"]
        JSONParse["json.loads<br/>line 231"]
        ContentParse["Content Loop<br/>line 234-248"]
    end
    
    subgraph "Model Execution"
        ModelChat["model.chat()<br/>line 251"]
        Generation["Inference<br/>sampling=True"]
    end
    
    subgraph "Result Space"
        Answer["Text Response<br/>(String)"]
    end
    
    UserQuery --> JSONParse
    UserImg --> InputDict
    InputDict --> Base64Decode
    JSONParse --> ContentParse
    Base64Decode --> ContentParse
    ContentParse --> ModelChat
    ModelChat --> Generation
    Generation --> Answer
```

**Message Format:** The API accepts messages in a specific JSON structure where each message has a `role` (user/assistant) and `content` field. The content can be either a string or a list of mixed text/image elements for multi-modal inputs.

**Sources:** [chat.py:223-256]()

## Basic Python API Usage

### Single-Image Inference

The simplest usage pattern involves loading a model and calling the `chat()` method with an image and text query. The `MiniCPMVChat` class handles the conversion from the generic input dictionary to the internal `model.chat` call.

**Key Implementation Details:**
*   Images must be base64-encoded strings in the `input` dictionary [chat.py:225-229]().
*   Conversation history is passed as a JSON-serialized list [chat.py:231]().
*   The wrapper handles model-specific preprocessing automatically, such as `PIL.Image` conversion [chat.py:227]().

**Sources:** [chat.py:223-256]()

### Multi-Image Conversations

For MiniCPM-V 2.6, the API supports multi-image inputs by embedding images directly in the message content list. The `MiniCPMV2_6.chat` implementation iterates through the `msgs` and decodes any content of `type: image`.

**Content Type Processing:**
*   **String:** Direct text input.
*   **List[Dict]:** Mixed content with `type` field indicating `'text'` or `'image'` [chat.py:241-243]().

Each image in the content list is decoded from base64 to `PIL.Image` on-the-fly using `io.BytesIO` [chat.py:244-246]().

**Sources:** [chat.py:234-248]()

### Multi-GPU Inference

The `MiniCPMV2_6` class supports distributing model layers across multiple GPUs for systems with limited per-GPU memory.

**Device Map Strategy:**
*   First and last layers (embeddings, LM head) and vision components are pinned to the same device [chat.py:198-201]().
*   Middle LLM layers are distributed across available GPUs [chat.py:202-211]().
*   Specific module classes like `SiglipVisionTransformer` and `Qwen2DecoderLayer` are kept intact to avoid splitting across devices [chat.py:197]().

**Memory Allocation:** The implementation uses `infer_auto_device_map` with a default `max_memory` hint of `10GB` per GPU [chat.py:196]().

**Sources:** [chat.py:186-221]()

## Gradio Web Demos

The repository provides several specialized Gradio scripts for different model versions, primarily located in the `web_demos/` directory.

### Demo Setup and Dependencies

Gradio demos require the `gradio` package and often `modelscope_studio` for advanced multimodal input components.

**Key Requirements:**
*   `gradio==4.41.0` [requirements.txt:32]()
*   `modelscope_studio` (mgr) [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:17]()
*   `decord` for video frame extraction [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:8]()

**Sources:** [requirements.txt:32-35](), [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:1-17]()

### MiniCPM-o 2.6 Gradio Demo

The `chatbot_web_demo_o2.6.py` script provides a sophisticated interface for the omni-modal 2.6 model, supporting text, image, and video inputs.

Title: "Gradio Web Demo Logic Flow"
```mermaid
graph TB
    subgraph "Gradio Frontend (mgr.MultimodalInput)"
        UI["Web UI<br/>line 119"]
        Submit["Submit Button"]
    end

    subgraph "Data Encoding (web_demo_o2.6.py)"
        EncImg["encode_image()<br/>(Resize/BICUBIC)<br/>line 148"]
        EncVid["encode_video()<br/>(decord/Sampling)<br/>line 173"]
        EncMM["encode_mm_file()<br/>line 206"]
    end

    subgraph "Backend Logic"
        ChatFn["chat() function<br/>line 126"]
        ModelChat["model.chat()<br/>line 129"]
    end

    UI --> EncMM
    EncMM --> EncImg
    EncMM --> EncVid
    EncImg --> ChatFn
    EncVid --> ChatFn
    ChatFn --> ModelChat
```

**Video Processing:**
Videos are processed by `encode_video` using `VideoReader` [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:180](). It performs uniform sampling to extract a maximum of `MAX_NUM_FRAMES` (64) [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:71, 185-186]().

**Image Resizing:**
Images are resized if they exceed `max_size = 448*16` pixels to maintain performance while preserving aspect ratio [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:155-164]().

**Sources:** [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:70-211]()

### Gradio Components and UI

The demo utilizes `modelscope_studio` (imported as `mgr`) to provide a `MultimodalInput` component, which enables:
*   `upload_image_button_props`: Multiple image selection [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:120]().
*   `upload_video_button_props`: Single video selection [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:121]().

The UI also includes standard Gradio sliders for generation parameters:
*   `Decode Type`: Choice between 'Beam Search' and 'Sampling' [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:86-91]().

**Sources:** [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py:85-124]()

## API Reference

### MiniCPMVChat Class

The primary entry point for the Python API.

| Method | Description | Source |
| :--- | :--- | :--- |
| `__init__(model_path, multi_gpus)` | Initializes the specific model wrapper based on path strings. | [chat.py:259-280]() |
| `chat(input)` | Decodes base64 images and JSON questions to perform inference. | [chat.py:223-256]() |

### Model-Specific Implementations

#### MiniCPMV2_6
*   **Precision:** `torch.bfloat16` [chat.py:194]().
*   **Attention:** Uses `sdpa` (Scaled Dot Product Attention) [chat.py:193]().
*   **Multi-GPU:** Manually dispatches layers using `load_checkpoint_and_dispatch` [chat.py:214]().

#### MiniCPMV2_5
*   **Precision:** `torch.float16` [chat.py:165]().
*   **Inference:** Direct `model.chat` call with `sampling=True` and `temperature=0.7` [chat.py:177-183]().

#### OmniLMM12B
*   **Inference:** Uses `model.generate_vllm` [chat.py:97]().
*   **Parameters:** `repetition_penalty=1.1`, `top_k=30`, `top_p=0.9` [chat.py:106-108]().

**Sources:** [chat.py:86-221]()

---

# Page: Streaming API Server

# Streaming API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_o2.6.txt](requirements_o2.6.txt)
- [web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py](web_demos/minicpm-o_2.6/chatbot_web_demo_o2.6.py)
- [web_demos/minicpm-o_2.6/model_server.py](web_demos/minicpm-o_2.6/model_server.py)
- [web_demos/minicpm-o_2.6/web_server/make_ssl_cert.sh](web_demos/minicpm-o_2.6/web_server/make_ssl_cert.sh)
- [web_demos/minicpm-o_2.6/web_server/src/views/home/index.vue](web_demos/minicpm-o_2.6/web_server/src/views/home/index.vue)
- [web_demos/minicpm-o_2.6/web_server/vite.config.js](web_demos/minicpm-o_2.6/web_server/vite.config.js)

</details>



This page documents the FastAPI-based streaming server implementation ([web_demos/minicpm-o_2.6/model_server.py]()) that provides real-time audio/text generation capabilities for MiniCPM-o 2.6. The server supports HTTP endpoints and WebSocket connections for bidirectional streaming, with integrated voice activity detection (VAD) and session management.

The streaming server is primarily used for real-time voice conversations and multimodal live streaming scenarios.

## System Architecture Overview

The streaming system is built around a FastAPI server that provides multiple communication protocols for real-time interaction. The core implementation resides in the `StreamManager` class which orchestrates model inference, audio processing, and session management.

### FastAPI Server Architecture

Title: FastAPI Server Structure
```mermaid
graph TB
    subgraph "FastAPI Application"
        app["app = FastAPI()"]
        startup["@app.on_event('startup')"]
        shutdown["@app.on_event('shutdown')"]
    end
    
    subgraph "Core Management"
        StreamManager["StreamManager Class"]
        check_activity["check_activity() Task"]
        session_id["self.session_id Counter"]
        uid["self.uid Tracker"]
    end
    
    subgraph "HTTP Endpoints"
        stream_post["/stream [POST]"]
        completions["/completions [POST]"] 
        stop_post["/stop [POST]"]
        feedback_post["/feedback [POST]"]
        init_options["/init_options [POST]"]
        health["/health [GET]"]
    end
    
    subgraph "WebSocket Endpoints"
        ws_stream["/ws/stream [WebSocket]"]
        websocket_stream["websocket_stream() Function"]
    end
    
    subgraph "Response Types"
        JSONResponse["JSONResponse"]
        StreamingResponse["StreamingResponse"]
        generate_sse_response["generate_sse_response()"]
    end
    
    app --> startup
    app --> shutdown
    startup --> check_activity
    
    app --> stream_post
    app --> completions
    app --> stop_post
    app --> feedback_post
    app --> init_options
    app --> health
    app --> ws_stream
    
    stream_post --> StreamManager
    completions --> StreamManager
    ws_stream --> websocket_stream
    websocket_stream --> StreamManager
    
    completions --> generate_sse_response
    generate_sse_response --> StreamingResponse
    stream_post --> JSONResponse
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:53-936]()

## Core Streaming Components

### StreamManager Class Architecture

The `StreamManager` class serves as the central coordinator for all streaming operations, managing model state, audio processing, and real-time interactions.

Title: StreamManager Internal Logic
```mermaid
graph TB
    subgraph State_Management["State Management"]
        uid_field["self.uid"]
        session_id_field["self.session_id"] 
        conversation_started["self.conversation_started: threading.Event"]
        is_streaming_complete["self.is_streaming_complete: threading.Event"]
        stop_response["self.stop_response: bool"]
    end
    
    subgraph Audio_Pipeline["Audio Processing Pipeline"]
        vad_sequence["self.vad_sequence: List"]
        audio_prefill["self.audio_prefill: List"] 
        audio_input["self.audio_input: List"]
        vad_options["self.vad_options: VadOptions"]
        audio_chunk["self.audio_chunk = 200"]
    end
    
    subgraph Model_Integration["Model Integration"]
        minicpmo_model["self.minicpmo_model: AutoModel"]
        minicpmo_tokenizer["self.minicpmo_tokenizer"]
        target_dtype["self.target_dtype = torch.bfloat16"]
        device["self.device = 'cuda:0'"]
    end
    
    subgraph Core_Methods["Core Methods"]
        process_message["process_message(message)"]
        prefill["prefill()"]
        vad_check_audio_bytes["vad_check_audio_bytes(audio_bytes)"]
        generate["generate()"]
        sys_prompt_init["sys_prompt_init(msg_type)"]
    end
    
    subgraph Timeout_Management["Timeout Management"]
        last_request_time["self.last_request_time"]
        last_stream_time["self.last_stream_time"]
        timeout["self.timeout = 900"]
        stream_timeout["self.stream_timeout = 3"]
    end
    
    process_message --> vad_sequence
    process_message --> audio_prefill
    vad_check_audio_bytes --> vad_sequence
    prefill --> minicpmo_model
    generate --> minicpmo_model
    sys_prompt_init --> minicpmo_model
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:62-130]()

### Voice Activity Detection Pipeline

The VAD system processes incoming audio streams to detect speech segments and trigger model responses at appropriate moments. It uses a sequence-based buffer to determine if speech has started or ended.

Title: VAD Decision Flow
```mermaid
graph LR
    subgraph Audio_Input["Audio Input Processing"]
        audio_bytes["audio_bytes (WAV)"]
        vad_sequence_buffer["self.vad_sequence (length=5)"]
        merge_wav_files["self.merge_wav_files()"]
    end
    
    subgraph VAD_Analysis["VAD Analysis"]
        vad_utils["vad_utils.run_vad()"]
        vad_options_config["self.vad_options"]
        dur_vad["dur_vad (speech duration)"]
        vad_threshold["vad_threshold = 0.2"]
    end
    
    subgraph Stream_Control["Stream Control"]
        stream_started["self.stream_started"]
        calculate_rms["calculate_rms(audio)"]
        vad_time["self.vad_time"]
        speaking_time_stamp["self.speaking_time_stamp"]
    end
    
    subgraph Decision_Logic["Decision Logic"]
        rms_check["RMS > 0.002"]
        duration_check["dur_vad > 0.4"]
        silence_check["dur_vad < threshold"]
        time_check["time - vad_time >= 0.6"]
    end
    
    audio_bytes --> vad_sequence_buffer
    vad_sequence_buffer --> merge_wav_files
    merge_wav_files --> vad_utils
    vad_utils --> dur_vad
    
    calculate_rms --> rms_check
    dur_vad --> duration_check
    rms_check --> stream_started
    duration_check --> stream_started
    
    dur_vad --> silence_check
    silence_check --> time_check
    time_check --> is_streaming_complete
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:385-414](), [web_demos/minicpm-o_2.6/vad_utils.py]()

## API Endpoints and Communication Protocols

### HTTP Streaming Endpoints

The system provides both HTTP POST endpoints and WebSocket connections for different streaming scenarios.

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/stream` | POST | Process audio/image chunks and update VAD state | `JSONResponse` |
| `/completions` | POST | Generate streaming responses via Server-Sent Events | `StreamingResponse` (SSE) |
| `/ws/stream` | WebSocket | Real-time bidirectional communication for voice/video | WebSocket messages |
| `/stop` | POST | Halt ongoing generation immediately | `JSONResponse` |
| `/feedback` | POST | Collect user feedback for the session | `JSONResponse` |
| `/init_options` | POST | Configure voice profiles (female/male) and options | `JSONResponse` |

Sources: [web_demos/minicpm-o_2.6/model_server.py:613-657](), [web_demos/minicpm-o_2.6/model_server.py:658-733](), [web_demos/minicpm-o_2.6/model_server.py:776-821]()

### WebSocket Message Flow

The WebSocket implementation allows for lower latency by keeping a persistent connection open for audio chunk delivery.

Title: WebSocket Interaction Sequence
```mermaid
sequenceDiagram
    participant Client
    participant websocket_stream
    participant StreamManager
    participant MiniCPMo_Model
    
    Client->>websocket_stream: WebSocket connection with uid
    websocket_stream->>websocket_stream: websocket.accept()
    
    loop Message Processing
        Client->>websocket_stream: JSON message with audio/image
        websocket_stream->>StreamManager: process_message()
        StreamManager->>StreamManager: vad_check_audio_bytes()
        
        alt Speech detected
            StreamManager->>StreamManager: prefill()
            StreamManager->>MiniCPMo_Model: streaming_prefill()
        end
        
        websocket_stream->>Client: Success response
    end
    
    Client->>websocket_stream: Request completions
    StreamManager->>MiniCPMo_Model: streaming_generate()
    
    loop Audio Generation
        MiniCPMo_Model->>StreamManager: Audio chunk + text
        StreamManager->>Client: Base64 audio + text (SSE)
    end
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:658-733](), [web_demos/minicpm-o_2.6/model_server.py:735-775]()

## Real-time Processing Pipeline

### Audio Processing and Generation

The system processes incoming audio in chunks and generates responses using the MiniCPM-o model's streaming capabilities, including TTS integration.

Title: Audio Processing and Generation Pipeline
```mermaid
graph TB
    subgraph Input_Processing["Input Processing"]
        base64_decode["base64.b64decode(audio_data)"]
        librosa_load["librosa.load(sr=16000, mono=True)"]
        soundfile_read["soundfile.read(audio_bytes)"]
        merge_wav_files_func["self.merge_wav_files()"]
    end
    
    subgraph Model_Inference["Model Inference"]
        streaming_prefill["model.streaming_prefill()"]
        streaming_generate["model.streaming_generate()"]
        session_id_param["session_id=str(self.session_id)"]
    end
    
    subgraph Output_Generation["Output Generation"]
        audio_wav["r['audio_wav']"]
        sampling_rate["r['sampling_rate']"]
        text_output["r['text']"]
        soundfile_write["soundfile.write(buffer, audio_wav, sr)"]
        base64_encode["base64.b64encode(buffer.getvalue())"]
    end
    
    subgraph Streaming_Control["Streaming Control"]
        cycle_wait_time["self.cycle_wait_time = 12800/24000 + 0.15"]
        speaking_time_stamp_update["self.speaking_time_stamp += cycle_wait_time"]
    end
    
    base64_decode --> librosa_load
    librosa_load --> merge_wav_files_func
    merge_wav_files_func --> streaming_prefill
    streaming_prefill --> streaming_generate
    
    streaming_generate --> audio_wav
    streaming_generate --> sampling_rate
    streaming_generate --> text_output
    
    audio_wav --> soundfile_write
    soundfile_write --> base64_encode
    
    audio_wav --> speaking_time_stamp_update
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:489-561](), [web_demos/minicpm-o_2.6/model_server.py:416-481]()

### Session and Context Management

The system maintains conversation context across multiple interactions using session IDs and manages KV cache memory efficiently.

Title: Session and Context Management
```mermaid
graph TB
    subgraph Session_Lifecycle["Session Lifecycle"]
        session_id_init["self.session_id = 233"]
        session_increment["self.session_id += 1"]
        past_session_id["self.past_session_id"]
    end
    
    subgraph Context_Management["Context Management"]
        llm_past_key_values["model.llm_past_key_values"]
        kv_cache_size["shape[2] > 8192"]
        context_clear["Clear KV cache when > 8192"]
    end
    
    subgraph Prompt_Initialization["Prompt Initialization"] 
        sys_prompt_init_func["sys_prompt_init(msg_type)"]
        audio_voice_clone_prompt["audio_voice_clone_prompt"]
        ref_path_selection["ref_path selection"]
    end
    
    subgraph Customization_Options["Customization Options"]
        customized_options["self.customized_options"]
        use_audio_prompt["use_audio_prompt: 1=default, 2=female, 3=male"]
    end
    
    session_id_init --> sys_prompt_init_func
    sys_prompt_init_func --> audio_voice_clone_prompt
    
    llm_past_key_values --> kv_cache_size
    kv_cache_size --> context_clear
    context_clear --> session_increment
    
    customized_options --> use_audio_prompt
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:206-289](), [web_demos/minicpm-o_2.6/model_server.py:290-310](), [web_demos/minicpm-o_2.6/model_server.py:593-599]()

## Configuration and Deployment

### Server Configuration

The streaming server supports various configuration options via command line arguments.

| Configuration | Default Value | Purpose |
|---------------|---------------|---------|
| `--port` | 32550 | Server listening port |
| `--model` | "openbmb/MiniCPM-o-2_6" | Model path or local path |
| `target_dtype` | `torch.bfloat16` | Precision for model weights |
| `device` | "cuda:0" | GPU device for inference |
| `timeout` | 900 seconds | Maximum session inactivity before reset |
| `stream_timeout` | 3 seconds | Threshold for detecting end of stream |

Sources: [web_demos/minicpm-o_2.6/model_server.py:56-59](), [web_demos/minicpm-o_2.6/model_server.py:89-124]()

### Dependencies

The streaming system requires specific libraries for audio handling and web services.

| Category | Packages |
|----------|----------|
| **Web Server** | `fastapi`, `uvicorn`, `aiofiles` |
| **Audio** | `librosa`, `soundfile`, `torchaudio`, `vocos`, `vector-quantize-pytorch` |
| **Model** | `transformers`, `torch`, `accelerate`, `timm` |
| **Frontend** | `vue`, `vite`, `element-plus` |

Sources: [requirements_o2.6.txt:1-24](), [web_demos/minicpm-o_2.6/web_server/vite.config.js:1-79]()

### Monitoring and Cleanup

The server includes a background task to monitor session activity and clean up resources for timed-out sessions.

Title: Lifecycle Monitoring
```mermaid
graph LR
    subgraph Application_Lifecycle["Application Lifecycle"]
        startup_event["@app.on_event('startup')"]
        check_activity_task["asyncio.create_task(check_activity())"]
    end
    
    subgraph Health_Monitoring["Health Monitoring"]
        activity_checker["check_activity() loop"]
        is_timed_out["is_timed_out()"]
        no_active_stream["no_active_stream()"]
    end
    
    subgraph Session_Cleanup["Session Cleanup"]
        reset_method["reset()"]
        clear_method["clear()"]
        timeout_check["time.time() - last_request_time > 900"]
    end
    
    startup_event --> check_activity_task
    check_activity_task --> activity_checker
    activity_checker --> is_timed_out
    activity_checker --> no_active_stream
    
    is_timed_out --> timeout_check
    timeout_check --> reset_method
    no_active_stream --> clear_method
```

Sources: [web_demos/minicpm-o_2.6/model_server.py:604-612](), [web_demos/minicpm-o_2.6/model_server.py:562-571](), [web_demos/minicpm-o_2.6/model_server.py:193-205]()

---

# Page: CPU and Edge Deployment

# CPU and Edge Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/minicpmv4.6/v46_android_cn_refraction.gif](assets/minicpmv4.6/v46_android_cn_refraction.gif)
- [assets/minicpmv4.6/v46_harmonyos_cn_menu.gif](assets/minicpmv4.6/v46_harmonyos_cn_menu.gif)
- [assets/minicpmv4/iphone_cn.gif](assets/minicpmv4/iphone_cn.gif)
- [assets/minicpmv4/iphone_cn_funny_points.gif](assets/minicpmv4/iphone_cn_funny_points.gif)
- [assets/minicpmv4/iphone_en.gif](assets/minicpmv4/iphone_en.gif)
- [assets/minicpmv4/iphone_en_information_extraction.gif](assets/minicpmv4/iphone_en_information_extraction.gif)
- [assets/minicpmv4/minicpm-v-4-case.png](assets/minicpmv4/minicpm-v-4-case.png)
- [docs/api.md](docs/api.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



This page details the deployment of MiniCPM-V and MiniCPM-o models on resource-constrained environments, including local CPUs and mobile devices (iOS, Android, and HarmonyOS). The MiniCPM series is specifically architected for high efficiency, utilizing advanced compression and quantization to enable real-time multimodal interaction on edge hardware.

## Overview

The MiniCPM-V 4.6 and MiniCPM-o 4.5 models are designed for "pocket-sized" multimodal understanding [README.md:5-5](). Key to their edge performance is the **intra-ViT early compression technique** (from LLaVA-UHD v4), which reduces visual encoding costs by over 50% and supports mixed 4x/16x visual token compression [README.md:32-32]().

### Deployment Ecosystem

```mermaid
graph TD
    subgraph "Model_Assets"
        M_V46["MiniCPM-V 4.6 (1.3B)"]
        M_V45["MiniCPM-V 4.5 (8B)"]
        M_O45["MiniCPM-o 4.5 (9B)"]
    end

    subgraph "Quantization_Formats"
        GGUF["GGUF (Q2_K - Q8_0)"]
        INT4["Native int4"]
        AWQ["AWQ"]
    end

    subgraph "Inference_Backends"
        LCPP["llama.cpp"]
        OLL["Ollama"]
        VLLM["vLLM / SGLang"]
    end

    subgraph "Edge_Platforms"
        IOS["iOS (iPhone/iPad)"]
        AND["Android"]
        HOS["HarmonyOS"]
        CPU["Local CPU (Mac/PC)"]
    end

    M_V46 --> GGUF
    M_V45 --> INT4
    M_O45 --> AWQ

    GGUF --> LCPP
    GGUF --> OLL
    INT4 --> VLLM

    LCPP --> CPU
    LCPP --> IOS
    OLL --> CPU
    VLLM --> CPU
    
    IOS -.-> AND
    AND -.-> HOS
```
Sources: [README.md:32-34](), [docs/minicpm_v4dot5_en.md:19-19]()

---

## llama.cpp and Ollama Support

MiniCPM models are officially integrated into the `llama.cpp` and `Ollama` ecosystems, enabling high-performance CPU inference and simplified local deployment.

### llama.cpp Integration
The repository supports GGUF (GPT-Generated Unified Format) for CPU-based inference. 
- **MiniCPM-V 4.5**: Officially supported in `llama.cpp` [docs/minicpm_v4dot5_en.md:19-19]().
- **MiniCPM-V 2.6**: Supported in the official `llama.cpp` repository since August 2024 [README_zh.md:61-61]().
- **MiniCPM-o 2.6**: Requires the OpenBMB local fork for full functionality until the upstream merge is complete [README.md:64-64]().

### Ollama One-Click Deployment
Users can deploy models using the official `openbmb` Ollama repository [README.md:61-61]().
- **Command**: `ollama run openbmb/minicpm-o2.6` [README.md:61-61]().
- **Status**: MiniCPM-V 4.5 support is actively being merged into the official Ollama branch [README.md:59-59]().

### CPU Deployment Logic

```mermaid
graph LR
    subgraph "Data_Flow"
        IMG["Image/Video Input"]
        TXT["Text Prompt"]
        GGUF_M["GGUF Model File"]
    end

    subgraph "llama_cpp_Engine"
        V_ENC["vision_encoder"]
        L_CTX["llama_context"]
        KV_C["KV Cache"]
        SIMD["SIMD Optimization"]
    end

    subgraph "Output"
        STREAM["Streaming Text"]
    end

    IMG --> V_ENC
    TXT --> L_CTX
    GGUF_M --> L_CTX
    V_ENC --> L_CTX
    L_CTX --> KV_C
    KV_C --> SIMD
    SIMD --> STREAM
```
Sources: [README.md:59-61](), [README_zh.md:70-72]()

---

## Mobile and On-Device Deployment

MiniCPM-V 4.6 is the most edge-friendly model to date, achieving ~1.5x token throughput compared to Qwen3.5-0.8B on mobile hardware [README.md:32-32]().

### Supported Platforms
1.  **iOS (iPhone/iPad)**: Optimized native app support. The models run on iPad M4 with real-time video understanding [README_zh.md:142-142]().
2.  **Android**: Deployment code and edge adaptation are open-sourced for Android devices [README.md:32-32]().
3.  **HarmonyOS**: Native support for Huawei's ecosystem [README.md:32-32]().

### Mobile Capabilities
- **Real-time Multimodal Live Streaming**: Supported by MiniCPM-o 4.5, matching Gemini 2.5 Flash in vision and speech performance [README.md:34-34]().
- **Efficiency**: MiniCPM-V 4.6 uses mixed 4x/16x visual token compression to balance performance and battery life on mobile devices [README.md:32-32]().

### On-Device Hardware Mapping

| Platform | Inference Backend | Hardware Acceleration |
| :--- | :--- | :--- |
| **iOS** | `llama.cpp` / CoreML | Apple Neural Engine (ANE) / GPU |
| **Android** | NCNN / llama.cpp | NPU / Vulkan GPU |
| **HarmonyOS** | Native Edge Adaptor | On-device NPU |

Sources: [README.md:32-34](), [README_zh.md:30-31](), [docs/minicpm_v4dot5_zh.md:142-142]()

---

## Quantization and Optimization

To fit large multimodal models into mobile memory (e.g., 8GB - 12GB RAM), the repository provides several quantization options.

### Formats and Sizes
- **GGUF**: Available in 16 different sizes (Q2_K, Q4_K_M, Q8_0, etc.) [docs/minicpm_v4dot5_en.md:19-19]().
- **Native int4**: Provides a balance of speed and accuracy for GPU/NPU execution [README_zh.md:59-59]().
- **AWQ**: Optimized for high-throughput inference [docs/minicpm_v4dot5_en.md:19-19]().

### Video Token Compression (3D-Resampler)
MiniCPM-V 4.5 and 4.6 utilize a **Unified 3D-Resampler** that compresses 6 video frames (448x448) into only 64 tokens [docs/minicpm_v4dot5_en.md:10-10](). This is a 96x compression rate compared to standard MLLMs (which would use ~1,536 tokens), significantly reducing the computational load on mobile CPUs [docs/minicpm_v4dot5_en.md:29-29]().

### Edge Optimization Flow

```mermaid
graph TB
    subgraph "Input_Space"
        VID["Video Stream (10 FPS)"]
        DOC["High-Res PDF (1.8M pixels)"]
    end

    subgraph "Code_Entity_Space"
        RESAMP["Unified 3D-Resampler"]
        UHD["LLaVA-UHD Architecture"]
        QUANT["Quantization (int4/GGUF)"]
    end

    subgraph "Execution_Space"
        ANE["Apple Neural Engine"]
        NPU["Android/Harmony NPU"]
        CPU_SIMD["CPU SIMD (AVX/NEON)"]
    end

    VID --> RESAMP
    DOC --> UHD
    RESAMP --> QUANT
    UHD --> QUANT
    QUANT --> ANE
    QUANT --> NPU
    QUANT --> CPU_SIMD
```
Sources: [docs/minicpm_v4dot5_en.md:10-15](), [docs/minicpm_v4dot5_en.md:29-29]()

---

## Quick Start for Edge Deployment

### 1. Local CPU (Ollama)
```bash
# Pull the optimized MiniCPM-o 2.6 model
ollama run openbmb/minicpm-o2.6
```
[README.md:61-61]()

### 2. iOS Deployment
1.  Download the **MiniCPM-V-Apps** source from the official OpenBMB GitHub [README.md:24-24]().
2.  Follow the instructions in `DOWNLOAD.md` to fetch the GGUF weights [README.md:24-24]().
3.  Compile using Xcode for your target iPhone/iPad device [README_zh.md:54-54]().

### 3. API Fallback
For devices that cannot handle local inference, the repository provides a **Chat Completions API** endpoint at `https://api.modelbest.cn/v1` which supports vision-language requests [docs/api.md:12-13]().

Sources: [README.md:24-24](), [docs/api.md:12-16](), [README_zh.md:54-54]()

---

# Page: Quantization and Optimization

# Quantization and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/llavabench_compare_3.png](assets/llavabench_compare_3.png)
- [assets/llavabench_compare_phi3.png](assets/llavabench_compare_phi3.png)
- [assets/minicpmv4.6/throughput-zh.png](assets/minicpmv4.6/throughput-zh.png)
- [assets/minicpmv4.6/throughput.png](assets/minicpmv4.6/throughput.png)
- [assets/minicpmv4.6/ttft-zh.png](assets/minicpmv4.6/ttft-zh.png)
- [assets/minicpmv4.6/ttft.png](assets/minicpmv4.6/ttft.png)
- [assets/phi3_vision_comparison.jpg](assets/phi3_vision_comparison.jpg)
- [docs/compare_with_phi-3_vision.md](docs/compare_with_phi-3_vision.md)

</details>



This page documents the quantization methods, memory optimizations, and performance tuning techniques available for MiniCPM-V and MiniCPM-o models. These techniques enable efficient deployment across various hardware platforms, from high-end GPUs to mobile devices and CPUs.

---

## Quantization Overview

MiniCPM models support multiple quantization formats to balance model quality, inference speed, and memory consumption. Quantization reduces the precision of model weights and activations, enabling deployment on resource-constrained devices while maintaining strong performance.

### Available Quantization Formats

```mermaid
graph TB
    subgraph "Source Models"
        FP16["Full Precision Models<br/>FP16/BF16<br/>~19GB GPU RAM"]
    end
    
    subgraph "Quantization Formats"
        INT4["int4 Quantization<br/>~8GB GPU RAM<br/>Minimal quality loss"]
        GGUF["GGUF Format<br/>16 size variants<br/>CPU optimized"]
        AWQ["AWQ Quantization<br/>GPU optimized<br/>vLLM compatible"]
    end
    
    subgraph "Deployment Targets"
        GPU["GPU Inference<br/>CUDA/ROCm<br/>8-19GB VRAM"]
        CPU["CPU Inference<br/>llama.cpp/Ollama<br/>6-8 tokens/s"]
        MOBILE["Mobile Devices<br/>iPad/iPhone<br/>Real-time capable"]
        NPU["Edge NPU<br/>Qualcomm QNN<br/>150x faster encoding"]
    end
    
    FP16 --> INT4
    FP16 --> GGUF
    FP16 --> AWQ
    
    INT4 --> GPU
    INT4 --> MOBILE
    GGUF --> CPU
    GGUF --> MOBILE
    GGUF --> NPU
    AWQ --> GPU
```

**Sources:** [docs/compare_with_phi-3_vision.md:4-6]()

| Format | Precision | Memory | Quality Loss | Primary Use Case |
|--------|-----------|--------|--------------|------------------|
| FP16/BF16 | 16-bit | ~19GB | None (baseline) | High-end GPU inference |
| int4 | 4-bit | ~8GB | Minimal | Mid-range GPU, mobile |
| GGUF (Q4_K_M) | 4-bit | ~5GB | Low | CPU inference |
| GGUF (Q2_K) | 2-bit | ~3GB | Moderate | Resource-constrained CPU |
| AWQ | 4-bit | ~8GB | Minimal | High-throughput GPU serving |

---

## Model Variants and Locations

### MiniCPM-V 4.5

The MiniCPM-V 4.5 model is optimized for high-performance inference with significant memory savings through quantization.

**Supported Quantization:**
- **int4**: Delivers smooth inference with only **8GB of GPU memory** [docs/compare_with_phi-3_vision.md:4-6]().
- **GGUF**: Multiple variants optimized for llama.cpp and mobile deployment.
- **AWQ**: Supported for high-throughput serving.

### MiniCPM-V 4.6 Performance Benchmarks

MiniCPM-V 4.6 introduces further optimizations in Time to First Token (TTFT) and overall throughput.

#### Time to First Token (TTFT)
MiniCPM-V 4.6 exhibits superior responsiveness compared to competitors like Phi-3-vision.

| Model | TTFT (ms) |
|-------|-----------|
| MiniCPM-V 4.6 | ~200-300ms |
| Phi-3-vision | Higher latency |

**Sources:** [assets/minicpmv4.6/ttft.png](), [assets/minicpmv4.6/ttft-zh.png](), [docs/compare_with_phi-3_vision.md:4-6]()

#### Throughput Comparison
The model maintains high token generation rates even under quantization.

| Format | Throughput (Tokens/s) |
|--------|-----------------------|
| FP16 | ~50 |
| int4 | ~45 |

**Sources:** [assets/minicpmv4.6/throughput.png](), [assets/minicpmv4.6/throughput-zh.png]()

---

## Token Density Optimization

MiniCPM models achieve state-of-the-art token density, which is a key factor in reducing memory overhead and increasing speed.

```mermaid
graph LR
    subgraph "Visual Processing Pipeline"
        IMG["Input Image"]
        ENC["SigLIP Vision Encoder"]
        RES["Resampler"]
        LLM["LLM Backbone"]
    end
    
    IMG --> ENC
    ENC --> RES
    RES -- "Compressed Tokens" --> LLM
    
    subgraph "Optimization Impact"
        DENSITY["High Token Density<br/>2822 pixels/token"]
        SPEED["Faster Inference<br/>Reduced LLM workload"]
        MEMORY["Lower KV Cache<br/>Fewer tokens stored"]
    end
    
    RES --> DENSITY
    DENSITY --> SPEED
    DENSITY --> MEMORY
```

**Technical Details:**
- **Token Density**: MiniCPM-V 2.5/4.5 achieves high pixel-to-token ratios, requiring fewer tokens to represent high-resolution images compared to Phi-3-vision [docs/compare_with_phi-3_vision.md:4-6]().
- **Performance**: MiniCPM-Llama3-V 2.5 exhibits lower latency and better throughput even without quantization compared to similar scale models [docs/compare_with_phi-3_vision.md:4-6]().

**Sources:** [docs/compare_with_phi-3_vision.md:4-6]()

---

## Quantization Methods Implementation

### int4 Quantization

The int4 version is the recommended path for consumer GPUs. It reduces the memory footprint from ~19GB to ~8GB [docs/compare_with_phi-3_vision.md:4-6]().

**Implementation Logic:**
The model weights are quantized to 4-bit integers while maintaining the activations in higher precision (typically BF16 or FP16) to preserve reasoning capabilities.

### GGUF and llama.cpp

The GGUF format allows for CPU-based inference and is the primary format for mobile deployment (iOS/Android).

**Available Sizes:**
- **Q4_K_M**: Recommended for most users.
- **Q8_0**: Near-lossless quality for high-end CPUs.
- **Q2_K**: Ultra-compressed for low-RAM mobile devices.

---

## Performance Tuning and Hardware Requirements

### GPU Memory Requirements

| Model Variant | Precision | Min. VRAM | Recommended VRAM |
|---------------|-----------|-----------|------------------|
| MiniCPM-V 4.5 | FP16 | 19GB | 24GB (RTX 3090/4090) |
| MiniCPM-V 4.5 | int4 | 8GB | 12GB (RTX 3060/4070) |

**Sources:** [docs/compare_with_phi-3_vision.md:4-6]()

### Multilingual Performance
Even when quantized, MiniCPM-Llama3-V 2.5 maintains stronger multilingual capabilities than competitors like Phi-3-vision on benchmarks such as LLaVA Bench [docs/compare_with_phi-3_vision.md:17-19]().

**Sources:** [assets/llavabench_compare_phi3.png](), [docs/compare_with_phi-3_vision.md:17-19]()

---

## Code Entity Association

The following diagram bridges the optimization concepts to the specific code entities and assets within the repository.

```mermaid
graph TB
    subgraph "Quantization Assets"
        INT4_FILE["int4 Model Weights"]
        GGUF_FILE["GGUF Model Files"]
        TTFT_IMG["assets/minicpmv4.6/ttft.png"]
        THROUGHPUT_IMG["assets/minicpmv4.6/throughput.png"]
    end

    subgraph "Logic & Comparison"
        DOC_COMP["docs/compare_with_phi-3_vision.md"]
        LLAVA_BENCH["assets/llavabench_compare_phi3.png"]
    end

    subgraph "System Performance"
        TTFT_VAL["TTFT Benchmark"]
        THR_VAL["Throughput Benchmark"]
        MEM_VAL["Memory Optimization"]
    end

    DOC_COMP --> TTFT_VAL
    DOC_COMP --> THR_VAL
    DOC_COMP --> MEM_VAL

    TTFT_VAL --- TTFT_IMG
    THR_VAL --- THROUGHPUT_IMG
    MEM_VAL --- INT4_FILE
    
    LLAVA_BENCH --- DOC_COMP
```

**Sources:** [docs/compare_with_phi-3_vision.md:1-28](), [assets/minicpmv4.6/ttft.png](), [assets/minicpmv4.6/throughput.png]()

---

## Summary of Optimization Benefits

1.  **Memory Efficiency**: int4 quantization reduces VRAM requirements by over 50%, enabling 8GB GPU inference [docs/compare_with_phi-3_vision.md:4-6]().
2.  **Latency**: MiniCPM-V 4.6 provides industry-leading TTFT (Time to First Token) [assets/minicpmv4.6/ttft.png]().
3.  **Throughput**: Optimized token density ensures high generation speeds even on consumer hardware [assets/minicpmv4.6/throughput.png]().
4.  **Versatility**: Support for GGUF and AWQ allows deployment from cloud servers to mobile edge devices [docs/compare_with_phi-3_vision.md:4-6]().

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_mm/README.md](eval_mm/README.md)
- [eval_mm/README_zh.md](eval_mm/README_zh.md)

</details>



This document provides a technical overview of the evaluation and testing framework for the MiniCPM-V repository. It details how to assess model performance across various multimodal benchmarks, including Visual Question Answering (VQA) and general vision-language tasks using OpenCompass.

For detailed setup instructions and task-specific scripts, see [VQA Evaluation Framework](#5.1). For a comprehensive analysis of performance metrics across datasets, see [Benchmark Results](#5.2).

## High-Level Evaluation Architecture

The evaluation ecosystem is divided into two primary pipelines: the **OpenCompass (vlmevalkit)** integration for broad benchmarking and the **vqaeval** framework for specialized VQA tasks.

```mermaid
graph TD
    subgraph "Evaluation Ecosystem"
        ROOT["eval_mm/"]
        ROOT --> OC["vlmevalkit/"]
        ROOT --> VQA["vqaeval/"]
    end

    subgraph "OpenCompass Pipeline (vlmevalkit)"
        OC --> OC_SCR["scripts/run_inference.sh"]
        OC_SCR --> OC_CFG["vlmeval/config.py"]
        OC_CFG --> OC_MODS["Model Adapters: MiniCPM_V, MiniCPM_o_2_6, etc."]
    end

    subgraph "VQA Pipeline (vqaeval)"
        VQA --> VQA_SCR["shell/run_inference.sh"]
        VQA --> VQA_ARGS["eval_utils/getargs.py"]
        VQA --> VQA_MODS["models/MiniCPM/minicpmv.py"]
    end

    OC_MODS -.-> LLM["Natural Language Space (LLM Backbone)"]
    VQA_MODS -.-> LLM
    LLM --> OUT["Benchmark Scores / JSON Answers"]
```
**Sources:** [eval_mm/README.md:1-54](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:1-20]()

## OpenCompass Integration

MiniCPM-V utilizes the `vlmevalkit` (OpenCompass) for standardized evaluation across a wide array of benchmarks such as MMMU, MathVista, and MME.

### Model Configurations
The framework defines model wrappers in `vlmeval/config.py` to map benchmark identifiers to specific MiniCPM-V classes and HuggingFace model paths.

| Model Identifier | Code Entity | Model Path |
| :--- | :--- | :--- |
| `MiniCPM-V-2_6` | `MiniCPM_V_2_6` | `openbmb/MiniCPM-V-2_6` |
| `MiniCPM-o-2_6` | `MiniCPM_o_2_6` | `openbmb/MiniCPM-o-2_6` |
| `MiniCPM-Llama3-V-2_5` | `MiniCPM_Llama3_V` | `openbmb/MiniCPM-Llama3-V-2_5` |

**Sources:** [eval_mm/README.md:27-36](), [eval_mm/README_zh.md:204-212]()

### Execution Workflow
Inference is triggered via `scripts/run_inference.sh`, which accepts a `MODELNAME` and a `DATALIST`. For certain benchmarks like MME, manual modification of `use_cot` in `vlmeval/vlm/minicpm_v.py` may be required to enable Chain-of-Thought reasoning.

**Sources:** [eval_mm/README.md:20-50](), [eval_mm/README_zh.md:47-51]()

## VQA Evaluation Framework

The `vqaeval` directory contains specialized logic for high-resolution document and text understanding tasks, specifically **TextVQA**, **DocVQA**, and **DocVQATest**.

### Evaluation Pipeline and Data Flow
The following diagram illustrates how the `vqaeval` framework bridges raw image/text data to the model's internal processing logic.

```mermaid
graph LR
    subgraph "Code Entity Space"
        GA["getargs.py"] -- "Parses" --> ARGS["Command Line Args"]
        ARGS -- "Configures" --> RUN["shell/run_inference.sh"]
        RUN -- "Calls" --> M_BASE["MiniCPM_V Class"]
        M_BASE -- "Invokes" --> GEN["generate() / generate_with_interleaved()"]
    end

    subgraph "Natural Language & Image Space"
        IMG["Input Images (DocVQA/TextVQA)"] --> GEN
        PROMPT["'Answer the question directly...'"] --> GEN
        GEN --> ANS["Predicted Text Answer"]
    end
```
**Sources:** [eval_mm/vqaeval/eval_utils/getargs.py:4-62](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:56-92](), [eval_mm/README.md:111-143]()

### Key Evaluator Classes
The framework provides distinct adapters in `eval_mm/vqaeval/models/MiniCPM/minicpmv.py`:
*   **`MiniCPM_V`**: The base evaluator for early V-series models [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-93]().
*   **`MiniCPM_V_2_6`**: Includes dynamic image resizing logic to handle high-resolution inputs up to 1344x1344 [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:95-192]().
*   **`MiniCPM_o_2_6`**: Configured for omni-modal tasks, specifically setting `init_vision=True` while disabling audio components for pure VQA benchmarks [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:195-304]().

## Image Preprocessing and Optimization

For 2.6 series models, the evaluation framework implements a specific resizing strategy to maintain performance on smaller images by scaling them up to a target resolution of 1344x1344 before inference.

| Model Series | Precision | Max New Tokens | Generation Strategy |
| :--- | :--- | :--- | :--- |
| MiniCPM-V | `float16` | 100 | Beam Search (num_beams=3) |
| MiniCPM-V 2.6 | `bfloat16` | 100 | Dynamic Resize + Beam Search |
| MiniCPM-o 2.6 | `bfloat16` | 100 | SDPA Attention + Interleaved Support |

**Sources:** [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:11-15](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:120-125](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:205-221]()

---

### Detailed Sub-topics
- For detailed setup of VQA datasets and execution of the evaluation scripts, see **[VQA Evaluation Framework](#5.1)**.
- For a full breakdown of the latest benchmark scores and comparisons against industry standards, see **[Benchmark Results](#5.2)**.

---

# Page: VQA Evaluation Framework

# VQA Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_mm/vlmevalkit/run.py](eval_mm/vlmevalkit/run.py)
- [eval_mm/vlmevalkit/scripts/run_inference.sh](eval_mm/vlmevalkit/scripts/run_inference.sh)
- [eval_mm/vlmevalkit/vlmeval/dataset/__init__.py](eval_mm/vlmevalkit/vlmeval/dataset/__init__.py)
- [eval_mm/vlmevalkit/vlmeval/dataset/dude.py](eval_mm/vlmevalkit/vlmeval/dataset/dude.py)
- [eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py](eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py)
- [eval_mm/vqaeval/eval.py](eval_mm/vqaeval/eval.py)
- [eval_mm/vqaeval/eval_utils/getargs.py](eval_mm/vqaeval/eval_utils/getargs.py)
- [eval_mm/vqaeval/models/MiniCPM/minicpmv.py](eval_mm/vqaeval/models/MiniCPM/minicpmv.py)
- [eval_mm/vqaeval/shell/run_inference.sh](eval_mm/vqaeval/shell/run_inference.sh)

</details>



The VQA Evaluation Framework provides standardized evaluation scripts and model wrappers for assessing MiniCPM model performance on Visual Question Answering (VQA) tasks. This framework supports multiple VQA benchmarks including docVQA, textVQA, and OCRBench, enabling systematic measurement of document understanding and text recognition capabilities.

For broader benchmark results and performance analysis across all tasks, see [Benchmark Results](#5.2). For information about training and fine-tuning models before evaluation, see [Training and Fine-tuning](#3).

## Overview

The evaluation framework is organized under the `eval_mm/vqaeval/` directory and consists of:

- **Model Wrapper Classes**: Unified interfaces for different MiniCPM model variants.
- **Dataset Handlers**: Support for docVQA, textVQA, and other VQA benchmarks [eval_mm/vqaeval/eval.py:11]().
- **Argument Parsing**: Flexible command-line configuration for evaluation runs [eval_mm/vqaeval/eval_utils/getargs.py:4-62]().
- **Generation Methods**: Standard and interleaved image-text generation modes [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:34-92]().

The framework abstracts model-specific differences, allowing consistent evaluation across MiniCPM-V, MiniCPM-V 2.6, and MiniCPM-o 2.6 variants with minimal configuration changes.

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:1-304](), [eval_mm/vqaeval/eval_utils/getargs.py:1-62](), [eval_mm/vqaeval/eval.py:22-38]()

## System Architecture

```mermaid
graph TB
    subgraph "Evaluation Entry Point"
        CLI["Command Line Arguments<br/>parse_args()"]
        CONFIG["Evaluation Configuration<br/>--eval_textVQA<br/>--eval_docVQA<br/>--eval_docVQATest"]
    end
    
    subgraph "Dataset Sources"
        TEXTVQA_IMG["textVQA Images<br/>--textVQA_image_dir"]
        TEXTVQA_ANN["textVQA Annotations<br/>--textVQA_ann_path"]
        DOCVQA_IMG["docVQA Images<br/>--docVQA_image_dir"]
        DOCVQA_ANN["docVQA Annotations<br/>--docVQA_ann_path"]
        DOCVQATEST_IMG["docVQATest Images<br/>--docVQATest_image_dir"]
        DOCVQATEST_ANN["docVQATest Annotations<br/>--docVQATest_ann_path"]
    end
    
    subgraph "Model Wrappers"
        MINICPM_V["MiniCPM_V<br/>fp16 dtype<br/>Basic model"]
        MINICPM_V26["MiniCPM_V_2_6<br/>bfloat16 dtype<br/>Image resizing"]
        MINICPM_O26["MiniCPM_o_2_6<br/>bfloat16 dtype<br/>SDPA attention"]
    end
    
    subgraph "Generation Methods"
        STANDARD["generate()<br/>Single image + question"]
        INTERLEAVED["generate_with_interleaved()<br/>Multi-modal content list"]
    end
    
    subgraph "Model Components"
        AUTOMODEL["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
        TOKENIZER["AutoTokenizer<br/>from_pretrained()"]
        CHAT["model.chat()<br/>max_new_tokens<br/>num_beams=3"]
    end
    
    subgraph "Output"
        ANSWERS["Answer Files<br/>--answer_path<br/>./answers-new"]
    end
    
    CLI --> CONFIG
    CONFIG --> MINICPM_V
    CONFIG --> MINICPM_V26
    CONFIG --> MINICPM_O26
    
    TEXTVQA_IMG --> STANDARD
    TEXTVQA_ANN --> STANDARD
    DOCVQA_IMG --> STANDARD
    DOCVQA_ANN --> STANDARD
    DOCVQATEST_IMG --> STANDARD
    DOCVQATEST_ANN --> STANDARD
    
    MINICPM_V --> STANDARD
    MINICPM_V --> INTERLEAVED
    MINICPM_V26 --> STANDARD
    MINICPM_V26 --> INTERLEAVED
    MINICPM_O26 --> STANDARD
    MINICPM_O26 --> INTERLEAVED
    
    STANDARD --> AUTOMODEL
    STANDARD --> TOKENIZER
    STANDARD --> CHAT
    INTERLEAVED --> AUTOMODEL
    INTERLEAVED --> TOKENIZER
    INTERLEAVED --> CHAT
    
    CHAT --> ANSWERS
```

**Diagram: VQA Evaluation System Architecture**

This diagram maps the complete evaluation pipeline from command-line arguments to answer generation. The `parse_args()` function processes configuration flags that determine which datasets to evaluate. Dataset paths point to image directories and annotation files. Three model wrapper classes (`MiniCPM_V`, `MiniCPM_V_2_6`, `MiniCPM_o_2_6`) provide consistent interfaces despite underlying implementation differences. Each wrapper supports two generation methods: `generate()` for standard single-image prompts and `generate_with_interleaved()` for complex multi-modal sequences. The model components use HuggingFace's `AutoModel` and `AutoTokenizer` with `trust_remote_code=True`, and inference runs through the `model.chat()` method with beam search.

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-304](), [eval_mm/vqaeval/eval_utils/getargs.py:4-62](), [eval_mm/vqaeval/eval.py:22-38]()

## Supported Datasets

The framework supports three primary VQA benchmarks, each with specific configuration and maximum token limits:

| Dataset | Purpose | Max Tokens | Annotation Path Arg | Image Dir Arg |
|---------|---------|------------|-------------------|---------------|
| **textVQA** | Scene text understanding in natural images | 100 | `--textVQA_ann_path` | `--textVQA_image_dir` |
| **docVQA** | Document image question answering | 100 | `--docVQA_ann_path` | `--docVQA_image_dir` |
| **docVQATest** | Document VQA test set evaluation | 100 | `--docVQATest_ann_path` | `--docVQATest_image_dir` |

The maximum token limits are defined in the `max_token` dictionary at [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:11-15]():

```python
max_token = {
    'docVQA': 100,
    'textVQA': 100,
    "docVQATest": 100
}
```

### Dataset Evaluation Flags

Evaluation is controlled through boolean flags passed via command-line arguments in `eval_utils/getargs.py`:

- `--eval_textVQA`: Enable textVQA evaluation [eval_mm/vqaeval/eval_utils/getargs.py:26-30]().
- `--eval_docVQA`: Enable docVQA evaluation [eval_mm/vqaeval/eval_utils/getargs.py:32-36]().
- `--eval_docVQATest`: Enable docVQATest evaluation [eval_mm/vqaeval/eval_utils/getargs.py:38-42]().
- `--eval_all`: Enable all datasets simultaneously [eval_mm/vqaeval/eval_utils/getargs.py:44-49]().

Sources: [eval_mm/vqaeval/eval_utils/getargs.py:25-49](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:11-15](), [eval_mm/vqaeval/eval.py:60-83]()

## Model Wrapper Classes

The framework provides three model wrapper classes, each tailored to specific MiniCPM variants with appropriate precision and initialization parameters.

```mermaid
classDiagram
    class MiniCPM_V {
        +str model_path
        +str ckpt
        +AutoModel model
        +AutoTokenizer tokenizer
        +__init__(model_path, ckpt, device)
        +generate(images, questions, datasetname)
        +generate_with_interleaved(images, questions, datasetname)
    }
    
    class MiniCPM_V_2_6 {
        +str model_path
        +str ckpt
        +AutoModel model
        +AutoTokenizer tokenizer
        +__init__(model_path, ckpt, device)
        +generate(images, questions, datasetname)
        +generate_with_interleaved(images, questions, datasetname)
    }
    
    class MiniCPM_o_2_6 {
        +str model_path
        +str ckpt
        +AutoModel model
        +AutoTokenizer tokenizer
        +__init__(model_path, ckpt, device)
        +generate(images, questions, datasetname)
        +generate_with_interleaved(images, questions, datasetname)
    }
    
    note for MiniCPM_V "torch.float16 precision<br/>Basic VQA tasks<br/>Lines 17-93"
    note for MiniCPM_V_2_6 "torch.bfloat16 precision<br/>Image resizing logic<br/>Random seed control<br/>Lines 95-192"
    note for MiniCPM_o_2_6 "torch.bfloat16 precision<br/>SDPA attention<br/>Vision-only init<br/>Lines 195-304"
```

**Diagram: Model Wrapper Class Hierarchy**

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-304](), [eval_mm/vqaeval/eval.py:25-34]()

### MiniCPM_V Class

The base `MiniCPM_V` class supports early MiniCPM-V models with float16 precision.

**Initialization**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:19-32]()
- Loads model using `AutoModel.from_pretrained()` with `trust_remote_code=True` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:22]().
- Optionally loads checkpoint from `ckpt` parameter via `torch.load()` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:25-26]().
- Converts model to `torch.float16` dtype [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:28]().
- Moves model to specified device [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:29]().
- Initializes tokenizer with `AutoTokenizer.from_pretrained()` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:31]().

### MiniCPM_V_2_6 Class

The `MiniCPM_V_2_6` class adds image preprocessing and uses bfloat16 precision for improved numerical stability.

**Initialization**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:97-115]()
- Sets random seeds for reproducibility [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:98-101]().
- Uses `torch.bfloat16` dtype [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:111]().
- Identical model loading pattern to base class.

**Image Preprocessing**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:119-125]()
```python
# If image is smaller than 1344x1344, resize with random augmentation
if (img_width * img_height) < (1344 * 1344):
    ratio = math.sqrt((1344 * 1344) / (img_width * img_height))
    max_img_width = int(img_width * ratio)
    new_img_width = random.randint(img_width, max_img_width)
    new_img_height = int(new_img_width / img_width * img_height)
    image = image.resize((new_img_width, new_img_height))
```

This resizing ensures images smaller than the target resolution are upscaled with random augmentation, improving model robustness.

### MiniCPM_o_2_6 Class

The `MiniCPM_o_2_6` class supports the omni-modal MiniCPM-o variant with selective modality initialization.

**Initialization**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:197-221]()
- Sets random seeds for reproducibility.
- Uses `attn_implementation='sdpa'` for Scaled Dot-Product Attention [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:208]().
- Specifies `torch_dtype=torch.bfloat16` directly in `from_pretrained()` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:209]().
- Initializes vision encoder only: `init_vision=True, init_audio=False, init_tts=False` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:210-212]().
- Optimizes memory by excluding audio and TTS components for VQA tasks.

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-304]()

## Generation Methods

Each model wrapper implements two generation methods for different use cases.

```mermaid
graph LR
    subgraph "Standard Generation"
        STD_INPUT["images: List[str]<br/>questions: List[str]<br/>datasetname: str"]
        STD_PROCESS["Image.open(images[0])<br/>Prepare prompt<br/>Format messages"]
        STD_CALL["model.chat()<br/>max_new_tokens<br/>num_beams=3<br/>sampling=False"]
        STD_OUTPUT["List[str]<br/>Single answer"]
        
        STD_INPUT --> STD_PROCESS
        STD_PROCESS --> STD_CALL
        STD_CALL --> STD_OUTPUT
    end
    
    subgraph "Interleaved Generation"
        INT_INPUT["images: List[str]<br/>questions: List[str]<br/>datasetname: str"]
        INT_BUILD["Build content list<br/>text + image + text<br/>Mixed modalities"]
        INT_CALL["model.chat()<br/>image=None<br/>msgs with content list"]
        INT_OUTPUT["List[str]<br/>Single answer"]
        
        INT_INPUT --> INT_BUILD
        INT_BUILD --> INT_CALL
        INT_CALL --> INT_OUTPUT
    end
```

**Diagram: Generation Method Data Flow**

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:34-92](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:147-192]()

### Standard Generation (`generate()`)

The `generate()` method handles simple question-answering with a single image.

**Implementation Pattern**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:34-54]()

1. **Load Image**: Opens image using PIL and converts to RGB [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:35]().
2. **Retrieve Token Limit**: Looks up `max_new_tokens` from `max_token` dictionary [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:36]().
3. **Format Prompt**: Prepends instruction "Answer the question directly with single word." to question [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:38]().
4. **Prepare Messages**: Creates message list with user role: `[{'role': 'user', 'content': prompt}]` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:40]().
5. **Generate Response**: Calls `model.chat()` with `sampling=False` and `num_beams=3` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:41-52]().

### Interleaved Generation (`generate_with_interleaved()`)

The `generate_with_interleaved()` method supports complex multi-modal sequences with text-image-text patterns.

**Implementation Pattern**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:56-92]()

1. **Build Message Structure**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:68-72]()
   ```python
   message = [
       {'type': 'text', 'value': prompt},
       {'type': 'image', 'value': images[0]},
       {'type': 'text', 'value': questions[0]}
   ]
   ```

2. **Process Content**: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:73-78]()
   - Text elements: Append string directly to content list.
   - Image elements: Open with PIL, convert to RGB, append Image object.

3. **Format Messages**: Wrap content in user message: `[{'role': 'user', 'content': content}]` [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:79]().

4. **Generate Response**: Call `model.chat()` with `image=None` (images are in content list) [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:81-87]().

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:34-92](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:147-192](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:256-304]()

## VLMEvalKit Integration

For large-scale evaluation, the repository integrates with `vlmevalkit` (OpenCompass). This allows evaluating MiniCPM models across a much wider range of benchmarks (MMMU, MathVista, etc.) using a standardized infrastructure.

### VLM Wrapper
The `vlmevalkit` wrapper for MiniCPM is located in `eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py`.

- **Base Class**: Inherits from `BaseModel` [eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py:15]().
- **Prompt Building**: Customizes prompts based on dataset type (MCQ, VQA, Y/N) [eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py:39-65]().
- **Inference**: Uses `model.chat()` with dataset-specific `max_new_tokens` (e.g., 20 for MCQ, 1024 for open-ended) [eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py:71-91]().

### Execution Flow
Evaluations are launched using the `run.py` script [eval_mm/vlmevalkit/run.py:150]().

1. **Model Building**: `build_model_from_config` instantiates the VLM [eval_mm/vlmevalkit/run.py:14-27]().
2. **Dataset Building**: `build_dataset_from_config` prepares the benchmark data [eval_mm/vlmevalkit/run.py:30-49]().
3. **Inference Job**: `infer_data_job` handles the distributed inference process [eval_mm/vlmevalkit/run.py:7]().

Sources: [eval_mm/vlmevalkit/run.py:1-153](), [eval_mm/vlmevalkit/vlmeval/vlm/minicpm_v.py:1-91](), [eval_mm/vlmevalkit/scripts/run_inference.sh:23-35]()

## Command-Line Configuration

The `parse_args()` function in `eval_mm/vqaeval/eval_utils/getargs.py` defines configuration options for the standalone VQA scripts.

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--model_name` | str | `""` | Identifier: `minicpmv`, `minicpmv26`, or `minicpmo26` [eval_mm/vqaeval/eval_utils/getargs.py:51]() |
| `--model_path` | str | `""` | Path to model checkpoint or HuggingFace ID [eval_mm/vqaeval/eval_utils/getargs.py:52]() |
| `--generate_method` | str | `""` | Set to `interleave` for interleaved mode [eval_mm/vqaeval/eval_utils/getargs.py:54]() |
| `--eval_all` | flag | `False` | Run all supported VQA benchmarks [eval_mm/vqaeval/eval_utils/getargs.py:45]() |
| `--answer_path` | str | `"./answers-new"` | Directory for output JSON results [eval_mm/vqaeval/eval_utils/getargs.py:22]() |

### Example Shell Script
The `eval_mm/vqaeval/shell/run_inference.sh` script demonstrates a distributed launch using `torch.distributed.launch` [eval_mm/vqaeval/shell/run_inference.sh:2-8]().

```bash
python -m torch.distributed.launch \
    --nproc_per_node=8 \
    ./eval.py \
    --model_name minicpmv26 \
    --generate_method interleave \
    --eval_textVQA \
    --eval_docVQA \
    --answer_path ./answers
```

Sources: [eval_mm/vqaeval/eval_utils/getargs.py:1-62](), [eval_mm/vqaeval/shell/run_inference.sh:1-15]()

## Evaluation Workflow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Parser as "parse_args()"
    participant Loader as "get_model()"
    participant Wrapper as "Model Wrapper"
    participant Dataset as "Dataset Handler"
    participant Generator as "generate() / generate_with_interleaved()"
    participant Model as "model.chat()"
    participant Output as "Answer File"
    
    CLI->>Parser: "python eval.py --eval_docVQA ..."
    Parser->>Parser: "Parse arguments"
    Parser->>Loader: "model_name, model_path, ckpt"
    
    Loader->>Wrapper: "Instantiate MiniCPM_V_2_6"
    Wrapper->>Wrapper: "AutoModel.from_pretrained()"
    Wrapper->>Wrapper: "Convert to bfloat16"
    
    Dataset->>Dataset: "Load textVQADataset/docVQADataset"
    
    loop For each question
        Dataset->>Generator: "images, questions, datasetname"
        Generator->>Generator: "Image.open() and resize (if v2.6)"
        Generator->>Model: "chat(image, msgs, tokenizer, ...)"
        Model->>Generator: "response text"
        Generator->>Dataset: "[response]"
    end
    
    Dataset->>Output: "Write result.json to answer_path"
```

**Diagram: VQA Evaluation Sequence Flow**

This sequence diagram illustrates the complete evaluation workflow from command-line invocation to answer file generation. The process begins with argument parsing in `eval_utils/getargs.py` [eval_mm/vqaeval/eval_utils/getargs.py:4](), followed by model initialization in `eval.py` via `get_model()` [eval_mm/vqaeval/eval.py:22](). For each dataset, the system iterates through questions, calling the model's `chat` method, and collecting responses. Finally, results are aggregated and written to a JSON file [eval_mm/vqaeval/eval.py:90-101]().

Sources: [eval_mm/vqaeval/eval.py:1-106](), [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-304](), [eval_mm/vqaeval/eval_utils/getargs.py:4-62]()

## Memory and Performance Optimization

The framework includes several optimizations for efficient inference:

1. **Precision**: Models are converted to `float16` or `bfloat16` to reduce memory usage and leverage Tensor Cores [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:28, 111]().
2. **Selective Loading**: For `MiniCPM_o_2_6`, only the vision modality is initialized (`init_vision=True`), skipping audio and TTS components to save VRAM [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:210-212]().
3. **Attention Optimization**: The omni model uses `attn_implementation='sdpa'` for faster inference [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:208]().
4. **Cache Management**: `torch.cuda.empty_cache()` is called after loading to ensure a clean memory state [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:32, 115]().

Sources: [eval_mm/vqaeval/models/MiniCPM/minicpmv.py:17-304]()

---

# Page: Benchmark Results

# Benchmark Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/llavabench_compare_3.png](assets/llavabench_compare_3.png)
- [assets/llavabench_compare_phi3.png](assets/llavabench_compare_phi3.png)
- [assets/minicpmo4_5/en_doc.png](assets/minicpmo4_5/en_doc.png)
- [assets/minicpmo4_5/video_play.png](assets/minicpmo4_5/video_play.png)
- [assets/minicpmo4_5/zh_doc.png](assets/minicpmo4_5/zh_doc.png)
- [assets/minicpmv_4_5_evaluation_result.png](assets/minicpmv_4_5_evaluation_result.png)
- [assets/phi3_vision_comparison.jpg](assets/phi3_vision_comparison.jpg)
- [assets/radar_minicpm_v45.png](assets/radar_minicpm_v45.png)
- [assets/radar_minicpmo4.5.png](assets/radar_minicpmo4.5.png)
- [docs/api.md](docs/api.md)
- [docs/compare_with_phi-3_vision.md](docs/compare_with_phi-3_vision.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)

</details>



This page presents comprehensive benchmark results for the MiniCPM-V and MiniCPM-o model series. The results demonstrate performance across standard multimodal benchmarks including image understanding, OCR, video comprehension, and speech processing.

For technical details about the evaluation framework implementation, see [VQA Evaluation Framework](#5.1).

## Benchmark Categories and Evaluation Framework

MiniCPM models are evaluated across multiple benchmark categories covering different aspects of multimodal understanding.

**Benchmark Organization by Task Type**

```mermaid
graph TB
    subgraph "Image Understanding"
        OCRBench["OCRBench<br/>Text Recognition"]
        MME["MME<br/>Perception + Cognition"]
        MMVet["MMVet<br/>Complex Reasoning"]
        MMMU["MMMU<br/>Expert Knowledge"]
        MMB["MMB 1.1<br/>General Capabilities"]
        MathVista["MathVista<br/>Mathematical Reasoning"]
        ChartQA["ChartQA<br/>Chart Understanding"]
        AI2D["AI2D<br/>Scientific Diagrams"]
        TextVQA["TextVQA<br/>Text in Images"]
        DocVQA["DocVQA<br/>Document QA"]
        HalBench["HallusionBench<br/>Hallucination Detection"]
        MMHal["MMHal-Bench<br/>Trustworthy Behavior"]
    end
    
    subgraph "Multi-Image and Video"
        BLINK["BLINK<br/>Multi-Image Reasoning"]
        Mantis["Mantis-Eval<br/>Multi-Image Tasks"]
        MIRB["MIRB<br/>Multi-Image Benchmark"]
        VideoMME["Video-MME<br/>Video Understanding"]
        LVBench["LVBench<br/>Long Video"]
        MLVU["MLVU<br/>Long Video Understanding"]
    end
    
    subgraph "Speech and Audio"
        ASR_zh["ASR (Mandarin)<br/>AISHELL-1, Fleurs"]
        ASR_en["ASR (English)<br/>LibriSpeech, Fleurs"]
        AST["AST<br/>Speech Translation"]
        Emotion["Emotion Recognition"]
        SpeechQA["Speech Conversation<br/>Semantic + Acoustic"]
    end
    
    subgraph "Aggregate Metrics"
        OpenCompass["OpenCompass<br/>Average of 8 Benchmarks"]
    end
    
    OCRBench --> OpenCompass
    MME --> OpenCompass
    MMVet --> OpenCompass
    MMMU --> OpenCompass
    MMB --> OpenCompass
    MathVista --> OpenCompass
    ChartQA --> OpenCompass
    AI2D --> OpenCompass
```

Sources: [README.md:169-177](), [README.md:326-330](), [docs/minicpm_v4dot5_en.md:8-15]()

## MiniCPM-V 4.5 Performance

### OpenCompass Aggregate Score
MiniCPM-V 4.5 achieves an average score of **77.0** on OpenCompass, which aggregates 8 popular benchmarks. Built on `Qwen3-8B` and `SigLIP2-400M` [docs/minicpm_v4dot5_en.md:5-5](), it surpasses GPT-4o-latest and Qwen2.5-VL 72B.

| Model | Size | OpenCompass Avg | OCRBench | MathVista mini | ChartQA | MMVet | MME |
|-------|------|----------------|----------|----------------|---------|--------|-----|
| GPT-4o-latest | - | 69.9 | 856 | 64.3 | 85.7 | 71.7 | 2410.5 |
| Qwen2.5-VL-72B | 72B | 73.9 | 897 | 73.3 | 88.3 | 72.2 | 2462.0 |
| MiniCPM-V 4.5 | 8.7B | **77.0** | **910** | **75.6** | **90.3** | **75.8** | **2489.0** |

Sources: [docs/minicpm_v4dot5_en.md:8-9](), [docs/minicpm_v4dot5_en.md:48-80]()

### Video Understanding
Powered by a unified **3D-Resampler** [docs/minicpm_v4dot5_en.md:29-29](), MiniCPM-V 4.5 achieves a 96x compression rate for video tokens. This allows 6 video frames (448x448) to be compressed into just 64 tokens [docs/minicpm_v4dot5_en.md:10-10]().

| Model | Size | Video-MME Avg ↑ | Inference Time ↓ | GPU Mem ↓ |
|-------|------|----------------|------------------|-----------|
| Qwen2.5-VL-7B | 8.3B | 71.6 | 3h | 60G |
| GLM-4.1V-9B-Thinking | 10.3B | 73.6 | 2.63h | 32G |
| MiniCPM-V 4.5 | 8.7B | **73.5** | **0.26h** | **28G** |

MiniCPM-V 4.5 completes Video-MME evaluation **10x faster** than Qwen2.5-VL-7B [docs/minicpm_v4dot5_en.md:96-118]().

Sources: [docs/minicpm_v4dot5_en.md:10-10](), [docs/minicpm_v4dot5_en.md:82-118]()

## MiniCPM-V 4.6 Performance

MiniCPM-V 4.6 (1.3B parameters) is optimized for edge deployment, utilizing the **intra-ViT early compression technique** from LLaVA-UHD v4 [README.md:32-32]().

### Efficiency Comparison
MiniCPM-V 4.6 reduces visual encoding computation cost by more than 50% [README.md:32-32](). It supports mixed 4x/16x visual token compression rates for flexible performance-efficiency trade-offs [README.md:42-42]().

| Metric | Qwen3.5-0.8B | MiniCPM-V 4.6 |
|--------|--------------|---------------|
| Token Throughput | 1.0x | **~1.5x** |
| Deployment | Cloud | iOS, Android, HarmonyOS |

Sources: [README.md:32-32](), [README.md:42-42]()

## MiniCPM-o 4.5 Performance

MiniCPM-o 4.5 (9B parameters) matches Gemini 2.5 Flash in vision and speech capabilities [README.md:34-34](). It introduces **full-duplex multimodal live streaming**, where input and output streams do not block each other [README.md:34-34]().

### Capability Comparison
The model uses **RLAIF-V** for alignment and **RLPR** for reasoning [docs/minicpm_v4dot5_en.md:33-33]().

| Model | Vision | Speech | Full-Duplex Interaction |
|-------|--------|--------|-------------------------|
| Gemini 2.5 Flash | High | High | Supported |
| MiniCPM-o 4.5 | **Approaches Gemini** | **Approaches Gemini** | **Supported (Open Source)** |

Sources: [README.md:34-34](), [docs/minicpm_v4dot5_en.md:33-33]()

## Comparative Analysis: Phi-3-vision vs MiniCPM-Llama3-V 2.5

MiniCPM-Llama3-V 2.5 demonstrates superior multilingual capabilities and inference efficiency compared to Phi-3-vision-128k-instruct [docs/compare_with_phi-3_vision.md:1-4]().

### Multilingual LLaVA Bench
MiniCPM-Llama3-V 2.5 exhibits stronger multilingual performance on the LLaVA Bench compared to Phi-3-vision [docs/compare_with_phi-3_vision.md:17-19]().

### Hardware and Throughput
With int4 quantization, MiniCPM-Llama3-V 2.5 requires only **8GB of GPU memory** for smooth inference [docs/compare_with_phi-3_vision.md:4-4](). It maintains lower latency and better throughput even without quantization [docs/compare_with_phi-3_vision.md:4-4]().

Sources: [docs/compare_with_phi-3_vision.md:1-27]()

## Benchmark Evaluation Workflow

The evaluation process is integrated into the `vqaeval` framework and OpenCompass (vlmevalkit).

**Evaluation Data Flow Diagram**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt<br/>(e.g., 'Describe image')"]
        BenchmarkQ["Benchmark Question<br/>(MMMU/MathVista)"]
    end

    subgraph "Code Entity Space"
        ChatClass["MiniCPMVChat<br/>(chat.py)"]
        EvalScript["vqa_eval.py<br/>(vqaeval/)"]
        Model["MiniCPM-V Model<br/>(AutoModel)"]
    end

    UserPrompt --> ChatClass
    BenchmarkQ --> EvalScript
    EvalScript --> ChatClass
    ChatClass --> Model
    Model --> GenResponse["Generated Response"]
    GenResponse --> MetricCalc["Metric Calculation<br/>(Accuracy/ANLS)"]
```

**Key Code Entities in Evaluation:**
- `MiniCPMVChat`: Main interface for vision-language interaction [README.md:126285-126285]().
- `vqaeval`: Directory containing task-specific evaluation scripts for DocVQA and TextVQA.
- `3D-Resampler`: Architecture component responsible for high-density video compression [docs/minicpm_v4dot5_en.md:29-29]().

Sources: [README.md:24-24](), [docs/minicpm_v4dot5_en.md:29-33](), [docs/api.md:7-16]()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [assets/wechat-QR.jpeg](assets/wechat-QR.jpeg)
- [docs/wechat.md](docs/wechat.md)

</details>



This document outlines the community resources, project licensing, and support channels for the MiniCPM-V ecosystem. It serves as a high-level guide for users to engage with developers, report issues, and understand the terms of use for the MiniCPM model family.

For detailed information, see [Community Channels](#6.1) and [License and Usage Terms](#6.2).

## Community Channels

The MiniCPM-V project maintains a multi-layered support system ranging from real-time chat groups to formal issue tracking.

### Interactive Support
Users can engage with the core development team and other community members through the following channels:
*   **WeChat Discussion Group**: A primary hub for real-time discussion on MiniCPM-o and MiniCPM-V. Access is provided via a QR code in the repository.
*   **GitHub Issues**: The formal channel for reporting bugs and requesting features using standardized templates.
*   **HuggingFace Spaces**: Community-hosted demos and model repositories for direct testing.

For details, see [Community Channels](#6.1).

### Issue Reporting Workflow
The project uses structured GitHub Issue templates to streamline support for technical problems.

```mermaid
graph TD
    subgraph "Issue Submission Process"
        START["User Encounters Issue"] --> SEARCH{"Search Existing Issues/FAQ?"}
        SEARCH -- "Yes" --> SOLVED["Follow Existing Solution"]
        SEARCH -- "No" --> SELECT["Select Template"]
        
        SELECT --> BUG["Bug Report Template"]
        SELECT --> FEAT["Feature Request Template"]
        
        BUG --> INFO["Provide Environment, Steps, Behavior"]
        FEAT --> SUMM["Provide Summary, Examples, Drawbacks"]
        
        INFO --> SUBMIT["Submit to OpenBMB/MiniCPM-V"]
        SUMM --> SUBMIT
    end

    subgraph "Code Entities"
        TEMPLATE_BUG[".github/ISSUE_TEMPLATE/bug_report.yaml"]
        TEMPLATE_FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml"]
        FAQ_DOC["FAQ.md"]
    end

    BUG -.-> TEMPLATE_BUG
    FEAT -.-> TEMPLATE_FEAT
    SEARCH -.-> FAQ_DOC
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-90](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-78](), [docs/wechat.md:1-7]()

## License and Usage Terms

The MiniCPM-V codebase and model weights are governed by specific licensing terms that balance open access with commercial considerations.

### Software Licensing
The source code in the repository is generally licensed under the **Apache License 2.0**. This allows for:
*   **Commercial Use**: You can use the code for commercial purposes.
*   **Modification**: You can modify the source code.
*   **Distribution**: You can distribute the code under the terms of the license.

### Model Weights and Commercial Usage
While the code is Apache 2.0, the model weights (e.g., MiniCPM-V 2.6, MiniCPM-o 2.6) may have additional usage terms. Users intending to use the models for commercial purposes should verify the specific requirements for the MiniCPM model family.

For details, see [License and Usage Terms](#6.2).

### Legal Entity Definitions
The project follows standard definitions for contributors and users to ensure legal clarity.

| Term | Definition in License | Code Reference |
| :--- | :--- | :--- |
| **Licensor** | The copyright owner or entity authorized by the owner. | [LICENSE:12-14]() |
| **Legal Entity** | The union of the acting entity and all controlling entities. | [LICENSE:15-21]() |
| **Contribution** | Any work of authorship intentionally submitted for inclusion. | [LICENSE:48-60]() |

```mermaid
graph LR
    subgraph "License Permissions"
        A["Apache 2.0"] --> B["Copyright Grant"]
        A --> C["Patent Grant"]
        A --> D["Redistribution Rights"]
    end

    subgraph "Requirements"
        D --> E["Include LICENSE file"]
        D --> F["Notice of Changes"]
        D --> G["Retain Attributions"]
    end
    
    subgraph "Code Entity Space"
        LICENSE_FILE["LICENSE"]
    end

    A --- LICENSE_FILE
```

Sources: [LICENSE:1-131]()

## Community Contributions

The MiniCPM-V project encourages community contributions to improve model performance and ecosystem compatibility.

### Contribution Channels
*   **Bug Reports**: Using `bug_report.yaml` to provide environment details (OS, Python, Transformers, PyTorch, CUDA).
*   **Feature Requests**: Using `feature_request.yaml` to propose new capabilities or integrations (e.g., vLLM, Ollama, llama.cpp).
*   **Pull Requests**: Direct code contributions to model architecture or training scripts.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:60-75](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-7]()

---

# Page: Community Channels

# Community Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/ISSUE_TEMPLATE/llamacpp.yaml](.github/ISSUE_TEMPLATE/llamacpp.yaml)
- [.github/ISSUE_TEMPLATE/ollama.yaml](.github/ISSUE_TEMPLATE/ollama.yaml)
- [.github/ISSUE_TEMPLATE/vllm.yaml](.github/ISSUE_TEMPLATE/vllm.yaml)
- [assets/feishu_logo.png](assets/feishu_logo.png)
- [assets/feishu_qrcode.png](assets/feishu_qrcode.png)
- [assets/minicpmv4.6/instruct-zh.png](assets/minicpmv4.6/instruct-zh.png)
- [assets/minicpmv4.6/instruct.png](assets/minicpmv4.6/instruct.png)
- [assets/minicpmv4.6/thinking-zh.png](assets/minicpmv4.6/thinking-zh.png)
- [assets/minicpmv4.6/thinking.png](assets/minicpmv4.6/thinking.png)
- [assets/wechat-QR.jpeg](assets/wechat-QR.jpeg)
- [docs/wechat.md](docs/wechat.md)

</details>



This page documents the official communication channels, issue reporting workflows, and community support infrastructure for the MiniCPM-V project. It provides technical details on how to engage with the development team and the broader ecosystem.

## Overview

The MiniCPM-V community infrastructure is distributed across real-time chat platforms (WeChat, Feishu), structured issue tracking (GitHub), and interactive deployment mirrors (HuggingFace, ModelScope, Ollama).

**Community Resource Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space (Community)"
        WECHAT["WeChat Group<br/>MiniCPM-o Discussion"]
        FEISHU["Feishu Group<br/>Developer Support"]
        GITHUB_ISS["GitHub Issues<br/>Bug/Feature Tracking"]
        HF_SPACES["HuggingFace Spaces<br/>Interactive Demos"]
    end

    subgraph "Code & Configuration Space"
        WECHAT_MD["docs/wechat.md"]
        WECHAT_QR["assets/wechat-QR.jpeg"]
        FEISHU_QR["assets/feishu_qrcode.png"]
        
        subgraph "Issue Templates"
            BUG_YAML[".github/ISSUE_TEMPLATE/bug_report.yaml"]
            FEAT_YAML[".github/ISSUE_TEMPLATE/feature_request.yaml"]
            VLLM_YAML[".github/ISSUE_TEMPLATE/vllm.yaml"]
            OLLAMA_YAML[".github/ISSUE_TEMPLATE/ollama.yaml"]
            LLAMACPP_YAML[".github/ISSUE_TEMPLATE/llamacpp.yaml"]
        end
    end

    WECHAT --> WECHAT_MD
    WECHAT_MD --> WECHAT_QR
    FEISHU --> FEISHU_QR
    GITHUB_ISS --> BUG_YAML
    GITHUB_ISS --> FEAT_YAML
    GITHUB_ISS --> VLLM_YAML
```

Sources: [docs/wechat.md:1-7](), [.github/ISSUE_TEMPLATE/bug_report.yaml:1-6](), [.github/ISSUE_TEMPLATE/vllm.yaml:1-7]()

## Real-time Communication

### WeChat and Feishu Groups
The project maintains several instant messaging groups for rapid technical support and community announcements.

*   **WeChat Group**: Targeted at the "MiniCPM-o" discussion community. The entry point is defined in `docs/wechat.md` [docs/wechat.md:1-7](), which displays the QR code located at `assets/wechat-QR.jpeg` [assets/wechat-QR.jpeg:1-10]().
*   **Feishu Group**: A developer-focused group accessible via the QR code at `assets/feishu_qrcode.png` [assets/feishu_qrcode.png:1-10]().

### Community Logos and Assets
Official branding assets used across these channels are stored in the `assets/` directory, including the Feishu logo [assets/feishu_logo.png:1-5]().

Sources: [docs/wechat.md:1-7](), [assets/wechat-QR.jpeg:1-10](), [assets/feishu_qrcode.png:1-10]()

## GitHub Issue Infrastructure

The repository uses structured YAML templates to manage community contributions and bug reports. This ensures that the engineering team receives the necessary technical context (environment, logs, reproduction steps).

### Issue Templates
| Template Name | File Path | Purpose |
| :--- | :--- | :--- |
| **Bug Report** | `.github/ISSUE_TEMPLATE/bug_report.yaml` | Reporting reproducible errors [ .github/ISSUE_TEMPLATE/bug_report.yaml:1-3]() |
| **Feature Request** | `.github/ISSUE_TEMPLATE/feature_request.yaml` | Proposing new model capabilities [ .github/ISSUE_TEMPLATE/feature_request.yaml:1-3]() |
| **vLLM Issue** | `.github/ISSUE_TEMPLATE/vllm.yaml` | Specific requests for vLLM integration [ .github/ISSUE_TEMPLATE/vllm.yaml:1-3]() |
| **Ollama Issue** | `.github/ISSUE_TEMPLATE/ollama.yaml` | Issues related to Ollama deployment [ .github/ISSUE_TEMPLATE/ollama.yaml:1-3]() |
| **llama.cpp Issue** | `.github/ISSUE_TEMPLATE/llamacpp.yaml` | GGUF/llama.cpp specific tickets [ .github/ISSUE_TEMPLATE/llamacpp.yaml:1-3]() |

### Data Flow for Bug Reports
When a user files a bug report using `bug_report.yaml`, the system enforces a specific data structure:
1.  **Validation**: Users must confirm they searched the `FAQ.md` and existing `Discussions` [ .github/ISSUE_TEMPLATE/bug_report.yaml:7-28]().
2.  **Environment Context**: The template requests specific versions for `Transformers`, `PyTorch`, and `CUDA` [ .github/ISSUE_TEMPLATE/bug_report.yaml:60-76]().
3.  **Reproduction**: Users provide steps to reproduce, which often involves scripts like `chat.py` or `web_demo.py` [ .github/ISSUE_TEMPLATE/bug_report.yaml:47-57]().

**Issue Processing Logic**

```mermaid
graph LR
    USER["User Ticket"] --> TEMPLATE{"Select Template"}
    
    TEMPLATE -->|"[BUG]"| BUG[".github/ISSUE_TEMPLATE/bug_report.yaml"]
    TEMPLATE -->|"[vllm]"| VLLM[".github/ISSUE_TEMPLATE/vllm.yaml"]
    TEMPLATE -->|"[REQUEST]"| FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml"]
    
    BUG --> REPRO["Steps To Reproduce<br/>Environment Details"]
    VLLM --> PR["Implementation PR<br/>Summary"]
    FEAT --> DRAW["Drawbacks<br/>Basic Example"]
    
    REPRO --> TRIAGE["Maintainer Review"]
    PR --> TRIAGE
    DRAW --> TRIAGE
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-90](), [.github/ISSUE_TEMPLATE/vllm.yaml:1-79](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-78]()

## Interactive Platforms

### HuggingFace Spaces
Interactive demos for MiniCPM-V models are hosted on HuggingFace Spaces. These spaces allow the community to test model capabilities like OCR, multimodal chat, and video understanding without local hardware.

*   **MiniCPM-V 4.6 Demos**: Visualization assets for these demos, such as `instruct-zh.png` and `thinking-zh.png`, are stored in `assets/minicpmv4.6/` [assets/minicpmv4.6/instruct-zh.png:1-10](), [assets/minicpmv4.6/thinking-zh.png:1-10]().
*   **Capability Showcases**: Demos highlight specific technical features such as "Thinking" mode (Chain-of-Thought for vision) and "Instruct" mode [assets/minicpmv4.6/thinking.png:1-10](), [assets/minicpmv4.6/instruct.png:1-5]().

### Model Mirrors
To support global access, model weights and community discussions are mirrored across:
1.  **HuggingFace Hub**: Primary repository for model weights.
2.  **ModelScope**: Mirror for users in regions with restricted HuggingFace access.
3.  **Ollama Library**: Structured library for `openbmb/minicpm-v` models.

Sources: [assets/minicpmv4.6/instruct-zh.png:1-10](), [assets/minicpmv4.6/thinking-zh.png:1-10](), [assets/minicpmv4.6/thinking.png:1-10]()

---

# Page: License and Usage Terms

# License and Usage Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document explains the licensing terms and usage conditions for the MiniCPM-V repository, including the source code, model weights, documentation, and derivative works. It covers permitted uses, restrictions, commercial usage terms, and redistribution requirements.

For information about community support channels and how to get help, see [6.1 Community Channels]().

---

## Overview

The MiniCPM-V repository is licensed under the **Apache License 2.0**, an open-source license that permits broad usage including commercial applications, modification, and distribution. The copyright holder is **OpenBMB**.

### License Application Scope

```mermaid
graph TB
    subgraph "Licensed_Components"
        CODE["Source Code<br/>(training, inference, deployment)"]
        SCRIPTS["Scripts<br/>(finetune_ds.sh, chat.py)"]
        CONFIGS["Configuration Files<br/>(DeepSpeed configs, JSON)"]
        DOCS["Documentation<br/>(READMEs, tutorials)"]
    end
    
    subgraph "Model_Artifacts"
        WEIGHTS["Model Weights<br/>(MiniCPM-V-4_5, MiniCPM-o-2_6)"]
        CHECKPOINTS["Checkpoints<br/>(fine-tuned models)"]
        LORA["LoRA Adapters<br/>(parameter-efficient weights)"]
    end
    
    subgraph "License_Terms"
        APACHE["Apache 2.0 License<br/>LICENSE file<br/>Lines 1-202"]
    end
    
    CODE --> APACHE
    SCRIPTS --> APACHE
    CONFIGS --> APACHE
    DOCS --> APACHE
    WEIGHTS --> APACHE
    CHECKPOINTS --> APACHE
    LORA --> APACHE
    
    subgraph "Usage_Permissions"
        COMMERCIAL["Commercial Use<br/>Permitted"]
        MODIFY["Modification<br/>Permitted"]
        DISTRIBUTE["Distribution<br/>Permitted"]
        PRIVATE["Private Use<br/>Permitted"]
    end
    
    APACHE --> COMMERCIAL
    APACHE --> MODIFY
    APACHE --> DISTRIBUTE
    APACHE --> PRIVATE
```

**Sources:** [LICENSE:1-202]()

---

## Apache License 2.0 Terms

### Grant of Rights

The Apache License 2.0 grants users the following rights without charge:

| Right | Description | Reference |
|-------|-------------|-----------|
| **Copyright License** | Reproduce, prepare derivative works, publicly display, perform, sublicense, and distribute | [LICENSE:66-71]() |
| **Patent License** | Make, use, sell, import, and transfer the work | [LICENSE:73-87]() |
| **Perpetual and Worldwide** | Rights granted indefinitely across all jurisdictions | [LICENSE:67-68]() |
| **Non-exclusive** | Multiple parties can use simultaneously | [LICENSE:67]() |
| **Royalty-free** | No payment required | [LICENSE:67]() |
| **Irrevocable** | Cannot be withdrawn (except for patent litigation) | [LICENSE:67-68]() |

**Sources:** [LICENSE:66-87]()

### Key Definitions

```mermaid
graph LR
    subgraph "Work_Definition"
        WORK["'Work'<br/>Source or Object form<br/>including modifications"]
    end
    
    subgraph "Derivative_Works_Definition"
        DERIV["'Derivative Works'<br/>Based on the Work<br/>with modifications"]
    end
    
    subgraph "Contribution_Definition"
        CONTRIB["'Contribution'<br/>Submitted work<br/>by copyright owner"]
    end
    
    subgraph "Examples_in_Codebase"
        SOURCE["finetune/*.py<br/>chat.py<br/>Source form"]
        MODIFIED["Custom training scripts<br/>Modified resampler"]
        TRAINED["Fine-tuned MiniCPM-V<br/>Custom LoRA adapters"]
    end
    
    WORK --> SOURCE
    DERIV --> MODIFIED
    CONTRIB --> TRAINED
```

**Sources:** [LICENSE:35-64]()

---

## Permitted Uses

### Commercial Applications

Commercial use is **explicitly permitted** under the Apache 2.0 license. Users may:

- Deploy MiniCPM-V models in commercial products and services.
- Offer inference APIs as paid services.
- Build commercial applications using the model weights.
- Sell products that incorporate MiniCPM-V technology.
- Use models for internal business purposes.

**Important:** While the Apache 2.0 license permits commercial use, users should verify compliance with any additional terms specific to model weights hosted on third-party platforms (e.g., Hugging Face model cards).

**Sources:** [LICENSE:66-71]()

### Modification and Derivative Works

Users may create and distribute modified versions:

```mermaid
graph TD
    subgraph "Original_Work"
        ORIG_CODE["Repository Code<br/>finetune/finetune_ds.py<br/>chat.py"]
        ORIG_MODELS["Pre-trained Models<br/>openbmb/MiniCPM-V-4_5"]
    end
    
    subgraph "Permitted_Modifications"
        CUSTOM_TRAIN["Custom Training Scripts<br/>Modified CPMTrainer"]
        ARCH_MOD["Architecture Changes<br/>Custom resampler<br/>Different LLM backbone"]
        QUANTIZED["Quantized Models<br/>int4, GGUF formats"]
        FINETUNED["Fine-tuned Variants<br/>Domain-specific models"]
    end
    
    subgraph "Distribution_Requirements"
        INCLUDE_LICENSE["Include LICENSE file"]
        MARK_CHANGES["Mark modified files"]
        RETAIN_NOTICES["Retain copyright notices"]
    end
    
    ORIG_CODE --> CUSTOM_TRAIN
    ORIG_CODE --> ARCH_MOD
    ORIG_MODELS --> QUANTIZED
    ORIG_MODELS --> FINETUNED
    
    CUSTOM_TRAIN --> INCLUDE_LICENSE
    ARCH_MOD --> MARK_CHANGES
    QUANTIZED --> RETAIN_NOTICES
```

**Sources:** [LICENSE:40-46](), [LICENSE:89-128]()

### Redistribution

When redistributing the Work or Derivative Works, you must:

1. **Include the License**: Provide recipients with a copy of the Apache License 2.0 [LICENSE:94-95]().
2. **Mark Modifications**: Clearly indicate which files have been changed [LICENSE:97-98]().
3. **Retain Notices**: Preserve all copyright, patent, trademark, and attribution notices [LICENSE:100-104]().
4. **Include NOTICE File**: If present, include attribution notices in distributions [LICENSE:106-121]().

**Sources:** [LICENSE:89-128]()

---

## Restrictions and Limitations

### Trademark Usage

The license does **not** grant permission to use:

- Trade names of OpenBMB.
- Trademarks "MiniCPM", "MiniCPM-V", "MiniCPM-o".
- Service marks or product names.
- Except for reasonable and customary use in describing the origin of the Work.

**Sources:** [LICENSE:138-141]()

### Warranty Disclaimer

The Work is provided on an **"AS IS" BASIS** without any warranties:

```mermaid
graph TB
    subgraph "No_Warranties_Provided"
        NO_TITLE["No Warranty of TITLE"]
        NO_NONINFRINGE["No Warranty of NON-INFRINGEMENT"]
        NO_MERCHANT["No Warranty of MERCHANTABILITY"]
        NO_FITNESS["No Warranty of FITNESS FOR PURPOSE"]
    end
    
    subgraph "User_Responsibilities"
        DETERMINE["Determine appropriateness<br/>of use"]
        ASSUME_RISK["Assume all risks"]
        TEST["Test models before<br/>production deployment"]
        VALIDATE["Validate outputs<br/>for your use case"]
    end
    
    NO_TITLE --> DETERMINE
    NO_NONINFRINGE --> ASSUME_RISK
    NO_MERCHANT --> TEST
    NO_FITNESS --> VALIDATE
```

**Sources:** [LICENSE:143-151]()

### Limitation of Liability

Contributors are **not liable** for damages including:

- Direct, indirect, special, incidental, or consequential damages.
- Loss of goodwill.
- Work stoppage.
- Computer failure or malfunction.
- Commercial damages or losses.

Users assume full responsibility for determining appropriateness of use and testing model outputs.

**Sources:** [LICENSE:153-163]()

### Patent License Termination

The patent license **terminates** if you initiate patent litigation alleging that the Work or any Contribution constitutes patent infringement. Termination is effective as of the filing date of such litigation.

**Sources:** [LICENSE:82-87]()

---

## Contribution Terms

### Submission of Contributions

When you submit contributions (pull requests, issues, patches) to the MiniCPM-V repository:

1. Contributions are submitted under the Apache License 2.0 terms [LICENSE:130-132]().
2. No additional terms or conditions apply unless explicitly agreed separately [LICENSE:132-136]().
3. You must have the right to submit the contribution.
4. Your contribution may be incorporated into the Work by the Licensor [LICENSE:50-52]().

```mermaid
graph LR
    subgraph "Contribution_Flow"
        DEV["Developer"]
        SUBMIT["Submit PR/Issue<br/>GitHub"]
        LICENSOR["OpenBMB<br/>(Licensor)"]
    end
    
    subgraph "License_Application"
        APACHE_TERMS["Apache 2.0 Terms<br/>Automatic"]
        NO_ADDITIONAL["No Additional Terms<br/>Unless separate agreement"]
    end
    
    subgraph "Rights_Transfer"
        COPYRIGHT["Copyright remains<br/>with contributor"]
        LICENSE_GRANT["License granted<br/>to all users"]
    end
    
    DEV --> SUBMIT
    SUBMIT --> LICENSOR
    SUBMIT --> APACHE_TERMS
    APACHE_TERMS --> NO_ADDITIONAL
    APACHE_TERMS --> COPYRIGHT
    APACHE_TERMS --> LICENSE_GRANT
```

**Sources:** [LICENSE:130-136]()

---

## Model-Specific Considerations

### Pre-trained Model Weights

Model weights distributed via Hugging Face and ModelScope are covered by the Apache 2.0 license from this repository. However, users should note the following component-specific licenses:

| Model Component | License | Notes |
|-----------------|---------|-------|
| MiniCPM-V architecture code | Apache 2.0 | Full commercial use permitted |
| Pre-trained weights | Apache 2.0 | Verify platform-specific terms |
| Training datasets | Varies | Check individual dataset licenses |
| Vision encoder (SigLIP) | Check upstream | Google's SigLIP license applies |
| LLM backbone (Qwen) | Check upstream | Alibaba's Qwen license applies |
| Audio encoder (Whisper) | Check upstream | OpenAI's Whisper license applies |

### Third-Party Component Licenses

The MiniCPM-V models incorporate components with their own licenses. When deploying MiniCPM-V models, ensure compliance with all upstream component licenses (e.g., SigLIP, Qwen, Whisper, ChatTTS).

---

## Compliance Checklist

### For Distribution

When distributing the MiniCPM-V codebase or models:

- [ ] Include a copy of [LICENSE:1-202]() in your distribution.
- [ ] Retain the copyright notice: "Copyright OpenBMB".
- [ ] Mark any modified files with prominent notices [LICENSE:97-98]().
- [ ] Retain all copyright, patent, and trademark notices [LICENSE:100-104]().
- [ ] Do not use OpenBMB trademarks without permission [LICENSE:138-141]().

### For Modifications

When creating derivative works:

- [ ] Clearly document changes made to original files.
- [ ] Include the Apache License 2.0 with your distribution.
- [ ] Do not remove or alter existing copyright notices.
- [ ] You may add your own copyright statement for modifications [LICENSE:123]().
- [ ] You may provide additional license terms for your modifications [LICENSE:124-128]().

### For Commercial Use

When using commercially:

- [ ] Verify compliance with Apache 2.0 requirements.
- [ ] Check upstream component licenses (SigLIP, Qwen, Whisper).
- [ ] Test models thoroughly for your use case.
- [ ] Implement appropriate safety measures for AI outputs.
- [ ] Consider liability and warranty disclaimers [LICENSE:143-163]().

**Sources:** [LICENSE:89-128](), [LICENSE:138-151]()

---

## Summary

The MiniCPM-V repository is distributed under the **Apache License 2.0**, which permits commercial use, modification, and distribution without fees or royalties, provided that the license and copyright notices are retained and modifications are clearly marked.

**Sources:** [LICENSE:1-202]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/llavabench_compare_3.png](assets/llavabench_compare_3.png)
- [assets/llavabench_compare_phi3.png](assets/llavabench_compare_phi3.png)
- [assets/phi3_vision_comparison.jpg](assets/phi3_vision_comparison.jpg)
- [docs/api.md](docs/api.md)
- [docs/compare_with_phi-3_vision.md](docs/compare_with_phi-3_vision.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)
- [finetune/trainer.py](finetune/trainer.py)
- [omnilmm/model/omnilmm.py](omnilmm/model/omnilmm.py)
- [requirements_o2.6.txt](requirements_o2.6.txt)
- [web_demos/minicpm-o_2.6/model_server.py](web_demos/minicpm-o_2.6/model_server.py)

</details>



This glossary defines technical terms, architectural components, and codebase-specific jargon used within the MiniCPM-V and MiniCPM-o repositories. It serves as a reference for engineers to map domain concepts to their specific implementations in the code.

## 1. Core Model Concepts

### MiniCPM-V
The primary multimodal LLM series focused on efficient vision-language understanding. It supports image, video, and text inputs [README.md:29-32](). The architecture typically consists of a Vision Tower (e.g., SigLIP), a Resampler, and an LLM backbone (e.g., Qwen or Llama) [docs/minicpm_v4dot5_en.md:5-15]().

### MiniCPM-o
An omni-modal extension of the MiniCPM family designed for real-time, end-to-end interaction. It supports streaming video and audio inputs with text and speech outputs [README.md:29-34]().

### Full-Duplex Interaction
A capability introduced in MiniCPM-o 4.5 where input streams (video/audio) and output streams (speech/text) do not block each other, allowing the model to "listen" and "speak" simultaneously [README.md:34]().

### LLaVA-UHD
An architectural approach used in MiniCPM-V 4.5 and 4.6 to handle high-resolution images of any aspect ratio by slicing them into smaller patches while maintaining spatial context [docs/minicpm_v4dot5_en.md:15]().

---

## 2. Architectural Components

### Vision Tower (VPM)
The visual encoder responsible for extracting features from raw pixels. In the code, this is often referred to as `vpm` [finetune/finetune.py:215]().

### Resampler / 3D-Resampler
A mechanism that compresses visual features before they are fed into the LLM. MiniCPM-V 4.5 utilizes a **3D-Resampler** to achieve high compression rates (up to 96x) for video tokens [docs/minicpm_v4dot5_en.md:10,29](). In training scripts, the resampler is often targeted for specific parameter updates [finetune/finetune.py:226]().

### LLM Backbone
The core language model. The repository supports multiple types, identified in scripts by the `llm_type` argument:
*   `minicpm`: Used for MiniCPM-V 2.0 [finetune/finetune.py:102]().
*   `llama3`: Used for MiniCPM-Llama3-V 2.5 [finetune/finetune.py:102]().
*   `qwen`: Used for MiniCPM-V 2.6 and MiniCPM-o 2.6 [finetune/finetune.py:102]().

### Intra-ViT Early Compression
A technique used in MiniCPM-V 4.6 to reduce visual encoding computation cost by over 50% by compressing tokens within the Vision Transformer [README.md:32]().

**Diagram: Architectural Data Flow**
```mermaid
graph LR
    subgraph "Visual Processing"
        A["Raw Image/Video"] --> B["Vision Tower (vpm)"]
        B --> C["3D-Resampler"]
    end
    
    subgraph "LLM Integration"
        C --> D["Visual Tokens"]
        E["Text Input"] --> F["Tokenizer"]
        D --> G["LLM Backbone (llm)"]
        F --> G
    end
    
    G --> H["Generated Response"]

    style B stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [docs/minicpm_v4dot5_en.md:29](), [finetune/finetune.py:214-217](), [README.md:32]()

---

## 3. Training & Data Terms

### SupervisedDataset
The core class for handling fine-tuning data. It processes raw JSON/JSONL samples into tensors compatible with the model [finetune/dataset.py:23-37]().

### Image Slicing (`max_slice_nums`)
A technique where high-resolution images are divided into "slices" to preserve detail. The number of slices is controlled by `max_slice_nums` (default 9) [finetune/finetune.py:55]().

### Conversation Placeholders
Special tokens used in training data to indicate where image features should be inserted:
*   `<image>`: Single image placeholder [finetune/readme.md:13]().
*   `<image_XX>`: Multi-image placeholders (e.g., `<image_00>`, `<image_01>`) [finetune/readme.md:56]().

### CPMTrainer
A specialized subclass of the HuggingFace `Trainer` used to handle multimodal loss computation and LoRA hooks [finetune/trainer.py:12-43]().

**Diagram: Training Logic & Code Entities**
```mermaid
graph TD
    subgraph "Data Preparation"
        JSON["vl_finetune_data.json"] --> SD["SupervisedDataset (dataset.py)"]
        SD --> DC["data_collator (dataset.py)"]
    end

    subgraph "Execution Loop"
        DC --> TR["CPMTrainer (trainer.py)"]
        TR --> CL["compute_loss()"]
        CL --> FM["model.base_model()"]
    end

    subgraph "Optimization"
        DS["DeepSpeed (ds_config_zero2.json)"] -.-> TR
        PEFT["LoRA (LoraConfig)"] -.-> TR
    end
```
**Sources:** [finetune/dataset.py:23-123](), [finetune/trainer.py:12-43](), [finetune/finetune_lora.sh:67]()

---

## 4. Evaluation & Benchmarks

### OpenCompass
A comprehensive evaluation framework used to score MLLM performance across 8 popular benchmarks [docs/minicpm_v4dot5_en.md:8]().

### Video-MME
A benchmark specifically for evaluating video understanding capabilities [docs/minicpm_v4dot5_en.md:10]().

### OCRBench
A benchmark for Optical Character Recognition performance, where MiniCPM-V 4.5 demonstrates state-of-the-art results [docs/minicpm_v4dot5_en.md:15]().

---

## 5. Implementation Symbols

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| `llm_type` | [finetune/finetune.py:53]() | String identifier for the LLM architecture (minicpm, llama3, qwen). |
| `tune_vision` | [finetune/finetune.py:51]() | Boolean flag to enable/disable gradients for the vision tower. |
| `vpm` | [finetune/finetune.py:215]() | Attribute name for the Visual Perception Module (Vision Tower). |
| `image_bound` | [finetune/dataset.py:80]() | Tensor indicating the start and end indices of image tokens in a sequence. |
| `max_length` | [finetune/dataset.py:47]() | Maximum sequence length for tokenization, typically 2048 or 4096. |
| `lora_target_modules` | [finetune/finetune.py:63]() | Regex string defining which LLM layers to apply LoRA adapters to. |

**Sources:** [finetune/finetune.py:51-63](), [finetune/dataset.py:47-80]()