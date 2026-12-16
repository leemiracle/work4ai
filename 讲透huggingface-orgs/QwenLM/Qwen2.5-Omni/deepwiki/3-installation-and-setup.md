<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Omni · page 3 Installation and Setup · fetched 2026-11-18 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qwen-omni-utils/README.md](qwen-omni-utils/README.md)
- [requirements_web_demo.txt](requirements_web_demo.txt)

</details>



This page provides comprehensive instructions for installing and setting up the Qwen2.5-Omni multimodal model. It covers the necessary dependencies, different installation methods, and initial configuration steps to get the model working properly. For information about basic usage patterns and examples, see [Basic Usage Guide](#4).

## Prerequisites and System Requirements

Before installing Qwen2.5-Omni, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.8 or higher |
| CUDA      | 11.8 or higher (for GPU acceleration) |
| GPU Memory | Minimum 32GB for 7B model with BF16 precision |
| Storage   | At least 15GB for model weights |
| Dependencies | Transformers, accelerate, ffmpeg |

```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        GPU["GPU with ≥32GB VRAM"]
        Storage["≥15GB Storage"]
    end
    
    subgraph "Software Requirements"
        Python["Python ≥3.8"]
        CUDA["CUDA ≥11.8"]
        FFMPEG["ffmpeg"]
    end
    
    GPU --> Usage
    Storage --> Usage
    Python --> Usage
    CUDA --> Usage
    FFMPEG --> Usage
    
    Usage["Run Qwen2.5-Omni"]
```

**Diagram: Hardware and Software Prerequisites**

Sources: [README.md:625-733]()

### GPU Memory Requirements

Qwen2.5-Omni is a large model that requires substantial GPU memory, especially when processing videos. The memory requirements vary based on precision and input length:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

Note: The above table shows theoretical minimum requirements. In practice, actual memory usage is typically at least 1.2 times higher.

Sources: [README.md:720-733]()

## Installation Methods

Qwen2.5-Omni can be installed and used through several methods:

```mermaid
flowchart LR
    subgraph "Installation Options"
        Transformers["Hugging Face\nTransformers"]
        ModelScope["ModelScope"]
        Docker["Docker Container"]
        vLLM["vLLM Deployment"]
    end
    
    subgraph "Web Interface"
        WebUI["Web Demo UI"]
    end
    
    Transformers --> Setup
    ModelScope --> Setup
    Docker --> Setup
    vLLM --> Setup
    
    Setup["Run Qwen2.5-Omni"]
    Setup --> WebUI
```

**Diagram: Installation Methods Overview**

Sources: [README.md:636-655]()

### Method 1: Installing with Transformers

To install the required packages for using Qwen2.5-Omni with Hugging Face Transformers:

1. Install the latest version of Transformers from the source:
```bash
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers
pip install accelerate
```

2. Install the utility package for handling multimodal inputs:
```bash
# Recommended installation with decord support for faster video loading
pip install qwen-omni-utils[decord] -U
```

For systems where installing decord through PyPI isn't possible, use:
```bash
pip install qwen-omni-utils -U
```

3. Ensure your system has `ffmpeg` installed for audio and video processing.

Sources: [README.md:636-655](), [requirements_web_demo.txt:1-9]()

### Method 2: Using Docker

For a simpler setup experience, you can use the official Docker image:

1. Pull the Docker image:
```bash
docker pull qwenllm/qwen-omni:2.5-cu121
```

2. Run the container:
```bash
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash
```

This provides a pre-built environment with all necessary dependencies installed.

Sources: [README.md:1154-1169]()

### Method 3: Installing vLLM for Optimized Deployment

For high-performance inference and deployment, you can use vLLM:

1. Clone the repository with Qwen2.5-Omni support:
```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
```

2. Install dependencies:
```bash
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1093-1106]()

## Model Loading and Configuration

After installing the required packages, you need to load the model properly. The following diagram illustrates the model loading workflow:

```mermaid
flowchart TD
    subgraph "Model Loading Process"
        Processor["Qwen2_5OmniProcessor"]
        Model["Qwen2_5OmniForConditionalGeneration"]
        FlashAttn["Flash Attention 2\n(Optional)"]
        DisableTalker["disable_talker()\n(Optional)"]
    end
    
    InstallDeps["Install Dependencies"] --> LoadProcessor["Load Processor"]
    LoadProcessor --> Processor
    Processor --> ProcessInputs["Process Inputs"]
    
    InstallDeps --> LoadModel["Load Model"]
    LoadModel --> Model
    FlashAttn -- "Enable for performance" --> Model
    DisableTalker -- "For text-only output" --> Model
    
    Model --> Generate["Generate Output"]
    ProcessInputs --> Generate
```

**Diagram: Model Loading and Configuration Workflow**

Sources: [README.md:666-683]()

### Basic Model Loading

To load the model and processor:

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor

# Default: Load the model on available device(s)
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")
```

Sources: [README.md:666-683]()

### FlashAttention-2 for Performance Optimization

To enhance performance, especially for processing multiple images or videos, use FlashAttention-2:

1. Install Flash Attention 2:
```bash
pip install -U flash-attn --no-build-isolation
```

2. Load the model with Flash Attention enabled:
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    device_map="auto",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
)
```

Note: FlashAttention-2 can only be used when a model is loaded in `torch.float16` or `torch.bfloat16` precision.

Sources: [README.md:916-936](), [requirements_web_demo.txt:14-16]()

### Memory Optimization Options

For memory-constrained environments, you can use these optimization techniques:

1. **Disable Audio Output Capability**: This saves approximately 2GB of GPU memory
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()
```

