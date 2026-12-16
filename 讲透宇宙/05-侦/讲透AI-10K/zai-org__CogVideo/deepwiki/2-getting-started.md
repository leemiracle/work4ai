<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/CogVideo · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides installation instructions, system requirements, and initial setup guidance for running CogVideoX video generation models. It covers the basic steps needed to get inference working with either the Diffusers or SAT frameworks.

For detailed inference options and parameters, see [CLI Interface](#3.1) and [Web Interfaces](#3.2). For training and fine-tuning guidance, see [Training and Fine-tuning](#4).

## Prerequisites

CogVideoX requires Python 3.10 through 3.12 (inclusive) and sufficient GPU memory for model inference. The system supports both research-oriented workflows via the SAT framework and production-oriented workflows via the Diffusers framework.

### System Requirements

| Component | Minimum Requirements |
|-----------|---------------------|
| Python | 3.10 - 3.12 |
| GPU Memory | 4GB (CogVideoX-2B with optimizations) |
| GPU Memory | 10GB+ (CogVideoX1.5-5B with optimizations) |
| Framework | PyTorch 2.5.1+ |

**Memory Requirements by Model:**

```mermaid
graph TB
    subgraph "CogVideoX Model Memory Requirements"
        CX2B["CogVideoX-2B<br/>FP16: 4GB minimum*<br/>INT8: 3.6GB minimum*"]
        CX5B["CogVideoX-5B<br/>BF16: 5GB minimum*<br/>INT8: 4.4GB minimum*"]
        CX15["CogVideoX1.5-5B<br/>BF16: 10GB minimum*<br/>INT8: 7GB minimum*"]
        
        OPTS["Memory Optimizations<br/>enable_sequential_cpu_offload()<br/>vae.enable_slicing()<br/>vae.enable_tiling()"]
        
        MULTI["Multi-GPU Options<br/>CogVideoX-2B: 10GB*<br/>CogVideoX-5B: 15GB*<br/>CogVideoX1.5-5B: 24GB*"]
    end
    
    CX2B --> OPTS
    CX5B --> OPTS  
    CX15 --> OPTS
    
    OPTS --> MULTI
```

*Memory usage with diffusers optimizations enabled

Sources: [README.md:216-289](), [README.md:103-104]()

## Installation

### Basic Installation

Install the core dependencies using the provided requirements file:

```bash
pip install -r requirements.txt
```

The core dependencies include:

- `diffusers>=0.32.2` - HuggingFace Diffusers framework
- `torch>=2.5.1` - PyTorch deep learning framework  
- `transformers>=4.46.3` - Transformers library
- `opencv-python>=4.11.0.86` - Computer vision utilities
- `datasets>=2.14.4` - Dataset handling
- `peft>=0.13.2` - Parameter-efficient fine-tuning

### Installation Flow

```mermaid
flowchart TD
    START["Start Installation"]
    PYTHON_CHECK["Check Python Version<br/>3.10 <= version <= 3.12"]
    INSTALL_DEPS["pip install -r requirements.txt"]
    
    FRAMEWORK_CHOICE{"Choose Framework"}
    
    DIFFUSERS_PATH["Diffusers Framework<br/>Production Ready<br/>Memory Optimized"]
    SAT_PATH["SAT Framework<br/>Research Oriented<br/>Rapid Development"]
    
    VERIFY_INSTALL["Verify Installation<br/>Run cli_demo.py"]
    
    START --> PYTHON_CHECK
    PYTHON_CHECK --> INSTALL_DEPS
    INSTALL_DEPS --> FRAMEWORK_CHOICE
    
    FRAMEWORK_CHOICE --> DIFFUSERS_PATH
    FRAMEWORK_CHOICE --> SAT_PATH
    
    DIFFUSERS_PATH --> VERIFY_INSTALL
    SAT_PATH --> VERIFY_INSTALL
```

Sources: [README.md:106-108](), [pyproject.toml:5-19](), [requirements.txt]()

## Available Models and Frameworks

CogVideoX provides multiple model variants through two primary frameworks:

### Model Variants

| Model | Resolution | Duration | Frame Rate | Use Case |
|-------|------------|----------|------------|----------|
| CogVideoX-2B | 720×480 | 6 seconds | 8 fps | Entry-level T2V |
| CogVideoX-5B | 720×480 | 6 seconds | 8 fps | High-quality T2V |
| CogVideoX-5B-I2V | 720×480 | 6 seconds | 8 fps | Image-to-Video |
| CogVideoX1.5-5B | 1360×768 | 5-10 seconds | 16 fps | Latest high-res T2V |
| CogVideoX1.5-5B-I2V | Variable* | 5-10 seconds | 16 fps | Latest high-res I2V |

*Variable resolution: Min(W,H) = 768, 768 ≤ Max(W,H) ≤ 1360, Max(W,H) % 16 = 0

### Framework Options

```mermaid
graph LR
    subgraph "Framework Comparison"
        DIFFUSERS["Diffusers Framework<br/>HuggingFace Integration<br/>Memory Optimizations<br/>Production Ready<br/>Quantization Support"]
        
        SAT["SAT Framework<br/>SwissArmyTransformer<br/>Research Oriented<br/>Rapid Prototyping<br/>YAML Configuration"]
    end
    
    subgraph "Supported Tasks"
        T2V["Text-to-Video<br/>cli_demo.py"]
        I2V["Image-to-Video<br/>cli_demo.py --mode i2v"]
        V2V["Video-to-Video<br/>DDIM Inversion"]
    end
    
    DIFFUSERS --> T2V
    DIFFUSERS --> I2V
    DIFFUSERS --> V2V
    
    SAT --> T2V
    SAT --> I2V
```

Sources: [README.md:175-272](), [README.md:94-101]()

## Quick Start Options

CogVideoX provides multiple interface options for immediate use:

### 1. Command Line Interface

The fastest way to generate videos is through the CLI demo:

```bash
python inference/cli_demo.py \
    --prompt "A cat walking in the garden" \
    --model_path THUDM/CogVideoX-5b \
    --num_inference_steps 50
```

### 2. Web Interface

Launch a Gradio web interface for interactive video generation:

```bash
python inference/gradio_web_demo.py
```

### 3. Colab Notebooks

Pre-configured notebooks for immediate testing:

- **Text-to-Video**: CogVideoX-5B-T2V-Colab.ipynb
- **Image-to-Video**: CogVideoX-5B-I2V-Colab.ipynb  
- **Video-to-Video**: CogVideoX-5B-V2V-Colab.ipynb
- **Quantized Inference**: CogVideoX-5B-T2V-Int8-Colab.ipynb

### Interface Options Flow

```mermaid
flowchart TD
    USER["User Input<br/>Text Prompt / Image"]
    
    CLI["CLI Interface<br/>cli_demo.py<br/>Direct Command Line"]
    WEB["Web Interface<br/>gradio_web_demo.py<br/>Browser-based GUI"]
    COLAB["Colab Notebooks<br/>T2V / I2V / V2V variants<br/>Cloud-based execution"]
    
    MODEL_LOAD["Model Loading<br/>THUDM/CogVideoX-5b<br/>Local or HuggingFace Hub"]
    
    INFERENCE["Video Generation<br/>CogVideoXPipeline<br/>Diffusion Process"]
    
    OUTPUT["Video Output<br/>MP4 / GIF Export<br/>Local File System"]
    
    USER --> CLI
    USER --> WEB
    USER --> COLAB
    
    CLI --> MODEL_LOAD
    WEB --> MODEL_LOAD
    COLAB --> MODEL_LOAD
    
    MODEL_LOAD --> INFERENCE
    INFERENCE --> OUTPUT
```

Sources: [README.md:347-382](), [inference/cli_demo.py:1](), [inference/gradio_web_demo.py:1]()

## Essential Configuration

### Memory Optimization

For systems with limited GPU memory, enable these optimizations in your code:

```python
pipe.enable_sequential_cpu_offload()
pipe.vae.enable_slicing()
pipe.vae.enable_tiling()
```

### Quantization

For even lower memory usage, use quantized models:

```bash
python inference/cli_demo_quantization.py \
    --prompt "Your prompt here" \
    --model_path THUDM/CogVideoX-5b
```

### Multi-GPU Setup

Disable CPU offload for multi-GPU inference:

```python
# Remove this line for multi-GPU
# pipe.enable_sequential_cpu_offload()
```

Sources: [README.md:282-288](), [README.md:364-366](), [inference/cli_demo_quantization.py:1]()

## Verification

Test your installation with a simple inference:

```bash
python inference/cli_demo.py \
    --prompt "A beautiful sunset over the ocean" \
    --model_path THUDM/CogVideoX-2b \
    --num_inference_steps 20 \
    --output_path ./test_output.mp4
```

If successful, this will generate a 6-second video at 720×480 resolution.

## Next Steps

- **Basic Inference**: See [CLI Interface](#3.1) for detailed parameter options
- **Web UI Usage**: See [Web Interfaces](#3.2) for Gradio interface features  
- **Advanced Features**: See [Advanced Inference](#3.3) for quantization and DDIM inversion
- **Framework Choice**: See [Framework Comparison](#5) for Diffusers vs SAT details
- **Model Training**: See [Training and Fine-tuning](#4) for custom model development

Sources: [README.md:86-118](), [README.md:360-382]()

---

