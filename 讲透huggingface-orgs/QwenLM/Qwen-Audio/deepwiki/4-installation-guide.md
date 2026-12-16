<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 4 Installation Guide · fetched 2026-11-18 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This guide provides comprehensive instructions for installing and setting up Qwen-Audio and Qwen-Audio-Chat models on your system. It covers system requirements, installation methods, and configuration options to prepare your environment for using these audio language models. For information about how to use the models after installation, please see the [Usage Guide](#5).

## System Requirements

Before installing Qwen-Audio, ensure your system meets the following requirements:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python      | 3.8+    | 3.8 or newer |
| PyTorch     | 1.12+   | 2.0 or newer |
| CUDA (for GPU users) | Compatible with PyTorch | 11.4 or newer |
| RAM (CPU inference) | 32GB | 64GB |
| GPU VRAM | 24GB | 32GB or more |
| Additional Software | FFmpeg | FFmpeg |

Sources: [README.md:471-475](), [README_CN.md:476-480]()

## Installation Process Overview

The installation process for Qwen-Audio follows these main steps:

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Install Dependencies"]
    B --> C["Choose Installation Method"]
    C -->|Hugging Face| D["Load via Transformers"]
    C -->|ModelScope| E["Load via ModelScope"]
    D --> F["Configure Model Settings"]
    E --> F
    F --> G["Verify Installation"]
```

Sources: [README.md:478-488](), [README_CN.md:482-493]()

## Basic Installation

### 1. Install Dependencies

First, clone the repository or download the required files, then install dependencies:

```bash
# Clone the repository (optional)
git clone https://github.com/QwenLM/Qwen-Audio.git
cd Qwen-Audio

# Install dependencies
pip install -r requirements.txt
```

This installs the necessary Python packages, including transformers, torch, and audio processing libraries.

Sources: [README.md:489](), [README_CN.md:489]()

### 2. FFmpeg Installation

FFmpeg is required for audio processing. Install it based on your operating system:

- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt update
  sudo apt install ffmpeg
  ```

- **macOS** (using Homebrew):
  ```bash
  brew install ffmpeg
  ```

- **Windows**:
  Download from the [FFmpeg website](https://ffmpeg.org/download.html) and add to your PATH.

## Loading Models

Qwen-Audio models can be loaded using either Hugging Face Transformers or ModelScope. The model architecture integrates multiple components as shown below:

```mermaid
graph TD
    subgraph "Qwen-Audio System Components"
        A["Audio Encoder<br>(Whisper-large-v2)"] --> C["Qwen-Audio Model"]
        B["Language Model<br>(Qwen-7B)"] --> C
        C --> D["Qwen-Audio-Chat Model<br>(instruction tuned)"]
    end
    
    subgraph "Loading Options"
        E["Hugging Face<br>Transformers"] --> C
        E --> D
        F["ModelScope<br>Library"] --> C
        F --> D
    end
```

Sources: [README.md:45-48](), [README_CN.md:44-47]()

### 3. Loading with Hugging Face Transformers

Use the following code to load Qwen-Audio models directly from Hugging Face:

#### For Qwen-Audio-Chat

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

# Load model (choose one option based on your hardware)
# Default GPU (CUDA) - requires ~24GB VRAM
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()

# Alternatively:
# BF16 precision - for A100, H100, RTX3060, RTX3070, etc.
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="auto", 
#                                             trust_remote_code=True, 
#                                             bf16=True).eval()

# FP16 precision - for V100, P100, T4, etc.
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="auto", 
#                                             trust_remote_code=True, 
#                                             fp16=True).eval()

# CPU-only - requires ~32GB RAM
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="cpu", 
#                                             trust_remote_code=True).eval()
```

#### For Qwen-Audio (base model)

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)

# Load model (choose based on hardware)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", 
                                           device_map="cuda", 
                                           trust_remote_code=True).eval()
```

Sources: [README.md:492-561](), [README_CN.md:494-571]()

### 4. Loading with ModelScope

If you encounter issues downloading from Hugging Face, you can use ModelScope:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_id = 'qwen/Qwen-Audio-Chat'  # or 'qwen/Qwen-Audio' for base model
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)

# Load from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",  # Adjust based on hardware
    trust_remote_code=True
).eval()
```

Sources: [README.md:574-623](), [README_CN.md:577-635]()

## Precision Configuration Options

```mermaid
flowchart LR
    A["Hardware Type"] --> B{"GPU Type?"}
    B -->|"A100/H100<br>RTX 3060/3070"| C["BF16 Precision<br>bf16=True"]
    B -->|"V100/P100/T4"| D["FP16 Precision<br>fp16=True"]
    B -->|"Limited VRAM"| E["CPU Mode<br>device_map='cpu'"]
    B -->|"Standard GPU"| F["Default CUDA<br>device_map='cuda'"]
