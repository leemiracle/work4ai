# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document provides a technical overview of CogVideoX, an open-source video generation system that implements multiple diffusion-based text-to-video, image-to-video, and video-to-video models. CogVideoX offers production-ready implementations through both the HuggingFace Diffusers framework and the research-oriented SwissArmyTransformer (SAT) framework.

For detailed implementation guidance on specific frameworks, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2). For training and fine-tuning procedures, see [Training and Fine-tuning](#4). For performance optimization techniques, see [Performance Optimization](#7).

## System Architecture

CogVideoX implements a multi-framework architecture supporting various model sizes and capabilities. The system provides both research-oriented and production-ready implementations with extensive optimization support.

### Core System Components

```mermaid
graph TB
    subgraph "Model Variants"
        CX2B["CogVideoX-2B<br/>720×480, 49 frames"]
        CX5B["CogVideoX-5B<br/>720×480, 49 frames"] 
        CX15["CogVideoX1.5-5B<br/>1360×768, 81 frames"]
        CXI2V["CogVideoX-5B-I2V<br/>Image-to-Video"]
    end
    
    subgraph "Framework Implementations"
        DIFFUSERS["diffusers<br/>CogVideoXPipeline<br/>Memory Optimized"]
        SAT["sat/<br/>SwissArmyTransformer<br/>Research Framework"]
    end
    
    subgraph "Core Inference Files"
        CLI["inference/cli_demo.py<br/>Standard Inference"]
        QUANT["inference/cli_demo_quantization.py<br/>INT8/FP8 Inference"]
        GRADIO["inference/gradio_web_demo.py<br/>Web Interface"]
        SAT_SAMPLE["sat/sample_video.py<br/>SAT Inference"]
    end
    
    subgraph "Training Components"
        LORA_TRAIN["finetune/<br/>LoRA Training"]
        SFT_TRAIN["sat/<br/>SFT Training"]
        TRAINERS["CogVideoXT2VLoraTrainer<br/>CogVideoXI2VLoraTrainer"]
    end
    
    subgraph "Conversion Tools"
        SAT2HF["tools/convert_weight_sat2hf.py<br/>Weight Conversion"]
        LORA_EXPORT["tools/export_sat_lora_weight.py<br/>LoRA Export"]
    end
    
    CX2B --> DIFFUSERS
    CX5B --> DIFFUSERS
    CX15 --> DIFFUSERS
    CXI2V --> DIFFUSERS
    
    CX2B --> SAT
    CX5B --> SAT
    CX15 --> SAT
    
    DIFFUSERS --> CLI
    DIFFUSERS --> QUANT
    DIFFUSERS --> GRADIO
    SAT --> SAT_SAMPLE
    
    DIFFUSERS --> LORA_TRAIN
    SAT --> SFT_TRAIN
    LORA_TRAIN --> TRAINERS
    SFT_TRAIN --> TRAINERS
    
    SAT --> SAT2HF
    SAT --> LORA_EXPORT
    SAT2HF --> DIFFUSERS
    LORA_EXPORT --> DIFFUSERS
```

**Sources:** [README.md:175-273](), [README.md:342-409]()

### Model Specifications and Capabilities

| Model | Resolution | Frames | Duration | Frame Rate | Precision | Use Case |
|-------|------------|--------|----------|------------|-----------|----------|
| CogVideoX-2B | 720×480 | 8N+1 (≤49) | 6s | 8fps | FP16 | Lightweight T2V |
| CogVideoX-5B | 720×480 | 8N+1 (≤49) | 6s | 8fps | BF16 | High-quality T2V |
| CogVideoX1.5-5B | 1360×768 | 16N+1 (≤81) | 5-10s | 16fps | BF16 | High-res T2V |
| CogVideoX-5B-I2V | 720×480 | 8N+1 (≤49) | 6s | 8fps | BF16 | Image-to-Video |
| CogVideoX1.5-5B-I2V | Variable | 16N+1 (≤81) | 5-10s | 16fps | BF16 | Variable-res I2V |

**Sources:** [README.md:181-272]()

## Framework Architecture

CogVideoX provides dual framework implementations with distinct optimization focuses and use cases.

### Framework Comparison and Integration

```mermaid
graph LR
    subgraph "SAT Framework"
        SAT_CONFIGS["YAML Configs<br/>cogvideox_2b.yaml<br/>cogvideox_5b.yaml"]
        SAT_MODELS["Model Weights<br/>mp_rank_00_model_states.pt"]
        SAT_TRAIN["Training Scripts<br/>train_ddp_*.sh<br/>train_zero_*.sh"]
        SAT_INFERENCE["sat/sample_video.py<br/>Inference Pipeline"]
    end
    
    subgraph "Conversion Layer"
        WEIGHT_CONV["tools/convert_weight_sat2hf.py<br/>Weight Conversion"]
        LORA_CONV["tools/export_sat_lora_weight.py<br/>LoRA Adapter Export"]
    end
    
    subgraph "Diffusers Framework"
        DIFF_PIPELINE["CogVideoXPipeline<br/>CogVideoXDDIMScheduler<br/>CogVideoXTransformer3DModel"]
        DIFF_INFERENCE["inference/cli_demo.py<br/>inference/gradio_web_demo.py"]
        DIFF_OPTIM["Memory Optimizations<br/>enable_sequential_cpu_offload<br/>enable_vae_slicing"]
        DIFF_QUANT["inference/cli_demo_quantization.py<br/>INT8/FP8 Support"]
    end
    
    SAT_MODELS --> WEIGHT_CONV
    SAT_TRAIN --> LORA_CONV
    WEIGHT_CONV --> DIFF_PIPELINE
    LORA_CONV --> DIFF_PIPELINE
    
    SAT_CONFIGS --> SAT_INFERENCE
    DIFF_PIPELINE --> DIFF_INFERENCE
    DIFF_PIPELINE --> DIFF_OPTIM
    DIFF_PIPELINE --> DIFF_QUANT
```

**Sources:** [README.md:94-118](), [tools/convert_weight_sat2hf.py:1-50](), [tools/export_sat_lora_weight.py:1-50]()

## Task Types and Implementation

CogVideoX supports three primary video generation tasks with specific implementations for each framework.

### Task Implementation Matrix

| Task Type | Input | Output | Diffusers Implementation | SAT Implementation |
|-----------|-------|--------|-------------------------|-------------------|
| Text-to-Video (T2V) | Text prompt | Video | `CogVideoXPipeline` | `sample_video.py` |
| Image-to-Video (I2V) | Image + Text | Video | `CogVideoXImageToVideoPipeline` | `sample_video.py` |
| Video-to-Video (V2V) | Video + Text | Video | DDIM Inversion + Pipeline | DDIM Inversion |

**Sources:** [README.md:40-45](), [inference/ddim_inversion.py:1-50]()

## Core Components and Dependencies

### Primary Inference Interfaces

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI_INTERFACE["inference/cli_demo.py<br/>Command Line Interface"]
        WEB_INTERFACE["inference/gradio_web_demo.py<br/>Gradio Web UI"]
        COMPOSITE["inference/gradio_composite_demo/<br/>Multi-model Pipeline"]
        COLAB["Colab Notebooks<br/>T2V, I2V, V2V variants"]
    end
    
    subgraph "Core Pipeline Classes"
        COGVIDEOX_PIPELINE["CogVideoXPipeline<br/>Text-to-Video"]
        COGVIDEOX_I2V["CogVideoXImageToVideoPipeline<br/>Image-to-Video"]
        VAE_PIPELINE["inference/cli_vae_demo.py<br/>VAE-only Pipeline"]
    end
    
    subgraph "Model Components"
        TRANSFORMER["CogVideoXTransformer3DModel<br/>Core Diffusion Model"]
        VAE["AutoencoderKLCogVideoX<br/>Video Encoder/Decoder"]
        SCHEDULER["CogVideoXDDIMScheduler<br/>Noise Scheduling"]
        TEXT_ENCODER["T5EncoderModel<br/>Text Encoding"]
    end
    
    subgraph "Optimization Features"
        QUANTIZATION["inference/cli_demo_quantization.py<br/>INT8/FP8 Quantization"]
        CPU_OFFLOAD["enable_sequential_cpu_offload<br/>Memory Management"]
        VAE_OPTIMIZATION["enable_vae_slicing<br/>enable_vae_tiling"]
    end
    
    CLI_INTERFACE --> COGVIDEOX_PIPELINE
    WEB_INTERFACE --> COGVIDEOX_PIPELINE
    WEB_INTERFACE --> COGVIDEOX_I2V
    COMPOSITE --> COGVIDEOX_PIPELINE
    
    COGVIDEOX_PIPELINE --> TRANSFORMER
    COGVIDEOX_I2V --> TRANSFORMER
    VAE_PIPELINE --> VAE
    
    TRANSFORMER --> SCHEDULER
    COGVIDEOX_PIPELINE --> VAE
    COGVIDEOX_PIPELINE --> TEXT_ENCODER
    
    QUANTIZATION --> TRANSFORMER
    CPU_OFFLOAD --> COGVIDEOX_PIPELINE
    VAE_OPTIMIZATION --> VAE
```

**Sources:** [inference/cli_demo.py:1-50](), [inference/gradio_web_demo.py:1-50](), [inference/cli_demo_quantization.py:1-50]()

## Memory and Performance Characteristics

### Resource Requirements by Model

| Model | Single GPU (BF16) | Single GPU (INT8) | Multi-GPU | Inference Speed (A100) |
|-------|-------------------|-------------------|-----------|----------------------|
| CogVideoX-2B | 4GB minimum | 3.6GB minimum | 10GB | ~90 seconds |
| CogVideoX-5B | 5GB minimum | 4.4GB minimum | 15GB | ~180 seconds |
| CogVideoX1.5-5B | 10GB minimum | 7GB minimum | 24GB | ~1000 seconds |

**Key Optimizations:**
- `pipe.enable_sequential_cpu_offload()` - Reduces memory usage 3x
- `pipe.vae.enable_slicing()` - VAE memory optimization  
- `pipe.vae.enable_tiling()` - Tiled VAE processing
- TorchAO quantization - INT8/FP8 precision support

**Sources:** [README.md:217-299]()

## Training and Fine-tuning Architecture

CogVideoX supports both parameter-efficient LoRA training and full supervised fine-tuning (SFT) with distributed training capabilities.

### Training System Components

| Component | LoRA Training | SFT Training | Implementation |
|-----------|---------------|--------------|---------------|
| Framework | Diffusers | SAT | `finetune/` vs `sat/` |
| Memory Requirement | 16GB+ | 56GB+ | Hardware dependent |
| Trainer Classes | `CogVideoXT2VLoraTrainer` | SAT trainers | Task-specific |
| Distributed Training | `accelerate` | DeepSpeed | `train_ddp_*.sh` |
| Configuration | YAML + Arguments | YAML configs | `cogvideox_*.yaml` |

**Sources:** [finetune/README.md:1-50](), [sat/README.md:1-50]()

## Integration and Extensibility

CogVideoX provides extensive integration capabilities with third-party frameworks and optimization libraries.

### External Framework Support

- **ComfyUI**: `ComfyUI-CogVideoXWrapper` integration
- **VideoSys**: High-performance video generation infrastructure  
- **xDiT**: Multi-GPU parallel inference via `tools/parallel_inference/`
- **DiffSynth-Studio**: Alternative diffusion engine implementation

### Development Tools

- **Weight Conversion**: `tools/convert_weight_sat2hf.py` for SAT↔Diffusers
- **LoRA Management**: `tools/export_sat_lora_weight.py`, `tools/load_cogvideox_lora.py`
- **Caption Generation**: `tools/caption/` for video understanding
- **Multi-model Pipeline**: `tools/llm_flux_cogvideox/` for automated workflows

**Sources:** [README.md:304-341](), [tools/convert_weight_sat2hf.py:1-50](), [tools/parallel_inference/parallel_inference_xdit.py:1-50]()

---

# Page: Getting Started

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

# Page: Inference and Generation

# Inference and Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



This document covers the complete inference and generation pipeline for CogVideoX models, including command-line interfaces, web interfaces, and advanced inference techniques. It details how to transform user prompts into high-quality video outputs using the various inference engines and optimization strategies available in the codebase.

For information about training and fine-tuning these models, see [Training and Fine-tuning](#4). For framework-specific implementation details, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Inference Pipeline Overview

The CogVideoX inference system supports multiple input modalities and execution pathways, from simple command-line tools to sophisticated web interfaces with integrated post-processing capabilities.

```mermaid
graph TD
    subgraph "User Input"
        UP["User Prompt"]
        IMG["Image Input"]
        VID["Video Input"]
    end
    
    subgraph "Input Processing"
        CD["convert_demo.py<br/>Prompt Enhancement"]
        GLM4["GLM-4 / GPT-4<br/>LLM Processing"]
        PE["Prompt Engineering"]
    end
    
    subgraph "Inference Engines"
        CLI["cli_demo.py<br/>Standard CLI"]
        CLIQ["cli_demo_quantization.py<br/>Quantized CLI"]
        GS["gradio_web_demo.py<br/>Simple Web UI"]
        GC["gradio_composite_demo<br/>Composite UI"]
        VAE["cli_vae_demo.py<br/>VAE Only"]
    end
    
    subgraph "Model Backends"
        DIFFUSERS["Diffusers Framework<br/>CogVideoXPipeline"]
        SAT["SAT Framework<br/>sample_video.py"]
    end
    
    subgraph "Task Execution"
        T2V["Text-to-Video"]
        I2V["Image-to-Video"] 
        V2V["Video-to-Video"]
        DDIM["DDIM Inversion"]
    end
    
    subgraph "Output Processing"
        UPSCALE["Real-ESRGAN<br/>Super-Resolution"]
        RIFE["RIFE<br/>Frame Interpolation"]
        EXPORT["Video Export<br/>MP4 + GIF"]
    end
    
    UP --> CD
    CD --> GLM4
    GLM4 --> PE
    
    PE --> CLI
    PE --> CLIQ  
    PE --> GS
    PE --> GC
    IMG --> I2V
    VID --> V2V
    
    CLI --> DIFFUSERS
    CLIQ --> DIFFUSERS
    GS --> DIFFUSERS
    GC --> DIFFUSERS
    VAE --> DIFFUSERS
    
    SAT --> T2V
    SAT --> I2V
    
    DIFFUSERS --> T2V
    DIFFUSERS --> I2V
    DIFFUSERS --> V2V
    DIFFUSERS --> DDIM
    
    T2V --> UPSCALE
    I2V --> RIFE
    V2V --> EXPORT
    DDIM --> EXPORT
    
    UPSCALE --> EXPORT
    RIFE --> EXPORT
```

Sources: [README.md:360-382](), [inference/cli_demo.py](), [inference/gradio_composite_demo](), [inference/convert_demo.py]()

## Input Processing and Prompt Enhancement

CogVideoX models are trained on long, detailed prompts, requiring input transformation to match the training distribution. The system provides automated prompt enhancement using large language models.

### Prompt Enhancement Pipeline

```mermaid
graph LR
    subgraph "User Input Processing"
        UI["User Input<br/>Short Prompt"]
        CD["convert_demo.py"]
        LLM["LLM API Call"]
        EP["Enhanced Prompt"]
    end
    
    subgraph "LLM Backends"
        GLM4["GLM-4<br/>Default Backend"]
        GPT4["GPT-4<br/>Alternative"]
        GEMINI["Gemini<br/>Alternative"]
    end
    
    subgraph "Prompt Validation"
        TL["Token Length Check<br/>224/226 tokens max"]
        TE["Text Encoding<br/>T5EncoderModel"]
        EMB["Text Embeddings"]
    end
    
    UI --> CD
    CD --> LLM
    LLM --> GLM4
    LLM --> GPT4
    LLM --> GEMINI
    
    GLM4 --> EP
    GPT4 --> EP
    GEMINI --> EP
    
    EP --> TL
    TL --> TE
    TE --> EMB
```

The `convert_demo.py` script demonstrates how user inputs are transformed into model-appropriate prompts. The system defaults to GLM-4 but supports any compatible large language model for prompt enhancement.

| Model Variant | Token Limit | Recommended Prompt Length |
|---------------|-------------|---------------------------|
| CogVideoX-2B | 226 tokens | 200+ tokens |
| CogVideoX-5B | 226 tokens | 200+ tokens |
| CogVideoX1.5-5B | 224 tokens | 200+ tokens |

Sources: [inference/convert_demo.py](), [README.md:88-93](), [README.md:234-241]()

## Core Inference Engines

The codebase provides multiple inference interfaces optimized for different use cases, from research experimentation to production deployment.

### CLI Inference Engines

```mermaid
graph TD
    subgraph "CLI Interface Layer"
        CLI["cli_demo.py<br/>main()"]
        CLIQ["cli_demo_quantization.py<br/>main()"]
        VAE["cli_vae_demo.py<br/>main()"]
    end
    
    subgraph "Pipeline Classes"
        CVXP["CogVideoXPipeline"]
        CVXDP["CogVideoXDDIMPipeline"] 
        CVXI2V["CogVideoXImageToVideoPipeline"]
        CVXV2V["CogVideoXVideoToVideoPipeline"]
    end
    
    subgraph "Model Components"
        TRANS["CogVideoXTransformer3DModel"]
        VAED["AutoencoderKLCogVideoX"]
        TE["T5EncoderModel"]
        SCHED["CogVideoXDDIMScheduler"]
    end
    
    subgraph "Optimization Features"
        SEQ["enable_sequential_cpu_offload()"]
        SLICE["vae.enable_slicing()"]
        TILE["vae.enable_tiling()"]
        QUANT["torchao quantization"]
    end
    
    CLI --> CVXP
    CLIQ --> CVXP
    VAE --> VAED
    
    CVXP --> TRANS
    CVXDP --> TRANS
    CVXI2V --> TRANS
    CVXV2V --> TRANS
    
    CVXP --> VAED
    CVXP --> TE
    CVXP --> SCHED
    
    CLI --> SEQ
    CLI --> SLICE
    CLI --> TILE
    CLIQ --> QUANT
```

### Key CLI Parameters

| Parameter | Purpose | Default | CLI Demo Usage |
|-----------|---------|---------|----------------|
| `--model_path` | Model identifier | "THUDM/CogVideoX-5b" | [cli_demo.py:50-60]() |
| `--prompt` | Input text | Required | [cli_demo.py:70-75]() |
| `--num_inference_steps` | Denoising steps | 50 | [cli_demo.py:80-85]() |
| `--guidance_scale` | CFG strength | 6.0 | [cli_demo.py:90-95]() |
| `--num_videos_per_prompt` | Batch size | 1 | [cli_demo.py:100-105]() |
| `--dtype` | Precision | "bfloat16" | [cli_demo.py:110-115]() |

Sources: [inference/cli_demo.py](), [inference/cli_demo_quantization.py](), [inference/cli_vae_demo.py]()

### Web Interface Architecture

```mermaid
graph TD
    subgraph "Gradio Interface Layer"
        GWD["gradio_web_demo.py<br/>create_interface()"]
        GCD["gradio_composite_demo<br/>app.py"]
        FUNC["Interface Functions"]
    end
    
    subgraph "Core Generation Functions"
        GEN["generate_video()"]
        PROC["process_video()"]
        UP["upscale_video()"]
        INTERP["interpolate_frames()"]
    end
    
    subgraph "Integration Components"
        FLUX["FLUX Model<br/>Image Generation"]
        LLM["LLM Enhancement"]
        COGVX["CogVideoX Pipeline"]
        POST["Post-processing"]
    end
    
    subgraph "UI Components"
        INPUT["gr.Textbox<br/>Prompt Input"]
        SLIDER["gr.Slider<br/>Parameters"]
        OUTPUT["gr.Video<br/>Output Display"]
        GALLERY["gr.Gallery<br/>Results"]
    end
    
    GWD --> FUNC
    GCD --> FUNC
    FUNC --> GEN
    FUNC --> PROC
    
    GEN --> LLM
    LLM --> FLUX
    FLUX --> COGVX
    COGVX --> POST
    
    POST --> UP
    POST --> INTERP
    
    INPUT --> GEN
    SLIDER --> GEN
    GEN --> OUTPUT
    OUTPUT --> GALLERY
```

The composite demo integrates multiple AI models in a pipeline: LLM for prompt enhancement, FLUX for image generation, and CogVideoX for video generation, with optional post-processing.

Sources: [inference/gradio_web_demo.py](), [inference/gradio_composite_demo](), [README.md:368-382]()

## Model Variants and Task Support

CogVideoX supports multiple model variants with different capabilities, resolutions, and memory requirements.

### Model Variant Capabilities

```mermaid
graph TD
    subgraph "CogVideoX-2B"
        CX2B["CogVideoX-2B<br/>720x480, 6s, 8fps"]
        CX2B_T2V["Text-to-Video"]
        CX2B_MEM["4GB VRAM min"]
    end
    
    subgraph "CogVideoX-5B"
        CX5B["CogVideoX-5B<br/>720x480, 6s, 8fps"]
        CX5B_T2V["Text-to-Video"]
        CX5B_I2V["CogVideoX-5B-I2V<br/>Image-to-Video"]
        CX5B_MEM["5GB VRAM min"]
    end
    
    subgraph "CogVideoX1.5-5B"
        CX15["CogVideoX1.5-5B<br/>1360x768, 10s, 16fps"]
        CX15_I2V["CogVideoX1.5-5B-I2V<br/>Any Resolution"]
        CX15_T2V["Text-to-Video"]
        CX15_MEM["10GB VRAM min"]
    end
    
    subgraph "Task Types"
        T2V_TASK["Text-to-Video<br/>CogVideoXPipeline"]
        I2V_TASK["Image-to-Video<br/>CogVideoXImageToVideoPipeline"]
        V2V_TASK["Video-to-Video<br/>CogVideoXVideoToVideoPipeline"]
    end
    
    CX2B --> CX2B_T2V
    CX2B_T2V --> T2V_TASK
    
    CX5B --> CX5B_T2V
    CX5B --> CX5B_I2V
    CX5B_T2V --> T2V_TASK
    CX5B_I2V --> I2V_TASK
    
    CX15 --> CX15_T2V
    CX15 --> CX15_I2V
    CX15_T2V --> T2V_TASK
    CX15_I2V --> I2V_TASK
    
    V2V_TASK --> T2V_TASK
```

### Frame and Resolution Specifications

| Model | Resolution | Frames Formula | Default Frames | Duration | Frame Rate |
|-------|------------|----------------|-----------------|----------|------------|
| CogVideoX-2B | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX-5B | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX-5B-I2V | 720×480 | 8N + 1, N ≤ 6 | 49 | 6 seconds | 8 fps |
| CogVideoX1.5-5B | 1360×768 | 16N + 1, N ≤ 10 | 81 | 5-10 seconds | 16 fps |
| CogVideoX1.5-5B-I2V | Flexible* | 16N + 1, N ≤ 10 | 81 | 5-10 seconds | 16 fps |

*CogVideoX1.5-5B-I2V supports any resolution where Min(W,H) = 768, 768 ≤ Max(W,H) ≤ 1360, and Max(W,H) % 16 = 0.

Sources: [README.md:181-272](), [README.md:198-258]()

## Advanced Inference Techniques

### Quantization and Memory Optimization

The system supports multiple quantization strategies to reduce memory requirements while maintaining video quality.

```mermaid
graph TD
    subgraph "Quantization Methods"
        INT8["INT8 Quantization<br/>torchao"]
        FP8["FP8 Quantization<br/>H100+ only"]
        QUANTO["Optimum-quanto"]
    end
    
    subgraph "Memory Optimizations"
        CPU_OFF["enable_sequential_cpu_offload()"]
        VAE_SLICE["vae.enable_slicing()"]
        VAE_TILE["vae.enable_tiling()"]
        COMPILE["torch.compile()"]
    end
    
    subgraph "Target Components"
        TEXT_ENC["Text Encoder"]
        TRANSFORMER["Transformer Model"]
        VAE_MODEL["VAE Model"]
    end
    
    subgraph "Performance Trade-offs"
        MEM_RED["Memory Reduction<br/>~30-50%"]
        SPEED_RED["Speed Reduction<br/>~20-40%"]
        QUAL_LOSS["Quality Loss<br/>Minimal"]
    end
    
    INT8 --> TEXT_ENC
    INT8 --> TRANSFORMER
    INT8 --> VAE_MODEL
    FP8 --> TRANSFORMER
    QUANTO --> TEXT_ENC
    
    CPU_OFF --> MEM_RED
    VAE_SLICE --> MEM_RED
    VAE_TILE --> MEM_RED
    
    INT8 --> SPEED_RED
    FP8 --> SPEED_RED
    
    COMPILE --> MEM_RED
    COMPILE --> QUAL_LOSS
```

### DDIM Inversion for Video Editing

DDIM inversion enables video-to-video editing by inverting the denoising process to obtain noise representations that can be modified and re-generated.

```mermaid
graph LR
    subgraph "DDIM Inversion Pipeline"
        INPUT_VID["Input Video<br/>MP4/AVI"]
        DDIM_INV["ddim_inversion.py<br/>DDIMInversion"]
        NOISE["Inverted Noise<br/>Latent Space"]
        EDIT["Noise Editing<br/>Text Guidance"]
        DENOISE["Denoising Process<br/>CogVideoXDDIMPipeline"]
        OUTPUT_VID["Edited Video<br/>Output"]
    end
    
    INPUT_VID --> DDIM_INV
    DDIM_INV --> NOISE
    NOISE --> EDIT
    EDIT --> DENOISE
    DENOISE --> OUTPUT_VID
```

Sources: [inference/cli_demo_quantization.py](), [inference/ddim_inversion.py](), [README.md:282-301]()

## Parallel and Distributed Inference

For high-throughput applications, the system supports multi-GPU parallel inference through integration with external frameworks.

### Multi-GPU Inference Architecture

```mermaid
graph TD
    subgraph "Parallel Inference Tools"
        XDIT["xDiT Framework<br/>parallel_inference_xdit.py"]
        VIDEOSYS["VideoSys Framework"]
        COMFYUI["ComfyUI Integration"]
    end
    
    subgraph "GPU Distribution"
        GPU1["GPU 0<br/>Transformer Layers 0-N"]
        GPU2["GPU 1<br/>Transformer Layers N-M"] 
        GPU3["GPU 2<br/>VAE Processing"]
        GPU4["GPU 3<br/>Text Encoding"]
    end
    
    subgraph "Communication Layer"
        NCCL["NCCL Backend"]
        PIPELINE["Pipeline Parallelism"]
        TENSOR["Tensor Parallelism"]
    end
    
    XDIT --> GPU1
    XDIT --> GPU2
    XDIT --> GPU3
    XDIT --> GPU4
    
    GPU1 --> NCCL
    GPU2 --> NCCL
    GPU3 --> PIPELINE
    GPU4 --> TENSOR
```

### Performance Scaling

| GPU Configuration | CogVideoX-2B | CogVideoX-5B | CogVideoX1.5-5B |
|-------------------|--------------|--------------|-----------------|
| Single A100 | ~90 seconds | ~180 seconds | ~1000 seconds |
| Single H100 | ~45 seconds | ~90 seconds | ~550 seconds |
| Multi-GPU (2x) | ~25 seconds | ~50 seconds | ~300 seconds |
| Multi-GPU (4x) | ~15 seconds | ~30 seconds | ~150 seconds |

Sources: [tools/parallel_inference/parallel_inference_xdit.py](), [README.md:228-232](), [README.md:318-328]()

## Output Processing and Export

Generated videos can be enhanced through integrated post-processing tools for improved visual quality and extended duration.

### Post-Processing Pipeline

```mermaid
graph TD
    subgraph "Raw Video Output"
        RAW["Generated Video<br/>Base Resolution"]
        FRAMES["Individual Frames<br/>PNG Sequence"]
    end
    
    subgraph "Enhancement Tools"
        ESRGAN["Real-ESRGAN<br/>Super-Resolution"]
        RIFE_TOOL["RIFE<br/>Frame Interpolation"]
        STABLE_SR["Stable Diffusion<br/>Upscaling"]
    end
    
    subgraph "Export Formats"
        MP4["MP4 Export<br/>H.264/H.265"]
        GIF["GIF Export<br/>Optimized"]
        WEBM["WebM Export<br/>Web Optimized"]
    end
    
    subgraph "Quality Settings"
        BITRATE["Bitrate Control"]
        FPS_OUT["FPS Adjustment"]
        CODEC["Codec Selection"]
    end
    
    RAW --> FRAMES
    FRAMES --> ESRGAN
    FRAMES --> RIFE_TOOL
    ESRGAN --> STABLE_SR
    
    STABLE_SR --> MP4
    RIFE_TOOL --> GIF
    RAW --> WEBM
    
    BITRATE --> MP4
    FPS_OUT --> GIF
    CODEC --> WEBM
```

The system integrates with multiple enhancement tools accessible through the composite Gradio interface, allowing users to upscale resolution and interpolate frames for smoother playback.

Sources: [inference/gradio_composite_demo](), [README.md:368-373](), [tools/llm_flux_cogvideox]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_LICENSE](MODEL_LICENSE)
- [inference/cli_demo.py](inference/cli_demo.py)
- [inference/cli_vae_demo.py](inference/cli_vae_demo.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the command-line interface (CLI) tools for CogVideoX video generation. The CLI interface provides direct command-line access to video generation capabilities through two primary tools: the main video generation interface and a specialized VAE encoding/decoding tool.

For web-based interfaces, see [Web Interfaces](#3.2). For advanced inference techniques including quantization and DDIM inversion, see [Advanced Inference](#3.3).

## Overview

The CogVideoX CLI interface consists of two main components that provide command-line access to different aspects of the video generation pipeline:

```mermaid
graph TB
    subgraph "CLI Interface Components"
        MAIN_CLI["cli_demo.py<br/>Main Video Generation"]
        VAE_CLI["cli_vae_demo.py<br/>VAE Operations"]
    end
    
    subgraph "Generation Types"
        T2V["Text-to-Video (t2v)"]
        I2V["Image-to-Video (i2v)"]
        V2V["Video-to-Video (v2v)"]
    end
    
    subgraph "VAE Operations"
        ENCODE["Video Encoding"]
        DECODE["Latent Decoding"]
        BOTH["Encode + Decode"]
    end
    
    subgraph "Core Pipelines"
        PIPE_T2V["CogVideoXPipeline"]
        PIPE_I2V["CogVideoXImageToVideoPipeline"]
        PIPE_V2V["CogVideoXVideoToVideoPipeline"]
        VAE_MODEL["AutoencoderKLCogVideoX"]
    end
    
    MAIN_CLI --> T2V
    MAIN_CLI --> I2V
    MAIN_CLI --> V2V
    
    VAE_CLI --> ENCODE
    VAE_CLI --> DECODE
    VAE_CLI --> BOTH
    
    T2V --> PIPE_T2V
    I2V --> PIPE_I2V
    V2V --> PIPE_V2V
    
    ENCODE --> VAE_MODEL
    DECODE --> VAE_MODEL
    BOTH --> VAE_MODEL
```

**Sources:** [inference/cli_demo.py:1-21](), [inference/cli_vae_demo.py:1-26]()

## Main CLI Demo (`cli_demo.py`)

The primary CLI interface is implemented in `cli_demo.py`, which provides comprehensive video generation capabilities through the `generate_video` function.

### Core Architecture

```mermaid
graph TD
    subgraph "CLI Entry Point"
        MAIN["if __name__ == '__main__'"]
        PARSER["argparse.ArgumentParser"]
        ARGS["args = parser.parse_args()"]
    end
    
    subgraph "Main Function"
        GEN_VIDEO["generate_video()"]
        PARAMS["Function Parameters<br/>prompt, model_path, lora_path, etc."]
    end
    
    subgraph "Pipeline Selection Logic"
        MODEL_NAME["model_name = model_path.split('/')[-1].lower()"]
        GEN_TYPE_CHECK["if generate_type == 'i2v'"]
        PIPE_I2V_INIT["CogVideoXImageToVideoPipeline.from_pretrained()"]
        PIPE_T2V_INIT["CogVideoXPipeline.from_pretrained()"]
        PIPE_V2V_INIT["CogVideoXVideoToVideoPipeline.from_pretrained()"]
    end
    
    subgraph "Media Loading"
        LOAD_IMAGE["load_image(image_or_video_path)"]
        LOAD_VIDEO["load_video(image_or_video_path)"]
    end
    
    subgraph "Pipeline Configuration"
        LORA_LOAD["pipe.load_lora_weights()"]
        SCHEDULER["CogVideoXDPMScheduler.from_config()"]
        CPU_OFFLOAD["pipe.enable_sequential_cpu_offload()"]
        VAE_OPT["pipe.vae.enable_slicing()"]
    end
    
    subgraph "Video Generation"
        GEN_I2V["pipe(prompt, image, ...)"]
        GEN_T2V["pipe(prompt, ...)"]
        GEN_V2V["pipe(prompt, video, ...)"]
        EXPORT["export_to_video(video_generate, output_path, fps)"]
    end
    
    MAIN --> PARSER
    PARSER --> ARGS
    ARGS --> GEN_VIDEO
    GEN_VIDEO --> PARAMS
    PARAMS --> MODEL_NAME
    MODEL_NAME --> GEN_TYPE_CHECK
    
    GEN_TYPE_CHECK -->|"i2v"| PIPE_I2V_INIT
    GEN_TYPE_CHECK -->|"t2v"| PIPE_T2V_INIT
    GEN_TYPE_CHECK -->|"v2v"| PIPE_V2V_INIT
    
    PIPE_I2V_INIT --> LOAD_IMAGE
    PIPE_V2V_INIT --> LOAD_VIDEO
    
    PIPE_I2V_INIT --> LORA_LOAD
    PIPE_T2V_INIT --> LORA_LOAD
    PIPE_V2V_INIT --> LORA_LOAD
    
    LORA_LOAD --> SCHEDULER
    SCHEDULER --> CPU_OFFLOAD
    CPU_OFFLOAD --> VAE_OPT
    
    VAE_OPT -->|"i2v"| GEN_I2V
    VAE_OPT -->|"t2v"| GEN_T2V
    VAE_OPT -->|"v2v"| GEN_V2V
    
    GEN_I2V --> EXPORT
    GEN_T2V --> EXPORT
    GEN_V2V --> EXPORT
```

**Sources:** [inference/cli_demo.py:198-271](), [inference/cli_demo.py:52-195]()

### Model Resolution Configuration

The CLI automatically selects appropriate resolutions based on the model being used:

| Model Name | Width | Height | Notes |
|------------|-------|--------|-------|
| `cogvideox1.5-5b-i2v` | 768 | 1360 | CogVideoX 1.5 I2V |
| `cogvideox1.5-5b` | 768 | 1360 | CogVideoX 1.5 T2V |
| `cogvideox-5b-i2v` | 480 | 720 | CogVideoX 1.0 I2V |
| `cogvideox-5b` | 480 | 720 | CogVideoX 1.0 T2V |
| `cogvideox-2b` | 480 | 720 | CogVideoX 2B |

**Sources:** [inference/cli_demo.py:40-49](), [inference/cli_demo.py:98-116]()

### Command Line Arguments

The CLI accepts the following primary arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--prompt` | str | Required | Video description text |
| `--model_path` | str | `THUDM/CogVideoX1.5-5B` | Model identifier or path |
| `--generate_type` | str | `t2v` | Generation type: `t2v`, `i2v`, `v2v` |
| `--image_or_video_path` | str | None | Input media for I2V/V2V |
| `--lora_path` | str | None | LoRA weights path |
| `--output_path` | str | `./output.mp4` | Output video path |
| `--num_frames` | int | 81 | Number of frames to generate |
| `--num_inference_steps` | int | 50 | Inference steps |
| `--guidance_scale` | float | 6.0 | CFG guidance scale |
| `--seed` | int | 42 | Random seed |
| `--fps` | int | 16 | Output video FPS |

**Sources:** [inference/cli_demo.py:199-251]()

## VAE CLI Demo (`cli_vae_demo.py`)

The VAE CLI tool provides direct access to the video encoder/decoder components for testing and debugging purposes.

### VAE Operations Architecture

```mermaid
graph TD
    subgraph "CLI Entry Point"
        VAE_MAIN["if __name__ == '__main__'"]
        VAE_PARSER["argparse.ArgumentParser"]
        VAE_ARGS["args = parser.parse_args()"]
    end
    
    subgraph "Mode Selection"
        MODE_CHECK["args.mode"]
        ENCODE_MODE["mode == 'encode'"]
        DECODE_MODE["mode == 'decode'"]
        BOTH_MODE["mode == 'both'"]
    end
    
    subgraph "Encode Operations"
        ENCODE_FUNC["encode_video()"]
        VAE_MODEL_ENC["AutoencoderKLCogVideoX.from_pretrained()"]
        VIDEO_READER["imageio.get_reader(video_path)"]
        FRAMES_TENSOR["torch.stack(frames)"]
        VAE_ENCODE["model.encode(frames_tensor)"]
        SAVE_TENSOR["torch.save(encoded_output, 'encoded.pt')"]
    end
    
    subgraph "Decode Operations"
        DECODE_FUNC["decode_video()"]
        VAE_MODEL_DEC["AutoencoderKLCogVideoX.from_pretrained()"]
        LOAD_TENSOR["torch.load(encoded_tensor_path)"]
        VAE_DECODE["model.decode(encoded_frames)"]
        SAVE_VIDEO_FUNC["save_video()"]
        VIDEO_WRITER["imageio.get_writer()"]
    end
    
    VAE_MAIN --> VAE_PARSER
    VAE_PARSER --> VAE_ARGS
    VAE_ARGS --> MODE_CHECK
    
    MODE_CHECK --> ENCODE_MODE
    MODE_CHECK --> DECODE_MODE
    MODE_CHECK --> BOTH_MODE
    
    ENCODE_MODE --> ENCODE_FUNC
    DECODE_MODE --> DECODE_FUNC
    BOTH_MODE --> ENCODE_FUNC
    BOTH_MODE --> DECODE_FUNC
    
    ENCODE_FUNC --> VAE_MODEL_ENC
    VAE_MODEL_ENC --> VIDEO_READER
    VIDEO_READER --> FRAMES_TENSOR
    FRAMES_TENSOR --> VAE_ENCODE
    VAE_ENCODE --> SAVE_TENSOR
    
    DECODE_FUNC --> VAE_MODEL_DEC
    VAE_MODEL_DEC --> LOAD_TENSOR
    LOAD_TENSOR --> VAE_DECODE
    VAE_DECODE --> SAVE_VIDEO_FUNC
    SAVE_VIDEO_FUNC --> VIDEO_WRITER
```

**Sources:** [inference/cli_vae_demo.py:105-163](), [inference/cli_vae_demo.py:36-103]()

### VAE Command Line Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--model_path` | str | Yes | Path to CogVideoX VAE model |
| `--mode` | str | Yes | Operation mode: `encode`, `decode`, `both` |
| `--video_path` | str | Conditional | Input video path (for encoding) |
| `--encoded_path` | str | Conditional | Encoded tensor path (for decoding) |
| `--output_path` | str | No | Output directory (default: `.`) |
| `--dtype` | str | No | Data type: `float16` or `bfloat16` |
| `--device` | str | No | Compute device (default: `cuda`) |

**Sources:** [inference/cli_vae_demo.py:106-136]()

## Usage Examples

### Basic Text-to-Video Generation

```bash
python cli_demo.py \
    --prompt "A girl riding a bike in a park" \
    --model_path THUDM/CogVideoX1.5-5B \
    --generate_type t2v \
    --output_path ./my_video.mp4
```

### Image-to-Video with LoRA

```bash
python cli_demo.py \
    --prompt "The image comes to life with gentle movement" \
    --model_path THUDM/CogVideoX-5B-I2V \
    --generate_type i2v \
    --image_or_video_path ./input_image.jpg \
    --lora_path ./my_lora_weights \
    --num_frames 49 \
    --guidance_scale 7.0
```

### VAE Encoding and Decoding

```bash
# Encode video to latent representation
python cli_vae_demo.py \
    --model_path THUDM/CogVideoX-5B \
    --video_path ./input_video.mp4 \
    --mode encode \
    --output_path ./encoded_output

# Decode latent back to video
python cli_vae_demo.py \
    --model_path THUDM/CogVideoX-5B \
    --encoded_path ./encoded_output/encoded.pt \
    --mode decode \
    --output_path ./decoded_output
```

**Sources:** [inference/cli_demo.py:10-20](), [inference/cli_vae_demo.py:7-25]()

## Memory Optimization Features

Both CLI tools include memory optimization features to handle large video generation workloads:

### Pipeline Optimizations

The main CLI implements several memory optimization techniques:

- **Sequential CPU Offload**: `pipe.enable_sequential_cpu_offload()` moves model components to CPU when not in use
- **VAE Slicing**: `pipe.vae.enable_slicing()` processes VAE operations in smaller chunks
- **VAE Tiling**: `pipe.vae.enable_tiling()` enables spatial tiling for large resolution videos

### VAE-Specific Optimizations

The VAE CLI includes optimizations for encoding/decoding operations:

- **Model Slicing**: `model.enable_slicing()` for memory-efficient encoding
- **Model Tiling**: `model.enable_tiling()` for handling large video frames

### Memory Usage Guidelines

| Operation | GPU Memory | Notes |
|-----------|------------|-------|
| VAE Encoding | ~18GB | For typical video sizes |
| VAE Decoding | ~4GB | Significantly less than encoding |
| Full T2V Generation | Variable | Depends on model size and optimizations |

**Sources:** [inference/cli_demo.py:144-152](), [inference/cli_vae_demo.py:52-53](), [inference/cli_vae_demo.py:8-24]()

---

# Page: Web Interfaces

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/gradio_composite_demo/README.md](inference/gradio_composite_demo/README.md)
- [inference/gradio_composite_demo/app.py](inference/gradio_composite_demo/app.py)
- [inference/gradio_composite_demo/requirements.txt](inference/gradio_composite_demo/requirements.txt)
- [inference/gradio_composite_demo/rife_model.py](inference/gradio_composite_demo/rife_model.py)
- [resources/galary_prompt.md](resources/galary_prompt.md)
- [tools/llm_flux_cogvideox/gradio_page.py](tools/llm_flux_cogvideox/gradio_page.py)
- [tools/replicate/cog.yaml](tools/replicate/cog.yaml)

