# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/requirements.lock](qwen-vl-utils/requirements.lock)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This document provides comprehensive instructions for installing and configuring the Qwen3-VL vision-language model system. It covers the installation of core dependencies, the `qwen-vl-utils` package, optional backends, and environment configuration required for different use cases.

For immediate usage examples after installation, see [Quick Start Guide](). For deployment-specific setup instructions, see [Deployment Options]().

## Prerequisites and System Requirements

The Qwen3-VL system requires Python 3.8+ and supports multiple GPU configurations. The installation process varies depending on your intended use case: local inference, API serving, or development.

### Core Dependencies Overview

The system consists of three main installation components that work together:

```mermaid
graph TD
    subgraph "Core Installation"
        [AutoModelForImageTextToText]
        [AutoProcessor]
        [transformers] --> [AutoModelForImageTextToText]
        [transformers] --> [AutoProcessor]
    end
    
    subgraph "Vision Processing"
        [qwen-vl-utils] --> [process_vision_info]
        [qwen-vl-utils] --> [fetch_image]
        [qwen-vl-utils] --> [fetch_video]
    end
    
    subgraph "Optional Backends"
        [flash-attn] --> [attn_implementation_flash_attention_2]
        [torchvision] --> [Video_Backend]
        [decord] --> [Video_Backend]
        [torchcodec] --> [Video_Backend]
    end
    
    [AutoModelForImageTextToText] --> [process_vision_info]
    [AutoProcessor] --> [process_vision_info]
    [attn_implementation_flash_attention_2] --> [AutoModelForImageTextToText]
    [Video_Backend] --> [fetch_video]
```

**Installation Dependency Flow**

Sources: [README.md:114-118](), [web_demo_mm.py:12-21](), [qwen-vl-utils/requirements.lock:13-30]()

## Basic Installation

### Transformers Installation

The Qwen3-VL models require the latest version of Hugging Face Transformers. Install from source to ensure compatibility with the newest model architectures:

```bash
pip install git+https://github.com/huggingface/transformers
```

*Note: The specific commit `7aa888b7fa477d13153ffbfe107dfbd6c696014a` is currently recommended for web demo stability.*

Sources: [README.md:114-118](), [requirements_web_demo.txt:5-5]()

### Model Access Configuration

Qwen3-VL models are available through multiple distribution channels:

| Channel | Usage | Recommended For |
|---------|-------|-----------------|
| Hugging Face Hub | `AutoModelForImageTextToText.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")` | Global users |
| ModelScope Hub | `snapshot_download()` | Mainland China users |
| Dashscope API | OpenAI-compatible API | Production services |

Sources: [README.md:9-11](), [README.md:120-122](), [README.md:783-805]()

## qwen-vl-utils Installation

The `qwen-vl-utils` package provides essential vision processing utilities and should be installed alongside the main model. It handles the conversion of multimodal messages into model-ready tensors.

### Standard Installation

```bash
pip install qwen-vl-utils==0.0.14
```

### Enhanced Video Processing

For faster video decoding capabilities, install with the `decord` feature:

```bash
pip install qwen-vl-utils[decord]
```

### Package Components

The `qwen-vl-utils` package exposes several key functions for multimodal data handling:

```mermaid
graph LR
    subgraph "qwen_vl_utils_Package"
        [process_vision_info] --> [Input_Transformation]
        [fetch_image] --> [PIL_Image_Loading]
        [fetch_video] --> [Frame_Extraction]
        [smart_resize] --> [Resolution_Optimization]
    end
    
    subgraph "Input_Types"
        [Local_Paths] --> [fetch_image]
        [URLs] --> [fetch_image]
        [Base64] --> [fetch_image]
        [Video_Files] --> [fetch_video]
    end
    
    subgraph "vLLM_Integration"
        [web_demo_mm.py] -- calls --> [process_vision_info]
        [process_vision_info] -- returns --> [image_inputs]
        [process_vision_info] -- returns --> [video_inputs]
    end
```

**qwen-vl-utils Function Architecture**

Sources: [qwen-vl-utils/src/qwen_vl_utils/__init__.py:1-8](), [web_demo_mm.py:181-186](), [README.md:395-417]()

## Video Backend Configuration

The system supports multiple video processing backends with different capabilities. Performance can be optimized by selecting the appropriate backend for your hardware.

### Backend Selection Matrix

| Backend | HTTP/HTTPS URLs | Installation | Performance |
|---------|-----------------|--------------|-------------|
| `torchvision >= 0.19.0` | ✅ | Default | Standard |
| `decord` | ✅ (HTTP only) | `pip install qwen-vl-utils[decord]` | Fast |
| `torchcodec` | ✅ | `pip install torchcodec==0.7` | Fastest |

### Backend Override

Control backend selection using environment variables to force a specific implementation:

```bash
export FORCE_QWENVL_VIDEO_READER=torchcodec  # options: torchcodec, decord, torchvision
```

Sources: [README.md:653-667](), [docker/Dockerfile-qwen3vl-cu128:8-8]()

## Optional Performance Enhancements

### Flash Attention 2

For improved memory efficiency and speed, especially with multi-image and long video scenarios, Flash Attention 2 is highly recommended:

```bash
pip install -U flash-attn --no-build-isolation
```

When loading the model in code or via the web demo, enable it using the `attn_implementation` flag:
- **Code**: `attn_implementation='flash_attention_2'` [web_demo_mm.py:99-99]()
- **CLI**: `python web_demo_mm.py --flash-attn2` [web_demo_mm.py:34-37]()

Sources: [README.md:723-744](), [web_demo_mm.py:96-100]()

### Web Demo Dependencies

To run the provided Gradio-based interface (`web_demo_mm.py`), additional UI and streaming dependencies are required:

```bash
pip install -r requirements_web_demo.txt
```

Sources: [requirements_web_demo.txt:1-8](), [web_demo_mm.py:11-13]()

## Environment Configuration

### Model-Specific Parameters

Different Qwen model generations require specific configuration during processing to ensure spatial embeddings match the architecture:

| Parameter | Qwen3-VL | Qwen2.5-VL |
|-----------|----------|------------|
| `image_patch_size` | 16 | 14 |
| `return_video_metadata` | `True` | `False` |

Sources: [README.md:406-417](), [qwen-vl-utils/README.md:59-61](), [web_demo_mm.py:183-185]()

### Memory and Context Configuration

For extended context length processing (up to 1M tokens), the `rope_scaling` configuration in `config.json` uses YaRN and Interleaved-MRoPE:

```json
{
    "max_position_embeddings": 1000000,
    "rope_scaling": {
        "rope_type": "yarn",
        "mrope_section": [24, 20, 20],
        "mrope_interleaved": true,
        "factor": 3.0,
        "original_max_position_embeddings": 262144
    }
}
```

Sources: [README.md:50-54](), [README.md:751-770]()

## Docker Deployment

For a containerized setup, a Dockerfile and launch script are provided to handle environment isolation automatically.

### Building and Running

1. **Build/Pull**: The image `qwenllm/qwenvl:qwen3vl-cu128` includes vLLM and all necessary utilities.
2. **Launch**: Use the provided script to mount model weights and start the demo.

```bash
bash docker/docker_web_demo.sh -c /path/to/your/checkpoint --port 8901
```

The script performs a `docker run` with `--gpus all` and mounts the checkpoint directory to `/data/shared/Qwen/checkpoint` inside the container.

Sources: [docker/Dockerfile-qwen3vl-cu128:1-11](), [docker/docker_web_demo.sh:5-60]()

## Installation Verification

### Basic Functionality Test

Verify your installation with this minimal script:

```python
import torch
from transformers import AutoModelForImageTextToText, AutoProcessor
from qwen_vl_utils import process_vision_info

checkpoint = "Qwen/Qwen3-VL-2B-Instruct"
model = AutoModelForImageTextToText.from_pretrained(
    checkpoint, torch_dtype="auto", device_map="auto"
)
processor = AutoProcessor.from_pretrained(checkpoint)

messages = [{"role": "user", "content": [{"type": "text", "text": "Test"}]}]
# image_patch_size=16 is required for Qwen3-VL
images, videos, video_kwargs = process_vision_info(
    messages, image_patch_size=16, return_video_metadata=True
)
print("Environment setup verified.")
```

Sources: [README.md:127-177](), [web_demo_mm.py:66-105]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page provides immediately runnable code examples for common use cases with Qwen3-VL models. It demonstrates how to load models, perform basic inference with images and videos, use the processor, and generate responses. For detailed installation instructions and environment setup, see [Installation and Setup](). For comprehensive documentation of the underlying components, see [Core Components]().

The examples below use the Hugging Face Transformers library with models hosted on [Hugging Face Hub](https://huggingface.co/collections/Qwen/qwen3-vl-68d2a7c1b8a8afce4ebd2dbe). Alternative deployment methods are covered in [Deployment]().

## Prerequisites

Ensure you have installed the required dependencies:

```bash
# Qwen3-VL requires transformers >= 4.57.0
pip install "transformers>=4.57.0"

# Optional but recommended for performance
pip install flash-attn --no-build-isolation
pip install qwen-vl-utils==0.0.14
```

**Sources:** [README.md:133-135]()

## Basic Model Loading and Single Image Inference

The minimal workflow involves three steps: loading the model, loading the processor, and performing inference with a properly formatted message structure.

### Loading Model and Processor

```python
from transformers import AutoModelForImageTextToText, AutoProcessor

# Load model with automatic device placement
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-32B-Instruct",
    dtype="auto",
    device_map="auto"
)

# Load corresponding processor
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-32B-Instruct")
```

The `AutoModelForImageTextToText` class automatically selects the appropriate model architecture. The `device_map="auto"` parameter enables automatic multi-GPU distribution for large models.

**Sources:** [README.md:145-160]()

### Single Image Inference

```python
# Construct message with image and text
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

# Apply chat template and tokenize
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

# Generate response
generated_ids = model.generate(**inputs, max_new_tokens=128)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
print(output_text)
```

**Sources:** [README.md:162-194]()

### Inference Flow Diagram

This diagram bridges the conceptual "Natural Language Space" (User Input) to the "Code Entity Space" (Classes and Methods).

```mermaid
graph TB
    User["User Input<br/>(Image + Text Query)"]
    Messages["messages list<br/>[{'role': 'user', 'content': [...]}]"]
    Processor["AutoProcessor<br/>.apply_chat_template()"]
    ChatTemplate["Chat Template<br/>with vision tokens"]
    Tokenization["Tokenization<br/>+ Vision Processing"]
    ModelInputs["Model Inputs<br/>{input_ids, pixel_values, image_grid_thw}"]
    Model["AutoModelForImageTextToText<br/>.generate()"]
    GeneratedIDs["generated_ids<br/>(token sequences)"]
    Decode["processor.batch_decode()"]
    Output["Generated Text Output"]
    
    User --> Messages
    Messages --> Processor
    Processor --> ChatTemplate
    ChatTemplate --> Tokenization
    Tokenization --> ModelInputs
    ModelInputs --> Model
    Model --> GeneratedIDs
    GeneratedIDs --> Decode
    Decode --> Output
```

**Sources:** [README.md:144-194](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Working with Different Input Types

The message format supports multiple input types through a standardized content structure. Each message contains a `role` field and a `content` array with typed elements.

### Supported Image Formats

| Format | Example | Use Case |
|--------|---------|----------|
| **Local File** | `"file:///path/to/image.jpg"` | Local development, offline processing |
| **HTTP/HTTPS URL** | `"http://example.com/image.jpg"` | Remote resources, web-hosted images |
| **Base64 Encoded** | `"data:image;base64,/9j/..."` | Embedded images, API payloads |
| **PIL Image Object** | `PIL.Image.open(...)` | In-memory image processing pipelines |

**Sources:** [README.md:441-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:101-117]()

### Video Inference

Videos are processed similarly to images but require specifying the video type. Qwen3-VL introduces enhanced temporal modeling via `Text–Timestamp Alignment` [README.md:54-55]().

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-VL/space_woaudio.mp4",
            },
            {"type": "text", "text": "Describe this video."},
        ],
    }
]

# Processing is identical to image inference
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

generated_ids = model.generate(**inputs, max_new_tokens=128)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
print(output_text)
```

Video inputs can also be specified as:
- Local file path: `"file:///path/to/video.mp4"`
- List of frame images: `["file:///frame1.jpg", "file:///frame2.jpg", ...]`

**Sources:** [README.md:248-286](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-180]()

### Message Structure Diagram

```mermaid
graph LR
    subgraph MessageFormat["Message Format Structure"]
        Message["message dict"]
        Role["'role': str<br/>user/assistant/system"]
        Content["'content': list"]
        
        Message --> Role
        Message --> Content
        
        subgraph ContentTypes["Content Element Types"]
            TextElement["{'type': 'text',<br/>'text': str}"]
            ImageElement["{'type': 'image',<br/>'image': str/PIL}"]
            VideoElement["{'type': 'video',<br/>'video': str/list}"]
        end
        
        Content --> TextElement
        Content --> ImageElement
        Content --> VideoElement
    end
    
    subgraph ImageSources["Image Source Formats"]
        LocalFile["file:///path/to/file"]
        URL["http(s)://url"]
        Base64["data:image;base64,..."]
        PILImage["PIL.Image.Image object"]
    end
    
    ImageElement --> LocalFile
    ImageElement --> URL
    ImageElement --> Base64
    ImageElement --> PILImage
    
    subgraph VideoSources["Video Source Formats"]
        VideoFile["file:///path/to/video.mp4"]
        VideoURL["http(s)://video_url"]
        FrameList["list of image paths"]
    end
    
    VideoElement --> VideoFile
    VideoElement --> VideoURL
    VideoElement --> VideoFrame["FrameList"]
```

**Sources:** [README.md:162-173](), [README.md:214-224](), [README.md:252-264](), [README.md:441-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

## Controlling Visual Resolution

The resolution of images and videos directly impacts the number of visual tokens consumed. Qwen3-VL uses `SPATIAL_MERGE_SIZE = 2` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

### Method 1: Processor Configuration

Configure pixel budgets globally through the processor:

```python
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-32B-Instruct")

# Image processor budget
# factor = patch_size * SPATIAL_MERGE_SIZE
processor.image_processor.size = {
    "longest_edge": 1280 * 32 * 32,  # max_pixels
    "shortest_edge": 256 * 32 * 32   # min_pixels
}
```

**Sources:** [README.md:336-410](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-34]()

### Method 2: Per-Input Control with qwen-vl-utils

The `qwen-vl-utils` package provides `smart_resize` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]() and `process_vision_info` for granular control.

```python
from qwen_vl_utils import process_vision_info

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://example.com/image.jpg",
                "min_pixels": 50176,
                "max_pixels": 50176,
            },
            {"type": "text", "text": "Describe this image."},
        ],
    }
]

# Process with qwen-vl-utils
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos = process_vision_info(messages, image_patch_size=16)

# Important: Set do_resize=False
inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    do_resize=False,
    return_tensors="pt"
)
```

For videos, Qwen3-VL requires handling `video_metadata` [README.md:546-554]().

```python
# Process with metadata for Qwen3-VL
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16,
    return_video_kwargs=True,
    return_video_metadata=True
)

if videos is not None:
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas,
    return_tensors="pt", 
    do_resize=False,
    **video_kwargs
)
```

**Sources:** [README.md:412-665](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-180]()

## Data Flow Diagram: Vision Processing

This diagram maps the `qwen-vl-utils` logic to the model input preparation.

```mermaid
graph TD
    subgraph VisionProcess["vision_process.py"]
        Fetch["fetch_image() / fetch_video()"]
        SmartResize["smart_resize()"]
        SmartNframes["smart_nframes()"]
        ToRGB["to_rgb()"]
    end
    
    subgraph ProcessorEntity["AutoProcessor"]
        ApplyChat[".apply_chat_template()"]
        Tokenize["Tokenizer"]
    end

    Input["User Message"] --> Fetch
    Fetch --> ToRGB
    ToRGB --> SmartResize
    Fetch --> SmartNframes
    
    SmartResize --> ProcessorCall["processor(..., do_resize=False)"]
    SmartNframes --> ProcessorCall
    Input --> ApplyChat
    ApplyChat --> ProcessorCall
    
    ProcessorCall --> FinalInputs["{pixel_values, video_metadata, ...}"]
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-180](), [README.md:546-560]()

## Performance Optimization

### Flash Attention 2

Flash Attention 2 is highly recommended for handling the native 256K context length [README.md:32]().

```python
import torch
from transformers import AutoModelForImageTextToText

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-32B-Instruct",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

**Sources:** [README.md:740-762]()

### Model Variants (Dense vs MoE)

Qwen3-VL offers both Dense and MoE architectures [README.md:21](). When using MoE variants (e.g., `Qwen3-VL-30B-A3B`), ensure your environment supports Mixture-of-Experts execution.

**Sources:** [README.md:21-22](), [README.md:65-66]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This document provides an overview of the fundamental building blocks of the Qwen3-VL system and how they interact to enable multimodal vision-language processing. It introduces the key classes, functions, and data structures that form the foundation of the system.

For detailed information about specific components, see the following subsections:
- Vision processing utilities: [Vision Processing Pipeline](#4.1)
- Model internals and architecture details: [Model Architecture](#4.2)
- Loading and running inference: [Model Loading and Inference](#4.3)
- Input message structure: [Message Formats and Multimodal Inputs](#4.4)
- Extending to longer contexts: [Context Length Extension](#4.5)

For practical usage examples, see [Quick Start Guide](#3). For deployment options, see [Deployment](#6).

## System Overview

The Qwen3-VL system consists of four primary components that work together in a pipeline:

```mermaid
graph LR
    Input["Raw Inputs<br/>(images, videos, text)"]
    VisionUtils["qwen-vl-utils<br/>process_vision_info"]
    Processor["AutoProcessor<br/>apply_chat_template"]
    Model["AutoModelForImageTextToText<br/>generate()"]
    Output["Generated Text<br/>Structured Output"]
    
    Input --> VisionUtils
    Input --> Processor
    VisionUtils --> Processor
    Processor --> Model
    Model --> Output
```

**Diagram: Core Component Pipeline**

Sources: [README.md:144-194](), [README.md:428-434]()

### Component Responsibilities

| Component | Primary Classes/Functions | Purpose |
|-----------|---------------------------|---------|
| **Vision Processing** | `process_vision_info()`, `fetch_image()`, `fetch_video()`, `smart_resize()` | Standardizes visual inputs, handles resizing, frame sampling |
| **Text Processing** | `AutoProcessor.apply_chat_template()`, `AutoProcessor.from_pretrained()` | Applies chat templates, tokenizes text, coordinates multimodal inputs |
| **Model** | `AutoModelForImageTextToText.from_pretrained()`, `model.generate()` | Encodes vision and text, performs multimodal reasoning, generates responses |
| **Message Format** | Dictionary structure with `role`, `content`, `type` keys | Standardizes input format across images, videos, and text |

Sources: [README.md:144-194](), [README.md:428-545](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:186-267]()

## Core Component Interactions

The following diagram shows how the main code entities interact during a typical inference workflow:

```mermaid
sequenceDiagram
    participant User
    participant Messages["messages<br/>(dict structure)"]
    participant QwenVLUtils["qwen_vl_utils<br/>process_vision_info()"]
    participant AutoProcessor["AutoProcessor<br/>apply_chat_template()"]
    participant Model["AutoModelForImageTextToText<br/>generate()"]
    
    User->>Messages: "Create message dict<br/>with image/video/text"
    User->>QwenVLUtils: "process_vision_info(messages)"
    QwenVLUtils-->>User: "images, videos, video_kwargs"
    User->>AutoProcessor: "apply_chat_template(messages)<br/>or processor(text, images, videos)"
    AutoProcessor-->>User: "inputs (input_ids, pixel_values)"
    User->>Model: "model.generate(**inputs)"
    Model-->>User: "generated_ids"
    User->>AutoProcessor: "processor.batch_decode(generated_ids)"
    AutoProcessor-->>User: "output_text"
```

**Diagram: Inference Sequence Flow**

Sources: [README.md:144-194](), [README.md:484-544](), [README.md:614-663]()

## Model Loading

The system uses Hugging Face Transformers' `AutoModelForImageTextToText` class to load Qwen3-VL models. The basic loading pattern is:

```python
from transformers import AutoModelForImageTextToText, AutoProcessor

# Load model with automatic device placement
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct", 
    dtype="auto", 
    device_map="auto"
)

# Load processor for text and vision preprocessing
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")
```

**Key Parameters:**
- `dtype`: Can be `"auto"`, `torch.bfloat16`, `torch.float16`, or other PyTorch dtypes
- `device_map`: Controls device placement. `"auto"` enables automatic multi-GPU distribution
- `attn_implementation`: Can be set to `"flash_attention_2"` for optimized attention (requires compatible hardware)

Sources: [README.md:144-160](), [README.md:752-761]()

## Message Format Structure

Qwen3-VL uses a structured message format that supports interleaved text, images, and videos:

```mermaid
graph TB
    Messages["messages<br/>(list of dicts)"]
    Message["message dict"]
    Role["'role': 'user'/'assistant'/'system'"]
    Content["'content': list"]
    
    ContentItem["content item (dict)"]
    TypeImage["'type': 'image'"]
    TypeVideo["'type': 'video'"]
    TypeText["'type': 'text'"]
    
    ImageData["'image': url/path/base64"]
    VideoData["'video': url/path/frames"]
    TextData["'text': string"]
    
    Metadata["Optional metadata:<br/>min_pixels, max_pixels<br/>fps, resized_height, etc."]
    
    Messages --> Message
    Message --> Role
    Message --> Content
    Content --> ContentItem
    ContentItem --> TypeImage
    ContentItem --> TypeVideo
    ContentItem --> TypeText
    
    TypeImage --> ImageData
    TypeVideo --> VideoData
    TypeText --> TextData
    
    ImageData --> Metadata
    VideoData --> Metadata
```

**Diagram: Message Format Structure**

Sources: [README.md:162-173](), [README.md:214-245](), [README.md:446-475](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-121]()

### Example Message Structures

**Single Image:**
```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "https://example.com/image.jpg"},
        {"type": "text", "text": "Describe this image."}
    ]
}]
```

**Multiple Images:**
```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": "file:///path/to/image1.jpg"},
        {"type": "image", "image": "file:///path/to/image2.jpg"},
        {"type": "text", "text": "Compare these images."}
    ]
}]
```

**Video:**
```python
messages = [{
    "role": "user",
    "content": [
        {
            "type": "video",
            "video": "https://example.com/video.mp4",
            "min_pixels": 4 * 32 * 32,
            "max_pixels": 256 * 32 * 32
        },
        {"type": "text", "text": "Describe this video."}
    ]
}]
```

Sources: [README.md:162-173](), [README.md:252-265](), [README.md:591-606](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:168-185]()

## Processor Workflow

The `AutoProcessor` coordinates tokenization and vision processing through its `apply_chat_template()` method:

```mermaid
graph TB
    Messages["messages (list)"]
    ApplyTemplate["processor.apply_chat_template()"]
    
    ChatTemplate["Chat Template Application"]
    Tokenization["Text Tokenization"]
    ImageProcess["Image Processing<br/>image_processor"]
    VideoProcess["Video Processing<br/>video_processor"]
    
    InputIDs["input_ids"]
    AttentionMask["attention_mask"]
    PixelValues["pixel_values"]
    ImageGrid["image_grid_thw"]
    VideoGrid["video_grid_thw"]
    
    Inputs["inputs dict"]
    
    Messages --> ApplyTemplate
    ApplyTemplate --> ChatTemplate
    ChatTemplate --> Tokenization
    ChatTemplate --> ImageProcess
    ChatTemplate --> VideoProcess
    
    Tokenization --> InputIDs
    Tokenization --> AttentionMask
    ImageProcess --> PixelValues
    ImageProcess --> ImageGrid
    VideoProcess --> PixelValues
    VideoProcess --> VideoGrid
    
    InputIDs --> Inputs
    AttentionMask --> Inputs
    PixelValues --> Inputs
    ImageGrid --> Inputs
    VideoGrid --> Inputs
```

**Diagram: AutoProcessor Processing Flow**

Sources: [README.md:176-183](), [README.md:226-234](), [README.md:314-322]()

### Processor Configuration

The processor provides control over visual token budgets:

**Image Processor Configuration:**
```python
processor.image_processor.size = {
    "longest_edge": 1280*32*32,  # max_pixels for images
    "shortest_edge": 256*32*32   # min_pixels for images
}
```

**Video Processor Configuration:**
```python
processor.video_processor.size = {
    "longest_edge": 16384*32*32,  # max total pixels for video
    "shortest_edge": 256*32*32    # min total pixels for video
}
```

**Frame Sampling:**
```python
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt",
    fps=4  # Control video frame sampling rate
)
```

Sources: [README.md:337-409](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-35]()

## Vision Processing with qwen-vl-utils

The `qwen-vl-utils` package provides preprocessing functions that work alongside or independently of the processor:

```mermaid
graph TB
    Messages["messages"]
    ProcessVision["process_vision_info()"]
    
    FetchImage["fetch_image()"]
    FetchVideo["fetch_video()"]
    SmartResize["smart_resize()"]
    
    LoadImage["Load from<br/>URL/path/base64"]
    LoadVideo["Load video<br/>Sample frames"]
    ResizeLogic["Maintain aspect ratio<br/>Round to patch size"]
    
    ImageTensors["image tensors"]
    VideoTensors["video tensors<br/>+ video_metadata"]
    VideoKwargs["video_kwargs"]
    
    Messages --> ProcessVision
    ProcessVision --> FetchImage
    ProcessVision --> FetchVideo
    
    FetchImage --> LoadImage
    FetchImage --> SmartResize
    FetchVideo --> LoadVideo
    FetchVideo --> SmartResize
    
    LoadImage --> ResizeLogic
    LoadVideo --> ResizeLogic
    
    ResizeLogic --> ImageTensors
    ResizeLogic --> VideoTensors
    ProcessVision --> VideoKwargs
```

**Diagram: qwen-vl-utils Processing Pipeline**

### Key Functions

**`process_vision_info(messages, image_patch_size=16, return_video_kwargs=True, return_video_metadata=True)`**

Main entry point for vision processing. Returns:
- `images`: List of processed image tensors
- `videos`: List of tuples `(video_tensor, video_metadata)` for Qwen3-VL
- `video_kwargs`: Dictionary with video processing parameters

**Important Parameters:**
- `image_patch_size`: Set to `14` for Qwen2.5-VL, `16` for Qwen3-VL
- `return_video_metadata`: Must be `True` for Qwen3-VL to return video metadata

Sources: [README.md:412-434](), [README.md:484-544](), [README.md:614-663](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

### Usage Pattern with qwen-vl-utils

```python
from qwen_vl_utils import process_vision_info

# Process vision info from messages
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16,
    return_video_kwargs=True, 
    return_video_metadata=True
)

# Split videos and metadata for Qwen3-VL
if videos is not None:
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

# Pass to processor with do_resize=False (already resized by qwen-vl-utils)
inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas,
    do_resize=False,
    return_tensors="pt",
    **video_kwargs
)
```

Sources: [README.md:639-652]()

## Model Generation

The `generate()` method produces output from the model:

```python
# Prepare inputs
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

# Generate response
generated_ids = model.generate(**inputs, max_new_tokens=128)

# Decode output (trim input tokens)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed, 
    skip_special_tokens=True, 
    clean_up_tokenization_spaces=False
)
```

**Common Generation Parameters:**
- `max_new_tokens`: Maximum number of tokens to generate
- `temperature`: Controls randomness (0.0 = deterministic)
- `top_p`: Nucleus sampling threshold
- `top_k`: Top-k sampling parameter
- `repetition_penalty`: Penalizes repeated tokens

Sources: [README.md:185-193](), [README.md:400-408]()

## Model Variants

The repository supports multiple model architectures across different size scales:

| Model Series | Sizes Available | Editions | Key Features |
|--------------|-----------------|----------|--------------|
| **Qwen3-VL Dense** | 2B, 4B, 8B, 32B | Instruct, Thinking | Standard transformer architecture |
| **Qwen3-VL MoE** | 30B-A3B, 235B-A22B | Instruct, Thinking | Mixture-of-Experts for efficiency |
| **Qwen2.5-VL** | 3B, 7B, 32B, 72B | Instruct | Previous generation |
| **Qwen2-VL** | 2B, 7B, 72B | Instruct | Earlier generation |

**Naming Convention:**
- Format: `Qwen3-VL-{size}-{edition}`
- MoE models: `Qwen3-VL-{total_params}-A{active_params}-{edition}`
  - Example: `Qwen3-VL-235B-A22B-Instruct` has 235B total parameters, 22B active per token

**Editions:**
- **Instruct**: Optimized for following instructions and general use
- **Thinking**: Enhanced reasoning with chain-of-thought capabilities

Sources: [README.md:16-21](), [README.md:43-55](), [README.md:63-66]()

## Device Management

The system supports flexible device placement:

```mermaid
graph TB
    DeviceMap["device_map parameter"]
    
    Auto["'auto'<br/>Automatic distribution"]
    SingleGPU["'cuda:0'<br/>Single GPU"]
    CPUFallback["'cpu'<br/>CPU inference"]
    Custom["dict mapping<br/>Custom placement"]
    
    MultiGPU["Multi-GPU<br/>Model sharding"]
    SingleDevice["Single device<br/>Full model"]
    SlowInference["Slow inference<br/>No GPU acceleration"]
    ManualControl["Manual layer<br/>distribution"]
    
    DeviceMap --> Auto
    DeviceMap --> SingleGPU
    DeviceMap --> CPUFallback
    DeviceMap --> Custom
    
    Auto --> MultiGPU
    SingleGPU --> SingleDevice
    CPUFallback --> SlowInference
    Custom --> ManualControl
```

**Diagram: Device Placement Options**

**Example configurations:**

```python
# Automatic multi-GPU distribution
model = AutoModelForImageTextToText.from_pretrained(
    model_name, 
    device_map="auto"
)

# Single GPU
model = AutoModelForImageTextToText.from_pretrained(
    model_name, 
    device_map="cuda:0"
)

# Move inputs to model device
inputs = inputs.to(model.device)
```

Sources: [README.md:144-160](), [README.md:183-184]()

## Flash Attention Integration

Flash Attention 2 provides optimized attention computation:

```python
import torch
from transformers import AutoModelForImageTextToText

# Load with Flash Attention 2
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

**Requirements:**
- Flash Attention 2 library: `pip install -U flash-attn --no-build-isolation`
- Compatible hardware (see flash-attention documentation)
- Model dtype must be `torch.float16` or `torch.bfloat16`

**Benefits:**
- Reduced memory usage, especially with multiple images or videos
- Faster inference speed
- Better scaling for long sequences

Sources: [README.md:152-158](), [README.md:740-761]()

## Batch Processing

The system supports batch inference for processing multiple requests simultaneously:

```python
# Set padding side for batch generation
processor.tokenizer.padding_side = 'left'

# Multiple message conversations
messages1 = [{"role": "user", "content": [...]}]
messages2 = [{"role": "user", "content": [...]}]
messages = [messages1, messages2]

# Process batch with padding
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt",
    padding=True  # Required for batch processing
)
inputs = inputs.to(model.device)

# Batch generation
generated_ids = model.generate(**inputs, max_new_tokens=128)
```

**Key Considerations:**
- Set `padding_side='left'` for generation tasks
- Enable `padding=True` in processor
- All sequences padded to same length
- Batch processing improves throughput but requires more memory

Sources: [README.md:288-333]()

## Component Dependencies

```mermaid
graph TB
    subgraph "External Libraries"
        Transformers["transformers>=4.57.0"]
        PyTorch["torch"]
        PIL["Pillow"]
        QwenUtils["qwen-vl-utils"]
    end
    
    subgraph "Core Components"
        AutoModel["AutoModelForImageTextToText"]
        AutoProc["AutoProcessor"]
        ProcessVision["process_vision_info"]
    end
    
    subgraph "Optional Acceleration"
        FlashAttn["flash-attn"]
        Decord["decord"]
        TorchCodec["torchcodec"]
    end
    
    Transformers --> AutoModel
    Transformers --> AutoProc
    PyTorch --> AutoModel
    QwenUtils --> ProcessVision
    PIL --> ProcessVision
    
    FlashAttn -.->|"attn_implementation='flash_attention_2'"| AutoModel
    Decord -.->|"faster video loading"| ProcessVision
    TorchCodec -.->|"video backend"| ProcessVision
```

**Diagram: Component Dependencies**

**Required:**
- `transformers>=4.57.0`: Core model and processor classes
- `torch`: PyTorch framework
- `qwen-vl-utils`: Vision preprocessing utilities [qwen-vl-utils/pyproject.toml:2-13]()
- `Pillow`: Image loading and processing [qwen-vl-utils/pyproject.toml:10]()

**Optional but Recommended:**
- `flash-attn`: Optimized attention computation
- `decord` or `torchcodec`: Faster video decoding [qwen-vl-utils/pyproject.toml:36-38](), [docker/Dockerfile-qwen3vl-cu128:8]()
- `accelerate`: Multi-GPU distribution [docker/Dockerfile-qwen3vl-cu128:11]()

Sources: [README.md:133-135](), [README.md:416-419](), [README.md:667-685](), [docker/Dockerfile-qwen3vl-cu128:5-11](), [qwen-vl-utils/pyproject.toml:8-13]()

---

# Page: Vision Processing Pipeline

# Vision Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-utils/.python-version](qwen-vl-utils/.python-version)
- [qwen-vl-utils/README.md](qwen-vl-utils/README.md)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/requirements.lock](qwen-vl-utils/requirements.lock)
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py](qwen-vl-utils/src/qwen_vl_utils/__init__.py)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



## Purpose and Scope

The Vision Processing Pipeline is implemented in the `qwen-vl-utils` library and provides preprocessing capabilities for images and videos before they are consumed by Qwen-VL models. This pipeline handles diverse input formats, dynamic resizing based on token budgets, and video frame sampling across multiple decoding backends.

This document covers the preprocessing layer only. For information about loading models and running inference with processed inputs, see [Model Loading and Inference](#4.3). For details on the message format structure that feeds into this pipeline, see [Message Formats and Multimodal Inputs](#4.4).

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:1-534](), [qwen-vl-utils/README.md:1-141]()

---

## Architecture Overview

The vision processing pipeline follows a three-stage architecture: extraction, retrieval, and transformation.

```mermaid
graph TB
    subgraph "Input Layer"
        MESSAGES["messages<br/>(List[Dict])"]
    end
    
    subgraph "Extraction Stage"
        EXTRACT["extract_vision_info()<br/>Parse message content"]
        VISION_INFOS["vision_infos<br/>(List[Dict])"]
    end
    
    subgraph "Retrieval Stage"
        FETCH_IMG["fetch_image()<br/>Image retrieval"]
        FETCH_VID["fetch_video()<br/>Video retrieval"]
        
        subgraph "Image Sources"
            IMG_FILE["Local paths"]
            IMG_URL["HTTP/HTTPS URLs"]
            IMG_B64["Base64 encoded"]
            IMG_PIL["PIL.Image objects"]
        end
        
        subgraph "Video Sources"
            VID_FILE["Video files"]
            VID_FRAMES["Frame lists"]
        end
        
        subgraph "Video Backends"
            TORCHCODEC["torchcodec<br/>(fastest)"]
            DECORD["decord"]
            TORCHVISION["torchvision"]
        end
    end
    
    subgraph "Transformation Stage"
        RESIZE["smart_resize()<br/>Dynamic sizing"]
        SMART_NFRAMES["smart_nframes()<br/>Frame sampling"]
    end
    
    subgraph "Output Layer"
        IMG_OUT["image_inputs<br/>(List[PIL.Image])"]
        VID_OUT["video_inputs<br/>(List[torch.Tensor])"]
        VID_KWARGS["video_kwargs<br/>(Dict)"]
    end
    
    MESSAGES --> EXTRACT
    EXTRACT --> VISION_INFOS
    VISION_INFOS --> FETCH_IMG
    VISION_INFOS --> FETCH_VID
    
    IMG_FILE --> FETCH_IMG
    IMG_URL --> FETCH_IMG
    IMG_B64 --> FETCH_IMG
    IMG_PIL --> FETCH_IMG
    
    VID_FILE --> FETCH_VID
    VID_FRAMES --> FETCH_VID
    
    FETCH_VID --> TORCHCODEC
    FETCH_VID --> DECORD
    FETCH_VID --> TORCHVISION
    
    FETCH_IMG --> RESIZE
    TORCHCODEC --> SMART_NFRAMES
    DECORD --> SMART_NFRAMES
    TORCHVISION --> SMART_NFRAMES
    SMART_NFRAMES --> RESIZE
    
    RESIZE --> IMG_OUT
    RESIZE --> VID_OUT
    RESIZE --> VID_KWARGS
    
    IMG_OUT --> PROCESSOR["AutoProcessor<br/>(Transformers)"]
    VID_OUT --> PROCESSOR
    VID_KWARGS --> PROCESSOR
```

The pipeline is orchestrated by the `process_vision_info()` function, which serves as the main entry point. It coordinates extraction, fetching, and transformation stages to produce outputs compatible with Hugging Face's `AutoProcessor`.

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534](), [qwen-vl-utils/src/qwen_vl_utils/__init__.py:1-8]()

---

## Main Entry Point: process_vision_info

The `process_vision_info()` function accepts conversation messages and returns preprocessed visual inputs.

```mermaid
graph LR
    INPUT["conversations<br/>(messages)"]
    PROCESS["process_vision_info()"]
    
    subgraph "Return Values"
        IMG["image_inputs<br/>Optional[List[PIL.Image]]"]
        VID["video_inputs<br/>Optional[List[torch.Tensor]]"]
        KWARGS["video_kwargs<br/>Optional[Dict]"]
    end
    
    INPUT --> PROCESS
    PROCESS --> IMG
    PROCESS --> VID
    PROCESS --> KWARGS
    
    PROCESS -.->|calls| EXTRACT_FUNC["extract_vision_info()"]
    PROCESS -.->|calls| FETCH_IMG_FUNC["fetch_image()"]
    PROCESS -.->|calls| FETCH_VID_FUNC["fetch_video()"]
```

### Function Signature

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `conversations` | `Union[List[Dict], List[List[Dict]]]` | Required | Message list or batch of message lists |
| `return_video_kwargs` | `bool` | `False` | Whether to return video processing metadata |
| `return_video_metadata` | `bool` | `False` | Whether to return detailed video metadata (Qwen3VL only) |
| `image_patch_size` | `int` | `14` | Patch size for vision encoder (14 for Qwen2VL/2.5VL, 16 for Qwen3VL) |

### Return Values

| Return | Type | Condition |
|--------|------|-----------|
| `image_inputs` | `Optional[List[Image.Image]]` | `None` if no images present |
| `video_inputs` | `Optional[List[torch.Tensor]]` | `None` if no videos present |
| `video_kwargs` | `Dict[str, Any]` | Only if `return_video_kwargs=True` |

### Implementation Details

The function executes the following steps:

1. **Extract vision info** - Calls `extract_vision_info()` to parse message content [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:508]().
2. **Process each vision element** - Iterates through extracted vision info [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:513-522]().
3. **Handle images** - Calls `fetch_image()` for image/image_url entries [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:514-515]().
4. **Handle videos** - Calls `fetch_video()` for video entries with metadata tracking [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:516-520]().
5. **Prepare outputs** - Constructs return values based on flags [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:523-534]().

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534]()

---

## Vision Info Extraction

The `extract_vision_info()` function parses conversation messages to identify visual content elements.

```mermaid
graph TB
    INPUT["conversations"]
    CHECK{"Is single<br/>conversation?"}
    WRAP["Wrap in list"]
    ITERATE["Iterate messages"]
    
    subgraph "Message Processing"
        CONTENT_CHECK{"content is<br/>list?"}
        ITERATE_CONTENT["Iterate content elements"]
        VISION_CHECK{"Has image/<br/>video key?"}
        APPEND["Append to vision_infos"]
    end
    
    OUTPUT["vision_infos<br/>(List[Dict])"]
    
    INPUT --> CHECK
    CHECK -->|Yes| WRAP
    CHECK -->|No| ITERATE
    WRAP --> ITERATE
    ITERATE --> CONTENT_CHECK
    CONTENT_CHECK -->|Yes| ITERATE_CONTENT
    CONTENT_CHECK -->|No| ITERATE
    ITERATE_CONTENT --> VISION_CHECK
    VISION_CHECK -->|Yes| APPEND
    VISION_CHECK -->|No| ITERATE_CONTENT
    APPEND --> OUTPUT
```

### Detected Vision Elements

The function identifies elements containing any of:
- `"image"` key
- `"image_url"` key  
- `"video"` key
- `"type"` field with values `"image"`, `"image_url"`, or `"video"`

[qwen-vl-utils/src/qwen_vl_utils/vision_process.py:491-497]()

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:483-498]()

---

## Image Processing

### fetch_image Function

The `fetch_image()` function retrieves and preprocesses individual images from various input formats.

```mermaid
graph TB
    INPUT["ele: Dict"]
    EXTRACT_KEY{"Extract 'image'<br/>or 'image_url'"}
    
    subgraph "Format Detection"
        PIL_CHECK{"PIL.Image<br/>object?"}
        HTTP_CHECK{"Starts with<br/>http(s)?"}
        FILE_CHECK{"Starts with<br/>file://?"}
        B64_CHECK{"Starts with<br/>data:image?"}
        LOCAL["Local file path"]
    end
    
    subgraph "Loading"
        DIRECT["Use directly"]
        HTTP_LOAD["requests.get()<br/>+ BytesIO"]
        FILE_LOAD["Image.open()"]
        B64_LOAD["base64.b64decode()<br/>+ BytesIO"]
    end
    
    RGB["to_rgb()<br/>Convert to RGB"]
    RESIZE_CHECK{"Has resized_height<br/>and resized_width?"}
    CALC_SIZE["Calculate size from<br/>image dimensions"]
    USE_SIZE["Use provided size"]
    SMART_RESIZE_FUNC["smart_resize()"]
    FINAL_RESIZE["image.resize()"]
    OUTPUT["PIL.Image"]
    
    INPUT --> EXTRACT_KEY
    EXTRACT_KEY --> PIL_CHECK
    PIL_CHECK -->|Yes| DIRECT
    PIL_CHECK -->|No| HTTP_CHECK
    HTTP_CHECK -->|Yes| HTTP_LOAD
    HTTP_CHECK -->|No| FILE_CHECK
    FILE_CHECK -->|Yes| FILE_LOAD
    FILE_CHECK -->|No| B64_CHECK
    B64_CHECK -->|Yes| B64_LOAD
    B64_CHECK -->|No| LOCAL
    LOCAL --> FILE_LOAD
    
    DIRECT --> RGB
    HTTP_LOAD --> RGB
    FILE_LOAD --> RGB
    B64_LOAD --> RGB
    
    RGB --> RESIZE_CHECK
    RESIZE_CHECK -->|Yes| USE_SIZE
    RESIZE_CHECK -->|No| CALC_SIZE
    USE_SIZE --> SMART_RESIZE_FUNC
    CALC_SIZE --> SMART_RESIZE_FUNC
    SMART_RESIZE_FUNC --> FINAL_RESIZE
    FINAL_RESIZE --> OUTPUT
```

### Supported Input Formats

| Format | Detection Pattern | Processing Method |
|--------|------------------|-------------------|
| PIL Image | `isinstance(image, Image.Image)` | Direct usage [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:101-102]() |
| HTTP URL | `startswith("http://")` or `startswith("https://")` | `requests.get()` + `BytesIO` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:103-107]() |
| File URL | `startswith("file://")` | `Image.open(image[7:])` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:108-109]() |
| Base64 | `startswith("data:image")` with `"base64,"` | `base64.b64decode()` + `BytesIO` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:110-115]() |
| Local Path | Default case | `Image.open(image)` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:117]() |

### Image Resizing Logic

The function applies dynamic resizing based on:

1. **Patch factor** = `image_patch_size * SPATIAL_MERGE_SIZE`. For Qwen2VL, this is `14 * 2 = 28` pixels [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:100]().
2. **Explicit dimensions** - If `resized_height` and `resized_width` are provided in the element dict [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:123-128]().
3. **Dynamic sizing** - Otherwise, use `smart_resize()` with constraints:
   - `min_pixels`: Defaults to `IMAGE_MIN_TOKEN_NUM * patch_factor²` = `4 * 28² = 3,136` pixels [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:131]().
   - `max_pixels`: Defaults to `IMAGE_MAX_TOKEN_NUM * patch_factor²` = `16,384 * 28² = 12,845,056` pixels [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:132]().

### Color Space Conversion

The `to_rgb()` helper converts images to RGB color space:
- **RGBA images**: Creates white background, pastes image using alpha channel as mask [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:85-87]().
- **Other formats**: Converts to RGB using PIL's `convert("RGB")` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:90]().

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:84-91]()

---

## Dynamic Resizing: smart_resize

The `smart_resize()` function is the core resizing algorithm that balances aspect ratio preservation with token budget constraints.

```mermaid
graph TB
    INPUT["height, width,<br/>factor, min_pixels, max_pixels"]
    ASPECT_CHECK{"aspect ratio<br/>> MAX_RATIO?"}
    ERROR["Raise ValueError"]
    
    ROUND["h_bar = round_by_factor(height)<br/>w_bar = round_by_factor(width)"]
    
    CHECK_MAX{"h_bar * w_bar<br/>> max_pixels?"}
    SCALE_DOWN["beta = sqrt((h*w) / max_pixels)<br/>h_bar = floor_by_factor(h / beta)<br/>w_bar = floor_by_factor(w / beta)"]
    
    CHECK_MIN{"h_bar * w_bar<br/>< min_pixels?"}
    SCALE_UP["beta = sqrt(min_pixels / (h*w))<br/>h_bar = ceil_by_factor(h * beta)<br/>w_bar = ceil_by_factor(w * beta)"]
    
    OUTPUT["(h_bar, w_bar)"]
    
    INPUT --> ASPECT_CHECK
    ASPECT_CHECK -->|Yes| ERROR
    ASPECT_CHECK -->|No| ROUND
    ROUND --> CHECK_MAX
    CHECK_MAX -->|Yes| SCALE_DOWN
    CHECK_MAX -->|No| CHECK_MIN
    SCALE_DOWN --> OUTPUT
    CHECK_MIN -->|Yes| SCALE_UP
    CHECK_MIN -->|No| OUTPUT
    SCALE_UP --> OUTPUT
```

### Algorithm Steps

1. **Aspect ratio validation**: Ensures `max(h,w) / min(h,w) <= MAX_RATIO` (200) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:67-70]().
2. **Initial rounding**: Round dimensions to nearest multiple of `factor` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:71-72]().
3. **Downscale if needed**: If total pixels exceed `max_pixels`, scale down proportionally [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:73-76]().
4. **Upscale if needed**: If total pixels below `min_pixels`, scale up proportionally [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:77-80]().

### Rounding Helper Functions

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `round_by_factor(number, factor)` | Round to nearest multiple | `round(number / factor) * factor` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:41-43]() |
| `ceil_by_factor(number, factor)` | Round up to multiple | `math.ceil(number / factor) * factor` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:46-48]() |
| `floor_by_factor(number, factor)` | Round down to multiple | `math.floor(number / factor) * factor` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:51-53]() |

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-82](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:41-53]()

---

## Video Processing

### fetch_video Function

The `fetch_video()` function handles video retrieval, frame sampling, and resizing through multiple backend engines.

```mermaid
graph TB
    INPUT["ele: Dict"]
    TYPE_CHECK{"video value<br/>is string?"}
    
    subgraph "Video File Path"
        BACKEND_SELECT["get_video_reader_backend()"]
        
        subgraph "Backend Priority"
            CHECK_TC["torchcodec<br/>available?"}
            CHECK_DC["decord<br/>available?"}
            USE_TV["Use torchvision"]
        end
        
        READ_TC["_read_video_torchcodec()"]
        READ_DC["_read_video_decord()"]
        READ_TV["_read_video_torchvision()"]
    end
    
    subgraph "Frame List"
        PARALLEL["ThreadPoolExecutor<br/>parallel fetch_image()"]
        PAD["Pad to FRAME_FACTOR multiple"]
    end
    
    SMART_NF["smart_nframes()<br/>Calculate target frames"]
    SAMPLE["Linear sampling<br/>torch.linspace()"]
    
    CALC_MAX["Calculate max_pixels<br/>from total_pixels / nframes"]
    SMART_RES["smart_resize()"]
    TRANSFORM["torchvision.transforms<br/>.functional.resize()"]
    
    OUTPUT["video: torch.Tensor (T,C,H,W)<br/>metadata: Dict<br/>sample_fps: float"]
    
    INPUT --> TYPE_CHECK
    TYPE_CHECK -->|Yes| BACKEND_SELECT
    TYPE_CHECK -->|No| PARALLEL
    
    BACKEND_SELECT --> CHECK_TC
    CHECK_TC -->|Yes| READ_TC
    CHECK_TC -->|No| CHECK_DC
    CHECK_DC -->|Yes| READ_DC
    CHECK_DC -->|No| USE_TV
    USE_TV --> READ_TV
    
    READ_TC --> SMART_NF
    READ_DC --> SMART_NF
    READ_TV --> SMART_NF
    PARALLEL --> PAD
    PAD --> SMART_NF
    
    SMART_NF --> SAMPLE
    SAMPLE --> CALC_MAX
    CALC_MAX --> SMART_RES
    SMART_RES --> TRANSFORM
    TRANSFORM --> OUTPUT
```

### Video Backend Selection

The system selects a backend in the following priority order [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:390-400]():

1. **Environment override**: If `FORCE_QWENVL_VIDEO_READER` is set.
2. **torchcodec**: Preferred for performance (fastest).
3. **decord**: Second choice if available.
4. **torchvision**: Fallback default.

### Video Reading Backends

- **torchcodec Backend**: Uses `torchcodec.decoders.VideoDecoder` for optimized decoding [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:338-377]().
- **decord Backend**: Uses `decord.VideoReader` for fast batch frame extraction [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:292-329]().
- **torchvision Backend**: Fallback using `torchvision.io.read_video` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:184-225]().

### Frame List Processing

When `ele["video"]` is a list of frame paths [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:416-446]():

1. **Parallel fetching**: Uses `ThreadPoolExecutor` with up to `MAX_NUM_WORKERS_FETCH_VIDEO` (8) workers.
2. **Frame processing**: Each frame processed via `fetch_image()`.
3. **Padding**: Extends list to nearest `FRAME_FACTOR` (2) multiple by repeating the last frame.

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-481](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:380-400]()

---

## Frame Sampling: smart_nframes

The `smart_nframes()` function calculates the optimal number of frames to extract from a video.

```mermaid
graph TB
    INPUT["ele: Dict<br/>total_frames: int<br/>video_fps: float"]
    
    CHECK_MODE{"Has 'nframes'<br/>in ele?"}
    
    subgraph "Explicit Mode"
        ROUND_NF["nframes = round_by_factor(ele['nframes'])"]
    end
    
    subgraph "FPS-based Mode"
        GET_FPS["fps = ele.get('fps', FPS=2.0)"]
        GET_MIN["min_frames = ceil_by_factor(<br/>ele.get('min_frames', 4))"]
        GET_MAX["max_frames = floor_by_factor(<br/>ele.get('max_frames', min(768, total)))"]
        CALC["nframes = total_frames / video_fps * fps"]
        CLAMP["nframes = min(max(nframes, min_frames),<br/>max_frames), total_frames)"]
        FLOOR["nframes = floor_by_factor(nframes)"]
    end
    
    VALIDATE{"FRAME_FACTOR <= nframes<br/><= total_frames?"}
    ERROR["Raise ValueError"]
    OUTPUT["nframes"]
    
    INPUT --> CHECK_MODE
    CHECK_MODE -->|Yes| ROUND_NF
    CHECK_MODE -->|No| GET_FPS
    
    GET_FPS --> GET_MIN
    GET_MIN --> GET_MAX
    GET_MAX --> CALC
    CALC --> CLAMP
    CLAMP --> FLOOR
    
    ROUND_NF --> VALIDATE
    FLOOR --> VALIDATE
    VALIDATE -->|Yes| OUTPUT
    VALIDATE -->|No| ERROR
```

### Configuration Options

The function accepts either `nframes` or `fps` (mutually exclusive) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:167]():

| Mode | Parameters | Defaults |
|------|------------|----------|
| **Explicit** | `nframes` | Must be in `[FRAME_FACTOR, total_frames]` |
| **FPS-based** | `fps` | `FPS = 2.0` |
| | `min_frames` | `FPS_MIN_FRAMES = 4` |
| | `max_frames` | `min(FPS_MAX_FRAMES=768, total_frames)` |

### Calculation Formula (FPS Mode)

```
nframes = (total_frames / video_fps) * fps
nframes = clamp(nframes, min_frames, max_frames, total_frames)
nframes = floor_by_factor(nframes, FRAME_FACTOR)
```

[qwen-vl-utils/src/qwen_vl_utils/vision_process.py:171-178]()

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-181]()

---

## Configuration Constants

### Global Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_RATIO` | `200` | Maximum allowed aspect ratio |
| `SPATIAL_MERGE_SIZE` | `2` | Spatial merging factor |
| `FRAME_FACTOR` | `2` | Frame count must be multiple of this |

[qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-33]()

### Token Limits

| Constant | Value | Description |
|----------|-------|-------------|
| `IMAGE_MIN_TOKEN_NUM` | `4` | Minimum tokens per image |
| `IMAGE_MAX_TOKEN_NUM` | `16384` | Maximum tokens per image |
| `VIDEO_MIN_TOKEN_NUM` | `128` | Minimum tokens per video |
| `VIDEO_MAX_TOKEN_NUM` | `768` | Maximum tokens per video |

[qwen-vl-utils/src/qwen_vl_utils/vision_process.py:26-29]()

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_SEQ_LEN` | `128000` | Max sequence length for token budget calculation [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:37]() |
| `FORCE_QWENVL_VIDEO_READER` | `None` | Force specific video backend [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:386]() |
| `TORCHCODEC_NUM_THREADS` | `8` | Threads for torchcodec backend [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:353]() |

**Sources**: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-38]()

---

## Integration with Transformers

The vision processing pipeline produces outputs that are consumed by Hugging Face's `AutoProcessor`.

```mermaid
graph LR
    MESSAGES["messages<br/>(conversation format)"]
    
    subgraph "qwen-vl-utils"
        PROCESS["process_vision_info()"]
        IMG_OUT["image_inputs"]
        VID_OUT["video_inputs"]
        KWARGS["video_kwargs"]
    end
    
    subgraph "Transformers"
        TEMPLATE["processor.apply_chat_template()"]
        TEXT["text: str"]
        PROCESSOR["processor()"]
        INPUTS["model inputs"]
    end
    
    MESSAGES --> PROCESS
    PROCESS --> IMG_OUT
    PROCESS --> VID_OUT
    PROCESS --> KWARGS
    
    MESSAGES --> TEMPLATE
    TEMPLATE --> TEXT
    
    TEXT --> PROCESSOR
    IMG_OUT --> PROCESSOR
    VID_OUT --> PROCESSOR
    KWARGS --> PROCESSOR
    
    PROCESSOR --> INPUTS
```

### Example Usage (Qwen3VL)

```python
from qwen_vl_utils import process_vision_info

text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16, 
    return_video_kwargs=True, 
    return_video_metadata=True
)

# Handle potential video metadata for Qwen3VL
if videos is not None:
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas, 
    **video_kwargs
)
```

[qwen-vl-utils/README.md:124-137]()

**Sources**: [qwen-vl-utils/README.md:15-141]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



## Purpose and Scope

This document describes the technical architecture of the Qwen3-VL model family, including the vision encoder, language model backbone, multimodal fusion mechanism, and position encoding system. It covers the architectural innovations that enable Qwen3-VL's multimodal capabilities and explains the differences between model variants (Qwen2VL, Qwen2.5VL, Qwen3VL) and configurations (Dense vs MoE).

For information about preprocessing images and videos before they enter the model, see [Vision Processing Pipeline](#4.1). For details on loading and running inference, see [Model Loading and Inference](#4.3). For position encoding implementation details during fine-tuning, see [Position Encoding and RoPE](#7.4).

## Architecture Overview

Qwen3-VL is a multimodal vision-language model that combines a vision encoder with a large language model backbone to process both visual and textual inputs. The architecture consists of three main components:

1.  **Vision Encoder**: Processes images and video frames into visual tokens.
2.  **Multimodal Fusion Layer**: Projects visual features into the language model's embedding space.
3.  **Language Model Backbone**: Generates text conditioned on multimodal inputs.

### System to Code Entity Mapping

The following diagram maps the conceptual architectural components to the specific classes and functions implemented in the codebase.

```mermaid
graph TB
    subgraph InputProcessing["Input Processing (qwen-vl-utils)"]
        PV["process_vision_info"]
    end
    
    subgraph VisionEncoder["Vision Encoder"]
        Q3Vision["Qwen3VLVisionModel"]
        DeepStack["DeepStack Fusion Logic"]
        Q3Vision --> DeepStack
    end
    
    subgraph Fusion["Multimodal Fusion"]
        MLP["Qwen3VLModel.visual.merger"]
        Q3Vision --> MLP
    end
    
    subgraph LLM["Language Model Backbone"]
        Dense["Qwen3VLModel"]
        MoE["Qwen3VLMoeModel"]
        MRoPE["apply_rotary_pos_emb"]
        
        MLP --> Dense
        MLP --> MoE
        MRoPE -.-> Dense
        MRoPE -.-> MoE
    end

    subgraph Training["Training Logic"]
        Trainer["Qwen3VLTrainer"]
        Fwd["qwen3vl_forward"]
    end

    PV --> Q3Vision
    Dense --> Trainer
    MoE --> Trainer
    Trainer --> Fwd
```

**Sources**: [README.md:43-55](), [qwen-vl-finetune/qwenvl/train/trainer.py:19-27](), [qwen-vl-finetune/qwenvl/train/trainer.py:163-171]()

### Key Architectural Innovations

The Qwen3-VL architecture introduces three major innovations compared to its predecessors:

| Innovation | Purpose | Benefit |
| :--- | :--- | :--- |
| **Interleaved-MRoPE** | 3D positional encoding (temporal, height, width) | Enhanced long-horizon video reasoning with full-frequency allocation |
| **DeepStack** | Multi-level ViT feature fusion | Captures fine-grained visual details and improves image-text alignment |
| **Text-Timestamp Alignment** | Precise temporal event localization | Superior video temporal modeling beyond T-RoPE |

**Sources**: [README.md:50-54]()

## Vision Encoder

### Vision Transformer (ViT) Backbone

The vision encoder uses a Vision Transformer to process images and video frames. Images are divided into patches, which are then embedded and processed through transformer layers.

The patch size differs between model variants:
*   **Qwen2.5-VL**: 14×14 pixels per patch.
*   **Qwen3-VL**: 16×16 pixels per patch.

This affects the compression ratio and number of visual tokens generated from an image.

**Sources**: [README.md:424](), [README.md:479]()

### DeepStack Feature Fusion

DeepStack is a key innovation that fuses features from multiple ViT layers rather than using only the final layer output. This multi-level fusion captures both low-level visual details and high-level semantic information.

DeepStack enables:
*   **Fine-grained detail preservation** from early layers.
*   **Semantic understanding** from deep layers.
*   **Sharper image-text alignment** through comprehensive feature representation.

**Sources**: [README.md:52]()

## Multimodal Fusion Layer

### MLP Projector

The MLP (Multi-Layer Perceptron) projector bridges the vision encoder and language model by projecting visual features into the language model's embedding space. This aligns the visual feature dimensionality with the text embedding dimensionality.

### Visual Token Integration

After projection, visual tokens are inserted into the text token sequence at appropriate positions marked by special tokens:
*   `<|vision_start|>` (ID: 151652)
*   `<|image_pad|>` (ID: 151655)
*   `<|video_pad|>` (ID: 151656)
*   `<|vision_end|>`

**Sources**: [README.md:729](), [README.md:736](), [qwen-vl-finetune/qwenvl/data/rope2d.py:20-22]()

## Language Model Backbone

### Model Variants and Sizes

Qwen3-VL offers multiple model variants across different scales:

| Model | Parameters | Active Params (MoE) | Architecture Type |
| :--- | :--- | :--- | :--- |
| Qwen3-VL-2B | 2B | - | Dense |
| Qwen3-VL-4B | 4B | - | Dense |
| Qwen3-VL-8B | 8B | - | Dense |
| Qwen3-VL-32B | 32B | - | Dense |
| Qwen3-VL-30B-A3B | 30B | ~3B | MoE |
| Qwen3-VL-235B-A22B | 235B | ~22B | MoE |

**Sources**: [README.md:63-66]()

### Dense vs Mixture-of-Experts (MoE)

**Dense Models**: Represented by the `Qwen3VLModel` class. All parameters are activated for every token.
**MoE Models**: Represented by the `Qwen3VLMoeModel` class. Only a subset of experts are activated per token.

When serving MoE models with vLLM, expert parallelism is required:
```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --tensor-parallel-size 8 \
  --enable-expert-parallel
```

**Sources**: [qwen-vl-finetune/qwenvl/train/trainer.py:21-26](), [README.md:877-886]()

## Position Encoding System

### Interleaved-MRoPE (Multi-Resolution Rotary Position Embedding)

Qwen3-VL uses Interleaved-MRoPE, a 3D position encoding scheme that captures temporal (t), height (h), and width (w) dimensions. The implementation in `get_rope_index_3` calculates these indices based on grid shapes.

```mermaid
sequenceDiagram
    participant D as Data Loader
    participant R as rope2d.py:get_rope_index_3
    participant M as Modeling:apply_rotary_pos_emb
    
    D->>R: input_ids, image_grid_thw, video_grid_thw
    Note over R: Split video_grid_thw by frame
    R->>R: Calculate t, h, w indices
    R-->>M: position_ids (3, batch, seq)
    Note over M: Apply cos/sin based on mrope_section
```

The `mrope_section` configuration defines dimension allocation:
```json
"mrope_section": [24, 20, 20]
```
This allocates 24 dimensions for temporal, 20 for height, and 20 for width encoding.

**Sources**: [qwen-vl-finetune/qwenvl/data/rope2d.py:5-102](), [qwen-vl-finetune/qwenvl/train/trainer.py:135-137](), [README.md:776-780]()

### Text-Timestamp Alignment

Unlike previous versions that used absolute time position IDs, Qwen3-VL uses timestamps to separate video frames. In `get_rope_index_3`, the temporal index `t_index` is treated specially because temporal information for videos is encoded via timestamps in the text stream (e.g., `<t1> <vision_start> ...`).

**Sources**: [README.md:54](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-19](), [qwen-vl-finetune/qwenvl/data/rope2d.py:86-87]()

### YaRN Extension for Long Context

For context lengths beyond 256K tokens, Qwen3-VL supports YaRN. Because Interleaved-MRoPE's position IDs grow more slowly than vanilla RoPE, a smaller scaling factor (e.g., `factor=2` or `3` for 1M context) is required.

**Sources**: [README.md:766-795]()

## Attention Mechanisms

### Flash Attention 2 Support

Qwen3-VL supports Flash Attention 2 via `flash_attn_varlen_func`. The `flash_attention_forward` function in the trainer handles the non-transposed inputs required by FA2 and manages `cu_seqlens` for variable-length sequences.

**Sources**: [qwen-vl-finetune/qwenvl/train/trainer.py:33-108](), [README.md:740-761]()

## Compression Ratio and Visual Tokens

The compression ratio determines how many visual tokens are generated from an image. Qwen3-VL uses a patch size of 16x16 and a compression ratio of 32.

The processor allows control over visual token budget:
```python
# Configure image token budget (256-1280 tokens per image for Qwen3-VL)
processor.image_processor.size = {
    "longest_edge": 1280*32*32,
    "shortest_edge": 256*32*32
}
```

**Sources**: [README.md:339-356](), [README.md:424]()

---

# Page: Model Loading and Inference

# Model Loading and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page documents the core mechanisms for loading Qwen3-VL models and performing inference using different backends. It covers model initialization with `AutoModelForImageTextToText`, processor setup, device placement strategies, optimization techniques (Flash Attention 2), and the `model.generate()` workflow. For dataset format and message construction, see [4.4 Message Formats and Multimodal Inputs](). For deployment architectures and serving configurations, see [6. Deployment]().

---

## Model Loading Architecture

The Qwen3-VL repository supports two primary inference backends: the Hugging Face Transformers library and vLLM. Each backend provides different trade-offs between ease of use, throughput, and memory efficiency.

### Inference Backend Flow
```mermaid
graph TB
    subgraph UserCode["User Code"]
        LoadRequest["Model Load Request"]
        InferenceCall["Inference Call"]
    end
    
    subgraph TransformersBackend["Transformers Backend"]
        AMFITT["AutoModelForImageTextToText<br/>from_pretrained()"]
        ModelConfig["config.json<br/>ModelConfig"]
        DeviceMap["device_map='auto'<br/>accelerate"]
        FlashAttn["attn_implementation<br/>='flash_attention_2'"]
        HFGenerate["model.generate()"]
    end
    
    subgraph vLLMBackend["vLLM Backend"]
        LLMClass["vllm.LLM"]
        TPConfig["tensor_parallel_size"]
        MemUtil["gpu_memory_utilization"]
        vLLMGenerate["llm.generate()"]
    end
    
    subgraph ProcessorLayer["Processor Layer"]
        AutoProc["AutoProcessor<br/>from_pretrained()"]
        ApplyTemplate["apply_chat_template()"]
        TokenizeInputs["tokenize inputs"]
    end
    
    subgraph ModelWeights["Model Weights"]
        HFHub["HuggingFace Hub<br/>ModelScope"]
        LocalPath["Local Checkpoint<br/>Path"]
    end
    
    LoadRequest --> AMFITT
    LoadRequest --> LLMClass
    
    AMFITT --> ModelConfig
    AMFITT --> DeviceMap
    AMFITT --> FlashAttn
    LLMClass --> TPConfig
    LLMClass --> MemUtil
    
    AMFITT --> HFHub
    AMFITT --> LocalPath
    LLMClass --> HFHub
    LLMClass --> LocalPath
    
    AutoProc --> HFHub
    AutoProc --> LocalPath
    
    InferenceCall --> ApplyTemplate
    ApplyTemplate --> TokenizeInputs
    TokenizeInputs --> HFGenerate
    TokenizeInputs --> vLLMGenerate
    
    HFGenerate --> ModelConfig
    vLLMGenerate --> TPConfig
```

**Diagram: Model loading and inference architecture showing two backend options**

Sources: [README.md:144-194](), [web_demo_mm.py:66-105]()

---

## Loading Models with Transformers

### Basic Model Loading

The primary interface for loading Qwen3-VL models is `AutoModelForImageTextToText.from_pretrained()`. This automatically detects the model architecture from `config.json` and initializes the appropriate model class.

```python
from transformers import AutoModelForImageTextToText, AutoProcessor

# Basic loading with automatic dtype and device placement
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    dtype="auto",
    device_map="auto"
)

processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")
```

**Key Parameters:**

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| `dtype` | Data type for model weights | `"auto"`, `torch.bfloat16`, `torch.float16` |
| `device_map` | Device placement strategy | `"auto"`, `"cuda"`, `"cpu"`, custom dict |
| `attn_implementation` | Attention mechanism | `"eager"`, `"flash_attention_2"`, `"sdpa"` |
| `trust_remote_code` | Allow custom modeling code | `True`, `False` |

Sources: [README.md:148-160](), [web_demo_mm.py:97-102]()

### Device Placement Strategies

The `device_map` parameter controls how model layers are distributed across available devices. The `"auto"` setting leverages the `accelerate` library to automatically partition the model [web_demo_mm.py:93]().

### Device Strategy Logic
```mermaid
graph LR
    subgraph DeviceMapAuto["device_map='auto'"]
        Accelerate["accelerate library"]
        AutoPartition["Automatic<br/>Layer Partitioning"]
        GPUMemCheck["GPU Memory<br/>Analysis"]
    end
    
    subgraph DeviceMapCPU["device_map='cpu'"]
        CPUOnly["All layers<br/>on CPU"]
    end
    
    subgraph DeviceMapCUDA["device_map='cuda'"]
        SingleGPU["All layers<br/>on single GPU"]
    end
    
    subgraph CustomMap["Custom device_map"]
        LayerDict["{'layer.0': 'cuda:0'<br/>'layer.1': 'cuda:1'<br/>...}"]
    end
    
    Accelerate --> AutoPartition
    AutoPartition --> GPUMemCheck
```

**Diagram: Device placement strategies for model loading**

**Device Map Options:**

- **`"auto"`**: Distributes layers across all available GPUs and falls back to CPU if needed [web_demo_mm.py:93]().
- **`"cpu"`**: Forces all computations on CPU (useful for debugging or CPU-only environments) [web_demo_mm.py:91]().
- **`"cuda"` or `"cuda:0"`**: Places entire model on a single GPU.
- **Custom dict**: Manual layer-to-device mapping for fine-grained control.

Sources: [web_demo_mm.py:90-102]()

### Flash Attention 2 Optimization

Flash Attention 2 provides significant speedup and memory savings, especially for long sequences and multi-image/video scenarios. It requires hardware compatibility (Ampere GPUs or newer) and specific dtype constraints [README.md:740-761]().

```python
import torch
from transformers import AutoModelForImageTextToText

model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    torch_dtype=torch.bfloat16,  # Required: bfloat16 or float16
    attn_implementation="flash_attention_2",
    device_map="auto"
)
```

**Requirements:**
- Hardware: NVIDIA GPUs with compute capability ≥ 8.0 (A100, H100, RTX 30xx/40xx series).
- Installation: `pip install -U flash-attn --no-build-isolation` [README.md:740-746]().
- Dtype: Must use `torch.bfloat16` or `torch.float16` (not `float32`).

**Benefits:**
- ~2-4x faster attention computation.
- Reduced memory footprint for long sequences.
- Enables processing of more images/video frames simultaneously.

Sources: [README.md:152-157](), [README.md:740-761](), [web_demo_mm.py:96-100]()

---

## Processor Configuration

The `AutoProcessor` combines tokenization and vision processing into a unified interface. It handles chat template application, image/video preprocessing, and input preparation [web_demo_mm.py:104]().

```python
from transformers import AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")

# Configure vision processing budgets
processor.image_processor.size = {
    "longest_edge": 1280 * 32 * 32,  # max_pixels for images
    "shortest_edge": 256 * 32 * 32   # min_pixels for images
}

processor.video_processor.size = {
    "longest_edge": 16384 * 32 * 32,  # max_pixels for videos
    "shortest_edge": 256 * 32 * 32    # min_pixels for videos
}
```

**Processor Components:**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `processor.tokenizer` | Text tokenization | `encode()`, `decode()`, `batch_decode()` |
| `processor.image_processor` | Image preprocessing | `preprocess()`, size configuration |
| `processor.video_processor` | Video frame extraction | `preprocess()`, fps/frame control |
| `processor.apply_chat_template()` | Message formatting | Converts conversation to model input format |

Sources: [README.md:160](), [README.md:339-410](), [web_demo_mm.py:104]()

---

## Inference Execution

### Basic Generation Pattern

The standard inference workflow involves message preparation, processor application, and generation.

### Generation Workflow
```mermaid
graph TB
    Messages["messages = [<br/>{role, content},<br/>...]"]
    
    subgraph ProcessingStage["Processing Stage"]
        ApplyTemplate["processor.apply_chat_template()"]
        Tokenize["tokenize=True<br/>add_generation_prompt=True"]
        ToDevice["inputs.to(model.device)"]
    end
    
    subgraph GenerationStage["Generation Stage"]
        Generate["model.generate(**inputs)"]
        GenParams["max_new_tokens<br/>temperature<br/>top_p, top_k"]
        TrimOutput["Trim prompt tokens<br/>from output"]
    end
    
    subgraph DecodingStage["Decoding Stage"]
        BatchDecode["processor.batch_decode()"]
        SkipSpecial["skip_special_tokens=True"]
        OutputText["Generated text"]
    end
    
    Messages --> ApplyTemplate
    ApplyTemplate --> Tokenize
    Tokenize --> ToDevice
    
    ToDevice --> Generate
    GenParams --> Generate
    Generate --> TrimOutput
    
    TrimOutput --> BatchDecode
    SkipSpecial --> BatchDecode
    BatchDecode --> OutputText
```

**Diagram: Standard inference execution flow from messages to generated text**

**Example Code:**

```python
messages = [
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "https://example.com/image.jpg"},
            {"type": "text", "text": "Describe this image."}
        ]
    }
]

# Process messages
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(model.device)

# Generate
generated_ids = model.generate(**inputs, max_new_tokens=128)

# Trim and decode
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed,
    skip_special_tokens=True,
    clean_up_tokenization_spaces=False
)
```

Sources: [README.md:175-193]()

### Streaming Generation

For interactive applications, streaming output provides better user experience by yielding tokens as they are generated using `TextIteratorStreamer` [web_demo_mm.py:13]().

```python
from threading import Thread
from transformers import TextIteratorStreamer

# Setup streamer
tokenizer = processor.tokenizer
streamer = TextIteratorStreamer(
    tokenizer,
    timeout=20.0,
    skip_prompt=True,
    skip_special_tokens=True
)

# Prepare generation in separate thread
inputs = inputs.to(model.device)
gen_kwargs = {
    'max_new_tokens': 1024,
    'streamer': streamer,
    **inputs
}
thread = Thread(target=model.generate, kwargs=gen_kwargs)
thread.start()

# Stream output
generated_text = ''
for new_text in streamer:
    generated_text += new_text
    print(new_text, end='', flush=True)
```

**Streaming Architecture:**

```mermaid
graph LR
    MainThread["Main Thread"]
    GenThread["Generation Thread"]
    Streamer["TextIteratorStreamer"]
    
    MainThread -->|"start()"| GenThread
    GenThread -->|"model.generate()"| Streamer
    Streamer -->|"yield tokens"| MainThread
    MainThread -->|"for new_text in streamer"| Display["Display/Process"]
```

**Diagram: Streaming generation using separate thread and TextIteratorStreamer**

Sources: [web_demo_mm.py:228-239](), [web_demo_mm.py:13]()

### Batch Inference

Batch inference processes multiple conversations simultaneously. Important: set `padding_side='left'` for generation tasks [README.md:289-333]().

Sources: [README.md:289-333]()

---

## vLLM Backend

vLLM provides optimized serving for high-throughput production deployments with advanced features like tensor parallelism and expert parallelism for MoE models [web_demo_mm.py:77-84]().

### vLLM Model Initialization

```python
import os
import torch
from vllm import LLM, SamplingParams
from transformers import AutoProcessor

os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'

# Initialize vLLM engine
llm = LLM(
    model="Qwen/Qwen3-VL-235B-A22B-Instruct-FP8",
    mm_encoder_tp_mode="data",
    enable_expert_parallel=True,  # For MoE models
    tensor_parallel_size=torch.cuda.device_count(),
    gpu_memory_utilization=0.90,
    seed=0
)
```

Sources: [web_demo_mm.py:71-84](), [README.md:877-886]()

### Preparing Inputs for vLLM

vLLM requires a specific input format. The `process_vision_info` function from `qwen_vl_utils` helps prepare vision data [web_demo_mm.py:181]().

### vLLM Data Flow
```mermaid
graph TB
    Messages["Input Messages"]
    
    subgraph PreprocessVision["Vision Preprocessing"]
        ProcessVision["process_vision_info()"]
        ImageInputs["image_inputs"]
        VideoInputs["video_inputs"]
        VideoKwargs["video_kwargs"]
    end
    
    subgraph PrepareText["Text Processing"]
        ApplyTemplate["apply_chat_template()"]
        TextPrompt["text prompt"]
    end
    
    subgraph ConstructInput["Input Construction"]
        MMData["multi_modal_data dict"]
        MMKwargs["mm_processor_kwargs"]
        FinalDict["vLLM input dict"]
    end
    
    Messages --> ProcessVision
    Messages --> ApplyTemplate
    
    ProcessVision --> ImageInputs
    ProcessVision --> VideoInputs
    ProcessVision --> VideoKwargs
    
    ApplyTemplate --> TextPrompt
    
    ImageInputs --> MMData
    VideoInputs --> MMData
    VideoKwargs --> MMKwargs
    TextPrompt --> FinalDict
    MMData --> FinalDict
    MMKwargs --> FinalDict
```

**Diagram: vLLM input preparation pipeline converting messages to vLLM format**

Sources: [web_demo_mm.py:178-198](), [README.md:997-1018]()

---

## Memory and Performance Optimization

### Memory Consumption

### Resource Utilization
```mermaid
graph TB
    subgraph MemoryComponents["Memory Requirements"]
        ModelWeights["Model Weights<br/>dtype dependent"]
        KVCache["KV Cache<br/>sequence length dependent"]
        Activations["Activations<br/>batch size dependent"]
        VisionBuffers["Vision Encoder Buffers<br/>image/video count"]
    end
    
    subgraph Optimizations["Memory Optimizations"]
        FP16BF16["FP16/BF16<br/>~50% reduction"]
        FP8["FP8 Quantization<br/>~62.5% reduction"]
        FlashAttn2["Flash Attention 2<br/>Reduced KV cache"]
        GradCheckpoint["Gradient Checkpointing<br/>Training only"]
    end
    
    ModelWeights --> FP16BF16
    ModelWeights --> FP8
    KVCache --> FlashAttn2
    Activations --> GradCheckpoint
```

**Diagram: Memory components and optimization strategies**

Sources: [README.md:196-207](), [README.md:740-762](), [web_demo_mm.py:53-56]()

---

## Error Handling and Troubleshooting

### Common Issues

**Out of Memory (OOM):**
- Reduce batch size or image resolution.
- Use lower precision (FP16/FP8).
- Enable Flash Attention 2.
- Increase `gpu_memory_utilization` in vLLM [web_demo_mm.py:53-56]().

**Flash Attention Import Error:**
- Ensure `flash-attn` is installed [requirements_web_demo.txt:12]().

**vLLM Multiprocessing Issues:**
- Set `VLLM_WORKER_MULTIPROC_METHOD` to `spawn` [web_demo_mm.py:71]().

Sources: [README.md:740-746](), [web_demo_mm.py:71](), [requirements_web_demo.txt:12]()

---

# Page: Message Formats and Multimodal Inputs

# Message Formats and Multimodal Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-finetune/demo/single_images.json](qwen-vl-finetune/demo/single_images.json)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This document describes the message format structure used by Qwen3-VL models and how to include multimodal inputs (text, images, videos) in conversations. This covers the data structures passed to the processor and the various supported input types and configuration parameters.

For information about the actual vision processing pipeline that handles these inputs, see [Vision Processing Pipeline](#4.1). For details on loading models and running inference with these messages, see [Model Loading and Inference](#4.3).

## Message Structure Overview

Qwen3-VL uses a conversation-based message format where each conversation is a list of message dictionaries. Each message has a `role` and `content` field following the chat completion API convention.

```python
messages = [
    {
        "role": "system",  # or "user", "assistant"
        "content": [
            {"type": "text", "text": "You are a helpful assistant."},
            # ... more content items
        ]
    },
    # ... more messages
]
```

**Message Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `role` | `str` | Role of the message sender: `"system"`, `"user"`, or `"assistant"` |
| `content` | `str` or `List[Dict]` | Message content - can be a simple string or a list of multimodal content items |

When `content` is a list, each item is a dictionary specifying a content type (text, image, or video) with its associated data.

Sources: [README.md:214-224](), [README.md:296-312](), [qwen-vl-finetune/demo/single_images.json:4-13]()

## Message Flow Architecture

```mermaid
graph TB
    subgraph UserSpace["User Input Space"]
        Messages["messages: List[Dict]<br/>role, content"]
        TextContent["text content items"]
        ImageContent["image content items"]
        VideoContent["video content items"]
    end
    
    subgraph ProcessorSpace["Processor Space"]
        ApplyChatTemplate["processor.apply_chat_template()"]
        ExtractVision["extract_vision_info()"]
        ProcessVision["process_vision_info()"]
    end
    
    subgraph VisionUtils["qwen-vl-utils"]
        FetchImage["fetch_image()"]
        FetchVideo["fetch_video()"]
        SmartResize["smart_resize()"]
    end
    
    subgraph OutputSpace["Model Input Space"]
        TextTokens["text: str<br/>(with vision placeholders)"]
        ImageTensors["images: List[PIL.Image]"]
        VideoTensors["videos: List[torch.Tensor]"]
        VideoKwargs["video_kwargs: Dict"]
    end
    
    Messages --> ApplyChatTemplate
    Messages --> ExtractVision
    
    TextContent --> ApplyChatTemplate
    ImageContent --> ExtractVision
    VideoContent --> ExtractVision
    
    ExtractVision --> ProcessVision
    
    ProcessVision --> FetchImage
    ProcessVision --> FetchVideo
    
    FetchImage --> SmartResize
    FetchVideo --> SmartResize
    
    ApplyChatTemplate --> TextTokens
    FetchImage --> ImageTensors
    FetchVideo --> VideoTensors
    ProcessVision --> VideoKwargs
    
    TextTokens --> ModelInput["processor(text, images, videos)"]
    ImageTensors --> ModelInput
    VideoTensors --> ModelInput
    VideoKwargs --> ModelInput
```

**Diagram: Message Processing Flow from User Space to Model Inputs**

Sources: [README.md:176-183](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:483-498](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534]()

## Multimodal Content Types

### Text Content

Text content items represent textual instructions or queries.

**Structure:**
```python
{"type": "text", "text": "Your text content here"}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `str` | Yes | Must be `"text"` |
| `text` | `str` | Yes | The actual text content |

**Example:**
```python
messages = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "Describe this image."}
        ]
    }
]
```

Sources: [README.md:214-224](), [README.md:450-475]()

### Image Content

Image content items represent visual inputs. The `image` field can reference images in multiple formats (see [Supported Input Formats](#supported-input-formats) below).

**Structure:**
```python
{
    "type": "image",
    "image": "path_or_url_or_base64",
    # Optional resolution control parameters:
    "min_pixels": 50176,
    "max_pixels": 50176,
    # OR specify exact dimensions:
    "resized_height": 280,
    "resized_width": 420
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `str` | Yes | Must be `"image"` |
| `image` or `image_url` | `str` or `PIL.Image.Image` | Yes | Image source (see [Image Input Formats](#image-input-formats)) |
| `min_pixels` | `int` | No | Minimum total pixels for image resizing |
| `max_pixels` | `int` | No | Maximum total pixels for image resizing |
| `resized_height` | `int` | No | Exact target height (rounded to factor) |
| `resized_width` | `int` | No | Exact target width (rounded to factor) |

**Example:**
```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://example.com/image.jpg",
                "min_pixels": 50176,
                "max_pixels": 50176
            },
            {"type": "text", "text": "What's in this image?"}
        ]
    }
]
```

Sources: [README.md:493-525](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-142]()

### Video Content

Video content items represent video inputs. Videos can be specified as file paths, URLs, or lists of frame images.

**Structure:**
```python
{
    "type": "video",
    "video": "path_or_url_or_frame_list",
    # Frame sampling control:
    "fps": 2.0,          # OR
    "nframes": 128,      # specify exact number of frames
    # Frame resolution control:
    "min_pixels": 4 * 32 * 32,
    "max_pixels": 256 * 32 * 32,
    "total_pixels": 20480 * 32 * 32,
    # Optional time range (for video files):
    "video_start": 0.0,  # start time in seconds
    "video_end": 10.0    # end time in seconds
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `str` | Yes | Must be `"video"` |
| `video` | `str` or `List[str]` | Yes | Video source (see [Video Input Formats](#video-input-formats)) |
| `fps` | `float` | No | Target frames per second for sampling (default: 2.0) |
| `nframes` | `int` | No | Exact number of frames to extract (mutually exclusive with `fps`) |
| `min_frames` | `int` | No | Minimum frames when using `fps` (default: 4) |
| `max_frames` | `int` | No | Maximum frames when using `fps` (default: 768) |
| `min_pixels` | `int` | No | Minimum pixels per frame |
| `max_pixels` | `int` | No | Maximum pixels per frame |
| `total_pixels` | `int` | No | Maximum total pixels across all frames |
| `video_start` | `float` | No | Start time in seconds (for video files only) |
| `video_end` | `float` | No | End time in seconds (for video files only) |
| `sample_fps` | `float` | No | For frame lists: FPS metadata for timestamp calculation |

**Example:**
```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "https://example.com/video.mp4",
                "fps": 1.0,
                "total_pixels": 20480 * 32 * 32
            },
            {"type": "text", "text": "Describe this video."}
        ]
    }
]
```

Sources: [README.md:573-606](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-481]()

## Supported Input Formats

```mermaid
graph TB
    subgraph ImageSources["Image Input Formats"]
        LocalPath["Local File Path<br/>file:///path/to/image.jpg"]
        HttpUrl["HTTP/HTTPS URL<br/>http://example.com/image.jpg"]
        Base64["Base64 Encoded<br/>data:image;base64,/9j/..."]
        PILImage["PIL.Image.Image object"]
    end
    
    subgraph VideoSources["Video Input Formats"]
        VideoLocalPath["Local Video File<br/>file:///path/to/video.mp4"]
        VideoHttpUrl["HTTP/HTTPS URL<br/>https://example.com/video.mp4"]
        FrameList["List of Image Frames<br/>List[str or PIL.Image]"]
    end
    
    subgraph ProcessingFunctions["qwen_vl_utils.vision_process"]
        FetchImageFunc["fetch_image(ele, image_patch_size)"]
        FetchVideoFunc["fetch_video(ele, image_patch_size)"]
    end
    
    subgraph VideoBackends["Video Decoding Backends"]
        Torchcodec["torchcodec.VideoDecoder<br/>(preferred)"]
        Decord["decord.VideoReader<br/>(legacy)"]
        Torchvision["torchvision.io.read_video<br/>(fallback)"]
    end
    
    LocalPath --> FetchImageFunc
    HttpUrl --> FetchImageFunc
    Base64 --> FetchImageFunc
    PILImage --> FetchImageFunc
    
    VideoLocalPath --> FetchVideoFunc
    VideoHttpUrl --> FetchVideoFunc
    FrameList --> FetchImageFunc
    
    FetchVideoFunc --> Torchcodec
    FetchVideoFunc --> Decord
    FetchVideoFunc --> Torchvision
    
    FrameList --> FrameProcessing["Parallel frame processing<br/>ThreadPoolExecutor"]
    FrameProcessing --> FetchImageFunc
```

**Diagram: Input Format Support and Processing Functions**

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-142](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:380-401](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-481]()

### Image Input Formats

The `image` or `image_url` field in image content items supports the following formats:

#### Local File Path
```python
{"type": "image", "image": "file:///path/to/image.jpg"}
```
The `file://` prefix is supported for local paths [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:108-109]().

#### HTTP/HTTPS URL
```python
{"type": "image", "image": "https://example.com/image.jpg"}
```
The image is downloaded using `requests` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:103-107]().

#### Base64 Encoded
```python
{"type": "image", "image": "data:image;base64,/9j/4AAQSkZJRgABAQAA..."}
```
Base64 data is decoded using `base64.b64decode` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:110-115]().

#### PIL Image Object
PIL Image objects can be passed directly as the `image` value [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:101-102]().

**Implementation Details:**
The `fetch_image` function handles format detection and converts all inputs to RGB, handling RGBA transparency by pasting onto a white background [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:84-90]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-142](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:84-90]()

### Video Input Formats

#### Local Video File
Handled by the `fetch_video` function using available backends [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-481]().

#### HTTP/HTTPS URL
Supported backends include `torchcodec` and `torchvision` (v0.19.0+) [README.md:667-684]().

#### List of Frame Images
Videos can be represented as a list of images. Each frame is processed via `fetch_image` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:410-422]().

Sources: [README.md:550-608](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-481]()

## Image and Video Processing Parameters

### Resolution Control Parameters

Qwen3-VL uses a spatial merge size of 2 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25]().

#### Method 1: Exact Dimensions
Specify `resized_height` and `resized_width` to set exact output dimensions, which will be rounded by the patch factor [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:123-128]().

#### Method 2: Pixel Budget Range
Specify `min_pixels` and `max_pixels` to constrain total pixel count while maintaining aspect ratio [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:131-139]().

**Default values for images:**
- `IMAGE_MIN_TOKEN_NUM`: 4 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:26]()
- `IMAGE_MAX_TOKEN_NUM`: 16384 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:27]()

**Default values for videos (per frame):**
- `VIDEO_MIN_TOKEN_NUM`: 128 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:28]()
- `VIDEO_MAX_TOKEN_NUM`: 768 [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:29]()

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-29](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-82]()

### Video Frame Sampling Parameters

#### Frame Count Control
- **Fixed FPS**: Uses `fps` (default 2.0), `min_frames` (default 4), and `max_frames` (default 768) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:31-34]().
- **Exact Count**: Uses `nframes`, which is rounded by `FRAME_FACTOR` (2) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:169]().

#### Total Token Budget Control
Use `total_pixels` to limit the overall sequence length across all frames [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:234-290]().

Sources: [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-182](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:31-35]()

## Chat Template Application

The `processor.apply_chat_template()` method converts messages into the model's expected input format.

### Usage with qwen-vl-utils

```python
from transformers import AutoProcessor
from qwen_vl_utils import process_vision_info

# Step 2: Process vision inputs with qwen-vl-utils
images, videos, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16, 
    return_video_kwargs=True,
    return_video_metadata=True
)
```

For Qwen3-VL, `image_patch_size` is typically 16, and `return_video_metadata` should be `True` to support text-timestamp alignment [README.md:176-183]().

Sources: [README.md:176-183](), [README.md:412-436](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534]()

## Advanced Features

### Multiple Visual Inputs and Vision IDs
Setting `add_vision_id=True` in `apply_chat_template` adds labels like "Picture 1:" or "Video 1:" to the prompt [README.md:690-738]().

### Batch Inference
Requires setting `processor.tokenizer.padding_side = 'left'` and using `padding=True` in `apply_chat_template` [README.md:289-334]().

### Content Type Detection
The `extract_vision_info` function detects vision content by checking for `"image"`, `"image_url"`, or `"video"` keys [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:483-498]().

Sources: [README.md:690-738](), [README.md:289-334](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:483-498]()

---

# Page: Context Length Extension

# Context Length Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



## Purpose and Scope

This page documents how to extend the context length of Qwen3-VL models beyond the default 256K tokens using the YaRN (Yet another RoPE extensioN) method. This technique enables processing of extremely long documents, extended videos, and large-scale multimodal inputs up to 1M tokens or more.

For information about the underlying Interleaved-MRoPE position encoding mechanism, see [Model Architecture](#4.2). For basic model loading and inference, see [Model Loading and Inference](#4.3). For production deployment considerations, see [vLLM Server Deployment](#6.3).

---

## Default Context Length

The Qwen3-VL models are natively configured to support context lengths up to **256K tokens** (262,144 tokens precisely). This default configuration is defined in the model's `config.json` file with `max_position_embeddings` set to 262144.

The native 256K context window already enables:
- Processing of book-length documents [README.md:32-33]()
- Hour-long video understanding with full recall [README.md:32-33]()
- Extended multi-turn conversations with visual inputs
- Complex document analysis tasks

However, for applications requiring even longer context, such as analyzing multiple hours of video or processing extensive document collections, context extension becomes necessary [README.md:765-767]().

Sources: [README.md:32-33](), [README.md:765-767]()

---

## YaRN Context Extension Method

### Overview

YaRN (Yet another RoPE extensioN) is a technique for extending the effective context length of transformer models that use Rotary Position Embeddings (RoPE). It enables handling of inputs exceeding the original training context length while maintaining model performance.

The key advantage of YaRN over naive RoPE scaling is that it adjusts the scaling factor dynamically across different frequency dimensions, preserving both local and long-range positional information.

### Interleaved-MRoPE Compatibility

Qwen3-VL uses **Interleaved-MRoPE** (Interleaved Multi-dimensional Rotary Position Embeddings) rather than standard RoPE [README.md:50-50](). This architecture encodes three-dimensional position information: temporal (time/sequence), height, and width dimensions for visual tokens.

**Critical Consideration**: Because Interleaved-MRoPE's position IDs grow more slowly than vanilla RoPE, you must use a **smaller scaling factor** than you would with traditional RoPE-based models [README.md:795-795]().

**Scaling Factor Guidelines**:
| Target Context | Original Context | Recommended Factor | ❌ Do Not Use |
|----------------|------------------|-------------------|---------------|
| 512K | 256K | 2.0 | 2.0 (would be correct for vanilla RoPE) |
| 1M | 256K | 2.0 - 3.0 | 4.0 (would be correct for vanilla RoPE) |
| 2M | 256K | 4.0 - 6.0 | 8.0 (would be correct for vanilla RoPE) |

Sources: [README.md:50-50](), [README.md:795-795]()

---

## Configuration Architecture

The following diagram illustrates how YaRN configuration flows through different deployment pathways:

**Diagram: Context Extension Configuration Flow**
```mermaid
graph TB
    subgraph Configuration["YaRN Configuration Sources"]
        ConfigJSON["config.json<br/>max_position_embeddings<br/>rope_scaling"]
        ManualConfig["Manual Configuration<br/>Programmatic Override"]
        CLIArgs["CLI Arguments<br/>--rope-scaling<br/>--max-model-len"]
    end
    
    subgraph Processing["Position Encoding Processing"]
        InterleavedMRoPE["Interleaved-MRoPE<br/>3D Position Encoding<br/>temporal, height, width"]
        YaRNScaling["YaRN Scaling Logic<br/>Dynamic Frequency Adjustment"]
        PositionIDs["Position ID Generation<br/>Slower Growth Rate"]
    end
    
    subgraph Deployment["Deployment Paths"]
        Transformers["transformers<br/>from_pretrained()"]
        vLLMServe["vLLM Server<br/>vllm serve"]
        SGLangServe["SGLang Server<br/>sglang.launch_server"]
    end
    
    subgraph Runtime["Runtime Behavior"]
        ExtendedContext["Extended Context Length<br/>Up to 1M+ tokens"]
        TokenProcessing["Token Processing<br/>With Extended Positions"]
    end
    
    ConfigJSON --> Transformers
    ConfigJSON --> vLLMServe
    ManualConfig --> Transformers
    CLIArgs --> vLLMServe
    
    Transformers --> InterleavedMRoPE
    vLLMServe --> InterleavedMRoPE
    SGLangServe --> InterleavedMRoPE
    
    InterleavedMRoPE --> YaRNScaling
    YaRNScaling --> PositionIDs
    PositionIDs --> ExtendedContext
    ExtendedContext --> TokenProcessing
```

Sources: [README.md:765-795]()

---

## Configuration for Transformers

### Method 1: Modifying config.json

To enable YaRN for transformers-based inference, modify the `config.json` file in your model directory [README.md:768-774]():

```json
{
    "max_position_embeddings": 1000000,
    "rope_scaling": {
        "rope_type": "yarn",
        "mrope_section": [24, 20, 20],
        "mrope_interleaved": true,
        "factor": 3.0,
        "original_max_position_embeddings": 262144
    }
}
```

**Configuration Parameters**:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `max_position_embeddings` | Target maximum context length | 1000000 |
| `rope_type` | Scaling method to use | "yarn" |
| `mrope_section` | Dimension sections for Interleaved-MRoPE: [temporal, height, width] | [24, 20, 20] |
| `mrope_interleaved` | Enable interleaved multi-dimensional RoPE | true |
| `factor` | YaRN scaling factor (use smaller values for Interleaved-MRoPE) | 3.0 |
| `original_max_position_embeddings` | Original training context length | 262144 |

### Method 2: Programmatic Configuration

You can also configure YaRN programmatically using `AutoConfig` [README.md:776-787]():

```python
from transformers import AutoModelForImageTextToText, AutoConfig

# Load and modify config
config = AutoConfig.from_pretrained("Qwen/Qwen3-VL-235B-A22B-Instruct")
config.max_position_embeddings = 1000000
config.rope_scaling = {
    "rope_type": "yarn",
    "mrope_section": [24, 20, 20],
    "mrope_interleaved": True,
    "factor": 3.0,
    "original_max_position_embeddings": 262144
}

# Load model with modified config
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    config=config,
    dtype="auto",
    device_map="auto"
)
```

Sources: [README.md:768-787]()

---

## Configuration for vLLM Serving

### Command-Line Configuration

When deploying with vLLM, you can specify YaRN parameters directly via command-line arguments [README.md:789-793]():

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct \
  --rope-scaling '{"rope_type":"yarn","factor":3.0,"original_max_position_embeddings":262144,"mrope_section":[24,20,20],"mrope_interleaved":true}' \
  --max-model-len 1000000
```

**Key Arguments**:
- `--rope-scaling`: JSON string containing YaRN configuration parameters
- `--max-model-len`: Target maximum context length (must match or be less than `max_position_embeddings`)

### vLLM Configuration Flow

**Diagram: vLLM RoPE Scaling Initialization**
```mermaid
graph LR
    subgraph CLI["Command Line"]
        RopeScalingArg["--rope-scaling<br/>JSON Configuration"]
        MaxModelLen["--max-model-len<br/>Context Limit"]
    end
    
    subgraph vLLMEngine["vLLM Engine"]
        ConfigParser["Configuration Parser"]
        RoPEModule["RoPE Module<br/>Position Encoding"]
        ModelRunner["Model Runner<br/>Inference Engine"]
    end
    
    subgraph Runtime["Runtime Processing"]
        PositionCalc["Position Calculation<br/>With YaRN Scaling"]
        AttentionComp["Attention Computation<br/>Extended Context"]
        TokenGen["Token Generation"]
    end
    
    RopeScalingArg --> ConfigParser
    MaxModelLen --> ConfigParser
    ConfigParser --> RoPEModule
    RoPEModule --> ModelRunner
    ModelRunner --> PositionCalc
    PositionCalc --> AttentionComp
    AttentionComp --> TokenGen
```

### Production Deployment Example

For high-throughput production serving with extended context [README.md:876-887]():

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --tensor-parallel-size 8 \
  --mm-encoder-tp-mode data \
  --enable-expert-parallel \
  --async-scheduling \
  --rope-scaling '{"rope_type":"yarn","factor":3.0,"original_max_position_embeddings":262144,"mrope_section":[24,20,20],"mrope_interleaved":true}' \
  --max-model-len 1000000 \
  --media-io-kwargs '{"video": {"num_frames": -1}}' \
  --host 0.0.0.0 \
  --port 22002
```

Sources: [README.md:789-793](), [README.md:876-887]()

---

## mrope_section Parameter

The `mrope_section` parameter `[24, 20, 20]` specifies how the position encoding dimensions are allocated across the three axes used by Interleaved-MRoPE [README.md:776-780]():

**Diagram: Interleaved-MRoPE Dimension Allocation**
```mermaid
graph TB
    subgraph PositionEncoding["Position Encoding Dimensions - Total: 64"]
        Temporal["Temporal Dimension<br/>mrope_section[0] = 24<br/>For sequence/video frames"]
        Height["Height Dimension<br/>mrope_section[1] = 20<br/>For vertical position"]
        Width["Width Dimension<br/>mrope_section[2] = 20<br/>For horizontal position"]
    end
    
    subgraph Application["Applied To"]
        VideoToken["Video Tokens<br/>T × H × W positions"]
        ImageToken["Image Tokens<br/>H × W positions<br/>(T dimension unused)"]
        TextToken["Text Tokens<br/>T dimension only"]
    end
    
    Temporal --> VideoToken
    Height --> VideoToken
    Width --> VideoToken
    
    Height --> ImageToken
    Width --> ImageToken
    
    Temporal --> TextToken
```

**Dimension Allocation**:
- **[24]** - Temporal: Used for sequential ordering (text tokens, video frames)
- **[20]** - Height: Used for vertical spatial position in images/video frames
- **[20]** - Width: Used for horizontal spatial position in images/video frames

Total dimensions: 24 + 20 + 20 = 64 (matching the model's position encoding head dimension).

The `mrope_interleaved: true` setting indicates that these dimensions are interleaved rather than concatenated, which improves the model's ability to capture relationships between temporal and spatial dimensions [README.md:50-50]().

Sources: [README.md:50-50](), [README.md:776-780]()

---

## Supported Frameworks

The following table summarizes YaRN support across different deployment frameworks:

| Framework | YaRN Support | Configuration Method | Notes |
|-----------|--------------|---------------------|-------|
| Transformers | ✅ Full | config.json or programmatic | Direct support in model loading [README.md:768-787]() |
| vLLM | ✅ Full | --rope-scaling CLI argument | Recommended for production serving [README.md:789-793]() |
| SGLang | ⚠️ Limited | config.json required | Load model with pre-configured config.json |
| DashScope API | ✅ Automatic | N/A - managed service | Context length determined by service tier [README.md:11-11]() |

Sources: [README.md:11-11](), [README.md:768-793]()

---

## Performance Considerations

### Memory Requirements

Extended context lengths significantly increase memory requirements for the KV cache [README.md:740-745]():

| Context Length | Approximate VRAM Increase | Recommended Setup |
|----------------|---------------------------|-------------------|
| 256K (native) | Baseline | Single GPU (80GB) for smaller models |
| 512K | +1.5-2x | Multi-GPU with tensor parallelism |
| 1M | +3-4x | Distributed setup with 4-8 GPUs |
| 2M+ | +6-8x | Large distributed cluster |

### Inference Speed

Longer context lengths increase computational complexity quadratically for attention operations.

**Mitigation Strategies**:
1. Use Flash Attention 2 for memory-efficient attention computation [README.md:740-745]()
2. Enable tensor parallelism for large models [README.md:876-887]()
3. Use quantized models (FP8) to reduce memory footprint [README.md:65-65]()

**Diagram: Context Extension Scaling Impact**
```mermaid
graph LR
    subgraph ContextLength["Context Length"]
        K256["256K<br/>Native"]
        K512["512K<br/>2x factor"]
        M1["1M<br/>3x factor"]
    end
    
    subgraph ComputeCost["Compute Cost"]
        C1["1x<br/>Baseline"]
        C4["~4x<br/>Higher"]
        C16["~16x<br/>Higher"]
    end
    
    subgraph Optimizations["Optimizations"]
        FlashAttn["Flash Attention 2<br/>Memory Efficient"]
        TensorPar["Tensor Parallelism<br/>Multi-GPU"]
        FP8["FP8 Quantization<br/>Reduced Memory"]
    end
    
    K256 --> C1
    K512 --> C4
    M1 --> C16
    
    C4 --> FlashAttn
    C16 --> TensorPar
    C16 --> FP8
```

Sources: [README.md:65-65](), [README.md:740-745](), [README.md:876-887]()

---

## Troubleshooting

### Common Issues

**Issue 1: Out of Memory (OOM) Errors**
- **Symptom**: CUDA OOM during model loading or inference.
- **Solution**: Reduce batch size, use tensor parallelism, or employ FP8 quantized models [README.md:65-65]().

**Issue 2: Quality Degradation at Extended Lengths**
- **Symptom**: Model produces less coherent responses beyond certain length.
- **Solution**: Reduce scaling factor (e.g., from 3.0 to 2.5), or use smaller target context.

**Issue 3: Incorrect Scaling Factor**
- **Symptom**: Model fails to attend to distant tokens or produces repetitive output.
- **Solution**: Verify you're using appropriate factor for Interleaved-MRoPE (smaller than vanilla RoPE) [README.md:795-795]().

Sources: [README.md:65-65](), [README.md:795-795]()

---

# Page: Applications and Examples

# Applications and Examples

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



## Purpose and Scope

This section demonstrates Qwen3-VL's multimodal capabilities through practical, executable examples organized as Jupyter notebooks in the `cookbooks/` directory. Each cookbook showcases specific use cases including OCR, document parsing, spatial understanding, mobile agent interactions, and video processing. These examples serve both as capability documentation and as reusable templates for application integration.

For model architecture and loading mechanisms, see [Core Components](#4). For production deployment options, see [Deployment](#6). For adapting models to custom tasks, see [Fine-tuning](#7).

## Cookbook Architecture

The repository provides domain-specific notebooks in `cookbooks/` that share common infrastructure for inference and visualization. Each notebook implements both API-based and local inference paths with specialized visualization utilities.

**Diagram: Cookbook Components and Functions**

```mermaid
graph TB
    subgraph Notebooks["Cookbook Notebooks"]
        OCR["ocr.ipynb<br/>Full-page OCR"]
        DOC["document_parsing.ipynb<br/>HTML/Markdown/JSON"]
        SPATIAL["spatial_understanding.ipynb<br/>Point/BBox detection"]
        AGENT["mobile_agent.ipynb<br/>GUI automation"]
        COMP["computer_use.ipynb<br/>Desktop Agent"]
    end
    
    subgraph InferenceFunctions["Inference Functions"]
        API["inference_with_api()<br/>OpenAI client<br/>DashScope endpoint"]
        LOCAL["inference()<br/>apply_chat_template()<br/>model.generate()"]
    end
    
    subgraph VizFunctions["Visualization Functions"]
        BBOX_TEXT["plot_text_bounding_boxes()<br/>ocr.ipynb:106-155"]
        BBOX_HTML["draw_bbox_html()<br/>document_parsing.ipynb:216-273"]
        BBOX_MD["draw_bbox_markdown()<br/>document_parsing.ipynb:276-307"]
        POINTS["plot_points()<br/>spatial_understanding.ipynb:119-146"]
        DRAW_PT["draw_point()<br/>mobile_agent.ipynb:112-132"]
    end
    
    subgraph Backends["Backend Services"]
        DASHSCOPE["dashscope-intl.aliyuncs.com<br/>qwen3-vl-235b-a22b-instruct"]
        HF["Qwen2_5_VLForConditionalGeneration<br/>AutoProcessor"]
    end
    
    OCR --> API
    OCR --> LOCAL
    DOC --> API
    SPATIAL --> API
    AGENT --> API
    COMP --> API
    
    API --> DASHSCOPE
    LOCAL --> HF
    
    OCR --> BBOX_TEXT
    DOC --> BBOX_HTML
    DOC --> BBOX_MD
    SPATIAL --> POINTS
    AGENT --> DRAW_PT
    COMP --> DRAW_PT
```

**Sources:** [cookbooks/ocr.ipynb:168-240](), [cookbooks/document_parsing.ipynb:29-173](), [cookbooks/spatial_understanding.ipynb:159-218](), [cookbooks/mobile_agent.ipynb:44-60](), [cookbooks/computer_use.ipynb:125-195]()

## Common Inference Patterns

All cookbooks implement two inference paths with consistent interfaces:

### API-Based Inference

The `inference_with_api()` function uses the `OpenAI` client with the DashScope backend:

**Implementation:** [cookbooks/ocr.ipynb:203-240](), [cookbooks/spatial_understanding.ipynb:176-218](), [cookbooks/computer_use.ipynb:125-195]()

Key parameters:
- `api_key`: Retrieved from `DASHSCOPE_API_KEY` environment variable [cookbooks/computer_use.ipynb:96-97]().
- `base_url`: `"https://dashscope-intl.aliyuncs.com/compatible-mode/v1"` [cookbooks/computer_use.ipynb:146-146]().
- `model`: `"qwen3-vl-235b-a22b-instruct"` (default).
- Images encoded as base64 in `data:image/{format};base64,{base64_image}` format [cookbooks/computer_use.ipynb:188-188]().

### Local Inference

The `inference()` function uses `AutoModelForVision2Seq` (or specific variant) with `AutoProcessor`:

**Implementation:** [cookbooks/ocr.ipynb:168-193](), [cookbooks/video_understanding.ipynb:170-205]()

**Diagram: Local Inference Pipeline**

```mermaid
graph LR
    INPUT["Image/Video + Prompt"] --> MESSAGES["messages list<br/>user role"]
    MESSAGES --> TEMPLATE["processor.apply_chat_template()<br/>tokenize=False"]
    TEMPLATE --> PROCESS["processor()<br/>text + vision inputs<br/>return_tensors='pt'"]
    PROCESS --> GPU["inputs.to('cuda')"]
    GPU --> GENERATE["model.generate()<br/>max_new_tokens"]
    GENERATE --> DECODE["processor.batch_decode()<br/>skip_special_tokens=True"]
    DECODE --> OUTPUT["Generated text"]
```

**Model loading:** [cookbooks/video_understanding.ipynb:53-67]()

```python
from transformers import AutoProcessor, AutoModelForVision2Seq
processor = AutoProcessor.from_pretrained(model_path)
model = AutoModelForVision2Seq.from_pretrained(
    model_path, 
    torch_dtype="auto", 
    device_map="auto"
)
```

**Sources:** [cookbooks/ocr.ipynb:168-193](), [cookbooks/ocr.ipynb:203-240](), [cookbooks/video_understanding.ipynb:53-67](), [cookbooks/spatial_understanding.ipynb:176-218]()

## OCR and Document Processing

### Text Recognition Capabilities

**Notebook:** [cookbooks/ocr.ipynb:10-13]()

Basic OCR extracts text with multilingual support. The model can provide structured text extraction with bounding box coordinates in normalized 0-999 format [cookbooks/ocr.ipynb:133-136]().

**Visualization:** [cookbooks/ocr.ipynb:106-155]()

The `plot_text_bounding_boxes()` function parses JSON responses and renders them using `ImageDraw`. It handles coordinate conversion by dividing by 999 [cookbooks/ocr.ipynb:133-136]().

**Sources:** [cookbooks/ocr.ipynb:10-155]()

### Document Parsing Output Formats

The model generates structured document representations in multiple formats, including standard HTML, JSON, Markdown, and LaTeX [cookbooks/document_parsing.ipynb:8-15]().

| Format | Description | Use Case |
|--------|-------------|----------|
| **Qwenvl HTML** | Adds positional info for each component via `data-bbox` | Precise document reconstruction |
| **Qwenvl Markdown** | Tables in LaTeX with coordinates; images as placeholders | Detailed parsing and flexibility |

**Sources:** [cookbooks/document_parsing.ipynb:8-15]()

## Spatial Understanding and 2D Grounding

### Coordinate System

All spatial outputs use a **normalized 0-999 coordinate system**:

- Bounding boxes: `[x1, y1, x2, y2]` format.
- Points: `[x, y]` format.
- Conversion: `pixel_coord = (normalized_coord / 999) * image_dimension` [cookbooks/mobile_agent.ipynb:134-135]().

**Sources:** [cookbooks/spatial_understanding.ipynb:91-146](), [cookbooks/mobile_agent.ipynb:134-135]()

### Point Localization

**Parsing utilities:** [cookbooks/spatial_understanding.ipynb:91-117]()

`decode_json_points()` extracts coordinates from JSON responses, handling markdown code fences and `point_2d` arrays.

**Visualization:** [cookbooks/spatial_understanding.ipynb:119-146]()

`plot_points()` renders point annotations with markers and labels.

**Sources:** [cookbooks/spatial_understanding.ipynb:91-146]()

## Mobile Agent and Function Calling

### Agent Interaction Flow

The model generates structured responses for GUI automation, typically including a `Thought`, an `Action`, and a `<tool_call>` [cookbooks/mobile_agent.ipynb:58-85]().

**Function Call Example:**
```json
{
  "name": "mobile_use", 
  "arguments": {"action": "click", "coordinate": [447, 81]}
}
```

**Visualization:** [cookbooks/mobile_agent.ipynb:112-132]()

The `draw_point()` function creates an RGBA overlay to visualize agent actions on screenshots.

**Sources:** [cookbooks/mobile_agent.ipynb:1-135]()

## Video Understanding

### Video Processing Pipeline

**Notebook:** [cookbooks/video_understanding.ipynb:8-10]()

The model supports video analysis through frame sampling and temporal reasoning. The `get_video_frames` utility [cookbooks/video_understanding.ipynb:105-134]() uses `decord.VideoReader` to extract frames at specific indices.

**Inference Parameters:** [cookbooks/video_understanding.ipynb:170-182]()
- `max_frames`: Limit on processed frames (default 2048).
- `sample_fps`: Sampling rate for temporal context.
- `total_pixels`: Resolution control for video resizing.

**Sources:** [cookbooks/video_understanding.ipynb:8-205]()

## System Interaction and Computer Use

### Desktop Automation

**Notebook:** [cookbooks/computer_use.ipynb:8-10]()

Qwen3-VL can act as a desktop agent by interpreting screenshots of a user's desktop. It uses the `ComputerUse` class from `utils.agent_function_call` [cookbooks/computer_use.ipynb:119-119]() to define available system tools.

**Function Integration:** [cookbooks/computer_use.ipynb:162-169]()
It uses `NousFnCallPrompt` from `qwen_agent` to preprocess function-calling messages, allowing the model to interact with the OS through standardized tool calls.

**Sources:** [cookbooks/computer_use.ipynb:8-195]()

---

**Child Pages:**
- [OCR and Document Processing](#5.1)
- [Spatial Understanding and 2D Grounding](#5.2)
- [Mobile Agent and Function Calling](#5.3)
- [Video Understanding](#5.4)
- [Universal Recognition](#5.5)
- [System Interaction and Computer Use](#5.6)

---

# Page: OCR and Document Processing

# OCR and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/ocr/ocr_example2.jpg](cookbooks/assets/ocr/ocr_example2.jpg)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/assets/ocr/ocr_example6.jpg](cookbooks/assets/ocr/ocr_example6.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/german_document_ocr.ipynb](cookbooks/german_document_ocr.ipynb)
- [cookbooks/long_document_understanding.ipynb](cookbooks/long_document_understanding.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)

</details>



This section covers optical character recognition (OCR) and document parsing capabilities in Qwen3-VL, including text extraction, spatial understanding, and structured document conversion. These features enable processing images containing text and documents to extract content with precise positional information, even under challenging conditions such as blur, tilt, or rare characters.

## Core OCR Functionality

Qwen3-VL provides OCR capabilities through vision-language processing, supporting multiple languages (including German, Japanese, and Chinese) and output formats. The system extracts text from images with precise spatial coordinates in a normalized coordinate system.

### Model Loading and Inference

The OCR system uses `Qwen2_5_VLForConditionalGeneration` (or `Qwen3VLForConditionalGeneration` for newer variants) and `AutoProcessor` for text extraction.

**Model Loading (Local Inference)**

```mermaid
graph TB
    subgraph "Model Initialization"
        Checkpoint["checkpoint = 'Qwen/Qwen2.5-VL-7B-Instruct'"]
        LoadModel["Qwen2_5_VLForConditionalGeneration.from_pretrained"]
        LoadProcessor["AutoProcessor.from_pretrained"]
    end
    
    subgraph "Model Configuration"
        TorchDtype["torch_dtype=torch.bfloat16"]
        AttnImpl["attn_implementation='flash_attention_2'"]
        DeviceMap["device_map='auto'"]
    end
    
    subgraph "Inference Function"
        InferenceFunc["inference(image_path, prompt)"]
        ApplyChatTemplate["processor.apply_chat_template"]
        ProcessInputs["processor(text, images)"]
        ModelGenerate["model.generate"]
        BatchDecode["processor.batch_decode"]
    end
    
    Checkpoint --> LoadModel
    Checkpoint --> LoadProcessor
    TorchDtype --> LoadModel
    AttnImpl --> LoadModel
    DeviceMap --> LoadModel
    
    LoadProcessor --> InferenceFunc
    LoadModel --> InferenceFunc
    InferenceFunc --> ApplyChatTemplate
    ApplyChatTemplate --> ProcessInputs
    ProcessInputs --> ModelGenerate
    ModelGenerate --> BatchDecode
```

**API-Based Inference**

```mermaid
graph LR
    subgraph "API Configuration"
        APIKey["os.getenv('DASHSCOPE_API_KEY')"]
        BaseURL["base_url='dashscope-intl.aliyuncs.com'"]
        ModelID["model_id='qwen3-vl-235b-a22b-instruct'"]
    end
    
    subgraph "Input Processing"
        EncodeImage["encode_image(image_path)"]
        Base64["base64.b64encode"]
        MessageFormat["image_url: data:image/jpeg;base64,..."]
    end
    
    subgraph "API Call"
        OpenAIClient["OpenAI(api_key, base_url)"]
        ChatCompletions["client.chat.completions.create"]
        Response["completion.choices[0].message.content"]
    end
    
    APIKey --> OpenAIClient
    BaseURL --> OpenAIClient
    ModelID --> ChatCompletions
    
    EncodeImage --> Base64
    Base64 --> MessageFormat
    MessageFormat --> ChatCompletions
    OpenAIClient --> ChatCompletions
    ChatCompletions --> Response
```

The `inference` function in [cookbooks/ocr.ipynb:168-192]() handles local inference with `model.generate()`, while `inference_with_api` in [cookbooks/ocr.ipynb:204-240]() uses OpenAI-compatible endpoints with DashScope.

**Sources:** [cookbooks/ocr.ipynb:168-192](), [cookbooks/ocr.ipynb:204-240](), [cookbooks/german_document_ocr.ipynb:82-92]()

### Text Extraction with Spatial Information

OCR functionality returns text with bounding box coordinates in a normalized 0-999 coordinate system. The `plot_text_bounding_boxes` function visualizes these results by converting them back to absolute pixel values based on the original image dimensions.

- `abs_x1 = int(bounding_box["bbox_2d"][0]/999 * width)` [cookbooks/ocr.ipynb:134]()
- `abs_y1 = int(bounding_box["bbox_2d"][1]/999 * height)` [cookbooks/ocr.ipynb:133]()

**Sources:** [cookbooks/ocr.ipynb:106-155](), [cookbooks/ocr.ipynb:133-142]()

## Document Parsing Capabilities

Qwen3-VL can convert visual document content into various structured formats including HTML, JSON, Markdown, and LaTeX. It introduces specialized "Qwenvl" formats for high-fidelity reconstruction.

### Specialized Formats

1.  **Qwenvl HTML**: Includes positional metadata for each component via `data-bbox` attributes, allowing for precise document reconstruction [cookbooks/document_parsing.ipynb:12]().
2.  **Qwenvl Markdown**: Converts images to Markdown where tables are represented in LaTeX with preceding coordinates, and images are replaced by coordinate-based placeholders [cookbooks/document_parsing.ipynb:13]().

### Long Document Understanding
The model supports processing full PDF documents by converting pages into a grid of images for comprehensive analysis [cookbooks/long_document_understanding.ipynb:188-203]().

**Document Grid Processing Flow**
```mermaid
graph TD
    subgraph "PDF Preparation"
        PDF["PDF File"]
        Convert["pdf2image.convert_from_path"]
        Resize["img.resize (max_side=1500)"]
    end

    subgraph "Grid Construction"
        Grid["create_image_grid"]
        CalcRows["math.ceil(pages / columns)"]
        Paste["grid_image.paste(image, position)"]
    end

    subgraph "Model Input"
        Base64["image_to_base64"]
        Process["processor(text, images)"]
        Generate["model.generate"]
    end

    PDF --> Convert
    Convert --> Resize
    Resize --> Grid
    Grid --> CalcRows
    CalcRows --> Paste
    Paste --> Base64
    Base64 --> Process
    Process --> Generate
```

**Sources:** [cookbooks/document_parsing.ipynb:8-15](), [cookbooks/long_document_understanding.ipynb:132-185](), [cookbooks/long_document_understanding.ipynb:188-203]()

## Handling Challenging Conditions

Qwen3-VL is designed to handle complex OCR scenarios, including:
*   **Multilingual Support**: Handling specific characters like German Umlauts (ä, ö, ü) and Eszett (ß) [cookbooks/german_document_ocr.ipynb:11]().
*   **Localized Formats**: Correctly parsing German date formats (DD.MM.YYYY) and currency (1.234,56 €) [cookbooks/german_document_ocr.ipynb:12-13]().
*   **Document Structure**: Extracting data from specific types like invoices (*Rechnungen*), forms, and IDs [cookbooks/german_document_ocr.ipynb:14]().

### Structured Extraction Pattern
For document types like invoices, the model is prompted to return structured JSON following a specific schema, including `rechnungsnummer`, `rechnungsdatum`, and bank details like `IBAN/BIC` [cookbooks/german_document_ocr.ipynb:181-214]().

**Sources:** [cookbooks/german_document_ocr.ipynb:9-21](), [cookbooks/german_document_ocr.ipynb:198-214]()

## Implementation Reference

### Visualization Functions

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `draw_bbox_html` | Visualizes HTML positional data | Parses `data-bbox` attributes from HTML [cookbooks/document_parsing.ipynb:216-273]() |
| `draw_bbox_markdown` | Visualizes Markdown placeholders | Uses regex `r'<!-- (Image\|Table) \(\s*(\d+)...'` [cookbooks/document_parsing.ipynb:276-307]() |
| `plot_points` | Visualizes 2D point coordinates | Renders `point_2d` from JSON output [cookbooks/spatial_understanding.ipynb:119-146]() |

### Coordinate Standards

| Format | Range | Usage |
| :--- | :--- | :--- |
| **OCR/Spatial** | 0-999 | Standard `bbox_2d` and `point_2d` [cookbooks/ocr.ipynb:133-136]() |
| **Document Parsing** | 0-1000 | `data-bbox` and Markdown comments [cookbooks/document_parsing.ipynb:259-263]() |

**Sources:** [cookbooks/document_parsing.ipynb:216-307](), [cookbooks/spatial_understanding.ipynb:119-146](), [cookbooks/ocr.ipynb:133-136]()

---

# Page: Spatial Understanding and 2D Grounding

# Spatial Understanding and 2D Grounding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/2d_grounding.ipynb](cookbooks/2d_grounding.ipynb)
- [cookbooks/assets/agent_function_call/mobile_zh_example.png](cookbooks/assets/agent_function_call/mobile_zh_example.png)
- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/assets/spatial_understanding/autonomous_driving.jpg](cookbooks/assets/spatial_understanding/autonomous_driving.jpg)
- [cookbooks/assets/spatial_understanding/cam_infos.json](cookbooks/assets/spatial_understanding/cam_infos.json)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)

</details>



## Purpose and Scope

This page documents Qwen3-VL's capabilities for spatial understanding and 2D grounding—the ability to reason about object positions, spatial relationships, and extract precise coordinates for visual elements. These features enable the model to not just recognize objects, but understand where they are located, how they relate spatially to other objects, and provide actionable coordinate information for interaction.

For OCR with coordinate extraction, see [OCR and Document Processing](#5.1). For using coordinates in mobile GUI automation, see [Mobile Agent and Function Calling](#5.3).

## Coordinate System and Formats

### Normalized Coordinate Space

Qwen3-VL outputs coordinates in a **normalized 0-1000 scale** rather than absolute pixel values. This provides resolution-independent representations that work across different image sizes. 

**Note on Coordinate Scaling:** While Qwen3-VL defaults to a 0-1000 relative coordinate system [cookbooks/2d_grounding.ipynb:12-16](), some implementation utilities in the cookbooks use `999` as the denominator for rescaling [cookbooks/mobile_agent.ipynb:48-50]().

```python
# Normalized coordinates (0-1000 scale)
normalized_x = 500  # Middle of image horizontally
normalized_y = 250  # Upper quarter vertically
```

To convert to actual pixel coordinates:

```python
# From mobile_agent.ipynb
def rescale_coordinates(point, width, height):
    point = [round(point[0]/999*width), round(point[1]/999*height)]
    return point
```

**Sources:** [cookbooks/mobile_agent.ipynb:48-50](), [cookbooks/2d_grounding.ipynb:12-16]()

### Coordinate Formats

#### Point Format (2D)
```json
[
  {
    "point_2d": [500, 300],
    "label": "object_name"
  }
]
```

Points represent specific locations, typically for clickable elements or object centers.

**Sources:** [cookbooks/spatial_understanding.ipynb:91-116]()

#### Bounding Box Format (2D)
```json
[
  {
    "bbox_2d": [x1, y1, x2, y2],
    "text_content": "recognized text"
  }
]
```

Bounding boxes define rectangular regions containing objects or text, specified by top-left (x1, y1) and bottom-right (x2, y2) corners.

**Sources:** [cookbooks/ocr.ipynb:106-155]()

#### HTML Data Attributes
```html
<div data-bbox="100 200 400 600">Content</div>
```

The Qwenvl HTML format embeds coordinate information directly in HTML attributes for document parsing.

**Sources:** [cookbooks/document_parsing.ipynb:10-15](), [cookbooks/document_parsing.ipynb:216-273]()

## Spatial Understanding Architecture

```mermaid
graph TB
    Input["Image Input"]
    Model["Qwen3-VL Model<br/>(Vision + Language)"]
    
    subgraph "Spatial Processing"
        VisionEnc["Vision Encoder<br/>Processes spatial features"]
        SpatialReason["Spatial Reasoning<br/>Understands relationships"]
        CoordGen["Coordinate Generator<br/>Outputs normalized coords"]
    end
    
    subgraph "Output Formats"
        Points["Point Coordinates<br/>{point_2d: [x,y]}"]
        BBoxes["Bounding Boxes<br/>[x1,y1,x2,y2]"]
        Relations["Spatial Relations<br/>(above, below, near)"]
    end
    
    subgraph "Applications"
        Clicking["Mobile Use Clicking<br/>mobile_use action"]
        OCR["OCR with Coords<br/>text + bbox"]
        Reasoning["Spatial QA<br/>Which is closest?"]
    end
    
    Input --> Model
    Model --> VisionEnc
    VisionEnc --> SpatialReason
    SpatialReason --> CoordGen
    
    CoordGen --> Points
    CoordGen --> BBoxes
    SpatialReason --> Relations
    
    Points --> Clicking
    BBoxes --> OCR
    Relations --> Reasoning
    Points --> Reasoning
```

**Sources:** [cookbooks/spatial_understanding.ipynb:8-10](), [cookbooks/mobile_agent.ipynb:1-10](), [cookbooks/2d_grounding.ipynb:8-16]()

## Spatial Reasoning Capabilities

### Understanding Spatial Relationships

The model can answer questions about relative positions of objects:

```python
prompt = """Which object, in relation to your current position, 
holds the farthest placement in the image?
Answer options:
A.chair
B.plant
C.window
D.tv stand.
"""
```

The model understands depth, distance, and relative positioning without explicit coordinate extraction.

**Sources:** [cookbooks/spatial_understanding.ipynb:232-251]()

### Common Spatial Queries

| Query Type | Example | Model Capability |
|------------|---------|------------------|
| **Distance** | "What is closest to X?" | Computes relative distances |
| **Direction** | "What is above/below Y?" | Understands vertical/horizontal relations |
| **Occlusion** | "What is behind Z?" | Reasons about depth ordering |
| **Viewpoint** | "From this angle, which is visible?" | Perspective understanding |

**Sources:** [cookbooks/spatial_understanding.ipynb:8-10]()

## 2D Grounding and Point Detection

### Point Detection Pipeline

```mermaid
graph LR
    Query["User Query<br/>'Where can I click X?'"]
    Model["Qwen3-VL"]
    JSON["JSON Response<br/>point_2d + label"]
    Parse["decode_json_points"]
    Coords["Normalized Coords<br/>(0-1000)"]
    Rescale["rescale_coordinates"]
    Pixels["Pixel Coords<br/>(actual x,y)"]
    
    Query --> Model
    Model --> JSON
    JSON --> Parse
    Parse --> Coords
    Coords --> Rescale
    Rescale --> Pixels
```

**Sources:** [cookbooks/spatial_understanding.ipynb:91-116](), [cookbooks/mobile_agent.ipynb:48-50]()

### Parsing Point Coordinates

```python
# From spatial_understanding.ipynb
def decode_json_points(text: str):
    """Parse coordinate points from text format"""
    # Clean markdown
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    
    # Parse JSON
    data = json.loads(text)
    points = []
    labels = []
    
    for item in data:
        if "point_2d" in item:
            x, y = item["point_2d"]
            points.append([x, y])
            label = item.get("label", f"point_{len(points)}")
            labels.append(label)
    
    return points, labels
```

This function extracts `point_2d` coordinates and associated labels from model responses.

**Sources:** [cookbooks/spatial_understanding.ipynb:91-116]()

### Mobile Use Integration

For GUI automation, points are generated and converted to click actions:

```python
# From mobile_agent.ipynb
{
  "name": "mobile_use",
  "arguments": {
    "action": "click",
    "coordinate": [447, 81] 
  }
}
```

The `mobile_use` tool in the agent framework executes actions based on these coordinates.

**Sources:** [cookbooks/mobile_agent.ipynb:1-50]()

## Bounding Box Extraction

### Bounding Box Detection

```mermaid
graph TB
    Image["Image with Objects/Text"]
    Prompt["Prompt: 'Detect all objects<br/>with bounding boxes'"]
    Model["Qwen3-VL"]
    Response["JSON Array<br/>[{bbox_2d, label}]"]
    
    subgraph "Processing"
        ParseBBox["Parse bbox_2d<br/>[x1,y1,x2,y2]"]
        Normalize["Coordinates are<br/>normalized 0-1000"]
        ConvertPixels["Convert to pixels<br/>for visualization"]
    end
    
    Visual["Draw Rectangles<br/>on Image"]
    
    Image --> Model
    Prompt --> Model
    Model --> Response
    Response --> ParseBBox
    ParseBBox --> Normalize
    Normalize --> ConvertPixels
    ConvertPixels --> Visual
```

**Sources:** [cookbooks/ocr.ipynb:106-155](), [cookbooks/document_parsing.ipynb:216-273](), [cookbooks/2d_grounding.ipynb:124-206]()

### OCR Bounding Boxes

```python
# From ocr.ipynb
def plot_text_bounding_boxes(image_path, bounding_boxes):
    """
    Plots bounding boxes on an image with text labels.
    Coordinates in normalized [x1 y1 x2 y2] format.
    """
    img = Image.open(image_path)
    width, height = img.size
    draw = ImageDraw.Draw(img)
    
    # Parse bounding boxes
    for bounding_box in bounding_boxes:
        # Convert normalized coordinates to absolute
        abs_y1 = int(bounding_box["bbox_2d"][1]/999 * height)
        abs_x1 = int(bounding_box["bbox_2d"][0]/999 * width)
        abs_y2 = int(bounding_box["bbox_2d"][3]/999 * height)
        abs_x2 = int(bounding_box["bbox_2d"][2]/999 * width)
        
        # ... drawing logic
```

**Sources:** [cookbooks/ocr.ipynb:106-155]()

### Document Parsing Bounding Boxes

For document parsing, coordinates are often embedded in HTML attributes:

```python
# From document_parsing.ipynb
def draw_bbox_html(image_path, full_predict):
    """
    Visualizes Qwenvl HTML data-bbox coordinates (0-1000 scale)
    """
    soup = BeautifulSoup(full_predict, 'html.parser')
    elements_with_bbox = soup.find_all(attrs={'data-bbox': True})
    
    for element in elements_with_bbox:
        bbox_str = element['data-bbox']
        # ... logic to parse "x1 y1 x2 y2" string and rescale
```

**Sources:** [cookbooks/document_parsing.ipynb:216-273]()

## Visualization Tools

### Point Visualization

```python
# From spatial_understanding.ipynb
def plot_points(im, text):
    """Plot detected points on image"""
    points, descriptions = decode_json_points(text)
    
    for i, point in enumerate(points):
        color = colors[i % len(colors)]
        abs_x1 = int(point[0])/1000 * width
        abs_y1 = int(point[1])/1000 * height
        radius = 2
        
        # Draw circle at point
        draw.ellipse([
            (abs_x1 - radius, abs_y1 - radius), 
            (abs_x1 + radius, abs_y1 + radius)
        ], fill=color)
```

**Sources:** [cookbooks/spatial_understanding.ipynb:119-146]()

### Semi-Transparent Markers

The `draw_point` utility from `mobile_agent.ipynb` uses alpha compositing for better visibility:

```python
def draw_point(image: Image.Image, point: list, color=None):
    """Draw a semi-transparent point marker"""
    overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    # ... logic for drawing radius and composite
    combined = Image.alpha_composite(image, overlay)
    return combined.convert('RGB')
```

**Sources:** [cookbooks/mobile_agent.ipynb:13-35]()

## Usage Workflow

```mermaid
graph TD
    Start["Load Image"]
    Prompt["Construct Prompt<br/>(spatial query or grounding request)"]
    
    subgraph "Model Inference"
        API["inference_with_api<br/>OR local model"]
        Response["Model Response<br/>(JSON with coords)"]
    end
    
    subgraph "Post-Processing"
        Parse["Parse Coordinates<br/>decode_json_points / parse_json"]
        Rescale["Rescale to Pixels<br/>rescale_coordinates"]
        Validate["Validate Ordering<br/>(x1 < x2, y1 < y2)"]
    end
    
    subgraph "Application"
        Visualize["Visualize<br/>plot_points / plot_bounding_boxes"]
        Action["Execute Action<br/>mobile_use tool call"]
    end
    
    Start --> Prompt
    Prompt --> API
    API --> Response
    Response --> Parse
    Parse --> Rescale
    Rescale --> Validate
    
    Validate --> Visualize
    Validate --> Action
```

**Sources:** [cookbooks/spatial_understanding.ipynb:159-218](), [cookbooks/mobile_agent.ipynb:1-50](), [cookbooks/2d_grounding.ipynb:124-206]()

## Example Prompts

### Point Detection
```python
prompt = "Identify all clickable elements in this interface and provide their coordinates in JSON format with point_2d and label fields."
```

### Spatial Relationship
```python
prompt = """Which object, in relation to your current position, 
holds the farthest placement in the image?
Answer options: A.chair B.plant C.window D.tv stand."""
```

### Multi-Target Grounding
Qwen3-VL features improved multi-target grounding, allowing detection of multiple specific targets in a single pass.

**Sources:** [cookbooks/spatial_understanding.ipynb:232-251](), [cookbooks/2d_grounding.ipynb:12-16]()

## Coordinate Accuracy and Scale

| Coordinate System | Range | Precision | Use Case |
|-------------------|-------|-----------|----------|
| **Normalized** | 0-1000 | ~1/1000 of image dimension | Model output |
| **999-scale** | 0-999 | Legacy compatibility | mobile_agent utilities |
| **Pixel** | 0-width/height | 1 pixel | Final application |

**Sources:** [cookbooks/mobile_agent.ipynb:48-50](), [cookbooks/2d_grounding.ipynb:12-16]()

## Key Functions and Utilities

| Function | Purpose | File |
|----------|---------|------|
| `decode_json_points` | Parse point_2d JSON responses | [cookbooks/spatial_understanding.ipynb:91-116]() |
| `plot_points` | Visualize detected points | [cookbooks/spatial_understanding.ipynb:119-146]() |
| `rescale_coordinates` | Convert normalized to pixels | [cookbooks/mobile_agent.ipynb:48-50]() |
| `draw_point` | Draw semi-transparent markers | [cookbooks/mobile_agent.ipynb:13-35]() |
| `plot_text_bounding_boxes` | Visualize OCR bounding boxes | [cookbooks/ocr.ipynb:106-155]() |
| `plot_bounding_boxes` | Visualize general object detection | [cookbooks/2d_grounding.ipynb:124-206]() |
| `draw_bbox_html` | Parse and draw HTML bbox attributes | [cookbooks/document_parsing.ipynb:216-273]() |

**Sources:** [cookbooks/spatial_understanding.ipynb](), [cookbooks/mobile_agent.ipynb](), [cookbooks/ocr.ipynb](), [cookbooks/document_parsing.ipynb](), [cookbooks/2d_grounding.ipynb]()

---

# Page: Mobile Agent and Function Calling

# Mobile Agent and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/ocr/ocr_example5.jpg](cookbooks/assets/ocr/ocr_example5.jpg)
- [cookbooks/document_parsing.ipynb](cookbooks/document_parsing.ipynb)
- [cookbooks/mobile_agent.ipynb](cookbooks/mobile_agent.ipynb)
- [cookbooks/ocr.ipynb](cookbooks/ocr.ipynb)
- [cookbooks/spatial_understanding.ipynb](cookbooks/spatial_understanding.ipynb)
- [cookbooks/utils/agent_function_call.py](cookbooks/utils/agent_function_call.py)

</details>



This document covers Qwen3-VL's capabilities as a visual agent for GUI automation and function calling. The model can analyze screenshots of mobile device interfaces, reason about user intent, and generate structured tool calls with precise coordinates to interact with UI elements. For general spatial understanding without tool calling, see [Spatial Understanding and 2D Grounding](#5.2). For broader system-level automation, see [System Interaction and Computer Use](#5.6).

## Overview

Qwen3-VL can function as a visual agent by combining vision understanding with structured function calling. When presented with a screenshot and a natural language query, the model:

1. Analyzes the visual content and UI elements.
2. Reasons about the appropriate action to take.
3. Generates a tool call with precise coordinates in a standardized format.
4. Optionally provides natural language explanations of its reasoning.

The primary use case demonstrated is the `mobile_use` tool for interacting with mobile device interfaces through actions like clicking, swiping, and typing.

**Key Capabilities:**
- Visual understanding of mobile UI elements (buttons, text fields, icons).
- Spatial reasoning to locate target elements.
- Coordinate extraction in normalized 0-999 format.
- Structured tool call generation.
- Multi-step action planning.

Sources: [cookbooks/mobile_agent.ipynb:1-10]()

## Mobile Use Tool

The `mobile_use` tool enables programmatic interaction with mobile device interfaces. The tool is defined as a class `MobileUse` inheriting from `BaseTool` [cookbooks/utils/agent_function_call.py:7-7]().

### Tool Call Format

The model generates tool calls in XML-tagged JSON format:

```
<tool_call>
{"name": "mobile_use", "arguments": {"action": "click", "coordinate": [x, y]}}
</tool_call>
```

**Supported Actions:**
The `MobileUse` tool supports the following actions defined in its parameters [cookbooks/utils/agent_function_call.py:22-45]():
- `key`: Perform a key event (e.g., "volume_up", "power").
- `click`: Tap at specified coordinates `(x, y)`.
- `long_press`: Press at coordinates for a specified duration.
- `swipe`: Swipe from `(x, y)` to `(x2, y2)`.
- `type`: Input text into an activated box.
- `system_button`: Press "Back", "Home", "Menu", or "Enter".
- `open`: Open a specific app.
- `wait`: Pause for specified seconds.
- `terminate`: End the task with a status of "success" or "failure".

**Coordinate System:**
- All coordinates use normalized values from 0-999 for both x and y axes [cookbooks/mobile_agent.ipynb:47-48]().
- Independent of actual device resolution.
- Must be rescaled to physical pixel dimensions before execution using `rescale_coordinates` [cookbooks/mobile_agent.ipynb:47-49]().

### Response Format

A complete agent response includes:

1. **Thought**: Natural language reasoning about the action.
2. **Action**: Description of what will be performed.
3. **Tool Call**: Structured function call with parameters.

Example from the notebook:

```
Thought: To search for Musk in X, I need to click on the search bar at the top of the screen.
Action: "I tapped on the search bar to begin searching for Musk."
<tool_call>
{"name": "mobile_use", "arguments": {"action": "click", "coordinate": [447, 81]}}
</tool_call>
```

Sources: [cookbooks/mobile_agent.ipynb:75-95](), [cookbooks/utils/agent_function_call.py:18-82]()

## Agent Workflow

```mermaid
graph TB
    Screenshot["Screenshot Image"]
    Query["User Query"]
    Model["Qwen3-VL Model"]
    Reasoning["Thought Process"]
    ToolCall["Tool Call Generation"]
    Rescale["rescale_coordinates()"]
    Execute["MobileUse.call()"]
    Feedback["Visual Feedback"]
    
    Screenshot --> Model
    Query --> Model
    Model --> Reasoning
    Reasoning --> ToolCall
    ToolCall --> Rescale
    Rescale --> Execute
    Execute --> Feedback
    Feedback -.-> Screenshot
    
    Note1["Normalized 0-999 coordinates"]
    Note2["Actual pixel coordinates"]
    
    ToolCall -.-> Note1
    Rescale -.-> Note2
```

**Workflow Diagram: Mobile Agent Processing Pipeline**

The agent operates in a cycle:

1. **Input**: Screenshot and natural language query.
2. **Vision Processing**: Model analyzes UI elements and layout.
3. **Reasoning**: Determines appropriate action and target element.
4. **Tool Call Generation**: Produces structured function call with coordinates.
5. **Coordinate Rescaling**: Converts normalized coordinates to device pixels via `rescale_coordinates` [cookbooks/mobile_agent.ipynb:47-49]().
6. **Execution**: The `MobileUse.call()` method dispatches the action (e.g., `_click`, `_swipe`) [cookbooks/utils/agent_function_call.py:89-117]().
7. **Feedback**: Captures new screenshot for next iteration (if multi-step).

Sources: [cookbooks/mobile_agent.ipynb:1-95](), [cookbooks/utils/agent_function_call.py:89-117]()

## Coordinate System and Rescaling

### Normalized Coordinates

The model outputs coordinates in a normalized 0-999 range, making predictions resolution-independent. This allows the same model to work across different device sizes without retraining.

**Coordinate Space:**
- x-axis: 0 (left edge) to 999 (right edge).
- y-axis: 0 (top edge) to 999 (bottom edge).
- Origin: Top-left corner.

### Rescaling Implementation

Before executing actions on a device, coordinates must be rescaled to actual pixel dimensions:

```python
def rescale_coordinates(point, width, height):
    point = [round(point[0]/999*width), round(point[1]/999*height)]
    return point
```

**Rescaling Formula:**
- `actual_x = (normalized_x / 999) * screen_width`
- `actual_y = (normalized_y / 999) * screen_height`

Sources: [cookbooks/mobile_agent.ipynb:47-49]()

### Coordinate Visualization

```mermaid
graph LR
    subgraph "Normalized Space 0-999"
        N1["(0, 0)"]
        N2["(999, 0)"]
        N3["(0, 999)"]
        N4["(999, 999)"]
        NP["(447, 81)"]
    end
    
    subgraph "Actual Device 1440x3040"
        A1["(0, 0)"]
        A2["(1440, 0)"]
        A3["(0, 3040)"]
        A4["(1440, 3040)"]
        AP["(644, 247)"]
    end
    
    NP --> |"rescale_coordinates"| AP
    
    Note["Formula: x_actual = (x_norm / 999) * width<br/>y_actual = (y_norm / 999) * height"]
```

**Coordinate Rescaling System**

Sources: [cookbooks/mobile_agent.ipynb:47-49]()

## Inference and Integration

### API-Based Inference

The primary integration pattern uses the DashScope API for inference [cookbooks/mobile_agent.ipynb:9-11](). The API client is configured with the OpenAI-compatible endpoint [cookbooks/spatial_understanding.ipynb:188-191]().

**Message Format:**
```python
messages = [
    {"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"image": image_path}
    ]}
]
```
The model then generates the `Thought`, `Action`, and `<tool_call>` block.

Sources: [cookbooks/mobile_agent.ipynb:9-11](), [cookbooks/spatial_understanding.ipynb:185-205]()

### Local Model Inference

For local deployment, models are loaded using `AutoModelForImageTextToText` or `Qwen2_5_VLForConditionalGeneration` [cookbooks/ocr.ipynb:278-283]().

```python
from transformers import Qwen2_5_VLForConditionalGeneration, AutoProcessor
checkpoint = "Qwen/Qwen2.5-VL-7B-Instruct"
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    checkpoint, 
    torch_dtype=torch.bfloat16, 
    attn_implementation="flash_attention_2",
    device_map="auto"
)
processor = AutoProcessor.from_pretrained(checkpoint)
```

Sources: [cookbooks/ocr.ipynb:278-283]()

## Integration Architecture

```mermaid
graph TB
    subgraph "Client Application"
        App["Mobile Agent Controller"]
        Screenshot["Screenshot Capture"]
        ActionExec["MobileUse.call()"]
        Viz["draw_point()"]
    end
    
    subgraph "Inference Backend"
        API["DashScope API / Local Inference"]
        Model["Qwen3-VL Model"]
    end
    
    subgraph "Device/Emulator"
        UI["Mobile UI"]
        ADB["ADB / Automation Logic"]
    end
    
    Screenshot --> |"Image Input"| App
    App --> |"Prompt + Image"| API
    API --> Model
    Model --> |"JSON Tool Call"| API
    API --> |"Response"| App
    App --> |"rescale_coordinates()"| ActionExec
    ActionExec --> |"Action Dispatch"| ADB
    ADB --> |"Input Events"| UI
    App --> |"Visualize"| Viz
```

**Mobile Agent System Architecture**

**Components:**

| Component | Purpose | Key Entity |
|-----------|---------|---------------|
| `Mobile Agent Controller` | Orchestrates workflow | `cookbooks/mobile_agent.ipynb` |
| `Tool Definition` | Defines valid actions | `MobileUse` class [cookbooks/utils/agent_function_call.py:7]() |
| `Coordinate Logic` | Handles normalization | `rescale_coordinates` [cookbooks/mobile_agent.ipynb:47]() |
| `Visualization` | Debugs spatial output | `draw_point` [cookbooks/mobile_agent.ipynb:13]() |
| `Action Execution` | Dispatches to hardware | `MobileUse.call` [cookbooks/utils/agent_function_call.py:89]() |

Sources: [cookbooks/mobile_agent.ipynb:9-95](), [cookbooks/utils/agent_function_call.py:7-145]()

## Visualization and Debugging

### Point Visualization

The `draw_point()` function renders predicted coordinates on the original image using a semi-transparent overlay [cookbooks/mobile_agent.ipynb:13-37]().

```python
def draw_point(image: Image.Image, point: list, color=None):
    overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    radius = min(image.size) * 0.05
    x, y = point
    
    overlay_draw.ellipse(
        [(x - radius, y - radius), (x + radius, y + radius)],
        fill=color
    )
    
    image = image.convert('RGBA')
    combined = Image.alpha_composite(image, overlay)
    return combined.convert('RGB')
```

Sources: [cookbooks/mobile_agent.ipynb:13-37]()

### Tool Call Parsing

```mermaid
graph TB
    Response["Model Output"]
    Extract["Regex/Tag Extraction"]
    Parse["JSON.loads()"]
    Validate["MobileUse._verify_json_format_args()"]
    Dispatch["MobileUse.call()"]
    
    Response --> Extract
    Extract --> |"<tool_call>...</tool_call>"| Parse
    Parse --> Validate
    Validate --> Dispatch
    
    subgraph "Action Logic"
        Click["_click()"]
        Swipe["_swipe()"]
        Type["_type()"]
    end
    
    Dispatch --> Click
    Dispatch --> Swipe
    Dispatch --> Type
```

**Tool Call Parsing Pipeline**

The `MobileUse` class includes a `_verify_json_format_args` method to ensure the model's output matches the expected JSON schema before dispatching to specific action handlers like `_click` or `_swipe` [cookbooks/utils/agent_function_call.py:89-91]().

Sources: [cookbooks/utils/agent_function_call.py:89-117]()

## Example Use Cases

### Mobile App Navigation

**Query**: "Search for Musk in X"

**Response Analysis:**
The model identifies the search bar, calculates its center at `[447, 81]`, and generates a `click` action [cookbooks/mobile_agent.ipynb:75-95]().

### Computer Use
Similar to `MobileUse`, the repository defines a `ComputerUse` tool for desktop GUI interaction [cookbooks/utils/agent_function_call.py:146-158](). It includes actions like `mouse_move`, `left_click`, and `key` to simulate keyboard and mouse input on a desktop environment.

Sources: [cookbooks/mobile_agent.ipynb:75-95](), [cookbooks/utils/agent_function_call.py:146-170]()

---

# Page: Video Understanding

# Video Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cookbooks/video_understanding.ipynb](cookbooks/video_understanding.ipynb)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This section demonstrates Qwen3-VL's video analysis capabilities, including temporal event localization, text-timestamp alignment, hour-long video processing, and frame-level indexing. The model natively supports up to 256K context length (expandable to 1M), enabling comprehensive understanding of extended video content with second-level temporal precision [README.md:32-34]().

For video preprocessing utilities, see [Vision Processing Pipeline](#4.1). For model loading and inference setup, see [Model Loading and Inference](#4.3).

Sources: [README.md:32-34](), [README.md:54-55]()

## Video Input Methods

Qwen3-VL supports multiple video input formats for flexible integration into different workflows. The `process_vision_info` function in `qwen-vl-utils` handles the resolution of these inputs [cookbooks/video_understanding.ipynb:170-221]().

**Video Input Format Options**

| Input Type | Description | Use Case | Example |
|------------|-------------|----------|---------|
| Video URL | HTTP/HTTPS URL to video file | Remote video analysis | `https://example.com/video.mp4` |
| Local Path | File system path to video | Local video processing | `file:///path/to/video.mp4` |
| Frame List | Pre-extracted frame sequence | Fine-grained control | `[frame1.jpg, frame2.jpg, ...]` |
| Video Tensor | Processed video data | Advanced preprocessing | `torch.Tensor` with video data |

### Basic Video Inference Example

The following example demonstrates using `AutoModelForVision2Seq` to perform inference on a video URL [cookbooks/video_understanding.ipynb:53-68]().

```python
from transformers import AutoProcessor, AutoModelForVision2Seq
from qwen_vl_utils import process_vision_info

model_path = "Qwen/Qwen3-VL-7B-Instruct"
processor = AutoProcessor.from_pretrained(model_path)
model = AutoModelForVision2Seq.from_pretrained(model_path, torch_dtype="auto", device_map="auto")

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-VL/space_woaudio.mp4",
            },
            {"type": "text", "text": "Describe this video."},
        ],
    }
]

# Preparation for inference
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
image_inputs, video_inputs, video_kwargs = process_vision_info(messages, return_video_kwargs=True)
inputs = processor(
    text=[text],
    images=image_inputs,
    videos=video_inputs,
    padding=True,
    return_tensors="pt",
    **video_kwargs,
)
inputs = inputs.to(model.device)

# Generation
generated_ids = model.generate(**inputs, max_new_tokens=128)
```

Sources: [cookbooks/video_understanding.ipynb:53-68](), [cookbooks/video_understanding.ipynb:170-221]()

## Frame Sampling and Resolution Control

Video processing uses intelligent frame sampling to balance temporal coverage with computational efficiency. The `qwen-vl-utils` package provides controls for frame extraction and resolution management [cookbooks/video_understanding.ipynb:170-178]().

### Frame Sampling Parameters

| Parameter | Function | Default | Effect |
|-----------|----------|---------|--------|
| `fps` | Frames per second sampling rate | 2.0 | Controls temporal resolution |
| `num_frames` | Fixed number of frames | None | Overrides fps when set |
| `min_pixels` | Minimum pixels per frame | 4 × 32 × 32 | Lower resolution bound |
| `max_pixels` | Maximum pixels per frame | 256 × 32 × 32 | Upper resolution bound |
| `total_pixels` | Total pixels across all frames | 20480 × 32 × 32 | Overall token budget |

**Controlling Frame Sampling with Official Processor**

The `AutoProcessor` allows configuring a video budget via its `video_processor` attribute.

```python
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-7B-Instruct")

# Configure video processor budget
processor.video_processor.size = {
    "longest_edge": 16384*32*32,  # Max tokens per video
    "shortest_edge": 256*32*32     # Min tokens per video
}
```

**Advanced Control with qwen-vl-utils**

You can pass specific parameters directly in the message dictionary, which `process_vision_info` will extract as `video_kwargs` [cookbooks/video_understanding.ipynb:170-221]().

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video",
                "video": "path/to/video.mp4",
                "fps": 1.0,
                "total_pixels": 20480 * 32 * 32,
            },
            {"type": "text", "text": "Summarize the video."},
        ],
    }
]
```

Sources: [cookbooks/video_understanding.ipynb:170-185](), [docker/Dockerfile-qwen3vl-cu128:7]()

## Text-Timestamp Alignment

Qwen3-VL features precise **Text-Timestamp Alignment**, moving beyond T-RoPE to grounded event localization [README.md:54-55](). This allows the model to identify specific time ranges for actions within a video.

### Video Data Flow for Timestamps

The following diagram maps the flow from raw video files to timestamp-aware model inputs.

**Video Metadata Pipeline**

```mermaid
graph TD
    subgraph "qwen_vl_utils (Code Space)"
        PV["process_vision_info()"]
        FV["fetch_video()"]
    end

    subgraph "Transformers (Code Space)"
        AP["AutoProcessor"]
        AM["AutoModelForVision2Seq"]
    end

    RawVideo["Video File / URL"] --> FV
    FV -->|"Extracts Frames & Timestamps"| PV
    PV -->|"Returns video_metadata"| AP
    AP -->|"Encodes into Inputs"| AM
    AM -->|"Generates with [start, end]"| Result["Timestamped Response"]

    style PV stroke-dasharray: 5 5
    style FV stroke-dasharray: 5 5
```

### Using Video Metadata for Timestamp Alignment

The `video_metadata` parameter in the `processor` call enables timestamp-aware processing [cookbooks/video_understanding.ipynb:207-221]().

```python
# Extract video and metadata using qwen-vl-utils
images, videos, video_kwargs = process_vision_info(
    messages, 
    return_video_kwargs=True, 
    return_video_metadata=True
)

if videos is not None:
    # Unpack frame lists and metadata objects
    videos, video_metadatas = zip(*videos)
    videos, video_metadatas = list(videos), list(video_metadatas)
else:
    video_metadatas = None

# Pass metadata to processor
inputs = processor(
    text=text, 
    images=images, 
    videos=videos, 
    video_metadata=video_metadatas, 
    return_tensors="pt", 
    **video_kwargs
)
```

Sources: [README.md:54-55](), [cookbooks/video_understanding.ipynb:207-221]()

## Hour-Long Video Processing

Qwen3-VL's **Interleaved-MRoPE** (Multimodal Rotary Position Embedding) provides full-frequency allocation over time, width, and height, enhancing long-horizon video reasoning [README.md:50-51]().

### Context Length Configuration

To process hour-long videos, the context window must be extended. Qwen3-VL supports up to 1M tokens via YaRN scaling [README.md:32-33]().

**YaRN Configuration for Extended Video Context**

```json
{
    "rope_scaling": {
        "rope_type": "yarn",
        "mrope_section": [24, 20, 20],
        "mrope_interleaved": true,
        "factor": 3.0,
        "original_max_position_embeddings": 262144
    }
}
```

**Temporal Indexing Logic**

The model utilizes second-level indexing to maintain accuracy across long durations [README.md:32-33]().

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **Interleaved-MRoPE** | Robust positional embeddings [README.md:50]() | Long-horizon reasoning |
| **DeepStack** | Multi-level ViT feature fusion [README.md:52]() | Fine-grained detail capture |
| **Context Extension** | Native 256K, Expandable to 1M [README.md:32]() | Hour-long video recall |

Sources: [README.md:32-33](), [README.md:50-53]()

---

# Page: Universal Recognition

# Universal Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/omni_recognition/sample-anime-result.jpg](cookbooks/assets/omni_recognition/sample-anime-result.jpg)
- [cookbooks/assets/omni_recognition/sample-anime.jpeg](cookbooks/assets/omni_recognition/sample-anime.jpeg)
- [cookbooks/assets/omni_recognition/sample-bird.jpg](cookbooks/assets/omni_recognition/sample-bird.jpg)
- [cookbooks/assets/omni_recognition/sample-celebrity.jpeg](cookbooks/assets/omni_recognition/sample-celebrity.jpeg)
- [cookbooks/omni_recognition.ipynb](cookbooks/omni_recognition.ipynb)

</details>



## Overview

Universal Recognition refers to Qwen3-VL's capability to identify and describe a broad spectrum of visual entities across diverse domains. By improving the quality and diversity of pre-training data, the model can recognize a much wider range of objects—from celebrities, anime characters, products, and landmarks, to animals and plants—covering both everyday life and professional "recognize anything" needs [cookbooks/omni_recognition.ipynb:8-12]().

For spatial reasoning about recognized objects, see [Spatial Understanding and 2D Grounding](#5.2). For text recognition within images, see [OCR and Document Processing](#5.1). For interactive recognition with coordinate-based actions, see [Mobile Agent and Function Calling](#5.3).

## Recognition Categories

Qwen3-VL supports recognition across the following major categories:

| Category | Examples | Use Cases |
|----------|----------|-----------|
| **People** | Celebrities, public figures, historical personalities | Media analysis, content moderation, archival research |
| **Anime/Characters** | Anime characters, manga figures, cartoon characters | Entertainment, fan communities, content classification |
| **Products** | Consumer goods, electronics, clothing, food items | E-commerce, inventory management, shopping assistance |
| **Landmarks** | Buildings, monuments, tourist attractions | Travel applications, geographic information systems |
| **Flora** | Plants, flowers, trees | Botanical identification, agriculture, education |
| **Fauna** | Animals, birds, insects | Wildlife research, veterinary applications, education |

Sources: [cookbooks/omni_recognition.ipynb:8-12](), [cookbooks/omni_recognition.ipynb:168-170]()

## Recognition Architecture

The following diagram bridges the Natural Language recognition request to the underlying code entities responsible for processing visual information and generating structured descriptions.

**Natural Language to Code Entity Space: Recognition Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Who is this celebrity?'<br/>'Identify the bird'"]
        VisualInput["Image/Video Input"]
    end

    subgraph "Code Entity Space (qwen-vl-utils)"
        Processor["process_vision_info"]
        Resize["smart_resize"]
    end

    subgraph "Code Entity Space (Transformers/API)"
        ModelResp["model.generate() / dash_call()"]
        CoordDec["decode_json_points"]
        Plotter["plot_points / plot_text_bounding_boxes"]
    end

    UserQuery --> Processor
    VisualInput --> Resize
    Resize --> Processor
    Processor --> ModelResp
    ModelResp --> CoordDec
    CoordDec --> Plotter
```

Sources: [cookbooks/omni_recognition.ipynb:70-91](), [cookbooks/spatial_understanding.ipynb:91-116](), [cookbooks/ocr.ipynb:106-154]()

## Inference Patterns

### API-Based Recognition (DashScope)

The `omni_recognition.ipynb` cookbook demonstrates recognition using the DashScope API, which supports specialized models like `qwen3-vl-235b-a22b-instruct` [cookbooks/omni_recognition.ipynb:109-109]().

**API Call Implementation**
The function `dash_call` handles the HTTP POST request to the Aliyun compatible-mode endpoint [cookbooks/omni_recognition.ipynb:64-77]().

```python
def dash_call(**kwargs):
    payload = copy.deepcopy(kwargs)
    # ... retry logic ...
    ret = requests.post(CALL_URL, json=payload, headers=HEADERS, timeout=180)
    ret_json = ret.json()
    gen_content = ret_json.get("output", {}).get("choices", [{}])[0].get("message", {}).get("content", "")
    return gen_content
```

**OpenAI Client Integration**
For a standardized interface, the `inference_with_openai_api` function uses the `OpenAI` client to send base64 encoded images [cookbooks/omni_recognition.ipynb:123-159]().

```python
def inference_with_openai_api(img_url, prompt, min_pixels=64 * 32 * 32, max_pixels=9800* 32 * 32):
    # ... base64 encoding ...
    client = OpenAI(api_key=DASHSCOPE_API_KEY, base_url=CALL_URL)
    messages = [{
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}},
            {"type": "text", "text": prompt},
        ],
    }]
    completion = client.chat.completions.create(model="qwen3-vl-instruct", messages=messages)
    return completion.choices[0].message.content
```

Sources: [cookbooks/omni_recognition.ipynb:61-160]()

## Coordinate Systems and Grounding

Recognition is often coupled with grounding (identifying *where* an object is). Qwen3-VL uses a normalized coordinate system [0, 1000].

**Recognition to Spatial Grounding Diagram**

```mermaid
graph LR
    subgraph "Recognition Output"
        TextLabel["'Bald Eagle'"]
        NormCoord["[x: 450, y: 320]"]
    end

    subgraph "Code Entities"
        DecodeFunc["decode_json_points()"]
        RescaleFunc["rescale_coordinates()"]
    end

    subgraph "Physical Image Space"
        PixelCoord["(x_px, y_px)"]
    end

    TextLabel --> DecodeFunc
    NormCoord --> DecodeFunc
    DecodeFunc --> RescaleFunc
    RescaleFunc --> PixelCoord
```

**Utility Functions:**
*   `decode_json_points(text)`: Parses the model's text output to extract coordinate lists [cookbooks/spatial_understanding.ipynb:91-116]().
*   `rescale_coordinates(point, width, height)`: Maps the [0, 1000] range back to the actual pixel dimensions of the image [cookbooks/mobile_agent.ipynb:54-56]().

Sources: [cookbooks/spatial_understanding.ipynb:88-146](), [cookbooks/mobile_agent.ipynb:50-61]()

## Recognition Examples

### Celebrity Recognition
The model identifies public figures and provides context about their identity [cookbooks/assets/omni_recognition/sample-celebrity.jpeg]().

### Anime Recognition
Qwen3-VL is trained on diverse creative media, allowing it to identify specific anime characters and art styles [cookbooks/assets/omni_recognition/sample-anime.jpeg]().

### Flora and Fauna
The model acts as a "recognize anything" tool for biological identification, such as bird species [cookbooks/assets/omni_recognition/sample-bird.jpg]().

## Performance Considerations

### Resolution and Pixels
Recognition of small or distant objects (e.g., a specific bird in a tree) requires sufficient pixel density. The `inference_with_openai_api` function allows setting `min_pixels` and `max_pixels` to ensure the `smart_resize` algorithm preserves enough detail for the Vision Encoder [cookbooks/omni_recognition.ipynb:148-149]().

*   **Default Min Pixels**: $64 \times 32 \times 32$ (approx 65k pixels) [cookbooks/omni_recognition.ipynb:123-123]().
*   **Default Max Pixels**: $9800 \times 32 \times 32$ (approx 10M pixels) [cookbooks/omni_recognition.ipynb:123-123]().

### Model Variants
Recognition performance scales with model size. The cookbook examples utilize the `qwen3-vl-235b-a22b-instruct` model for high-fidelity identification across millions of entities [cookbooks/omni_recognition.ipynb:109-109]().

Sources: [cookbooks/omni_recognition.ipynb:123-160](), [cookbooks/omni_recognition.ipynb:8-12]()

---

# Page: System Interaction and Computer Use

# System Interaction and Computer Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/assets/agent_function_call/mobile_en_example.png](cookbooks/assets/agent_function_call/mobile_en_example.png)
- [cookbooks/assets/computer_use/computer_use1.jpeg](cookbooks/assets/computer_use/computer_use1.jpeg)
- [cookbooks/assets/computer_use/computer_use2.jpeg](cookbooks/assets/computer_use/computer_use2.jpeg)
- [cookbooks/assets/multimodal_coding/chart2code_input.png](cookbooks/assets/multimodal_coding/chart2code_input.png)
- [cookbooks/computer_use.ipynb](cookbooks/computer_use.ipynb)
- [cookbooks/mmcode.ipynb](cookbooks/mmcode.ipynb)
- [cookbooks/think_with_images.ipynb](cookbooks/think_with_images.ipynb)
- [cookbooks/utils/multimodal_coding/take_screenshot.py](cookbooks/utils/multimodal_coding/take_screenshot.py)

</details>



## Purpose and Scope

This document covers Qwen3-VL's capabilities for system-level computer interaction tasks, including understanding system interfaces, generating shell commands, analyzing DevOps workflows, and automating system administration tasks. These capabilities enable the model to act as an intelligent assistant for developers, system administrators, and DevOps engineers working with computer systems.

For visual GUI automation and mobile device interaction, see [Mobile Agent and Function Calling](5.3). For document processing tasks, see [OCR and Document Processing](5.1).

---

## Overview

Qwen3-VL can understand and interact with computer systems through visual analysis of:
- Terminal screenshots and command-line interfaces
- System monitoring dashboards and logs
- Configuration files and infrastructure code
- Development environments and IDEs
- System diagrams and architecture visualizations

The model combines vision understanding with code generation and reasoning capabilities to assist with system administration, DevOps workflows, and automation tasks.

**Key Capabilities:**
- **Shell Command Generation**: Analyze system states and generate appropriate commands.
- **Error Diagnosis**: Interpret error messages and logs from screenshots.
- **Computer Use Agent**: Perform GUI grounding to interpret user queries on desktop screenshots [cookbooks/computer_use.ipynb:125-138]().
- **Multimodal Coding**: Convert charts to code or screenshots to functional HTML [cookbooks/mmcode.ipynb:8-13]().

**Sources:** [cookbooks/computer_use.ipynb:8-10](), [cookbooks/mmcode.ipynb:8-13]().

---

## Computer Use Workflow

Qwen3-VL utilizes the `ComputerUse` class to map visual coordinates to system actions.

```mermaid
graph TB
    subgraph Input["Input Sources"]
        Screenshot["Desktop Screenshot"]
        Query["User Instruction"]
    end
    
    subgraph Processing["Vision & Agent Processing"]
        Resize["smart_resize"]
        FnCall["NousFnCallPrompt"]
        Agent["ComputerUse Agent"]
    end
    
    subgraph Model["Qwen3-VL Model"]
        DashScope["DashScope/OpenAI API"]
        Grounding["GUI Grounding"]
    end
    
    subgraph Output["System Actions"]
        Action["Action: click/type/scroll"]
        Coord["Coordinates [x, y]"]
    end
    
    Screenshot --> Resize
    Query --> FnCall
    Resize --> DashScope
    FnCall --> DashScope
    
    DashScope --> Grounding
    Grounding --> Agent
    Agent --> Action
    Agent --> Coord
```

**Workflow Description:**

1. **Input Capture**: Screenshots are captured and encoded to base64 [cookbooks/computer_use.ipynb:121-123]().
2. **Vision Processing**: Images are resized using `smart_resize` to ensure they fit within model pixel constraints [cookbooks/computer_use.ipynb:148-154]().
3. **Agent Initialization**: The `ComputerUse` agent is configured with display dimensions (e.g., 1000x1000) [cookbooks/computer_use.ipynb:157-159]().
4. **Function Calling**: `NousFnCallPrompt` preprocesses messages to include tool definitions for the model [cookbooks/computer_use.ipynb:162-168]().
5. **Action Execution**: The model generates function calls that the agent interprets into specific GUI coordinates.

**Sources:** [cookbooks/computer_use.ipynb:112-119](), [cookbooks/computer_use.ipynb:148-168]().

---

## Multimodal Coding and DevOps

Qwen3-VL supports advanced DevOps and development workflows by bridging visual inputs with executable code.

### Image-to-HTML and Chart-to-Code
The model can take visual representations of infrastructure or UI and generate code:
- **UI Prototyping**: Converting hand-drawn sketches or screenshots into functional HTML/CSS [cookbooks/mmcode.ipynb:111-115]().
- **Data Visualization**: Analyzing chart images to generate Python plotting code (e.g., using Matplotlib) [cookbooks/mmcode.ipynb:12]().

### Automated Screenshot Testing
Integration with tools like `playwright` allows the model to validate system states visually:
- `take_screenshot(url, output_file)`: Uses a headless browser to capture the current state of a web-based system interface [cookbooks/utils/multimodal_coding/take_screenshot.py:8-26]().

**Sources:** [cookbooks/mmcode.ipynb:8-13](), [cookbooks/utils/multimodal_coding/take_screenshot.py:8-32]().

---

## Visual Reasoning and Tool Use

The model employs an iterative "Think-then-Act" loop for complex system analysis.

### Zoom-in Assistant
For detailed system interfaces (like complex monitoring dashboards), the model uses the `image_zoom_in_tool` [cookbooks/think_with_images.ipynb:42-45]().

1. **First, look closely**: Describe the overall interface.
2. **Next, find information**: Call `image_zoom_in_tool` with a `bbox_2d` (relative coordinates [0, 1000]) to see specific logs or metrics [cookbooks/think_with_images.ipynb:45-46]().
3. **Review findings**: Analyze the zoomed-in crop to provide a final answer [cookbooks/think_with_images.ipynb:95-99]().

**Sources:** [cookbooks/think_with_images.ipynb:89-99](), [cookbooks/think_with_images.ipynb:142-143]().

---

## Code Entity Mapping

This diagram maps high-level system interaction concepts to specific classes and functions in the repository.

```mermaid
graph LR
    subgraph Concepts["System Concepts"]
        GUI["GUI Grounding"]
        Resize["Image Scaling"]
        Code["Coding Assistant"]
        Prompt["Function Prompting"]
    end
    
    subgraph CodeEntities["Code Entity Space"]
        CU["ComputerUse"]
        SR["smart_resize"]
        NFCP["NousFnCallPrompt"]
        AP["AutoProcessor"]
    end

    GUI -.-> CU
    Resize -.-> SR
    Prompt -.-> NFCP
    Code -.-> AP

    style CodeEntities fill:#f9f9f9
```

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Agent Logic** | `ComputerUse` | Maps model outputs to pixel-space actions [cookbooks/computer_use.ipynb:119](). |
| **Prompting** | `NousFnCallPrompt` | Formats system and tool messages for function calling [cookbooks/computer_use.ipynb:112](). |
| **Preprocessing** | `smart_resize` | Adjusts image dimensions for optimal token usage [cookbooks/computer_use.ipynb:117](). |
| **Visualization** | `draw_point` | Utility to annotate screenshots with model-predicted coordinates [cookbooks/computer_use.ipynb:45-75](). |

**Sources:** [cookbooks/computer_use.ipynb:45-75](), [cookbooks/computer_use.ipynb:112-119]().

---

## Best Practices for System Interaction

### Input Preparation
- **Pixel Constraints**: Use `smart_resize` to ensure images stay within the `min_pixels` and `max_pixels` bounds supported by the model (e.g., max 12845056 pixels) [cookbooks/computer_use.ipynb:125-154]().
- **Coordinate Space**: Ensure your agent uses a normalized coordinate system (0-1000) to match the model's internal spatial understanding [cookbooks/think_with_images.ipynb:45]().

### API Configuration
For remote execution via DashScope or OpenAI-compatible servers:
- **Base URL**: Use `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` [cookbooks/computer_use.ipynb:146]().
- **Model IDs**: Common IDs include `qwen3-vl-235b-a22b-instruct` or `qwen3-vl-plus` [cookbooks/think_with_images.ipynb:71-77]().

**Sources:** [cookbooks/computer_use.ipynb:143-154](), [cookbooks/think_with_images.ipynb:45](), [cookbooks/think_with_images.ipynb:71-78]().

---

## Related Documentation

- **[Mobile Agent and Function Calling](5.3)**: Details on mobile-specific visual grounding.
- **[Vision Processing Pipeline](4.1)**: Deep dive into `process_vision_info` and `smart_resize`.
- **[vLLM Server Deployment](6.3)**: Instructions for hosting models for low-latency system interaction.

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



## Purpose and Scope

This page provides comprehensive guidance on deploying Qwen3-VL models across various environments, from local development to production-scale serving. It covers the deployment architecture, backend options, and configuration strategies that apply across all deployment methods.

For specific deployment implementations:
- Local inference with Transformers library: see [Local Inference with Transformers](#6.1)
- Browser-based Gradio interface: see [Web Demo Interface](#6.2)
- High-throughput vLLM serving: see [vLLM Server Deployment](#6.3)
- SGLang alternative backend: see [SGLang Server Deployment](#6.4)
- Containerized deployment: see [Docker Deployment](#6.5)
- Cloud-managed API service: see [Cloud API (DashScope)](#6.6)

For model loading and inference fundamentals, see [Model Loading and Inference](#4.3).

---

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph ModelArtifacts["Model Artifacts"]
        Checkpoint["Model Checkpoint<br/>config.json, safetensors"]
        Processor["AutoProcessor<br/>tokenizer, image/video processors"]
        FP8["FP8 Quantized Models<br/>*-FP8 variants"]
    end
    
    subgraph LocalDev["Local Development"]
        HFTransformers["AutoModelForImageTextToText<br/>transformers library"]
        WebDemoHF["web_demo_mm.py<br/>--backend hf"]
    end
    
    subgraph HighThroughput["High-Throughput Serving"]
        vLLMEngine["vllm.LLM<br/>vllm serve"]
        SGLangEngine["sglang.Engine<br/>sglang.launch_server"]
        WebDemoVLLM["web_demo_mm.py<br/>--backend vllm"]
    end
    
    subgraph APILayer["API Layer"]
        OpenAICompat["OpenAI-Compatible<br/>API Endpoint"]
        VLLMOffline["Offline Inference<br/>LLM.generate()"]
    end
    
    subgraph Container["Containerization"]
        DockerImage["qwenllm/qwenvl:qwen3vl-cu128<br/>Dockerfile-qwen3vl-cu128"]
        DockerScript["docker_web_demo.sh"]
    end
    
    subgraph Cloud["Cloud Services"]
        DashScope["DashScope API<br/>dashscope.aliyuncs.com"]
    end
    
    Checkpoint --> HFTransformers
    Checkpoint --> vLLMEngine
    Checkpoint --> SGLangEngine
    Processor --> HFTransformers
    Processor --> vLLMEngine
    Processor --> SGLangEngine
    FP8 --> vLLMEngine
    
    HFTransformers --> WebDemoHF
    vLLMEngine --> WebDemoVLLM
    vLLMEngine --> OpenAICompat
    SGLangEngine --> OpenAICompat
    vLLMEngine --> VLLMOffline
    
    WebDemoHF --> DockerImage
    WebDemoVLLM --> DockerImage
    DockerImage --> DockerScript
    
    DashScope --> OpenAICompat
```

**Deployment Architecture for Qwen3-VL Models**

The deployment architecture provides multiple pathways from model artifacts to production services. Model checkpoints and processors serve as the foundation, with three primary deployment backends: HuggingFace Transformers for development, vLLM for high-throughput production, and SGLang as an alternative. The `web_demo_mm.py` script supports both HF and vLLM backends through the `--backend` flag [web_demo_mm.py:48-52](). All serving options typically expose OpenAI-compatible APIs for standardized integration.

Sources: [README.md:856-1252](), [web_demo_mm.py:1-63]()

---

## Deployment Backend Options

### Backend Selection Matrix

| Backend | Use Case | Throughput | Memory Efficiency | Parallelism Support | Streaming |
|---------|----------|------------|-------------------|---------------------|-----------|
| **HuggingFace Transformers** | Development, prototyping, single requests | Low | Moderate | Limited (DataParallel) | ✅ `TextIteratorStreamer` |
| **vLLM** | Production serving, batch inference | High | High (PagedAttention) | ✅ Tensor/Expert parallel | ✅ Native streaming |
| **SGLang** | Alternative production backend | High | High | ✅ Tensor parallel | ✅ Native streaming |
| **DashScope API** | Managed cloud service | N/A | N/A | Managed | ✅ API streaming |

Sources: [README.md:856-896](), [web_demo_mm.py:48-52]()

### Backend Implementation Details

```mermaid
graph LR
    subgraph HFBackend["HuggingFace Backend"]
        HFLoad["AutoModelForImageTextToText.from_pretrained()"]
        HFProcessor["AutoProcessor.from_pretrained()"]
        HFGenerate["model.generate(**inputs)"]
        HFStreamer["TextIteratorStreamer"]
    end
    
    subgraph VLLMBackend["vLLM Backend"]
        VLLMLoad["LLM(model=path)"]
        VLLMProcessor["AutoProcessor + process_vision_info()"]
        VLLMGenerate["llm.generate(inputs, SamplingParams)"]
        VLLMServe["vllm serve"]
    end
    
    subgraph SGLangBackend["SGLang Backend"]
        SGLLoad["Engine(model_path=path)"]
        SGLProcessor["AutoProcessor + process_vision_info()"]
        SGLGenerate["engine.generate()"]
        SGLServe["sglang.launch_server"]
    end
    
    HFLoad --> HFGenerate
    HFProcessor --> HFGenerate
    HFGenerate --> HFStreamer
    
    VLLMLoad --> VLLMGenerate
    VLLMProcessor --> VLLMGenerate
    VLLMLoad --> VLLMServe
    
    SGLLoad --> SGLGenerate
    SGLProcessor --> SGLGenerate
    SGLLoad --> SGLServe
```

**Backend Implementation Pathways**

Each backend follows a distinct initialization and inference pattern. The HuggingFace backend uses `AutoModelForImageTextToText` with standard PyTorch inference [web_demo_mm.py:97-105](), while vLLM uses its specialized `LLM` class with `SamplingParams` for optimized batching [web_demo_mm.py:77-84](). The `web_demo_mm.py` script abstracts these differences through the `_load_model_processor()` function [web_demo_mm.py:66-105]().

Sources: [web_demo_mm.py:66-105](), [README.md:876-895]()

---

## Model Format and Quantization Support

### Supported Model Formats

Qwen3-VL models are available in multiple precision formats. The base models support BF16/FP16 with automatic mixed precision, while quantized variants include FP8 for vLLM deployment [README.md:65-66](). FP8 models provide optimal throughput on H100/H200 GPUs with CUDA 12+ [README.md:877-878](). AWQ-quantized models are also available for specific versions like Qwen2.5-VL [README.md:69-70]().

Sources: [README.md:65-72](), [README.md:877-886]()

### Quantization Configuration

The FP8 quantized models are recommended for production deployment with vLLM:

- **Checkpoint naming**: Models end with `-FP8` suffix (e.g., `Qwen3-VL-235B-A22B-Instruct-FP8`) [README.md:65-66]().
- **Hardware requirement**: NVIDIA H100 or H200 GPUs with CUDA 12+.
- **Memory savings**: Significant reduction compared to BF16 with minimal accuracy loss.
- **Loading**: Automatically detected by vLLM when using the FP8 checkpoint path.

```bash
# Example FP8 deployment command from vLLM documentation
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --tensor-parallel-size 8 \
  --mm-encoder-tp-mode data \
  --enable-expert-parallel
```

Sources: [README.md:876-886]()

---

## Hardware and Parallelism Configuration

### Parallelism Strategies

vLLM supports multiple parallelism strategies for efficient deployment of large Qwen3-VL models. Tensor parallelism splits model layers across GPUs [web_demo_mm.py:57-60](), while expert parallelism distributes MoE experts for A3B and A22B variants [README.md:882](). Vision encoder parallelism enables data-parallel processing of images and videos [README.md:881](). The `web_demo_mm.py` script automatically detects GPU count for tensor parallelism if not specified [web_demo_mm.py:72-74]().

Sources: [README.md:876-886](), [web_demo_mm.py:53-60](), [web_demo_mm.py:72-84]()

---

## Vision Input Configuration

### Vision Processing Pipeline in Deployment

Vision inputs require careful configuration for optimal performance and token budget management. The `qwen-vl-utils` package provides `process_vision_info()` for preprocessing [web_demo_mm.py:181-186](). The `patch_size` is a critical parameter, usually 16 for Qwen3-VL [web_demo_mm.py:183]().

Sources: [web_demo_mm.py:181-186](), [README.md:412-435]()

---

## Context Length Extension

### YaRN Configuration for Extended Context

Qwen3-VL natively supports 256K context length, extensible to 1M+ using the YaRN (Yet another RoPE extensioN) method [README.md:32-33](). Configuration requires modifying `config.json` or passing server arguments to adjust `rope_scaling` parameters.

Sources: [README.md:763-795]()

---

## Web Demo Integration

### Web Demo Architecture

The `web_demo_mm.py` script provides a unified Gradio interface supporting both HuggingFace and vLLM backends. Backend selection occurs at startup via the `--backend` flag [web_demo_mm.py:48-52](). The script handles complex multimodal message transformations to ensure compatibility across different inference engines [web_demo_mm.py:157-175]().

Sources: [web_demo_mm.py:1-175](), [requirements_web_demo.txt:1-12]()

### Web Demo Command-Line Arguments

The web demo supports extensive configuration via command-line arguments [web_demo_mm.py:24-63]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-c, --checkpoint-path` | str | `Qwen/Qwen3-VL-235B-A22B-Instruct` | Model checkpoint path |
| `--cpu-only` | flag | False | Run on CPU without GPU |
| `--flash-attn2` | flag | False | Enable Flash Attention 2 |
| `--backend` | str | `vllm` | Backend: `hf` or `vllm` |
| `--gpu-memory-utilization` | float | 0.70 | vLLM GPU memory fraction |
| `--tensor-parallel-size` | int | None | vLLM tensor parallel size |

Sources: [web_demo_mm.py:24-63]()

---

## Docker Containerization

### Docker Image Structure

The Docker image `qwenllm/qwenvl:qwen3vl-cu128` [docker/docker_web_demo.sh:5]() builds on vLLM's official OpenAI server image [docker/Dockerfile-qwen3vl-cu128:2](), adding necessary dependencies for multimodal processing like `qwen-vl-utils` and `torchcodec` [docker/Dockerfile-qwen3vl-cu128:7-8]().

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14]()

### Docker Deployment Script

The `docker_web_demo.sh` script automates Docker deployment by pulling the image and starting a container with GPU access [docker/docker_web_demo.sh:51-60](). It mounts the checkpoint directory to a shared path inside the container [docker/docker_web_demo.sh:58]().

**Script usage**:
```bash
bash docker/docker_web_demo.sh -c /path/to/Qwen-Instruct --port 8901
```

Sources: [docker/docker_web_demo.sh:1-64]()

---

## API Serving Interfaces

### OpenAI-Compatible API

All serving backends (vLLM, SGLang, DashScope) expose OpenAI-compatible APIs. This allows users to use standard clients like the `openai` Python library to interact with Qwen3-VL models, including support for image and video inputs via URL or base64 [README.md:897-980]().

Sources: [README.md:897-980](), [README.md:800-822]()

---

# Page: Local Inference with Transformers

# Local Inference with Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



## Purpose and Scope

This page documents local inference using the Hugging Face Transformers library for Qwen3-VL models. This approach is suitable for development, prototyping, and single-user scenarios where you load models directly in Python without a separate serving layer. It covers device placement, batch inference, and advanced control over vision processing.

**Related pages:**
- For vision preprocessing implementation details, see **4.1 Vision Processing Pipeline**
- For production-scale serving with optimized throughput, see **6.3 vLLM Server Deployment**
- For interactive demonstrations, see **6.2 Web Demo Interface**

## Architecture Overview

Local inference follows a pipeline from message construction through model output, bridging the gap between high-level user inputs and low-level tensor operations.

```mermaid
graph TB
    subgraph "User Code Space"
        MSG["messages: List[Dict]<br/>(role, content)"]
        GEN_PARAMS["generation_config<br/>(max_new_tokens, temperature)"]
    end
    
    subgraph "Vision Processing Pipeline (qwen-vl-utils)"
        EXTRACT["process_vision_info()"]
        F_IMG["fetch_image()"]
        F_VID["fetch_video()"]
        S_RESIZE["smart_resize()"]
        S_NFRAMES["smart_nframes()"]
    end
    
    subgraph "Transformers Entity Space"
        PROC["Qwen2_5_VLProcessor<br/>(AutoProcessor)"]
        MODEL["Qwen2_5_VLForConditionalGeneration<br/>(AutoModelForImageTextToText)"]
        COLLATOR["DefaultDataCollator"]
    end
    
    subgraph "Model Execution"
        VISION_ENC["Vision Encoder<br/>(DeepStack + ViT)"]
        LLM["LLM Core<br/>(Dense or MoE)"]
        ROPE["Interleaved-MRoPE"]
    end
    
    MSG --> EXTRACT
    EXTRACT --> F_IMG
    EXTRACT --> F_VID
    F_IMG --> S_RESIZE
    F_VID --> S_NFRAMES
    
    S_RESIZE --> PROC
    S_NFRAMES --> PROC
    
    PROC --> MODEL
    GEN_PARAMS --> MODEL
    
    MODEL --> VISION_ENC
    VISION_ENC --> LLM
    ROPE -.-> LLM
    
    LLM --> OUT["Generated Text"]
```

**Sources:** [README.md:127-193](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534]()

## Installation

To run Qwen3-VL locally, ensure you have the required versions of `transformers` and the utility package:

```bash
# Minimum transformers version for Qwen3-VL support
pip install "transformers>=4.57.0"

# Required for vision preprocessing
pip install qwen-vl-utils==0.0.14

# Optional: faster video decoding backends
pip install qwen-vl-utils[decord]
# Or recommended for best performance:
pip install torchcodec==0.7
```

**Sources:** [README.md:131-134](), [docker/Dockerfile-qwen3vl-cu128:7-11]()

## Model Loading and Device Placement

The `AutoModelForImageTextToText` class is the primary interface for loading Qwen3-VL models.

### Loading Configuration

```python
from transformers import AutoModelForImageTextToText, AutoProcessor
import torch

# Load with automatic device placement and Flash Attention 2
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-8B-Instruct", 
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto"
)

processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-8B-Instruct")
```

### Device Map Strategies
- `device_map="auto"`: Automatically balances the model across available GPUs using `accelerate`.
- `device_map="cuda:0"`: Forces the entire model onto a specific GPU.
- `device_map="cpu"`: Loads onto system RAM (extremely slow for inference).

**Sources:** [README.md:144-160](), [README.md:752-760]()

## Vision Processing and Data Flow

The `qwen-vl-utils` package provides critical functions for preparing multimodal data before it reaches the model.

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Input Formats"
        URL["HTTP/HTTPS URL"]
        PATH["file:// path"]
        B64["base64 string"]
        PIL["PIL.Image"]
    end

    subgraph "qwen_vl_utils.vision_process"
        FETCH["fetch_image() / fetch_video()"]
        RESIZE["smart_resize()"]
        NFRAME["smart_nframes()"]
    end

    subgraph "transformers.models.qwen2_5_vl"
        APPLY["apply_chat_template()"]
        PROCESS["processor()"]
    end

    URL & PATH & B64 & PIL --> FETCH
    FETCH --> RESIZE & NFRAME
    RESIZE & NFRAME --> PROCESS
    APPLY --> PROCESS
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-142](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-182]()

### Image Resolution Control
The `smart_resize` function ensures that image dimensions are divisible by the model's `factor` (typically 32 for Qwen3-VL) while staying within a pixel budget.

```python
# [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-82]
def smart_resize(height, width, factor, min_pixels, max_pixels):
    # Logic to maintain aspect ratio while meeting constraints
    ...
```

### Video Frame Sampling
The `smart_nframes` function determines how many frames to extract from a video based on `fps` or `nframes` settings.

```python
# [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:144-182]
def smart_nframes(ele, total_frames, video_fps):
    # Logic to sample frames based on user-defined FPS or fixed count
    ...
```

## Inference Modes

### Single Inference with Streaming

Streaming output is handled via `TextStreamer` in Transformers or `transformers-stream-generator`.

```python
from transformers import TextStreamer

# Prepare inputs
inputs = processor.apply_chat_template(messages, tokenize=True, return_dict=True, return_tensors="pt").to(model.device)

# Initialize streamer
streamer = TextStreamer(processor.tokenizer, skip_prompt=True, skip_special_tokens=True)

# Generate with streaming
_ = model.generate(**inputs, streamer=streamer, max_new_tokens=512)
```

**Sources:** [docker/Dockerfile-qwen3vl-cu128:10](), [README.md:174-192]()

### Batch Inference

For processing multiple conversations simultaneously, use padding and left-side truncation.

```python
# Set padding side for batching
processor.tokenizer.padding_side = 'left' 

messages_batch = [messages_1, messages_2]
inputs = processor.apply_chat_template(
    messages_batch, 
    tokenize=True, 
    padding=True, 
    return_dict=True, 
    return_tensors="pt"
).to(model.device)

generated_ids = model.generate(**inputs, max_new_tokens=128)
```

**Sources:** [README.md:290-332]()

## Memory and Performance Optimization

### Flash Attention 2
Qwen3-VL supports `flash_attention_2` to reduce memory footprint and increase speed during long-context processing. It is highly recommended for video tasks.

### Pixel Budgeting
You can manually control the token count by setting `min_pixels` and `max_pixels` in the message content. This directly impacts the number of visual tokens generated.

```python
content = [
    {
        "type": "image",
        "image": "path/to/img.jpg",
        "max_pixels": 50176, # Limits to approx 256 tokens (50176 / (14*2)^2)
    }
]
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-27](), [README.md:336-355]()

### Video Backend Selection
For local inference, the `torchcodec` backend is the most efficient. It can be forced via environment variables:

```bash
export FORCE_QWENVL_VIDEO_READER=torchcodec
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:380-401]()

---

# Page: Web Demo Interface

# Web Demo Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This document describes the Gradio-based web user interface provided by `web_demo_mm.py` for interacting with Qwen3-VL models through a browser. The web demo supports both image and video inputs, streaming responses, and conversation history management.

For local inference without a UI, see [Local Inference with Transformers](#6.1). For production deployment with high throughput, see [vLLM Server Deployment](#6.3) or [SGLang Server Deployment](#6.4). For containerized deployment, see [Docker Deployment](#6.5).

## Overview

The web demo provides an interactive browser-based interface for testing Qwen3-VL models. It supports two backend options: HuggingFace Transformers (`hf`) for single-GPU inference and vLLM (`vllm`) for optimized multi-GPU serving. The interface handles multimodal conversations with images and videos, manages chat history, and streams model responses in real-time.

**Sources:** [web_demo_mm.py:1-379]()

## Dependencies and Installation

The web demo requires specific dependencies listed in `requirements_web_demo.txt`:

| Package | Purpose |
|---------|---------|
| `gradio==5.49.1` | Web UI framework |
| `gradio_client==1.13.3` | Client library for Gradio |
| `transformers-stream-generator==0.0.5` | Streaming text generation |
| `transformers` (git version) | Model loading and inference |
| `torch`, `torchvision` | PyTorch backend |
| `accelerate` | Multi-device model loading |

Optional dependencies:
- `flash-attn`: For Flash Attention 2 optimization (requires compatible GPU)
- `vllm` + `qwen-vl-utils`: For vLLM backend support

Installation:
```bash
pip install -r requirements_web_demo.txt

# Optional: Install vLLM backend
pip install vllm qwen-vl-utils

# Optional: Install Flash Attention 2
pip install flash-attn --no-build-isolation
```

**Sources:** [requirements_web_demo.txt:1-12](), [web_demo_mm.py:15-21]()

## System Architecture

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        ArgParser["ArgumentParser<br/>_get_args()"]
        Args["Command Line Arguments<br/>--checkpoint-path<br/>--backend<br/>--server-port"]
    end
    
    subgraph ModelLoading["Model Loading Layer"]
        LoadFunc["_load_model_processor()"]
        HFLoader["HuggingFace Backend<br/>AutoModelForImageTextToText<br/>AutoProcessor"]
        VLLMLoader["vLLM Backend<br/>LLM()<br/>AutoProcessor"]
    end
    
    subgraph GradioUI["Gradio Interface Layer"]
        LaunchFunc["_launch_demo()"]
        Blocks["gr.Blocks()"]
        Chatbot["gr.Chatbot()"]
        Query["gr.Textbox()"]
        Upload["gr.UploadButton()"]
        Buttons["Submit/Regenerate/Clear"]
    end
    
    subgraph EventHandlers["Event Handlers"]
        AddText["add_text()"]
        AddFile["add_file()"]
        Predict["predict()"]
        Regenerate["regenerate()"]
        Reset["reset_state()"]
    end
    
    subgraph InferenceLayer["Inference Layer"]
        CallModel["call_local_model()"]
        TransformMsg["_transform_messages()"]
        HFInference["HF Inference<br/>TextIteratorStreamer"]
        VLLMInference["vLLM Inference<br/>_prepare_inputs_for_vllm()"]
    end
    
    subgraph Utilities["Utility Functions"]
        ParseText["_parse_text()"]
        RemoveSpecial["_remove_image_special()"]
        IsVideo["_is_video_file()"]
        GC["_gc()"]
    end
    
    %% Flow connections
    ArgParser --> Args
    Args --> LoadFunc
    LoadFunc --> HFLoader
    LoadFunc --> VLLMLoader
    HFLoader --> LaunchFunc
    VLLMLoader --> LaunchFunc
    
    LaunchFunc --> Blocks
    Blocks --> Chatbot
    Blocks --> Query
    Blocks --> Upload
    Blocks --> Buttons
    
    Buttons --> AddText
    Buttons --> AddFile
    Buttons --> Predict
    Buttons --> Regenerate
    Buttons --> Reset
    
    AddText --> Predict
    AddFile --> Predict
    Predict --> CallModel
    CallModel --> TransformMsg
    TransformMsg --> HFInference
    TransformMsg --> VLLMInference
    
    Predict --> ParseText
    Predict --> RemoveSpecial
    AddFile --> IsVideo
    Reset --> GC
```

**Diagram: Web Demo System Architecture**

This diagram shows the layered architecture of the web demo system. The CLI layer parses arguments and initializes the model loading layer, which supports both HuggingFace and vLLM backends. The Gradio UI layer creates the browser interface with chatbot, input fields, and buttons. Event handlers process user interactions and delegate to the inference layer, which transforms messages and generates responses using the selected backend. Utility functions handle text parsing, image/video detection, and memory management.

**Sources:** [web_demo_mm.py:24-106](), [web_demo_mm.py:201-369]()

## Backend Options

The web demo supports two inference backends configured via the `--backend` argument:

### HuggingFace Backend (`hf`)

The HuggingFace backend uses `AutoModelForImageTextToText` and `TextIteratorStreamer` for token-by-token streaming inference. This backend is suitable for single-GPU inference or small-scale deployments.

**Characteristics:**
- Model loaded with `AutoModelForImageTextToText.from_pretrained()` [web_demo_mm.py:97-102]()
- Supports `device_map='auto'` for multi-GPU distribution [web_demo_mm.py:93]()
- Optional Flash Attention 2 via `attn_implementation='flash_attention_2'` [web_demo_mm.py:99]()
- Uses `TextIteratorStreamer` for real-time response streaming [web_demo_mm.py:229]()
- Token generation runs in a separate thread [web_demo_mm.py:232-234]()

**Model Loading Process:**
```python
# Pseudo-code from web_demo_mm.py:90-105
if args.flash_attn2:
    model = AutoModelForImageTextToText.from_pretrained(
        checkpoint_path,
        torch_dtype='auto',
        attn_implementation='flash_attention_2',
        device_map=device_map
    )
else:
    model = AutoModelForImageTextToText.from_pretrained(
        checkpoint_path, 
        device_map=device_map
    )
processor = AutoProcessor.from_pretrained(checkpoint_path)
```

**Sources:** [web_demo_mm.py:89-105](), [web_demo_mm.py:219-239]()

### vLLM Backend (`vllm`)

The vLLM backend uses the `LLM` class for optimized multi-GPU serving with tensor parallelism. This backend provides higher throughput and is recommended for production deployments.

**Characteristics:**
- Model loaded with `LLM()` from vLLM [web_demo_mm.py:77-84]()
- Automatic tensor parallelism across available GPUs [web_demo_mm.py:72-74]()
- Configurable GPU memory utilization [web_demo_mm.py:80]()
- Uses `SamplingParams` for generation control [web_demo_mm.py:209]()
- Requires `qwen-vl-utils` for vision preprocessing [web_demo_mm.py:181]()

**Model Loading Process:**
```python
# Pseudo-code from web_demo_mm.py:67-88
os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'
tensor_parallel_size = args.tensor_parallel_size or torch.cuda.device_count()

model = LLM(
    model=checkpoint_path,
    trust_remote_code=True,
    gpu_memory_utilization=0.70,  # default
    enforce_eager=False,
    tensor_parallel_size=tensor_parallel_size,
    seed=0
)
processor = AutoProcessor.from_pretrained(checkpoint_path)
```

**Sources:** [web_demo_mm.py:66-88](), [web_demo_mm.py:178-198](), [web_demo_mm.py:206-217]()

## Command-Line Arguments

The web demo accepts the following command-line arguments via `_get_args()`:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `-c`, `--checkpoint-path` | str | `Qwen/Qwen3-VL-235B-A22B-Instruct` | Model checkpoint name or local path [web_demo_mm.py:30]() |
| `--cpu-only` | flag | False | Run demo with CPU only (no GPU) [web_demo_mm.py:32]() |
| `--flash-attn2` | flag | False | Enable Flash Attention 2 for HF backend [web_demo_mm.py:34-37]() |
| `--share` | flag | False | Create publicly shareable Gradio link [web_demo_mm.py:38-41]() |
| `--inbrowser` | flag | False | Auto-launch in default browser [web_demo_mm.py:42-45]() |
| `--server-port` | int | 7860 | Port for web server [web_demo_mm.py:46]() |
| `--server-name` | str | `127.0.0.1` | Server hostname (use `0.0.0.0` for external access) [web_demo_mm.py:47]() |
| `--backend` | str | `vllm` | Backend choice: `hf` or `vllm` [web_demo_mm.py:48-52]() |
| `--gpu-memory-utilization` | float | 0.70 | GPU memory fraction for vLLM [web_demo_mm.py:53-56]() |
| `--tensor-parallel-size` | int | auto | Number of GPUs for tensor parallelism (vLLM) [web_demo_mm.py:57-60]() |

**Sources:** [web_demo_mm.py:24-63]()

## Message Flow and Processing

```mermaid
graph TB
    subgraph UserInput["User Input"]
        TextInput["Text Query<br/>gr.Textbox"]
        FileInput["Image/Video Upload<br/>gr.UploadButton"]
    end
    
    subgraph StateManagement["State Management"]
        TaskHistory["task_history<br/>List of (query, response) tuples"]
        ChatbotState["chatbot<br/>List of (display_query, display_response)"]
    end
    
    subgraph EventProcessing["Event Processing"]
        AddTextFunc["add_text()<br/>Appends text to history"]
        AddFileFunc["add_file()<br/>Appends file path to history"]
        PredictFunc["predict()<br/>Main inference handler"]
    end
    
    subgraph MessageTransform["Message Transformation"]
        BuildMessages["Build messages list<br/>Iterate task_history"]
        TransformFunc["_transform_messages()<br/>Convert to standard format"]
        IsVideoCheck["_is_video_file()<br/>Detect video extensions"]
    end
    
    subgraph BackendDispatch["Backend-Specific Processing"]
        HFBranch["HF: apply_chat_template()<br/>Tokenize with processor"]
        VLLMBranch["vLLM: _prepare_inputs_for_vllm()<br/>process_vision_info()"]
        VLLMData["Multi-modal data dict<br/>image/video inputs"]
    end
    
    subgraph Inference["Model Inference"]
        HFGenerate["HF: model.generate()<br/>TextIteratorStreamer"]
        VLLMGenerate["vLLM: model.generate()<br/>SamplingParams"]
        StreamOutput["Yield accumulated text"]
    end
    
    subgraph OutputProcessing["Output Processing"]
        ParseTextFunc["_parse_text()<br/>Format code blocks"]
        RemoveSpecialFunc["_remove_image_special()<br/>Strip ref/box tags"]
        UpdateChatbot["Update chatbot display"]
    end
    
    %% Flow connections
    TextInput --> AddTextFunc
    FileInput --> AddFileFunc
    AddTextFunc --> TaskHistory
    AddFileFunc --> TaskHistory
    TaskHistory --> PredictFunc
    
    PredictFunc --> BuildMessages
    BuildMessages --> IsVideoCheck
    IsVideoCheck --> TransformFunc
    TransformFunc --> HFBranch
    TransformFunc --> VLLMBranch
    
    HFBranch --> HFGenerate
    VLLMBranch --> VLLMData
    VLLMData --> VLLMGenerate
    
    HFGenerate --> StreamOutput
    VLLMGenerate --> StreamOutput
    StreamOutput --> ParseTextFunc
    ParseTextFunc --> RemoveSpecialFunc
    RemoveSpecialFunc --> UpdateChatbot
    UpdateChatbot --> ChatbotState
```

**Diagram: Message Flow and Processing Pipeline**

This diagram illustrates the complete message flow from user input to model output. User inputs (text or files) are processed by event handlers that append them to the task history. The `predict()` function builds a messages list from the history, transforms it to a standard format, and dispatches to the appropriate backend. The HuggingFace backend tokenizes with the processor, while the vLLM backend uses `process_vision_info()` to prepare multimodal data. Both backends stream generated tokens, which are parsed and displayed in the chatbot interface.

**Sources:** [web_demo_mm.py:241-278](), [web_demo_mm.py:157-175](), [web_demo_mm.py:178-198](), [web_demo_mm.py:203-239]()

## Message Format Transformation

The web demo maintains two parallel state structures:

1. **Task History**: Internal format for tracking conversation state
   - Format: `[(query, response), ...]`
   - Query can be string (text) or tuple (file path)
   - Response is plain string

2. **Chatbot Display**: Gradio-compatible format for rendering
   - Format: `[(display_query, display_response), ...]`
   - Queries and responses are formatted for HTML display

The `_transform_messages()` function converts task history to the standard message format expected by the model:

```python
# Message format from web_demo_mm.py:157-175
{
    'role': 'user',
    'content': [
        {'type': 'image', 'image': '/path/to/image.jpg'},
        {'type': 'text', 'text': 'What is in this image?'}
    ]
}
{
    'role': 'assistant',
    'content': [
        {'type': 'text', 'text': 'This image shows...'}
    ]
}
```

The transformation process:
1. Iterate through task history pairs [web_demo_mm.py:159]()
2. Detect video files using `_is_video_file()` [web_demo_mm.py:145-147]()
3. Convert file paths to absolute paths with `os.path.abspath()` [web_demo_mm.py:259-261]()
4. Build content list with appropriate type keys (`image`, `video`, `text`) [web_demo_mm.py:162-170]()
5. Create message dictionaries with `role` and `content` fields [web_demo_mm.py:172]()

**Sources:** [web_demo_mm.py:157-175](), [web_demo_mm.py:241-267]()

## Backend-Specific Inference

### HuggingFace Inference Flow

The HuggingFace backend implements streaming inference using `TextIteratorStreamer`:

1. **Input Preparation**: Apply chat template and tokenize [web_demo_mm.py:220-226]()
   ```python
   inputs = processor.apply_chat_template(
       messages,
       tokenize=True,
       add_generation_prompt=True,
       return_dict=True,
       return_tensors="pt"
   )
   ```

2. **Streamer Setup**: Create `TextIteratorStreamer` with tokenizer [web_demo_mm.py:229]()
   - `timeout=20.0`: Wait up to 20 seconds for tokens
   - `skip_prompt=True`: Don't repeat input in output
   - `skip_special_tokens=True`: Filter special tokens

3. **Thread-Based Generation**: Run model.generate() in separate thread [web_demo_mm.py:232-234]()
   - Prevents blocking the Gradio event loop
   - Allows real-time streaming updates

4. **Token Accumulation**: Iterate over streamer and yield partial responses [web_demo_mm.py:236-239]()

**Sources:** [web_demo_mm.py:219-239]()

### vLLM Inference Flow

The vLLM backend uses optimized batching and tensor parallelism:

1. **Input Preparation**: Process vision info and prepare multimodal data [web_demo_mm.py:178-198]()
   ```python
   text = processor.apply_chat_template(
       messages, tokenize=False, add_generation_prompt=True
   )
   image_inputs, video_inputs, video_kwargs = process_vision_info(
       messages,
       image_patch_size=processor.image_processor.patch_size,
       return_video_kwargs=True,
       return_video_metadata=True
   )
   ```

2. **Multimodal Data Dictionary**: Pack image and video inputs [web_demo_mm.py:188-192]()
   - Separate handling for image and video modalities
   - Video kwargs for temporal processing

3. **Sampling Configuration**: Create `SamplingParams` [web_demo_mm.py:209]()
   - `max_tokens=1024`: Maximum generation length
   - Other parameters use vLLM defaults

4. **Batch Generation**: Process through vLLM engine [web_demo_mm.py:212-217]()
   - Automatic batching and parallelization
   - Optimized memory management

**Sources:** [web_demo_mm.py:178-198](), [web_demo_mm.py:206-217]()

## Gradio Interface Components

The web demo UI is built using `gr.Blocks()` [web_demo_mm.py:330-368]():

### Core Components

| Component | Class | Purpose | Configuration |
|-----------|-------|---------|---------------|
| Header | `gr.Markdown()` | Display logo and title | Qwen3-VL branding [web_demo_mm.py:333-335]() |
| Chatbot | `gr.Chatbot()` | Main conversation display | `height=500`, `label='Qwen3-VL'` [web_demo_mm.py:336]() |
| Input Box | `gr.Textbox()` | Text query input | `lines=2`, `label='Input'` [web_demo_mm.py:338]() |
| Task History | `gr.State([])` | Hidden state for conversation | Stores raw conversation data [web_demo_mm.py:337]() |
| Upload Button | `gr.UploadButton()` | File upload (images/videos) | `file_types=['image', 'video']` [web_demo_mm.py:342]() |
| Submit Button | `gr.Button()` | Trigger inference | Label: '🚀 Submit (发送)' [web_demo_mm.py:343]() |
| Regenerate Button | `gr.Button()` | Retry last response | Label: '🤔️ Regenerate (重试)' [web_demo_mm.py:346]() |
| Clear Button | `gr.Button()` | Reset conversation | Label: '🧹 Clear History (清除历史)' [web_demo_mm.py:347]() |

### Event Bindings

The interface connects UI components to handler functions via `.click()` and `.upload()` methods:

```python
# From web_demo_mm.py:349-354
submit_btn.click(
    add_text, 
    [chatbot, task_history, query],
    [chatbot, task_history]
).then(
    predict, 
    [chatbot, task_history], 
    [chatbot], 
    show_progress=True
)

addfile_btn.upload(
    add_file, 
    [chatbot, task_history, addfile_btn], 
    [chatbot, task_history], 
    show_progress=True
)

regen_btn.click(regenerate, [chatbot, task_history], [chatbot])
empty_bin.click(reset_state, [chatbot, task_history], [chatbot])
```

**Sources:** [web_demo_mm.py:330-368]()

## Text Formatting and Parsing

The `_parse_text()` function [web_demo_mm.py:108-137]() formats model output for HTML display:

**Code Block Detection:**
- Detects triple backtick markdown code blocks [web_demo_mm.py:113]()
- Wraps code in `<pre><code class="language-{lang}">` tags [web_demo_mm.py:117]()
- Properly handles opening/closing pairs [web_demo_mm.py:119]()

**Special Character Escaping:**
- Converts markdown special characters to HTML entities [web_demo_mm.py:123-134]()
- Escapes: `` ` `` → `\``, `<` → `&lt;`, `>` → `&gt;`
- Escapes: `*`, `_`, `-`, `.`, `!`, `(`, `)`, `$`
- Replaces spaces with `&nbsp;` in code blocks [web_demo_mm.py:126]()

The `_remove_image_special()` function [web_demo_mm.py:140-142]() removes model-generated reference tags:
- Strips `<ref>` and `</ref>` tags [web_demo_mm.py:141]()
- Removes bounding box coordinates `<box>...</box>` [web_demo_mm.py:142]()
- Used to clean output for display purposes

**Sources:** [web_demo_mm.py:108-142]()

## Memory Management

The web demo includes memory management utilities:

**Garbage Collection** [web_demo_mm.py:150-154]():
```python
def _gc():
    import gc
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
```

Called by `reset_state()` when user clears conversation history [web_demo_mm.py:324-328]():
- Frees Python object memory with `gc.collect()` [web_demo_mm.py:152]()
- Clears CUDA cache to prevent memory leaks [web_demo_mm.py:154]()
- Essential for long-running demo sessions

**Sources:** [web_demo_mm.py:150-154](), [web_demo_mm.py:324-328]()

## Docker Deployment

The `docker_web_demo.sh` script provides automated Docker deployment [docker/docker_web_demo.sh:1-64]():

### Configuration

| Parameter | Environment Variable | Default Value |
|-----------|---------------------|---------------|
| Image Name | `IMAGE_NAME` | `qwenllm/qwenvl:qwen3vl-cu128` [docker/docker_web_demo.sh:5]() |
| Checkpoint Path | `QWEN_CHECKPOINT_PATH` | `Qwen/Qwen3-VL-235B-A22B-Instruct` [docker/docker_web_demo.sh:6]() |
| Port | `PORT` | 8901 [docker/docker_web_demo.sh:7]() |
| Container Name | `CONTAINER_NAME` | `qwen3vl` [docker/docker_web_demo.sh:8]() |

### Deployment Process

1. **Validation**: Check for `config.json` in checkpoint path [docker/docker_web_demo.sh:46-49]()
2. **Image Pull**: Pull Docker image from registry [docker/docker_web_demo.sh:51-54]()
3. **Container Launch**: Start daemon container with GPU support [docker/docker_web_demo.sh:56-60]()
   - `--gpus all`: Enable all available GPUs
   - `-d`: Run as daemon
   - `--restart always`: Auto-restart on failure
   - Volume mount: Bind checkpoint directory to container
   - Port mapping: Map container port 80 to host port
4. **Service Start**: Execute `web_demo_mm.py` inside container [docker/docker_web_demo.sh:60]()

### Volume Mounting

The script uses bind mounts to share model weights:
```bash
--mount type=bind,source=${QWEN_CHECKPOINT_PATH},target=/data/shared/Qwen/checkpoint
```

This approach:
- Avoids copying large model files into container
- Allows updating models without rebuilding images
- Shares checkpoints across multiple containers

**Sources:** [docker/docker_web_demo.sh:1-64]()

## Customization and Extension

### Adjusting Generation Parameters

**For HuggingFace Backend:**
Modify `gen_kwargs` in the inference section [web_demo_mm.py:232]():
```python
gen_kwargs = {
    'max_new_tokens': 1024,  # Increase for longer responses
    'temperature': 0.7,      # Add sampling temperature
    'top_p': 0.9,           # Add nucleus sampling
    'streamer': streamer,
    **inputs
}
```

**For vLLM Backend:**
Modify `SamplingParams` [web_demo_mm.py:209]():
```python
sampling_params = SamplingParams(
    max_tokens=1024,
    temperature=0.7,
    top_p=0.9,
    repetition_penalty=1.1
)
```

**Sources:** [web_demo_mm.py:209](), [web_demo_mm.py:232]()

## Troubleshooting

### Common Issues

**vLLM Backend Not Available:**
- Error: `"Warning: vLLM not available..."` [web_demo_mm.py:21]()
- Solution: Install vLLM and qwen-vl-utils:
  ```bash
  pip install vllm qwen-vl-utils
  ```

**Out of Memory (OOM):**
- **For vLLM:** Reduce `--gpu-memory-utilization` (default 0.70) [web_demo_mm.py:53-56]()
- **For HF:** Use `--cpu-only` flag or smaller model variant [web_demo_mm.py:32]()
- Clear GPU cache with demo restart [web_demo_mm.py:150-154]()

**Port Already in Use:**
- Error: `OSError: [Errno 48] Address already in use`
- Solution: Change port with `--server-port`:
  ```bash
  python web_demo_mm.py --server-port 8080
  ```

**Sources:** [web_demo_mm.py:15-21](), [web_demo_mm.py:53-56]()

---

# Page: vLLM Server Deployment

# vLLM Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



## Purpose and Scope

This document covers the deployment and usage of **vLLM Server** for high-performance inference with Qwen3-VL models. vLLM provides production-grade serving with OpenAI-compatible APIs, optimized for throughput and latency in multi-user scenarios.

**Use this deployment path when:**
- Serving models to multiple concurrent users or applications.
- Requiring high throughput and low latency in production environments.
- Needing OpenAI-compatible API endpoints for easy integration.
- Deploying models with tensor parallelism across multiple GPUs.

**For other deployment options, see:**
- Direct local inference with Transformers: [Local Inference with Transformers](#6.1)
- Interactive web interface: [Web Demo Interface](#6.2)
- Alternative serving framework: [SGLang Server Deployment](#6.4)
- Cloud-based inference: [Cloud API (DashScope)](#6.6)

Sources: [README.md:855-984]()

---

## System Architecture

### High-Level Request Flow

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        OpenAIClient["openai.OpenAI<br/>client"]
        Request["client.chat.completions.create()"]
    end
    
    subgraph vLLMServer["vLLM Server Process"]
        APIEndpoint["/v1/chat/completions<br/>HTTP POST"]
        AsyncEngine["vllm.AsyncLLMEngine"]
        
        subgraph VisionPipeline["Vision Processing"]
            AutoProc["transformers.AutoProcessor<br/>apply_chat_template()"]
            QwenUtils["qwen_vl_utils.process_vision_info()"]
        end
        
        subgraph InferenceBackend["Inference Engine"]
            LLMClass["vllm.LLM"]
            TPWorkers["tensor_parallel_size=N<br/>GPU workers"]
            EPWorkers["enable_expert_parallel<br/>MoE routing"]
            MMEncoder["mm_encoder_tp_mode"]
        end
    end
    
    subgraph ModelWeights["Model Storage"]
        CheckpointDir["model_path/<br/>config.json<br/>*.safetensors"]
    end
    
    OpenAIClient --> Request
    Request -->|"image_url, video_url"| APIEndpoint
    APIEndpoint --> AsyncEngine
    AsyncEngine --> AutoProc
    AutoProc --> QwenUtils
    QwenUtils --> LLMClass
    LLMClass --> TPWorkers
    TPWorkers --> MMEncoder
    TPWorkers --> EPWorkers
    CheckpointDir --> LLMClass
    
    LLMClass -->|"SamplingParams"| AsyncEngine
    AsyncEngine -->|"streaming tokens"| APIEndpoint
    APIEndpoint --> Request
```

**Core Code Entities:**
- **`vllm.LLM`**: Main inference engine class [web_demo_mm.py:77-84](), [README.md:1052-1058]()
- **`vllm.AsyncLLMEngine`**: Async request scheduler for online serving.
- **`vllm.SamplingParams`**: Generation configuration class [web_demo_mm.py:16](), [README.md:1060-1065]()
- **`transformers.AutoProcessor`**: Text and vision tokenization [web_demo_mm.py:13](), [README.md:1050]()
- **`qwen_vl_utils.process_vision_info()`**: Image/video preprocessing function [web_demo_mm.py:17](), [README.md:999-1004]()
- **`openai.OpenAI`**: Client SDK for API access [README.md:901-904]()

**Command-Line Arguments:**
- `--tensor-parallel-size`: GPU count for model parallelism [README.md:878](), [web_demo_mm.py:57-60]()
- `--enable-expert-parallel`: MoE expert distribution [README.md:881]()
- `--mm-encoder-tp-mode`: Vision encoder parallelism (`data`/`replica`) [README.md:880]()
- `--async-scheduling`: Enable async request batching [README.md:882]()

Sources: [README.md:869-895](), [README.md:986-1079](), [web_demo_mm.py:15-22](), [web_demo_mm.py:77-84]()

---

## Installation

### Prerequisites

vLLM Server requires:
- **Python**: 3.8+
- **CUDA**: 12.0+ (for FP8 models on H100+)
- **GPU**: NVIDIA GPUs with sufficient VRAM.
- **vLLM version**: ≥0.11.0

### Install Dependencies

```bash
pip install accelerate
pip install qwen-vl-utils==0.0.14
# Install latest vLLM (>= 0.11.0)
uv pip install -U vllm
```

**Key dependencies:**
- `accelerate`: Device management and distributed training utilities [requirements_web_demo.txt:8](), [docker/Dockerfile-qwen3vl-cu128:11]()
- `qwen-vl-utils==0.0.14`: Vision preprocessing with video backend support [docker/Dockerfile-qwen3vl-cu128:7]()
- `vllm`: High-performance inference engine [docker/Dockerfile-qwen3vl-cu128:2]()

Sources: [README.md:862-867](), [docker/Dockerfile-qwen3vl-cu128:5-11](), [requirements_web_demo.txt:1-12]()

### Docker Deployment

Pre-built Docker images provide streamlined setup with all dependencies:

**Image**: `qwenllm/qwenvl:qwen3vl-cu128` [docker/docker_web_demo.sh:5]()

**Quick Start:**
```bash
docker run --gpus all --ipc=host --network=host --rm \
    --name qwen3vl -it qwenllm/qwenvl:qwen3vl-cu128 bash
```

**Included Dependencies:**
- **Base**: `vllm/vllm-openai:v0.11.0` [docker/Dockerfile-qwen3vl-cu128:2]()
- **vLLM**: v0.11.0+ with OpenAI-compatible server.
- **Transformers**: Latest from git [docker/Dockerfile-qwen3vl-cu128:6]()
- **qwen-vl-utils**: 0.0.14 [docker/Dockerfile-qwen3vl-cu128:7]()
- **torchcodec**: 0.7 (fast video decoding) [docker/Dockerfile-qwen3vl-cu128:8]()
- **Gradio**: 5.49.1 for web demos [docker/Dockerfile-qwen3vl-cu128:9]()
- **accelerate**: Device management [docker/Dockerfile-qwen3vl-cu128:11]()
- **transformers-stream-generator**: Streaming support [docker/Dockerfile-qwen3vl-cu128:10]()

**Web Demo with Docker:**
```bash
# Using docker_web_demo.sh script
bash docker/docker_web_demo.sh -c /path/to/checkpoint --port 8901
```

This script [docker/docker_web_demo.sh:1-64]():
1. Pulls `qwenllm/qwenvl:qwen3vl-cu128` image.
2. Mounts checkpoint directory to `/data/shared/Qwen/checkpoint`.
3. Launches `web_demo_mm.py` with vLLM backend.
4. Exposes web UI on specified port.

Sources: [README.md:1166-1172](), [docker/Dockerfile-qwen3vl-cu128:1-14](), [docker/docker_web_demo.sh:1-64]()

---

## Server Deployment

### Basic Server Launch

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct \
  --host 0.0.0.0 \
  --port 22002
```

This starts an OpenAI-compatible server accessible at `http://0.0.0.0:22002/v1`.

Sources: [README.md:869-895]()

### Production Configuration (FP8 + Multi-GPU)

For efficient deployment on H100/H200 clusters:

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --tensor-parallel-size 8 \
  --mm-encoder-tp-mode data \
  --enable-expert-parallel \
  --async-scheduling \
  --media-io-kwargs '{"video": {"num_frames": -1}}' \
  --host 0.0.0.0 \
  --port 22002
```

**Configuration Parameters:**

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | `8` |
| `--mm-encoder-tp-mode` | Vision encoder parallelism strategy | `data` (data parallel) or `replica` |
| `--enable-expert-parallel` | Enable MoE expert parallelism | Flag (no value) |
| `--async-scheduling` | Asynchronous request scheduling | Flag (no value) |
| `--media-io-kwargs` | Video processing configuration | `'{"video": {"num_frames": -1}}'` |
| `--host` | Server bind address | `0.0.0.0` (all interfaces) |
| `--port` | Server port | `22002` |

**Notes:**
- `--mm-encoder-tp-mode data`: Distributes different images/videos across GPUs (recommended).
- `--enable-expert-parallel`: Required for MoE models (235B-A22B, 30B-A3B variants).
- `"num_frames": -1`: Allows client-side control of video frame sampling.

Sources: [README.md:875-886]()

### Long Context Support (YaRN)

To enable inference beyond 256K tokens (up to 1M context):

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct \
  --rope-scaling '{"rope_type":"yarn","factor":3.0,"original_max_position_embeddings":262144,"mrope_section":[24,20,20],"mrope_interleaved":true}' \
  --max-model-len 1000000
```

**YaRN Configuration:**
- `rope_type`: `"yarn"` (position embedding scaling method).
- `factor`: `2.0` or `3.0` (not 4.0 — Interleaved-MRoPE requires smaller factors).
- `original_max_position_embeddings`: `262144` (native context length).
- `mrope_section`: `[24,20,20]` (temporal, height, width dimensions).
- `mrope_interleaved`: `true`.
- `max-model-len`: Target context length (e.g., `1000000`).

Sources: [README.md:767-794]()

---

## OpenAI-Compatible API

### API Endpoint

Once the server is running, access it via:
- **Base URL**: `http://<host>:<port>/v1`
- **Completions endpoint**: `/v1/chat/completions`

### Client Setup

```python
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",  # vLLM doesn't require authentication by default
    base_url="http://127.0.0.1:22002/v1",
    timeout=3600
)
```

Sources: [README.md:896-904]()

### Image Request Example

```python
import time
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",
    base_url="http://127.0.0.1:22002/v1",
    timeout=3600
)

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://ofasys-multimodal-wlcb-3-toshanghai.oss-accelerate.aliyuncs.com/wpf272043/keepme/image/receipt.png"
                }
            },
            {
                "type": "text",
                "text": "Read all the text in the image."
            }
        ]
    }
]

start = time.time()
response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-235B-A22B-Instruct-FP8",
    messages=messages,
    max_tokens=2048
)
print(f"Response costs: {time.time() - start:.2f}s")
print(f"Generated text: {response.choices[0].message.content}")
```

**Input Format:**
- `type`: `"image_url"` for images.
- `image_url.url`: HTTP/HTTPS URL or local file path.
- Model processes images through vision encoder pipeline.

Sources: [README.md:895-932]()

### Video Request Example

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video_url",
                "video_url": {
                    "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-VL/space_woaudio.mp4"
                }
            },
            {
                "type": "text",
                "text": "How long is this video?"
            }
        ]
    }
]

# Configure video frame sampling via extra_body
response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-235B-A22B-Instruct-FP8",
    messages=messages,
    max_tokens=2048,
    extra_body={"mm_processor_kwargs": {"fps": 2, "do_sample_frames": True}}
)
```

**Video Sampling Control (vLLM-specific):**
- Requires server launch with `--media-io-kwargs '{"video": {"num_frames": -1}}'`.
- `extra_body.mm_processor_kwargs.fps`: Frame sampling rate (default: `2`).
- `extra_body.mm_processor_kwargs.do_sample_frames`: Enable temporal sampling (default: `True`).

**Note:** This `extra_body` feature is currently supported in vLLM, not SGLang.

Sources: [README.md:933-979]()

---

## Offline Inference

vLLM can run locally without a server for batch processing, scripting, or single-request inference.

### Offline Inference Data Flow

```mermaid
graph TB
    subgraph InputPreparation["Input Preparation"]
        MessagesDict["messages: List[Dict]<br/>role, content"]
        ProcessorInit["processor = AutoProcessor.from_pretrained()"]
        
        ApplyTemplate["processor.apply_chat_template()<br/>→ text prompt"]
        ProcessVision["process_vision_info()<br/>→ image_inputs, video_inputs"]
        
        PrepareFunc["prepare_inputs_for_vllm()<br/>→ dict"]
    end
    
    subgraph vLLMEngine["vLLM Inference Engine"]
        LLMInit["llm = LLM(model=path,<br/>tensor_parallel_size=N,<br/>mm_encoder_tp_mode='data',<br/>enable_expert_parallel=True)"]
        
        SamplingInit["sampling_params = SamplingParams(<br/>temperature, max_tokens,<br/>top_k, top_p)"]
        
        Generate["outputs = llm.generate(<br/>inputs, sampling_params)"]
    end
    
    subgraph OutputExtraction["Output Processing"]
        OutputList["outputs: List[RequestOutput]"]
        CompletionOutput["output.outputs[0]<br/>.text"]
    end
    
    MessagesDict --> ProcessorInit
    ProcessorInit --> ApplyTemplate
    MessagesDict --> ProcessVision
    ApplyTemplate --> PrepareFunc
    ProcessVision --> PrepareFunc
    
    PrepareFunc -->|"prompt<br/>multi_modal_data<br/>mm_processor_kwargs"| Generate
    LLMInit --> Generate
    SamplingInit --> Generate
    
    Generate --> OutputList
    OutputList --> CompletionOutput
```

**Function: `prepare_inputs_for_vllm()`**

This helper function [web_demo_mm.py:178-198](), [README.md:996-1017]() converts messages to vLLM format:

```python
def prepare_inputs_for_vllm(messages, processor):
    # Step 1: Generate text prompt
    text = processor.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    
    # Step 2: Process vision inputs
    image_inputs, video_inputs, video_kwargs = process_vision_info(
        messages,
        image_patch_size=processor.image_processor.patch_size,
        return_video_kwargs=True,
        return_video_metadata=True
    )
    
    # Step 3: Construct multi_modal_data dict
    mm_data = {}
    if image_inputs is not None:
        mm_data['image'] = image_inputs
    if video_inputs is not None:
        mm_data['video'] = video_inputs
    
    return {
        'prompt': text,
        'multi_modal_data': mm_data,
        'mm_processor_kwargs': video_kwargs
    }
```

**Returns:**
- `prompt`: String with chat template applied [web_demo_mm.py:180]().
- `multi_modal_data`: Dict with `'image'` and/or `'video'` keys [web_demo_mm.py:192-195]().
- `mm_processor_kwargs`: Video metadata (fps, timestamps) [web_demo_mm.py:181-186]().

Sources: [README.md:986-1079](), [README.md:996-1017](), [web_demo_mm.py:178-198]()

### Offline Inference Script

```python
import torch
from qwen_vl_utils import process_vision_info
from transformers import AutoProcessor
from vllm import LLM, SamplingParams
import os

os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'

def prepare_inputs_for_vllm(messages, processor):
    """Convert messages to vLLM input format."""
    text = processor.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    
    # Process vision inputs
    image_inputs, video_inputs, video_kwargs = process_vision_info(
        messages,
        image_patch_size=processor.image_processor.patch_size,
        return_video_kwargs=True,
        return_video_metadata=True
    )
    
    mm_data = {}
    if image_inputs is not None:
        mm_data['image'] = image_inputs
    if video_inputs is not None:
        mm_data['video'] = video_inputs
    
    return {
        'prompt': text,
        'multi_modal_data': mm_data,
        'mm_processor_kwargs': video_kwargs
    }

# Initialize model and processor
checkpoint_path = "Qwen/Qwen3-VL-235B-A22B-Instruct-FP8"
processor = AutoProcessor.from_pretrained(checkpoint_path)

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://example.com/receipt.png",
            },
            {"type": "text", "text": "Read all the text in the image."},
        ],
    }
]

# Prepare inputs
inputs = [prepare_inputs_for_vllm(messages, processor)]

# Initialize vLLM engine
llm = LLM(
    model=checkpoint_path,
    mm_encoder_tp_mode="data",
    enable_expert_parallel=True,
    tensor_parallel_size=torch.cuda.device_count(),
    seed=0
)

# Configure sampling
sampling_params = SamplingParams(
    temperature=0,
    max_tokens=1024,
    top_k=-1,
    stop_token_ids=[],
)

# Generate outputs
outputs = llm.generate(inputs, sampling_params=sampling_params)
for output in outputs:
    generated_text = output.outputs[0].text
    print(f"Generated text: {generated_text}")
```

**Key Functions:**
- `prepare_inputs_for_vllm()`: Converts messages to vLLM format [README.md:996-1017](), [web_demo_mm.py:178-198]().
- `AutoProcessor.apply_chat_template()`: Generates prompt text [README.md:997](), [web_demo_mm.py:180]().
- `process_vision_info()`: Extracts and processes images/videos [README.md:999-1004](), [web_demo_mm.py:181]().
- `LLM()`: Initializes inference engine [README.md:1052-1058](), [web_demo_mm.py:77-84]().
- `llm.generate()`: Runs inference [README.md:1073]().

Sources: [README.md:986-1079](), [web_demo_mm.py:66-105]()

### Sampling Parameters

```python
sampling_params = SamplingParams(
    temperature=0,      # Greedy decoding
    max_tokens=1024,    # Maximum generation length
    top_k=-1,           # Disable top-k sampling
    stop_token_ids=[],  # Custom stop tokens
)
```

**Common parameters:**
- `temperature`: Controls randomness (0 = greedy, higher = more random).
- `max_tokens`: Maximum number of tokens to generate.
- `top_k`: Top-k sampling (-1 to disable).
- `top_p`: Nucleus sampling probability.
- `repetition_penalty`: Penalty for repeated tokens.
- `presence_penalty`: Penalty for token presence.

Sources: [README.md:1060-1065](), [web_demo_mm.py:16]()

---

## Advanced Configuration

### Tensor Parallelism Modes

```mermaid
graph LR
    subgraph "mm_encoder_tp_mode Options"
        DATA["data mode<br/>(Recommended)"]
        REPLICA["replica mode"]
    end
    
    subgraph "Data Mode Behavior"
        IMG1["Image 1"] --> GPU1["GPU 1"]
        IMG2["Image 2"] --> GPU2["GPU 2"]
        IMG3["Image 3"] --> GPU3["GPU 3"]
    end
    
    subgraph "Replica Mode Behavior"
        IMG_SHARED["All Images"] --> GPU1R["GPU 1"]
        IMG_SHARED --> GPU2R["GPU 2"]
        IMG_SHARED --> GPU3R["GPU 3"]
    end
    
    DATA -.->|"Distributes inputs"| GPU1
    REPLICA -.->|"Replicates inputs"| GPU1R
```

**Mode Comparison:**

| Mode | Description | Use Case |
|------|-------------|----------|
| `data` | Distributes different images/videos across GPUs | Multi-image batches, higher throughput |
| `replica` | Replicates all inputs on each GPU | Single image, lower latency |

**Recommendation:** Use `data` mode for production serving with multiple concurrent requests.

Sources: [README.md:880]()

### Expert Parallelism (MoE Models)

For MoE architectures (235B-A22B, 30B-A3B):

```bash
vllm serve Qwen/Qwen3-VL-235B-A22B-Instruct-FP8 \
  --enable-expert-parallel
```

This flag enables:
- Parallel execution of different experts across GPUs.
- Reduced memory footprint per GPU.
- Required for MoE model variants.

Sources: [README.md:881]()

### Environment Variables

```bash
# Required for vLLM offline inference
export VLLM_WORKER_MULTIPROC_METHOD='spawn'
```

This prevents multiprocessing issues in certain CUDA environments.

Sources: [README.md:994](), [web_demo_mm.py:71]()

---

## Performance Optimization

### Hardware-Specific Recommendations

| GPU Type | Recommended Configuration |
|----------|---------------------------|
| **H100/H200** | FP8 quantization, TP=8, expert parallel, async scheduling |
| **A100 (80GB)** | BF16, TP=4-8, consider FP8 if available |
| **A100 (40GB)** | BF16/FP16, TP=2-4, use quantized models |

### Memory Optimization

**For large models (235B-A22B):**
- Use FP8 quantized checkpoints (`-FP8` suffix models).
- Increase tensor parallelism to distribute memory.
- Enable expert parallelism for MoE variants.

**For smaller models (2B-32B):**
- Single GPU deployment often sufficient.
- BF16 recommended for balance of speed and quality.

Sources: [README.md:875-886](), [README.md:1052-1058](), [web_demo_mm.py:53-56]()

### Evaluation Hyperparameters

vLLM is the official runtime for benchmark evaluation. Recommended settings:

**Instruct models:**
```python
greedy = False
seed = 3407
top_p = 0.8
top_k = 20
temperature = 0.7
repetition_penalty = 1.0
presence_penalty = 1.5
out_seq_length = 32768
```

**Thinking models:**
```python
greedy = False
seed = 1234
top_p = 0.95
top_k = 20
repetition_penalty = 1.0
presence_penalty = 0.0
temperature = 0.6
out_seq_length = 40960
```

Sources: [README.md:1134-1163]()

---

## Web Demo Integration

The `web_demo_mm.py` script [web_demo_mm.py:1-379]() supports vLLM as a backend, providing a Gradio-based UI with high-throughput inference.

### Backend Selection

**Command-Line Argument:**
```bash
python web_demo_mm.py \
    -c Qwen/Qwen3-VL-235B-A22B-Instruct \
    --backend vllm \
    --tensor-parallel-size 8 \
    --gpu-memory-utilization 0.70
```

**Backend Options:** [web_demo_mm.py:48-52]()
- `--backend hf`: HuggingFace Transformers (default for CPU/single-GPU).
- `--backend vllm`: vLLM engine (recommended for multi-GPU production).

**vLLM-Specific Arguments:** [web_demo_mm.py:53-60]()
- `--gpu-memory-utilization`: GPU memory fraction (default: `0.70`).
- `--tensor-parallel-size`: GPU count (default: auto-detect).

### Code Flow: vLLM Backend Loading

```mermaid
graph TB
    ArgParse["_get_args()<br/>backend='vllm'"]
    LoadFunc["_load_model_processor()"]
    
    subgraph VLLMInit["vLLM Initialization"]
        EnvSet["os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'"]
        TPSize["tensor_parallel_size = args.tensor_parallel_size or<br/>torch.cuda.device_count()"]
        LLMCreate["model = LLM(model=checkpoint_path,<br/>trust_remote_code=True,<br/>gpu_memory_utilization=0.70,<br/>tensor_parallel_size=N)"]
        ProcLoad["processor = AutoProcessor.from_pretrained()"]
    end
    
    subgraph GradioUI["Gradio Interface"]
        PredictFn["create_predict_fn()"]
        CallLocal["call_local_model(model, processor, messages, 'vllm')"]
        PrepareVLLM["_prepare_inputs_for_vllm()"]
        Generate["model.generate(inputs, sampling_params)"]
    end
    
    ArgParse --> LoadFunc
    LoadFunc --> EnvSet
    EnvSet --> TPSize
    TPSize --> LLMCreate
    LLMCreate --> ProcLoad
    ProcLoad -->|"return model, processor, 'vllm'"| PredictFn
    
    PredictFn --> CallLocal
    CallLocal --> PrepareVLLM
    PrepareVLLM --> Generate
```

**Key Functions:**

1. **`_load_model_processor(args)`** [web_demo_mm.py:66-105]()
   - Checks `args.backend == 'vllm'`.
   - Initializes `vllm.LLM` with tensor parallelism.
   - Returns `(model, processor, 'vllm')`.

2. **`_prepare_inputs_for_vllm(messages, processor)`** [web_demo_mm.py:178-198]()
   - Calls `processor.apply_chat_template()`.
   - Calls `process_vision_info()` with video metadata.
   - Returns dict with `prompt`, `multi_modal_data`, `mm_processor_kwargs`.

3. **`call_local_model(model, processor, messages, backend)`** [web_demo_mm.py:203-239]()
   - Routes to vLLM or HF based on `backend` parameter.
   - For vLLM: uses `SamplingParams(max_tokens=1024)`.
   - Yields streaming text via `output.outputs[0].text`.

**Environment Variables:**
- `VLLM_WORKER_MULTIPROC_METHOD='spawn'` [web_demo_mm.py:71]() required for CUDA compatibility.

Sources: [web_demo_mm.py:1-379](), [web_demo_mm.py:66-105](), [web_demo_mm.py:178-198]()

---

## Comparison with Alternatives

### vLLM vs. SGLang vs. Transformers

| Feature | vLLM | SGLang | HF Transformers |
|---------|------|--------|-----------------|
| **API Compatibility** | OpenAI-compatible | OpenAI-compatible | Python API only |
| **Video Frame Sampling Control** | ✅ Via `extra_body` | ❌ Not supported | ✅ Via processor |
| **Async Scheduling** | ✅ Built-in | Different implementation | ❌ No async |
| **Tensor Parallelism** | ✅ Native | ✅ Native | Via `accelerate` |
| **Continuous Batching** | ✅ Yes | ✅ Yes | ❌ No |
| **Web Demo Backend** | ✅ Supported [web_demo_mm.py:67-88]() | ❌ Not integrated | ✅ Default [web_demo_mm.py:89-105]() |
| **Official Benchmarks** | ✅ Primary | ✅ Alternative | ❌ Not used |

**When to use vLLM:**
- Production serving with high concurrency.
- Multi-GPU deployment with tensor parallelism.
- OpenAI-compatible API required.
- Official benchmark reproduction.
- Fine-grained video sampling control via API.

**When to use HF Transformers:**
- Local development and prototyping.
- Single-GPU or CPU-only deployment.
- Interactive notebook environments.
- Custom inference logic needed.

**When to consider SGLang:** See [SGLang Server Deployment](#6.4) for alternative serving framework.

Sources: [README.md:869-895](), [README.md:887-894](), [web_demo_mm.py:48-105]()

---

## Troubleshooting

### Common Issues

**Issue: CUDA out of memory**
- **Solution 1**: Increase `--tensor-parallel-size` to distribute model across more GPUs.
- **Solution 2**: Use FP8 quantized models (e.g., `Qwen3-VL-235B-A22B-Instruct-FP8`).
- **Solution 3**: Reduce `--gpu-memory-utilization` (default: `0.90`).
- **Solution 4**: Use smaller `max_tokens` in `SamplingParams`.

**Issue: Multiprocessing errors**
```python
# Set environment variable before importing vllm
import os
os.environ['VLLM_WORKER_MULTIPROC_METHOD'] = 'spawn'
```
Required for: [README.md:994](), [web_demo_mm.py:71]()

**Issue: Video decoding hangs**
- Ensure `qwen-vl-utils[decord]` installed or use `torchcodec`.
- Check video backend: `FORCE_QWENVL_VIDEO_READER` environment variable.
- See [Vision Processing Pipeline](#4.1) for backend setup.

**Issue: Model not found / checkpoint loading fails**
- Verify `config.json` exists in model directory.
- Check Hugging Face cache: `~/.cache/huggingface/hub/`.
- Ensure model name matches exactly (case-sensitive).

**Issue: Web demo crashes with vLLM backend**
- Check `VLLM_AVAILABLE` import [web_demo_mm.py:18-21]().
- Install: `pip install vllm qwen-vl-utils`.
- Verify GPU availability: `torch.cuda.is_available()`.

**Issue: Expert parallel errors (MoE models)**
- Add `--enable-expert-parallel` flag.
- Ensure enough GPUs for expert distribution.
- Applies to: `235B-A22B`, `30B-A3B` variants.

**Issue: Video frame sampling not working**
- Server must be launched with: `--media-io-kwargs '{"video": {"num_frames": -1}}'`.
- Client must pass: `extra_body={"mm_processor_kwargs": {"fps": 2}}`.
- Feature only available in vLLM, not SGLang.

Sources: [README.md:994](), [README.md:862-867](), [web_demo_mm.py:15-21](), [web_demo_mm.py:71]()

---

## Related Documentation

- **Installation and Setup**: [Installation and Setup](#2)
- **Vision preprocessing details**: [Vision Processing Pipeline](#4.1)
- **Direct Transformers inference**: [Local Inference with Transformers](#6.1)
- **Alternative serving**: [SGLang Server Deployment](#6.4)
- **Docker deployment**: [Docker Deployment](#6.5)
- **Cloud API alternative**: [Cloud API (DashScope)](#6.6)

---

# Page: SGLang Server Deployment

# SGLang Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)

</details>



This document describes how to deploy Qwen3-VL models using SGLang as an alternative serving backend. SGLang provides efficient model serving with support for tensor parallelism, multimodal inputs, and OpenAI-compatible APIs.

For vLLM-based deployment, see [6.3](). For local inference with Transformers, see [6.1](). For web demo interfaces, see [6.2]().

## Overview

SGLang (Structured Generation Language) is a high-performance serving framework that supports multimodal models including Qwen3-VL. It offers an alternative to vLLM with different optimization strategies and configuration options. Like vLLM, SGLang exposes an OpenAI-compatible REST API for easy integration with existing applications.

**Key Features:**
- OpenAI-compatible API endpoint [README.md:897-903]()
- Tensor parallelism for distributed inference [README.md:894-895]()
- FlashAttention 3 support [README.md:1122-1122]()
- Configurable memory management [README.md:1120-1120]()
- Support for both server and offline inference modes [README.md:888-895](), [README.md:1082-1100]()
- Multimodal input processing (images and videos) [README.md:905-933]()

Sources: [README.md:856-933](), [README.md:1082-1132]()

## SGLang vs vLLM Comparison

| Feature | SGLang | vLLM |
|---------|--------|------|
| Tensor Parallelism | `--tp` parameter [README.md:895-895]() | `--tensor-parallel-size` parameter [README.md:804-804]() |
| Expert Parallelism (MoE) | Not explicitly mentioned | `--enable-expert-parallel` [README.md:805-805]() |
| FP8 Quantization | Requires manual configuration | Native FP8 checkpoint support [README.md:812-815]() |
| Attention Backend | `attention_backend="fa3"` [README.md:1122-1122]() | `mm-encoder-tp-mode` options [README.md:820-820]() |
| Video Frame Sampling | Configured via `process_vision_info` [README.md:1113-1116]() | `--media-io-kwargs` server argument [README.md:836-836]() |
| Memory Configuration | `mem_fraction_static` [README.md:1120-1120]() | Automatic management |
| CUDA Graph | `disable_cuda_graph` option [README.md:1124-1124]() | Automatic optimization |

Sources: [README.md:800-850](), [README.md:856-900](), [README.md:1082-1132]()

## Architecture Overview

```mermaid
graph TB
    subgraph Client["Client Layer"]
        OpenAIClient["OpenAI Client<br/>base_url: http://host:port/v1"]
        DirectCall["Direct Engine Call<br/>sglang.Engine"]
    end
    
    subgraph SGLang["SGLang Server"]
        LaunchServer["sglang.launch_server<br/>Server Entry Point"]
        Engine["Engine Class<br/>Core Inference Engine"]
        MultimodalProc["Multimodal Processing<br/>Image & Video"]
        TPCoordinator["Tensor Parallel<br/>Coordinator"]
    end
    
    subgraph Processing["Input Processing"]
        Processor["AutoProcessor<br/>apply_chat_template"]
        VisionUtils["qwen_vl_utils<br/>process_vision_info"]
        ImageProc["Image Processing<br/>image_patch_size=16"]
        VideoProc["Video Processing<br/>frame sampling"]
    end
    
    subgraph Model["Model Layer"]
        Qwen3VL["Qwen3-VL Model<br/>Dense or MoE"]
        VisionEncoder["Vision Encoder<br/>Parallel Processing"]
        LLM["Language Model<br/>Distributed Layers"]
    end
    
    OpenAIClient --> LaunchServer
    DirectCall --> Engine
    LaunchServer --> Engine
    Engine --> MultimodalProc
    Engine --> TPCoordinator
    
    MultimodalProc --> Processor
    MultimodalProc --> VisionUtils
    VisionUtils --> ImageProc
    VisionUtils --> VideoProc
    
    TPCoordinator --> Qwen3VL
    Qwen3VL --> VisionEncoder
    Qwen3VL --> LLM
```

**Diagram: SGLang Deployment Architecture**

This diagram shows the two primary deployment modes: server mode using `sglang.launch_server` [README.md:888-895]() and offline mode using the `Engine` class directly [README.md:1116-1125](). Both modes leverage the same core inference engine with multimodal processing capabilities.

Sources: [README.md:888-895](), [README.md:1082-1132]()

## Installation

SGLang must be installed separately as it is not included in the default Qwen3-VL dependencies:

```bash
# Install SGLang (check for latest version)
pip install sglang

# Install required dependencies
pip install qwen-vl-utils==0.0.14
pip install accelerate
pip install transformers>=4.57.0
```

**Additional Requirements:**
- CUDA-compatible GPU with sufficient VRAM
- PyTorch with CUDA support
- For FlashAttention 3: compatible GPU architecture [README.md:1122-1122]()

Sources: [README.md:862-868]()

## Server Deployment

### Basic Server Launch

The SGLang server is launched using the `launch_server` module with model path and parallelism configuration:

```bash
python -m sglang.launch_server \
   --model-path Qwen/Qwen3-VL-235B-A22B-Instruct \
   --host 0.0.0.0 \
   --port 22002 \
   --tp 4
```

**Configuration Parameters:**

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--model-path` | HuggingFace model ID or local path | `Qwen/Qwen3-VL-235B-A22B-Instruct` |
| `--host` | Server bind address | `0.0.0.0` (all interfaces) |
| `--port` | Server port | `22002` |
| `--tp` | Tensor parallelism degree | `4` (uses 4 GPUs) |

Sources: [README.md:888-895]()

### Server Configuration Flow

```mermaid
graph LR
    Launch["launch_server<br/>CLI Arguments"]
    
    subgraph Config["Configuration"]
        ModelPath["Model Path<br/>--model-path"]
        Network["Network Settings<br/>--host, --port"]
        Parallel["Parallelism<br/>--tp"]
    end
    
    subgraph Init["Initialization"]
        LoadModel["Load Model Weights<br/>Distributed across GPUs"]
        SetupTP["Setup Tensor Parallel<br/>Communication Groups"]
        InitServer["Initialize HTTP Server<br/>OpenAI-compatible routes"]
    end
    
    subgraph Ready["Ready State"]
        APIEndpoint["/v1/chat/completions<br/>OpenAI API"]
        HealthCheck["/health<br/>Status Check"]
    end
    
    Launch --> ModelPath
    Launch --> Network
    Launch --> Parallel
    
    ModelPath --> LoadModel
    Parallel --> SetupTP
    Network --> InitServer
    
    LoadModel --> APIEndpoint
    SetupTP --> APIEndpoint
    InitServer --> APIEndpoint
    InitServer --> HealthCheck
```

**Diagram: SGLang Server Initialization Flow**

The server initialization process involves loading model weights across GPUs, setting up tensor parallel communication [README.md:895-895](), and exposing OpenAI-compatible API endpoints [README.md:897-903]().

Sources: [README.md:888-895]()

## Client Interaction

### OpenAI-Compatible API

Once the server is running, interact with it using the OpenAI Python client:

```python
from openai import OpenAI

client = OpenAI(
    api_key="EMPTY",
    base_url="http://127.0.0.1:22002/v1",
    timeout=3600
)

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {
                    "url": "https://example.com/image.png"
                }
            },
            {
                "type": "text",
                "text": "Describe this image."
            }
        ]
    }
]

response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-235B-A22B-Instruct",
    messages=messages,
    max_tokens=2048
)

print(response.choices[0].message.content)
```

**API Request Structure:**
- Uses standard OpenAI message format [README.md:897-933]()
- Supports `image_url` and `video_url` content types [README.md:905-933]()
- Returns standard OpenAI completion response [README.md:929-933]()

Sources: [README.md:897-933]()

### Message Format

```mermaid
graph TB
    Request["API Request"]
    
    subgraph MessageArray["messages: List"]
        Message1["Message 1"]
        Message2["Message 2"]
    end
    
    subgraph MessageContent["Message Content"]
        Role["role: user/assistant/system"]
        ContentArray["content: List"]
    end
    
    subgraph ContentTypes["Content Types"]
        TextContent["type: text<br/>text: string"]
        ImageContent["type: image_url<br/>image_url: {url: string}"]
        VideoContent["type: video_url<br/>video_url: {url: string}"]
    end
    
    Request --> MessageArray
    MessageArray --> Message1
    MessageArray --> Message2
    Message1 --> MessageContent
    MessageContent --> Role
    MessageContent --> ContentArray
    ContentArray --> TextContent
    ContentArray --> ImageContent
    ContentArray --> VideoContent
```

**Diagram: OpenAI-Compatible Message Structure**

SGLang accepts standard OpenAI message format with multimodal content types including text, images, and videos [README.md:905-933]().

Sources: [README.md:897-933](), [README.md:935-980]()

## Offline Inference

### Using the Engine Class

For offline batch inference without running a server, use the `Engine` class directly:

```python
from sglang import Engine
from qwen_vl_utils import process_vision_info
from transformers import AutoProcessor

# Initialize processor
checkpoint_path = "Qwen/Qwen3-VL-235B-A22B-Instruct"
processor = AutoProcessor.from_pretrained(checkpoint_path)

# Prepare messages
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": "https://example.com/image.png",
            },
            {"type": "text", "text": "Describe the image."},
        ],
    }
]

# Process inputs
text = processor.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

image_inputs, _ = process_vision_info(
    messages, 
    image_patch_size=processor.image_processor.patch_size
)

# Create engine
llm = Engine(
    model_path=checkpoint_path,
    enable_multimodal=True,
    mem_fraction_static=0.8,
    tp_size=4,
    attention_backend="fa3",
    context_length=10240,
    disable_cuda_graph=True,
)

# Generate response
sampling_params = {"max_new_tokens": 1024}
response = llm.generate(
    prompt=text, 
    image_data=image_inputs, 
    sampling_params=sampling_params
)

print(response['text'])
```

Sources: [README.md:1082-1132]()

### Engine Configuration Parameters

| Parameter | Description | Recommended Value |
|-----------|-------------|-------------------|
| `model_path` | Path to model checkpoint | HuggingFace ID or local path [README.md:1117-1117]() |
| `enable_multimodal` | Enable image/video processing | `True` for Qwen3-VL [README.md:1118-1118]() |
| `mem_fraction_static` | GPU memory allocation fraction | `0.8` (80% of GPU memory) [README.md:1120-1120]() |
| `tp_size` | Tensor parallelism degree | Number of GPUs to use [README.md:1121-1121]() |
| `attention_backend` | Attention implementation | `"fa3"` for FlashAttention 3 [README.md:1122-1122]() |
| `context_length` | Maximum sequence length | `10240` or higher [README.md:1123-1123]() |
| `disable_cuda_graph` | Disable CUDA graph optimization | `True` for multimodal models [README.md:1124-1124]() |

**Memory Fraction Configuration:**
- `mem_fraction_static=0.8`: Reserves 80% of GPU memory for model and KV cache [README.md:1120-1120]().
- Remaining 20% for temporary buffers and system operations.
- Adjust based on available VRAM and model size.

Sources: [README.md:1116-1125]()

## Input Processing Pipeline

```mermaid
graph TB
    Messages["Input Messages<br/>List of Dicts"]
    
    subgraph Processing["Preprocessing"]
        ApplyTemplate["processor.apply_chat_template<br/>Convert to prompt string"]
        ProcessVision["process_vision_info<br/>Extract and process media"]
    end
    
    subgraph VisionProcessing["Vision Processing"]
        ImageExtract["Extract Images<br/>URLs, base64, paths"]
        VideoExtract["Extract Videos<br/>URLs, paths"]
        ImageResize["Smart Resize<br/>image_patch_size=16"]
        VideoSample["Frame Sampling<br/>fps or num_frames"]
    end
    
    subgraph EngineInputs["Engine Inputs"]
        PromptText["prompt: str<br/>Formatted text"]
        ImageData["image_data: List<br/>Processed tensors"]
        VideoData["video_data: List<br/>Frame tensors"]
        SamplingParams["sampling_params: Dict<br/>Generation config"]
    end
    
    Messages --> ApplyTemplate
    Messages --> ProcessVision
    
    ProcessVision --> ImageExtract
    ProcessVision --> VideoExtract
    ImageExtract --> ImageResize
    VideoExtract --> VideoSample
    
    ApplyTemplate --> PromptText
    ImageResize --> ImageData
    VideoSample --> VideoData
    
    PromptText --> Engine["Engine.generate"]
    ImageData --> Engine
    VideoData --> Engine
    SamplingParams --> Engine
```

**Diagram: Input Processing Pipeline for SGLang Engine**

The preprocessing pipeline separates text template application from vision processing via `process_vision_info` [README.md:1113-1116](), allowing independent configuration of each modality.

Sources: [README.md:1108-1116]()

## Advanced Configuration

### Tensor Parallelism

Tensor parallelism distributes model layers across multiple GPUs:

**Server Mode:**
```bash
python -m sglang.launch_server \
   --model-path Qwen/Qwen3-VL-235B-A22B-Instruct \
   --tp 8  # Use 8 GPUs
```

**Offline Mode:**
```python
llm = Engine(
    model_path=checkpoint_path,
    tp_size=8,  # Use 8 GPUs
    # ... other parameters
)
```

Sources: [README.md:888-895](), [README.md:1121-1121]()

### Attention Backend Selection

SGLang supports multiple attention implementations [README.md:1122-1122]():

| Backend | Description | Use Case |
|---------|-------------|----------|
| `"fa3"` | FlashAttention 3 | Latest GPUs (H100+), highest performance |
| `"fa2"` | FlashAttention 2 | Wider GPU support (A100, A6000) |
| `"torch"` | PyTorch native | Fallback for compatibility |

Sources: [README.md:1122-1122]()

### Context Length Configuration

Configure maximum sequence length based on available memory:

```python
llm = Engine(
    model_path=checkpoint_path,
    context_length=32768,  # Support up to 32K tokens
    # ... other parameters
)
```

Sources: [README.md:1123-1123]()

### CUDA Graph Optimization

CUDA graphs reduce kernel launch overhead but may conflict with dynamic multimodal inputs:

```python
llm = Engine(
    model_path=checkpoint_path,
    disable_cuda_graph=True,  # Required for multimodal models
    # ... other parameters
)
```

Sources: [README.md:1124-1124]()

## Video Processing

### Server-Based Video Processing

When using SGLang server, video processing is handled during input preprocessing:

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "video_url",
                "video_url": {
                    "url": "https://example.com/video.mp4"
                }
            },
            {
                "type": "text",
                "text": "Describe this video."
            }
        ]
    }
]

# No additional video configuration in server mode
response = client.chat.completions.create(
    model="Qwen/Qwen3-VL-235B-A22B-Instruct",
    messages=messages,
    max_tokens=2048
)
```

Sources: [README.md:935-980]()

### Offline Video Processing

For offline inference, explicitly control video sampling using `process_vision_info` [README.md:1113-1116]():

```python
from qwen_vl_utils import process_vision_info

# Video processing with explicit parameters
image_inputs, video_inputs, video_kwargs = process_vision_info(
    messages, 
    image_patch_size=16,
    return_video_kwargs=True,
    return_video_metadata=True
)
```

Sources: [README.md:1108-1116]()

## Integration with Docker

SGLang can be deployed in Docker containers for portable deployment. The project provides a Dockerfile for Qwen3-VL which includes necessary dependencies [docker/Dockerfile-qwen3vl-cu128:1-14]().

**Docker Run Command:**
```bash
docker run --gpus all \
    --ipc=host \
    --network=host \
    -v /path/to/models:/models \
    -p 22002:22002 \
    qwenllm/qwenvl:qwen3vl-cu128 \
    python -m sglang.launch_server \
        --model-path /models/Qwen3-VL-235B-A22B-Instruct \
        --host 0.0.0.0 \
        --port 22002 \
        --tp 4
```

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14]()

## Comparison with vLLM

### When to Use SGLang

**Choose SGLang when:**
- Need FlashAttention 3 support [README.md:1122-1122]()
- Prefer explicit memory management (`mem_fraction_static`) [README.md:1120-1120]()
- Want alternative optimization strategies

### When to Use vLLM

**Choose vLLM when:**
- Need FP8 quantization support (native FP8 checkpoints) [README.md:812-815]()
- Require expert parallelism for MoE models [README.md:805-805]()
- Want runtime video sampling control (`extra_body` parameters) [README.md:836-836]()

Sources: [README.md:800-850](), [README.md:856-933]()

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



This document covers containerized deployment options for Qwen3-VL models using pre-built Docker images and custom configurations. Docker deployment simplifies the setup process by providing pre-configured environments with all necessary dependencies.

For API-based serving deployment, see [vLLM Server Deployment](#6.3) or [SGLang Server Deployment](#6.4). For interactive web interfaces without containers, see [Web Demo Interface](#6.2).

## Overview

The Qwen3-VL project provides official Docker images that include pre-built environments with CUDA support, Python dependencies, and model serving capabilities. These containers eliminate the need for manual dependency installation and environment configuration.

## Docker Image Architecture

```mermaid
graph TB
    subgraph "Docker Container"
        subgraph "Base Environment"
            A["qwenllm/qwenvl:qwen3vl-cu128"]
            B["CUDA 12.8 Runtime"]
            C["Python Dependencies"]
            D["Transformers Library"]
        end
        
        subgraph "Application Layer"
            E["web_demo_mm.py"]
            F["AutoProcessor"]
            G["AutoModelForImageTextToText"]
        end
        
        subgraph "Backend Options"
            H["HuggingFace Backend"]
            I["vLLM Backend"]
        end
    end
    
    subgraph "Host System"
        J["GPU Drivers"]
        K["Model Checkpoints"]
        L["Docker Engine"]
    end
    
    A --> B
    A --> C
    A --> D
    E --> F
    E --> G
    E --> H
    E --> I
    
    J --> A
    K --> E
    L --> A
```

Sources: [docker/Dockerfile-qwen3vl-cu128:1-14](), [docker/docker_web_demo.sh:5-6]()

## Quick Start

### Basic Container Launch

The simplest way to start a Qwen3-VL container is using the pre-built image:

```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen3vl -it qwenllm/qwenvl:qwen3vl-cu128 bash
```

This command:
- Enables GPU access with `--gpus all`
- Uses host IPC and network for optimal performance
- Removes container on exit with `--rm`
- Provides interactive terminal access

### Container Environment Components

The Dockerfile for `qwen3vl-cu128` builds upon the `vllm-openai` base to include specific vision-language utilities and web demo dependencies.

```mermaid
graph LR
    subgraph "Container Runtime"
        A["qwenllm/qwenvl:qwen3vl-cu128"]
        A1["CUDA 12.8"]
        A2["Python 3.x"]
        A3["torchcodec 0.7"]
        A4["Transformers (latest)"]
        A5["qwen-vl-utils 0.0.14"]
        A6["vLLM v0.11.0"]
    end
    
    subgraph "Model Loading"
        B["AutoProcessor.from_pretrained"]
        C["AutoModelForImageTextToText.from_pretrained"]
    end
    
    subgraph "Inference Backends"
        D["_load_model_processor"]
        D1["HF Backend"]
        D2["vLLM Backend"]
    end
    
    A --> A1
    A --> A2
    A --> A3
    A --> A4
    A --> A5
    A --> A6
    
    A4 --> B
    A4 --> C
    B --> D
    C --> D
    D --> D1
    D --> D2
```

Sources: [docker/Dockerfile-qwen3vl-cu128:2-11](), [web_demo_mm.py:66-105]()

## Web Demo Deployment

### Automated Script Deployment

The repository provides an automated deployment script `docker/docker_web_demo.sh` for web demo containers. It handles image pulling, volume mounting, and starting the Gradio interface.

Key script parameters:
- `IMAGE_NAME`: Docker image (default: `qwenllm/qwenvl:qwen3vl-cu128`) [docker/docker_web_demo.sh:5]()
- `QWEN_CHECKPOINT_PATH`: Local path to model files [docker/docker_web_demo.sh:6]()
- `PORT`: Host port for web access (default: 8901) [docker/docker_web_demo.sh:7]()
- `CONTAINER_NAME`: Container identifier (default: `qwen3vl`) [docker/docker_web_demo.sh:8]()

Sources: [docker/docker_web_demo.sh:1-64]()

### Container Configuration Flow

The script validates the checkpoint, pulls the image, and runs the container with specific bind mounts.

```mermaid
graph TD
    A["docker_web_demo.sh"] --> B["Validate Checkpoint Path"]
    B --> C["Pull Docker Image"]
    C --> D["Create Container"]
    D --> E["Mount Volumes"]
    E --> F["Configure Ports"]
    F --> G["Start web_demo_mm.py"]
    
    subgraph "Volume Mounts"
        H["/var/run/docker.sock"]
        I["${QWEN_CHECKPOINT_PATH}:/data/shared/Qwen/checkpoint"]
    end
    
    subgraph "Network Configuration"
        J["Host Port: ${PORT}"]
        K["Container Port: 80"]
    end
    
    E --> H
    E --> I
    F --> J
    F --> K
    
    G --> L["Gradio Web Interface"]
    L --> M["Model Inference"]
```

Sources: [docker/docker_web_demo.sh:46-60]()

## Model Backend Configuration

### Backend Selection Options

The web demo supports multiple inference backends within the container:

| Backend | Configuration | Use Case |
|---------|---------------|----------|
| `hf` | HuggingFace Transformers | Single GPU, development, debugging |
| `vllm` | vLLM Engine | Multi-GPU, high throughput production |

Backend selection is controlled via the `--backend` parameter when launching `web_demo_mm.py`. [web_demo_mm.py:48-52]()

### vLLM Backend Configuration

When using the `vllm` backend, the system initializes the `LLM` engine with tensor parallelism and memory utilization settings.

```mermaid
graph TB
    subgraph "vLLM Configuration"
        A["_load_model_processor"] --> B["Check VLLM_AVAILABLE"]
        B --> C["Set Environment Variables"]
        C --> D["Configure Tensor Parallelism"]
        D --> E["Initialize LLM Engine"]
        
        C1["VLLM_WORKER_MULTIPROC_METHOD = 'spawn'"]
        D1["tensor_parallel_size = torch.cuda.device_count()"]
        
        E1["LLM Parameters"]
        E2["trust_remote_code=True"]
        E3["gpu_memory_utilization=0.70"]
        E4["enforce_eager=False"]
    end
    
    C --> C1
    D --> D1
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

Sources: [web_demo_mm.py:67-84]()

## Volume and Network Configuration

### Required Volume Mounts

The container requires specific volume mounts for proper operation as defined in the deployment script:

| Host Path | Container Path | Purpose |
|-----------|----------------|---------|
| `${QWEN_CHECKPOINT_PATH}` | `/data/shared/Qwen/checkpoint` | Direct access to model weights |
| `/var/run/docker.sock` | `/var/run/docker.sock` | Docker daemon access for container management |

Sources: [docker/docker_web_demo.sh:57-58]()

### Network Configuration

The container uses the following network setup:
- Host port mapping: `${PORT}:80`
- Server binding: `0.0.0.0:80` (inside container)
- Gradio interface accessible at `http://localhost:${PORT}`

Sources: [docker/docker_web_demo.sh:57-60]()

## Gradio Interface Components

The `web_demo_mm.py` script serves as the entry point within the container, providing a Gradio-based interface.

```mermaid
graph TB
    subgraph "Gradio Interface"
        A["gr.Blocks"] --> B["Chatbot Component"]
        A --> C["File Upload"]
        A --> D["Text Input"]
        A --> E["Control Buttons"]
        
        B1["gr.Chatbot"]
        C1["gr.UploadButton"]
        D1["gr.Textbox"]
        E1["Submit/Regenerate/Clear"]
    end
    
    subgraph "Backend Processing"
        F["predict"] --> G["_transform_messages"]
        G --> H["call_local_model"]
        H --> I["Backend Router"]
        I --> J["HF/vLLM Inference"]
    end
    
    subgraph "Input Processing"
        K["add_text"]
        L["add_file"]
        M["_is_video_file"]
    end
    
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    
    E1 --> F
    C1 --> L
    D1 --> K
    L --> M
```

Sources: [web_demo_mm.py:145-147](), [web_demo_mm.py:157-175](), [web_demo_mm.py:330-368]()

## Advanced Configuration Options

### GPU Memory Management

Container GPU utilization for vLLM can be controlled through the `--gpu-memory-utilization` parameter:

```bash
python web_demo_mm.py --backend vllm --gpu-memory-utilization 0.70
```

Sources: [web_demo_mm.py:53-56]()

### Tensor Parallelism

For multi-GPU setups, tensor parallelism is automatically configured to use all available GPUs if not specified:

```python
if tensor_parallel_size is None:
    tensor_parallel_size = torch.cuda.device_count()
```

Sources: [web_demo_mm.py:72-74]()

### Flash Attention Support

The container environment includes `flash-attn` support which can be enabled for the HuggingFace backend:

```bash
python web_demo_mm.py --backend hf --flash-attn2
```

This triggers the `attn_implementation='flash_attention_2'` parameter during model loading. [web_demo_mm.py:96-100]()

Sources: [web_demo_mm.py:34-37](), [web_demo_mm.py:96-100]()

---

# Page: Cloud API (DashScope)

# Cloud API (DashScope)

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



This page documents the DashScope cloud API service for running Qwen3-VL models without local infrastructure. DashScope provides fully managed inference through an OpenAI-compatible REST API, enabling developers to access Qwen3-VL's vision-language capabilities without downloading models or managing GPU resources.

For local inference deployment, see [Local Inference with Transformers](#6.1). For high-performance self-hosted serving, see [vLLM Server Deployment](#6.3) and [SGLang Server Deployment](#6.4).

## Overview

DashScope is Alibaba Cloud's managed inference service that hosts Qwen3-VL models and exposes them via a REST API. The service handles model loading, GPU allocation, scaling, and optimization automatically, allowing developers to focus on application logic rather than infrastructure management.

**Key Features:**
- OpenAI-compatible chat completions API [cookbooks/ocr.ipynb:101]()
- No local model downloads or GPU requirements
- Support for all Qwen3-VL model variants [README.md:62-66]()
- Built-in image processing and encoding [cookbooks/ocr.ipynb:198-200]()
- Configurable pixel budgets for image/video inputs [README.md:351-354]()
- Automatic scaling and load balancing

**DashScope API Architecture**

```mermaid
graph TB
    subgraph "Client Application"
        APP["Application Code"]
        BASE64["encode_image()"]
        APIKEY["DASHSCOPE_API_KEY"]
    end
    
    subgraph "OpenAI Client SDK"
        CLIENT["OpenAI() client"]
        MSGS["messages array"]
        PARAMS["Request Parameters"]
    end
    
    subgraph "DashScope Service"
        ENDPOINT["dashscope-intl.aliyuncs.com/compatible-mode/v1"]
        AUTH["Authentication Layer"]
        ROUTER["Model Router"]
        INFERENCE["Inference Engine"]
    end
    
    subgraph "Model Backends"
        Q235B["qwen3-vl-235b-a22b-instruct"]
        Q30A3B["qwen3-vl-30b-a3b-instruct"]
        OTHER["Other Model Variants"]
    end
    
    APP --> BASE64
    APP --> APIKEY
    BASE64 --> CLIENT
    APIKEY --> CLIENT
    
    CLIENT --> MSGS
    CLIENT --> PARAMS
    MSGS --> ENDPOINT
    PARAMS --> ENDPOINT
    
    ENDPOINT --> AUTH
    AUTH --> ROUTER
    ROUTER --> Q235B
    ROUTER --> Q30A3B
    ROUTER --> OTHER
    
    Q235B --> INFERENCE
    Q30A3B --> INFERENCE
    OTHER --> INFERENCE
    
    INFERENCE -.Response.-> CLIENT
    CLIENT -.Completion.-> APP
```

Sources: [cookbooks/ocr.ipynb:188-240](), [cookbooks/spatial_understanding.ipynb:185-217](), [README.md:11]()

## Authentication and Setup

### API Key Configuration

DashScope requires an API key for authentication. Obtain your key from the Alibaba Cloud console at `https://bailian.console.alibabacloud.com/?apiKey=1` [cookbooks/mobile_agent.ipynb:2]().

**Environment Variable Setup:**

```python
import os
os.environ['DASHSCOPE_API_KEY'] = "your api key"
```

Sources: [cookbooks/mobile_agent.ipynb:2](), [cookbooks/ocr.ipynb:102]()

### Client Initialization

The DashScope API uses the OpenAI Python SDK with a custom base URL pointing to DashScope's OpenAI-compatible endpoint [cookbooks/spatial_understanding.ipynb:188-191]().

**Client Configuration Pattern:**

```mermaid
graph LR
    CONFIG["Configuration Parameters"]
    APIKEY["os.getenv('DASHSCOPE_API_KEY')"]
    BASEURL["base_url: dashscope-intl.aliyuncs.com"]
    CLIENT["OpenAI() client instance"]
    
    CONFIG --> APIKEY
    CONFIG --> BASEURL
    APIKEY --> CLIENT
    BASEURL --> CLIENT
```

The base URL `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` routes requests to DashScope's international endpoint with OpenAI API compatibility [cookbooks/spatial_understanding.ipynb:190]().

Sources: [cookbooks/ocr.ipynb:101](), [cookbooks/spatial_understanding.ipynb:188-191]()

## API Request Structure

### Message Format

DashScope follows the OpenAI chat completions message format with multimodal content arrays [cookbooks/spatial_understanding.ipynb:196-207]():

| Component | Type | Description |
|-----------|------|-------------|
| `role` | string | Message role: "user", "assistant", or "system" |
| `content` | array | Array of content items (text and images) |
| `type` | string | Content item type: "text" or "image_url" |
| `text` | string | Text content (for text items) |
| `image_url` | object | Image URL object (for image items) |
| `url` | string | Base64-encoded image data URI |

**Message Construction Flow:**

```mermaid
graph TB
    subgraph "Input Preparation"
        IMG["image_path"]
        PROMPT["prompt"]
    end
    
    subgraph "Encoding Layer"
        READFILE["open(image_path, 'rb')"]
        B64ENCODE["base64.b64encode()"]
        DATAURI["f'data:image/{format};base64,{base64_image}'"]
    end
    
    subgraph "Message Structure"
        CONTENT["content array"]
        IMGITEM["type: 'image_url'"]
        TXTITEM["type: 'text'"]
        USERMSG["role: 'user'"]
    end
    
    subgraph "API Call"
        MESSAGES["messages list"]
        COMPLETION["client.chat.completions.create()"]
    end
    
    IMG --> READFILE
    READFILE --> B64ENCODE
    B64ENCODE --> DATAURI
    DATAURI --> IMGITEM
    
    PROMPT --> TXTITEM
    
    IMGITEM --> CONTENT
    TXTITEM --> CONTENT
    CONTENT --> USERMSG
    USERMSG --> MESSAGES
    MESSAGES --> COMPLETION
```

Sources: [cookbooks/ocr.ipynb:198-240](), [cookbooks/spatial_understanding.ipynb:180-217]()

### Image Encoding

Images must be base64-encoded and formatted as data URIs with the correct MIME type [cookbooks/spatial_understanding.ipynb:180-182]():

| Image Format | MIME Type | Data URI Prefix |
|--------------|-----------|-----------------|
| JPEG | `image/jpeg` | `data:image/jpeg;base64,` |
| PNG | `image/png` | `data:image/png;base64,` |

The encoding function pattern follows this structure (reference implementation at [cookbooks/spatial_understanding.ipynb:180-182]()):
1. Open image file in binary read mode (`"rb"`)
2. Read file contents
3. Encode to base64 using `base64.b64encode()`
4. Decode to UTF-8 string
5. Prepend appropriate data URI prefix based on extension [cookbooks/spatial_understanding.ipynb:193-206]().

Sources: [cookbooks/ocr.ipynb:198-200](), [cookbooks/spatial_understanding.ipynb:180-182](), [cookbooks/spatial_understanding.ipynb:193-206]()

## Model Selection

### Available Models

DashScope provides access to multiple Qwen3-VL model variants through the `model` parameter [README.md:62-66]():

| Model ID | Description | Use Case |
|----------|-------------|----------|
| `qwen3-vl-235b-a22b-instruct` | Largest MoE variant | Highest accuracy tasks |
| `qwen3-vl-30b-a3b-instruct` | Medium MoE model | Balanced performance |
| `qwen3-vl-32b-instruct` | 32B dense model | High-quality reasoning |
| `qwen3-vl-8b-instruct` | 8B dense model | Fast inference |
| `qwen3-vl-4b-instruct` | 4B dense model | Edge/efficient use cases |
| `qwen3-vl-2b-instruct` | Smallest model | Maximum throughput |

The default model in spatial reasoning cookbook examples is `qwen3-vl-235b-a22b-instruct` [cookbooks/spatial_understanding.ipynb:185]().

Sources: [cookbooks/spatial_understanding.ipynb:185](), [README.md:62-66]()

## Pixel Budget Configuration

### Image Resolution Control

DashScope API supports pixel budget parameters to control image resolution and token consumption, mirroring the `min_pixels` and `max_pixels` configuration in local inference [README.md:351-354]().

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `min_pixels` | int | Minimum total pixels for image | `3136` (56*56) |
| `max_pixels` | int | Maximum total pixels for image | `12845056` |

These parameters are passed within the `image_url` object to control the server-side `smart_resize` behavior. For Qwen3-VL, the compression ratio is 32, meaning each 32×32 pixel block becomes one visual token [README.md:347-348]().

Sources: [README.md:351-354](), [README.md:347-348]()

## Complete API Call Pattern

The following diagram shows the complete request/response flow combining all components:

```mermaid
sequenceDiagram
    participant App as Application
    participant Enc as encode_image()
    participant Client as OpenAI Client
    participant DS as DashScope API
    participant Model as Qwen3-VL Model
    
    App->>Enc: image_path
    Enc->>Enc: open("rb"), b64encode()
    Enc-->>App: base64_string
    
    App->>App: Build message structure
    Note over App: role: user, content array<br/>type: image_url, type: text
    
    App->>Client: messages, model_id
    Client->>DS: POST /v1/chat/completions
    
    DS->>DS: Validate API Key
    DS->>DS: Process Vision Info
    DS->>Model: Tensors (inputs)
    
    Model->>Model: model.generate()
    Model-->>DS: Generated output_ids
    
    DS-->>Client: JSON response
    Client-->>App: response.choices[0].message.content
```

Sources: [cookbooks/ocr.ipynb:188-240](), [cookbooks/spatial_understanding.ipynb:176-217]()

## Request Parameters

### Inference Configuration

The `client.chat.completions.create()` method accepts standard parameters [cookbooks/spatial_understanding.ipynb:210-216]():

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `model` | string | Model identifier | `"qwen3-vl-235b-a22b-instruct"` |
| `messages` | array | Conversation messages | `messages` |
| `max_tokens` | int | Maximum output tokens | `4096` |
| `stream` | bool | Enable streaming | `False` |

Sources: [cookbooks/spatial_understanding.ipynb:210-216]()

## Response Handling

### Response Structure

The API returns a completion object following OpenAI's response format. Access the generated text via: `response.choices[0].message.content` [cookbooks/spatial_understanding.ipynb:217]().

Sources: [cookbooks/spatial_understanding.ipynb:217]()

## Example Usage Patterns

### OCR Task
The model can extract text and bounding boxes from images via API. The output is typically parsed from Markdown JSON blocks [cookbooks/ocr.ipynb:157-165]().

### Spatial Understanding
Inference via API allows for point and box extraction. Coordinates are normalized to a 0-999 scale [cookbooks/spatial_understanding.ipynb:140-141]().

### Mobile Agent Function Calling
The API supports generating `<tool_call>` blocks for GUI interaction, such as the `mobile_use` tool with `click` actions and `coordinate` arguments [cookbooks/mobile_agent.ipynb:76]().

Sources: [cookbooks/ocr.ipynb:157-165](), [cookbooks/spatial_understanding.ipynb:140-141](), [cookbooks/mobile_agent.ipynb:76]()

## Best Practices

### Optimization Strategies

**Image Preparation:**
- Use JPEG format for photographs to reduce base64 string length [cookbooks/spatial_understanding.ipynb:195]().
- Ensure the MIME type in the data URI matches the actual image format [cookbooks/spatial_understanding.ipynb:203-206]().

**Request Optimization:**
- Use `max_tokens` to limit response length and control costs [cookbooks/spatial_understanding.ipynb:213]().
- Cache base64-encoded images if the same visual context is used across multiple turns.

Sources: [cookbooks/spatial_understanding.ipynb:193-216](), [README.md:338-355]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of fine-tuning Qwen3-VL models on custom multimodal datasets. The fine-tuning framework is contained within the `qwen-vl-finetune/` directory and supports training on images, videos, and grounding tasks using various optimization strategies like DeepSpeed and LoRA.

**Related Pages:**
- For basic model usage without training, see [Quick Start Guide](#3)
- For deployment of fine-tuned models, see [Deployment](#6)
- For evaluation metrics, see [Evaluation Framework](#8.2)

**Detailed Topics in Child Pages:**
- [Fine-tuning Overview](#7.1) — Introduce the fine-tuning framework, supported model variants, parameter-efficient methods (LoRA), and when to fine-tune which components (vision/MLP/LLM).
- [Dataset Preparation](#7.2) — Explain the required dataset format (JSON/JSONL), message structure, how to include images and videos, bounding box annotations, and registering datasets in `data/__init__.py`.
- [Data Processing Pipeline](#7.3) — Document the data processing workflow including `LazySupervisedDataset`, `_build_messages`, `preprocess_qwen_visual`, label generation, data collation, and optional data packing.
- [Position Encoding and RoPE](#7.4) — Explain the 3D RoPE implementation for multimodal data, including temporal, height, and width position IDs.
- [Training Configuration](#7.5) — Document training arguments (`ModelArguments`, `DataArguments`, `TrainingArguments`), learning rate scheduling for different components, LoRA configuration, and DeepSpeed settings.
- [Training Execution](#7.6) — Explain how to launch distributed training with `torchrun`, monitor training progress, and manage checkpoints.
- [Advanced Fine-tuning Topics](#7.7) — Cover advanced topics including Flash Attention integration, custom Trainer modifications, parameter freezing strategies, and MoE-specific considerations.

**Sources:** [qwen-vl-finetune/README.md:1-25]()

---

## Framework Architecture

The fine-tuning framework is designed to handle the complexities of multimodal inputs (images and videos) while providing flexible optimization options for different model sizes, including large Mixture-of-Experts (MoE) variants.

### Directory Structure and Key Components

```mermaid
graph TB
    subgraph "qwen-vl-finetune/"
        subgraph "qwenvl/train/"
            TRAIN_QWEN["train_qwen.py<br/>Main Training Entry"]
            TRAINER["trainer.py<br/>Custom Trainer Class"]
            ARGUMENT["argument.py<br/>Argument Dataclasses"]
        end
        
        subgraph "qwenvl/data/"
            INIT["__init__.py<br/>Dataset Registry"]
            DATA_PROC["data_processor.py<br/>make_supervised_data_module"]
            ROPE2D["rope2d.py<br/>RoPE Implementations"]
        end
        
        subgraph "qwenvl/tools/"
            PACK_DATA["pack_data.py<br/>Bucket Packing"]
            BBOX["process_bbox.ipynb<br/>Grounding Format"]
        end
        
        subgraph "scripts/"
            SFT_SCRIPTS["sft_*.sh<br/>Launch Scripts"]
        end
    end
    
    subgraph "Workflow"
        RAW["Raw Dataset<br/>JSON/JSONL"]
        PREPARED["Prepared Data<br/>Registered in __init__.py"]
        TRAINED["Fine-tuned Model<br/>Checkpoints"]
    end
    
    RAW --> PACK_DATA
    RAW --> BBOX
    
    PACK_DATA --> PREPARED
    BBOX --> PREPARED
    
    PREPARED --> INIT
    INIT --> DATA_PROC
    
    SFT_SCRIPTS --> TRAIN_QWEN
    TRAIN_QWEN --> ARGUMENT
    TRAIN_QWEN --> TRAINER
    TRAIN_QWEN --> DATA_PROC
    
    TRAINER --> TRAINED
    
    style TRAIN_QWEN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TRAINER fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DATA_PROC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [qwen-vl-finetune/README.md:8-25](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:28-42]()

### Training Pipeline Data Flow

This diagram maps the logical training flow to specific code entities in the `qwenvl` package.

```mermaid
graph LR
    subgraph "Data Input"
        JSON["Dataset JSON<br/>image/video paths"]
    end
    
    subgraph "Data Processing"
        REGISTRY["data_dict<br/>in qwenvl.data.__init__"]
        PROC["make_supervised_data_module<br/>in data_processor.py"]
        ROPE["get_rope_index_3<br/>in rope2d.py"]
    end
    
    subgraph "Training Engine"
        ARGS["ModelArguments<br/>in argument.py"]
        TRAIN_FUNC["train()<br/>in train_qwen.py"]
        TRAINER_CLS["Trainer<br/>in trainer.py"]
    end
    
    subgraph "Model Components"
        VISION["model.visual<br/>tune_mm_vision"]
        MLP["model.visual.merger<br/>tune_mm_mlp"]
        LLM["model.language_model<br/>tune_mm_llm"]
    end
    
    JSON --> REGISTRY
    REGISTRY --> PROC
    PROC --> ROPE
    
    ARGS --> TRAIN_FUNC
    PROC --> TRAIN_FUNC
    TRAIN_FUNC --> TRAINER_CLS
    
    TRAINER_CLS --> VISION
    TRAINER_CLS --> MLP
    TRAINER_CLS --> LLM
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-46](), [qwen-vl-finetune/qwenvl/data/data_processor.py:19-20]()

---

## Quick Start

### Minimal Training Example

1. **Prepare your dataset** in the required JSON format (see [Dataset Preparation](#7.2)):
```json
{
    "image": "images/cat.jpg",
    "conversations": [
        {"from": "human", "value": "<image>\nWhat is this?"},
        {"from": "gpt", "value": "It is a cat."}
    ]
}
```

2. **Register the dataset** in `qwenvl/data/__init__.py`:
```python
MY_DATASET = {
    "annotation_path": "/path/to/annotations.json",
    "data_path": "/path/to/images/",
}
data_dict = {"my_dataset": MY_DATASET}
```

3. **Launch training** using a provided script or `torchrun`:
```bash
torchrun --nproc_per_node=8 \
    qwenvl/train/train_qwen.py \
    --model_name_or_path Qwen/Qwen2.5-VL-3B-Instruct \
    --dataset_use my_dataset \
    --tune_mm_llm True \
    --output_dir ./output
```

**Sources:** [qwen-vl-finetune/README.md:157-210](), [qwen-vl-finetune/README.md:218-238]()

---

## Core Components

### Configuration Dataclasses
The framework utilizes specialized dataclasses to manage the complexity of multimodal training parameters:

| Dataclass | Source | Key Responsibilities |
|:---|:---|:---|
| `ModelArguments` | [qwenvl/train/argument.py:7-11]() | Selection of base model and toggling gradients for `visual`, `merger` (MLP), and `language_model` components. |
| `DataArguments` | [qwenvl/train/argument.py:14-25]() | Configuration of dataset names, resolution (`max_pixels`), video frame sampling, and data packing/flattening. |
| `TrainingArguments` | [qwenvl/train/argument.py:28-46]() | Standard training hyperparameters plus component-specific learning rates (`vision_tower_lr`, `mm_projector_lr`) and LoRA settings. |

### Component Freezing and Tuning
The `set_model` function in `train_qwen.py` manages which parts of the architecture are updated during training based on `ModelArguments`:
- **Vision Tower**: `model.visual` [qwenvl/train/train_qwen.py:68-73]()
- **Multimodal Projector**: `model.visual.merger` [qwenvl/train/train_qwen.py:75-80]()
- **Language Model**: `model.language_model` and `model.lm_head` [qwenvl/train/train_qwen.py:82-89]()

---

## Optimization Strategies

### Parameter-Efficient Fine-tuning (LoRA)
The framework integrates `peft` to support LoRA, targeting attention layers (`q_proj`, `k_proj`, `v_proj`, `o_proj`) to reduce memory overhead.
- **Implementation**: [qwenvl/train/train_qwen.py:163-178]()
- **Arguments**: `lora_enable`, `lora_r`, `lora_alpha`, `lora_dropout` [qwenvl/train/argument.py:41-45]()

### Mixture-of-Experts (MoE) Considerations
For Qwen3-VL MoE variants (e.g., `Qwen3-VL-30B-A3B-Instruct`), specific configurations are required:
- **Model Loading**: Uses `Qwen3VLMoeForConditionalGeneration` [qwenvl/train/train_qwen.py:104-109]()
- **DeepSpeed**: MoE models currently only support ZeRO-2 optimization [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:9-11]()

### Data Packing and Flattening
To improve training efficiency, the framework supports:
- **Data Flattening**: Concatenating sequences to reduce padding [qwenvl/train/argument.py:16]()
- **Data Packing**: Grouping samples into even length buckets using `tools/pack_data.py` [qwen-vl-finetune/README.md:24]()
- **Attention Patching**: When using flattening or packing, the framework replaces the standard attention class via `replace_qwen2_vl_attention_class` [qwenvl/train/train_qwen.py:141-142]()

---

## Environment and Dependencies
Fine-tuning requires a specific environment to handle Flash Attention 2 and DeepSpeed optimizations.

| Dependency | Version |
|:---|:---|
| `torch` | `2.6.0` |
| `transformers` | `4.57.0.dev0` |
| `deepspeed` | `0.17.1` |
| `flash_attn` | `2.7.4.post1` |
| `peft` | `0.17.1` |

**Sources:** [qwen-vl-finetune/README.md:26-38]()

---

## Next Steps
For detailed implementation details, proceed to the child pages:
- **[Fine-tuning Overview](#7.1)** for a deep dive into the framework logic.
- **[Dataset Preparation](#7.2)** for formatting your data correctly.
- **[Training Configuration](#7.5)** for a full reference of available arguments.

---

# Page: Fine-tuning Overview

# Fine-tuning Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)

</details>



## Purpose and Scope

This page introduces the fine-tuning framework architecture, core components, and training workflow for Qwen-VL models. The framework is located in the `qwen-vl-finetune/` directory and provides a complete pipeline for adapting pretrained Qwen2VL, Qwen2.5VL, and Qwen3VL models (including Dense and MoE variants) to custom multimodal datasets.

**Related pages:**
- For dataset format specification and preparation tools, see [Dataset Preparation (7.2)]()
- For data loading and batch processing internals, see [Data Processing Pipeline (7.3)]()
- For detailed argument configuration, see [Training Configuration (7.5)]()
- For launching training jobs and distributed training, see [Training Execution (7.6)]()
- For LoRA, Flash Attention, and optimization techniques, see [Advanced Fine-tuning Topics (7.7)]()

**Sources:** [qwen-vl-finetune/README.md:1-39](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:1-42]()

---

## Framework Architecture

The fine-tuning framework implements a modular architecture with three primary layers: data preparation, training orchestration, and model optimization.

### Architecture Overview
The diagram below maps system components to their respective code entities.

```mermaid
graph TB
    subgraph "Entry Point"
        SCRIPT["Shell Scripts<br/>(scripts/*.sh)"]
        TORCHRUN["torchrun<br/>Distributed Launcher"]
    end
    
    subgraph "Core Training Module"
        TRAIN_QWEN["train_qwen.py<br/>train() function"]
        PARSER["HfArgumentParser"]
        
        subgraph "Argument Dataclasses"
            MODEL_ARGS["ModelArguments<br/>(argument.py)"]
            DATA_ARGS["DataArguments<br/>(argument.py)"]
            TRAINING_ARGS["TrainingArguments<br/>(argument.py)"]
        end
    end
    
    subgraph "Model Loading"
        MODEL_LOADER["from_pretrained()<br/>(transformers)"]
        PROCESSOR["AutoProcessor<br/>from_pretrained()"]
        SET_MODEL["set_model()<br/>Component Freezing"]
    end
    
    subgraph "Data Pipeline"
        DATA_MODULE["make_supervised_data_module()<br/>(data_processor.py)"]
        DATASET["LazySupervisedDataset"]
        COLLATOR["DataCollator"]
    end
    
    subgraph "Training Engine"
        TRAINER["Trainer<br/>(transformers.Trainer)"]
        DEEPSPEED["DeepSpeed<br/>(zero2.json/zero3.json)"]
        LORA["LoRA<br/>(peft.get_peft_model)"]
    end
    
    subgraph "Model Components"
        VISUAL["model.visual<br/>(Vision Encoder)"]
        MERGER["model.visual.merger<br/>(MLP Projector)"]
        LLM["model.language_model<br/>(LLM)"]
        LM_HEAD["model.lm_head"]
    end
    
    SCRIPT --> TORCHRUN
    TORCHRUN --> TRAIN_QWEN
    
    TRAIN_QWEN --> PARSER
    PARSER --> MODEL_ARGS
    PARSER --> DATA_ARGS
    PARSER --> TRAINING_ARGS
    
    TRAIN_QWEN --> MODEL_LOADER
    TRAIN_QWEN --> PROCESSOR
    MODEL_LOADER --> SET_MODEL
    
    SET_MODEL --> VISUAL
    SET_MODEL --> MERGER
    SET_MODEL --> LLM
    SET_MODEL --> LM_HEAD
    
    TRAIN_QWEN --> DATA_MODULE
    DATA_MODULE --> DATASET
    DATA_MODULE --> COLLATOR
    
    TRAIN_QWEN --> TRAINER
    TRAINER --> DEEPSPEED
    TRAINER --> LORA
    
    TRAINER --> VISUAL
    TRAINER --> MERGER
    TRAINER --> LLM
```

**Component Responsibilities:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `train_qwen.py` | [qwen-vl-finetune/qwenvl/train/train_qwen.py:17-42]() | Main entry point, orchestrates training pipeline |
| `argument.py` | [qwen-vl-finetune/qwenvl/train/argument.py:1-46]() | Defines `ModelArguments`, `DataArguments`, `TrainingArguments` dataclasses |
| `data_processor.py` | [qwen-vl-finetune/qwenvl/data/data_processor.py:1-137]() | Implements `LazySupervisedDataset` and data collation |
| `trainer.py` | [qwen-vl-finetune/qwenvl/train/trainer.py]() | Custom trainer with `replace_qwen2_vl_attention_class` support |
| `data/__init__.py` | [qwen-vl-finetune/qwenvl/data/__init__.py]() | Dataset registry and configuration |
| `rope2d.py` | [qwen-vl-finetune/qwenvl/data/rope2d.py:1-21]() | RoPE implementation for multimodal indexing |

**Sources:** [qwen-vl-finetune/README.md:8-25](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:17-42](), [qwen-vl-finetune/qwenvl/train/argument.py:1-46]()

---

## Training Workflow

The training process follows a sequential pipeline from script invocation to model checkpointing:

```mermaid
graph LR
    subgraph "Phase 1: Initialization"
        A1["Parse Arguments<br/>HfArgumentParser"]
        A2["Detect Model Class<br/>Dense vs MoE"]
        A3["Load Model<br/>from_pretrained()"]
        A4["Load AutoProcessor"]
    end
    
    subgraph "Phase 2: Configuration"
        B1["Configure Freezing<br/>set_model()"]
        B2["Enable Gradient Checkpointing"]
        B3["Apply LoRA (optional)<br/>get_peft_model()"]
        B4["Replace Attention (flatten/packing)"]
    end
    
    subgraph "Phase 3: Data Preparation"
        C1["Initialize Data Module<br/>make_supervised_data_module()"]
        C2["Update Processor Pixels<br/>update_processor_pixels()"]
        C3["Setup DataCollator"]
    end
    
    subgraph "Phase 4: Training"
        D1["Initialize Trainer"]
        D2["Resume from Checkpoint<br/>(if exists)"]
        D3["Execute trainer.train()"]
        D4["Save Model State<br/>safe_save_model_for_hf_trainer()"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> D1
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
```

**Phase Details:**

1.  **Initialization** ([qwen-vl-finetune/qwenvl/train/train_qwen.py:95-139]()):
    - Parse command-line arguments into `ModelArguments`, `DataArguments`, and `TrainingArguments`.
    - Detect model variant based on path string (`qwen3`, `qwen2.5`, `qwen2`).
    - Load appropriate model class (e.g., `Qwen3VLMoeForConditionalGeneration` for MoE).
    - Initialize `AutoProcessor` for vision and text preprocessing.

2.  **Configuration** ([qwen-vl-finetune/qwenvl/train/train_qwen.py:67-180]()):
    - Call `set_model()` to freeze/unfreeze components based on `tune_mm_*` flags.
    - Enable gradient checkpointing via `model.enable_input_require_grads()`.
    - Apply LoRA with `get_peft_model()` if `lora_enable=True`.
    - Replace attention implementation via `replace_qwen2_vl_attention_class()` for data flattening/packing.

3.  **Data Preparation** ([qwen-vl-finetune/qwenvl/train/train_qwen.py:186](), [qwen-vl-finetune/qwenvl/data/data_processor.py:44-137]()):
    - Call `make_supervised_data_module()` with processor and data arguments.
    - Inside, `update_processor_pixels()` dynamically adjusts `min_pixels` and `max_pixels` for both image and video processors based on `DataArguments`.

4.  **Training** ([qwen-vl-finetune/qwenvl/train/train_qwen.py:187-203]()):
    - Initialize HuggingFace `Trainer` with model, args, and data module.
    - Check for existing checkpoints and resume if found.
    - Execute training loop with `trainer.train()`.
    - Save final model using `safe_save_model_for_hf_trainer()` (handles DeepSpeed state dictionary collection).

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-203](), [qwen-vl-finetune/qwenvl/data/data_processor.py:44-137]()

---

## Model Component Selection

The framework provides granular control over which model components are trained via three boolean flags in `ModelArguments`:

```mermaid
graph TB
    subgraph "ModelArguments Flags"
        FLAG_VISION["tune_mm_vision<br/>(default: False)"]
        FLAG_MLP["tune_mm_mlp<br/>(default: False)"]
        FLAG_LLM["tune_mm_llm<br/>(default: False)"]
    end
    
    subgraph "Model Architecture"
        VISUAL["model.visual<br/>Vision Tower<br/>(ViT layers)"]
        MERGER["model.visual.merger<br/>MM Projector<br/>(adapter layers)"]
        LM["model.language_model<br/>Language Model<br/>(transformer layers)"]
        HEAD["model.lm_head<br/>Output Layer"]
    end
    
    subgraph "set_model() Logic"
        SET_FUNC["set_model(model_args, model)"]
    end
    
    FLAG_VISION --> SET_FUNC
    FLAG_MLP --> SET_FUNC
    FLAG_LLM --> SET_FUNC
    
    SET_FUNC -->|"requires_grad = True/False"| VISUAL
    SET_FUNC -->|"requires_grad = True/False"| MERGER
    SET_FUNC -->|"requires_grad = True/False"| LM
    SET_FUNC -->|"requires_grad = True/False"| HEAD
```

**Component Control Matrix:**

| Flag | Component Path | Description | Typical Use Case |
|------|---------------|-------------|------------------|
| `tune_mm_vision` | `model.visual.*` | Vision encoder (ViT) | Domain-specific visual features |
| `tune_mm_mlp` | `model.visual.merger.*` | Multimodal projector | Alignment between vision and language |
| `tune_mm_llm` | `model.language_model.*`<br/>`model.lm_head` | Language model and output head | Task-specific language understanding |

**Implementation Details:**
The `set_model()` function ([qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90]()) iterates through named parameters. If a component's flag is `False`, all its parameters are frozen (`requires_grad = False`).

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-11]()

---

## Supported Model Variants

The framework automatically detects and loads the appropriate model class based on the path string in `ModelArguments.model_name_or_path`:

```mermaid
graph TB
    MODEL_PATH["model_name_or_path<br/>(ModelArguments)"]
    
    subgraph "Detection Logic"
        CHECK1{"Path contains 'qwen3'<br/>AND 'a' in name?"}
        CHECK2{"Path contains 'qwen3'?"}
        CHECK3{"Path contains 'qwen2.5'?"}
        DEFAULT["Default to Qwen2VL"]
    end
    
    subgraph "Model Classes"
        MOE["Qwen3VLMoeForConditionalGeneration"]
        QWEN3["Qwen3VLForConditionalGeneration"]
        QWEN25["Qwen2_5_VLForConditionalGeneration"]
        QWEN2["Qwen2VLForConditionalGeneration"]
    end
    
    subgraph "Model Type Assignment"
        TYPE_QWEN3["data_args.model_type = 'qwen3vl'"]
        TYPE_QWEN25["data_args.model_type = 'qwen2.5vl'"]
        TYPE_QWEN2["data_args.model_type = 'qwen2vl'"]
    end
    
    MODEL_PATH --> CHECK1
    CHECK1 -->|"Yes"| MOE
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| QWEN3
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| QWEN25
    CHECK3 -->|"No"| DEFAULT
    DEFAULT --> QWEN2
    
    MOE --> TYPE_QWEN3
    QWEN3 --> TYPE_QWEN3
    QWEN25 --> TYPE_QWEN25
    QWEN2 --> TYPE_QWEN2
```

**Model Support Table:**

| Model Class | Detection Pattern | Model Type | DeepSpeed ZeRO |
|-------------|------------------|------------|----------------|
| `Qwen3VLMoeForConditionalGeneration` | Path contains `"qwen3"` AND `"a"` | `qwen3vl` | ZeRO-2 only |
| `Qwen3VLForConditionalGeneration` | Path contains `"qwen3"` | `qwen3vl` | ZeRO-2/3 |
| `Qwen2_5_VLForConditionalGeneration` | Path contains `"qwen2.5"` | `qwen2.5vl` | ZeRO-2/3 |
| `Qwen2VLForConditionalGeneration` | Default fallback | `qwen2vl` | ZeRO-2/3 |

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-134](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:9-11]()

---

## Argument Configuration System

The framework uses three dataclass hierarchies for configuration management:

**Key Configuration Categories:**

1.  **Model Selection** ([qwen-vl-finetune/qwenvl/train/argument.py:7-11]()):
    - `model_name_or_path`: HuggingFace model ID or local path.
    - `tune_mm_vision/mlp/llm`: Component training toggles.

2.  **Data Processing** ([qwen-vl-finetune/qwenvl/train/argument.py:14-25]()):
    - `dataset_use`: Comma-separated dataset names with optional sampling rates (e.g., `"dataset1%50,dataset2"`).
    - `data_flatten`: Concatenate batch sequences into single sequence.
    - `data_packing`: Use pre-packed data buckets.
    - `max_pixels`/`min_pixels`: Image resolution constraints (H×W).
    - `video_max_frames`/`video_fps`: Video-specific parameters.

3.  **Training Optimization** ([qwen-vl-finetune/qwenvl/train/argument.py:28-46]()):
    - `mm_projector_lr`/`vision_tower_lr`: Component-specific learning rates.
    - `lora_enable`, `lora_r`, `lora_alpha`, `lora_dropout`: LoRA configuration.
    - `model_max_length`: Maximum sequence length (default 512).

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:1-46](), [qwen-vl-finetune/README.md:236-263]()

---

## Parameter-Efficient Fine-tuning (LoRA)

When `lora_enable=True`, the framework applies PEFT LoRA to the attention projection layers of the LLM ([qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178]()):

```python
lora_config = LoraConfig(
    r=training_args.lora_r or 64,
    lora_alpha=training_args.lora_alpha or 128,
    lora_dropout=training_args.lora_dropout or 0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"], # Qwen attention linear layers
    bias="none",
    task_type=TaskType.CAUSAL_LM,
)
model = get_peft_model(model, lora_config)
```

**Memory Considerations:**
- **MoE Models**: Due to expert parallelism, Qwen3-VL MoE models currently only support DeepSpeed ZeRO-2 ([qwen-vl-finetune/scripts/sft_30a3b_lora.sh:9-11]()).
- **Dense Models**: Support both ZeRO-2 and ZeRO-3 for maximum memory efficiency.

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:9-11](), [qwen-vl-finetune/qwenvl/train/argument.py:41-46]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/demo/images/10095.png](qwen-vl-finetune/demo/images/10095.png)
- [qwen-vl-finetune/demo/images/10149.png](qwen-vl-finetune/demo/images/10149.png)
- [qwen-vl-finetune/demo/single_images.json](qwen-vl-finetune/demo/single_images.json)
- [qwen-vl-finetune/demo/videos/v_TpB_zMG3XBA.mp4](qwen-vl-finetune/demo/videos/v_TpB_zMG3XBA.mp4)
- [qwen-vl-finetune/demo/videos/v_rBMQFpHspmo.mp4](qwen-vl-finetune/demo/videos/v_rBMQFpHspmo.mp4)
- [qwen-vl-finetune/qwenvl/data/__init__.py](qwen-vl-finetune/qwenvl/data/__init__.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)
- [qwen-vl-finetune/tools/pack_data.py](qwen-vl-finetune/tools/pack_data.py)

</details>



This document describes the dataset format requirements and registration process for fine-tuning Qwen3-VL models. Dataset preparation is the first step before training begins. For information about the actual training process, see [Training Execution](#7.6). For details on how the data is processed during training, see [Data Processing Pipeline](#7.3).

## Overview

Fine-tuning Qwen3-VL requires datasets in JSON or JSONL format with a specific conversation structure. Each dataset must be registered in the `data_dict` configuration before use. The system supports images, videos, grounding annotations, and data packing for efficient training.

## Dataset File Format

### Supported File Types

The training framework accepts two file formats:

| Format | Structure | Use Case |
|--------|-----------|----------|
| JSON | Single array of objects | Smaller datasets, packed data |
| JSONL | One JSON object per line | Large datasets, streaming |

Both formats contain the same data structure but differ in serialization. JSONL is preferred for large datasets as it allows line-by-line reading.

**Sources:** [qwen-vl-finetune/README.md:42-70](), [qwen-vl-finetune/tools/pack_data.py:14-31]()

### Required Fields

Each data sample must contain:

```mermaid
graph LR
    Sample["Data Sample"]
    Media["image or video"]
    Conversations["conversations array"]
    From["from field"]
    Value["value field"]
    
    Sample --> Media
    Sample --> Conversations
    Conversations --> From
    Conversations --> Value
    
    From --> Human["'human'"]
    From --> GPT["'gpt'"]
    
    Value --> Text["Text content with<br/>&lt;image&gt; or &lt;video&gt; tags"]
```

**Required Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `image` | string or array | Path(s) to image file(s) |
| `video` | string or array | Path(s) to video file(s) |
| `conversations` | array | List of message objects |
| `conversations[].from` | string | Role: `"human"` or `"gpt"` |
| `conversations[].value` | string | Message content with media tags |

**Note:** Each sample must have either `image` or `video`, but not both.

**Sources:** [qwen-vl-finetune/README.md:44-52]()

## Message Structure and Media Tags

### Conversation Format

The `conversations` array contains alternating human and assistant messages:

```json
{
    "conversations": [
        {
            "from": "human",
            "value": "<image>\nWhat's in this image?"
        },
        {
            "from": "gpt",
            "value": "A red apple on a wooden table"
        }
    ]
}
```

### Media Tags

Special tokens indicate media placement in prompts:

| Tag | Usage | Constraint |
|-----|-------|-----------|
| `<image>` | Single image reference | One tag per image file |
| `<video>` | Single video reference | One tag per video file |

**Important Constraints:**
- Each `<image>` tag must correspond to exactly one image in the `image` field. [qwen-vl-finetune/README.md:211-212]()
- Each `<video>` tag must correspond to exactly one video in the `video` field. [qwen-vl-finetune/README.md:213]()
- Media tags should only appear in human messages, not assistant responses. [qwen-vl-finetune/README.md:214]()
- The number of tags must match the number of media files. [qwen-vl-finetune/README.md:211-214]()

**Sources:** [qwen-vl-finetune/README.md:46-52](), [qwen-vl-finetune/README.md:211-214]()

## Dataset Examples

### Single Image Example
A basic instance containing one image path and a conversation referencing it via the `<image>` tag.

**Sources:** [qwen-vl-finetune/README.md:55-70]()

### Multi-Image Example
Multiple images are provided as a list in the `image` field. The conversation must contain a corresponding number of `<image>` tags.

**Sources:** [qwen-vl-finetune/README.md:72-87]()

### Video Example
Videos are referenced using the `video` field and the `<video>` tag. Sampling and processing parameters are controlled via `DataArguments`.

**Sources:** [qwen-vl-finetune/README.md:89-104]()

### Grounding Example with Bounding Boxes
For grounding tasks, bounding boxes should be provided in the assistant's response, typically in JSON format.

```json
{
    "image": "demo/COCO_train2014_000000580957.jpg",
    "conversations": [
        {
            "from": "human",
            "value": "<image>\nLocate house in this image and output the bbox coordinates in JSON format."
        },
        {
            "from": "gpt",
            "value": "{\n\"bbox_2d\": [135, 114, 1016, 672]\n}"
        }
    ]
}
```

Bounding box format: `[x_min, y_min, x_max, y_max]` in absolute pixel coordinates. [qwen-vl-finetune/README.md:117]()

**Note:** For converting bounding box annotations, refer to the Jupyter notebook provided in the tools directory. [qwen-vl-finetune/README.md:23]()

**Sources:** [qwen-vl-finetune/README.md:106-121](), [qwen-vl-finetune/README.md:23]()

### Packed Data Example
Packed data groups multiple samples into a single training instance (a list of objects) for efficiency.

**Sources:** [qwen-vl-finetune/README.md:123-153](), [qwen-vl-finetune/README.md:24]()

## Dataset Registration

### Data Dictionary Structure

Datasets must be registered in `data_dict` within [qwen-vl-finetune/qwenvl/data/__init__.py]() before they can be referenced in training scripts.

```mermaid
graph TB
    subgraph "data/__init__.py"
        DataDict["data_dict"]
        DatasetName1["'cambrian_737k'"]
        DatasetName2["'mp_doc'"]
        DatasetName3["'your_dataset'"]
        
        Config1["CAMBRIAN_737K"]
        Config2["MP_DOC"]
        Config3["YOUR_DATASET"]
    end
    
    subgraph "Dataset Configuration"
        AnnotPath["annotation_path"]
        DataPath["data_path"]
    end
    
    DataDict --> DatasetName1
    DataDict --> DatasetName2
    DataDict --> DatasetName3
    
    DatasetName1 --> Config1
    DatasetName2 --> Config2
    DatasetName3 --> Config3
    
    Config1 --> AnnotPath
    Config1 --> DataPath
    Config2 --> AnnotPath
    Config2 --> DataPath
    Config3 --> AnnotPath
    Config3 --> DataPath
```

**Sources:** [qwen-vl-finetune/qwenvl/data/__init__.py:1-36](), [qwen-vl-finetune/README.md:163-177]()

### Sampling Rate Control

The framework supports dynamic sampling of datasets by appending a percentage to the dataset name in the configuration.

```python
dataset_names = ["my_dataset%50"]  # Use 50% of the dataset
configs = data_list(dataset_names)
```

The `parse_sampling_rate` function uses regex to extract the percentage. [qwen-vl-finetune/qwenvl/data/__init__.py:38-42]()

```mermaid
graph LR
    Input["'dataset_name%50'"]
    Parse["parse_sampling_rate()"]
    Extract["Regex: r'%(\d+)$'"]
    Rate["sampling_rate = 0.5"]
    CleanName["'dataset_name'"]
    
    Input --> Parse
    Parse --> Extract
    Extract --> Rate
    Extract --> CleanName
    
    Rate --> Config["config dict"]
    CleanName --> Lookup["data_dict lookup"]
    Lookup --> Config
```

**Sources:** [qwen-vl-finetune/README.md:179-184](), [qwen-vl-finetune/qwenvl/data/__init__.py:38-56]()

## Data Arguments for Training

The `DataArguments` class in `argument.py` defines the parameters for media processing and sampling. [qwen-vl-finetune/qwenvl/train/argument.py:14-26]()

```mermaid
graph TB
    subgraph "DataArguments Class (argument.py)"
        DatasetUse["dataset_use: str"]
        DataFlatten["data_flatten: bool"]
        DataPacking["data_packing: bool"]
    end
    
    subgraph "Image Resolution (argument.py)"
        MaxPixels["max_pixels: int"]
        MinPixels["min_pixels: int"]
    end
    
    subgraph "Video Processing (argument.py)"
        VideoMaxFrames["video_max_frames: int"]
        VideoMinFrames["video_min_frames: int"]
        VideoFPS["video_fps: float"]
    end
    
    DatasetUse --> Parse["data_list() in __init__.py"]
    MaxPixels --> SmartResize["smart_resize logic"]
    VideoMaxFrames --> Sampling["Temporal sampling"]
```

**Key Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dataset_use` | `""` | Comma-separated dataset names with optional sampling rates. |
| `data_packing` | `False` | Enables usage of pre-packed data format. |
| `max_pixels` | `28*28*576` | Upper limit for image resolution during resizing. |
| `video_max_frames` | `8` | Maximum frames sampled from a video. |
| `video_fps` | `2` | Sampling frequency for video frames. |

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:14-26](), [qwen-vl-finetune/README.md:273-286]()

## Data Packing (Optional)

### Purpose
Data packing groups multiple short sequences into a single training instance to fill the model's maximum sequence length, reducing computational waste from padding. [qwen-vl-finetune/tools/pack_data.py:106-122]()

### Preprocessing with pack_data.py
The `pack_data.py` tool calculates token counts for text and visual media before applying a bin-packing algorithm.

```mermaid
graph LR
    Original["Original Dataset"]
    Proc["MultimodalProcessor"]
    Calc["calculate_tokens()"]
    BinPack["binpacking.to_constant_volume()"]
    PackedData["Packed JSON Output"]
    
    Original --> Proc
    Proc --> Calc
    Calc --> BinPack
    BinPack --> PackedData
```

**Implementation Details:**
- **Token Counting:** `calculate_tokens` sums text tokens from `tokenizer.apply_chat_template` and visual tokens derived from `image_grid_thw` or `video_grid_thw`. [qwen-vl-finetune/tools/pack_data.py:86-103]()
- **Bin Packing:** `pack_data` uses the `binpacking` library to group indices into constant volume buckets defined by `pack_length`. [qwen-vl-finetune/tools/pack_data.py:106-122]()
- **Multimodal Processing:** The `MultimodalProcessor` class simulates the preprocessing steps (resizing, frame sampling) to determine the exact number of visual tokens. [qwen-vl-finetune/tools/pack_data.py:46-85]()

**Sources:** [qwen-vl-finetune/tools/pack_data.py:1-192](), [qwen-vl-finetune/README.md:24]()

## Data Validation

### Verifying Dataset Completeness
Before training, it is recommended to verify that all referenced media files exist and are valid. The framework provides a verification tool for this purpose. [qwen-vl-finetune/README.md:215]()

**Sources:** [qwen-vl-finetune/README.md:215]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/qwenvl/data/__init__.py](qwen-vl-finetune/qwenvl/data/__init__.py)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/tools/pack_data.py](qwen-vl-finetune/tools/pack_data.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline used during fine-tuning of Qwen-VL models. The pipeline transforms raw multimodal datasets (images, videos, and text) into tokenized, batched inputs suitable for training. This includes dataset loading, message construction, visual preprocessing, label generation, position embedding computation, and batch collation.

For information about dataset annotation formats and preparation tools, see [Dataset Preparation](#7.2). For training execution details, see [Training Configuration](#7.5).

---

## System Overview

The data processing pipeline follows a four-stage architecture:

**Diagram: Data Processing Pipeline Architecture**

```mermaid
graph TB
    subgraph "Stage 1: Dataset Loading"
        REGISTRY["data_list()<br/>qwenvl/data/__init__.py"]
        DATASET["LazySupervisedDataset<br/>data_processor.py:244-519"]
    end
    
    subgraph "Stage 2: Item Processing"
        GETITEM["__getitem__()<br/>:346-388"]
        BUILDMSG["_build_messages()<br/>:140-199"]
        PREPROC["preprocess_qwen_visual()<br/>:202-241"]
    end
    
    subgraph "Stage 3: Position & Labels"
        PROCESSOR["AutoProcessor.apply_chat_template()<br/>:213-214"]
        LABELS["Label Masking Logic<br/>:221-237"]
        ROPE["get_rope_index_*()<br/>rope2d.py"]
    end
    
    subgraph "Stage 4: Batch Collation"
        COLLATOR["DataCollatorForSupervisedDataset<br/>:536-602"]
        FLATCOLLATOR["FlattenedDataCollatorForSupervisedDataset<br/>:606-676"]
    end
    
    REGISTRY --> DATASET
    DATASET --> GETITEM
    GETITEM --> BUILDMSG
    BUILDMSG --> PREPROC
    PREPROC --> PROCESSOR
    PROCESSOR --> LABELS
    LABELS --> ROPE
    ROPE --> COLLATOR
    ROPE --> FLATCOLLATOR
```

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:1-695](), [qwen-vl-finetune/qwenvl/data/__init__.py:1-64]()

---

## Dataset Registry and Loading

### Dataset Configuration

The `data_list` function in `qwenvl/data/__init__.py` manages dataset configurations. Each dataset is registered with annotation paths and data paths.

**Diagram: Dataset Registry System**

```mermaid
graph LR
    subgraph "Dataset Registry"
        DATADICT["data_dict<br/>{dataset_name: config}"]
        CONFIGS["CAMBRIAN_737K<br/>MP_DOC<br/>CLEVR_MC<br/>VIDEOCHATGPT"]
    end
    
    subgraph "data_list() Function"
        PARSE["parse_sampling_rate()<br/>:38-42"]
        LOOKUP["Dictionary Lookup<br/>:50-51"]
        SAMPLE["Apply Sampling Rate<br/>:52"]
    end
    
    subgraph "Output"
        CONFIGLIST["List[Dict]<br/>annotation_path<br/>data_path<br/>sampling_rate"]
    end
    
    CONFIGS --> DATADICT
    DATADICT --> LOOKUP
    PARSE --> LOOKUP
    LOOKUP --> SAMPLE
    SAMPLE --> CONFIGLIST
```

**Dataset Configuration Structure:**

| Field | Description | Example |
|-------|-------------|---------|
| `annotation_path` | Path to JSONL/JSON annotation file | `/path/to/annotations.jsonl` |
| `data_path` | Base directory for media files | `/path/to/images/` |
| `sampling_rate` | Fraction of data to use (optional) | `0.5` (50% sampling) |

**Sampling Rate Syntax:** Dataset names can include a percentage suffix (e.g., `cambrian_737k%50`) to sample only a portion of the data. The `parse_sampling_rate` function extracts this value.

**Sources:** [qwen-vl-finetune/qwenvl/data/__init__.py:1-64](), [qwen-vl-finetune/qwenvl/data/data_processor.py:249-252]()

### LazySupervisedDataset Initialization

The `LazySupervisedDataset` class loads multiple datasets and prepares the processor configuration.

**Key initialization steps:**

1. **Parse dataset names** from `data_args.dataset_use` (comma-separated) [qwen-vl-finetune/qwenvl/data/data_processor.py:252]()
2. **Retrieve configurations** using `data_list()` [qwen-vl-finetune/qwenvl/data/data_processor.py:254]()
3. **Load annotations** from JSONL or JSON files [qwen-vl-finetune/qwenvl/data/data_processor.py:270-276]()
4. **Apply sampling** if specified [qwen-vl-finetune/qwenvl/data/data_processor.py:278-281]()
5. **Add data paths** to each annotation [qwen-vl-finetune/qwenvl/data/data_processor.py:286-290]()
6. **Update processor** parameters for image/video resolution [qwen-vl-finetune/qwenvl/data/data_processor.py:307]()
7. **Select RoPE function** based on model type [qwen-vl-finetune/qwenvl/data/data_processor.py:260-267]()

**Diagram: LazySupervisedDataset Initialization Flow**

```mermaid
graph TB
    INIT["__init__()<br/>:247-309"]
    PARSE["Split dataset_use<br/>by comma"]
    DATALIST["data_list(dataset)<br/>Get configs"]
    
    subgraph "Load Annotations"
        READJSONL["read_jsonl()<br/>:35-37"]
        READJSON["json.load()"]
        SAMPLE["Random Sampling<br/>:278-281"]
    end
    
    ADDPATH["Add data_path<br/>to annotations<br/>:286-290"]
    UPDATEPROC["update_processor_pixels()<br/>:44-137"]
    SELECTROPE["Select get_rope_index_*<br/>:260-267"]
    
    INIT --> PARSE
    PARSE --> DATALIST
    DATALIST --> READJSONL
    DATALIST --> READJSON
    READJSONL --> SAMPLE
    READJSON --> SAMPLE
    SAMPLE --> ADDPATH
    ADDPATH --> UPDATEPROC
    UPDATEPROC --> SELECTROPE
```

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:244-309]()

---

## Processor Configuration

The `update_processor_pixels` function configures the image and video processors with custom resolution parameters.

**Configuration Parameters:**

| Parameter | Target | Description |
|-----------|--------|-------------|
| `min_pixels` | Image Processor | Minimum pixel budget (e.g., `32 * 28 * 28`) |
| `max_pixels` | Image Processor | Maximum pixel budget (e.g., `2048 * 28 * 28`) |
| `video_min_pixels` | Video Processor | Minimum pixels per frame |
| `video_max_pixels` | Video Processor | Maximum pixels per frame |
| `video_min_frames` | Video Processor | Minimum frames to sample |
| `video_max_frames` | Video Processor | Maximum frames to sample |
| `video_fps` | Video Processor | Target FPS for sampling |

The function updates both the processor's direct attributes and the `size` dictionary for backward compatibility [qwen-vl-finetune/qwenvl/data/data_processor.py:57-70]():

```python
ip.min_pixels = data_args.min_pixels
ip.max_pixels = data_args.max_pixels
ip.size["shortest_edge"] = data_args.min_pixels
ip.size["longest_edge"] = data_args.max_pixels
```

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:44-137]()

---

## Message Construction

The `_build_messages` function converts raw annotation format into the structured message format expected by the processor.

**Diagram: Message Construction Pipeline**

```mermaid
graph TB
    ITEM["Raw Annotation Dict<br/>conversations, image, video"]
    
    subgraph "_build_messages()"
        NORMALIZE["Normalize Media Lists<br/>:142-148"]
        BUILDPOOL["Create Media Pools<br/>:151-156"]
        ITERATE["Iterate Conversations<br/>:159"]
        
        subgraph "Per Turn Processing"
            ROLE["Determine Role<br/>user/assistant<br/>:160"]
            SPLIT["Split by Placeholders<br/>re.split(image/video)<br/>:166"]
            REPLACE["Replace with Media Objects<br/>:169-180"]
            ADDTEXT["Add Text Segments<br/>:181-182"]
        end
        
        VALIDATE["Validate Media Consumed<br/>:190-197"]
    end
    
    OUTPUT["List[Dict]<br/>role, content"]
    
    ITEM --> NORMALIZE
    NORMALIZE --> BUILDPOOL
    BUILDPOOL --> ITERATE
    ITERATE --> ROLE
    ROLE --> SPLIT
    SPLIT --> REPLACE
    REPLACE --> ADDTEXT
    ADDTEXT --> VALIDATE
    VALIDATE --> OUTPUT
```

**Input Format Example:**

```json
{
  "image": ["img1.jpg", "img2.jpg"],
  "conversations": [
    {"from": "human", "value": "Describe <image> and <image>"},
    {"from": "gpt", "value": "The images show..."}
  ]
}
```

**Output Format Example:**

```json
[
  {
    "role": "user",
    "content": [
      {"type": "text", "text": "Describe"},
      {"type": "image", "image": "/abs/path/img1.jpg"},
      {"type": "text", "text": "and"},
      {"type": "image", "image": "/abs/path/img2.jpg"}
    ]
  },
  {
    "role": "assistant",
    "content": [
      {"type": "text", "text": "The images show..."}
    ]
  }
]
```

**Key behaviors:**

- **Placeholder matching:** `<image>` and `<video>` tokens are replaced with media objects in order [qwen-vl-finetune/qwenvl/data/data_processor.py:169-180]()
- **Path resolution:** Relative paths are resolved using `_make_abs_paths(base_path, file)` [qwen-vl-finetune/qwenvl/data/data_processor.py:152-155]()
- **Validation:** Raises `ValueError` if placeholders exceed available media or media remains unused [qwen-vl-finetune/qwenvl/data/data_processor.py:190-197]()
- **Text normalization:** Empty segments are filtered out with `seg.strip()` [qwen-vl-finetune/qwenvl/data/data_processor.py:181]()

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:140-199]()

---

## Visual Preprocessing and Label Creation

The `preprocess_qwen_visual` function processes messages through the Hugging Face processor and creates training labels.

**Diagram: Preprocessing and Label Generation**

```mermaid
graph TB
    MESSAGES["Structured Messages"]
    
    subgraph "preprocess_qwen_visual()"
        APPLYCHAT["processor.apply_chat_template()<br/>tokenize=True<br/>:213-214"]
        
        subgraph "Extract Outputs"
            INPUTIDS["input_ids"]
            PIXELVALS["pixel_values / pixel_values_videos"]
            GRIDTHW["image_grid_thw / video_grid_thw"]
        end
        
        subgraph "Label Masking"
            INITLABELS["labels = IGNORE_INDEX<br/>:221"]
            FINDASSIST["Find 'assistant' tokens (77091)<br/>:227"]
            FINDEND["Find end tokens (151645)<br/>:230"]
            COPYLABELS["Copy assistant response<br/>:233-235"]
        end
    end
    
    OUTPUT["Dict[input_ids, labels,<br/>pixel_values, image_grid_thw]"]
    
    MESSAGES --> APPLYCHAT
    APPLYCHAT --> INPUTIDS
    APPLYCHAT --> PIXELVALS
    APPLYCHAT --> GRIDTHW
    INPUTIDS --> INITLABELS
    INITLABELS --> FINDASSIST
    FINDASSIST --> FINDEND
    FINDEND --> COPYLABELS
    COPYLABELS --> OUTPUT
```

**Label Masking Logic:**

The function implements supervised fine-tuning by masking user inputs and only computing loss on assistant responses [qwen-vl-finetune/qwenvl/data/data_processor.py:221-237]():

1. Initialize all labels to `IGNORE_INDEX` (-100)
2. Scan for token ID `77091` (marks start of assistant turn)
3. Find the response start (2 tokens after marker)
4. Find the response end (token ID `151645`)
5. Copy `input_ids` to `labels` for the response range

**Token Constants:**

| Constant | Value | Description |
|----------|-------|-------------|
| `IGNORE_INDEX` | -100 | Mask value for loss computation |
| `IMAGE_TOKEN_INDEX` | 151655 | Image placeholder token |
| `VIDEO_TOKEN_INDEX` | 151656 | Video placeholder token |

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:202-241](), [qwen-vl-finetune/qwenvl/data/data_processor.py:21-25]()

---

## Position Embedding Computation

Position embeddings are computed using model-specific RoPE (Rotary Position Embedding) functions from `rope2d.py`.

**Diagram: RoPE Integration**

```mermaid
graph TB
    subgraph "Model Type Selection"
        QWEN3["model_type=qwen3vl<br/>get_rope_index_3"]
        QWEN25["model_type=qwen2.5vl<br/>get_rope_index_25"]
        QWEN2["model_type=qwen2vl<br/>get_rope_index_2"]
    end
    
    subgraph "RoPE Computation"
        INPUTS["Input IDs<br/>image_grid_thw<br/>video_grid_thw<br/>merge_size"]
        COMPUTE["get_rope_index_*()<br/>rope2d.py"]
        OUTPUTS["position_ids<br/>[batch, 3, seq_len]"]
    end
    
    QWEN3 --> COMPUTE
    QWEN25 --> COMPUTE
    QWEN2 --> COMPUTE
    INPUTS --> COMPUTE
    COMPUTE --> OUTPUTS
```

**Position ID Computation (from `_get_item`):**

```python
position_ids, _ = self.get_rope_index(
    self.merge_size,
    data_dict["input_ids"],
    image_grid_thw=torch.cat(grid_thw, dim=0) if grid_thw else None,
    video_grid_thw=torch.cat(video_grid_thw, dim=0) if video_grid_thw else None,
    second_per_grid_ts=second_per_grid_ts if second_per_grid_ts else None,
)
```

**Grid THW Format:** The `image_grid_thw` and `video_grid_thw` tensors store the temporal (T), height (H), and width (W) dimensions for each image/video, used to compute 3D position embeddings [qwen-vl-finetune/qwenvl/data/data_processor.py:417-425]().

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:260-267](), [qwen-vl-finetune/qwenvl/data/data_processor.py:417-425](), [qwen-vl-finetune/qwenvl/data/rope2d.py:1-20]()

---

## Data Collation Strategies

The pipeline provides two collation strategies for batching: standard padding and flattened packing.

### DataCollatorForSupervisedDataset

Standard collator that pads sequences to the same length within a batch.

**Diagram: Standard Collation Process**

```mermaid
graph TB
    INSTANCES["List[Dict]<br/>from Dataset"]
    
    subgraph "DataCollatorForSupervisedDataset"
        EXTRACT["Extract Fields<br/>input_ids, labels, position_ids<br/>:542-545"]
        
        subgraph "Sequence Padding"
            PADIDS["Pad input_ids<br/>pad_token_id<br/>:548-550"]
            PADLABELS["Pad labels<br/>IGNORE_INDEX<br/>:551-553"]
            PADPOS["Pad position_ids<br/>pad_and_cat()<br/>:554"]
        end
        
        subgraph "Visual Data Concatenation"
            CATIMAGES["Concatenate pixel_values<br/>:573-580"]
            CATVIDEOS["Concatenate pixel_values_videos<br/>:585-592"]
            CATGRID["Concatenate grid_thw<br/>:575-580, 587-592"]
        end
        
        TRUNCATE["Truncate to model_max_length<br/>:555-557"]
        ATTNMASK["Create attention_mask<br/>input_ids.ne(pad_token_id)<br/>:561"]
    end
    
    OUTPUT["Batched Dict<br/>input_ids, labels, attention_mask,<br/>pixel_values, image_grid_thw,<br/>pixel_values_videos, video_grid_thw,<br/>position_ids"]
    
    INSTANCES --> EXTRACT
    EXTRACT --> PADIDS
    EXTRACT --> PADLABELS
    EXTRACT --> PADPOS
    PADIDS --> TRUNCATE
    PADLABELS --> TRUNCATE
    PADPOS --> TRUNCATE
    TRUNCATE --> ATTNMASK
    EXTRACT --> CATIMAGES
    EXTRACT --> CATVIDEOS
    CATIMAGES --> CATGRID
    CATVIDEOS --> CATGRID
    ATTNMASK --> OUTPUT
    CATGRID --> OUTPUT
```

**Padding Strategy:**

- `input_ids`: Padded with `tokenizer.pad_token_id` [qwen-vl-finetune/qwenvl/data/data_processor.py:548-550]()
- `labels`: Padded with `IGNORE_INDEX` (-100) [qwen-vl-finetune/qwenvl/data/data_processor.py:551-553]()
- `position_ids`: Custom padding using `pad_and_cat()` which pads the third dimension (sequence length) with value `1` [qwen-vl-finetune/qwenvl/data/data_processor.py:521-532]()

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:536-602](), [qwen-vl-finetune/qwenvl/data/data_processor.py:521-532]()

### FlattenedDataCollatorForSupervisedDataset

Advanced collator for packed sequences that supports multiple examples concatenated into a single sequence [qwen-vl-finetune/qwenvl/data/data_processor.py:606-676]().

**Key Differences:**

| Feature | Standard Collator | Flattened Collator |
|---------|-------------------|-------------------|
| Padding | Per-sequence padding | No padding, direct concatenation |
| Attention Mask | Boolean tensor | Cumulative sequence length tensor |
| Use Case | Single example per sequence | Multiple packed examples per sequence |

**Attention Mask Format:**

Instead of a boolean mask, the flattened collator creates a cumulative sum tensor [qwen-vl-finetune/qwenvl/data/data_processor.py:633-634]():

```python
seq_lens = torch.tensor([0] + attention_mask, dtype=torch.int32)
cumsum_seq_lens = torch.cumsum(seq_lens, dim=0, dtype=torch.int32)
```

This tells the model where each packed sequence begins and ends, enabling efficient variable-length attention computation.

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:606-676]()

---

## Data Packing System

Data packing improves training efficiency by combining multiple short examples into sequences of approximately equal length, reducing padding overhead.

**Diagram: Data Packing Workflow**

```mermaid
graph TB
    subgraph "Preprocessing (pack_data.py)"
        CALC["calculate_tokens()<br/>:86-103"]
        IMGPROC["process_image()<br/>:59-67"]
        VIDPROC["process_video()<br/>:69-83"]
        ADDCOUNT["Add num_tokens field<br/>:159"]
        BINPACK["binpacking.to_constant_volume()<br/>:109-112"]
        SAVEPACK["Save packed JSON<br/>:189-191"]
    end
    
    subgraph "Training (LazySupervisedDataset)"
        LOADPACK["Load packed annotations<br/>:272-276"]
        GETPACKED["_get_packed_item()<br/>:443-518"]
        CONCAT["Concatenate Examples<br/>:462-473"]
        FLATCOLLATE["FlattenedDataCollatorForSupervisedDataset"]
    end
    
    CALC --> IMGPROC
    CALC --> VIDPROC
    IMGPROC --> ADDCOUNT
    VIDPROC --> ADDCOUNT
    ADDCOUNT --> BINPACK
    BINPACK --> SAVEPACK
    
    SAVEPACK -.->|offline| LOADPACK
    LOADPACK --> GETPACKED
    GETPACKED --> CONCAT
    CONCAT --> FLATCOLLATE
```

### Offline Token Counting

The `pack_data.py` tool pre-calculates token counts for each example:

**Token Calculation Components [qwen-vl-finetune/tools/pack_data.py:86-103]():**

1. **Base tokens:** 21 (conversation structure overhead)
2. **Text tokens:** Computed using `tokenizer.apply_chat_template()`
3. **Image tokens:** `image_grid_thw.prod() // 4`
4. **Video tokens:** `video_grid_thw.prod() // 4`

**Multimodal Processing:**

- **Images:** Processed using configured `max_pixels` and `min_pixels` [qwen-vl-finetune/tools/pack_data.py:59-67]()
- **Videos:** Frame sampling based on `base_interval`, `video_min_frames`, `video_max_frames` [qwen-vl-finetune/tools/pack_data.py:69-83]()
- **Grid computation:** Returns spatial dimensions after processor's dynamic resizing.

**Sources:** [qwen-vl-finetune/tools/pack_data.py:86-103](), [qwen-vl-finetune/tools/pack_data.py:59-83]()

### Bin Packing Algorithm

The `pack_data()` function uses the `binpacking` library to group examples [qwen-vl-finetune/tools/pack_data.py:106-122]():

```python
grouped_indices = binpacking.to_constant_volume(
    list(enumerate(lengths)),
    pack_length,  # e.g., 4096
    weight_pos=1
)
```

This creates groups where the sum of `num_tokens` approximates `pack_length`, minimizing wasted padding.

**Sources:** [qwen-vl-finetune/tools/pack_data.py:106-122]()

### Packed Item Processing

When `data_args.data_packing=True`, the dataset uses `_get_packed_item()` [qwen-vl-finetune/qwenvl/data/data_processor.py:443-518]():

**Concatenation Strategy [qwen-vl-finetune/qwenvl/data/data_processor.py:462-473]():**

```python
input_ids = torch.cat([d["input_ids"] for d in data_list], dim=1)
labels = torch.cat([d["labels"] for d in data_list], dim=1)
position_ids = torch.cat([d["position_ids"] for d in data_list], dim=2)
```

Visual tensors are also concatenated:
- `pixel_values`: All images from packed examples
- `image_grid_thw`: Corresponding grid dimensions
- `pixel_values_videos`: All videos from packed examples
- `video_grid_thw`: Corresponding video grids

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:443-518]()

---

## Error Handling and Retry Logic

The `__getitem__` method implements robust error handling for data loading [qwen-vl-finetune/qwenvl/data/data_processor.py:346-388]():

**Diagram: Retry Strategy**

```mermaid
graph TB
    START["__getitem__(i)"]
    
    subgraph "Primary Retry (3 attempts)"
        TRY1["Try index i<br/>:351-361"]
        SLEEP1["Sleep 1s on failure"]
    end
    
    subgraph "Secondary Retry (3 attempts)"
        TRY2["Try index i+1<br/>:364-379"]
        NOSLEEP["No sleep"]
    end
    
    FINAL["Final attempt index i<br/>:381-388"]
    FAIL["Raise exception"]
    SUCCESS["Return sample"]
    
    START --> TRY1
    TRY1 -->|Success| SUCCESS
    TRY1 -->|Failure| SLEEP1
    SLEEP1 -->|After 3 tries| TRY2
    TRY2 -->|Success| SUCCESS
    TRY2 -->|Failure| NOSLEEP
    NOSLEEP -->|After 3 tries| FINAL
    FINAL -->|Success| SUCCESS
    FINAL -->|Failure| FAIL
```

**Rationale:**

- **Cloud disk issues:** Initial sleep helps recover from transient network errors [qwen-vl-finetune/qwenvl/data/data_processor.py:359]()
- **File corruption:** Secondary retry with different index skips corrupted samples [qwen-vl-finetune/qwenvl/data/data_processor.py:364-379]()
- **Final attempt:** Ensures original index is attempted again before failure [qwen-vl-finetune/qwenvl/data/data_processor.py:381-388]()

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:346-388]()

---

## Module Integration

The `make_supervised_data_module()` function integrates all components [qwen-vl-finetune/qwenvl/data/data_processor.py:679-690]():

**Diagram: Module Assembly**

```mermaid
graph TB
    PROCESSOR["AutoProcessor"]
    DATAARGS["DataArguments"]
    
    MAKE["make_supervised_data_module()<br/>:679-690"]
    
    DATASET["LazySupervisedDataset(processor, data_args)"]
    
    CHECKFLATTEN{"data_args.data_flatten<br/>or data_packing?"}
    
    FLATCOLLATOR["FlattenedDataCollatorForSupervisedDataset"]
    STDCOLLATOR["DataCollatorForSupervisedDataset"]
    
    OUTPUT["Dict[train_dataset,<br/>eval_dataset=None,<br/>data_collator]"]
    
    PROCESSOR --> MAKE
    DATAARGS --> MAKE
    MAKE --> DATASET
    DATASET --> CHECKFLATTEN
    CHECKFLATTEN -->|Yes| FLATCOLLATOR
    CHECKFLATTEN -->|No| STDCOLLATOR
    FLATCOLLATOR --> OUTPUT
    STDCOLLATOR --> OUTPUT
```

**Return Value:**

```python
{
    "train_dataset": LazySupervisedDataset,
    "eval_dataset": None,
    "data_collator": DataCollatorForSupervisedDataset | FlattenedDataCollatorForSupervisedDataset
}
```

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:679-690]()

---

## Summary

The data processing pipeline transforms raw multimodal annotations into training-ready batches through:

1. **Dataset Registry:** Flexible configuration system supporting multiple datasets with sampling [qwen-vl-finetune/qwenvl/data/__init__.py:29-56]()
2. **Lazy Loading:** Efficient `LazySupervisedDataset` that loads data on-demand [qwen-vl-finetune/qwenvl/data/data_processor.py:244-519]()
3. **Message Construction:** Conversion from annotation format to structured messages with media objects [qwen-vl-finetune/qwenvl/data/data_processor.py:140-199]()
4. **Visual Preprocessing:** Integration with Hugging Face processors for dynamic image/video resizing [qwen-vl-finetune/qwenvl/data/data_processor.py:44-137]()
5. **Label Masking:** Supervised fine-tuning labels that mask user inputs [qwen-vl-finetune/qwenvl/data/data_processor.py:221-237]()
6. **Position Embeddings:** Model-specific 3D RoPE computation [qwen-vl-finetune/qwenvl/data/rope2d.py:1-20]()
7. **Flexible Collation:** Standard padding or packed sequence strategies [qwen-vl-finetune/qwenvl/data/data_processor.py:536-676]()
8. **Data Packing:** Optional offline packing to reduce padding overhead [qwen-vl-finetune/tools/pack_data.py:1-122]()
9. **Robust Error Handling:** Multi-level retry logic for transient failures [qwen-vl-finetune/qwenvl/data/data_processor.py:346-388]()

The modular design allows easy configuration of resolution budgets, packing strategies, and dataset composition through `DataArguments`.

---

# Page: Position Encoding and RoPE

# Position Encoding and RoPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



## Purpose and Scope

This document explains the 3D Rotary Position Embedding (RoPE) implementation used during fine-tuning of Qwen3-VL models. RoPE extends traditional 1D position encoding to handle the spatial and temporal dimensions of vision inputs (images and videos) while maintaining compatibility with text tokens.

For general model architecture information including the Interleaved-MRoPE used during inference, see [Model Architecture](). For data processing that feeds into position encoding, see [Data Processing Pipeline]().

## Background: Why 3D Position Encoding?

Traditional language models use 1D position encoding where each token receives a single position index. Vision-language models like Qwen3-VL process multimodal sequences containing:

- **Text tokens**: Sequential, requiring 1D position encoding.
- **Image tokens**: 2D spatial grid (height × width), requiring 2D position encoding.
- **Video tokens**: 3D spatiotemporal grid (time × height × width), requiring 3D position encoding.

The RoPE implementation computes three position dimensions for all tokens:
1. **Temporal dimension**: Frame/time index for videos, sequential for text.
2. **Height dimension**: Vertical position in image/video grids, sequential for text.
3. **Width dimension**: Horizontal position in image/video grids, sequential for text.

For text-only tokens, all three dimensions increment together, behaving like standard 1D position encoding. For vision tokens, the dimensions reflect the actual grid structure.

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:1-527]()

## Position ID Structure

Position IDs are represented as a 3D tensor with shape `(3, batch_size, sequence_length)`:

```
position_ids[0, :, :] = temporal position IDs
position_ids[1, :, :] = height position IDs  
position_ids[2, :, :] = width position IDs
```

Additionally, the functions return `mrope_position_deltas` with shape `(batch_size, 1)`, which tracks the difference between maximum position ID and sequence length, used for cached generation.

```mermaid
graph TB
    subgraph Input["Input Tokens"]
        Text1["Text Tokens<br/>[T T T]"]
        Vision["Vision Tokens<br/>[V V V V V V]"]
        Text2["Text Tokens<br/>[T T T]"]
    end
    
    subgraph PosCalc["Position ID Calculation"]
        TextPos["Text Position IDs<br/>t: [0,1,2]<br/>h: [0,1,2]<br/>w: [0,1,2]"]
        VisionPos["Vision Position IDs<br/>t: [0,0,1,1,2,2]<br/>h: [0,1,0,1,0,1]<br/>w: [0,1,0,1,0,1]"]
        TextPos2["Text Position IDs<br/>t: [3,4,5]<br/>h: [3,4,5]<br/>w: [3,4,5]"]
    end
    
    subgraph Output["Output Shape"]
        Tensor["position_ids<br/>(3, batch, seq_len)"]
        Delta["mrope_position_deltas<br/>(batch, 1)"]
    end
    
    Text1 --> TextPos
    Vision --> VisionPos
    Text2 --> TextPos2
    
    TextPos --> Tensor
    VisionPos --> Tensor
    TextPos2 --> Tensor
    
    Tensor --> Delta
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:28-34](), [qwen-vl-finetune/qwenvl/data/rope2d.py:196-202]()

## Implementation Variants

The codebase provides three distinct implementations for different model generations:

| Function | Model Variant | Key Difference | Video Handling |
|----------|---------------|----------------|----------------|
| `get_rope_index_2` | Qwen2VL | Basic 3D RoPE | Sequential temporal IDs |
| `get_rope_index_25` | Qwen2.5VL | Scaled temporal dimension | `second_per_grid_t` parameter |
| `get_rope_index_3` | Qwen3VL | Timestamp-based | Timestamps separate video frames |

### Qwen2VL: Basic 3D RoPE

The original implementation treats video frames sequentially. In `get_rope_index_2`, temporal IDs increment by 1 for each frame in a video grid.

```
Video with 3 frames, 2×2 spatial grid:
temporal IDs: [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2]
height IDs:   [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1]
width IDs:    [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:336-527](), [qwen-vl-finetune/qwenvl/data/rope2d.py:360-368]()

### Qwen2.5VL: Scaled Temporal Dimension

Introduces `second_per_grid_ts` parameter in `get_rope_index_25` to scale temporal positions based on video frame rate. The temporal position is calculated as `frame_index × second_per_grid_t × 2`. This allows the model to capture actual time intervals between frames. For example, with `second_per_grid_t = 25`:

```
temporal IDs: [0, 0, 0, 0, 50, 50, 50, 50, 100, 100, 100, 100]
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:125-334](), [qwen-vl-finetune/qwenvl/data/rope2d.py:148-164](), [qwen-vl-finetune/qwenvl/data/rope2d.py:265-271]()

### Qwen3VL: Timestamp-Based Encoding

The `get_rope_index_3` function uses explicit timestamp tokens to separate video frames, making temporal encoding more explicit. Video grids are split by timestamp tokens, with each frame having `t=1`.

```python
# Split video_grid_thw by timestamps
if video_grid_thw is not None:
    video_grid_thw = torch.repeat_interleave(video_grid_thw, video_grid_thw[:, 0], dim=0)
    video_grid_thw[:, 0] = 1
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:5-123](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-18](), [qwen-vl-finetune/qwenvl/data/rope2d.py:86-87]()

## Position ID Calculation Process

```mermaid
graph TD
    Start["get_rope_index_*<br/>(input_ids, image_grid_thw, video_grid_thw)"]
    
    CheckInput{"Has vision<br/>inputs?"}
    
    TextOnly["Text-Only Path<br/>Create 1D position IDs<br/>Replicate to 3 dimensions"]
    
    ProcessSeq["Process Each Sequence<br/>in Batch"]
    
    FindVision["Find Vision Start Tokens<br/>vision_start_token_id=151652"]
    
    ClassifyVision["Classify Vision Types<br/>image_token_id=151655<br/>video_token_id=151656"]
    
    BuildList["Build llm_pos_ids_list"]
    
    IterateVision["Iterate Through<br/>Images and Videos"]
    
    GetGrid["Get Grid Dimensions<br/>t, h, w from *_grid_thw"]
    
    AddText["Add Text Position IDs<br/>before vision token"]
    
    CalcSpatial["Calculate Spatial Merge<br/>llm_grid_h = h // spatial_merge_size<br/>llm_grid_w = w // spatial_merge_size"]
    
    AddVision["Add Vision Position IDs<br/>3D grid structure"]
    
    CombinePos["Concatenate Position Lists<br/>Fill position_ids tensor"]
    
    CalcDelta["Calculate mrope_position_deltas<br/>max_pos + 1 - seq_len"]
    
    Return["Return<br/>(position_ids, mrope_position_deltas)"]
    
    Start --> CheckInput
    CheckInput -->|No| TextOnly
    CheckInput -->|Yes| ProcessSeq
    TextOnly --> Return
    
    ProcessSeq --> FindVision
    FindVision --> ClassifyVision
    ClassifyVision --> BuildList
    BuildList --> IterateVision
    
    IterateVision --> GetGrid
    GetGrid --> AddText
    AddText --> CalcSpatial
    CalcSpatial --> AddVision
    
    AddVision -->|More vision<br/>tokens| IterateVision
    AddVision -->|Done| CombinePos
    
    CombinePos --> CalcDelta
    CalcDelta --> Return
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:24-102](), [qwen-vl-finetune/qwenvl/data/rope2d.py:37-91]()

### Detailed Steps

#### 1. Token Identification

The implementation uses specific token IDs defined in `data_processor.py` to identify vision content:

```python
image_token_id = 151655
video_token_id = 151656  
vision_start_token_id = 151652
```

The `get_rope_index_3` function scans the input sequence to find `vision_start_token_id`, then checks the following token to determine if it's an image or video.

**Sources:** [qwen-vl-finetune/qwenvl/data/data_processor.py:22-23](), [qwen-vl-finetune/qwenvl/data/rope2d.py:20-22](), [qwen-vl-finetune/qwenvl/data/rope2d.py:40-43]()

#### 2. Grid Dimension Retrieval

For each vision token, the function retrieves grid dimensions from `image_grid_thw` or `video_grid_thw`. These dimensions are adjusted by `spatial_merge_size` (typically 2):

```python
llm_grid_t = t.item()
llm_grid_h = h.item() // spatial_merge_size
llm_grid_w = w.item() // spatial_merge_size
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:58-62](), [qwen-vl-finetune/qwenvl/data/rope2d.py:76-80]()

#### 3. Position ID Generation

For text tokens, all three dimensions increment together. For vision tokens, position IDs reflect the 3D grid structure using `torch.stack([t_index, h_index, w_index])`.

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:84-90](), [qwen-vl-finetune/qwenvl/data/rope2d.py:460-480]()

## Code Entity Mapping

```mermaid
graph LR
    subgraph DataProcessor["data_processor.py"]
        DataCollator["LazySupervisedDataset"]
    end
    
    subgraph RoPE2D["rope2d.py"]
        GetIndex2["get_rope_index_2<br/>Qwen2VL"]
        GetIndex25["get_rope_index_25<br/>Qwen2.5VL"]
        GetIndex3["get_rope_index_3<br/>Qwen3VL"]
    end
    
    subgraph Trainer["trainer.py"]
        ReplaceAttn["replace_qwen2_vl_attention_class"]
        Qwen2Forward["qwen2vl_forward"]
        Qwen3Forward["qwen3vl_forward"]
        FlashAttn["flash_attention_forward"]
    end
    
    subgraph Transformers["transformers library"]
        ApplyMRoPE["apply_multimodal_rotary_pos_emb"]
        ApplyRoPE["apply_rotary_pos_emb"]
    end
    
    DataCollator -->|"Calls during<br/>collation"| GetIndex2
    DataCollator -->|"Calls during<br/>collation"| GetIndex25
    DataCollator -->|"Calls during<br/>collation"| GetIndex3
    
    GetIndex2 -->|"Returns<br/>position_ids"| Qwen2Forward
    GetIndex25 -->|"Returns<br/>position_ids"| Qwen2Forward
    GetIndex3 -->|"Returns<br/>position_ids"| Qwen3Forward
    
    Qwen2Forward -->|"Applies RoPE"| ApplyMRoPE
    Qwen3Forward -->|"Applies RoPE"| ApplyRoPE
    
    Qwen2Forward -->|"Attention"| FlashAttn
    Qwen3Forward -->|"Attention"| FlashAttn
    
    ReplaceAttn -->|"Monkey patches"| Qwen2Forward
    ReplaceAttn -->|"Monkey patches"| Qwen3Forward
```

**Sources:** [qwen-vl-finetune/qwenvl/train/trainer.py:112-201](), [qwen-vl-finetune/qwenvl/train/trainer.py:215-253](), [qwen-vl-finetune/qwenvl/data/data_processor.py:19]()

## Attention Integration

During training, the custom trainer implementation in `trainer.py` modifies the attention forward pass to integrate RoPE. The `replace_qwen2_vl_attention_class` function is used to swap the standard attention with these custom implementations when data packing or flattening is enabled.

### Qwen2VL and Qwen2.5VL Attention

The `qwen2vl_forward` function applies multimodal RoPE using the `mrope_section` parameter from the model configuration to split the attention heads across the three position dimensions.

```python
cos, sin = position_embeddings
query_states, key_states = apply_multimodal_rotary_pos_emb(
    query_states, key_states, cos, sin, self.rope_scaling["mrope_section"]
)
```

**Sources:** [qwen-vl-finetune/qwenvl/train/trainer.py:112-158](), [qwen-vl-finetune/qwenvl/train/trainer.py:134-137](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]()

### Qwen3VL Attention

For Qwen3VL models, the `qwen3vl_forward` function uses standard RoPE application as defined in the Qwen3-VL modeling code.

```python
cos, sin = position_embeddings
query_states, key_states = apply_rotary_pos_emb(query_states, key_states, cos, sin)
```

**Sources:** [qwen-vl-finetune/qwenvl/train/trainer.py:163-201](), [qwen-vl-finetune/qwenvl/train/trainer.py:179-180]()

## Special Cases

### Text-Only Sequences

When no vision inputs are provided, the functions fall back to standard 1D position encoding replicated across all three dimensions.

```python
if attention_mask is not None:
    position_ids = attention_mask.long().cumsum(-1) - 1
    position_ids.masked_fill_(attention_mask == 0, 1)
    position_ids = position_ids.unsqueeze(0).expand(3, -1, -1).to(attention_mask.device)
```

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:104-122](), [qwen-vl-finetune/qwenvl/data/rope2d.py:311-333]()

### Mixed Image and Video Sequences

The implementation handles mixed sequences by scanning for `vision_start_token_id` and iterating through the provided `image_grid_thw` and `video_grid_thw` lists using separate counters.

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:48-75]()

## Summary Table

| Aspect | Qwen2VL | Qwen2.5VL | Qwen3VL |
|--------|---------|-----------|---------|
| **Function** | `get_rope_index_2` | `get_rope_index_25` | `get_rope_index_3` |
| **Temporal encoding** | Sequential (0,1,2...) | Scaled by `second_per_grid_t` | Timestamp-based frames |
| **Video handling** | Continuous frames | Frame rate aware | Explicit timestamps split frames |
| **Attention Method** | `apply_multimodal_rotary_pos_emb` | `apply_multimodal_rotary_pos_emb` | `apply_rotary_pos_emb` |

**Sources:** [qwen-vl-finetune/qwenvl/data/rope2d.py:1-527](), [qwen-vl-finetune/qwenvl/train/trainer.py:10-27]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/scripts/sft_30a3b.sh](qwen-vl-finetune/scripts/sft_30a3b.sh)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)
- [qwen-vl-finetune/scripts/sft_qwen3_4b.sh](qwen-vl-finetune/scripts/sft_qwen3_4b.sh)

</details>



This document details the configuration system for fine-tuning Qwen-VL models. It covers the three argument categories (`ModelArguments`, `DataArguments`, `TrainingArguments`), component-specific training settings, optimization parameters, and how these configurations are parsed and applied during training initialization.

For information about preparing datasets for training, see [Dataset Preparation](7.2). For details on the training execution workflow and distributed training, see [Training Execution](7.6). For advanced optimization techniques like Flash Attention and LoRA, see [Advanced Fine-tuning Topics](7.7).

## Configuration Architecture

The training configuration system uses Hugging Face's `HfArgumentParser` to parse three dataclass categories that control all aspects of the training process:

### Configuration Logic Flow
"Natural Language Space" to "Code Entity Space" mapping for training initialization:

```mermaid
graph TB
    subgraph "Configuration Entry Point"
        CLI["Command Line Arguments<br/>Shell Script"]
        PARSER["HfArgumentParser<br/>train_qwen.py:95-98"]
    end
    
    subgraph "Argument Dataclasses [argument.py]"
        MODEL_ARGS["ModelArguments<br/>(model_name_or_path, tune_mm_*)"]
        DATA_ARGS["DataArguments<br/>(dataset_use, max_pixels, data_packing)"]
        TRAIN_ARGS["TrainingArguments<br/>(learning_rate, lora_enable, deepspeed)"]
    end
    
    subgraph "Configuration Application [train_qwen.py]"
        MODEL_LOAD["Model Loading Logic<br/>lines 103-134"]
        SET_MODEL["set_model function<br/>lines 67-90"]
        DATA_MODULE["make_supervised_data_module<br/>line 186"]
        TRAINER["QwenVLTrainer Initialization<br/>lines 187-189"]
    end
    
    subgraph "Model Components"
        VISION["Visual Encoder<br/>model.visual"]
        PROJECTOR["MM Projector<br/>model.visual.merger"]
        LLM["Language Model<br/>model.language_model"]
    end
    
    CLI --> PARSER
    PARSER --> MODEL_ARGS
    PARSER --> DATA_ARGS
    PARSER --> TRAIN_ARGS
    
    MODEL_ARGS --> MODEL_LOAD
    MODEL_ARGS --> SET_MODEL
    DATA_ARGS --> DATA_MODULE
    DATA_ARGS --> MODEL_LOAD
    TRAIN_ARGS --> MODEL_LOAD
    TRAIN_ARGS --> TRAINER
    
    SET_MODEL --> VISION
    SET_MODEL --> PROJECTOR
    SET_MODEL --> LLM
    
    MODEL_LOAD --> TRAINER
    DATA_MODULE --> TRAINER
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:95-98](), [qwen-vl-finetune/qwenvl/train/argument.py:1-46](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-134]()

## Argument Categories

### ModelArguments
`ModelArguments` defines the model source and which architectural components are trainable.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | `str` | `"Qwen/Qwen2.5-VL-3B-Instruct"` | Path to pretrained model or HF ID [argument.py:8]() |
| `tune_mm_llm` | `bool` | `False` | Enable training for language model parameters [argument.py:9]() |
| `tune_mm_mlp` | `bool` | `False` | Enable training for multimodal projector/merger [argument.py:10]() |
| `tune_mm_vision` | `bool` | `False` | Enable training for vision encoder parameters [argument.py:11]() |

**Component Training Logic:**
The `set_model` function [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90]() applies these flags to control gradient computation:
- `tune_mm_vision=True`: Sets `requires_grad=True` for `model.visual.named_parameters()` [train_qwen.py:69-73]()
- `tune_mm_mlp=True`: Sets `requires_grad=True` for `model.visual.merger.named_parameters()` [train_qwen.py:76-80]()
- `tune_mm_llm=True`: Sets `requires_grad=True` for `model.language_model.named_parameters()` and `model.lm_head` [train_qwen.py:82-89]()

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:7-11](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90]()

### DataArguments
`DataArguments` configures dataset selection and vision preprocessing parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_use` | `str` | `""` | Comma-separated datasets (e.g., `"dataset1%50"`) [argument.py:15]() |
| `data_flatten` | `bool` | `False` | Flatten batch sequences [argument.py:16]() |
| `data_packing` | `bool` | `False` | Enable packed data format [argument.py:17]() |
| `max_pixels` | `int` | `28*28*576` | Maximum pixels for image processing [argument.py:19]() |
| `min_pixels` | `int` | `28*28*16` | Minimum pixels for image processing [argument.py:20]() |
| `video_max_frames`| `int` | `8` | Maximum frames per video [argument.py:21]() |
| `video_fps` | `float` | `2.0` | Frame sampling rate for videos [argument.py:25]() |

**Pixel Budget Configuration:**
The pixel constraints are critical for VRAM management. For example, a setting of `--max_pixels 50176` is common in SFT scripts for 30B models [scripts/sft_30a3b.sh:46]().

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:14-25](), [qwen-vl-finetune/scripts/sft_30a3b.sh:46-48]()

### TrainingArguments
Extends `transformers.TrainingArguments` with multimodal-specific parameters and LoRA support.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_max_length`| `int` | `512` | Max sequence length for tokenization [argument.py:32]() |
| `mm_projector_lr` | `float` | `None` | Learning rate for MM projector [argument.py:38]() |
| `vision_tower_lr` | `float` | `None` | Learning rate for vision encoder [argument.py:39]() |
| `lora_enable` | `bool` | `False` | Enable LoRA fine-tuning [argument.py:42]() |
| `lora_r` | `int` | `64` | LoRA rank [argument.py:43]() |
| `lora_alpha` | `int` | `128` | LoRA scaling parameter [argument.py:44]() |

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:29-46]()

## Component-Specific Learning Rates

The framework supports differential learning rates for different model components. This is handled during optimizer creation by the Hugging Face `Trainer` using the `mm_projector_lr` and `vision_tower_lr` overrides.

**Learning Rate Hierarchy Diagram:**

```mermaid
graph TB
    subgraph "Learning Rate Parameters [argument.py]"
        BASE_LR["learning_rate<br/>(Base LR)"]
        VISION_LR["vision_tower_lr<br/>(Optional)"]
        PROJ_LR["mm_projector_lr<br/>(Optional)"]
    end
    
    subgraph "Target Parameters [train_qwen.py]"
        LLM_PARAMS["Language Model<br/>model.language_model"]
        VIS_PARAMS["Vision Tower<br/>model.visual"]
        MLP_PARAMS["Projector/Merger<br/>model.visual.merger"]
    end
    
    BASE_LR --> LLM_PARAMS
    VISION_LR -->|"Overrides Base"| VIS_PARAMS
    PROJ_LR -->|"Overrides Base"| MLP_PARAMS
    
    subgraph "Training Status"
        TUNE_LLM{"tune_mm_llm?"}
        TUNE_VIS{"tune_mm_vision?"}
        TUNE_MLP{"tune_mm_mlp?"}
    end
    
    LLM_PARAMS --> TUNE_LLM
    VIS_PARAMS --> TUNE_VIS
    MLP_PARAMS --> TUNE_MLP
```

**Sources:** [qwen-vl-finetune/qwenvl/train/argument.py:38-39](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90]()

## LoRA Configuration

When `lora_enable=True`, the script initializes `peft.LoraConfig` and wraps the model.

**LoRA Application Logic [train_qwen.py:163-178]():**
1. Freezes all base parameters.
2. Defines `target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]`.
3. Sets `task_type=TaskType.CAUSAL_LM`.
4. Wraps model via `get_peft_model`.

**Example Shell Configuration:**
```bash
--lora_enable True \
--lora_r 64 \
--lora_alpha 128 \
--lora_dropout 0.05
```
**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:41-45]()

## DeepSpeed and Distributed Training

### DeepSpeed ZeRO Integration
The repository provides standard DeepSpeed configurations for ZeRO-2 and ZeRO-3.

- **ZeRO-2:** Recommended for MoE models like Qwen3-VL-30B-A3B [scripts/sft_30a3b.sh:9-11]().
- **ZeRO-3:** Recommended for dense models like Qwen3-VL-4B [scripts/sft_qwen3_4b.sh:9]().

### Distributed Training Launcher
Training is launched using `torchrun` with environment variables for master address and port.

```bash
torchrun --nproc_per_node=${NPROC_PER_NODE} \
         --master_addr=${MASTER_ADDR} \
         --master_port=${MASTER_PORT} \
         qwenvl/train/train_qwen.py ${args}
```
**Sources:** [qwen-vl-finetune/scripts/sft_30a3b.sh:65-69](), [qwen-vl-finetune/scripts/sft_qwen3_4b.sh:63-67]()

## Model Type Detection

The script dynamically detects the model architecture based on the `model_name_or_path` string to instantiate the correct class.

| Detected Substring | Model Class | model_type |
|--------------------|-------------|------------|
| "qwen3" AND "a" | `Qwen3VLMoeForConditionalGeneration` | `qwen3vl` |
| "qwen3" | `Qwen3VLForConditionalGeneration` | `qwen3vl` |
| "qwen2.5" | `Qwen2_5_VLForConditionalGeneration` | `qwen2.5vl` |
| Default | `Qwen2VLForConditionalGeneration` | `qwen2vl` |

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-134]()

---

# Page: Training Execution

# Training Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/scripts/sft_30a3b.sh](qwen-vl-finetune/scripts/sft_30a3b.sh)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)
- [qwen-vl-finetune/scripts/sft_qwen3_4b.sh](qwen-vl-finetune/scripts/sft_qwen3_4b.sh)

</details>



This page documents the practical aspects of launching and managing training runs for Qwen3-VL models. It covers distributed training setup with `torchrun`, the training execution flow, checkpoint management, progress monitoring, and troubleshooting common issues.

For information about preparing training arguments and configuration, see [Training Configuration](#7.5). For advanced training techniques like Flash Attention integration and custom Trainer modifications, see [Advanced Fine-tuning Topics](#7.7).

---

## Distributed Training Setup

Training is launched using PyTorch's `torchrun` utility, which handles distributed process coordination across single or multiple nodes.

### Basic Launch Command

The minimal command structure for launching training:

```bash
torchrun --nproc_per_node=8 \
         --master_addr=127.0.0.1 \
         --master_port=29500 \
         qwenvl/train/train_qwen.py \
         --model_name_or_path /path/to/model \
         --dataset_use my_dataset \
         --output_dir ./checkpoints \
         [additional training arguments]
```

**Sources:** [qwen-vl-finetune/README.md:223-306](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:65-69]()

### Distributed Training Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--nproc_per_node` | Number of GPUs per node | Auto-detect with `nvidia-smi` |
| `--master_addr` | IP address of master node | `127.0.0.1` for single-node |
| `--master_port` | Port for process communication | Random port (20000-29999) |
| `--nnodes` | Total number of nodes | 1 |
| `--node_rank` | Rank of current node | 0 |

For multi-node training, set these environment variables on all nodes:

```bash
export MASTER_ADDR="<master-node-ip>"
export MASTER_PORT="29500"
export WORLD_SIZE=<total-gpus>
export RANK=<node-rank>
```

**Sources:** [qwen-vl-finetune/README.md:228-231](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:3-6]()

### Training Execution Flow

```mermaid
flowchart TD
    Launch["torchrun launches<br/>train_qwen.py"]
    ParseArgs["HfArgumentParser.parse_args_into_dataclasses()<br/>→ ModelArguments, DataArguments, TrainingArguments"]
    InitRank["Set local_rank from<br/>TrainingArguments.local_rank"]
    CreateDir["os.makedirs(training_args.output_dir)"]
    
    LoadModel["Load model based on model path:<br/>Qwen3VLForConditionalGeneration<br/>Qwen3VLMoeForConditionalGeneration<br/>Qwen2_5_VLForConditionalGeneration<br/>Qwen2VLForConditionalGeneration"]
    LoadProc["AutoProcessor.from_pretrained()"]
    
    CheckFlatten{"data_flatten or<br/>data_packing?"}
    ReplaceAttn["replace_qwen2_vl_attention_class()"]
    
    DisableCache["model.config.use_cache = False"]
    
    CheckGradCP{"gradient_checkpointing<br/>enabled?"}
    EnableGradCP["model.enable_input_require_grads()<br/>or register forward hook"]
    
    LoadTokenizer["AutoTokenizer.from_pretrained()"]
    
    CheckLoRA{"lora_enable?"}
    SetupLoRA["LoraConfig + get_peft_model()<br/>freeze all params first"]
    SetModel["set_model()<br/>apply tune_mm_* flags"]
    
    MakeData["make_supervised_data_module()<br/>→ LazySupervisedDataset"]
    CreateTrainer["Trainer(model, tokenizer, args, data_module)"]
    
    CheckCheckpoint{"Checkpoint exists<br/>in output_dir?"}
    ResumeTraining["trainer.train(resume_from_checkpoint=True)"]
    StartTraining["trainer.train()"]
    
    SaveState["trainer.save_state()"]
    EnableCache["model.config.use_cache = True"]
    SaveModel["safe_save_model_for_hf_trainer()"]
    SaveProc["processor.save_pretrained()"]
    
    Launch --> ParseArgs
    ParseArgs --> InitRank
    InitRank --> CreateDir
    CreateDir --> LoadModel
    LoadModel --> LoadProc
    LoadProc --> CheckFlatten
    CheckFlatten -->|Yes| ReplaceAttn
    CheckFlatten -->|No| DisableCache
    ReplaceAttn --> DisableCache
    DisableCache --> CheckGradCP
    CheckGradCP -->|Yes| EnableGradCP
    CheckGradCP -->|No| LoadTokenizer
    EnableGradCP --> LoadTokenizer
    LoadTokenizer --> CheckLoRA
    CheckLoRA -->|Yes| SetupLoRA
    CheckLoRA -->|No| SetModel
    SetupLoRA --> MakeData
    SetModel --> MakeData
    MakeData --> CreateTrainer
    CreateTrainer --> CheckCheckpoint
    CheckCheckpoint -->|Yes| ResumeTraining
    CheckCheckpoint -->|No| StartTraining
    ResumeTraining --> SaveState
    StartTraining --> SaveState
    SaveState --> EnableCache
    EnableCache --> SaveModel
    SaveModel --> SaveProc
```

**Diagram: Training Execution Flow in train_qwen.py**

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-206]()

---

## Training Entry Point and Initialization

### Main Training Function

The `train()` function in `train_qwen.py` serves as the primary entry point, utilizing `HfArgumentParser` to ingest configuration dataclasses [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-98]().

```python
def train(attn_implementation="flash_attention_2"):
    global local_rank
    
    parser = transformers.HfArgumentParser(
        (ModelArguments, DataArguments, TrainingArguments)
    )
    model_args, data_args, training_args = parser.parse_args_into_dataclasses()
    
    local_rank = training_args.local_rank
    os.makedirs(training_args.output_dir, exist_ok=True)
```

**Key initialization steps:**

1. **Argument Parsing**: Uses `HfArgumentParser` to parse command-line arguments into `ModelArguments`, `DataArguments`, and `TrainingArguments` [qwen-vl-finetune/qwenvl/train/train_qwen.py:95-98]().
2. **Rank Setup**: Stores the local process rank for distributed training coordination [qwen-vl-finetune/qwenvl/train/train_qwen.py:100]().
3. **Output Directory**: Creates the checkpoint directory if it doesn't exist [qwen-vl-finetune/qwenvl/train/train_qwen.py:101]().

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:92-101]()

### Model Loading

Model selection is based on the model name or path:

```mermaid
flowchart LR
    CheckPath{"Model path contains..."}
    
    Qwen3MoE["'qwen3' + 'a'<br/>→ Qwen3VLMoeForConditionalGeneration<br/>data_args.model_type = 'qwen3vl'"]
    Qwen3["'qwen3'<br/>→ Qwen3VLForConditionalGeneration<br/>data_args.model_type = 'qwen3vl'"]
    Qwen25["'qwen2.5'<br/>→ Qwen2_5_VLForConditionalGeneration<br/>data_args.model_type = 'qwen2.5vl'"]
    Qwen2["default<br/>→ Qwen2VLForConditionalGeneration<br/>data_args.model_type = 'qwen2vl'"]
    
    CheckPath -->|"qwen3 + 'a' in name"| Qwen3MoE
    CheckPath -->|"qwen3 in name"| Qwen3
    CheckPath -->|"qwen2.5 in name"| Qwen25
    CheckPath -->|"otherwise"| Qwen2
```

**Diagram: Model Type Detection Logic**

All models are loaded with:
- `attn_implementation="flash_attention_2"` for memory efficiency [qwen-vl-finetune/qwenvl/train/train_qwen.py:107]().
- `dtype=torch.bfloat16` if `bf16=True` in training arguments [qwen-vl-finetune/qwenvl/train/train_qwen.py:108]().
- `cache_dir` from training arguments for model caching [qwen-vl-finetune/qwenvl/train/train_qwen.py:106]().

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-134]()

### Processor and Tokenizer Setup

The processor and tokenizer are loaded after the model:

```python
processor = AutoProcessor.from_pretrained(model_args.model_name_or_path)

# Handle data flattening/packing
if data_args.data_flatten or data_args.data_packing:
    replace_qwen2_vl_attention_class()

model.config.use_cache = False  # Disable KV cache during training

tokenizer = transformers.AutoTokenizer.from_pretrained(
    model_args.model_name_or_path,
    cache_dir=training_args.cache_dir,
    model_max_length=training_args.model_max_length,
    padding_side="right",
    use_fast=False,
)
```

**Important:** The `replace_qwen2_vl_attention_class()` function modifies attention layers when using data flattening or packing, enabling efficient sequence concatenation [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:137-161]()

---

## Parameter Configuration

### Trainable Parameter Selection

The training script supports selective fine-tuning of model components through the `set_model()` function [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90]():

```mermaid
flowchart TB
    subgraph "ModelArguments Flags"
        TuneVision["tune_mm_vision"]
        TuneMLP["tune_mm_mlp"]
        TuneLLM["tune_mm_llm"]
    end
    
    subgraph "Model Components"
        Vision["model.visual.*<br/>(Vision Encoder)"]
        Merger["model.visual.merger.*<br/>(MLP Projector)"]
        LLM["model.language_model.*<br/>+ model.lm_head"]
    end
    
    TuneVision -->|"True → requires_grad=True<br/>False → requires_grad=False"| Vision
    TuneMLP -->|"True → requires_grad=True<br/>False → requires_grad=False"| Merger
    TuneLLM -->|"True → requires_grad=True<br/>False → requires_grad=False"| LLM
```

**Diagram: Parameter Freezing Control via set_model()**

**Recommended configurations:**

| Scenario | tune_mm_vision | tune_mm_mlp | tune_mm_llm |
|----------|----------------|-------------|-------------|
| LLM-only fine-tuning | False | False | True |
| Full fine-tuning (image only) | True | True | True |
| Full fine-tuning (image + video) | **False** | True | True |
| MLP adapter only | False | True | False |

**Note:** When training with both images and videos, `tune_mm_vision` should be set to `False` as recommended in the README [qwen-vl-finetune/README.md:310]().

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/argument.py:7-11]()

### LoRA Configuration

When `lora_enable=True`, all parameters are frozen and LoRA adapters are applied to the attention projection layers [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178]():

```python
lora_config = LoraConfig(
    r=training_args.lora_r or 64,
    lora_alpha=training_args.lora_alpha or 128,
    lora_dropout=training_args.lora_dropout or 0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    bias="none",
    task_type=TaskType.CAUSAL_LM,
)
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178](), [qwen-vl-finetune/qwenvl/train/argument.py:41-45]()

---

## Data Module and Trainer Initialization

### Data Module Creation

The supervised data module is created via `make_supervised_data_module` [qwen-vl-finetune/qwenvl/train/train_qwen.py:186](). This returns the dataset and collator necessary for the `Trainer` [qwen-vl-finetune/qwenvl/data/data_processor.py:679-690]().

### Trainer Initialization

The Hugging Face `Trainer` is initialized with all components:

```python
trainer = Trainer(
    model=model,
    processing_class=tokenizer,
    args=training_args,
    **data_module
)
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:187-189]()

---

## Training Loop Execution

### Starting Training

The training loop handles automatic checkpoint resumption by checking for existing `checkpoint-*` directories in the output path [qwen-vl-finetune/qwenvl/train/train_qwen.py:191-195]():

```python
if list(pathlib.Path(training_args.output_dir).glob("checkpoint-*")):
    logging.info("checkpoint found, resume training")
    trainer.train(resume_from_checkpoint=True)
else:
    trainer.train()
```

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:191-195]()

### Training Progress Logging

Configure logging behavior with `TrainingArguments`. Typical configurations use `wandb` for remote monitoring [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:58-63]().

---

## Checkpoint Management

### Checkpoint Lifecycle

```mermaid
flowchart LR
    subgraph "During Training"
        TrainStep["Training Step"]
        CheckSave{"Step % save_steps<br/>== 0?"}
        TempSave["Save to checkpoint-{step}"]
        CheckLimit{"Exceeded<br/>save_total_limit?"}
        DeleteOld["Delete oldest checkpoint"]
    end
    
    subgraph "After Training"
        TrainEnd["Training Complete"]
        SaveState["trainer.save_state()"]
        SaveFinal["safe_save_model_for_hf_trainer()"]
        SaveProc["processor.save_pretrained()"]
    end
    
    TrainStep --> CheckSave
    CheckSave -->|Yes| TempSave
    CheckSave -->|No| TrainStep
    TempSave --> CheckLimit
    CheckLimit -->|Yes| DeleteOld
    CheckLimit -->|No| TrainStep
    DeleteOld --> TrainStep
    
    TrainStep --> TrainEnd
    TrainEnd --> SaveState
    SaveState --> SaveFinal
    SaveFinal --> SaveProc
```

**Diagram: Checkpoint Management Flow**

**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:191-202]()

### Model Saving Strategy

The `safe_save_model_for_hf_trainer()` function handles model saving, with specific logic for DeepSpeed synchronization [qwen-vl-finetune/qwenvl/train/train_qwen.py:52-64]().

---

## Common Issues and Solutions

### Out of Memory (OOM) Errors

**Solutions:**
1. **Reduce batch size**: Use `gradient_accumulation_steps` to maintain effective batch size [qwen-vl-finetune/README.md:310-318]().
2. **Gradient Checkpointing**: Enable via `--gradient_checkpointing True` [qwen-vl-finetune/qwenvl/train/train_qwen.py:145]().
3. **Resolution Reduction**: Lower `max_pixels` or `video_max_pixels` [qwen-vl-finetune/README.md:313]().

### DeepSpeed Configuration Issues

**For Qwen3VL MoE models:**
MoE models (e.g., Qwen3-VL-30B-A3B) only support DeepSpeed ZeRO-2 [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:8-11](). ZeRO-3 is typically used for dense models like Qwen3-VL-4B [qwen-vl-finetune/scripts/sft_qwen3_4b.sh:9]().

**Sources:** [qwen-vl-finetune/README.md:317-318](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:8-11]()

---

# Page: Advanced Fine-tuning Topics

# Advanced Fine-tuning Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)

</details>



This page documents advanced optimization techniques used in the Qwen-VL fine-tuning framework. These topics include Flash Attention integration, custom Trainer modifications, component-specific learning rates, 3D rotary position embeddings (RoPE), and MoE-specific considerations.

## Flash Attention Integration

The fine-tuning framework implements custom Flash Attention 2 integration to accelerate training and reduce memory consumption during attention computation. This is achieved by monkey-patching the standard Transformers attention modules at runtime.

### Architecture Overview

Title: Attention Replacement and Execution Flow
```mermaid
graph TB
    subgraph "Initialization"
        INIT["replace_qwen2_vl_attention_class()"]
    end
    
    subgraph "Transformers Library Classes"
        Q2VL["Qwen2VLAttention"]
        Q25VL["Qwen2_5_VLAttention"]
        Q3VL["Qwen3VLTextAttention"]
        Q3MOE["Qwen3VLMoeTextAttention"]
    end
    
    subgraph "Custom Implementation Space"
        Q2CUSTOM["qwen2vl_forward()"]
        Q3CUSTOM["qwen3vl_forward()"]
        FLASH["flash_attention_forward()"]
        FLASHLIB["flash_attn_varlen_func<br/>(flash-attn)"]
    end
    
    INIT --> Q2VL
    INIT --> Q25VL
    INIT --> Q3VL
    INIT --> Q3MOE
    
    Q2VL -- ".forward = " --> Q2CUSTOM
    Q25VL -- ".forward = " --> Q2CUSTOM
    Q3VL -- ".forward = " --> Q3CUSTOM
    Q3MOE -- ".forward = " --> Q3CUSTOM
    
    Q2CUSTOM --> FLASH
    Q3CUSTOM --> FLASH
    FLASH --> FLASHLIB
```
Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:33-252](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]()

### Implementation Details

The Flash Attention implementation uses variable-length sequences for efficiency:

| Component | Function | Purpose |
|-----------|----------|---------|
| **Attention Forward** | `flash_attention_forward()` | Core Flash Attention wrapper using `flash_attn_varlen_func` [qwen-vl-finetune/qwenvl/train/trainer.py:33-108]() |
| **Qwen2VL Adapter** | `qwen2vl_forward()` | Applies multimodal RoPE before Flash Attention [qwen-vl-finetune/qwenvl/train/trainer.py:112-159]() |
| **Qwen3VL Adapter** | `qwen3vl_forward()` | Applies standard RoPE with Q/K normalization [qwen-vl-finetune/qwenvl/train/trainer.py:162-200]() |
| **Monkey Patcher** | `replace_qwen2_vl_attention_class()` | Replaces Transformers attention at import time [qwen-vl-finetune/qwenvl/train/trainer.py:215-252]() |

**Key Implementation Features:**

1. **Variable-Length Sequences**: Flash Attention uses `cu_seqlens` (cumulative sequence lengths) to handle packed sequences without padding overhead [qwen-vl-finetune/qwenvl/train/trainer.py:85-103]().
2. **Dtype Handling**: Automatic conversion to correct dtype for mixed precision training, particularly when using PEFT which may cast layer norms to float32 [qwen-vl-finetune/qwenvl/train/trainer.py:67-80]().
3. **Causal Masking**: Always uses causal attention (`causal=True`) for autoregressive generation [qwen-vl-finetune/qwenvl/train/trainer.py:103]().
4. **Mask Replacement**: Replaces standard causal mask creation with pass-through to avoid redundant computation [qwen-vl-finetune/qwenvl/train/trainer.py:203-212]().

Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:1-252]()

## Parameter Freezing Strategies

The framework allows for granular control over which components are trained. This is managed via `ModelArguments` and the `set_model` function.

### Trainable Components Configuration

The `set_model` function iterates through model components to enable or disable gradients:

*   **Vision Tower**: Controlled by `tune_mm_vision`. If False, all parameters in `model.visual` are frozen [qwen-vl-finetune/qwenvl/train/train_qwen.py:68-73]().
*   **Vision-Language Projector**: Controlled by `tune_mm_mlp`. Specifically targets `model.visual.merger` [qwen-vl-finetune/qwenvl/train/train_qwen.py:75-80]().
*   **Language Model**: Controlled by `tune_mm_llm`. Affects `model.language_model` and `model.lm_head` [qwen-vl-finetune/qwenvl/train/train_qwen.py:82-89]().

### LoRA Configuration
When `lora_enable` is active, all base model parameters are frozen, and LoRA adapters are applied to specific target modules (`q_proj`, `k_proj`, `v_proj`, `o_proj`) [qwen-vl-finetune/qwenvl/train/train_qwen.py:167-178]().

Sources: [qwen-vl-finetune/qwenvl/train/train_qwen.py:67-90](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:163-178]()

## Component-Specific Learning Rates

The framework supports training different model components with independent learning rates, enabling fine-grained control over parameter updates.

Title: Optimizer Parameter Grouping Logic
```mermaid
graph TB
    subgraph "Optimizer Setup"
        CREATE["create_optimizer()"]
        
        subgraph "Parameter Identification"
            DECAY["get_decay_parameter_names()"]
            PROJ["is 'merger' in name?"]
            VIS["is 'visual' in name?"]
        end
        
        subgraph "Parameter Groups"
            G1["LLM (decay) | lr=base_lr"]
            G2["LLM (no decay) | lr=base_lr"]
            G3["Vision (decay) | lr=vision_tower_lr"]
            G4["Vision (no decay) | lr=vision_tower_lr"]
            G5["Projector (decay) | lr=mm_projector_lr"]
            G6["Projector (no decay) | lr=mm_projector_lr"]
        end
    end
    
    CREATE --> DECAY
    DECAY --> PROJ
    PROJ --> VIS
    
    VIS -- "LLM + Decay" --> G1
    VIS -- "LLM + No Decay" --> G2
    VIS -- "Vision + Decay" --> G3
    VIS -- "Vision + No Decay" --> G4
    VIS -- "Projector + Decay" --> G5
    VIS -- "Projector + No Decay" --> G6
```
Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:316-491]()

### Implementation Logic

The `create_optimizer()` function [qwen-vl-finetune/qwenvl/train/trainer.py:316-491]() implements three-tier parameter grouping:

1.  **Decay Classification**: Identifies parameters eligible for weight decay using `get_decay_parameter_names()`, excluding bias and LayerNorm terms [qwen-vl-finetune/qwenvl/train/trainer.py:321-322]().
2.  **Component Identification**: 
    *   Projector parameters contain `"merger"` in their name [qwen-vl-finetune/qwenvl/train/trainer.py:324-326]().
    *   Vision parameters contain `"visual"` in their name [qwen-vl-finetune/qwenvl/train/trainer.py:328-330]().
3.  **Conditional Grouping**: Creates up to 6 groups if both `mm_projector_lr` and `vision_tower_lr` are provided in `TrainingArguments` [qwen-vl-finetune/qwenvl/train/trainer.py:331-484]().

Sources: [qwen-vl-finetune/qwenvl/train/trainer.py:316-491]()

## 3D Rotary Position Embeddings (RoPE)

Qwen-VL models use Multi-modal Rotary Position Embeddings (M-RoPE) that encode three spatial dimensions: temporal (time), height, and width.

### RoPE Variant Comparison

| Function | Model Family | Characteristics |
|----------|--------------|-----------------|
| `get_rope_index_2()` | Qwen2-VL | Basic 3D RoPE implementation [qwen-vl-finetune/qwenvl/data/rope2d.py:407-527]() |
| `get_rope_index_25()` | Qwen2.5-VL | Introduces temporal scaling via `second_per_grid_ts` [qwen-vl-finetune/qwenvl/data/rope2d.py:125-404]() |
| `get_rope_index_3()` | Qwen3-VL | Timestamp-based temporal encoding [qwen-vl-finetune/qwenvl/data/rope2d.py:5-122]() |

### Qwen3VL Timestamp-Based Encoding

Qwen3VL uses explicit timestamps to separate video frames. In `get_rope_index_3`, the `video_grid_thw` is pre-processed to treat each frame as a temporal unit of 1, as the actual temporal information is carried by timestamp tokens [qwen-vl-finetune/qwenvl/data/rope2d.py:16-18]():

```python
if video_grid_thw is not None:
    video_grid_thw = torch.repeat_interleave(video_grid_thw, video_grid_thw[:, 0], dim=0)
    video_grid_thw[:, 0] = 1
```

The function then calculates the grid indices for height (`h_index`) and width (`w_index`) based on the `spatial_merge_size` [qwen-vl-finetune/qwenvl/data/rope2d.py:88-90]().

Sources: [qwen-vl-finetune/qwenvl/data/rope2d.py:5-122]()

## Memory and MoE Considerations

### Gradient Checkpointing
For large-scale fine-tuning, gradient checkpointing is enabled via `training_args.gradient_checkpointing`. The framework ensures that input embeddings require gradients to maintain the backward graph [qwen-vl-finetune/qwenvl/train/train_qwen.py:145-153]().

### MoE-Specific Handling
When fine-tuning Qwen3-VL-MoE (e.g., the 30B-A3B variant), the model is loaded using `Qwen3VLMoeForConditionalGeneration` [qwen-vl-finetune/qwenvl/train/train_qwen.py:104-109](). 

Due to the expert architecture, specific DeepSpeed configurations are used:
*   **ZeRO-2**: Preferred for MoE models to avoid expert-sharding complexities associated with ZeRO-3.
*   **Expert Parallelism**: Managed by the underlying Transformers and DeepSpeed integration.

### Data Packing and Flattening
When `data_flatten` or `data_packing` is enabled in `DataArguments`, the system triggers `replace_qwen2_vl_attention_class()` to ensure the Flash Attention implementation can handle the variable-length packed sequences [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

Sources: [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-110](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-153]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)

</details>



This page provides comprehensive reference material for the Qwen3-VL codebase, including system dependencies, configuration parameters, API interfaces, evaluation settings, and deployment specifications. This reference is intended as a quick lookup guide for developers integrating, deploying, or extending Qwen3-VL systems.

For details, see [Dependencies and Environment](#8.1), [Evaluation Framework](#8.2), [API Reference](#8.3), and [Troubleshooting and FAQ](#8.4).

---

## System Requirements and Dependencies

The Qwen3-VL system requires specific versions of core packages to function correctly. Critical dependencies include `transformers >= 4.57.0`, `qwen-vl-utils == 0.0.14`, and `vllm >= 0.11.0` for high-throughput serving. Hardware requirements vary by model size, with FP8 inference requiring CUDA 12+ on H100/H200 architectures.

For details, see [Dependencies and Environment](#8.1).

### Dependency Resolution Diagram

```mermaid
graph TB
    subgraph "Core Runtime"
        transformers["transformers >= 4.57.0"]
        torch["torch (latest)"]
        accelerate["accelerate"]
    end
    
    subgraph "Vision Processing"
        qwenvlutils["qwen-vl-utils == 0.0.14"]
        decord["decord (optional)"]
        torchcodec["torchcodec == 0.7"]
        torchvision["torchvision >= 0.19.0"]
    end
    
    subgraph "Inference Engines"
        vllm["vllm >= 0.11.0"]
        sglang["sglang"]
        flashattn["flash-attn"]
    end
    
    subgraph "UI Components"
        gradio["gradio == 5.49.1"]
        streamgen["transformers-stream-generator"]
    end
    
    transformers --> torch
    transformers --> accelerate
    qwenvlutils --> decord
    qwenvlutils --> torchcodec
    qwenvlutils --> torchvision
    vllm --> torch
    vllm --> flashattn
    sglang --> torch
    gradio --> transformers
    gradio --> streamgen
    
    Model["Qwen3-VL Models"] --> transformers
    Model --> qwenvlutils
    WebDemo["web_demo_mm.py"] --> gradio
    WebDemo --> Model
    Deployment["Production Serving"] --> vllm
    Deployment --> sglang
```
Sources: [README.md:133-135](), [README.md:863-868](), [docker/Dockerfile-qwen3vl-cu128:5-11]()

---

## Evaluation Framework

Qwen3-VL utilizes a robust evaluation infrastructure for benchmarks such as MMMU, VideoMME, and MathVision. The framework supports high-speed inference via `vLLM` and uses GPT-based judge models (e.g., `gpt-4o`, `gpt-3.5-turbo-0125`) for metric calculation and answer extraction.

For details, see [Evaluation Framework](#8.2).

### Evaluation Workflow Diagram

```mermaid
graph LR
    subgraph "Data Preparation"
        dataset_utils["dataset_utils.py"]
        MMMU_preproc["MMMU_preproc()"]
        format_inputs["Format Inputs"]
    end
    
    subgraph "Inference Engine"
        vllm_engine["LLM (vLLM)"]
        sampling["SamplingParams"]
        run_mmmu["run_mmmu.py (infer)"]
    end
    
    subgraph "Post-processing"
        eval_utils["eval_utils.py"]
        judge_model["OpenAIWrapper / DashScopeWrapper"]
        compute_metrics["Accuracy Calculation"]
    end
    
    dataset_utils --> MMMU_preproc
    MMMU_preproc --> format_inputs
    format_inputs --> run_mmmu
    vllm_engine --> run_mmmu
    sampling --> run_mmmu
    run_mmmu --> eval_utils
    eval_utils --> judge_model
    eval_utils --> compute_metrics
```
Sources: [evaluation/mmmu/run_mmmu.py:1-50](), [evaluation/mmmu/eval_utils.py:13-170](), [evaluation/mmmu/dataset_utils.py:77-94]()

---

## API Reference

The primary programming interfaces include `AutoModelForImageTextToText` for model loading and `AutoProcessor` for multimodal input handling. The `qwen-vl-utils` package provides essential functions like `process_vision_info` to prepare image and video data for the model.

For details, see [API Reference](#8.3).

### API Interface Diagram

```mermaid
graph TB
    subgraph "Model Loading"
        AMFITT["AutoModelForImageTextToText"]
        from_pretrained["from_pretrained()"]
        generate["generate()"]
    end
    
    subgraph "Processor Interface"
        AP["AutoProcessor"]
        apply_chat["apply_chat_template()"]
        call_method["__call__()"]
        batch_decode["batch_decode()"]
    end
    
    subgraph "Input Processing"
        messages["List[Dict] messages"]
        text["str: formatted text"]
        inputs["BatchEncoding"]
    end
    
    subgraph "Vision Utils"
        process_vision["process_vision_info()"]
        fetch_image["fetch_image()"]
        fetch_video["fetch_video()"]
        smart_resize["smart_resize()"]
    end
    
    AMFITT --> from_pretrained
    from_pretrained --> generate
    AP --> apply_chat
    AP --> call_method
    AP --> batch_decode
    
    messages --> apply_chat
    apply_chat --> text
    messages --> process_vision
    process_vision --> fetch_image
    process_vision --> fetch_video
    fetch_image --> smart_resize
    
    text --> call_method
    call_method --> inputs
    inputs --> generate
```
Sources: [README.md:145-194](), [README.md:428-434]()

---

## Troubleshooting and FAQ

Common issues include `transformers` version mismatches, CUDA out-of-memory (OOM) errors during long-context processing, and video decoding failures. Solutions often involve switching video backends (e.g., to `torchcodec`) or adjusting `rope_scaling` factors for Interleaved-MRoPE.

For details, see [Troubleshooting and FAQ](#8.4).

### Configuration Hierarchy Diagram

```mermaid
graph TB
    subgraph "Model Config"
        config_json["config.json"]
        max_pos["max_position_embeddings"]
        rope_config["rope_scaling"]
        token_ids["Special Token IDs"]
    end
    
    subgraph "Processor Config"
        image_proc["image_processor.size"]
        video_proc["video_processor.size"]
        patch_size["patch_size"]
    end
    
    subgraph "Message-Level Config"
        image_params["Image Parameters"]
        video_params["Video Parameters"]
        min_pixels["min_pixels"]
        max_pixels["max_pixels"]
        total_pixels["total_pixels"]
        fps_param["fps"]
    end
    
    subgraph "Runtime Config"
        device_map["device_map"]
        dtype_param["dtype"]
        attn_impl["attn_implementation"]
        gen_config["GenerationConfig"]
    end
    
    config_json --> max_pos
    config_json --> rope_config
    config_json --> token_ids
    
    image_proc --> patch_size
    video_proc --> patch_size
    
    image_params --> min_pixels
    image_params --> max_pixels
    video_params --> total_pixels
    video_params --> fps_param
    
    gen_config --> max_pos
```
Sources: [README.md:768-787](), [README.md:339-409]()

---

## Citation and Licensing

### Citation Format

```bibtex
@article{Qwen3-VL,
    title={Qwen3-VL Technical Report}, 
    author={Shuai Bai and Yuxuan Cai and ...},
    journal={arXiv preprint arXiv:2511.21631},
    year={2025}
}
```
Sources: [README.md:1184-1204]()

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [qwen-vl-utils/requirements-dev.lock](qwen-vl-utils/requirements-dev.lock)
- [qwen-vl-utils/requirements.lock](qwen-vl-utils/requirements.lock)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all Python dependencies, version requirements, and environment setup procedures for the Qwen3-VL repository. It covers dependency specifications for each major component including core inference, vision utilities, web demos, and fine-tuning.

For installation procedures and setup instructions, see [Installation and Setup](#2). For specific deployment environment configurations, see the respective deployment sections: [Local Inference with Transformers](#6.1), [Web Demo Interface](#6.2), [vLLM Server Deployment](#6.3), [SGLang Server Deployment](#6.4), and [Docker Deployment](#6.5).

## Dependency Architecture Overview

The Qwen3-VL repository consists of multiple components with distinct dependency profiles. Each component can be installed independently based on the intended use case.

```mermaid
graph TB
    subgraph "Core Components"
        CORE["Core Inference<br/>transformers + accelerate + torch"]
        UTILS["qwen-vl-utils<br/>Vision preprocessing"]
        WEBDEMO["Web Demo<br/>gradio + transformers"]
        FINETUNE["Fine-tuning<br/>transformers + deepspeed"]
    end
    
    subgraph "Base Dependencies"
        TORCH["torch<br/>PyTorch framework"]
        TORCHVISION["torchvision<br/>Vision operations"]
        HF_TRANSFORMERS["transformers<br/>Model framework"]
        ACCELERATE["accelerate<br/>Distributed training"]
    end
    
    subgraph "Vision Processing Dependencies"
        PIL["pillow<br/>Image handling"]
        REQUESTS["requests<br/>HTTP fetching"]
        NUMPY["numpy<br/>Array operations"]
        PACKAGING["packaging<br/>Version parsing"]
    end
    
    subgraph "Video Backend Options"
        TORCHCODEC["torchcodec<br/>(preferred)"]
        DECORD["decord<br/>(optional)"]
        AV["av/PyAV<br/>(fallback)"]
    end
    
    subgraph "Optional Optimizations"
        FLASH["flash-attn<br/>Flash Attention 2"]
        DEEPSPEED["deepspeed<br/>Distributed optimization"]
        VLLM["vllm<br/>Inference serving"]
        SGLANG["sglang<br/>Alternative serving"]
    end
    
    subgraph "Web Interface"
        GRADIO["gradio==5.49.1<br/>Web UI framework"]
        GRADIO_CLIENT["gradio_client==1.13.3<br/>Client library"]
        STREAM_GEN["transformers-stream-generator<br/>Token streaming"]
    end
    
    CORE --> TORCH
    CORE --> HF_TRANSFORMERS
    CORE --> ACCELERATE
    
    UTILS --> PIL
    UTILS --> REQUESTS
    UTILS --> NUMPY
    UTILS --> PACKAGING
    UTILS --> TORCHCODEC
    UTILS --> DECORD
    UTILS --> AV
    
    WEBDEMO --> GRADIO
    WEBDEMO --> GRADIO_CLIENT
    WEBDEMO --> STREAM_GEN
    WEBDEMO --> CORE
    
    FINETUNE --> CORE
    FINETUNE --> DEEPSPEED
    FINETUNE --> FLASH
    
    HF_TRANSFORMERS --> TORCH
    TORCHVISION --> TORCH
```

**Sources:** [requirements_web_demo.txt:1-12](), [qwen-vl-utils/requirements.lock:1-33](), [qwen-vl-utils/requirements-dev.lock:1-85]()

## Core Transformers Dependencies

The core Qwen3-VL model inference requires the Hugging Face Transformers library with PyTorch backend.

### Required Packages

| Package | Version | Purpose |
|---------|---------|---------|
| `transformers` | Specific commit | Model loading and inference via `AutoModel`/`AutoProcessor` |
| `torch` | ≥2.0 | PyTorch framework for model computation |
| `torchvision` | Compatible with torch | Vision operations and transforms |
| `accelerate` | Latest | Distributed inference and device management |

### Transformers Version Specification

The web demo specifies a precise Transformers commit to ensure compatibility with the latest vision-language features:

```
transformers @ git+https://github.com/huggingface/transformers.git@7aa888b7fa477d13153ffbfe107dfbd6c696014a
```

This pinned version ensures that the model's custom modifications and processor implementations are compatible. For general usage, the latest Transformers release from PyPI is typically sufficient, but this specific commit is verified for the repository's demo capabilities.

**Sources:** [requirements_web_demo.txt:5-8]()

## Vision Utils Dependencies

The `qwen-vl-utils` package handles vision preprocessing and provides format-agnostic input handling. It has a minimal dependency footprint with optional video backend support.

### Dependency Layers

```mermaid
graph TB
    subgraph "qwen-vl-utils Package"
        PACKAGE["qwen-vl-utils<br/>-e file:."]
    end
    
    subgraph "Required Dependencies"
        PIL_DEP["pillow==10.2.0<br/>Image I/O"]
        REQ_DEP["requests==2.28.1<br/>URL fetching"]
        PACK_DEP["packaging==24.1<br/>Version checks"]
    end
    
    subgraph "Optional Video Backends"
        DECORD_DEP["decord==0.6.0<br/>GPU-accelerated decoding"]
        AV_DEP["av==12.3.0<br/>PyAV wrapper"]
        TORCH_VID["torchvision<br/>Native video reader"]
        TORCH_CODE["torchcodec<br/>Fastest backend"]
    end
    
    subgraph "Transitive Dependencies"
        NUMPY_DEP["numpy==1.24.4<br/>via decord"]
        CERT_DEP["certifi==2022.12.7<br/>via requests"]
        CHAR_DEP["charset-normalizer==2.1.1<br/>via requests"]
        IDNA_DEP["idna==3.4<br/>via requests"]
        URLLIB_DEP["urllib3==1.26.13<br/>via requests"]
    end
    
    PACKAGE --> PIL_DEP
    PACKAGE --> REQ_DEP
    PACKAGE --> PACK_DEP
    
    PACKAGE -.->|optional| DECORD_DEP
    PACKAGE -.->|optional| AV_DEP
    PACKAGE -.->|optional| TORCH_VID
    PACKAGE -.->|optional| TORCH_CODE
    
    DECORD_DEP --> NUMPY_DEP
    REQ_DEP --> CERT_DEP
    REQ_DEP --> CHAR_DEP
    REQ_DEP --> IDNA_DEP
    REQ_DEP --> URLLIB_DEP
```

### Core Requirements

The base `qwen-vl-utils` installation requires only four direct dependencies:

- **pillow** (10.2.0): Handles `PIL.Image` objects for image loading and manipulation [qwen-vl-utils/requirements.lock:27-28]().
- **requests** (2.28.1): Fetches images and videos from HTTP/HTTPS URLs [qwen-vl-utils/requirements.lock:29-30]().
- **packaging** (24.1): Parses version strings for backend compatibility checks [qwen-vl-utils/requirements.lock:25-26]().
- **numpy** (1.24.4): Array operations for video frame handling, primarily via decord [qwen-vl-utils/requirements.lock:23-24]().

### Video Backend Selection

The package supports multiple video decoding backends with automatic fallback:

1. **torchcodec** (preferred): Fastest GPU-accelerated decoding.
2. **decord** (0.6.0): GPU-accelerated with CUDA support, specified in lock files with `features: ["decord"]` [qwen-vl-utils/requirements.lock:19-20]().
3. **av/PyAV** (12.3.0): CPU-based fallback, always available in locked environments [qwen-vl-utils/requirements.lock:13-14]().
4. **torchvision**: Native PyTorch video reader, available when torch is installed.

**Sources:** [qwen-vl-utils/requirements.lock:12-33](), [qwen-vl-utils/requirements-dev.lock:12-85]()

## Web Demo Dependencies

The Gradio-based web interface (`web_demo_mm.py`) requires additional dependencies for the interactive UI and streaming inference.

### Package Specifications

| Package | Version | Purpose |
|---------|---------|---------|
| `gradio` | 5.49.1 | Web UI framework with chatbot component [requirements_web_demo.txt:2]() |
| `gradio_client` | 1.13.3 | Client library for Gradio apps [requirements_web_demo.txt:3]() |
| `transformers-stream-generator` | 0.0.5 | Streaming token generation for real-time responses [requirements_web_demo.txt:4]() |

### Backend Integration

The web demo supports two primary backends: HuggingFace (`hf`) and `vLLM` [web_demo_mm.py:48-52]().

- **HuggingFace Backend**: Uses standard `AutoModelForImageTextToText` [web_demo_mm.py:97-102]().
- **vLLM Backend**: Requires `vllm` and `qwen_vl_utils` to be installed [web_demo_mm.py:15-21](). It uses the `LLM` class for high-throughput inference [web_demo_mm.py:77-84]().

### Version Pinning Strategy

The web demo uses **exact version pinning** for Gradio packages (5.49.1, 1.13.3) to ensure UI compatibility. Core ML packages (torch, torchvision, accelerate) are **unpinned** in the requirement file, allowing users to install versions compatible with their hardware [requirements_web_demo.txt:6-8]().

**Sources:** [requirements_web_demo.txt:1-12](), [web_demo_mm.py:15-21](), [web_demo_mm.py:66-105]()

## CUDA and GPU Dependencies

When `torch` is installed with CUDA support, it includes numerous NVIDIA libraries as transitive dependencies. The `qwen-vl-utils` development lockfile provides a snapshot of a verified CUDA 12.1 environment.

### CUDA Dependency Chain

```mermaid
graph TB
    subgraph "PyTorch Installation"
        TORCH["torch==2.4.0"]
    end
    
    subgraph "NVIDIA CUDA Runtime Libraries"
        CUBLAS["nvidia-cublas-cu12==12.1.3.1"]
        CUDNN["nvidia-cudnn-cu12==9.1.0.70"]
        CUFFT["nvidia-cufft-cu12==11.0.2.54"]
        CURAND["nvidia-curand-cu12==10.3.2.106"]
        CUSOLVER["nvidia-cusolver-cu12==11.4.5.107"]
        CUSPARSE["nvidia-cusparse-cu12==12.1.0.106"]
        NCCL["nvidia-nccl-cu12==2.20.5"]
    end
    
    subgraph "CUDA Core Components"
        CUPTI["nvidia-cuda-cupti-cu12==12.1.105"]
        NVRTC["nvidia-cuda-nvrtc-cu12==12.1.105"]
        RUNTIME["nvidia-cuda-runtime-cu12==12.1.105"]
        NVTX["nvidia-nvtx-cu12==12.1.105"]
    end
    
    subgraph "Additional Libraries"
        NVJIT["nvidia-nvjitlink-cu12==12.6.68"]
        TRITON["triton==3.0.0"]
    end
    
    TORCH --> CUBLAS
    TORCH --> CUDNN
    TORCH --> CUFFT
    TORCH --> CURAND
    TORCH --> CUSOLVER
    TORCH --> CUSPARSE
    TORCH --> NCCL
    TORCH --> CUPTI
    TORCH --> NVRTC
    TORCH --> RUNTIME
    TORCH --> NVTX
    TORCH --> TRITON
    
    CUDNN --> CUBLAS
    CUSOLVER --> CUBLAS
    CUSOLVER --> CUSPARSE
    CUSOLVER --> NVJIT
    CUSPARSE --> NVJIT
```

These dependencies are automatically managed by PyTorch's CUDA distributions. The specific versions shown are from the `qwen-vl-utils` development environment with `torch==2.4.0` [qwen-vl-utils/requirements-dev.lock:76]() and CUDA 12.1 libraries [qwen-vl-utils/requirements-dev.lock:39-66]().

**Sources:** [qwen-vl-utils/requirements-dev.lock:39-82]()

## Environment Variable Configuration

The system relies on specific environment variables for runtime behavior, particularly when using the vLLM backend.

| Variable | Usage | Source |
|----------|-------|--------|
| `VLLM_WORKER_MULTIPROC_METHOD` | Set to `'spawn'` to ensure correct initialization of vLLM workers during multi-GPU inference. | [web_demo_mm.py:71]() |

## Docker Environment

For containerized deployment, the repository provides scripts to pull pre-built images.

- **Image Name**: `qwenllm/qwenvl:qwen3vl-cu128` [docker/docker_web_demo.sh:5]()
- **Runtime Command**: The container runs `web_demo_mm.py` with the provided checkpoint [docker/docker_web_demo.sh:59-60]().
- **Volume Mounting**: The model weights are typically mounted from the host to `/data/shared/Qwen/checkpoint` [docker/docker_web_demo.sh:58]().

**Sources:** [docker/docker_web_demo.sh:5-60]()

## Optional Performance Dependencies

### Flash Attention 2
The `flash-attn` package is recommended for optimized attention computation. In the web demo, it can be enabled via the `--flash-attn2` flag [web_demo_mm.py:34-37](), which triggers the `attn_implementation='flash_attention_2'` parameter during model loading [web_demo_mm.py:96-100]().

### vLLM Integration
vLLM is utilized for high-performance serving. The web demo checks for `vLLM` availability and `qwen_vl_utils` for vision info processing [web_demo_mm.py:15-21](). When using vLLM, users can configure:
- `gpu_memory_utilization` (default: 0.70) [web_demo_mm.py:53-56]()
- `tensor_parallel_size` [web_demo_mm.py:57-60]()

**Sources:** [web_demo_mm.py:15-21](), [web_demo_mm.py:34-60](), [web_demo_mm.py:96-100](), [requirements_web_demo.txt:10-12]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/MathVision/README.md](evaluation/MathVision/README.md)
- [evaluation/MathVision/common_utils.py](evaluation/MathVision/common_utils.py)
- [evaluation/MathVision/dataset_utils.py](evaluation/MathVision/dataset_utils.py)
- [evaluation/MathVision/eval_instruct.sh](evaluation/MathVision/eval_instruct.sh)
- [evaluation/MathVision/eval_think.sh](evaluation/MathVision/eval_think.sh)
- [evaluation/MathVision/eval_utils.py](evaluation/MathVision/eval_utils.py)
- [evaluation/MathVision/infer_instruct.sh](evaluation/MathVision/infer_instruct.sh)
- [evaluation/MathVision/infer_think.sh](evaluation/MathVision/infer_think.sh)
- [evaluation/MathVision/requirements.txt](evaluation/MathVision/requirements.txt)
- [evaluation/MathVision/run_mathv.py](evaluation/MathVision/run_mathv.py)
- [evaluation/ODinW-13/README.md](evaluation/ODinW-13/README.md)
- [evaluation/ODinW-13/dataset_utils.py](evaluation/ODinW-13/dataset_utils.py)
- [evaluation/ODinW-13/eval_instruct.sh](evaluation/ODinW-13/eval_instruct.sh)
- [evaluation/ODinW-13/eval_think.sh](evaluation/ODinW-13/eval_think.sh)
- [evaluation/ODinW-13/eval_utils.py](evaluation/ODinW-13/eval_utils.py)
- [evaluation/ODinW-13/infer_instruct.sh](evaluation/ODinW-13/infer_instruct.sh)
- [evaluation/ODinW-13/infer_think.sh](evaluation/ODinW-13/infer_think.sh)
- [evaluation/ODinW-13/requirements.txt](evaluation/ODinW-13/requirements.txt)
- [evaluation/ODinW-13/run_odinw.py](evaluation/ODinW-13/run_odinw.py)
- [evaluation/RealWorldQA/README.md](evaluation/RealWorldQA/README.md)
- [evaluation/RealWorldQA/common_utils.py](evaluation/RealWorldQA/common_utils.py)
- [evaluation/RealWorldQA/dataset_utils.py](evaluation/RealWorldQA/dataset_utils.py)
- [evaluation/RealWorldQA/eval_instruct.sh](evaluation/RealWorldQA/eval_instruct.sh)
- [evaluation/RealWorldQA/eval_think.sh](evaluation/RealWorldQA/eval_think.sh)
- [evaluation/RealWorldQA/eval_utils.py](evaluation/RealWorldQA/eval_utils.py)
- [evaluation/RealWorldQA/infer_instruct.sh](evaluation/RealWorldQA/infer_instruct.sh)
- [evaluation/RealWorldQA/infer_think.sh](evaluation/RealWorldQA/infer_think.sh)
- [evaluation/RealWorldQA/requirements.txt](evaluation/RealWorldQA/requirements.txt)
- [evaluation/RealWorldQA/run_realworldqa.py](evaluation/RealWorldQA/run_realworldqa.py)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/VideoMME/dataset_utils.py](evaluation/VideoMME/dataset_utils.py)
- [evaluation/VideoMME/eval_instruct.sh](evaluation/VideoMME/eval_instruct.sh)
- [evaluation/VideoMME/eval_think.sh](evaluation/VideoMME/eval_think.sh)
- [evaluation/VideoMME/eval_utils.py](evaluation/VideoMME/eval_utils.py)
- [evaluation/VideoMME/infer_instruct.sh](evaluation/VideoMME/infer_instruct.sh)
- [evaluation/VideoMME/infer_think.sh](evaluation/VideoMME/infer_think.sh)
- [evaluation/VideoMME/requirements.txt](evaluation/VideoMME/requirements.txt)
- [evaluation/VideoMME/run_videomme.py](evaluation/VideoMME/run_videomme.py)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/common_utils.py](evaluation/mmmu/common_utils.py)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_instruct.sh](evaluation/mmmu/eval_instruct.sh)
- [evaluation/mmmu/eval_think.sh](evaluation/mmmu/eval_think.sh)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [evaluation/mmmu/infer_instruct.sh](evaluation/mmmu/infer_instruct.sh)
- [evaluation/mmmu/infer_think.sh](evaluation/mmmu/infer_think.sh)
- [evaluation/mmmu/requirements.txt](evaluation/mmmu/requirements.txt)
- [evaluation/mmmu/run_mmmu.py](evaluation/mmmu/run_mmmu.py)

</details>



## Purpose and Scope

The Evaluation Framework provides a high-performance system for benchmarking Qwen3-VL models across diverse multimodal tasks, including **MMMU** (multi-discipline understanding), **VideoMME** (video understanding), **MathVision** (mathematical reasoning), **ODinW-13** (object detection), and **RealWorldQA**. 

The framework leverages **vLLM** for high-speed batch inference [evaluation/VideoMME/run_videomme.py:16-16]() and supports both standard **Instruct** models and **Thinking** models (which utilize extended reasoning steps). Evaluation is conducted via a hybrid approach of rule-based parsing and external LLM judges (e.g., GPT-4o) [evaluation/VideoMME/eval_utils.py:181-192]().

## System Architecture

The framework is structured into modular components that handle data loading, video/image preprocessing, vLLM-optimized inference, and multi-threaded evaluation.

**Evaluation Data Flow & Code Entity Map**

```mermaid
graph TB
    subgraph "Data Preparation Space"
        DS["dataset_utils.py"]
        LOAD["load_videomme_dataset()"]
        BUILD["build_videomme_prompt()"]
    end

    subgraph "Inference Space (vLLM)"
        RUN["run_videomme.py"]
        VLLM["vllm.LLM"]
        PROC["prepare_inputs_for_vllm()"]
        GEN["llm.generate()"]
    end

    subgraph "Evaluation Space (Judge)"
        EVAL["eval_utils.py"]
        JUDGE["build_judge()"]
        SINGLE["eval_single_sample()"]
        API["DashScopeWrapper / OpenAIWrapper"]
    end

    subgraph "Storage"
        PRED["predictions.jsonl"]
        CSV["results.csv"]
    end

    LOAD --> BUILD
    BUILD --> PROC
    PROC --> GEN
    GEN --> PRED
    PRED --> SINGLE
    JUDGE --> SINGLE
    SINGLE --> API
    SINGLE --> CSV
```
**Sources:** [evaluation/VideoMME/run_videomme.py:60-213](), [evaluation/VideoMME/dataset_utils.py:8-27](), [evaluation/VideoMME/eval_utils.py:181-192]()

## Inference Infrastructure

The inference pipeline is built on `vLLM` to maximize throughput via automatic batching and PagedAttention.

### Video & Image Processing
For video benchmarks like VideoMME, the framework uses `decord` for frame extraction and `pysubs2` for subtitle alignment [evaluation/VideoMME/dataset_utils.py:42-87]().

*   **Frame Sampling:** Controlled by `--fps`, `--min-frames`, and `--max-frames` [evaluation/VideoMME/dataset_utils.py:29-58]().
*   **Resolution Scaling:** Controlled by `--min-pixels`, `--max-pixels`, and `--total-pixels` to manage visual token budget [evaluation/VideoMME/dataset_utils.py:89-106]().
*   **vLLM Integration:** The function `prepare_inputs_for_vllm` utilizes `qwen_vl_utils.process_vision_info` to generate the necessary `multi_modal_data` and `mm_processor_kwargs` for the vLLM engine [evaluation/VideoMME/run_videomme.py:27-58]().

### Thinking Model Support
For models with internal reasoning (Thinking editions), the inference script handles the `` tag [evaluation/VideoMME/run_videomme.py:190-192]().

**Inference Configuration Parameters**

| Category | Parameter | Description |
| :--- | :--- | :--- |
| **vLLM** | `tensor-parallel-size` | Number of GPUs for model sharding [evaluation/VideoMME/run_videomme.py:130-130]() |
| **Vision** | `max-frames` | Upper limit of frames extracted per video (default 512) [evaluation/VideoMME/README.md:150-150]() |
| **Generation** | `presence-penalty` | Used to reduce repetition in long outputs [evaluation/VideoMME/run_videomme.py:109-110]() |

**Sources:** [evaluation/VideoMME/run_videomme.py:27-58](), [evaluation/VideoMME/dataset_utils.py:29-58](), [evaluation/VideoMME/README.md:139-170]()

## Evaluation & Judging Pipeline

After inference, the results are scored. The framework prioritizes rule-based extraction but falls back to LLM-based judging for complex responses.

**Judge Model Code Interaction**

```mermaid
graph LR
    subgraph "Logic: eval_utils.py"
        ESS["eval_single_sample()"]
        EAI["extract_answer_from_item()"]
        RB["Rule-based extraction"]
    end

    subgraph "API Wrappers"
        DSW["DashScopeWrapper"]
        OAW["OpenAIWrapper"]
    end

    subgraph "External"
        DS_API["Alibaba DashScope"]
        GPT_API["OpenAI API"]
    end

    ESS --> EAI
    EAI -- "If Rule Fails" --> DSW
    EAI -- "If Rule Fails" --> OAW
    DSW --> DS_API
    OAW --> GPT_API
```
**Sources:** [evaluation/VideoMME/eval_utils.py:181-220](), [evaluation/mmmu/eval_utils.py:158-170]()

### Answer Extraction Logic
1.  **Rule-Based:** `can_infer_option` uses string pattern matching to find multiple-choice letters (A, B, C, D) in the model's output [evaluation/mmmu/eval_utils.py:171-232]().
2.  **Judge-Based:** If the model output is ambiguous, `extract_answer_from_item` sends the question, choices, and model response to a judge (e.g., `gpt-3.5-turbo-0125`) to identify the intended choice [evaluation/VideoMME/eval_utils.py:181-183]().

### API Configuration
Judge models require environment variables for authentication:
*   **DashScope:** `CHATGPT_DASHSCOPE_API_KEY` and `DASHSCOPE_API_BASE` [evaluation/VideoMME/README.md:51-57]().
*   **OpenAI-Compatible:** `MIT_SPIDER_TOKEN` and `MIT_SPIDER_URL` [evaluation/VideoMME/README.md:59-63]().

**Sources:** [evaluation/VideoMME/eval_utils.py:36-180](), [evaluation/mmmu/eval_utils.py:171-232]()

## Supported Benchmarks

The repository includes specialized logic for several benchmarks:

| Benchmark | Directory | Key Feature |
| :--- | :--- | :--- |
| **VideoMME** | `evaluation/VideoMME/` | Multi-duration video understanding with subtitle support [evaluation/VideoMME/README.md:1-13]() |
| **MMMU** | `evaluation/mmmu/` | Massive multi-discipline multimodal understanding [evaluation/mmmu/README.md:1-12]() |
| **MathVision** | `evaluation/MathVision/` | Mathematical reasoning in visual contexts |
| **ODinW-13** | `evaluation/ODinW-13/` | Object detection in the wild (13 datasets) |
| **RealWorldQA** | `evaluation/RealWorldQA/` | Real-world spatial and situational reasoning |

### MMMU Specifics
The MMMU pipeline includes a preprocessing step `MMMU_preproc` that reformulates open-ended questions into multiple-choice formats to ensure consistency during evaluation [evaluation/mmmu/dataset_utils.py:77-94]().

**Sources:** [evaluation/VideoMME/README.md:1-13](), [evaluation/mmmu/dataset_utils.py:77-94]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [qwen-vl-utils/.python-version](qwen-vl-utils/.python-version)
- [qwen-vl-utils/README.md](qwen-vl-utils/README.md)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/__init__.py](qwen-vl-utils/src/qwen_vl_utils/__init__.py)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page provides detailed API documentation for the core classes, functions, and configuration parameters in the Qwen3-VL codebase. It covers the primary interfaces for model loading, input processing, and inference.

For practical usage examples, see [Quick Start Guide](#3). For deployment configurations, see [Deployment](#6). For fine-tuning parameters, see [Fine-tuning](#7).

## Core API Components

The Qwen3-VL API is organized into three main layers: model interfaces, processors, and vision utilities. The following diagram illustrates the relationship between these components:

### API Component Architecture
```mermaid
graph TB
    subgraph "Model API"
        AMI["AutoModelForImageTextToText"]
        ModelGen["model.generate()"]
    end
    
    subgraph "Processor API"
        AP["AutoProcessor"]
        ACT["apply_chat_template()"]
        ImgProc["ImageProcessor"]
        VidProc["VideoProcessor"]
        Tok["Tokenizer"]
    end
    
    subgraph "Vision Utils API"
        PVI["process_vision_info()"]
        FI["fetch_image()"]
        FV["fetch_video()"]
        SR["smart_resize()"]
    end
    
    subgraph "Input/Output"
        Msgs["messages"]
        Inputs["input_ids, pixel_values"]
        Output["generated_ids"]
    end
    
    Msgs --> PVI
    Msgs --> ACT
    PVI --> FI
    PVI --> FV
    FI --> SR
    FV --> SR
    
    ACT --> Tok
    ImgProc --> Inputs
    VidProc --> Inputs
    Tok --> Inputs
    
    AP --> ACT
    AP --> ImgProc
    AP --> VidProc
    AP --> Tok
    
    Inputs --> ModelGen
    AMI --> ModelGen
    ModelGen --> Output
```

**Sources:** [README.md:124-194](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:1-7]()

---

## Model API

### AutoModelForImageTextToText

The main class for loading and running Qwen3-VL models. Note that depending on the specific model version, this may resolve to `Qwen2VLForConditionalGeneration`, `Qwen2_5_VLForConditionalGeneration`, or `Qwen3VLForConditionalGeneration`.

#### from_pretrained()

Loads a Qwen3-VL model from a checkpoint.

**Signature:**
```python
AutoModelForImageTextToText.from_pretrained(
    pretrained_model_name_or_path: str,
    *,
    dtype: Union[str, torch.dtype] = "auto",
    device_map: Union[str, Dict] = "auto",
    attn_implementation: str = "eager",
    torch_dtype: Optional[torch.dtype] = None,
    trust_remote_code: bool = False,
    **kwargs
) -> Qwen3VLForConditionalGeneration
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrained_model_name_or_path` | `str` | Model identifier from HuggingFace Hub (e.g., `"Qwen/Qwen3-VL-8B-Instruct"`) or local path |
| `dtype` | `str` or `torch.dtype` | Data type for model weights. Options: `"auto"`, `torch.float16`, `torch.bfloat16`, `torch.float32` |
| `device_map` | `str` or `dict` | Device placement strategy. `"auto"` enables automatic multi-GPU distribution |
| `attn_implementation` | `str` | Attention implementation. Options: `"eager"` (default), `"flash_attention_2"`, `"sdpa"` |
| `trust_remote_code` | `bool` | Whether to trust remote code execution (required for custom model code) |

**Sources:** [README.md:124-135](), [qwen-vl-utils/README.md:99-100]()

#### model.generate()

Generates text based on multimodal inputs.

**Signature:**
```python
model.generate(
    input_ids: torch.Tensor,
    pixel_values: Optional[torch.Tensor] = None,
    pixel_values_videos: Optional[torch.Tensor] = None,
    image_grid_thw: Optional[torch.Tensor] = None,
    video_grid_thw: Optional[torch.Tensor] = None,
    attention_mask: Optional[torch.Tensor] = None,
    **kwargs
) -> torch.Tensor
```

**Sources:** [qwen-vl-utils/README.md:48-49](), [qwen-vl-utils/README.md:92-93]()

---

## Processor API

### AutoProcessor

The unified processor that handles tokenization, image processing, and video processing.

#### apply_chat_template()

Converts conversation messages into model input format.

**Signature:**
```python
processor.apply_chat_template(
    messages: Union[List[Dict], List[List[Dict]]],
    *,
    tokenize: bool = True,
    add_generation_prompt: bool = False,
    **kwargs
) -> Union[str, Dict[str, torch.Tensor]]
```

**Sources:** [qwen-vl-utils/README.md:44-46](), [qwen-vl-utils/README.md:88-90](), [qwen-vl-utils/README.md:126-128]()

---

## Vision Processing Utilities API

The `qwen-vl-utils` package provides low-level vision processing functions that give fine-grained control over image and video inputs.

### process_vision_info()

Main function for extracting and processing visual content from messages.

**Signature:**
```python
def process_vision_info(
    conversations: Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]],
    return_video_kwargs: bool = False,
    image_patch_size: int = 14,
) -> Tuple[
    Optional[List[Image.Image]], 
    Optional[List[Union[torch.Tensor, Tuple[torch.Tensor, Dict]]]], 
    Optional[Dict[str, Any]]
]
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:501-534]()

### Vision Utility Data Flow
```mermaid
sequenceDiagram
    participant U as User/Processor
    participant P as process_vision_info
    participant FI as fetch_image
    participant FV as fetch_video
    participant SR as smart_resize

    U->>P: calls with messages
    P->>FI: for each image element
    FI->>SR: calculate resized_height, resized_width
    SR-->>FI: h_bar, w_bar
    FI-->>P: PIL Image
    P->>FV: for each video element
    FV->>SR: calculate resized_height, resized_width
    SR-->>FV: h_bar, w_bar
    FV-->>P: Video Tensor/Metadata
    P-->>U: (images, videos, video_kwargs)
```

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-142](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:403-534]()

### smart_resize()

Calculates optimal resize dimensions for images/video frames while maintaining aspect ratio and ensuring divisibility by a factor.

**Signature:**
```python
def smart_resize(
    height: int, 
    width: int, 
    factor: int, 
    min_pixels: Optional[int] = None, 
    max_pixels: Optional[int] = None
) -> Tuple[int, int]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `height` | `int` | Original height |
| `width` | `int` | Original width |
| `factor` | `int` | Dimension must be divisible by this (patch_size * SPATIAL_MERGE_SIZE) |
| `min_pixels` | `int` | Minimum total pixels (default: IMAGE_MIN_TOKEN_NUM * factor^2) |
| `max_pixels` | `int` | Maximum total pixels (default: IMAGE_MAX_TOKEN_NUM * factor^2) |

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-81]()

### Vision Processing Constants

These constants define the boundaries for visual tokenization.

| Constant | Value | Description |
|----------|-------|-------------|
| `SPATIAL_MERGE_SIZE` | 2 | Factor for spatial token merging |
| `IMAGE_MIN_TOKEN_NUM` | 4 | Minimum visual tokens per image |
| `IMAGE_MAX_TOKEN_NUM` | 16384 | Maximum visual tokens per image |
| `VIDEO_MIN_TOKEN_NUM` | 128 | Minimum visual tokens per video |
| `VIDEO_MAX_TOKEN_NUM` | 768 | Maximum visual tokens per video |
| `FPS` | 2.0 | Default frames per second for video sampling |
| `FRAME_FACTOR` | 2 | Frame count must be divisible by this |
| `MAX_RATIO` | 200 | Maximum aspect ratio allowed before raising ValueError |

**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:24-34]()

---

## Configuration Parameters

### RoPE Scaling Configuration

Qwen3-VL uses **Interleaved-MRoPE** for full-frequency allocation over time, width, and height.

**Key Architecture Updates:**
1. **Interleaved-MRoPE**: Enhances long-horizon video reasoning [README.md:50-50]().
2. **DeepStack**: Fuses multi-level ViT features for fine-grained details [README.md:52-52]().
3. **Text–Timestamp Alignment**: Precise event localization for video [README.md:54-54]().

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_SEQ_LEN` | `128000` | Sequence length used to estimate token budgets [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:37-37](). |
| `VIDEO_MAX_PIXELS` | - | Max tokens a model can accept for video [qwen-vl-utils/README.md:61-61](). |

**Sources:** [README.md:50-55](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:37-37]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [docker/docker_web_demo.sh](docker/docker_web_demo.sh)
- [qwen-vl-finetune/README.md](qwen-vl-finetune/README.md)
- [qwen-vl-finetune/qwenvl/train/argument.py](qwen-vl-finetune/qwenvl/train/argument.py)
- [qwen-vl-finetune/scripts/sft_30a3b_lora.sh](qwen-vl-finetune/scripts/sft_30a3b_lora.sh)
- [requirements_web_demo.txt](requirements_web_demo.txt)
- [web_demo_mm.py](web_demo_mm.py)

</details>



This page provides solutions to common issues encountered when using Qwen3-VL models and answers frequently asked questions about installation, inference, fine-tuning, and deployment. It addresses the technical nuances of the Qwen3-VL architecture, including its Dense/MoE variants and Instruct/Thinking editions.

---

## Common Error Patterns and Their Origins

The following diagram maps common error categories to the system components where they typically occur:

```mermaid
graph TB
    subgraph UserActions["User Actions"]
        Install["pip install"]
        LoadModel["AutoModelForImageTextToText.from_pretrained()"]
        ProcessVision["process_vision_info()"]
        Generate["model.generate()"]
        FineTune["train_qwen.py"]
        Deploy["web_demo_mm.py / vLLM"]
    end
    
    subgraph ErrorCategories["Error Categories"]
        DependencyErr["Dependency Conflicts"]
        CUDAErr["CUDA/GPU Errors"]
        OOMErr["Out of Memory"]
        VisionErr["Vision Processing Errors"]
        ConfigErr["Configuration Errors"]
        TrainingErr["Training Failures"]
    end
    
    subgraph CodeComponents["Code Components"]
        Transformers["transformers.AutoModelForImageTextToText"]
        FlashAttn["flash_attn"]
        QwenVLUtils["qwen_vl_utils.process_vision_info"]
        VideoBackend["decord/torchvision/torchcodec"]
        Trainer["qwenvl/train/trainer.py"]
        DeepSpeed["deepspeed"]
        Processor["AutoProcessor"]
    end
    
    Install --> DependencyErr
    LoadModel --> CUDAErr
    LoadModel --> OOMErr
    ProcessVision --> VisionErr
    Generate --> OOMErr
    FineTune --> TrainingErr
    FineTune --> ConfigErr
    Deploy --> ConfigErr
    
    DependencyErr --> FlashAttn
    DependencyErr --> VideoBackend
    CUDAErr --> Transformers
    OOMErr --> Transformers
    VisionErr --> QwenVLUtils
    VisionErr --> VideoBackend
    ConfigErr --> Processor
    ConfigErr --> DeepSpeed
    TrainingErr --> Trainer
    TrainingErr --> DeepSpeed
```

Sources: [README.md:1-850](), [qwen-vl-finetune/README.md:1-319]()

---

## Installation Issues

### Flash Attention Installation Failures

**Symptom**: Installation fails with compilation errors when installing `flash-attn`.

**Solutions**:

1. **Pre-built wheels not available**: Flash Attention 2 requires compilation for your specific CUDA version.
```bash
# Use --no-build-isolation to avoid build issues
pip install -U flash-attn --no-build-isolation
```

2. **CUDA version mismatch**: Ensure your CUDA version is compatible (11.8+ or 12.1+).
```bash
# Check CUDA version
nvidia-smi
nvcc --version

# Install appropriate PyTorch version first
pip install torch==2.6.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

3. **Skip Flash Attention**: You can use the model without Flash Attention (slower but functional).
```python
# Load without flash attention
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct",
    dtype="auto",
    device_map="auto"
    # Do not specify attn_implementation="flash_attention_2"
)
```

Sources: [README.md:740-761](), [requirements_web_demo.txt:11-12]()

### Video Backend Installation Issues

**Symptom**: Video processing fails or `decord` cannot be installed.

**Solutions**:

1. **Use torchcodec backend** (recommended for Qwen3-VL):
```bash
pip install torchcodec==0.7
export FORCE_QWENVL_VIDEO_READER=torchcodec
```

2. **Use torchvision backend** (slower but always available):
```bash
# torchvision is installed with PyTorch
export FORCE_QWENVL_VIDEO_READER=torchvision
```

3. **Install decord from source** (Linux only):
```bash
git clone --recursive https://github.com/dmlc/decord
cd decord
mkdir build && cd build
cmake .. -DUSE_CUDA=ON
make
cd ../python
pip install -e .
```

**Backend compatibility table**:

| Backend | HTTP | HTTPS | Speed | Maintenance |
|---------|------|-------|-------|-------------|
| torchcodec | ✅ | ✅ | Fast | Active |
| torchvision >= 0.19.0 | ✅ | ✅ | Slow | Active |
| torchvision < 0.19.0 | ❌ | ❌ | Slow | Active |
| decord | ✅ | ❌ | Fast | Inactive |

Sources: [README.md:668-685](), [docker/Dockerfile-qwen3vl-cu128:8-8]()

### Transformers Version Mismatch

**Symptom**: `AttributeError` or model loading failures. Qwen3-VL requires a specific commit or a very recent version of transformers to support the latest architectural updates like `Interleaved-MRoPE`.

**Solution**: 
```bash
# Use the specific commit recommended in requirements
pip install git+https://github.com/huggingface/transformers.git@7aa888b7fa477d13153ffbfe107dfbd6c696014a
```

Sources: [requirements_web_demo.txt:5-5](), [docker/Dockerfile-qwen3vl-cu128:6-6]()

---

## Model Loading and Inference Issues

### Out of Memory Errors During Model Loading

**Symptom**: `torch.cuda.OutOfMemoryError` or `CUDA out of memory`.

**Solutions**:

```mermaid
graph TD
    OOM["OOM Error"]
    CheckModel["Check Model Size"]
    CheckGPU["Check GPU Memory"]
    
    Solution1["Use smaller model variant"]
    Solution2["Enable quantization"]
    Solution3["Use CPU offloading"]
    Solution4["Use multi-GPU"]
    
    OOM --> CheckModel
    OOM --> CheckGPU
    
    CheckModel --> |"235B/30B model"| Solution1
    CheckModel --> |"Any model"| Solution2
    CheckGPU --> |"<24GB"| Solution1
    CheckGPU --> |"24-48GB"| Solution3
    CheckGPU --> |"Multiple GPUs"| Solution4
    
    Solution1 --> Use2B["Load Qwen3-VL-2B-Instruct"]
    Solution1 --> Use4B["Load Qwen3-VL-4B-Instruct"]
    
    Solution2 --> FP8["Use FP8 quantized model"]
    Solution2 --> AWQ["Use AWQ quantization"]
    
    Solution3 --> CPUOffload["device_map='cpu'"]
    
    Solution4 --> TensorParallel["Tensor parallelism"]
```

1. **Use smaller model**: Qwen3-VL scales from edge to cloud.
```python
# Instead of 235B, use smaller variant like 2B or 8B
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    dtype="auto",
    device_map="auto"
)
```

2. **Use FP8 quantized models**:
```python
# FP8 models are available for Qwen3-VL in the HF collection
model = AutoModelForImageTextToText.from_pretrained(
    "Qwen/Qwen3-VL-235B-A22B-Instruct-FP8",
    dtype=torch.float8_e4m3fn,
    device_map="auto"
)
```

3. **Enable CPU offloading in Demo**:
```bash
python web_demo_mm.py --cpu-only
```

4. **Use tensor parallelism via vLLM**:
```bash
python web_demo_mm.py --backend vllm --tensor-parallel-size 4 --gpu-memory-utilization 0.7
```

Sources: [README.md:65-69](), [web_demo_mm.py:32-60](), [web_demo_mm.py:90-93]()

### Out of Memory During Inference

**Symptom**: OOM error when calling `model.generate()`.

**Solutions**:

1. **Reduce visual token budget**: Qwen3-VL uses `DeepStack` and `Interleaved-MRoPE` which can be memory intensive at high resolutions.
```python
# Limit pixels in DataArguments for fine-tuning
# Default max_pixels is often 28 * 28 * 576
--max_pixels 50176  # Example reduced value
```

2. **Reduce video frame count**:
```python
# Limit frames in DataArguments
--video_max_frames 8
--video_fps 2
```

3. **Use gradient checkpointing**:
```bash
# In training scripts
--gradient_checkpointing True
```

Sources: [qwen-vl-finetune/qwenvl/train/argument.py:19-25](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:60-60]()

---

## Vision Processing Issues

### qwen-vl-utils Errors

**Symptom**: `process_vision_info()` fails or returns unexpected results.

**Solutions**:

1. **Correct patch_size**: Qwen3-VL uses a patch size of 16.
```python
from qwen_vl_utils import process_vision_info

# In web_demo_mm.py
image_inputs, video_inputs, video_kwargs = process_vision_info(
    messages,
    image_patch_size=processor.image_processor.patch_size,
    return_video_kwargs=True,
    return_video_metadata=True
)
```

2. **Backend Mismatch**: Ensure `vLLM` and `hf` backends are handled correctly as they have different input requirements.
```python
# vLLM requires specific formatting
if args.backend == 'vllm':
    # Prepare inputs for vLLM engine
    # [web_demo_mm.py:178-186]
```

Sources: [web_demo_mm.py:181-186](), [docker/Dockerfile-qwen3vl-cu128:7-7]()

---

## Fine-tuning Issues

### Training Crashes at Start

```mermaid
graph TD
    TrainCrash["Training Crash"]
    
    CheckData["Check Dataset"]
    CheckGPU["Check GPU Memory"]
    CheckConfig["Check Config"]
    
    DataIssue["Dataset Format Error"]
    OOMIssue["OOM Error"]
    ConfigIssue["Config Error"]
    
    FixData["Validate JSON format"]
    ReduceBS["Reduce batch_size"]
    FixDeepSpeed["Fix DeepSpeed config"]
    
    TrainCrash --> CheckData
    TrainCrash --> CheckGPU
    TrainCrash --> CheckConfig
    
    CheckData --> DataIssue
    CheckGPU --> OOMIssue
    CheckConfig --> ConfigIssue
    
    DataIssue --> FixData
    OOMIssue --> ReduceBS
    ConfigIssue --> FixDeepSpeed
```

**Solutions**:

1. **Validate dataset format**: Qwen3-VL training data requires specific `<image>` and `<video>` tags.
```json
{
    "image": "images/001.jpg",
    "conversations": [
        {
            "from": "human",
            "value": "<image>\nWhat's the main object?"
        }
    ]
}
```

2. **DeepSpeed Stage Selection**: MoE models (like 30B-A3B or 235B-A22B) **only support ZeRO-2**.
```bash
# In sft_30a3b_lora.sh
deepspeed=./scripts/zero2.json
```

Sources: [qwen-vl-finetune/README.md:46-70](), [qwen-vl-finetune/scripts/sft_30a3b_lora.sh:8-11]()

### LoRA Training Issues

**Symptom**: Model doesn't learn or outputs are garbage.

**Solutions**:

1. **Target Modules**: Ensure you are tuning the correct components.
```bash
--tune_mm_llm True \
--tune_mm_mlp True \
--tune_mm_vision False
```

2. **LoRA Hyperparameters**:
```bash
--lora_enable True \
--lora_r 64 \
--lora_alpha 128 \
--lora_dropout 0.05
```

Sources: [qwen-vl-finetune/qwenvl/train/argument.py:9-11](), [qwen-vl-finetune/qwenvl/train/argument.py:42-46]()

---

## Frequently Asked Questions

### Q: What are "Thinking" editions?
**A**: Reasoning-enhanced versions (e.g., `Qwen3-VL-8B-Thinking`) designed for STEM, math, and logical evidence-based answers. They excel in multimodal reasoning compared to standard `Instruct` models.
Sources: [README.md:21-21](), [README.md:34-34]()

### Q: How do I handle 3D Grounding?
**A**: Qwen3-VL introduces 3D grounding for spatial reasoning and embodied AI. Use the provided tools like `process_bbox.ipynb` to transform your data into the required format.
Sources: [README.md:30-30](), [qwen-vl-finetune/README.md:22-23]()

### Q: What is the maximum context length?
**A**: Qwen3-VL has a native 256K context, expandable to 1M. This is enabled by `Interleaved-MRoPE` and `Text-Timestamp Alignment`.
Sources: [README.md:32-32](), [README.md:50-54]()

### Q: How do I run the Docker demo?
**A**: Use the provided script which mounts the checkpoint and handles port forwarding.
```bash
bash docker/docker_web_demo.sh -c /path/to/Qwen3-VL-8B-Instruct --port 8901
```
Sources: [docker/docker_web_demo.sh:1-64]()

### Q: How can I speed up video loading?
**A**: Set the environment variable for the backend and use the `qwen-vl-utils` processor.
```bash
export FORCE_QWENVL_VIDEO_READER=torchcodec
```
Sources: [docker/Dockerfile-qwen3vl-cu128:8-8](), [web_demo_mm.py:181-186]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile-qwen3vl-cu128](docker/Dockerfile-qwen3vl-cu128)
- [evaluation/VideoMME/README.md](evaluation/VideoMME/README.md)
- [evaluation/mmmu/README.md](evaluation/mmmu/README.md)
- [evaluation/mmmu/dataset_utils.py](evaluation/mmmu/dataset_utils.py)
- [evaluation/mmmu/eval_utils.py](evaluation/mmmu/eval_utils.py)
- [qwen-vl-finetune/qwenvl/data/data_processor.py](qwen-vl-finetune/qwenvl/data/data_processor.py)
- [qwen-vl-finetune/qwenvl/data/rope2d.py](qwen-vl-finetune/qwenvl/data/rope2d.py)
- [qwen-vl-finetune/qwenvl/train/train_qwen.py](qwen-vl-finetune/qwenvl/train/train_qwen.py)
- [qwen-vl-finetune/qwenvl/train/trainer.py](qwen-vl-finetune/qwenvl/train/trainer.py)
- [qwen-vl-utils/pyproject.toml](qwen-vl-utils/pyproject.toml)
- [qwen-vl-utils/src/qwen_vl_utils/vision_process.py](qwen-vl-utils/src/qwen_vl_utils/vision_process.py)

</details>



This page defines codebase-specific terms, architectural concepts, and domain jargon used throughout the Qwen3-VL repository. It serves as a technical reference for engineers onboarding to the codebase.

## Architectural Terms

### DeepStack
DeepStack is a core architectural update in Qwen3-VL that fuses multi-level features from the Vision Transformer (ViT) [README.md:52-53](). By capturing fine-grained details through these stacked layers, the model achieves sharper image-text alignment and superior visual perception compared to previous generations [README.md:19-19]().

### Interleaved-MRoPE
**Multimodal Rotary Position Embedding (MRoPE)** is a robust positional embedding scheme that allocates frequencies over time, width, and height [README.md:50-51](). In Qwen3-VL, this is implemented as `apply_rotary_pos_emb` [qwen-vl-finetune/qwenvl/train/trainer.py:22-22](). It enables the model to process 3D structures (like video frames or multi-image inputs) by calculating separate indices for temporal, height, and width dimensions [qwen-vl-finetune/qwenvl/data/rope2d.py:134-144]().

### ViT (Vision Transformer)
The visual backbone of the model. The codebase supports multiple versions of the vision encoder, including `Qwen2VisionTransformerPretrainedModel`, `Qwen2_5_VisionTransformerPretrainedModel`, and the latest `Qwen3VLVisionModel` [qwen-vl-finetune/qwenvl/train/trainer.py:10-27]().

## Model Variants

| Variant | Description | Code Pointer |
| :--- | :--- | :--- |
| **Dense** | Standard transformer architecture with fixed parameters per token. | `Qwen3VLForConditionalGeneration` [qwen-vl-finetune/qwenvl/train/train_qwen.py:33-33]() |
| **MoE** | Mixture-of-Experts architecture for scaling parameters efficiently. | `Qwen3VLMoeForConditionalGeneration` [qwen-vl-finetune/qwenvl/train/train_qwen.py:34-34]() |
| **Instruct** | Models fine-tuned for following human instructions and chat. | [README.md:63-64]() |
| **Thinking** | Reasoning-enhanced editions that output internal reasoning steps within `<think>` tags. | [README.md:21-21](), [evaluation/mmmu/README.md:230-230]() |

## Processing Concepts

### smart_resize
A utility function that rescales images while maintaining aspect ratio and ensuring dimensions are divisible by a specific factor (e.g., for patch alignment) [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:56-63](). It constrains the total pixel count within `min_pixels` and `max_pixels` [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:64-65]().

### grid_thw
A tensor representing the **Temporal (T), Height (H), and Width (W)** grid dimensions of a visual input after patchification. It is used to calculate 3D RoPE indices [qwen-vl-finetune/qwenvl/data/rope2d.py:8-9]().
*   **image_grid_thw**: Used for static images (T is usually 1).
*   **video_grid_thw**: Used for video sequences.

### SPATIAL_MERGE_SIZE
A constant (defaulting to 2) that defines the pooling factor for visual tokens [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-25](). It is used to calculate the `patch_factor` for resizing [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:100-100]() and to adjust grid indices during RoPE calculation [qwen-vl-finetune/qwenvl/data/rope2d.py:78-79]().

### Text-Timestamp Alignment
A mechanism for precise event localization in videos. Instead of using absolute time position IDs, Qwen3-VL uses timestamps to separate video segments (e.g., `<t1> <vision_start> ... <t2>`) [README.md:54-55](), [qwen-vl-finetune/qwenvl/data/rope2d.py:14-15]().

## Training & Fine-tuning Terms

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning method. The implementation targets attention linear layers like `q_proj`, `k_proj`, `v_proj`, and `o_proj` [qwen-vl-finetune/qwenvl/train/train_qwen.py:174-174]().

### Data Packing
A technique to improve training efficiency by concatenating multiple short sequences into a single block. This requires a custom attention implementation to prevent cross-contamination between sequences, handled by `replace_qwen2_vl_attention_class()` [qwen-vl-finetune/qwenvl/train/train_qwen.py:141-142]().

### ZeRO (Zero Redundancy Optimizer)
Used via DeepSpeed to partition model states across GPUs, enabling the training of large models (like the 32B or MoE variants) [qwen-vl-finetune/qwenvl/train/train_qwen.py:55-58]().

## Evaluation Benchmarks

| Benchmark | Focus | Implementation |
| :--- | :--- | :--- |
| **MMMU** | Massive Multi-discipline Multimodal Understanding (STEM, Arts, etc.) | [evaluation/mmmu/run_mmmu.py]() |
| **VideoMME** | Video Multi-Modal Evaluation across various durations (short to long). | [evaluation/VideoMME/run_videomme.py]() |
| **MathVision** | Mathematical reasoning and problem-solving with visual context. | [README.md:34-34]() |
| **ODinW-13** | Object Detection in the Wild; evaluates grounding and localization. | [README.md:30-30]() |
| **RealWorldQA** | Real-world spatial reasoning and physical understanding. | [README.md:30-30]() |

## Technical Diagrams

### Visual Processing Data Flow
This diagram maps the high-level concept of "Image Processing" to the specific utility functions and constants in the `qwen-vl-utils` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Image Input" --> "Vision Processing"
    end

    subgraph "Code Entity Space"
        "Vision Processing" --> "fetch_image()"
        "fetch_image()" --> "to_rgb()"
        "fetch_image()" --> "smart_resize()"
        "smart_resize()" --> "round_by_factor()"
        "smart_resize()" --> "SPATIAL_MERGE_SIZE"
        "smart_resize()" --> "IMAGE_MAX_TOKEN_NUM"
    end
```
**Sources:** [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:25-81](), [qwen-vl-utils/src/qwen_vl_utils/vision_process.py:93-141]()

### Model Architecture & Training Interface
This diagram bridges the architectural variants to their corresponding classes in the fine-tuning module.

```mermaid
graph LR
    subgraph "Architectural Concept"
        "Dense Model"
        "MoE Model"
        "Vision Backbone"
    end

    subgraph "Code Implementation"
        "Dense Model" --- "Qwen3VLForConditionalGeneration"
        "MoE Model" --- "Qwen3VLMoeForConditionalGeneration"
        "Vision Backbone" --- "Qwen3VLVisionModel"
        "Qwen3VLForConditionalGeneration" --> "Trainer"
        "Qwen3VLMoeForConditionalGeneration" --> "Trainer"
        "Trainer" --> "make_supervised_data_module()"
    end
```
**Sources:** [qwen-vl-finetune/qwenvl/train/train_qwen.py:30-42](), [qwen-vl-finetune/qwenvl/train/train_qwen.py:103-118](), [qwen-vl-finetune/qwenvl/train/trainer.py:19-27]()