```

When loading models, select the appropriate precision option based on your hardware:

| Hardware Type | Recommended Setting | Notes |
|---------------|---------------------|-------|
| A100, H100, RTX3060/3070 | `bf16=True` | Saves VRAM while maintaining good performance |
| V100, P100, T4 | `fp16=True` | Best option for these GPU types |
| Limited GPU memory | `device_map="cpu"` | Requires ~32GB system RAM |
| Standard setup | `device_map="cuda"` | Default, requires ~24GB VRAM |

Sources: [README.md:503-510](), [README_CN.md:507-514]()

## Setting Up the Web UI Demo

To use the interactive web UI demo:

1. Install additional dependencies:
   ```bash
   pip install -r requirements_web_demo.txt
   ```

2. Run the web demo:
   ```bash
   python web_demo_audio.py
   ```

3. Open the generated link in your browser to access the interface.

Sources: [README.md:629-641](), [README_CN.md:639-653]()

## Troubleshooting Common Issues

### Missing Dependencies

If you encounter errors about missing packages:

```
transformers_stream_generator/tiktoken/accelerate not found
```

Solution: Ensure you've installed all dependencies with:
```bash
pip install -r requirements.txt
```

Sources: [FAQ.md:17-19](), [FAQ_zh.md:17-19]()

### Tokenizer Issues

If you encounter errors about missing `qwen.tiktoken`:

This is the merge file for the tokenizer. Make sure you've used [git-lfs](https://git-lfs.com) when cloning the repository, or download the file directly from the repository.

Sources: [FAQ.md:13-15](), [FAQ_zh.md:13-15]()

### Transformers Version

If you encounter compatibility issues with the transformers library, version 4.32.0 is recommended.

Sources: [FAQ.md:5-7](), [FAQ_zh.md:5-7]()

### Model Loading Problems

If you can't load the model locally:
- Check that your code is updated to the latest version
- Verify that all checkpoint files were correctly downloaded
- For local loading issues, try the ModelScope approach outlined above

Sources: [FAQ.md:9-11](), [FAQ_zh.md:9-11]()

## Memory Requirements

```mermaid
graph TD
    subgraph "Memory Requirements"
        A["CPU Inference"] --> B["~32GB System RAM"]
        C["GPU Inference"] --> D["~24GB VRAM"]
        E["Loading Options"] --> F["Full Precision<br>(High Memory)"]
        E --> G["Mixed Precision<br>(BF16/FP16)"]
        G --> H["Reduced Memory Usage"]
    end
```

- CPU inference requires approximately 32GB of system RAM
- GPU inference requires approximately 24GB of VRAM in default settings
- Using mixed precision (BF16/FP16) can reduce memory requirements

Sources: [README.md:507-510](), [README_CN.md:511-514]()

## Next Steps

After successfully installing Qwen-Audio, you're ready to use the models for various audio tasks. For detailed instructions on how to use these models, please refer to the [Usage Guide](#5) and [Tutorials](#6).

---

