<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This document provides a high-level introduction to the Qwen3-VL repository, covering the model family, architectural innovations, repository structure, and system components. For detailed information on specific topics, see:
- Installation and dependencies: [Installation and Setup](#2)
- Basic usage examples: [Quick Start Guide](#3)
- Vision processing utilities: [Vision Processing Pipeline](#4.1)
- Deployment options: [Deployment](#6)
- Fine-tuning workflow: [Fine-tuning](#7)

## Purpose and Scope

Qwen3-VL is a family of multimodal vision-language models built on the Hugging Face Transformers framework. The repository provides the complete ecosystem for deploying and fine-tuning these models, including preprocessing utilities, serving infrastructure, example applications, and evaluation tools.

The system enables:
- **Inference**: Run models locally via `AutoModelForImageTextToText` or deploy high-performance servers using vLLM/SGLang.
- **Fine-tuning**: Adapt models to custom datasets using the `qwen-vl-finetune/` framework.
- **Application Development**: Build multimodal applications using cookbooks and utilities.
- **Evaluation**: Benchmark model performance using standardized evaluation frameworks.

Sources: [README.md:1-127]()

## Model Variants and Editions

### Model Sizes

Qwen3-VL is available in multiple parameter scales, each optimized for different deployment scenarios:

| Model | Parameters | Architecture | Use Case |
|-------|-----------|--------------|----------|
| Qwen3-VL-2B | 2 billion | Dense | Edge devices, mobile |
| Qwen3-VL-4B | 4 billion | Dense | Lightweight deployment |
| Qwen3-VL-8B | 8 billion | Dense | Balanced performance |
| Qwen3-VL-30B-A3B | 30B total / 3B active | MoE | Efficient large-scale |
| Qwen3-VL-32B | 32 billion | Dense | High-performance |
| Qwen3-VL-235B-A22B | 235B total / 22B active | MoE | Cloud-scale inference |

### Model Editions

Each size is available in two editions:

- **Instruct**: Standard instruction-following models for general multimodal tasks.
  - Model identifiers: `Qwen/Qwen3-VL-{size}-Instruct`
  - Optimized for: Direct task completion, production deployment.
  
- **Thinking**: Enhanced reasoning models with extended thinking capabilities.
  - Model identifiers: `Qwen/Qwen3-VL-{size}-Thinking`
  - Optimized for: Complex reasoning, STEM tasks, causal analysis.

Sources: [README.md:62-66](), [README.md:1143-1163]()

## Key Capabilities

### Visual Understanding Flow

```mermaid
graph LR
    subgraph "Input_Modalities"
        IMG["Images<br/>(local/URL/base64)"]
        VID["Videos<br/>(MP4/frame lists)"]
        TXT["Text Queries"]
    end
    
    subgraph "Processing_Pipeline"
        FETCH["fetch_image / fetch_video<br/>qwen_vl_utils"]
        RESIZE["smart_resize<br/>Dynamic sizing"]
        PROC["AutoProcessor"]
    end
    
    subgraph "Model_Capabilities"
        OCR["OCR (32 languages)"]
        OBJ["Object Recognition"]
        SPATIAL["2D/3D Grounding"]
        AGENT["Visual Agent Actions"]
        DOC["Document Parsing"]
        CODE["Code Generation"]
    end
    
    IMG --> FETCH
    VID --> FETCH
    FETCH --> RESIZE
    RESIZE --> PROC
    TXT --> PROC
    
    PROC --> OCR
    PROC --> OBJ
    PROC --> SPATIAL
    PROC --> AGENT
    PROC --> DOC
    PROC --> CODE
```

**Vision Processing Features**:
- **Universal Recognition**: High-quality pretraining allows recognition of celebrities, anime, products, landmarks, flora/fauna, etc. [README.md:36-36]()
- **OCR Expansion**: Supports 32 languages (up from 10) with robust performance in low light, blur, and tilt; improved long-document structure parsing. [README.md:38-39]()
- **Spatial Perception**: Judges object positions, viewpoints, and occlusions; provides 2D grounding and 3D grounding for embodied AI. [README.md:30-30]()
- **Video Understanding**: Native 256K context (expandable to 1M) for processing hours-long video with second-level indexing. [README.md:32-32]()
- **Visual Agent**: Operates PC/mobile GUIs by recognizing elements, understanding functions, and invoking tools. [README.md:26-26]()
- **Visual Coding**: Generates Draw.io, HTML, CSS, and JS from images or videos. [README.md:28-28]()

Sources: [README.md:24-41](), [README.md:108-126]()

## Architectural Innovations

The Qwen3-VL architecture introduces three key innovations over previous versions to enhance multimodal alignment and reasoning.

### Architecture Components Diagram

```mermaid
graph TB
    subgraph "Vision_Tower"
        VIT["ViT Encoder<br/>Multi-level Features"]
        DEEPSTACK["DeepStack Fusion<br/>Fine-grained Details"]
    end
    
    subgraph "Position_Encoding"
        IMROPE["Interleaved-MRoPE<br/>3D Embeddings"]
        TIMESTAMP["Text-Timestamp Alignment<br/>Event Localization"]
    end
    
    subgraph "Language_Model"
        LLM["Qwen3 LLM<br/>Dense or MoE"]
        PROJECTOR["MM Projector<br/>Vision-Text Bridge"]
    end
    
    VIT --> DEEPSTACK
    DEEPSTACK --> PROJECTOR
    PROJECTOR --> LLM
    
    IMROPE --> LLM
    TIMESTAMP --> LLM
```

### 1. Interleaved-MRoPE
**Purpose**: Full-frequency allocation over temporal, width, and height dimensions. [README.md:50-50]()
**Implementation**: Extends Rotary Position Embeddings (RoPE) to 3D multimodal inputs, ensuring robust positional embeddings for long-horizon video reasoning. [README.md:50-50]()

### 2. DeepStack
**Purpose**: Fuses multi-level ViT features to capture fine-grained details. [README.md:52-52]()
**Mechanism**: Fuses features from multiple levels of the Vision Transformer to sharpen image-text alignment, particularly useful for high-resolution OCR and document parsing. [README.md:52-52]()

### 3. Text-Timestamp Alignment
**Purpose**: Precise, timestamp-grounded event localization for stronger video temporal modeling. [README.md:54-54]()
**Evolution**: Moves beyond simple temporal RoPE to allow the model to index specific seconds in long-form video content. [README.md:32-32]()

Sources: [README.md:43-55](), [README.md:762-795]()

## Repository Structure

```mermaid
graph TB
    subgraph "Repository_Root"
        README["README.md<br/>Main Documentation"]
        WEBDEMO["web_demo_mm.py<br/>Gradio Interface"]
    end
    
    subgraph "cookbooks_directory"
        OMNI["omni_recognition.ipynb"]
        DOC["document_parsing.ipynb"]
        GROUND2D["2d_grounding.ipynb"]
        OCR["ocr.ipynb"]
        VIDEO["video_understanding.ipynb"]
        AGENT["mobile_agent.ipynb"]
        COMPUTER["computer_use.ipynb"]
        GROUND3D["3d_grounding.ipynb"]
        THINK["think_with_images.ipynb"]
        MMCODE["mmcode.ipynb"]
        LONGDOC["long_document_understanding.ipynb"]
        SPATIAL["spatial_understanding.ipynb"]
    end
    
    subgraph "docker_directory"
        DOCKERFILE["Dockerfile-qwen3vl-cu128"]
    end
    
    subgraph "qwen-vl-finetune_directory"
        FTDIR["Fine-tuning Framework"]
    end
    
    subgraph "evaluation_directory"
        EVALDIR["Evaluation Framework"]
    end
    
    README --> WEBDEMO
    README --> cookbooks_directory
    README --> docker_directory
    README --> qwen-vl-finetune_directory
    README --> evaluation_directory
```

**Directory Structure Overview**:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `/` (root) | Core documentation and demos | `README.md`, `web_demo_mm.py` |
| `cookbooks/` | Example notebooks for capabilities | 12 domain-specific notebooks |
| `docker/` | Containerized deployment | `Dockerfile-qwen3vl-cu128` |
| `qwen-vl-finetune/` | Training framework | Fine-tuning scripts and data processing |
| `evaluation/` | Benchmark evaluation | Evaluation infrastructure for benchmarks like MMMU |

Sources: [README.md:108-126](), [docker/Dockerfile-qwen3vl-cu128:1-14]()

## System Components and Data Flow

This diagram maps the high-level system components to their concrete code entities.

```mermaid
graph TB
    subgraph "User_Entry_Points"
        TRANSFORMERS["transformers.AutoModelForImageTextToText<br/>transformers.AutoProcessor"]
        VLLM_CLI["vllm serve<br/>vllm.LLM"]
        GRADIO["python web_demo_mm.py<br/>--backend hf|vllm"]
        DASHSCOPE["openai.OpenAI<br/>base_url=dashscope.aliyuncs.com"]
    end
    
    subgraph "Vision_Processing_Layer"
        UTILS["qwen_vl_utils.process_vision_info"]
        FETCH["fetch_image / fetch_video"]
        SMART["smart_resize"]
    end
    
    subgraph "Model_Entities"
        CHECKPOINT["Model Checkpoints<br/>Qwen/Qwen3-VL-*-Instruct"]
        PROCESSOR_OBJ["AutoProcessor<br/>image_processor, video_processor"]
        MODEL_OBJ["AutoModelForImageTextToText<br/>generate()"]
    end
    
    subgraph "Fine-tuning_Pipeline"
        TRAIN_PY["train_qwen.py<br/>Main Entry"]
        DATASET["LazySupervisedDataset<br/>data_processor.py"]
        TRAINER["Custom Trainer<br/>trainer.py"]
    end
    
    TRANSFORMERS --> UTILS
    VLLM_CLI --> UTILS
    GRADIO --> TRANSFORMERS
    GRADIO --> VLLM_CLI
    
    UTILS --> FETCH
    FETCH --> SMART
    SMART --> PROCESSOR_OBJ
    
    PROCESSOR_OBJ --> MODEL_OBJ
    CHECKPOINT --> MODEL_OBJ
    CHECKPOINT --> PROCESSOR_OBJ
    
    TRAIN_PY --> DATASET
    TRAIN_PY --> TRAINER
    TRAINER --> CHECKPOINT
```

### Component Descriptions

**Inference Entry Points**:
- `AutoModelForImageTextToText.from_pretrained()`: Direct model loading for local inference. [README.md:147-149]()
- `vllm serve`: High-performance serving with tensor and expert parallelism. [README.md:875-886]()
- `web_demo_mm.py`: Interactive Gradio interface supporting both Hugging Face and vLLM backends. [README.md:838-839]()
- DashScope API: Managed cloud service via OpenAI-compatible interface. [README.md:799-819]()

**Vision Processing**:
- `qwen_vl_utils.process_vision_info()`: Main utility for preparing vision inputs. [README.md:429-433]()
- `smart_resize()`: Logic for dynamic resizing with pixel budget constraints. [README.md:338-355]()

**Fine-tuning Framework**:
- `train_qwen.py`: Orchestrates the training loop.
- `LazySupervisedDataset`: Handles efficient data loading and multimodal preprocessing.
- `trainer.py`: Custom trainer implementation with DeepSpeed and LoRA support.

Sources: [README.md:139-193](), [README.md:411-665](), [README.md:824-854]()

## Deployment Options Comparison

| Method | Throughput | Setup Complexity | Best For |
|--------|-----------|------------------|----------|
| Local Transformers | Low | Minimal | Development, single requests |
| vLLM Server | Very High | Medium | Production APIs, high-concurrency |
| Web UI | Low-Medium | Low | Demos, manual testing |
| DashScope API | High | Minimal | Managed cloud deployment |
| Docker | Configurable | Low | Reproducible environments |

Sources: [README.md:855-1132](), [docker/Dockerfile-qwen3vl-cu128:1-14]()

---

