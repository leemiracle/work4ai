<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the FastComposer system, including its core purpose, key technical innovations, and overall architecture. FastComposer is a tuning-free multi-subject text-to-image generation system built on top of Stable Diffusion. 

For detailed information about specific subsystems:
- Installation and initial setup: see [Getting Started](#2)
- Detailed model architecture: see [Core Architecture](#3)
- Training procedures: see [Training](#4)
- Generation and inference: see [Inference & Generation](#5)
- User interfaces: see [User Interfaces](#6)

**Sources:** [README.md:1-87]()

---

## What is FastComposer?

FastComposer is a personalized text-to-image generation system that enables **tuning-free multi-subject image generation**. Unlike traditional subject-driven generation methods that require computationally expensive per-subject fine-tuning, FastComposer generates personalized images with multiple subjects using only forward passes through the model.

### Core Capabilities

| Capability | Description | Performance |
|------------|-------------|-------------|
| **Multi-Subject Generation** | Generate images with multiple distinct individuals in a single image | No identity blending |
| **Zero Fine-Tuning** | No per-subject optimization required | 300x-2500x speedup vs fine-tuning |
| **Zero Storage Overhead** | No additional model weights per subject | Same model serves all subjects |
| **Subject Preservation** | Maintains subject identity while allowing style/context editing | High fidelity to reference images |

The system accepts:
- **Text prompts** with special `<|image|>` tokens marking subject positions
- **Reference images** of subjects to be composed
- **Generation parameters** controlling style and composition

**Sources:** [README.md:1-7]()

---

## Key Technical Innovations

FastComposer introduces three primary innovations to achieve efficient multi-subject generation:

### 1. Subject Embedding Augmentation

Instead of fine-tuning model weights, FastComposer extracts subject embeddings using a CLIP image encoder and augments the text conditioning at positions marked by `<|image|>` tokens in the prompt.

### 2. Cross-Attention Localization

To prevent identity blending in multi-subject scenarios, FastComposer employs **cross-attention localization supervision** during training. This technique enforces that attention maps for reference subjects are localized to correct spatial regions in the generated image.

The localization loss is implemented as `BalancedL1Loss` which balances attention between object and background regions.

### 3. Delayed Subject Conditioning

To maintain editability while preserving identity, FastComposer uses **delayed subject conditioning** during denoising. Early denoising steps use text-only conditioning for layout establishment, then switch to full text+image conditioning at a configurable merge step for identity preservation.

**Sources:** [README.md:5-7](), [fastcomposer/model.py]()

---

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Model Core"
        FCM["FastComposerModel<br/>(model.py)"]
        TE["FastComposerTextEncoder<br/>CLIP + object fusion"]
        IE["FastComposerCLIPImageEncoder<br/>ViT-L/14"]
        PF["FastComposerPostfuseModule<br/>MLP fusion layer"]
        UN["UNet2DConditionModel<br/>Cross-attention denoising"]
        VAE["AutoencoderKL<br/>Latent space codec"]
    end
    
    subgraph "Pipeline Layer"
        PIPE["StableDiffusionFastCompposerPipeline<br/>(demo/pipeline.py)"]
        DELAY["Delayed Conditioning<br/>merge_step mechanism"]
    end
    
    subgraph "Training System"
        TRAIN["train.py<br/>Distributed training loop"]
        DATA["FastComposerDataset<br/>(data.py)<br/>FFHQ + segmentation"]
        LOSS["BalancedL1Loss<br/>Localization supervision"]
    end
    
    subgraph "Inference System"
        INF["inference.py<br/>Batch generation"]
        GRAD["run_gradio.py<br/>Web interface"]
        COG["predict.py<br/>Cog API"]
    end
    
    FCM --> TE
    FCM --> IE
    FCM --> PF
    FCM --> UN
    FCM --> VAE
    
    PIPE --> FCM
    PIPE --> DELAY
    
    TRAIN --> FCM
    TRAIN --> DATA
    TRAIN --> LOSS
    
    INF --> PIPE
    GRAD --> PIPE
    COG --> FCM
    
    style FCM stroke-width:3px
    style PIPE stroke-width:2px
    style DELAY stroke-width:2px
```

**Diagram: Core Component Architecture**

This diagram maps system concepts to concrete code entities. The `FastComposerModel` class orchestrates the encoding and generation components, while the `StableDiffusionFastCompposerPipeline` manages the inference workflow with delayed conditioning.

**Sources:** [fastcomposer/model.py](), [demo/pipeline.py](), [fastcomposer/train.py](), [fastcomposer/data.py]()

---

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Inputs"
        TXT["Text prompt<br/>'a &lt;|image|&gt; and a &lt;|image|&gt;'"]
        REF["Reference images<br/>Subject photos"]
        SEG["Segmentation maps<br/>(training only)"]
    end
    
    subgraph "Tokenization & Encoding"
        TOK["CLIPTokenizer<br/>Token ID: 259 for &lt;|image|&gt;"]
        TENC["encode_prompt()<br/>Text embeddings"]
        IENC["extract_image_embeddings()<br/>CLIP features"]
    end
    
    subgraph "Fusion Layer"
        FUSE["object_transforms()<br/>Integrate subject embeddings"]
        POST["postfuse_module<br/>MLP refinement"]
    end
    
    subgraph "Denoising"
        EARLY["Early steps<br/>text_only conditioning"]
        LATE["Late steps<br/>text + image conditioning"]
        CROSS["Cross-attention maps<br/>with localization loss"]
    end
    
    subgraph "Output"
        OUT["Generated image<br/>512x512 RGB"]
    end
    
    TXT --> TOK
    REF --> IENC
    SEG --> CROSS
    
    TOK --> TENC
    TENC --> FUSE
    IENC --> FUSE
    
    FUSE --> POST
    POST --> EARLY
    EARLY --> LATE
    LATE --> CROSS
    CROSS --> OUT
    
    style FUSE stroke-width:2px
    style POST stroke-width:2px
    style EARLY stroke-width:2px
    style LATE stroke-width:2px
```

**Diagram: Data Flow from Input to Output**

The special token `<|image|>` (token ID 259) is replaced with subject embeddings extracted by the CLIP image encoder. The `postfuse_module` performs additional refinement before the embeddings are passed to the UNet for denoising. During training, cross-attention maps are supervised using segmentation masks via `BalancedL1Loss`.

**Sources:** [fastcomposer/model.py](), [demo/pipeline.py:200-350](), [fastcomposer/utils.py]()

---

### Operational Modes

FastComposer operates in three distinct modes:

```mermaid
graph TB
    subgraph "Training Mode"
        T1["run_training.sh<br/>Shell script"]
        T2["accelerate launch<br/>8 GPU distributed"]
        T3["train.py::main()<br/>Training loop"]
        T4["FastComposerDataset<br/>data.py::__getitem__()"]
        T5["Checkpoint save<br/>pytorch_model.bin"]
        
        T1 --> T2
        T2 --> T3
        T3 --> T4
        T3 --> T5
    end
    
    subgraph "Inference Mode"
        I1["run_inference.sh<br/>Shell script"]
        I2["inference.py::main()"]
        I3["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        I4["pipeline.__call__()<br/>Generate images"]
        I5["outputs/ directory"]
        
        I1 --> I2
        I2 --> I3
        I3 --> I4
        I4 --> I5
    end
    
    subgraph "Demo Mode"
        D1["run_gradio.py"]
        D2["ModelWrapper.inference()"]
        D3["Gradio web server<br/>port 8080"]
        D4["Browser UI"]
        
        D1 --> D2
        D2 --> D3
        D3 --> D4
    end
    
    T5 -.load model.-> I3
    T5 -.load model.-> D2
```

**Diagram: Execution Modes and Entry Points**

Each mode has distinct entry points but shares the core `FastComposerModel` implementation.

**Sources:** [scripts/run_training.sh](), [scripts/run_inference.sh](), [demo/run_gradio.py](), [fastcomposer/train.py](), [fastcomposer/inference.py]()

---

## Repository Structure

The codebase is organized into the following key directories:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| **fastcomposer/** | Core model implementation | `model.py`, `train.py`, `inference.py`, `data.py`, `utils.py` |
| **demo/** | Inference pipeline and UI | `pipeline.py`, `run_gradio.py` |
| **scripts/** | Shell scripts for training/inference | `run_training.sh`, `run_inference.sh` |
| **evaluation/** | Evaluation scripts and metrics | `single_object/run.py`, `single_object_evaluation.py` |
| **data/** | Training data location | FFHQ dataset with segmentation maps |
| **model/** | Pretrained model storage | `fastcomposer/pytorch_model.bin` |

**Sources:** [README.md:10-66]()

---

## Key Code Entities Reference

The following table maps high-level concepts to their concrete implementations in code:

| Concept | Primary Implementation | File Location |
|---------|----------------------|---------------|
| **Core Model** | `FastComposerModel` class | [fastcomposer/model.py:80-400]() |
| **Text Encoder** | `FastComposerTextEncoder` class | [fastcomposer/model.py]() |
| **Image Encoder** | `FastComposerCLIPImageEncoder` class | [fastcomposer/model.py]() |
| **Fusion Layer** | `FastComposerPostfuseModule` class | [fastcomposer/model.py]() |
| **Inference Pipeline** | `StableDiffusionFastCompposerPipeline` class | [demo/pipeline.py:50-600]() |
| **Delayed Conditioning** | `start_merge_step` parameter in pipeline `__call__()` | [demo/pipeline.py:200-250]() |
| **Localization Loss** | `BalancedL1Loss` class | [fastcomposer/model.py]() |
| **Training Dataset** | `FastComposerDataset` class | [fastcomposer/data.py:100-400]() |
| **Training Loop** | `main()` function | [fastcomposer/train.py:50-600]() |
| **Inference Entry** | `main()` function | [fastcomposer/inference.py:30-200]() |
| **Web UI** | `ModelWrapper.inference()` | [demo/run_gradio.py:50-150]() |
| **API Interface** | `Predictor.predict()` | [predict.py:30-150]() |
| **Argument Parsing** | `parse_args()` function | [fastcomposer/utils.py:20-300]() |
| **Model Conversion** | `convert_model_to_pipeline()` | [demo/pipeline.py:30-80]() |

**Sources:** [fastcomposer/model.py](), [demo/pipeline.py](), [fastcomposer/train.py](), [fastcomposer/inference.py](), [demo/run_gradio.py](), [predict.py](), [fastcomposer/utils.py]()

---

## Model Workflow Summary

### Training Workflow

```mermaid
graph LR
    A["FFHQ Dataset<br/>images + segmaps"] --> B["FastComposerDataset<br/>__getitem__()"]
    B --> C["FastComposerModel<br/>forward()"]
    C --> D["Denoise loss<br/>+ BalancedL1Loss"]
    D --> E["Optimizer step<br/>AdamW"]
    E --> F["Save checkpoint<br/>every 200 steps"]
```

**Diagram: Training Workflow**

Training uses the FFHQ dataset with segmentation maps to supervise cross-attention localization. The model is trained with both denoising loss and localization loss computed from attention maps.

**Sources:** [fastcomposer/train.py:200-500](), [fastcomposer/data.py:100-400]()

### Inference Workflow

```mermaid
graph LR
    A["Load checkpoint<br/>pytorch_model.bin"] --> B["convert_model_to_pipeline()"]
    B --> C["Prepare inputs<br/>prompt + ref images"]
    C --> D["encode_prompt()<br/>+ extract_image_embeddings()"]
    D --> E["Denoising loop<br/>text-only → full conditioning"]
    E --> F["VAE decode<br/>latent → RGB"]
```

**Diagram: Inference Workflow**

Inference loads the trained checkpoint and converts it to a `StableDiffusionFastCompposerPipeline`. The key innovation is delayed conditioning: early steps use text-only embeddings, late steps incorporate subject embeddings.

**Sources:** [fastcomposer/inference.py:50-150](), [demo/pipeline.py:200-400]()

---

## Integration with Stable Diffusion

FastComposer extends Stable Diffusion v1.4 by:

1. **Adding subject-aware text encoding**: The `FastComposerTextEncoder` wraps the standard CLIP text encoder and integrates subject embeddings at `<|image|>` token positions
2. **Cross-attention supervision**: During training, cross-attention maps are supervised using `BalancedL1Loss` to enforce spatial localization
3. **Custom pipeline**: `StableDiffusionFastCompposerPipeline` implements delayed conditioning logic not present in standard Stable Diffusion

The base Stable Diffusion components (UNet, VAE, scheduler) remain largely unchanged, making FastComposer compatible with the diffusers library ecosystem.

**Sources:** [fastcomposer/model.py:1-50](), [demo/pipeline.py:1-50]()

---

## Performance Characteristics

| Metric | Value | Comparison |
|--------|-------|------------|
| **Speedup vs Fine-Tuning** | 300x-2500x | No per-subject optimization |
| **Storage per Subject** | 0 bytes | Same model for all subjects |
| **Generation Time** | ~20-50 seconds | 50 steps, 512x512, single GPU |
| **Training Time** | ~24-48 hours | 8 x A100 GPUs on FFHQ |
| **Model Size** | ~4-5 GB | pytorch_model.bin checkpoint |

**Sources:** [README.md:5-7]()

---

## Deployment Options

FastComposer provides three deployment interfaces:

### 1. Command-Line Inference
- Entry: [scripts/run_inference.sh]()
- Use case: Batch generation, scripting, automation
- Configuration via shell script or CLI arguments

### 2. Gradio Web Interface
- Entry: [demo/run_gradio.py]()
- Use case: Interactive exploration, demos
- Runs on port 8080 by default

### 3. Cog API
- Entry: [predict.py]()
- Use case: Production deployment, containerized API
- Configuration: [cog.yaml]()
- Includes Docker containerization

**Sources:** [README.md:30-50](), [scripts/run_inference.sh](), [demo/run_gradio.py](), [predict.py](), [cog.yaml]()

---

## Dependencies and Requirements

### Core Dependencies

```
transformers==4.25.1       # CLIP and tokenization
diffusers==0.16.1          # Stable Diffusion base
accelerate                 # Distributed training
xformers                   # Memory-efficient attention
torch                      # PyTorch framework
```

### Hardware Requirements

| Task | Minimum | Recommended |
|------|---------|-------------|
| **Inference** | 1x GPU (16GB VRAM) | 1x A100 (40GB) |
| **Training** | 4x GPU (32GB each) | 8x A100 (40GB each) |
| **Demo** | 1x GPU (16GB VRAM) | 1x GPU (24GB VRAM) |

**Sources:** [README.md:14-20](), [scripts/run_training.sh:1-20](), [cog.yaml:1-30]()

---

## Quick Start Example

A minimal example of using FastComposer for inference:

```bash
# 1. Download pretrained model
mkdir -p model/fastcomposer
wget https://huggingface.co/mit-han-lab/fastcomposer/resolve/main/pytorch_model.bin \
  -O model/fastcomposer/pytorch_model.bin

# 2. Run Gradio demo
python demo/run_gradio.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16"

# 3. Access web interface at http://localhost:8080
```

In the Gradio interface:
- Upload reference images for subjects
- Enter prompt: `"a <|image|> and a <|image|> sitting on a bench"`
- Adjust parameters: guidance_scale, num_steps, start_merge_step
- Click "Generate"

**Sources:** [README.md:23-36]()

---

## Next Steps

For detailed information on specific aspects of FastComposer:

- **Installation and setup**: [Getting Started](#2)
- **Understanding the model architecture**: [Core Architecture](#3)
- **Training your own model**: [Training](#4)
- **Generating images**: [Inference & Generation](#5)
- **Using the interfaces**: [User Interfaces](#6)
- **Configuration options**: [Configuration System](#7)
- **Evaluation and metrics**: [Evaluation](#8)
- **Example use cases**: [Examples & Use Cases](#9)

**Sources:** [README.md:1-87]()

---