2. **Use BF16 Precision**: Significantly reduces memory usage compared to FP32
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
```

3. **Optional Audio Output**: Generate text-only responses for faster inference
```python
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-894]()

## Setting Up the Web Demo UI

The Qwen2.5-Omni repository includes a web-based UI demo that allows for easy interaction with the model.

### Installation for Web Demo

1. Install web demo dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Run the web demo:
```bash
python web_demo.py
```

3. For enhanced performance with FlashAttention-2:
```bash
python web_demo.py --flash-attn2
```

After running the command, you'll see a link in the terminal (typically `http://127.0.0.1:7860/`). Open this URL in your browser to access the web UI.

Sources: [README.md:1048-1086](), [requirements_web_demo.txt:1-16]()

### Running Web Demo from Docker

If you're using the Docker container, you can launch the web demo directly:

```bash
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B
```

With FlashAttention-2:
```bash
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B --flash-attn2
```

Sources: [README.md:1162-1169]()

## Integration with Multimodal Processing

Qwen2.5-Omni requires special handling for multimodal inputs. The following diagram shows how different types of inputs are processed:

```mermaid
flowchart LR
    subgraph "Input Processing Workflow"
        Text["Text Input"]
        Image["Image Input"]
        Audio["Audio Input"]
        Video["Video Input"]
        
        ProcessInputs["process_mm_info()"]
        ChatTemplate["apply_chat_template()"]
        
        ProcessorFn["processor()"]
        
        ModelInput["Model Input Tensors"]
    end
    
    Text & Image & Audio & Video --> ProcessInputs
    Text --> ChatTemplate
    
    ProcessInputs -- "audios, images, videos" --> ProcessorFn
    ChatTemplate -- "text" --> ProcessorFn
    
    ProcessorFn --> ModelInput
```

**Diagram: Multimodal Input Processing Workflow**

Sources: [README.md:683-706](), [qwen-omni-utils/README.md:15-54]()

### Using the Multimodal Utility Functions

The `qwen-omni-utils` package provides functions to handle various input formats:

```python
from qwen_omni_utils import process_mm_info

# Prepare conversation with multimodal inputs
conversation = [
    {
        "role": "system",
        "content": [
            {"type": "text", "text": "You are Qwen, a virtual human developed by the Qwen Team..."}
        ],
    },
    {
        "role": "user",
        "content": [
            {"type": "image", "image": "/path/to/image.jpg"},
            {"type": "video", "video": "/path/to/video.mp4"},
            {"type": "audio", "audio": "/path/to/audio.wav"},
            {"type": "text", "text": "Describe what you see and hear."},
        ],
    }
]

# Process inputs
USE_AUDIO_IN_VIDEO = True
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=USE_AUDIO_IN_VIDEO)
inputs = processor(
    text=text, 
    audio=audios, 
    images=images, 
    videos=videos, 
    return_tensors="pt", 
    padding=True, 
    use_audio_in_video=USE_AUDIO_IN_VIDEO
)
```

Sources: [README.md:683-706](), [qwen-omni-utils/README.md:15-54]()

## Troubleshooting Common Issues

### KeyError: 'qwen2_5_omni'

This error occurs when using an older version of the Transformers library that doesn't support Qwen2.5-Omni. To resolve this:

```bash
pip uninstall transformers
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:642-648]()

### Video URL Compatibility Issues

Video URL compatibility depends on the third-party library version:

| Backend | HTTP | HTTPS |
|---------|------|-------|
| torchvision >= 0.19.0 | ✓ | ✓ |
| torchvision < 0.19.0 | ✗ | ✗ |
| decord | ✓ | ✗ |

To change the backend:
```bash
# Set environment variable
export FORCE_QWENVL_VIDEO_READER=torchvision
# or
export FORCE_QWENVL_VIDEO_READER=decord
```

Sources: [README.md:734-741]()

---

