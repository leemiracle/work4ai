<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL · page 2 Installation and Setup · fetched 2026-11-18 -->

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

