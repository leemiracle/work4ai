<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/CogVideo · page 1 Overview · fetched 2026-11-19 -->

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

