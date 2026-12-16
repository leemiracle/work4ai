<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Omni · page 5 Deployment Options · fetched 2026-11-18 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a detailed overview of the various ways to deploy and serve the Qwen2.5-Omni model. It covers local deployment options, containerized solutions, and cloud API services, helping you choose the most appropriate deployment method based on your requirements for performance, memory usage, features, and ease of setup. For information about installation prerequisites, see [Installation and Setup](#3).

## Deployment Options Overview

Qwen2.5-Omni supports multiple deployment methods, each with different trade-offs:

```mermaid
flowchart TD
    User((User)) --> Deploy

    subgraph Deploy["Deployment Options"]
        HF["🤗 Transformers"]
        MS["🤖 ModelScope"]
        VL["vLLM"]
        Docker["Docker Container"]
        WebUI["Web Demo UI"]
        API["OpenAI-compatible API"]
    end

    subgraph Features["Key Capabilities"]
        T["Text Generation"]
        A["Audio Output"]
        MM["Multimodal Input"]
        TP["Tensor Parallelism"]
        RT["Real-time Interaction"]
        S["Streaming Output"]
    end

    HF --> T & A & MM
    MS --> T & A & MM
    VL --> T & MM & TP & S
    VL -.-> A
    Docker --> HF & VL & WebUI
    WebUI --> T & A & MM & RT
    API --> T & A & MM & S & RT
```

Sources: [README.md:46-53](), [README.md:1051-1086](), [README.md:1093-1152](), [README.md:1154-1169]()

### Comparison of Deployment Options

| Deployment Option | Text Output | Audio Output | Multi-GPU | Memory Efficiency | Setup Complexity | Real-time Interaction |
|-------------------|-------------|--------------|-----------|-------------------|------------------|----------------------|
| 🤗 Transformers   | ✓           | ✓            | ✗         | Low               | Low              | ✗                    |
| 🤖 ModelScope     | ✓           | ✓            | ✗         | Low               | Low              | ✗                    |
| Web Demo UI       | ✓           | ✓            | ✗         | Low               | Medium           | ✓                    |
| vLLM              | ✓           | ✓*           | ✓         | High              | High             | ✗                    |
| Docker            | ✓           | ✓            | ✓         | Varies            | Low              | ✓                    |
| OpenAI API        | ✓           | ✓            | N/A       | N/A               | Very Low         | ✓                    |

*vLLM API serving supports text-only output currently, but offline inference supports audio output.

Sources: [README.md:641-715](), [README.md:1093-1152]()

## 🤗 Transformers Deployment

Hugging Face Transformers provides the most straightforward way to deploy Qwen2.5-Omni for local inference, suitable for development and experimentation.

### Basic Implementation

The core deployment involves loading the model and processor, then setting up the generation pipeline:

```python
from transformers import Qwen2_5OmniForConditionalGeneration, Qwen2_5OmniProcessor
from qwen_omni_utils import process_mm_info

# Load model
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B", 
    torch_dtype="auto", 
    device_map="auto"
)
processor = Qwen2_5OmniProcessor.from_pretrained("Qwen/Qwen2.5-Omni-7B")

# Process input
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
audios, images, videos = process_mm_info(conversation, use_audio_in_video=True)
inputs = processor(text=text, audio=audios, images=images, videos=videos, 
                   return_tensors="pt", padding=True, use_audio_in_video=True)
inputs = inputs.to(model.device).to(model.dtype)

# Generate output
text_ids, audio = model.generate(**inputs, use_audio_in_video=True)
```

Sources: [README.md:661-714]()

### Memory Requirements

Memory usage varies significantly based on precision and input modalities, especially video length:

| Precision | 15s Video | 30s Video | 60s Video |
|-----------|-----------|-----------|-----------|
| FP32      | 93.56 GB  | Not Recommended | Not Recommended |
| BF16      | 31.11 GB  | 41.85 GB  | 60.19 GB  |

*Note: Actual memory usage is typically at least 1.2x higher than these theoretical minimum values.

Sources: [README.md:723-727]()

### Performance Optimizations

#### Flash Attention 2

Enabling Flash Attention 2 significantly improves inference speed and reduces memory usage:

```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype=torch.bfloat16,
    device_map="auto",
    attn_implementation="flash_attention_2"
)
```

Flash Attention 2 requires compatible hardware and only works with `torch.float16` or `torch.bfloat16` precision.

Sources: [README.md:914-934]()

#### Disabling Audio Output

If you don't need audio generation, you can save approximately 2GB of GPU memory by either:

1. Disabling the Talker component entirely:
```python
model = Qwen2_5OmniForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2.5-Omni-7B",
    torch_dtype="auto",
    device_map="auto"
)
model.disable_talker()
```

2. Disabling audio output for specific generation calls:
```python
text_ids = model.generate(**inputs, return_audio=False)
```

Sources: [README.md:872-890]()

## 🤖 ModelScope Deployment

ModelScope is recommended for users in China as it helps solve issues with downloading checkpoints through the `snapshot_download` functionality. The usage pattern is similar to Transformers but leverages ModelScope's infrastructure for model hosting and retrieval.

Sources: [README.md:835-836]()

## Web Demo UI Deployment

The web demo provides an interactive interface for Qwen2.5-Omni through a browser, with minimal setup required.

### Setup and Installation

1. Install dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Launch the demo:
```bash
# Standard launch
python web_demo.py

# Launch with Flash Attention 2 (recommended for better performance)
python web_demo.py --flash-attn2
```

3. Access the demo through the provided URL (typically `http://127.0.0.1:7860/`).

Sources: [README.md:1052-1086]()

### Web Demo Architecture

```mermaid
sequenceDiagram
    participant User as "User (Browser)"
    participant WebUI as "Gradio Web Interface"
    participant Processor as "Qwen2_5OmniProcessor"
    participant Model as "Qwen2_5OmniForConditionalGeneration"
    
    User->>WebUI: Upload media (text/image/audio/video)
    WebUI->>Processor: Format conversation
    Processor->>Processor: apply_chat_template()
    Processor->>Processor: process_mm_info()
    Processor->>Model: Process inputs & generate
    
    alt Flash Attention 2 Enabled
        Model->>Model: Use accelerated attention
    else Standard Mode
        Model->>Model: Use standard attention
    end
    
    alt Audio Output Requested
        Model->>WebUI: Return text + audio
        WebUI->>User: Display text & play audio
    else Text-only Output
        Model->>WebUI: Return text
        WebUI->>User: Display text
    end
```

Sources: [README.md:1051-1086]()

## vLLM Deployment

vLLM provides optimized inference for Qwen2.5-Omni with better memory efficiency and support for tensor parallelism across multiple GPUs.

### Installation

To use vLLM with Qwen2.5-Omni, you need to install from a specific branch:

```bash
git clone -b qwen2_omni_public https://github.com/fyabc/vllm.git
cd vllm
git checkout 729feed3ec2beefe63fda30a345ef363d08062f8
pip install setuptools_scm torchdiffeq resampy x_transformers qwen-omni-utils accelerate
pip install -r requirements/cuda.txt 
pip install .
pip install git+https://github.com/huggingface/transformers
```

Sources: [README.md:1097-1106]()

### Offline Inference

vLLM supports both text-only and audio output generation:

```bash
# Text-only output with single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only

# Text-only output with multiple GPUs
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager --thinker-only \
    --thinker-devices [0,1,2,3] --thinker-gpu-memory-utilization 0.9 

# Audio output with single GPU
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager \
    --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --output-dir output_wav

# Audio output with multiple GPUs
python end2end.py --model Qwen/Qwen2.5-Omni-7B --prompt audio-in-video-v2 --enforce-eager \
    --do-wave --voice-type Chelsie --warmup-voice-type Chelsie --thinker-devices [0,1] \
    --talker-devices [2] --code2wav-devices [3] --thinker-gpu-memory-utilization 0.9 \
    --talker-gpu-memory-utilization 0.9 --output-dir output_wav
```

Sources: [README.md:1112-1129]()

### Multi-GPU Architecture

```mermaid
flowchart LR
    subgraph "vLLM Multi-GPU Deployment"
        subgraph "Thinker Component (GPUs 0,1)"
            direction TB
            TP["Tensor Parallel Model"]
            TM["Text Generation"]
            TP --> TM
        end
        
        subgraph "Talker Component (GPU 2)"
            direction TB
            AC["Audio Codes Generation"]
        end
        
        subgraph "Audio Conversion (GPU 3)"
            direction TB
            C2W["Code to Waveform"]
        end
    end
    
    User["User Input"] --> TP
    TM --> AC
    AC --> C2W
    TM --> TextOut["Text Output"]
    C2W --> AudioOut["Audio Output"]
```

Sources: [README.md:1112-1129]()

### API Serving

vLLM can serve Qwen2.5-Omni through an OpenAI-compatible API endpoint:

```bash
# Single GPU serving
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16

# Multi-GPU serving with tensor parallelism
VLLM_USE_V1=0 vllm serve /path/to/Qwen2.5-Omni-7B/ --port 8000 --host 127.0.0.1 --dtype bfloat16 -tp 4
```

Currently, vLLM API serving only supports text output (Thinker component) for Qwen2.5-Omni.

Sources: [README.md:1132-1152]()

## Docker Deployment

Docker provides a pre-built environment for running Qwen2.5-Omni without managing dependency installation.

### Running Docker Containers

```bash
# Run basic container
docker run --gpus all --ipc=host --network=host --rm --name qwen2.5-omni -it qwenllm/qwen-omni:2.5-cu121 bash

# Launch web demo from Docker
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B

# Launch web demo with Flash Attention 2
bash docker/docker_web_demo.sh --checkpoint /path/to/Qwen2.5-Omni-7B --flash-attn2
```

The Docker container includes all necessary dependencies for using Transformers, vLLM, and the web demo.

Sources: [README.md:1154-1169]()

## OpenAI-compatible API Integration

Qwen2.5-Omni is available through OpenAI-compatible API interfaces, providing the easiest deployment option without managing infrastructure.

### API Usage

```python
import base64
import numpy as np
import soundfile as sf
from openai import OpenAI

client = OpenAI(
    api_key="your_api_key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

messages = [
    {
        "role": "system",
        "content": "You are Qwen, a virtual human developed by the Qwen Team, Alibaba Group, capable of perceiving auditory and visual inputs, as well as generating text and speech.",
    },
    {
        "role": "user",
        "content": [
            {"type": "video_url", "video_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2.5-Omni/draw.mp4"},
        ],
    },
]

# Qwen-Omni only supports stream mode
completion = client.chat.completions.create(
    model="qwen-omni-turbo",
    messages=messages,
    modalities=["text", "audio"],
    audio={
        "voice": "Cherry", # Cherry, Ethan, Serena, Chelsie available
        "format": "wav"
    },
    stream=True,
    stream_options={"include_usage": True}
)

text = []
audio_string = ""
for chunk in completion:
    if chunk.choices:
        if hasattr(chunk.choices[0].delta, "audio"):
            try:
                audio_string += chunk.choices[0].delta.audio["data"]
            except Exception as e:
                text.append(chunk.choices[0].delta.audio["transcript"])
    else:
        print(chunk.usage)

print("".join(text))
wav_bytes = base64.b64decode(audio_string)
wav_array = np.frombuffer(wav_bytes, dtype=np.int16)
sf.write("output.wav", wav_array, samplerate=24000)
```

For more details on the API, refer to the [Aliyun Model Studio documentation](https://help.aliyun.com/zh/model-studio/user-guide/qwen-omni).

Sources: [README.md:965-1011]()

## Deployment Decision Guide

When selecting a deployment option, consider these key factors:

```mermaid
flowchart TD
    Start["Deployment Decision"] --> Q1{"Need to modify/fine-tune<br>the model?"}
    Q1 -->|Yes| Q2{"Have GPU resources?"}
    Q1 -->|No| Q3{"Need advanced features?<br>(voice output, real-time)"}
    
    Q2 -->|Yes, high-end| HF["🤗 Transformers<br>with FlashAttn2"]
    Q2 -->|Yes, multiple GPUs| VLLM["vLLM<br>with tensor parallelism"]
    Q2 -->|No/Limited| API["OpenAI-compatible API"]
    
    Q3 -->|Yes| Q4{"Need ease of setup?"}
    Q3 -->|No| Q5{"Need batch processing?"}
    
    Q4 -->|Yes| Docker["Docker Container<br>with Web UI"]
    Q4 -->|No| WEBUI["Custom Web UI<br>Installation"]
    
    Q5 -->|Yes| VLLM2["vLLM for<br>batch processing"]
    Q5 -->|No| API2["OpenAI-compatible API"]
```

Sources: [README.md:1051-1152](), [README.md:1154-1169](), [README.md:950-1011]()

### Feature Compatibility Matrix

| Feature | 🤗 Transformers | 🤖 ModelScope | Web UI | vLLM | Docker | API |
|---------|----------------|--------------|--------|------|--------|-----|
| Text output | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Audio output | ✓ | ✓ | ✓ | ✓* | ✓ | ✓ |
| Video input | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Audio in video | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Voice customization | ✓ | ✓ | ✓ | ✓* | ✓ | ✓ |
| Multi-GPU | ✗ | ✗ | ✗ | ✓ | ✓ | N/A |
| Streaming output | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ |
| Real-time interaction | ✗ | ✗ | ✓ | ✗ | ✓ | ✓ |
| Batch processing | ✓ | ✓ | ✗ | ✓ | ✓ | ✗ |

*vLLM API serving supports text-only output currently, but offline inference supports audio output.

Sources: [README.md:723-934](), [README.md:1051-1152](), [README.md:1154-1169](), [README.md:965-1011]()

## Summary

This page has covered the various deployment options for Qwen2.5-Omni, from local inference using Transformers to fully managed API services. Each option has different trade-offs in terms of setup complexity, resource requirements, and feature support.

For detailed instructions on Docker deployment, see [Docker Deployment](#5.1).
For setting up and customizing the web demo, see [Web Demo Setup](#5.2).
For more details on vLLM deployment, see [vLLM Deployment](#5.3).
For comprehensive API integration information, see [API Integration](#5.4).

---