</details>



This document covers the Gradio-based web interfaces provided by CogVideoX for interactive video generation. These interfaces allow users to generate videos through browser-based applications without requiring command-line interaction.

For command-line video generation, see [CLI Interface](#3.1). For advanced inference techniques like quantization, see [Advanced Inference](#3.3).

## Overview

CogVideoX provides two main web interface implementations:

1. **Composite Demo** - A comprehensive interface supporting text-to-video (T2V), image-to-video (I2V), and video-to-video (V2V) generation with post-processing features
2. **Multi-Stage Pipeline** - A specialized interface that combines LLM caption enhancement, FLUX image generation, and CogVideoX video generation

Both interfaces are built using Gradio and provide real-time progress tracking, result visualization, and file download capabilities.

## Composite Demo Interface

The main web interface is implemented in [inference/gradio_composite_demo/app.py]() and provides a feature-rich environment for video generation with multiple input modalities.

### Core Pipeline Integration

```mermaid
graph TD
    subgraph "Input Processing"
        UI_PROMPT["User Prompt Input"]
        UI_IMAGE["Image Upload"]
        UI_VIDEO["Video Upload"]
        ENHANCE["Prompt Enhancement<br/>convert_prompt()"]
    end
    
    subgraph "Core Pipelines"
        PIPE_T2V["CogVideoXPipeline<br/>Text-to-Video"]
        PIPE_I2V["CogVideoXImageToVideoPipeline<br/>Image-to-Video"]
        PIPE_V2V["CogVideoXVideoToVideoPipeline<br/>Video-to-Video"]
    end
    
    subgraph "Post-Processing"
        UPSCALE["Real-ESRGAN<br/>upscale_batch_and_concatenate()"]
        RIFE["RIFE Interpolation<br/>rife_inference_with_latents()"]
        VIDEO_EXPORT["Video Export<br/>save_video()"]
        GIF_EXPORT["GIF Export<br/>convert_to_gif()"]
    end
    
    subgraph "Model Components"
        OPENAI_API["OpenAI API<br/>GLM-4 Model"]
        ESRGAN_MODEL["upscale_model<br/>Real-ESRGAN"]
        RIFE_MODEL["frame_interpolation_model<br/>RIFE"]
    end
    
    UI_PROMPT --> ENHANCE
    ENHANCE --> OPENAI_API
    UI_PROMPT --> PIPE_T2V
    UI_IMAGE --> PIPE_I2V
    UI_VIDEO --> PIPE_V2V
    
    PIPE_T2V --> UPSCALE
    PIPE_I2V --> UPSCALE
    PIPE_V2V --> UPSCALE
    
    UPSCALE --> ESRGAN_MODEL
    UPSCALE --> RIFE
    RIFE --> RIFE_MODEL
    RIFE --> VIDEO_EXPORT
    VIDEO_EXPORT --> GIF_EXPORT
```

Sources: [inference/gradio_composite_demo/app.py:21-84](), [inference/gradio_composite_demo/app.py:223-274]()

### Key Interface Components

The composite demo interface implements several core functions:

| Function | Purpose | Input Types | Location |
|----------|---------|-------------|----------|
| `infer()` | Main inference orchestration | prompt, image, video, parameters | [app.py:223-274]() |
| `generate()` | Full generation pipeline with post-processing | UI inputs, processing flags | [app.py:454-497]() |
| `convert_prompt()` | OpenAI-based prompt enhancement | text prompt | [app.py:173-220]() |
| `resize_if_unfit()` | Video preprocessing for V2V | video file | [app.py:99-106]() |

### Generation Modes

The interface supports three distinct generation modes through conditional pipeline selection:

```mermaid
flowchart TD
    INPUT_CHECK["Input Analysis"]
    
    subgraph "T2V Mode"
        T2V_PIPELINE["pipe(prompt=prompt,<br/>num_frames=49,<br/>use_dynamic_cfg=True)"]
    end
    
    subgraph "I2V Mode"
        I2V_RESIZE["Image.resize(720, 480)"]
        I2V_PIPELINE["pipe_image(image=image,<br/>prompt=prompt,<br/>use_dynamic_cfg=True)"]
    end
    
    subgraph "V2V Mode"
        V2V_LOAD["load_video()[:49]"]
        V2V_PIPELINE["pipe_video(video=video,<br/>prompt=prompt,<br/>strength=video_strength)"]
    end
    
    INPUT_CHECK -->|"video_input is not None"| V2V_LOAD
    INPUT_CHECK -->|"image_input is not None"| I2V_RESIZE
    INPUT_CHECK -->|"text only"| T2V_PIPELINE
    
    V2V_LOAD --> V2V_PIPELINE
    I2V_RESIZE --> I2V_PIPELINE
```

Sources: [inference/gradio_composite_demo/app.py:236-272]()

### Post-Processing Features

The interface includes optional post-processing capabilities:

- **Super-Resolution**: Uses Real-ESRGAN to upscale from 720×480 to 2880×1920 via `utils.upscale_batch_and_concatenate()`
- **Frame Interpolation**: Uses RIFE to interpolate from 8fps to 16fps via `rife_inference_with_latents()`
- **Video Export**: Supports MP4 and GIF formats with automatic cleanup

Sources: [inference/gradio_composite_demo/app.py:474-477](), [inference/gradio_composite_demo/rife_model.py:162-175]()

## Multi-Stage Pipeline Interface

The specialized multi-stage interface at [tools/llm_flux_cogvideox/gradio_page.py]() implements a sequential pipeline combining multiple generative models.

### Pipeline Architecture

```mermaid
graph LR
    subgraph "Stage 1: Caption Generation"
        USER_PROMPT["User Input"]
        LLM_SYSTEM["SYSTEM_PROMPT<br/>Video Description Rules"]
        LLAMA_MODEL["caption_generator<br/>Meta-Llama-3.1-8B-Instruct"]
        ENHANCED_CAPTION["Enhanced Caption"]
    end
    
    subgraph "Stage 2: Image Generation"
        FLUX_PIPELINE["image_generator<br/>FLUX.1-dev"]
        GENERATED_IMAGE["Generated Image<br/>720x480"]
    end
    
    subgraph "Stage 3: Video Generation"
        COGVIDEO_PIPELINE["video_generator<br/>CogVideoXImageToVideoPipeline"]
        FINAL_VIDEO["Final Video<br/>49 frames, 8fps"]
    end
    
    USER_PROMPT --> LLM_SYSTEM
    LLM_SYSTEM --> LLAMA_MODEL
    LLAMA_MODEL --> ENHANCED_CAPTION
    
    ENHANCED_CAPTION --> FLUX_PIPELINE
    FLUX_PIPELINE --> GENERATED_IMAGE
    
    ENHANCED_CAPTION --> COGVIDEO_PIPELINE
    GENERATED_IMAGE --> COGVIDEO_PIPELINE
    COGVIDEO_PIPELINE --> FINAL_VIDEO
```

Sources: [tools/llm_flux_cogvideox/gradio_page.py:77-90](), [tools/llm_flux_cogvideox/gradio_page.py:93-101](), [tools/llm_flux_cogvideox/gradio_page.py:104-119]()

### Stage Implementation Details

Each stage is implemented as a separate function with specific model configurations:

| Stage | Function | Model | Key Parameters |
|-------|----------|--------|----------------|
| Caption | `generate_caption()` | Meta-Llama-3.1-8B-Instruct | max_new_tokens=226, random word limits |
| Image | `generate_image()` | FLUX.1-dev | height=480, width=720, steps=30 |
| Video | `generate_video()` | CogVideoX-5B-I2V | num_frames=49, steps=50, guidance=6 |

Sources: [tools/llm_flux_cogvideox/gradio_page.py:20-48](), [tools/llm_flux_cogvideox/gradio_page.py:77-119]()

## Configuration and Deployment

### Environment Requirements

Both interfaces require specific environment configuration:

**Composite Demo Environment Variables:**
- `OPENAI_API_KEY`: API key for prompt enhancement
- `OPENAI_BASE_URL`: Base URL for OpenAI API
- `GRADIO_TEMP_DIR`: Temporary directory for Gradio files

**Multi-Stage Pipeline Model Paths:**
- `caption_generator_model_id`: Path to Llama model
- `image_generator_model_id`: Path to FLUX model  
- `video_generator_model_id`: Path to CogVideoX-I2V model

Sources: [inference/gradio_composite_demo/README.md:28-33](), [tools/llm_flux_cogvideox/gradio_page.py:20-24]()

### Hardware and Deployment

The interfaces support various deployment configurations:

```mermaid
graph TB
    subgraph "Hardware Configurations"
        LOCAL["Local Deployment<br/>Single GPU"]
        MULTI_GPU["Multi-GPU Setup<br/>device_map='balanced'"]
        CLOUD["Cloud Deployment<br/>Hugging Face Spaces"]
    end
    
    subgraph "Memory Optimizations"
        VAE_SLICING["vae.enable_slicing()"]
        VAE_TILING["vae.enable_tiling()"]
        TORCH_COMPILE["torch.compile(mode='max-autotune')"]
        BF16["torch_dtype=torch.bfloat16"]
    end
    
    subgraph "Queue Management"
        GRADIO_QUEUE["demo.queue(max_size=15)"]
        FILE_CLEANUP["delete_old_files()<br/>10-minute cleanup cycle"]
    end
    
    LOCAL --> VAE_SLICING
    MULTI_GPU --> VAE_SLICING
    CLOUD --> VAE_SLICING
    
    VAE_SLICING --> GRADIO_QUEUE
    VAE_TILING --> GRADIO_QUEUE
    TORCH_COMPILE --> GRADIO_QUEUE
    BF16 --> GRADIO_QUEUE
    
    GRADIO_QUEUE --> FILE_CLEANUP
```

Sources: [inference/gradio_composite_demo/app.py:47-83](), [tools/llm_flux_cogvideox/gradio_page.py:46-55](), [inference/gradio_composite_demo/app.py:286-302]()

### Dependencies and Requirements

The web interfaces require specific package versions defined in [inference/gradio_composite_demo/requirements.txt:1-19]():

- **Core ML**: `torch>=2.5.0`, `diffusers>=0.31.0`, `transformers>=4.44.0`
- **Web Framework**: `gradio>=5.4.0`, `spaces>=0.29.3`
- **Video Processing**: `opencv-python>=4.10.0.84`, `moviepy>=2.0.0`
- **Additional Models**: `openai>=1.45.0` for prompt enhancement

The web interfaces provide accessible entry points for CogVideoX video generation capabilities, supporting both simple text-to-video generation and complex multi-modal workflows with post-processing enhancements.

---

# Page: Advanced Inference

# Advanced Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/cli_demo_quantization.py](inference/cli_demo_quantization.py)
- [inference/ddim_inversion.py](inference/ddim_inversion.py)
- [inference/gradio_web_demo.py](inference/gradio_web_demo.py)

</details>



This document covers specialized inference techniques for CogVideoX that extend beyond basic text-to-video generation. These include DDIM inversion for video editing and quantization for memory optimization. For basic inference workflows, see [CLI Interface](#3.1) and [Web Interfaces](#3.2). For training-related inference configurations, see [Training Configuration](#4.3).

## DDIM Inversion for Video Editing

DDIM (Denoising Diffusion Implicit Models) inversion enables video editing by inverting the diffusion process on existing video frames, then reconstructing with new prompts. This technique allows for semantic editing of real videos while preserving temporal consistency.

### DDIM Inversion Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        VideoInput["Input Video<br/>video_path"]
        GetFrames["get_video_frames()<br/>Frame Sampling & Resize"]
        EncodeFrames["encode_video_frames()<br/>VAE Encoding"]
        VideoLatents["video_latents<br/>Encoded Representation"]
    end
    
    subgraph "Inversion Stage"
        DDIMInverse["DDIMInverseScheduler<br/>Reverse Diffusion"]
        InverseSample["sample()<br/>guidance_scale=0"]
        InverseLatents["inverse_latents<br/>Noise Trajectory"]
    end
    
    subgraph "Reconstruction Stage"
        AttnOverride["OverrideAttnProcessors<br/>CogVideoXAttnProcessor2_0ForDDIMInversion"]
        ReconSample["sample()<br/>New Prompt + Reference"]
        ReconLatents["recon_latents<br/>Edited Video"]
    end
    
    subgraph "Output Processing"
        DecodeLatents["decode_latents()<br/>VAE Decoding"]
        ExportVideo["export_to_video()<br/>MP4 Output"]
    end
    
    VideoInput --> GetFrames
    GetFrames --> EncodeFrames
    EncodeFrames --> VideoLatents
    VideoLatents --> DDIMInverse
    DDIMInverse --> InverseSample
    InverseSample --> InverseLatents
    InverseLatents --> AttnOverride
    AttnOverride --> ReconSample
    ReconSample --> ReconLatents
    ReconLatents --> DecodeLatents
    DecodeLatents --> ExportVideo
```

**Sources: [inference/ddim_inversion.py:263-520]()**

### Key Components

The DDIM inversion implementation uses several specialized components:

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| `DDIMInversionArguments` | Configuration parameters | [inference/ddim_inversion.py:46-63]() |
| `CogVideoXAttnProcessor2_0ForDDIMInversion` | Modified attention processor | [inference/ddim_inversion.py:118-243]() |
| `OverrideAttnProcessors` | Context manager for processor switching | [inference/ddim_inversion.py:246-260]() |
| `get_video_frames` | Video loading and preprocessing | [inference/ddim_inversion.py:263-300]() |
| `sample` | Modified pipeline sampling function | [inference/ddim_inversion.py:321-452]() |

**Sources: [inference/ddim_inversion.py:1-520]()**

### DDIM Inversion Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "CogVideoXPipeline"
    participant Scheduler as "DDIMInverseScheduler"
    participant Transformer as "CogVideoXTransformer3DModel"
    participant VAE as "AutoencoderKLCogVideoX"
    
    User->>Pipeline: Load video + prompt
    Pipeline->>VAE: encode_video_frames()
    VAE-->>Pipeline: video_latents
    
    Note over Pipeline,Scheduler: Inversion Stage
    Pipeline->>Scheduler: DDIMInverseScheduler.step()
    loop num_inference_steps
        Pipeline->>Transformer: Forward pass
        Transformer-->>Pipeline: noise_pred
        Pipeline->>Scheduler: Reverse timestep
    end
    Scheduler-->>Pipeline: inverse_latents
    
    Note over Pipeline,Transformer: Reconstruction Stage  
    Pipeline->>Transformer: Override attention processors
    loop num_inference_steps
        Pipeline->>Transformer: Forward with reference_latents
        Transformer-->>Pipeline: noise_pred
        Pipeline->>Scheduler: Forward timestep
    end
    Pipeline->>VAE: decode_latents()
    VAE-->>User: Reconstructed video
```

**Sources: [inference/ddim_inversion.py:456-520]()**

The process requires CogVideoX-5B model specifically, as indicated by the rotary positional embeddings requirement at [inference/ddim_inversion.py:477-478]().

## Quantized Inference

Quantization reduces memory usage and potentially increases inference speed by using lower precision data types. CogVideoX supports INT8 and FP8 quantization schemes through the `torchao` library.

### Quantization System Architecture

```mermaid
graph TB
    subgraph "Model Components"
        TextEncoder["T5EncoderModel<br/>text_encoder"]
        Transformer["CogVideoXTransformer3DModel<br/>transformer"] 
        VAE["AutoencoderKLCogVideoX<br/>vae"]
    end
    
    subgraph "Quantization Engine"
        QuantizeModel["quantize_model()<br/>torchao integration"]
        INT8["int8_weight_only()<br/>INT8 quantization"]
        FP8["quantize_to_float8()<br/>FP8 quantization<br/>QuantConfig"]
    end
    
    subgraph "Optimizations"
        TorchSettings["torch._inductor.config<br/>Performance tuning"]
        CPUOffload["enable_model_cpu_offload()<br/>Memory management"]
        VAEOptim["vae.enable_slicing()<br/>vae.enable_tiling()"]
    end
    
    subgraph "Pipeline Assembly"
        CogVideoXPipe["CogVideoXPipeline<br/>Quantized components"]
        Scheduler["CogVideoXDPMScheduler<br/>timestep_spacing='trailing'"]
    end
    
    TextEncoder --> QuantizeModel
    Transformer --> QuantizeModel
    VAE --> QuantizeModel
    
    QuantizeModel --> INT8
    QuantizeModel --> FP8
    
    INT8 --> CogVideoXPipe
    FP8 --> CogVideoXPipe
    TorchSettings --> CogVideoXPipe
    CPUOffload --> CogVideoXPipe
    VAEOptim --> CogVideoXPipe
    CogVideoXPipe --> Scheduler
```

**Sources: [inference/cli_demo_quantization.py:42-99]()**

### Quantization Configuration

The quantization implementation supports multiple schemes with hardware-specific requirements:

| Scheme | Precision | Hardware Requirement | Implementation |
|--------|-----------|---------------------|----------------|
| INT8 | 8-bit integers | NVIDIA GPUs | `int8_weight_only()` |
| FP8 | 8-bit floating point | H100+ GPUs | `quantize_to_float8()` |

**Sources: [inference/cli_demo_quantization.py:5-9]()**

### Torch Optimization Settings

The quantization pipeline includes several PyTorch optimizations configured at [inference/cli_demo_quantization.py:33-39]():

```python
torch._dynamo.config.suppress_errors = True
torch.set_float32_matmul_precision("high")
torch._inductor.config.conv_1x1_as_mm = True
torch._inductor.config.coordinate_descent_tuning = True
torch._inductor.config.epilogue_fusion = False
```

**Sources: [inference/cli_demo_quantization.py:33-39]()**

### Quantization Workflow

```mermaid
graph LR
    subgraph "Component Loading"
        LoadT5["T5EncoderModel.from_pretrained()"]
        LoadTransformer["CogVideoXTransformer3DModel.from_pretrained()"]
        LoadVAE["AutoencoderKLCogVideoX.from_pretrained()"]
    end
    
    subgraph "Quantization"
        QuantT5["quantize_model(text_encoder)"]
        QuantTransformer["quantize_model(transformer)"] 
        QuantVAE["quantize_model(vae)"]
    end
    
    subgraph "Pipeline Construction"
        BuildPipe["CogVideoXPipeline.from_pretrained()"]
        ConfigScheduler["CogVideoXDPMScheduler.from_config()"]
        EnableOptim["enable_model_cpu_offload()<br/>vae.enable_slicing()"]
    end
    
    LoadT5 --> QuantT5
    LoadTransformer --> QuantTransformer
    LoadVAE --> QuantVAE
    
    QuantT5 --> BuildPipe
    QuantTransformer --> BuildPipe
    QuantVAE --> BuildPipe
    
    BuildPipe --> ConfigScheduler
    ConfigScheduler --> EnableOptim
```

**Sources: [inference/cli_demo_quantization.py:76-99]()**

## Advanced Configuration Parameters

Both DDIM inversion and quantization support extensive configuration through command-line arguments:

### DDIM Inversion Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--guidance_scale` | 6.0 | Classifier-free guidance strength |
| `--num_inference_steps` | 50 | Diffusion steps for inversion/reconstruction |
| `--skip_frames_start` | 0 | Frames to skip from video beginning |
| `--skip_frames_end` | 0 | Frames to skip from video end |
| `--frame_sample_step` | None | Temporal stride for frame sampling |
| `--max_num_frames` | 81 | Maximum frames to process |

**Sources: [inference/ddim_inversion.py:65-115]()**

### Quantization Parameters  

| Parameter | Choices | Purpose |
|-----------|---------|---------|
| `--quantization_scheme` | int8, fp8 | Quantization precision |
| `--dtype` | float16, bfloat16 | Base computation precision |
| `--num_frames` | 81 | Output video length |
| `--guidance_scale` | 6.0 | CFG strength for generation |

**Sources: [inference/cli_demo_quantization.py:113-146]()**

Both techniques integrate with the standard CogVideoX pipeline while providing specialized capabilities for video editing and memory optimization respectively.

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_ja.md](finetune/README_ja.md)
- [finetune/README_zh.md](finetune/README_zh.md)

</details>



This document provides an overview of the training and fine-tuning capabilities available in CogVideoX, covering the two primary training approaches (LoRA and SFT), hardware requirements, and system architecture. It serves as the entry point for understanding how to adapt CogVideoX models to custom datasets and use cases.

For detailed information about the training system architecture and trainer classes, see [Training System Architecture](#4.1). For dataset preparation and preprocessing details, see [Dataset Preparation](#4.2). For configuration schemas and distributed training setup, see [Training Configuration](#4.3). For framework-specific training implementations, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Training Approaches

CogVideoX supports two primary fine-tuning methodologies: **LoRA (Low-Rank Adaptation)** and **SFT (Supervised Fine-tuning)**. Each approach offers different trade-offs between computational requirements, training flexibility, and model adaptation capabilities.

### Training Methods Comparison

```mermaid
graph TD
    subgraph "LoRA Training"
        LORA_METHOD["LoRA (Low-Rank Adaptation)"]
        LORA_MEMORY["Memory Efficient<br/>Parameter Efficient"]
        LORA_SCRIPTS["train_ddp_t2v.sh<br/>train_ddp_i2v.sh"]
        LORA_HARDWARE["16GB-35GB VRAM"]
    end
    
    subgraph "SFT Training"
        SFT_METHOD["SFT (Supervised Fine-tuning)"]
        SFT_MEMORY["Full Model Update<br/>Higher Memory Requirements"]
        SFT_SCRIPTS["train_zero_t2v.sh<br/>train_zero_i2v.sh"]
        SFT_HARDWARE["17GB-56GB VRAM"]
    end
    
    subgraph "Training Infrastructure"
        DDP_STRATEGY["DDP (Distributed Data Parallel)"]
        DEEPSPEED_STRATEGY["DeepSpeed ZeRO<br/>Zero-2, Zero-3"]
        OFFLOAD_STRATEGY["Parameter/Optimizer Offload"]
    end
    
    subgraph "Model Support"
        T2V_MODELS["CogVideoX-2B/5B T2V<br/>CogVideoX1.5-5B T2V"]
        I2V_MODELS["CogVideoX-5B I2V<br/>CogVideoX1.5-5B I2V"]
    end
    
    LORA_METHOD --> LORA_MEMORY
    LORA_METHOD --> LORA_SCRIPTS
    LORA_METHOD --> LORA_HARDWARE
    
    SFT_METHOD --> SFT_MEMORY
    SFT_METHOD --> SFT_SCRIPTS
    SFT_METHOD --> SFT_HARDWARE
    
    LORA_SCRIPTS --> DDP_STRATEGY
    SFT_SCRIPTS --> DEEPSPEED_STRATEGY
    SFT_SCRIPTS --> OFFLOAD_STRATEGY
    
    LORA_METHOD --> T2V_MODELS
    LORA_METHOD --> I2V_MODELS
    SFT_METHOD --> T2V_MODELS
    SFT_METHOD --> I2V_MODELS
```

**LoRA Training** implements parameter-efficient fine-tuning by learning low-rank decomposition matrices that adapt the pre-trained model weights. This approach requires significantly less memory and computational resources while maintaining effective adaptation capabilities.

**SFT Training** performs full supervised fine-tuning by updating all model parameters. This approach provides maximum flexibility for model adaptation but requires substantially more computational resources and advanced memory management strategies.

Sources: [finetune/README.md:1-149](), [finetune/README_zh.md:1-131]()

## Hardware Requirements

The training system supports a range of hardware configurations depending on the model variant, training method, and distributed training strategy. The requirements scale from consumer GPUs to enterprise-grade accelerators.

| Model | Training Type | Distribution Strategy | Mixed Precision | Resolution (F×H×W) | Hardware Requirements |
|-------|---------------|----------------------|-----------------|-------------------|---------------------|
| `cogvideox-t2v-2b` | LoRA (rank128) | DDP | fp16 | 49×480×720 | 16GB VRAM (RTX 4080) |
| `cogvideox-{t2v,i2v}-5b` | LoRA (rank128) | DDP | bf16 | 49×480×720 | 24GB VRAM (RTX 4090) |
| `cogvideox1.5-{t2v,i2v}-5b` | LoRA (rank128) | DDP | bf16 | 81×768×1360 | 35GB VRAM (A100) |
| `cogvideox-t2v-2b` | SFT | 8-GPU zero-3 + offload | bf16 | 49×480×720 | 14GB VRAM (RTX 4080) |
| `cogvideox-{t2v,i2v}-5b` | SFT | 8-GPU zero-3 + offload | bf16 | 49×480×720 | 28GB VRAM (RTX 5090) |
| `cogvideox1.5-{t2v,i2v}-5b` | SFT | 8-GPU zero-3 + offload | bf16 | 81×768×1360 | 40GB VRAM (A100) |

### Hardware Scaling Architecture

```mermaid
graph TD
    subgraph "Consumer Hardware"
        RTX4080["RTX 4080<br/>16GB VRAM"]
        RTX4090["RTX 4090<br/>24GB VRAM"]
        RTX5090["RTX 5090<br/>28GB VRAM"]
    end
    
    subgraph "Enterprise Hardware"
        A100_35["A100<br/>35GB VRAM"]
        A100_42["A100<br/>42GB VRAM"]
        A100_56["A100<br/>56GB VRAM"]
    end
    
    subgraph "Training Capabilities"
        LORA_2B["LoRA CogVideoX-2B<br/>train_ddp_t2v.sh"]
        LORA_5B["LoRA CogVideoX-5B<br/>train_ddp_i2v.sh"]
        SFT_2B["SFT CogVideoX-2B<br/>train_zero_t2v.sh"]
        SFT_5B["SFT CogVideoX-5B<br/>train_zero_i2v.sh"]
    end
    
    RTX4080 --> LORA_2B
    RTX4080 --> SFT_2B
    RTX4090 --> LORA_2B
    RTX4090 --> LORA_5B
    RTX4090 --> SFT_2B
    RTX5090 --> SFT_5B
    A100_35 --> LORA_5B
    A100_42 --> SFT_5B
    A100_56 --> SFT_5B
```

The hardware requirements are optimized through various memory management strategies including DeepSpeed ZeRO stages, parameter offloading, and mixed precision training.

Sources: [finetune/README.md:12-31](), [finetune/README_zh.md:11-30]()

## Training Pipeline Architecture

The training system implements a modular architecture that supports both single-GPU and distributed training configurations. The pipeline integrates data loading, model training, and checkpoint management through specialized trainer classes and configuration systems.

### Core Training Pipeline

```mermaid
graph TD
    subgraph "Data Layer"
        DATASET_ROOT["data_root"]
        PROMPTS_TXT["prompts.txt"]
        VIDEOS_DIR["videos/"]
        VIDEOS_TXT["videos.txt"]
        IMAGES_DIR["images/"]
        IMAGES_TXT["images.txt"]
    end
    
    subgraph "Training Scripts"
        TRAIN_DDP_T2V["train_ddp_t2v.sh"]
        TRAIN_DDP_I2V["train_ddp_i2v.sh"]
        TRAIN_ZERO_T2V["train_zero_t2v.sh"]
        TRAIN_ZERO_I2V["train_zero_i2v.sh"]
    end
    
    subgraph "Configuration Layer"
        ACCELERATE_CONFIG["accelerate_config.yaml"]
        DEEPSPEED_CONFIG["deepspeed_config_file"]
        ZERO_CONFIGS["configs/zero2.json<br/>configs/zero3.json"]
    end
    
    subgraph "Training Outputs"
        OUTPUT_DIR["output_dir"]
        CHECKPOINTS["checkpoint-*/"]
        ZERO_TO_FP32["zero_to_fp32.py"]
        LORA_WEIGHTS["LoRA adapters"]
    end
    
    DATASET_ROOT --> PROMPTS_TXT
    DATASET_ROOT --> VIDEOS_DIR
    DATASET_ROOT --> VIDEOS_TXT
    DATASET_ROOT --> IMAGES_DIR
    DATASET_ROOT --> IMAGES_TXT
    
    PROMPTS_TXT --> TRAIN_DDP_T2V
    VIDEOS_TXT --> TRAIN_DDP_T2V
    PROMPTS_TXT --> TRAIN_DDP_I2V
    VIDEOS_TXT --> TRAIN_DDP_I2V
    IMAGES_TXT --> TRAIN_DDP_I2V
    
    TRAIN_ZERO_T2V --> ACCELERATE_CONFIG
    TRAIN_ZERO_I2V --> ACCELERATE_CONFIG
    ACCELERATE_CONFIG --> DEEPSPEED_CONFIG
    DEEPSPEED_CONFIG --> ZERO_CONFIGS
    
    TRAIN_DDP_T2V --> OUTPUT_DIR
    TRAIN_DDP_I2V --> OUTPUT_DIR
    TRAIN_ZERO_T2V --> OUTPUT_DIR
    TRAIN_ZERO_I2V --> OUTPUT_DIR
    
    OUTPUT_DIR --> CHECKPOINTS
    CHECKPOINTS --> ZERO_TO_FP32
    OUTPUT_DIR --> LORA_WEIGHTS
```

The training pipeline supports automatic video encoding and caching for efficiency. Video latents are pre-computed and cached in a `latent/` directory under the video directory to accelerate training iterations.

Sources: [finetune/README.md:44-134](), [finetune/README_zh.md:44-121]()

## Model Variants and Task Support

CogVideoX training supports multiple model variants across different task types. Each variant has specific capabilities, resolution requirements, and computational demands.

### Supported Model Configurations

```mermaid
graph TD
    subgraph "CogVideoX Models"
        CX2B["CogVideoX-2B"]
        CX5B["CogVideoX-5B"]
        CX15["CogVideoX1.5-5B"]
    end
    
    subgraph "Task Types"
        T2V_TASK["Text-to-Video (T2V)<br/>train_ddp_t2v.sh<br/>train_zero_t2v.sh"]
        I2V_TASK["Image-to-Video (I2V)<br/>train_ddp_i2v.sh<br/>train_zero_i2v.sh"]
    end
    
    subgraph "Resolution Requirements"
        RES_720["49×480×720<br/>(Frames×Height×Width)"]
        RES_1360["81×768×1360<br/>(Frames×Height×Width)"]
        FRAME_RULE["Frame count = 8N+1"]
    end
    
    subgraph "Training Parameters"
        TRAIN_RESOLUTION["train_resolution"]
        CAPTION_COLUMN["caption_column"]
        VIDEO_COLUMN["video_column"]
        IMAGE_COLUMN["image_column"]
    end
    
    CX2B --> T2V_TASK
    CX5B --> T2V_TASK
    CX5B --> I2V_TASK
    CX15 --> T2V_TASK
    CX15 --> I2V_TASK
    
    CX2B --> RES_720
    CX5B --> RES_720
    CX15 --> RES_1360
    
    RES_720 --> FRAME_RULE
    RES_1360 --> FRAME_RULE
    
    T2V_TASK --> TRAIN_RESOLUTION
    T2V_TASK --> CAPTION_COLUMN
    T2V_TASK --> VIDEO_COLUMN
    I2V_TASK --> TRAIN_RESOLUTION
    I2V_TASK --> CAPTION_COLUMN
    I2V_TASK --> VIDEO_COLUMN
    I2V_TASK --> IMAGE_COLUMN
```

**Resolution Requirements**: Frame counts must follow the `8N+1` pattern (e.g., 49, 81 frames). CogVideoX models use 480×720 resolution while CogVideoX1.5 models support 768×1360 resolution. Non-conforming samples are automatically resized, which may cause aspect ratio distortion.

**Task Configuration**: T2V training requires `caption_column` and `video_column` parameters, while I2V training additionally supports `image_column` for reference images. If `image_column` is not provided for I2V tasks, the first frame of each video is automatically extracted as the reference image.

Sources: [finetune/README.md:74-82](), [finetune/README_zh.md:69-76]()

## Training Framework Integration

The training system is built on the Diffusers framework and requires installation from the development branch. The integration provides seamless compatibility with HuggingFace ecosystem while maintaining high performance for video generation tasks.

### Framework Dependencies

The training implementation requires the latest Diffusers development branch due to ongoing integration work:

```bash
git clone https://github.com/huggingface/diffusers.git
cd diffusers
pip install -e .
```

**Migration Notice**: The project is transitioning to [CogKit](https://github.com/THUDM/CogKit), a specialized fine-tuning and inference framework for CogView4 and CogVideoX series. Future fine-tuning development will primarily occur in CogKit.

Sources: [finetune/README.md:33-42](), [finetune/README_zh.md:33-41](), [finetune/README.md:10]()

## Best Practices

Effective training requires careful attention to dataset composition, hyperparameter selection, and resource management. The following practices have been validated through extensive experimentation:

### Training Recommendations

- **Dataset Size**: Use 25 or more videos for optimal concept and style learning
- **LoRA Configuration**: Set `lora_alpha` equal to rank or `rank // 2` for stable training  
- **Rank Selection**: Use rank 64 or higher for better adaptation quality
- **Identifier Tokens**: Employ `id_token` parameter for Dreambooth-style training when learning specific concepts
- **Data Preprocessing**: Maintain aspect ratios through crop+resize operations before training to avoid distortion

### Memory Management

- **Validation Settings**: Disable validation for GPUs with less than 24GB VRAM during SFT training
- **ZeRO-3 Optimization**: Disable validation when using ZeRO-3 due to performance impacts
- **Cache Management**: Delete `latent/` directories after data modifications to ensure cache consistency

Sources: [finetune/README.md:136-149](), [finetune/README_zh.md:122-131]()

---

# Page: Training System Architecture

# Training System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/models/cogvideox_i2v/lora_trainer.py](finetune/models/cogvideox_i2v/lora_trainer.py)
- [finetune/models/cogvideox_t2v/lora_trainer.py](finetune/models/cogvideox_t2v/lora_trainer.py)
- [finetune/trainer.py](finetune/trainer.py)

</details>



This document describes the core training infrastructure and architectural patterns used in CogVideoX's fine-tuning system. It covers the base trainer framework, component management, distributed training support, and specialization for different model types (Text-to-Video and Image-to-Video).

For information about dataset preparation and data loading, see [Dataset Preparation](#4.2). For training configuration and execution scripts, see [Training Configuration](#4.3). For framework-specific implementations, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Core Training Infrastructure

The training system is built around a base `Trainer` class that provides common functionality for all training scenarios. This class implements the core training loop, distributed training coordination, and model management.

### Base Trainer Architecture

```mermaid
classDiagram
    class Trainer {
        +Args args
        +State state
        +Components components
        +Accelerator accelerator
        +Dataset dataset
        +DataLoader data_loader
        +optimizer
        +lr_scheduler
        +UNLOAD_LIST: List[str]
        
        +__init__(args: Args)
        +fit()
        +train()
        +validate(step: int)
        +prepare_models()
        +prepare_dataset()
        +prepare_trainable_parameters()
        +prepare_optimizer()
        +prepare_for_training()
        
        +load_components()* Components
        +initialize_pipeline()* DiffusionPipeline
        +compute_loss(batch)* torch.Tensor
        +encode_video(video)* torch.Tensor
        +encode_text(text)* torch.Tensor
        +collate_fn(examples)* Dict
        +validation_step()* List[Tuple]
    }
    
    class CogVideoXT2VLoraTrainer {
        +UNLOAD_LIST = ["text_encoder", "vae"]
        +load_components() Components
        +initialize_pipeline() CogVideoXPipeline
        +compute_loss(batch) torch.Tensor
        +encode_video(video) torch.Tensor
        +encode_text(text) torch.Tensor
        +validation_step() List[Tuple]
    }
    
    class CogVideoXI2VLoraTrainer {
        +UNLOAD_LIST = ["text_encoder"]
        +load_components() Components
        +initialize_pipeline() CogVideoXImageToVideoPipeline
        +compute_loss(batch) torch.Tensor
        +encode_video(video) torch.Tensor
        +encode_text(text) torch.Tensor
        +validation_step() List[Tuple]
    }
    
    class Components {
        +pipeline_cls
        +tokenizer
        +text_encoder
        +transformer
        +vae
        +scheduler
    }
    
    class Args {
        +model_path: Path
        +model_type: str
        +training_type: str
        +batch_size: int
        +learning_rate: float
        +train_steps: int
        +output_dir: Path
        +mixed_precision: str
    }
    
    class State {
        +weight_dtype: torch.dtype
        +train_frames: int
        +train_height: int
        +train_width: int
        +transformer_config
        +num_trainable_parameters: int
        +generator: torch.Generator
    }
    
    Trainer <|-- CogVideoXT2VLoraTrainer
    Trainer <|-- CogVideoXI2VLoraTrainer
    Trainer --> Components
    Trainer --> Args
    Trainer --> State
```

The base `Trainer` class uses the template method pattern, defining the overall training workflow while allowing subclasses to customize specific aspects through abstract methods.

**Sources:** [finetune/trainer.py:62-815](), [finetune/models/cogvideox_t2v/lora_trainer.py:22-229](), [finetune/models/cogvideox_i2v/lora_trainer.py:23-272]()

## Component Management System

The training system uses a centralized component management approach through the `Components` class, which encapsulates all model components required for training and inference.

### Component Loading and Device Management

```mermaid
graph TD
    subgraph "Component Loading"
        LC["load_components()"]
        TC["AutoTokenizer"]
        TE["T5EncoderModel"] 
        TR["CogVideoXTransformer3DModel"]
        VAE["AutoencoderKLCogVideoX"]
        SC["CogVideoXDPMScheduler"]
        PC["CogVideoXPipeline / CogVideoXImageToVideoPipeline"]
    end
    
    subgraph "Device Management"
        UL["UNLOAD_LIST"]
        MTD["__move_components_to_device()"]
        MTC["__move_components_to_cpu()"]
        FG["requires_grad_(False/True)"]
    end
    
    subgraph "Training Phases"
        PE["Precompute Encoding Phase"]
        TP["Training Phase"] 
        VP["Validation Phase"]
    end
    
    LC --> TC
    LC --> TE
    LC --> TR
    LC --> VAE
    LC --> SC
    LC --> PC
    
    UL --> MTD
    UL --> MTC
    
    PE --> |"VAE, TextEncoder to GPU"| MTD
    PE --> |"Unload after encoding"| MTC
    TP --> |"Transformer to GPU"| MTD
    TP --> |"Others per UNLOAD_LIST"| MTC
    VP --> |"All components to GPU"| MTD
    VP --> |"Cleanup after validation"| MTC
    
    FG --> |"Freeze non-trainable"| TE
    FG --> |"Freeze non-trainable"| VAE
    FG --> |"Train if SFT"| TR
```

The `UNLOAD_LIST` mechanism allows each trainer to specify which components should be moved to CPU during training to optimize memory usage. For example, `CogVideoXT2VLoraTrainer` unloads `["text_encoder", "vae"]` while `CogVideoXI2VLoraTrainer` only unloads `["text_encoder"]`.

**Sources:** [finetune/trainer.py:150-213](), [finetune/trainer.py:716-733](), [finetune/models/cogvideox_t2v/lora_trainer.py:23-48](), [finetune/models/cogvideox_i2v/lora_trainer.py:24-49]()

## Training Pipeline Flow

The training system follows a structured pipeline with distinct preparation and execution phases.

### Training Execution Flow

```mermaid
flowchart TD
    Start["fit()"] --> CS["check_setting()"]
    CS --> PM["prepare_models()"]
    PM --> PD["prepare_dataset()"]
    PD --> PTP["prepare_trainable_parameters()"]
    PTP --> PO["prepare_optimizer()"]
    PO --> PFT["prepare_for_training()"]
    PFT --> PFV{"do_validation?"}
    PFV -->|Yes| PPFV["prepare_for_validation()"]
    PFV -->|No| PT["prepare_trackers()"]
    PPFV --> PT
    PT --> Train["train()"]
    
    subgraph "Training Loop"
        Train --> TL["for epoch in range(train_epochs)"]
        TL --> SL["for step, batch in data_loader"]
        SL --> CL["compute_loss(batch)"]
        CL --> BP["accelerator.backward(loss)"]
        BP --> OS["optimizer.step()"]
        OS --> LRS["lr_scheduler.step()"]
        LRS --> ZG["optimizer.zero_grad()"]
        ZG --> VCheck{"validation_steps?"}
        VCheck -->|Yes| Val["validate(global_step)"]
        VCheck -->|No| SL
        Val --> SL
        SL --> CheckEnd{"global_step >= train_steps?"}
        CheckEnd -->|No| SL
        CheckEnd -->|Yes| SaveFinal["save_checkpoint(must_save=True)"]
    end
    
    SaveFinal --> End["accelerator.end_training()"]
```

**Sources:** [finetune/trainer.py:670-681](), [finetune/trainer.py:372-501]()

### Loss Computation Architecture

```mermaid
graph TD
    subgraph "T2V Loss Computation"
        T2V_Batch["Batch: encoded_videos, prompt_embedding"]
        T2V_Noise["Add noise to latent"]
        T2V_Timestep["Sample random timesteps"]
        T2V_Rotary["Prepare rotary embeddings"]
        T2V_Pred["transformer(latent_noisy, prompt, timestep, rotary)"]
        T2V_Loss["MSE loss with alpha weighting"]
    end
    
    subgraph "I2V Loss Computation"
        I2V_Batch["Batch: encoded_videos, prompt_embedding, images"]
        I2V_ImgNoise["Add noise to conditioning image"]
        I2V_ImgEnc["VAE encode noisy image"]
        I2V_Concat["Concatenate video + image latents"]
        I2V_VidNoise["Add noise to video latent"]
        I2V_Pred["transformer(concat_latent, prompt, timestep, ofs, rotary)"]
        I2V_Loss["MSE loss with alpha weighting"]
    end
    
    T2V_Batch --> T2V_Timestep
    T2V_Timestep --> T2V_Noise
    T2V_Noise --> T2V_Rotary
    T2V_Rotary --> T2V_Pred
    T2V_Pred --> T2V_Loss
    
    I2V_Batch --> I2V_ImgNoise
    I2V_ImgNoise --> I2V_ImgEnc
    I2V_ImgEnc --> I2V_Concat
    I2V_Concat --> I2V_VidNoise
    I2V_VidNoise --> I2V_Pred
    I2V_Pred --> I2V_Loss
```

The key difference between T2V and I2V loss computation is that I2V concatenates encoded conditioning images with video latents in the channel dimension and includes an `ofs` (offset) embedding for CogVideoX1.5 models.

**Sources:** [finetune/models/cogvideox_t2v/lora_trainer.py:102-176](), [finetune/models/cogvideox_i2v/lora_trainer.py:106-218]()

## Distributed Training Integration

The training system integrates with HuggingFace Accelerate for distributed training support, including DeepSpeed integration.

### Accelerate Integration Architecture

```mermaid
graph TB
    subgraph "Accelerate Configuration"
        ACC_INIT["Accelerator(__init__)"]
        DDP_KWARGS["DistributedDataParallelKwargs"]
        IPG_KWARGS["InitProcessGroupKwargs"] 
        PROJ_CONFIG["ProjectConfiguration"]
        MP["mixed_precision"]
        GA["gradient_accumulation_steps"]
    end
    
    subgraph "DeepSpeed Support"
        DS_PLUGIN["deepspeed_plugin"]
        DS_OPT["DeepSpeed Optimizer"]
        DS_LR["DeepSpeed LR Scheduler"]
        DS_ZERO["ZeRO Stage Detection"]
        DS_GRAD["get_global_grad_norm()"]
    end
    
    subgraph "Training Preparation"
        PREP["accelerator.prepare()"]
        MODELS["transformer"]
        OPTIMIZER["optimizer"]  
        DATALOADER["data_loader"]
        LR_SCHED["lr_scheduler"]
    end
    
    subgraph "Gradient Management"
        ACCUMULATE["accelerator.accumulate()"]
        BACKWARD["accelerator.backward()"]
        CLIP_GRAD["accelerator.clip_grad_norm_()"]
        SYNC_GRAD["accelerator.sync_gradients"]
    end
    
    ACC_INIT --> DDP_KWARGS
    ACC_INIT --> IPG_KWARGS
    ACC_INIT --> PROJ_CONFIG
    ACC_INIT --> MP
    ACC_INIT --> GA
    
    DS_PLUGIN --> DS_OPT
    DS_PLUGIN --> DS_LR
    DS_PLUGIN --> DS_ZERO
    DS_PLUGIN --> DS_GRAD
    
    PREP --> MODELS
    PREP --> OPTIMIZER
    PREP --> DATALOADER
    PREP --> LR_SCHED
    
    ACCUMULATE --> BACKWARD
    BACKWARD --> CLIP_GRAD
    CLIP_GRAD --> SYNC_GRAD
```

The system automatically detects DeepSpeed configuration and adjusts behavior accordingly, including different gradient handling and model state management for different ZeRO stages.

**Sources:** [finetune/trainer.py:89-117](), [finetune/trainer.py:280-330](), [finetune/trainer.py:332-347](), [finetune/trainer.py:441-454]()

## LoRA Training Support

The training system provides extensive support for LoRA (Low-Rank Adaptation) training through PEFT integration.

### LoRA Configuration and State Management

| Component | T2V LoRA | I2V LoRA | Purpose |
|-----------|----------|----------|---------|
| `target_modules` | Configurable | Configurable | Which transformer modules to adapt |
| `rank` | From args | From args | LoRA rank parameter |
| `lora_alpha` | From args | From args | LoRA scaling parameter |
| `UNLOAD_LIST` | `["text_encoder", "vae"]` | `["text_encoder"]` | Components to offload during training |

```mermaid
graph TD
    subgraph "LoRA Setup"
        LC["LoraConfig(rank, alpha, target_modules)"]
        AA["transformer.add_adapter(lora_config)"]
        PSH["__prepare_saving_loading_hooks()"]
    end
    
    subgraph "State Management"
        SMH["save_model_hook()"]
        LMH["load_model_hook()"]
        GPMS["get_peft_model_state_dict()"]
        SPMS["set_peft_model_state_dict()"]
    end
    
    subgraph "Weight Serialization"
        SLW["pipeline_cls.save_lora_weights()"]
        LSD["pipeline_cls.lora_state_dict()"]
        WPop["weights.pop()"]
    end
    
    LC --> AA
    AA --> PSH
    PSH --> SMH
    PSH --> LMH
    
    SMH --> GPMS
    SMH --> SLW
    SMH --> WPop
    
    LMH --> LSD
    LMH --> SPMS
```

The LoRA training system uses custom save and load hooks to ensure proper serialization of adapter weights, with special handling for DeepSpeed distributed training scenarios.

**Sources:** [finetune/trainer.py:245-253](), [finetune/trainer.py:734-797]()

## Validation System

The training system includes a comprehensive validation framework that supports both single-process and distributed validation scenarios.

### Validation Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Validation Trigger"
        VT["validation_steps check"]
        VS["validate(global_step)"]
    end
    
    subgraph "Pipeline Setup"
        IP["initialize_pipeline()"]
        DS_Check{"using_deepspeed?"}
        MCO["enable_model_cpu_offload()"]
        MTD["move_components_to_device()"]
    end
    
    subgraph "Sample Processing"
        VP["validation_prompts"]
        VI["validation_images"]
        VV["validation_videos"]
        PPI["preprocess_image_with_resize()"]
        PPV["preprocess_video_with_resize()"]
        VST["validation_step()"]
    end
    
    subgraph "Artifact Management"
        WI["wandb.Image()"]
        WV["wandb.Video()"]
        ETV["export_to_video()"]
        GO["gather_object()"]
        LOG["tracker.log()"]
    end
    
    VT --> VS
    VS --> IP
    IP --> DS_Check
    DS_Check -->|No| MCO
    DS_Check -->|Yes| MTD
    MCO --> VP
    MTD --> VP
    
    VP --> VI
    VI --> VV
    VV --> PPI
    PPI --> PPV
    PPV --> VST
    
    VST --> WI
    VST --> WV
    WI --> ETV
    WV --> ETV
    ETV --> GO
    GO --> LOG
```

The validation system handles memory management differently for DeepSpeed vs standard distributed training, and includes comprehensive artifact collection and logging through Weights & Biases integration.

**Sources:** [finetune/trainer.py:502-669](), [finetune/trainer.py:349-365]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/datasets/i2v_dataset.py](finetune/datasets/i2v_dataset.py)
- [finetune/datasets/t2v_dataset.py](finetune/datasets/t2v_dataset.py)

</details>



This document covers the dataset preparation system for training CogVideoX models, including data loading, preprocessing, caching mechanisms, and integration with the training pipeline. The system supports both Text-to-Video (T2V) and Image-to-Video (I2V) training workflows with flexible preprocessing strategies.

For information about the training system architecture that consumes these datasets, see [Training System Architecture](#4.1). For configuration of training parameters and distributed training setup, see [Training Configuration](#4.3).

## Dataset Structure and Organization

The CogVideoX training system expects datasets to be organized with separate files containing video paths, captions, and optionally image paths. The dataset classes load these components and provide preprocessing, caching, and batch preparation functionality.

### Required Dataset Components

| Component | Description | File Format | Required For |
|-----------|-------------|-------------|--------------|
| Video files | Source video content | MP4, AVI, MOV, etc. | T2V, I2V |
| Caption file | Text prompts/descriptions | Text file with one prompt per line | T2V, I2V |
| Video paths file | Paths to video files | Text file with one path per line | T2V, I2V |
| Image paths file | Paths to conditioning images | Text file with one path per line | I2V only |

**Dataset Flow and Class Hierarchy**

```mermaid
graph TD
    subgraph "Dataset Base Classes"
        BaseT2VDataset["BaseT2VDataset<br/>Abstract base for T2V"]
        BaseI2VDataset["BaseI2VDataset<br/>Abstract base for I2V"]
    end
    
    subgraph "Concrete T2V Implementations"
        T2VResize["T2VDatasetWithResize<br/>Fixed resolution preprocessing"]
        T2VBuckets["T2VDatasetWithBuckets<br/>Dynamic resolution buckets"]
    end
    
    subgraph "Concrete I2V Implementations"
        I2VResize["I2VDatasetWithResize<br/>Fixed resolution preprocessing"]
        I2VBuckets["I2VDatasetWithBuckets<br/>Dynamic resolution buckets"]
    end
    
    subgraph "Data Sources"
        VideoFiles["Video Files<br/>.mp4, .avi, etc."]
        CaptionFile["Caption File<br/>prompts.txt"]
        VideoPathsFile["Video Paths File<br/>video_paths.txt"]
        ImagePathsFile["Image Paths File<br/>image_paths.txt"]
    end
    
    subgraph "Preprocessing Utilities"
        LoadPrompts["load_prompts()"]
        LoadVideos["load_videos()"]
        LoadImages["load_images()"]
        LoadImagesFromVideos["load_images_from_videos()"]
        PreprocessVideoResize["preprocess_video_with_resize()"]
        PreprocessVideoBuckets["preprocess_video_with_buckets()"]
        PreprocessImageResize["preprocess_image_with_resize()"]
    end
    
    BaseT2VDataset --> T2VResize
    BaseT2VDataset --> T2VBuckets
    BaseI2VDataset --> I2VResize
    BaseI2VDataset --> I2VBuckets
    
    CaptionFile --> LoadPrompts
    VideoPathsFile --> LoadVideos
    ImagePathsFile --> LoadImages
    VideoFiles --> LoadImagesFromVideos
    
    LoadPrompts --> BaseT2VDataset
    LoadVideos --> BaseT2VDataset
    LoadPrompts --> BaseI2VDataset
    LoadVideos --> BaseI2VDataset
    LoadImages --> BaseI2VDataset
    LoadImagesFromVideos --> BaseI2VDataset
    
    PreprocessVideoResize --> T2VResize
    PreprocessVideoBuckets --> T2VBuckets
    PreprocessVideoResize --> I2VResize
    PreprocessVideoBuckets --> I2VBuckets
    PreprocessImageResize --> I2VResize
    PreprocessImageResize --> I2VBuckets
```

Sources: [finetune/datasets/t2v_dataset.py:34-192](), [finetune/datasets/i2v_dataset.py:37-235](), [finetune/datasets/utils.py:14-23]()

## Dataset Loading Pipeline

The dataset loading process involves multiple stages of data validation, preprocessing, and caching. Both T2V and I2V datasets follow similar patterns with task-specific extensions.

### Data Loading and Validation

The base dataset classes perform comprehensive validation during initialization:

```mermaid
graph TD
    DataRoot["data_root: Path<br/>Dataset root directory"]
    
    subgraph "File Loading"
        LoadCaptions["load_prompts(data_root / caption_column)<br/>Load text prompts"]
        LoadVideoMeta["load_videos(data_root / video_column)<br/>Load video file paths"]
        LoadImageMeta["load_images(data_root / image_column)<br/>Load image file paths"]
        LoadImageFromVideo["load_images_from_videos(videos)<br/>Extract first frames"]
    end
    
    subgraph "Validation Checks"
        CheckVideoFiles["Verify video files exist<br/>Path.is_file() validation"]
        CheckImageFiles["Verify image files exist<br/>Path.is_file() validation"]
        CheckLengths["Validate matching lengths<br/>prompts == videos == images"]
    end
    
    subgraph "Trainer Integration"
        EncodeVideo["trainer.encode_video<br/>VAE encoding function"]
        EncodeText["trainer.encode_text<br/>Text encoder function"]
        TrainerArgs["trainer.args<br/>Training configuration"]
    end
    
    DataRoot --> LoadCaptions
    DataRoot --> LoadVideoMeta
    DataRoot --> LoadImageMeta
    DataRoot --> LoadImageFromVideo
    
    LoadVideoMeta --> CheckVideoFiles
    LoadImageMeta --> CheckImageFiles
    LoadCaptions --> CheckLengths
    LoadVideoMeta --> CheckLengths
    LoadImageMeta --> CheckLengths
    
    CheckVideoFiles --> EncodeVideo
    CheckImageFiles --> EncodeText
    CheckLengths --> TrainerArgs
```

Sources: [finetune/datasets/t2v_dataset.py:48-79](), [finetune/datasets/i2v_dataset.py:52-95]()

## Caching System

The dataset implementation includes a sophisticated caching system to avoid recomputing expensive operations like video encoding and text embedding during training.

### Cache Directory Structure

The caching system organizes encoded data by model and resolution:

```
data_root/
├── cache/
│   ├── video_latent/
│   │   └── {model_name}/
│   │       └── {resolution_string}/
│   │           ├── video1.safetensors
│   │           └── video2.safetensors
│   └── prompt_embeddings/
│       ├── {prompt_hash1}.safetensors
│       └── {prompt_hash2}.safetensors
```

### Caching Implementation

```mermaid
graph TD
    subgraph "Cache Path Generation"
        TrainResolution["trainer.args.train_resolution<br/>e.g., [720, 480]"]
        ModelName["trainer.args.model_name<br/>e.g., 'cogvideox-2b'"]
        ResolutionStr["train_resolution_str<br/>'720x480'"]
        
        TrainResolution --> ResolutionStr
    end
    
    subgraph "Video Latent Caching"
        VideoLatentDir["cache/video_latent/{model_name}/{resolution}/"]
        VideoPath["video.stem + '.safetensors'"]
        CheckVideoCache["encoded_video_path.exists()"]
        LoadVideoCache["load_file(encoded_video_path)"]
        SaveVideoCache["save_file({'encoded_video': tensor})"]
        
        VideoLatentDir --> VideoPath
        VideoPath --> CheckVideoCache
        CheckVideoCache --> LoadVideoCache
        CheckVideoCache --> SaveVideoCache
    end
    
    subgraph "Prompt Embedding Caching"
        PromptEmbedDir["cache/prompt_embeddings/"]
        PromptHash["hashlib.sha256(prompt.encode()).hexdigest()"]
        PromptPath["prompt_hash + '.safetensors'"]
        CheckPromptCache["prompt_embedding_path.exists()"]
        LoadPromptCache["load_file(prompt_embedding_path)"]
        SavePromptCache["save_file({'prompt_embedding': tensor})"]
        
        PromptEmbedDir --> PromptHash
        PromptHash --> PromptPath
        PromptPath --> CheckPromptCache
        CheckPromptCache --> LoadPromptCache
        CheckPromptCache --> SavePromptCache
    end
    
    ModelName --> VideoLatentDir
    ResolutionStr --> VideoLatentDir
```

Sources: [finetune/datasets/t2v_dataset.py:98-147](), [finetune/datasets/i2v_dataset.py:115-170]()

## Preprocessing Strategies

The system supports two main preprocessing approaches: fixed resolution resizing and dynamic resolution bucketing. Each approach is implemented through separate dataset classes.

### Resize-based Preprocessing

Fixed resolution preprocessing resizes all content to specified dimensions:

| Dataset Class | Input Processing | Parameters |
|---------------|------------------|------------|
| `T2VDatasetWithResize` | Videos → `max_num_frames × height × width` | `max_num_frames`, `height`, `width` |
| `I2VDatasetWithResize` | Videos → `max_num_frames × height × width`<br/>Images → `height × width` | `max_num_frames`, `height`, `width` |

### Bucket-based Preprocessing

Dynamic bucketing selects optimal resolutions from predefined buckets:

| Dataset Class | Input Processing | Parameters |
|---------------|------------------|------------|
| `T2VDatasetWithBuckets` | Videos → closest bucket dimensions | `video_resolution_buckets`, VAE compression ratios |
| `I2VDatasetWithBuckets` | Videos → closest bucket dimensions<br/>Images → match video dimensions | `video_resolution_buckets`, VAE compression ratios |

**Preprocessing Pipeline Comparison**

```mermaid
graph TD
    subgraph "Resize Strategy"
        VideoInput1["Raw Video Input"]
        ResizeParams["Fixed Parameters:<br/>max_num_frames, height, width"]
        ResizeFunc["preprocess_video_with_resize()"]
        FixedOutput["Fixed Resolution Output<br/>[F, C, H, W]"]
        
        VideoInput1 --> ResizeFunc
        ResizeParams --> ResizeFunc
        ResizeFunc --> FixedOutput
    end
    
    subgraph "Bucket Strategy"
        VideoInput2["Raw Video Input"]
        BucketParams["Resolution Buckets:<br/>[(F1,H1,W1), (F2,H2,W2), ...]"]
        VAECompression["VAE Compression Ratios:<br/>temporal, height, width"]
        BucketFunc["preprocess_video_with_buckets()"]
        DynamicOutput["Dynamic Resolution Output<br/>[F', C, H', W']"]
        
        VideoInput2 --> BucketFunc
        BucketParams --> BucketFunc
        VAECompression --> BucketFunc
        BucketFunc --> DynamicOutput
    end
    
    subgraph "Shared Transformations"
        NormTransform["Normalize: x/255.0 * 2.0 - 1.0<br/>Convert [0,255] → [-1,1]"]
        TensorStack["torch.stack() per frame"]
        
        FixedOutput --> NormTransform
        DynamicOutput --> NormTransform
        NormTransform --> TensorStack
    end
```

Sources: [finetune/datasets/t2v_dataset.py:194-264](), [finetune/datasets/i2v_dataset.py:237-325]()

## Data Validation and Error Handling

The dataset classes implement comprehensive validation to ensure data consistency and provide clear error messages for common issues.

### Validation Checks

| Check Type | Implementation | Error Condition |
|------------|----------------|-----------------|
| File existence | `Path.is_file()` for all video/image paths | Missing video or image files |
| Length consistency | Compare lengths of prompts, videos, images | Mismatched dataset component counts |
| Path resolution | Validate all paths resolve correctly | Invalid or broken path references |

### Error Messages

The system provides detailed error messages with specific information about validation failures:

```python
# Example validation from BaseI2VDataset.__init__
if not (len(self.videos) == len(self.prompts) == len(self.images)):
    raise ValueError(
        f"Expected length of prompts, videos and images to be the same "
        f"but found {len(self.prompts)=}, {len(self.videos)=} and {len(self.images)=}"
    )
```

Sources: [finetune/datasets/i2v_dataset.py:78-94](), [finetune/datasets/t2v_dataset.py:68-78]()

## Integration with Training System

The dataset classes are designed to integrate seamlessly with the CogVideoX training infrastructure through the `Trainer` class interface.

### Trainer Dependencies

| Dependency | Usage | Source |
|------------|-------|--------|
| `trainer.encode_video` | VAE encoding of video frames | Video preprocessing pipeline |
| `trainer.encode_text` | Text encoder for prompt embeddings | Prompt embedding generation |
| `trainer.args` | Training configuration parameters | Cache paths, resolution settings |
| `trainer.accelerator` | Distributed training context | Multi-process logging |

### BucketSampler Integration

The dataset classes support special handling for bucket-based sampling where the sampler can cache preprocessed data to avoid duplicate loading:

```mermaid
graph TD
    subgraph "Standard Indexing"
        IndexInt["index: int"]
        GetItemStandard["__getitem__(index)<br/>Load and preprocess data"]
        ReturnDict["Return: Dict[str, Any]"]
        
        IndexInt --> GetItemStandard
        GetItemStandard --> ReturnDict
    end
    
    subgraph "Bucket Sampler Optimization"
        IndexList["index: List[Any]<br/>Cached data from sampler"]
        GetItemOptimized["__getitem__(index)<br/>Return cached data directly"]
        ReturnCached["Return: cached data"]
        
        IndexList --> GetItemOptimized
        GetItemOptimized --> ReturnCached
    end
    
    subgraph "Data Processing Pipeline"
        VideoEncode["self.encode_video(frames)"]
        TextEncode["self.encode_text(prompt)"]
        CacheSave["save_file() to cache"]
        
        GetItemStandard --> VideoEncode
        GetItemStandard --> TextEncode
        VideoEncode --> CacheSave
        TextEncode --> CacheSave
    end
```

Sources: [finetune/datasets/t2v_dataset.py:83-95](), [finetune/datasets/i2v_dataset.py:99-111]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/accelerate_config.yaml](finetune/accelerate_config.yaml)
- [finetune/datasets/utils.py](finetune/datasets/utils.py)
- [finetune/schemas/__init__.py](finetune/schemas/__init__.py)
- [finetune/schemas/args.py](finetune/schemas/args.py)
- [finetune/schemas/components.py](finetune/schemas/components.py)
- [finetune/schemas/state.py](finetune/schemas/state.py)
- [finetune/train_ddp_i2v.sh](finetune/train_ddp_i2v.sh)
- [finetune/train_ddp_t2v.sh](finetune/train_ddp_t2v.sh)
- [finetune/train_zero_i2v.sh](finetune/train_zero_i2v.sh)
- [finetune/train_zero_t2v.sh](finetune/train_zero_t2v.sh)

</details>



This document covers the configuration system for training CogVideoX models, including configuration schemas, training script organization, and distributed training setup. It focuses on the structured approach to managing training parameters, validation rules, and execution environments.

For information about training system architecture and trainer classes, see [Training System Architecture](#4.1). For dataset preparation and data loading configuration, see [Dataset Preparation](#4.2).

## Configuration Schema

The training configuration system is built around the `Args` class defined in [finetune/schemas/args.py](), which uses Pydantic for parameter validation and type checking.

### Core Configuration Structure

```mermaid
graph TB
    subgraph "Args Configuration Schema"
        Args["Args (Pydantic BaseModel)"]
        
        subgraph "Model Parameters"
            ModelPath["model_path: Path"]
            ModelName["model_name: str"]
            ModelType["model_type: Literal['i2v', 't2v']"]
            TrainingType["training_type: Literal['lora', 'sft']"]
        end
        
        subgraph "Data Parameters"
            DataRoot["data_root: Path"]
            CaptionColumn["caption_column: Path"]
            VideoColumn["video_column: Path"]
            ImageColumn["image_column: Path | None"]
            TrainResolution["train_resolution: Tuple[int, int, int]"]
        end
        
        subgraph "Training Hyperparameters"
            LearningRate["learning_rate: float"]
            BatchSize["batch_size: int"]
            GradAccum["gradient_accumulation_steps: int"]
            MixedPrecision["mixed_precision: Literal['no', 'fp16', 'bf16']"]
            Optimizer["optimizer: str"]
        end
        
        subgraph "LoRA Parameters"
            Rank["rank: int"]
            LoRAAlpha["lora_alpha: int"]
            TargetModules["target_modules: List[str]"]
        end
        
        subgraph "Validation Parameters"
            DoValidation["do_validation: bool"]
            ValidationSteps["validation_steps: int | None"]
            ValidationDir["validation_dir: Path | None"]
            ValidationPrompts["validation_prompts: str | None"]
        end
    end
    
    Args --> ModelPath
    Args --> DataRoot
    Args --> LearningRate
    Args --> Rank
    Args --> DoValidation
```

**Sources:** [finetune/schemas/args.py:10-131]()

### Parameter Validation Rules

The `Args` class implements comprehensive validation through Pydantic field validators:

| Validation Rule | Implementation | Purpose |
|----------------|----------------|---------|
| **Image Column Validation** | `validate_image_column()` | Warns when `image_column` is missing for I2V models |
| **Training Resolution** | `validate_train_resolution()` | Ensures frames-1 is multiple of 8, validates model-specific resolutions |
| **Mixed Precision** | `validate_mixed_precision()` | Warns about fp16 usage with non-2B models |
| **Validation Dependencies** | `validate_validation_required_fields()` | Ensures required validation fields are set when validation is enabled |
| **Validation Steps** | `validate_validation_steps()` | Ensures validation steps are multiples of checkpointing steps |

**Sources:** [finetune/schemas/args.py:97-177]()

### Command Line Argument Parsing

The configuration system provides a `parse_args()` class method that handles command line argument parsing:

```mermaid
graph LR
    subgraph "Argument Parsing Pipeline"
        CLI["Command Line Arguments"]
        Parser["argparse.ArgumentParser"]
        Conversion["Type Conversion"]
        ArgsInstance["Args Instance"]
        
        CLI --> Parser
        Parser --> Conversion
        Conversion --> ArgsInstance
    end
    
    subgraph "Special Conversions"
        ResolutionString["train_resolution: 'frames x height x width'"]
        ResolutionTuple["train_resolution: (int, int, int)"]
        
        ResolutionString --> ResolutionTuple
    end
```

**Sources:** [finetune/schemas/args.py:178-254]()

## Training Script Organization

Training scripts are organized as structured shell scripts that group related arguments and use HuggingFace Accelerate for distributed training.

### Script Structure Pattern

```mermaid
graph TD
    subgraph "Training Script Structure"
        EnvSetup["Environment Setup<br/>TOKENIZERS_PARALLELISM=false"]
        
        subgraph "Argument Groups"
            ModelArgs["MODEL_ARGS<br/>model_path, model_name, model_type"]
            OutputArgs["OUTPUT_ARGS<br/>output_dir, report_to"]
            DataArgs["DATA_ARGS<br/>data_root, caption_column, video_column"]
            TrainArgs["TRAIN_ARGS<br/>train_epochs, batch_size, mixed_precision"]
            SystemArgs["SYSTEM_ARGS<br/>num_workers, pin_memory, nccl_timeout"]
            CheckpointArgs["CHECKPOINT_ARGS<br/>checkpointing_steps, checkpointing_limit"]
            ValidationArgs["VALIDATION_ARGS<br/>do_validation, validation_steps"]
        end
        
        Launch["accelerate launch<br/>train.py with all args"]
        
        EnvSetup --> ModelArgs
        ModelArgs --> OutputArgs
        OutputArgs --> DataArgs
        DataArgs --> TrainArgs
        TrainArgs --> SystemArgs
        SystemArgs --> CheckpointArgs
        CheckpointArgs --> ValidationArgs
        ValidationArgs --> Launch
    end
```

**Sources:** [finetune/train_zero_t2v.sh:1-72](), [finetune/train_zero_i2v.sh:1-74]()

### DeepSpeed vs DDP Script Variants

The training system provides two execution modes:

| Script Type | Configuration | Use Case | Memory Requirements |
|-------------|---------------|----------|-------------------|
| **DeepSpeed (Zero)** | `train_zero_*.sh` | Full model training (SFT) | High memory, multi-GPU |
| **DDP** | `train_ddp_*.sh` | LoRA training | Lower memory, flexible GPU count |

**DeepSpeed Configuration Example:**
```bash
accelerate launch --config_file accelerate_config.yaml train.py
```

**DDP Configuration Example:**
```bash
accelerate launch train.py
```

**Sources:** [finetune/train_zero_t2v.sh:64](), [finetune/train_ddp_t2v.sh:63]()

## Distributed Training Configuration

### Accelerate Configuration

The distributed training setup uses HuggingFace Accelerate with DeepSpeed integration:

```mermaid
graph TB
    subgraph "Accelerate Configuration Structure"
        AccelerateConfig["accelerate_config.yaml"]
        
        subgraph "Compute Environment"
            ComputeEnv["compute_environment: LOCAL_MACHINE"]
            GPUIDs["gpu_ids: '0,1,2,3,4,5,6,7'"]
            NumProcesses["num_processes: 8"]
        end
        
        subgraph "DeepSpeed Integration"
            DistributedType["distributed_type: DEEPSPEED"]
            DeepSpeedConfig["deepspeed_config_file: configs/zero2.yaml"]
            Zero3Init["zero3_init_flag: false"]
        end
        
        subgraph "Training Configuration"
            DowncastBF16["downcast_bf16: 'no'"]
            MainFunction["main_training_function: main"]
            NumMachines["num_machines: 1"]
        end
        
        AccelerateConfig --> ComputeEnv
        AccelerateConfig --> DistributedType
        AccelerateConfig --> DowncastBF16
    end
```

**Sources:** [finetune/accelerate_config.yaml:1-22]()

### Model-Specific Configuration Requirements

Different CogVideoX model variants have specific configuration requirements:

| Model | Resolution Constraints | Precision Support | Frame Requirements |
|-------|----------------------|------------------|-------------------|
| **CogVideoX-2B** | 480x720 | fp16, bf16 | frames-1 multiple of 8 |
| **CogVideoX-5B** | 480x720 | bf16 only | frames-1 multiple of 8 |
| **CogVideoX1.5-5B** | 768x1360 | bf16 only | frames-1 multiple of 8 |

**Sources:** [finetune/schemas/args.py:153-158](), [finetune/schemas/args.py:170-176]()

## State Management and Components

### Training State Schema

The training system maintains state through the `State` class:

```mermaid
graph TB
    subgraph "State Management Schema"
        State["State (Pydantic BaseModel)"]
        
        subgraph "Training Dimensions"
            TrainFrames["train_frames: int"]
            TrainHeight["train_height: int"]
            TrainWidth["train_width: int"]
        end
        
        subgraph "Training State"
            WeightDtype["weight_dtype: torch.dtype"]
            NumTrainableParams["num_trainable_parameters: int"]
            TotalBatchSize["total_batch_size_count: int"]
            Generator["generator: torch.Generator | None"]
        end
        
        subgraph "Validation State"
            ValidationPrompts["validation_prompts: List[str]"]
            ValidationImages["validation_images: List[Path | None]"]
            ValidationVideos["validation_videos: List[Path | None]"]
        end
        
        subgraph "System State"
            UsingDeepSpeed["using_deepspeed: bool"]
            TransformerConfig["transformer_config: Dict[str, Any]"]
        end
        
        State --> TrainFrames
        State --> WeightDtype
        State --> ValidationPrompts
        State --> UsingDeepSpeed
    end
```

**Sources:** [finetune/schemas/state.py:8-30]()

### Component Architecture

The `Components` class manages model components during training:

```mermaid
graph LR
    subgraph "Components Schema"
        Components["Components (Pydantic BaseModel)"]
        
        subgraph "Text Processing"
            Tokenizer["tokenizer: Any"]
            Tokenizer2["tokenizer_2: Any"]
            Tokenizer3["tokenizer_3: Any"]
            TextEncoder["text_encoder: Any"]
            TextEncoder2["text_encoder_2: Any"]
            TextEncoder3["text_encoder_3: Any"]
        end
        
        subgraph "Model Components"
            VAE["vae: Any"]
            Transformer["transformer: Any"]
            UNet["unet: Any"]
            Scheduler["scheduler: Any"]
        end
        
        subgraph "Pipeline"
            PipelineCls["pipeline_cls: Any"]
        end
        
        Components --> Tokenizer
        Components --> VAE
        Components --> PipelineCls
    end
```

**Sources:** [finetune/schemas/components.py:6-29]()

This configuration system provides a comprehensive framework for managing CogVideoX training parameters, ensuring proper validation, and supporting both LoRA and full model fine-tuning across different distributed training setups.

---

# Page: Framework Comparison

# Framework Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [tools/convert_weight_sat2hf.py](tools/convert_weight_sat2hf.py)

</details>



This document provides a comparative overview of the two primary frameworks used to implement CogVideoX models: HuggingFace Diffusers and SwissArmyTransformer (SAT). It covers their architectural differences, use cases, and trade-offs to help users choose the appropriate framework for their needs.

For detailed implementation guides, see [Diffusers Framework](#5.1), [SAT Framework](#5.2), and [SAT Inference and Configuration](#5.3). For cross-framework compatibility, see [Model Conversion and Interoperability](#6).

## Framework Overview

CogVideoX is implemented in two distinct frameworks that serve different purposes and user communities. The Diffusers implementation focuses on production deployment and memory efficiency, while the SAT implementation targets research flexibility and rapid development.

### Framework Architecture Comparison

```mermaid
graph TB
    subgraph "Diffusers Framework"
        DP["CogVideoXPipeline"]
        DI2V["CogVideoXImageToVideoPipeline"]
        DT["CogVideoXTransformer3DModel"]
        DVAE["AutoencoderKLCogVideoX"]
        DS["CogVideoXDDIMScheduler"]
        
        DT --> DP
        DVAE --> DP
        DS --> DP
        DT --> DI2V
        DVAE --> DI2V
        DS --> DI2V
    end
    
    subgraph "SAT Framework"
        SC["YAML Configurations"]
        ST["SAT Transformer Model"]
        SVAE["SAT VAE Model"]
        SS["SAT Scheduler"]
        
        SC --> ST
        SC --> SVAE
        SC --> SS
    end
    
    subgraph "Conversion Layer"
        CONV["convert_weight_sat2hf.py"]
        LORA_EXPORT["export_sat_lora_weight.py"]
    end
    
    ST --> CONV
    SVAE --> CONV
    CONV --> DT
    CONV --> DVAE
    
    ST --> LORA_EXPORT
    LORA_EXPORT --> DP
```

**Framework Architecture: Core Components and Conversion Pipeline**

Sources: [README.md:182-272](), [tools/convert_weight_sat2hf.py:1-404]()

### Memory Optimization Comparison

```mermaid
graph LR
    subgraph "Diffusers Memory Optimizations"
        SEQ["enable_sequential_cpu_offload()"]
        SLICE["vae.enable_slicing()"]
        TILE["vae.enable_tiling()"]
        QUANT["Quantization Support"]
        
        SEQ --> MEM_SAVE1["CPU Offloading"]
        SLICE --> MEM_SAVE2["VAE Slicing"]
        TILE --> MEM_SAVE3["VAE Tiling"]
        QUANT --> MEM_SAVE4["INT8/FP8 Precision"]
    end
    
    subgraph "SAT Memory Profile"
        SAT_MEM["Full Model in Memory"]
        SAT_YAML["YAML Configuration"]
        
        SAT_YAML --> SAT_MEM
    end
    
    subgraph "Memory Usage Results"
        DIFF_2B["Diffusers: 4GB minimum (CogVideoX-2B)"]
        DIFF_5B["Diffusers: 5GB minimum (CogVideoX-5B)"]
        SAT_2B["SAT: 18GB (CogVideoX-2B)"]
        SAT_5B["SAT: 26GB (CogVideoX-5B)"]
    end
    
    MEM_SAVE1 --> DIFF_2B
    MEM_SAVE2 --> DIFF_2B
    MEM_SAVE3 --> DIFF_5B
    MEM_SAVE4 --> DIFF_5B
    
    SAT_MEM --> SAT_2B
    SAT_MEM --> SAT_5B
```

**Memory Optimization Strategies and Resource Requirements**

Sources: [README.md:216-225](), [README.md:282-287]()

## Use Case Matrix

| Aspect | Diffusers Framework | SAT Framework |
|--------|-------------------|---------------|
| **Primary Use Case** | Production deployment, community integration | Research development, model architecture exploration |
| **Memory Efficiency** | Highly optimized (4-10GB) | Standard profile (18-76GB) |
| **Quantization** | Full support (INT8, FP8) | Not supported |
| **Configuration** | Pipeline parameters | YAML-based configuration |
| **Model Variants** | All CogVideoX models | All CogVideoX models |
| **Fine-tuning** | LoRA-based training | Full model and LoRA training |
| **Community Support** | Extensive HuggingFace ecosystem | Research-focused community |

Sources: [README.md:94-118](), [README.md:275-301]()

## Framework Feature Comparison

### Diffusers Framework Characteristics

The Diffusers implementation emphasizes production readiness and resource efficiency:

- **Pipeline Architecture**: Uses `CogVideoXPipeline` and `CogVideoXImageToVideoPipeline` classes for standardized inference workflows
- **Memory Management**: Implements aggressive optimizations including sequential CPU offloading, VAE slicing, and tiling
- **Quantization Support**: Compatible with TorchAO and Optimum-quanto for INT8/FP8 inference
- **Multi-GPU Support**: Built-in support with memory optimization considerations
- **Community Integration**: Full compatibility with HuggingFace ecosystem and external tools

Sources: [README.md:102-118](), [README.md:318-340]()

### SAT Framework Characteristics

The SAT implementation focuses on research flexibility and rapid iteration:

- **Configuration-Driven**: Uses YAML files for model and training configuration
- **Model Architecture Access**: Direct access to transformer and VAE components for modification
- **Research Tooling**: Optimized for rapid prototyping and model structure improvements
- **Training Infrastructure**: Comprehensive fine-tuning capabilities with both LoRA and full model training
- **Development Workflow**: Designed for researchers and developers working on model improvements

Sources: [README.md:94-101](), [README.md:388-391]()

## Performance Trade-offs

### Inference Performance

```mermaid
graph TB
    subgraph "Diffusers Performance Profile"
        D_SPEED["Optimized Inference Speed"]
        D_MEM["Low Memory Usage"]
        D_SCALE["Multi-GPU Scaling"]
        
        D_SPEED --> D_RESULT["Production Ready"]
        D_MEM --> D_RESULT
        D_SCALE --> D_RESULT
    end
    
    subgraph "SAT Performance Profile"
        S_SPEED["Standard Speed"]
        S_MEM["High Memory Usage"]
        S_FLEX["Maximum Flexibility"]
        
        S_SPEED --> S_RESULT["Research Optimized"]
        S_MEM --> S_RESULT
        S_FLEX --> S_RESULT
    end
    
    subgraph "Performance Metrics"
        SPEED_COMPARISON["Speed: ~10% difference"]
        MEMORY_COMPARISON["Memory: 3-5x difference"]
        HARDWARE_COMPARISON["Hardware: Different requirements"]
    end
    
    D_RESULT --> SPEED_COMPARISON
    S_RESULT --> SPEED_COMPARISON
    D_RESULT --> MEMORY_COMPARISON
    S_RESULT --> MEMORY_COMPARISON
```

**Performance Trade-offs Between Framework Implementations**

Sources: [README.md:298-299](), [README.md:216-231]()

### Hardware Requirements

The framework choice significantly impacts hardware requirements:

- **Diffusers**: Can run CogVideoX-2B on older GPUs like GTX 1080TI, CogVideoX-5B on RTX 3060
- **SAT**: Requires high-end GPUs (A100/H100) for larger models due to memory overhead
- **Multi-GPU**: Diffusers supports distributed inference with memory optimizations disabled
- **Quantization**: Only available in Diffusers, enabling deployment on resource-constrained hardware

Sources: [README.md:50-51](), [README.md:288-289]()

## Framework Selection Guidelines

### Choose Diffusers When:
- Deploying in production environments
- Working with limited GPU memory
- Requiring quantization support
- Integrating with HuggingFace ecosystem
- Building applications for end users

### Choose SAT When:
- Conducting research on model architectures
- Developing new training methodologies
- Requiring deep model customization
- Working with extensive compute resources
- Prototyping model improvements

Sources: [README.md:99-100](), [README.md:345-346]()

---

# Page: Diffusers Framework

# Diffusers Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_LICENSE](MODEL_LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [inference/cli_demo.py](inference/cli_demo.py)
- [inference/cli_vae_demo.py](inference/cli_vae_demo.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the HuggingFace Diffusers implementation of CogVideoX models, including pipeline architecture, memory optimization strategies, and community integration features. The Diffusers framework provides production-ready, memory-efficient video generation with extensive optimization support.

For information about the research-oriented SAT framework implementation, see [SAT Framework](#5.2). For model conversion between frameworks, see [Model Conversion and Interoperability](#6).

## Core Pipeline Architecture

The Diffusers framework implements CogVideoX through three specialized pipeline classes that handle different video generation tasks. Each pipeline provides a standardized interface while optimizing for specific input/output requirements.

### Pipeline Class Hierarchy

```mermaid
graph TD
    subgraph "Diffusers Pipeline Architecture"
        DiffusersPipeline[DiffusersPipeline<br/>"Base HF Pipeline"]
        
        CogVideoXPipeline[CogVideoXPipeline<br/>"Text-to-Video"]
        CogVideoXI2VPipeline[CogVideoXImageToVideoPipeline<br/>"Image-to-Video"] 
        CogVideoXV2VPipeline[CogVideoXVideoToVideoPipeline<br/>"Video-to-Video"]
        
        subgraph "Core Components"
            Transformer[CogVideoXTransformer3DModel<br/>"Main Diffusion Model"]
            VAE[AutoencoderKLCogVideoX<br/>"Video VAE"]
            TextEncoder[T5EncoderModel<br/>"Text Conditioning"]
            Scheduler[CogVideoXDPMScheduler<br/>CogVideoXDDIMScheduler]
        end
        
        subgraph "Input Processing"
            TextInput["Text Prompt<br/>Max 224/226 tokens"]
            ImageInput["PIL Image<br/>Variable resolution"]
            VideoInput["Video Tensor<br/>Preprocessed frames"]
        end
        
        DiffusersPipeline --> CogVideoXPipeline
        DiffusersPipeline --> CogVideoXI2VPipeline
        DiffusersPipeline --> CogVideoXV2VPipeline
        
        CogVideoXPipeline --> Transformer
        CogVideoXI2VPipeline --> Transformer
        CogVideoXV2VPipeline --> Transformer
        
        Transformer --> VAE
        Transformer --> TextEncoder
        Transformer --> Scheduler
        
        TextInput --> CogVideoXPipeline
        TextInput --> CogVideoXI2VPipeline
        TextInput --> CogVideoXV2VPipeline
        
        ImageInput --> CogVideoXI2VPipeline
        VideoInput --> CogVideoXV2VPipeline
    end
```

Sources: [inference/cli_demo.py:29-34](), [inference/cli_demo.py:118-125]()

### Pipeline Instantiation and Configuration

The framework automatically selects appropriate pipelines based on the model type and generation task. Resolution mapping ensures optimal performance for each model variant.

```mermaid
graph LR
    subgraph "Model Resolution Mapping"
        ModelPath["model_path<br/>THUDM/CogVideoX-5b"]
        
        ResolutionMap["RESOLUTION_MAP<br/>{model_name: (height, width)}"]
        
        subgraph "Supported Resolutions"
            CogVideoX2B["cogvideox-2b<br/>(480, 720)"]
            CogVideoX5B["cogvideox-5b<br/>(480, 720)"]
            CogVideoX5BI2V["cogvideox-5b-i2v<br/>(480, 720)"]
            CogVideoX15["cogvideox1.5-5b<br/>(768, 1360)"]
            CogVideoX15I2V["cogvideox1.5-5b-i2v<br/>(768, 1360)"]
        end
        
        ModelPath --> ResolutionMap
        ResolutionMap --> CogVideoX2B
        ResolutionMap --> CogVideoX5B
        ResolutionMap --> CogVideoX5BI2V
        ResolutionMap --> CogVideoX15
        ResolutionMap --> CogVideoX15I2V
    end
    
    subgraph "Pipeline Selection Logic"
        GenerateType["generate_type<br/>t2v/i2v/v2v"]
        
        T2VPipeline["CogVideoXPipeline.from_pretrained()"]
        I2VPipeline["CogVideoXImageToVideoPipeline.from_pretrained()"]
        V2VPipeline["CogVideoXVideoToVideoPipeline.from_pretrained()"]
        
        GenerateType --> T2VPipeline
        GenerateType --> I2VPipeline
        GenerateType --> V2VPipeline
    end
```

Sources: [inference/cli_demo.py:41-49](), [inference/cli_demo.py:98-116](), [inference/cli_demo.py:118-125]()

## Memory Optimization Framework

The Diffusers implementation provides comprehensive memory optimization strategies that enable CogVideoX to run on consumer GPUs. These optimizations can reduce memory usage from over 70GB to as low as 4GB depending on configuration.

### Optimization Techniques and Memory Impact

```mermaid
graph TD
    subgraph "Memory Optimization Pipeline"
        FullMemory["Unoptimized Pipeline<br/>26GB+ VRAM (CogVideoX-5B)"]
        
        subgraph "CPU Offloading"
            SeqOffload["pipe.enable_sequential_cpu_offload()<br/>Moves components between CPU/GPU"]
            ModelOffload["pipe.enable_model_cpu_offload()<br/>Faster but uses more VRAM"]
        end
        
        subgraph "VAE Optimizations"
            VAESlicing["pipe.vae.enable_slicing()<br/>Process video in slices"]
            VAETiling["pipe.vae.enable_tiling()<br/>Process spatial tiles"]
        end
        
        subgraph "Precision and Quantization"
            FP16["torch.float16<br/>Half precision"]
            BF16["torch.bfloat16<br/>Brain float (recommended)"]
            INT8["TorchAO INT8<br/>Quantized inference"]
            FP8["TorchAO FP8<br/>H100+ only"]
        end
        
        subgraph "Memory Usage Results"
            Optimized5B["CogVideoX-5B Optimized<br/>5GB minimum VRAM"]
            Optimized2B["CogVideoX-2B Optimized<br/>4GB minimum VRAM"]
            OptimizedINT8["INT8 Quantized<br/>3.6GB minimum VRAM"]
        end
        
        FullMemory --> SeqOffload
        FullMemory --> ModelOffload
        
        SeqOffload --> VAESlicing
        ModelOffload --> VAESlicing
        
        VAESlicing --> VAETiling
        VAETiling --> FP16
        VAETiling --> BF16
        
        BF16 --> INT8
        INT8 --> FP8
        
        BF16 --> Optimized5B
        FP16 --> Optimized2B
        INT8 --> OptimizedINT8
    end
```

Sources: [inference/cli_demo.py:144-152](), [README.md:282-286](), [README.md:217-219]()

### Scheduler Configuration and Performance

Different schedulers provide trade-offs between quality and inference speed. The framework supports scheduler switching for optimal performance per model variant.

| Scheduler | Recommended For | Configuration | Performance Impact |
|-----------|-----------------|---------------|-------------------|
| `CogVideoXDPMScheduler` | CogVideoX-5B, CogVideoX1.5-5B | `timestep_spacing="trailing"` | Higher quality, slower |
| `CogVideoXDDIMScheduler` | CogVideoX-2B | `timestep_spacing="trailing"` | Faster inference |

Sources: [inference/cli_demo.py:135-142]()

## Model Integration and LoRA Support

The Diffusers framework provides seamless integration with fine-tuned models and LoRA adapters, enabling custom model deployment without modifying core pipeline code.

### LoRA Integration Workflow

```mermaid
graph LR
    subgraph "LoRA Integration Process"
        LoRAPath["lora_path<br/>Path to LoRA weights"]
        SafeTensors["pytorch_lora_weights.safetensors<br/>LoRA weight file"]
        
        LoadLoRA["pipe.load_lora_weights()<br/>adapter_name='test_1'"]
        FuseLoRA["pipe.fuse_lora()<br/>components=['transformer']<br/>lora_scale=1.0"]
        
        Pipeline["CogVideoX Pipeline<br/>Ready for inference"]
        
        LoRAPath --> SafeTensors
        SafeTensors --> LoadLoRA
        LoadLoRA --> FuseLoRA
        FuseLoRA --> Pipeline
    end
    
    subgraph "Model Variants Support"
        CogVideoX2B["CogVideoX-2B<br/>FP16 precision<br/>49 frames default"]
        CogVideoX5B["CogVideoX-5B<br/>BF16 precision<br/>49 frames default"]
        CogVideoX15["CogVideoX1.5-5B<br/>BF16 precision<br/>81 frames default"]
        
        Pipeline --> CogVideoX2B
        Pipeline --> CogVideoX5B
        Pipeline --> CogVideoX15
    end
```

Sources: [inference/cli_demo.py:127-132]()

## Community Ecosystem Integration

The Diffusers implementation serves as the foundation for extensive community integrations and third-party tools, leveraging the standardized HuggingFace ecosystem.

### Integration Ecosystem

| Integration | Purpose | Framework Dependency |
|-------------|---------|---------------------|
| ComfyUI-CogVideoXWrapper | Node-based video generation | `diffusers` pipelines |
| VideoSys | High-performance inference infrastructure | `CogVideoXPipeline` classes |
| xDiT | Multi-GPU distributed inference | `CogVideoXTransformer3DModel` |
| DiffSynth-Studio | Optimized diffusion engine | `AutoencoderKLCogVideoX` |
| TorchAO quantization | Memory-efficient inference | All pipeline components |
| Optimum-quanto | Alternative quantization | VAE, Transformer, TextEncoder |

Sources: [README.md:304-340]()

### Hardware Requirements and Performance Scaling

The framework's optimization enables deployment across diverse hardware configurations:

| Model | Single GPU (Optimized) | Multi-GPU | Inference Speed (A100) |
|-------|-------------------------|-----------|------------------------|
| CogVideoX-2B | 4GB VRAM minimum | 10GB per GPU | ~90 seconds |
| CogVideoX-5B | 5GB VRAM minimum | 15GB per GPU | ~180 seconds |
| CogVideoX1.5-5B | 10GB VRAM minimum | 24GB per GPU | ~1000 seconds |

Sources: [README.md:217-226](), [README.md:228-232]()

## VAE Component Architecture

The `AutoencoderKLCogVideoX` component handles video encoding and decoding operations, supporting independent usage for video preprocessing and postprocessing workflows.

### VAE Operations and Memory Management

```mermaid
graph TD
    subgraph "VAE Component Operations"
        VideoInput["Video Input<br/>imageio.get_reader()"]
        FrameProcessing["Frame Processing<br/>transforms.ToTensor()"]
        TensorPrep["frames_tensor<br/>permute(1,0,2,3).unsqueeze(0)"]
        
        subgraph "VAE Model"
            VAEModel["AutoencoderKLCogVideoX<br/>from_pretrained()"]
            VAESlicing["enable_slicing()<br/>Memory optimization"]
            VAETiling["enable_tiling()<br/>Spatial optimization"]
        end
        
        subgraph "Operations"
            Encode["model.encode(frames_tensor)<br/>Video → Latent"]
            Decode["model.decode(encoded_frames)<br/>Latent → Video"]
        end
        
        VideoOutput["Video Output<br/>export_to_video()"]
        
        VideoInput --> FrameProcessing
        FrameProcessing --> TensorPrep
        TensorPrep --> VAEModel
        
        VAEModel --> VAESlicing
        VAESlicing --> VAETiling
        
        VAETiling --> Encode
        VAETiling --> Decode
        
        Encode --> Decode
        Decode --> VideoOutput
    end
```

Sources: [inference/cli_vae_demo.py:36-64](), [inference/cli_vae_demo.py:67-84]()

The Diffusers framework provides a production-ready foundation for CogVideoX deployment, balancing performance optimization with ease of use. Its extensive memory management capabilities and community ecosystem support make it the recommended choice for most deployment scenarios.

---

# Page: SAT Framework

# SAT Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/convert_demo.py](inference/convert_demo.py)
- [sat/README.md](sat/README.md)
- [sat/README_ja.md](sat/README_ja.md)
- [sat/README_zh.md](sat/README_zh.md)
- [sat/data_video.py](sat/data_video.py)
- [sat/diffusion_video.py](sat/diffusion_video.py)
- [sat/dit_video_concat.py](sat/dit_video_concat.py)
- [sat/sample_video.py](sat/sample_video.py)
- [sat/sgm/models/autoencoder.py](sat/sgm/models/autoencoder.py)
- [sat/sgm/modules/cp_enc_dec.py](sat/sgm/modules/cp_enc_dec.py)
- [sat/sgm/modules/diffusionmodules/loss.py](sat/sgm/modules/diffusionmodules/loss.py)
- [sat/vae_modules/autoencoder.py](sat/vae_modules/autoencoder.py)
- [sat/vae_modules/cp_enc_dec.py](sat/vae_modules/cp_enc_dec.py)

</details>



The SAT (SwissArmyTransformer) Framework provides a research-oriented implementation of CogVideoX models, designed for flexibility and rapid development. This framework enables researchers to experiment with model architectures, training configurations, and custom components through a modular design and YAML-based configuration system.

For information about the production-oriented Diffusers implementation, see [Diffusers Framework](#5.1). For details on running inference with SAT, see [SAT Inference and Configuration](#5.3). For converting between SAT and Diffusers formats, see [Model Conversion and Interoperability](#6).

## Framework Architecture Overview

The SAT framework implements a modular video diffusion system where components are instantiated from configuration files and assembled into a complete pipeline. The architecture separates concerns between model definition, training logic, data processing, and inference.

```mermaid
graph TB
    subgraph "SAT Framework Core"
        Engine["SATVideoDiffusionEngine<br/>diffusion_video.py"]
        Transformer["DiffusionTransformer<br/>dit_video_concat.py"]
        VAE["VideoAutoencoderInferenceWrapper<br/>vae_modules/autoencoder.py"]
        Conditioner["GeneralConditioner<br/>sgm.modules"]
    end
    
    subgraph "Configuration System"
        ModelConfig["cogvideox_*.yaml<br/>Model Architecture"]
        InferenceConfig["inference.yaml<br/>Runtime Settings"]
        TrainingConfig["sft.yaml<br/>Training Parameters"]
    end
    
    subgraph "Data Pipeline"
        VideoDataset["VideoDataset<br/>data_video.py"]
        SFTDataset["SFTDataset<br/>data_video.py"]
        ProcessVideo["process_video()<br/>data_video.py"]
    end
    
    subgraph "Training Infrastructure"
        TrainVideo["train_video.py<br/>Main Training Script"]
        Arguments["arguments.py<br/>Configuration Parser"]
        ModelIO["sat.training.model_io<br/>Checkpoint Handling"]
    end
    
    ModelConfig --> Engine
    InferenceConfig --> Engine
    TrainingConfig --> TrainVideo
    
    Engine --> Transformer
    Engine --> VAE
    Engine --> Conditioner
    
    VideoDataset --> TrainVideo
    SFTDataset --> TrainVideo
    ProcessVideo --> VideoDataset
    
    Arguments --> TrainVideo
    ModelIO --> TrainVideo
    
    TrainVideo --> Engine
```

**Sources:** [sat/diffusion_video.py](), [sat/dit_video_concat.py](), [sat/data_video.py](), [sat/README.md]()

## Core Components

### SATVideoDiffusionEngine

The `SATVideoDiffusionEngine` serves as the central orchestrator that assembles and manages all model components. It handles the complete diffusion process from noise scheduling to sample generation.

```mermaid
graph LR
    subgraph "SATVideoDiffusionEngine Components"
        Model["self.model<br/>DiffusionTransformer"]
        Denoiser["self.denoiser<br/>DiscreteDenoiser"]
        Sampler["self.sampler<br/>VPSDEDPMPP2MSampler"]
        Conditioner["self.conditioner<br/>GeneralConditioner"]
        FirstStage["self.first_stage_model<br/>VideoAutoencoder"]
        LossFn["self.loss_fn<br/>VideoDiffusionLoss"]
    end
    
    subgraph "Key Methods"
        Forward["forward()<br/>Training Loss"]
        Sample["sample()<br/>Generation"]
        Encode["encode_first_stage()<br/>VAE Encoding"]
        Decode["decode_first_stage()<br/>VAE Decoding"]
        SharedStep["shared_step()<br/>Training Step"]
    end
    
    Model --> Forward
    Denoiser --> Forward
    Conditioner --> Forward
    LossFn --> Forward
    
    Model --> Sample
    Denoiser --> Sample
    Sampler --> Sample
    
    FirstStage --> Encode
    FirstStage --> Decode
    
    Encode --> SharedStep
    Forward --> SharedStep
```

**Sources:** [sat/diffusion_video.py:25-401]()

The engine manages component lifecycle and coordinates between training and inference modes. Key responsibilities include:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `__init__` | Component instantiation | Instantiates all sub-components from config |
| `forward` | Training forward pass | Computes diffusion loss via `loss_fn` |
| `sample` | Inference generation | Orchestrates denoising process |
| `encode_first_stage` | VAE encoding | Handles video → latent conversion |
| `decode_first_stage` | VAE decoding | Handles latent → video conversion |

### DiffusionTransformer Architecture

The `DiffusionTransformer` implements the core video generation model using a transformer architecture with specialized mixins for video processing.

```mermaid
graph TB
    subgraph "DiffusionTransformer Class"
        BaseModel["BaseModel<br/>sat.model.base_model"]
        DiffusionTransformer["DiffusionTransformer<br/>dit_video_concat.py:661"]
    end
    
    subgraph "Essential Mixins"
        PatchEmbed["ImagePatchEmbeddingMixin<br/>dit_video_concat.py:21"]
        PosEmbed["Basic3DPositionEmbeddingMixin<br/>dit_video_concat.py:180"]
        AdaLN["AdaLNMixin<br/>dit_video_concat.py:508"]
        FinalLayer["FinalLayerMixin<br/>dit_video_concat.py:437"]
    end
    
    subgraph "Optional Mixins"
        SwiGLU["SwiGLUMixin<br/>dit_video_concat.py:481"]
        RotaryPos["Rotary3DPositionEmbeddingMixin<br/>dit_video_concat.py:255"]
    end
    
    BaseModel --> DiffusionTransformer
    
    PatchEmbed --> DiffusionTransformer
    PosEmbed --> DiffusionTransformer
    AdaLN --> DiffusionTransformer
    FinalLayer --> DiffusionTransformer
    
    SwiGLU -.-> DiffusionTransformer
    RotaryPos -.-> DiffusionTransformer
```

**Sources:** [sat/dit_video_concat.py:661-889](), [sat/dit_video_concat.py:21-59](), [sat/dit_video_concat.py:180-227]()

Each mixin provides specialized functionality:

- **ImagePatchEmbeddingMixin**: Converts video patches to transformer embeddings and handles text/image concatenation
- **Basic3DPositionEmbeddingMixin**: Provides 3D sinusoidal position embeddings for spatio-temporal modeling
- **AdaLNMixin**: Implements adaptive layer normalization conditioned on timestep embeddings
- **FinalLayerMixin**: Converts transformer outputs back to video patch predictions

### VAE Component System

The VAE system handles video encoding and decoding with context parallel processing for memory efficiency.

```mermaid
graph LR
    subgraph "VAE Architecture"
        Wrapper["VideoAutoencoderInferenceWrapper<br/>vae_modules/autoencoder.py"]
        Encoder["ContextParallelEncoder3D<br/>vae_modules/cp_enc_dec.py"]
        Decoder["ContextParallelDecoder3D<br/>vae_modules/cp_enc_dec.py"]
        Regularizer["DiagonalGaussianRegularizer<br/>vae_modules/regularizers.py"]
    end
    
    subgraph "Context Parallel Operations"
        CPConv["ContextParallelCausalConv3d<br/>vae_modules/cp_enc_dec.py:339"]
        CPNorm["ContextParallelGroupNorm<br/>vae_modules/cp_enc_dec.py:411"]
        SpatialNorm["SpatialNorm3D<br/>vae_modules/cp_enc_dec.py:431"]
    end
    
    Wrapper --> Encoder
    Wrapper --> Decoder
    Wrapper --> Regularizer
    
    Encoder --> CPConv
    Decoder --> CPConv
    
    CPConv --> CPNorm
    CPNorm --> SpatialNorm
```

**Sources:** [sat/vae_modules/autoencoder.py:474-569](), [sat/vae_modules/cp_enc_dec.py:339-408]()

### Data Processing Pipeline

The data pipeline provides flexible video loading and preprocessing with support for both web datasets and local file structures.

```mermaid
graph TB
    subgraph "Dataset Classes"
        VideoDataset["VideoDataset<br/>MetaDistributedWebDataset"]
        SFTDataset["SFTDataset<br/>torch.utils.data.Dataset"]
    end
    
    subgraph "Processing Functions"
        LoadVideo["load_video()<br/>data_video.py:161"]
        ProcessVideo["process_video()<br/>data_video.py:218"]
        ProcessFn["process_fn_video()<br/>data_video.py:257"]
    end
    
    subgraph "Utilities"
        ResizeCrop["resize_for_rectangle_crop()<br/>data_video.py:117"]
        PadFrame["pad_last_frame()<br/>data_video.py:148"]
        ReadVideo["read_video()<br/>data_video.py:23"]
    end
    
    VideoDataset --> ProcessFn
    SFTDataset --> LoadVideo
    
    ProcessFn --> ProcessVideo
    LoadVideo --> ProcessVideo
    ProcessVideo --> ResizeCrop
    ProcessVideo --> PadFrame
    
    ReadVideo --> LoadVideo
```

**Sources:** [sat/data_video.py:321-363](), [sat/data_video.py:365-471](), [sat/data_video.py:161-194]()

## Configuration System

SAT uses a hierarchical YAML configuration system that separates model architecture, training parameters, and inference settings.

### Model Configuration Structure

The model configuration defines the complete diffusion pipeline:

```mermaid
graph TB
    subgraph "Model Config Hierarchy"
        ModelRoot["model:<br/>cogvideox_*.yaml"]
        
        subgraph "Core Components"
            NetworkConfig["network_config:<br/>DiffusionTransformer"]
            DenoiserConfig["denoiser_config:<br/>DiscreteDenoiser"]
            SamplerConfig["sampler_config:<br/>VPSDEDPMPP2MSampler"]
            ConditionerConfig["conditioner_config:<br/>GeneralConditioner"]
            FirstStageConfig["first_stage_config:<br/>VideoAutoencoderInferenceWrapper"]
            LossConfig["loss_fn_config:<br/>VideoDiffusionLoss"]
        end
        
        subgraph "Network Modules"
            PosEmbedConfig["pos_embed_config:<br/>Basic3DPositionEmbeddingMixin"]
            PatchEmbedConfig["patch_embed_config:<br/>ImagePatchEmbeddingMixin"]
            AdaLNConfig["adaln_layer_config:<br/>AdaLNMixin"]
            FinalLayerConfig["final_layer_config:<br/>FinalLayerMixin"]
        end
    end
    
    ModelRoot --> NetworkConfig
    ModelRoot --> DenoiserConfig
    ModelRoot --> SamplerConfig
    ModelRoot --> ConditionerConfig
    ModelRoot --> FirstStageConfig
    ModelRoot --> LossConfig
    
    NetworkConfig --> PosEmbedConfig
    NetworkConfig --> PatchEmbedConfig
    NetworkConfig --> AdaLNConfig
    NetworkConfig --> FinalLayerConfig
```

**Sources:** [sat/README.md:99-256](), [sat/README_zh.md:93-250]()

### Configuration Categories

| Config File | Purpose | Key Parameters |
|-------------|---------|----------------|
| `cogvideox_*.yaml` | Model architecture | `network_config`, `first_stage_config`, component definitions |
| `inference.yaml` | Runtime settings | `load`, `batch_size`, `sampling_num_frames`, `output_dir` |
| `sft.yaml` | Training parameters | `train_iters`, `save_interval`, `deepspeed` configuration |

## Training Infrastructure

The training system supports both LoRA and full parameter fine-tuning with distributed training capabilities.

### Training Pipeline

```mermaid
graph LR
    subgraph "Training Entry Points"
        TrainVideo["train_video.py<br/>Main Script"]
        SingleGPU["finetune_single_gpu.sh<br/>Single GPU Training"]
        MultiGPU["finetune_multi_gpus.sh<br/>Multi GPU Training"]
    end
    
    subgraph "Configuration Processing"
        Arguments["arguments.py<br/>get_args()"]
        ConfigMerge["Config Merging<br/>--base flag"]
    end
    
    subgraph "Training Components"
        LoRAConfig["lora_config:<br/>LoraMixin"]
        DeepspeedConfig["deepspeed:<br/>ZeRO Configuration"]
        DataConfig["train_data/valid_data<br/>Dataset Paths"]
    end
    
    SingleGPU --> TrainVideo
    MultiGPU --> TrainVideo
    
    TrainVideo --> Arguments
    Arguments --> ConfigMerge
    
    ConfigMerge --> LoRAConfig
    ConfigMerge --> DeepspeedConfig
    ConfigMerge --> DataConfig
```

**Sources:** [sat/README.md:327-400](), [sat/README.md:369-392]()

### Parameter Management

The framework provides sophisticated parameter management for selective training:

| Training Mode | Configuration | Trainable Parameters |
|---------------|---------------|---------------------|
| Full Fine-tuning | `cogvideox_*.yaml` | All transformer parameters |
| LoRA Training | `cogvideox_*_lora.yaml` | Low-rank adaptation matrices |
| Frozen Components | `not_trainable_prefixes: ['all']` | LoRA matrices only |

The `disable_untrainable_params()` method in `SATVideoDiffusionEngine` handles parameter freezing logic, while LoRA training specifically targets attention layers:

```
'attention.query_key_value.matrix_A.0': 'attn1.to_q.lora_A.weight'
'attention.query_key_value.matrix_B.0': 'attn1.to_q.lora_B.weight'
'attention.dense.matrix_A.0': 'attn1.to_out.0.lora_A.weight'
'attention.dense.matrix_B.0': 'attn1.to_out.0.lora_B.weight'
```

**Sources:** [sat/diffusion_video.py:101-133](), [sat/README.md:432-451]()

## Framework Characteristics

### Research-Oriented Design

The SAT framework prioritizes flexibility and experimentation over production deployment:

- **Modular Architecture**: Components are easily swappable through configuration
- **YAML-Based Configuration**: All aspects configurable without code changes  
- **Mixin System**: Transformer components can be mixed and matched
- **Distributed Training**: Built-in support for DeepSpeed and model parallelism
- **Checkpoint Flexibility**: Compatible with SAT's general checkpoint system

### Memory and Performance Features

- **Context Parallel Processing**: VAE operations split across GPUs for memory efficiency
- **Gradient Checkpointing**: Configurable activation checkpointing for memory optimization
- **Mixed Precision**: Support for fp16/bf16 training modes
- **Progressive Distillation**: Optional progressive distillation support via `use_pd` flag

**Sources:** [sat/diffusion_video.py:26-98](), [sat/vae_modules/cp_enc_dec.py:1-20]()

---

# Page: SAT Inference and Configuration

# SAT Inference and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sat/arguments.py](sat/arguments.py)
- [sat/configs/cogvideox1.5_5b.yaml](sat/configs/cogvideox1.5_5b.yaml)
- [sat/configs/cogvideox1.5_5b_i2v.yaml](sat/configs/cogvideox1.5_5b_i2v.yaml)
- [sat/configs/inference.yaml](sat/configs/inference.yaml)
- [sat/configs/test.txt](sat/configs/test.txt)
- [sat/inference.sh](sat/inference.sh)
- [sat/requirements.txt](sat/requirements.txt)
- [sat/sgm/modules/diffusionmodules/sampling.py](sat/sgm/modules/diffusionmodules/sampling.py)
- [sat/sgm/modules/diffusionmodules/sigma_sampling.py](sat/sgm/modules/diffusionmodules/sigma_sampling.py)

</details>



This document covers running video generation inference using the SAT (SwissArmyTransformer) framework, including configuration management, execution scripts, and sampling parameters. For general SAT framework information, see [SAT Framework](#5.2). For Diffusers-based inference, see [Diffusers Framework](#5.1).

## Inference Execution Workflow

The SAT framework provides a streamlined inference workflow through shell scripts and Python entry points. The primary execution path uses the `inference.sh` script which orchestrates the entire process.

### Execution Flow

```mermaid
flowchart TD
    A["inference.sh"] --> B["sample_video.py"]
    B --> C["arguments.py get_args()"]
    C --> D["process_config_to_args()"]
    D --> E["Load Base Config"]
    D --> F["Load Inference Config"]
    E --> G["Model Configuration"]
    F --> H["Sampling Parameters"]
    G --> I["Initialize Model"]
    H --> I
    I --> J["Run Sampling"]
    J --> K["Output Generation"]
    
    L["configs/cogvideox1.5_5b.yaml"] --> E
    M["configs/inference.yaml"] --> F
    N["configs/test.txt"] --> H
```

Sources: [sat/inference.sh:1-13](), [sat/arguments.py:271-298]()

### Basic Execution

The simplest way to run SAT inference is through the provided shell script:

```bash
./inference.sh
```

This script sets up the environment and executes the main inference command with appropriate configurations.

Sources: [sat/inference.sh:1-13]()

## Configuration System

The SAT framework uses a hierarchical YAML configuration system that separates model architecture from inference parameters. The configuration loading process merges multiple files to create the final runtime configuration.

### Configuration Hierarchy

```mermaid
flowchart TD
    A["Base Configuration"] --> D["Final Args Object"]
    B["Inference Configuration"] --> D
    C["Command Line Args"] --> D
    
    A1["cogvideox1.5_5b.yaml"] --> A
    A2["cogvideox1.5_5b_i2v.yaml"] --> A
    B1["inference.yaml"] --> B
    
    D --> E["Model Config"]
    D --> F["Sampling Config"]
    D --> G["Data Config"]
    
    E --> H["network_config"]
    E --> I["first_stage_config"]
    E --> J["sampler_config"]
    
    F --> K["batch_size"]
    F --> L["sampling_num_frames"]
    F --> M["output_dir"]
```

Sources: [sat/arguments.py:271-298](), [sat/configs/inference.yaml:1-15]()

### Base Model Configuration

The base configuration defines the model architecture and components. Key sections include:

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `network_config` | Transformer architecture | `num_layers`, `hidden_size`, `num_attention_heads` |
| `first_stage_config` | VAE configuration | `ckpt_path`, encoder/decoder settings |
| `sampler_config` | Sampling algorithm | `num_steps`, `guider_config` |
| `conditioner_config` | Text conditioning | T5 embedder configuration |

Sources: [sat/configs/cogvideox1.5_5b.yaml:21-66](), [sat/configs/cogvideox1.5_5b_i2v.yaml:25-72]()

### Inference Configuration

The inference configuration (`inference.yaml`) specifies runtime parameters:

```yaml
args:
  latent_channels: 16
  mode: inference
  load: "{your CogVideoX SAT folder}/transformer"
  batch_size: 1
  input_type: txt
  input_file: configs/test.txt
  sampling_image_size: [768, 1360]
  sampling_num_frames: 22
  sampling_fps: 16
  bf16: True
  output_dir: outputs
  force_inference: True
```

Key parameters:
- `load`: Path to model checkpoint directory
- `sampling_num_frames`: Video length (22 for 5s, 42 for 10s at 16fps)
- `sampling_image_size`: Output resolution `[height, width]`
- `input_file`: Text file containing generation prompts

Sources: [sat/configs/inference.yaml:1-15]()

## Sampling Methods and Pipeline

The SAT framework implements multiple sampling algorithms through the `sgm.modules.diffusionmodules.sampling` module. The sampling process is configured through the `sampler_config` section.

### Available Samplers

```mermaid
flowchart TD
    A["BaseDiffusionSampler"] --> B["VideoDDIMSampler"]
    A --> C["VPSDEDPMPP2MSampler"]
    A --> D["VPODEDPMPP2MSampler"]
    A --> E["LinearMultistepSampler"]
    
    F["SingleStepDiffusionSampler"] --> G["EDMSampler"]
    F --> H["DDIMSampler"]
    F --> I["AncestralSampler"]
    
    B --> J["Image2VideoDDIMSampler"]
    C --> K["Default CogVideoX Sampler"]
    
    L["Discretization"] --> M["ZeroSNRDDPMDiscretization"]
    N["Guider"] --> O["DynamicCFG"]
    N --> P["IdentityGuider"]
```

Sources: [sat/sgm/modules/diffusionmodules/sampling.py:25-965]()

### Primary Sampler Configuration

The default CogVideoX configuration uses `VPSDEDPMPP2MSampler`:

```yaml
sampler_config:
  target: sgm.modules.diffusionmodules.sampling.VPSDEDPMPP2MSampler
  params:
    num_steps: 50
    verbose: True
    discretization_config:
      target: sgm.modules.diffusionmodules.discretizer.ZeroSNRDDPMDiscretization
    guider_config:
      target: sgm.modules.diffusionmodules.guiders.DynamicCFG
      params:
        scale: 6
        exp: 5
        num_steps: 50
```

The sampler pipeline involves:
1. **Noise Scheduling**: `ZeroSNRDDPMDiscretization` manages the denoising schedule
2. **Guidance**: `DynamicCFG` applies classifier-free guidance with dynamic scaling
3. **Stepping**: `VPSDEDPMPP2MSampler` performs the actual denoising steps

Sources: [sat/configs/cogvideox1.5_5b.yaml:136-160]()

### Sampling Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `num_steps` | Denoising steps | 50 | 20-100 |
| `scale` | CFG guidance scale | 6 | 1-20 |
| `exp` | Dynamic CFG exponent | 5 | 1-10 |
| `verbose` | Enable progress display | True | True/False |

Sources: [sat/sgm/modules/diffusionmodules/sampling.py:687-815]()

## Command Line Interface

The SAT inference system accepts arguments through both command line and configuration files. The argument processing occurs in the `get_args()` function.

### Core Arguments

```mermaid
flowchart LR
    A["Command Line"] --> B["ArgumentParser"]
    C["YAML Configs"] --> B
    B --> D["Processed Args"]
    
    E["--base"] --> F["Config File Paths"]
    G["--batch-size"] --> H["Inference Batch Size"]
    I["--output-dir"] --> J["Output Directory"]
    K["--input-file"] --> L["Prompt Text File"]
    
    F --> B
    H --> B
    J --> B
    L --> B
```

Sources: [sat/arguments.py:58-75]()

### Sampling Configuration Arguments

The framework provides specific arguments for controlling sampling behavior:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--sampling-image-size` | list | [768, 1360] | Output video resolution |
| `--sampling-num-frames` | int | 32 | Number of frames to generate |
| `--sampling-fps` | int | 8 | Frames per second |
| `--output-dir` | str | "samples" | Output directory path |
| `--input-file` | str | "input.txt" | Text prompts file |
| `--batch-size` | int | 1 | Inference batch size |
| `--image2video` | bool | False | Enable I2V mode |

Sources: [sat/arguments.py:34-56]()

### Environment Configuration

The execution environment is configured through environment variables and the shell script:

```bash
# From inference.sh
environs="WORLD_SIZE=1 RANK=0 LOCAL_RANK=0 LOCAL_WORLD_SIZE=1"
run_cmd="$environs python sample_video.py --base configs/cogvideox1.5_5b.yaml configs/inference.yaml --seed $RANDOM"
```

This sets up single-GPU inference with random seed generation for reproducible yet varied outputs.

Sources: [sat/inference.sh:5-10]()

---

# Page: Model Conversion and Interoperability

# Model Conversion and Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ja.md](README_ja.md)
- [tools/convert_weight_sat2hf.py](tools/convert_weight_sat2hf.py)

</details>



This document covers the conversion of CogVideoX models between different frameworks and formats, specifically between the SAT (SwissArmyTransformer) and Diffusers frameworks. It includes weight conversion utilities, LoRA adapter export/import, and cross-framework compatibility considerations.

For information about using models within each framework, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Conversion Ecosystem Overview

CogVideoX supports two primary frameworks with different use cases and advantages. The conversion system enables models trained or fine-tuned in one framework to be used in the other.

```mermaid
graph TB
    subgraph "SAT Framework"
        SAT_WEIGHTS["SAT Model Weights<br/>mp_rank_00_model_states.pt"]
        SAT_LORA["SAT LoRA Adapters<br/>Training Outputs"]
        SAT_CONFIG["SAT Configuration<br/>YAML Files"]
    end
    
    subgraph "Conversion Tools"
        CONVERT_SCRIPT["convert_weight_sat2hf.py"]
        LORA_EXPORT["export_sat_lora_weight.py"]
        LORA_LOAD["load_cogvideox_lora.py"]
    end
    
    subgraph "Diffusers Framework"  
        HF_MODELS["HuggingFace Models<br/>CogVideoXPipeline"]
        HF_LORA["Diffusers LoRA Adapters<br/>PEFT Compatible"]
        HF_SAFETENSORS["SafeTensors Format<br/>model.safetensors"]
    end
    
    subgraph "Supported Models"
        MODEL_2B["CogVideoX-2B"]
        MODEL_5B["CogVideoX-5B"]
        MODEL_I2V["CogVideoX-5B-I2V"]
        MODEL_15["CogVideoX1.5-5B"]
    end
    
    SAT_WEIGHTS --> CONVERT_SCRIPT
    SAT_LORA --> LORA_EXPORT
    CONVERT_SCRIPT --> HF_MODELS
    LORA_EXPORT --> HF_LORA
    HF_LORA --> LORA_LOAD
    
    MODEL_2B --> CONVERT_SCRIPT
    MODEL_5B --> CONVERT_SCRIPT
    MODEL_I2V --> CONVERT_SCRIPT
    MODEL_15 --> CONVERT_SCRIPT
```

**Sources:** [tools/convert_weight_sat2hf.py:1-12](), [README_ja.md:371-376]()

## SAT to Diffusers Weight Conversion

The primary conversion tool transforms SAT checkpoint files into HuggingFace Diffusers format, handling both transformer and VAE components with model-specific parameter mappings.

### Conversion Process Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        SAT_CHECKPOINT["SAT Checkpoint<br/>torch.load()"]
        STATE_DICT["get_state_dict()<br/>Extract nested state"]
        ARGS_PARSER["ArgumentParser<br/>Model Configuration"]
    end
    
    subgraph "Component Conversion"
        TRANSFORMER_CONV["convert_transformer()<br/>CogVideoXTransformer3DModel"]
        VAE_CONV["convert_vae()<br/>AutoencoderKLCogVideoX"]
        TEXT_ENCODER["T5EncoderModel<br/>google/t5-v1_1-xxl"]
    end
    
    subgraph "Key Remapping"
        TRANSFORMER_KEYS["TRANSFORMER_KEYS_RENAME_DICT<br/>Layer name mappings"]
        SPECIAL_KEYS["TRANSFORMER_SPECIAL_KEYS_REMAP<br/>Special handlers"]
        VAE_KEYS["VAE_KEYS_RENAME_DICT<br/>VAE layer mappings"]
    end
    
    subgraph "Output Generation"
        PIPELINE_ASSEMBLY["Pipeline Assembly<br/>CogVideoXPipeline or<br/>CogVideoXImageToVideoPipeline"]
        SAFETENSORS_SAVE["save_pretrained()<br/>SafeTensors format"]
    end
    
    SAT_CHECKPOINT --> STATE_DICT
    STATE_DICT --> TRANSFORMER_CONV
    STATE_DICT --> VAE_CONV
    ARGS_PARSER --> TRANSFORMER_CONV
    ARGS_PARSER --> VAE_CONV
    
    TRANSFORMER_KEYS --> TRANSFORMER_CONV
    SPECIAL_KEYS --> TRANSFORMER_CONV
    VAE_KEYS --> VAE_CONV
    
    TRANSFORMER_CONV --> PIPELINE_ASSEMBLY
    VAE_CONV --> PIPELINE_ASSEMBLY
    TEXT_ENCODER --> PIPELINE_ASSEMBLY
    PIPELINE_ASSEMBLY --> SAFETENSORS_SAVE
```

**Sources:** [tools/convert_weight_sat2hf.py:153-191](), [tools/convert_weight_sat2hf.py:194-215]()

### Key Remapping System

The conversion process uses structured dictionaries to map SAT layer names to Diffusers equivalents:

| SAT Layer Name | Diffusers Equivalent | Handler Function |
|---|---|---|
| `transformer.final_layernorm` | `norm_final` | Direct rename |
| `attention` | `attn1` | Direct rename |
| `query_key_value` | `to_q`, `to_k`, `to_v` | `reassign_query_key_value_inplace()` |
| `adaln_layer.adaLN_modulations` | `norm1.linear`, `norm2.linear` | `reassign_adaln_norm_inplace()` |
| `mixins.patch_embed` | `patch_embed` | Direct rename |

**Sources:** [tools/convert_weight_sat2hf.py:83-103](), [tools/convert_weight_sat2hf.py:105-114]()

### Model Version Support

The conversion script supports multiple CogVideoX variants with version-specific parameters:

```mermaid
graph LR
    subgraph "Model Variants"
        V2B["CogVideoX-2B<br/>30 layers, 30 heads<br/>No RoPE"]
        V5B["CogVideoX-5B<br/>42 layers, 48 heads<br/>RoPE enabled"]
        VI2V["CogVideoX-5B-I2V<br/>32 input channels<br/>Learned pos embed"]
        V15["CogVideoX1.5-5B<br/>Patch size 2x2x2<br/>Higher resolution"]
    end
    
    subgraph "Version Parameters"
        V10_PARAMS["Version 1.0<br/>patch_size_t: None<br/>sample_frames: 49"]
        V15_PARAMS["Version 1.5<br/>patch_size_t: 2<br/>sample_frames: 81"]
    end
    
    V2B --> V10_PARAMS
    V5B --> V10_PARAMS
    VI2V --> V10_PARAMS
    V15 --> V15_PARAMS
```

**Sources:** [tools/convert_weight_sat2hf.py:218-243](), [tools/convert_weight_sat2hf.py:290-322]()

## LoRA Weight Export and Import

The system provides utilities for converting LoRA adapters between frameworks, enabling fine-tuned models to be shared across different inference environments.

### LoRA Conversion Pipeline

```mermaid
graph TB
    subgraph "SAT LoRA Training"
        SAT_TRAINING["SAT Fine-tuning<br/>LoRA Adapters"]
        SAT_CHECKPOINT["SAT LoRA Checkpoint<br/>checkpoint-*/"]
    end
    
    subgraph "Export Process"
        EXPORT_TOOL["export_sat_lora_weight.py<br/>Extract LoRA weights"]
        ADAPTER_FORMAT["Diffusers Adapter Format<br/>PEFT compatible"]
    end
    
    subgraph "Diffusers Integration"
        LOAD_TOOL["load_cogvideox_lora.py<br/>Load LoRA adapters"]
        PIPELINE_LOAD["pipeline.load_lora_weights()<br/>Runtime loading"]
        INFERENCE["Diffusers Inference<br/>With LoRA adapters"]
    end
    
    SAT_TRAINING --> SAT_CHECKPOINT
    SAT_CHECKPOINT --> EXPORT_TOOL
    EXPORT_TOOL --> ADAPTER_FORMAT
    ADAPTER_FORMAT --> LOAD_TOOL
    LOAD_TOOL --> PIPELINE_LOAD
    PIPELINE_LOAD --> INFERENCE
```

**Sources:** [README_ja.md:373-376](), [tools/export_sat_lora_weight.py](), [tools/load_cogvideox_lora.py]()

## Format Compatibility Matrix

Different model formats have specific compatibility requirements and precision considerations:

| Framework | Precision | Memory Usage | Quantization Support | Checkpoint Format |
|---|---|---|---|---|
| SAT | BF16/FP16 | Higher | Limited | `.pt` files |
| Diffusers | BF16/FP16/FP8/INT8 | Optimized | Full support | SafeTensors |
| Converted | Preserves original | Optimized loading | Inherited from Diffusers | SafeTensors |

### Precision Handling

The conversion process maintains model-specific precision requirements:

- **CogVideoX-2B**: Trained in FP16, conversion preserves this
- **CogVideoX-5B**: Trained in BF16, conversion preserves this  
- **VAE Components**: Always kept in FP32 for quality preservation
- **Text Encoder**: Optional precision casting via `--typecast_text_encoder`

**Sources:** [tools/convert_weight_sat2hf.py:332-350](), [tools/convert_weight_sat2hf.py:358-363]()

## Conversion Command Examples

The conversion script provides extensive command-line options for different model types and requirements:

### Basic Conversion Commands

```bash
# CogVideoX-2B conversion
python tools/convert_weight_sat2hf.py \
    --transformer_ckpt_path /path/to/sat/checkpoint.pt \
    --output_path /path/to/diffusers/model \
    --num_layers 30 \
    --num_attention_heads 30 \
    --scaling_factor 1.15258426 \
    --fp16

# CogVideoX-5B conversion  
python tools/convert_weight_sat2hf.py \
    --transformer_ckpt_path /path/to/sat/checkpoint.pt \
    --output_path /path/to/diffusers/model \
    --num_layers 42 \
    --num_attention_heads 48 \
    --use_rotary_positional_embeddings \
    --scaling_factor 0.7 \
    --bf16
```

**Sources:** [tools/convert_weight_sat2hf.py:246-323]()

## Pipeline Assembly and Validation

The conversion process creates complete Diffusers pipelines with all required components:

```mermaid
graph TB
    subgraph "Component Assembly"
        TOKENIZER["T5Tokenizer<br/>model_max_length=226"]
        TEXT_ENC["T5EncoderModel<br/>google/t5-v1_1-xxl"]
        SCHEDULER["CogVideoXDDIMScheduler<br/>snr_shift_scale config"]
        TRANSFORMER["Converted Transformer"]
        VAE["Converted VAE"]
    end
    
    subgraph "Pipeline Selection"
        I2V_CHECK{"i2v flag?"}
        T2V_PIPELINE["CogVideoXPipeline<br/>Text-to-Video"]
        I2V_PIPELINE["CogVideoXImageToVideoPipeline<br/>Image-to-Video"]
    end
    
    subgraph "Output Format"
        SAFETENSORS["SafeTensors Sharding<br/>max_shard_size=5GB"]
        HF_REPO["HuggingFace Repository<br/>Optional push_to_hub"]
    end
    
    TOKENIZER --> I2V_CHECK
    TEXT_ENC --> I2V_CHECK
    SCHEDULER --> I2V_CHECK
    TRANSFORMER --> I2V_CHECK
    VAE --> I2V_CHECK
    
    I2V_CHECK -->|False| T2V_PIPELINE
    I2V_CHECK -->|True| I2V_PIPELINE
    
    T2V_PIPELINE --> SAFETENSORS
    I2V_PIPELINE --> SAFETENSORS
    SAFETENSORS --> HF_REPO
```

**Sources:** [tools/convert_weight_sat2hf.py:352-403](), [tools/convert_weight_sat2hf.py:379-390]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [inference/cli_demo_quantization.py](inference/cli_demo_quantization.py)
- [inference/gradio_web_demo.py](inference/gradio_web_demo.py)

</details>



## Purpose and Scope

This document covers performance optimization strategies, memory management techniques, and hardware-specific optimizations available in the CogVideoX video generation system. It details quantization methods, multi-GPU parallelization, and memory efficiency techniques that enable deployment across different hardware configurations.

For information about model conversion between frameworks, see [Model Conversion and Interoperability](#6). For training optimization strategies, see [Training and Fine-tuning](#4).

## Memory Optimization Strategies

The CogVideoX system implements multiple memory optimization techniques to reduce VRAM requirements and enable deployment on consumer hardware. These optimizations are primarily implemented in the Diffusers framework and can reduce memory consumption by up to 90% compared to unoptimized inference.

### Sequential CPU Offloading

The `enable_sequential_cpu_offload()` method moves model components between GPU and CPU memory dynamically during inference, significantly reducing peak VRAM usage.

```mermaid
graph TD
    subgraph "Memory Optimization Pipeline"
        INPUT["User Input<br/>Text Prompt"] --> PIPE["CogVideoXPipeline<br/>from_pretrained()"]
        PIPE --> CPU_OFF["pipe.enable_sequential_cpu_offload()"]
        CPU_OFF --> VAE_SLICE["pipe.vae.enable_slicing()"]
        VAE_SLICE --> VAE_TILE["pipe.vae.enable_tiling()"]
        VAE_TILE --> INFERENCE["Inference Process"]
        
        subgraph "Component Offloading"
            TEXT_ENC["T5EncoderModel<br/>Moved to CPU after use"]
            TRANSFORMER["CogVideoXTransformer3DModel<br/>Active on GPU during denoising"]
            VAE_DEC["AutoencoderKLCogVideoX<br/>Active on GPU during decode"]
        end
        
        INFERENCE --> TEXT_ENC
        INFERENCE --> TRANSFORMER  
        INFERENCE --> VAE_DEC
    end
```
**Memory Optimization Component Pipeline**

Sources: [inference/cli_demo_quantization.py:96-98](), [README.md:283-286]()

### VAE Optimization Techniques

The Video Autoencoder (VAE) component implements specialized optimization methods to handle large video tensors efficiently.

| Optimization | Function | Memory Reduction | Quality Impact |
|--------------|----------|------------------|----------------|
| VAE Slicing | `vae.enable_slicing()` | ~50% during decode | Minimal |
| VAE Tiling | `vae.enable_tiling()` | ~70% during decode | None |
| Combined | Both enabled | ~80% during decode | Minimal |

Sources: [inference/gradio_web_demo.py:29-30](), [inference/cli_demo_quantization.py:97-98]()

## Quantization Techniques

CogVideoX supports multiple quantization schemes through TorchAO integration, enabling deployment on hardware with limited VRAM while maintaining acceptable generation quality.

### Quantization Implementation

```mermaid
graph LR
    subgraph "Quantization Workflow"
        MODEL["Pre-trained Model<br/>FP16/BF16"] --> QUANT_FUNC["quantize_model()<br/>function"]
        QUANT_FUNC --> INT8_SCHEME["INT8 Quantization<br/>int8_weight_only()"]
        QUANT_FUNC --> FP8_SCHEME["FP8 Quantization<br/>quantize_to_float8()"]
        
        subgraph "Model Components"
            TEXT_ENC_Q["T5EncoderModel<br/>Quantized"]
            TRANSFORMER_Q["CogVideoXTransformer3DModel<br/>Quantized"] 
            VAE_Q["AutoencoderKLCogVideoX<br/>Quantized"]
        end
        
        INT8_SCHEME --> TEXT_ENC_Q
        INT8_SCHEME --> TRANSFORMER_Q
        INT8_SCHEME --> VAE_Q
        
        FP8_SCHEME --> TEXT_ENC_Q
        FP8_SCHEME --> TRANSFORMER_Q
        FP8_SCHEME --> VAE_Q
    end
```
**Quantization Implementation Pipeline**

### Quantization Schemes

The system supports two primary quantization methods:

**INT8 Weight-Only Quantization**
- Implementation: `int8_weight_only()` from TorchAO
- Memory reduction: ~20-30%
- Compatibility: All NVIDIA GPUs
- Quality impact: Minimal

**FP8 Dynamic Quantization**
- Implementation: `quantize_to_float8()` with `ActivationCasting.DYNAMIC`
- Memory reduction: ~40-50%
- Hardware requirement: H100 or higher
- Quality impact: Negligible

Sources: [inference/cli_demo_quantization.py:42-47](), [inference/cli_demo_quantization.py:76-85]()

## Hardware-Specific Optimizations

### Precision Configuration

Different CogVideoX models are optimized for specific precision types based on their training configurations:

| Model | Recommended Precision | Training Precision | Memory (Single GPU) |
|-------|---------------------|-------------------|-------------------|
| CogVideoX-2B | FP16 | FP16 | 4GB minimum |
| CogVideoX-5B | BF16 | BF16 | 5GB minimum |
| CogVideoX1.5-5B | BF16 | BF16 | 10GB minimum |

### Torch Optimization Settings

The quantization demo implements several PyTorch optimizations for improved performance:

```mermaid
graph TD
    subgraph "PyTorch Optimization Configuration"
        TORCH_LOGS["TORCH_LOGS=+dynamo,output_code,graph_breaks,recompiles"]
        SUPPRESS_ERR["torch._dynamo.config.suppress_errors = True"]
        MATMUL_PREC["torch.set_float32_matmul_precision('high')"]
        
        subgraph "Inductor Optimizations"
            CONV_MM["torch._inductor.config.conv_1x1_as_mm = True"]
            COORD_DESC["torch._inductor.config.coordinate_descent_tuning = True"]
            EPILOGUE["torch._inductor.config.epilogue_fusion = False"]
            COORD_CHECK["torch._inductor.config.coordinate_descent_check_all_directions = True"]
        end
        
        TORCH_LOGS --> SUPPRESS_ERR
        SUPPRESS_ERR --> MATMUL_PREC
        MATMUL_PREC --> CONV_MM
        CONV_MM --> COORD_DESC
        COORD_DESC --> EPILOGUE
        EPILOGUE --> COORD_CHECK
    end
```
**PyTorch Optimization Configuration**

Sources: [inference/cli_demo_quantization.py:33-39]()

## Multi-GPU Parallelization

### Distributed Inference Architecture

```mermaid
graph TB
    subgraph "Multi-GPU Inference Pipeline"
        INPUT_PROMPT["Text Prompt"] --> SCHEDULER["CogVideoXDPMScheduler<br/>timestep_spacing=trailing"]
        
        subgraph "GPU Memory Distribution"
            GPU0["GPU 0<br/>Primary Processing"]
            GPU1["GPU 1<br/>Secondary Processing"] 
            GPU2["GPU 2<br/>Tertiary Processing"]
        end
        
        subgraph "Memory Constraints"
            DISABLE_CPU["Disable enable_sequential_cpu_offload()<br/>for multi-GPU"]
            MEMORY_DIST["Memory distributed across GPUs"]
        end
        
        SCHEDULER --> GPU0
        SCHEDULER --> GPU1
        SCHEDULER --> GPU2
        
        GPU0 --> DISABLE_CPU
        GPU1 --> MEMORY_DIST
        GPU2 --> MEMORY_DIST
    end
```
**Multi-GPU Inference Architecture**

For multi-GPU inference, the `enable_sequential_cpu_offload()` optimization must be disabled to allow proper memory distribution across multiple devices.

### xDiT Integration

The system supports parallel inference through xDiT (x-Distributed Inference Toolkit) for large-scale deployment:

- **Implementation**: Available in `tools/parallel_inference/parallel_inference_xdit.py`
- **Scaling**: Supports multiple GPU clusters
- **Use case**: Real-time image and video generation services

Sources: [README.md:288](), [README.md:327-328]()

## Memory Consumption Patterns

### Single GPU Memory Requirements

```mermaid
graph LR
    subgraph "Memory Optimization Spectrum"
        UNOPT["Unoptimized<br/>3x baseline memory"]
        PARTIAL["Partial Optimization<br/>~1.5x baseline memory"]
        FULL["Full Optimization<br/>Baseline memory"]
        QUANT["Quantized<br/>0.7x baseline memory"]
        
        UNOPT --> PARTIAL
        PARTIAL --> FULL
        FULL --> QUANT
        
        subgraph "Techniques Applied"
            T1["No optimizations"]
            T2["VAE slicing/tiling only"]
            T3["+ CPU offloading"]
            T4["+ INT8/FP8 quantization"]
        end
        
        UNOPT -.-> T1
        PARTIAL -.-> T2
        FULL -.-> T3
        QUANT -.-> T4
    end
```
**Memory Optimization Progression**

### Framework Comparison

| Framework | Memory Usage | Optimization Features | Use Case |
|-----------|--------------|---------------------|----------|
| SAT | Higher baseline | Research flexibility | Model development |
| Diffusers | Optimized | Full optimization suite | Production deployment |

The Diffusers implementation provides comprehensive memory optimizations while maintaining compatibility with the broader HuggingFace ecosystem.

Sources: [README.md:276-280](), [README.md:217-226]()

## Performance Benchmarks

### Inference Speed

Inference performance varies significantly based on hardware and optimization settings:

| Model | Hardware | Time (50 steps) | Optimization Level |
|-------|----------|----------------|-------------------|
| CogVideoX-2B | A100 | ~90 seconds | Full optimization |
| CogVideoX-2B | H100 | ~45 seconds | Full optimization |
| CogVideoX-5B | A100 | ~180 seconds | Full optimization |
| CogVideoX-5B | H100 | ~90 seconds | Full optimization |
| CogVideoX1.5-5B | A100 | ~1000 seconds | Full optimization |
| CogVideoX1.5-5B | H100 | ~550 seconds | Full optimization |

### Memory vs Speed Trade-offs

The system provides configurable optimization levels based on deployment requirements:

- **Maximum Speed**: Disable all memory optimizations (+300% memory, +300% speed)
- **Balanced**: Enable VAE optimizations only (+150% memory, +200% speed)
- **Maximum Efficiency**: Enable all optimizations (baseline memory, baseline speed)
- **Quantized**: Enable quantization (-30% memory, -20% speed)

Sources: [README.md:229-231](), [README.md:298-299]()