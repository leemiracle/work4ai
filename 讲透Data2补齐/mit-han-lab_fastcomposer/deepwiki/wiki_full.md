# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides instructions for installing FastComposer, setting up the development environment, downloading pretrained models, and running your first image generation. This covers the initial setup process from a fresh system to a working installation capable of generating multi-subject images.

For detailed information about training the model, see [Training](#4). For comprehensive inference parameters and configuration options, see [Inference & Generation](#5) and [Configuration System](#7). For production deployment using the containerized API, see [Cog API Interface](#6.2).

## Prerequisites

Before installing FastComposer, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| **Operating System** | Linux (Ubuntu recommended) or macOS |
| **Python Version** | Python 3.10 |
| **GPU** | NVIDIA GPU with CUDA support (CUDA 11.6+) |
| **VRAM** | Minimum 12GB for inference, 24GB+ recommended for training |
| **Storage** | ~10GB for models and dependencies |
| **Package Manager** | Conda (Anaconda or Miniconda) |

**Sources:** [README.md:15-21](), [cog.yaml:4-7]()

## Environment Setup

### Creating the Conda Environment

FastComposer requires a dedicated Python environment with specific dependency versions. Create and activate the environment using:

```bash
conda create -n fastcomposer python
conda activate fastcomposer
```

### Installing Core Dependencies

Install PyTorch and related libraries first, ensuring CUDA support is enabled:

```bash
pip install torch torchvision torchaudio
```

### Installing FastComposer Dependencies

Install the required packages with specific version constraints to ensure compatibility:

```bash
pip install transformers==4.25.1 accelerate datasets evaluate diffusers==0.16.1 xformers triton scipy clip gradio facenet-pytorch
```

**Key dependencies:**
- `transformers==4.25.1`: Provides CLIP text encoders and tokenizers
- `diffusers==0.16.1`: Stable Diffusion UNet and pipeline components
- `xformers`: Memory-efficient attention implementations
- `accelerate`: Distributed training utilities
- `gradio`: Web interface framework
- `facenet-pytorch`: Face detection for preprocessing

### Installing FastComposer Package

Install the FastComposer package itself from the repository root:

```bash
python setup.py install
```

This installs the `fastcomposer` package defined in [setup.py:1-6](), making core modules like `FastComposerModel` and data loading utilities accessible system-wide.

**Sources:** [README.md:15-21](), [setup.py:1-6]()

---

### Setup Workflow

```mermaid
graph TB
    START["System with<br/>Python 3.10 + CUDA"]
    
    CONDA_CREATE["conda create -n fastcomposer python"]
    CONDA_ACTIVATE["conda activate fastcomposer"]
    
    TORCH["pip install torch torchvision torchaudio"]
    
    DEPS["pip install transformers==4.25.1<br/>accelerate datasets evaluate<br/>diffusers==0.16.1 xformers<br/>triton scipy clip gradio<br/>facenet-pytorch"]
    
    SETUP["python setup.py install"]
    
    VERIFY["Verify installation:<br/>import fastcomposer"]
    
    START --> CONDA_CREATE
    CONDA_CREATE --> CONDA_ACTIVATE
    CONDA_ACTIVATE --> TORCH
    TORCH --> DEPS
    DEPS --> SETUP
    SETUP --> VERIFY
    
    VERIFY --> READY["Environment Ready"]
```

**Sources:** [README.md:15-21](), [setup.py:1-6]()

## Model Download

FastComposer requires a pretrained model checkpoint containing the trained weights for the text encoder, image encoder, postfuse module, and UNet components.

### Creating Model Directory

Create the directory structure for storing model files:

```bash
mkdir -p model/fastcomposer
cd model/fastcomposer
```

### Downloading Pretrained Checkpoint

Download the official pretrained checkpoint from HuggingFace Hub:

```bash
wget https://huggingface.co/mit-han-lab/fastcomposer/resolve/main/pytorch_model.bin
```

The `pytorch_model.bin` file contains the complete model state dictionary including:
- FastComposerTextEncoder weights
- FastComposerCLIPImageEncoder weights  
- FastComposerPostfuseModule weights
- Modified UNet2DConditionModel weights
- Special token embeddings for `<|image|>` placeholders

**Model Specification:**
- **File Size:** ~5GB
- **Format:** PyTorch state dictionary (`.bin`)
- **Location:** `model/fastcomposer/pytorch_model.bin`
- **HuggingFace Hub:** `mit-han-lab/fastcomposer`

**Sources:** [README.md:24-28]()

---

### Model Download and Storage Architecture

```mermaid
graph LR
    subgraph "HuggingFace Hub"
        HF_REPO["mit-han-lab/fastcomposer<br/>repository"]
        CHECKPOINT["pytorch_model.bin<br/>5GB state dict"]
    end
    
    subgraph "Local Storage"
        MODEL_DIR["model/fastcomposer/"]
        LOCAL_CKPT["pytorch_model.bin"]
    end
    
    subgraph "FastComposer Components"
        TEXT_ENC["FastComposerTextEncoder"]
        IMG_ENC["FastComposerCLIPImageEncoder"]
        POSTFUSE["FastComposerPostfuseModule"]
        UNET["UNet2DConditionModel"]
    end
    
    HF_REPO --> CHECKPOINT
    CHECKPOINT -->|"wget download"| MODEL_DIR
    MODEL_DIR --> LOCAL_CKPT
    
    LOCAL_CKPT -->|"load_state_dict"| TEXT_ENC
    LOCAL_CKPT -->|"load_state_dict"| IMG_ENC
    LOCAL_CKPT -->|"load_state_dict"| POSTFUSE
    LOCAL_CKPT -->|"load_state_dict"| UNET
```

**Sources:** [README.md:24-28]()

## Directory Structure

After completing the setup and model download, your FastComposer directory should have the following structure:

```
fastcomposer/
├── fastcomposer/           # Core package modules
│   ├── model.py           # FastComposerModel class
│   ├── pipeline.py        # StableDiffusionFastCompposerPipeline
│   ├── data.py            # Dataset classes
│   ├── train.py           # Training script
│   └── inference.py       # Inference script
├── demo/                  # Demo interfaces
│   ├── run_gradio.py      # Gradio web interface
│   └── pipeline.py        # Model conversion utilities
├── scripts/               # Shell scripts
│   ├── run_training.sh    # Training launcher
│   └── run_inference.sh   # Inference launcher
├── evaluation/            # Evaluation scripts
│   └── single_object/     
│       ├── run.py         # Evaluation runner
│       └── single_object_evaluation.py
├── model/                 # Downloaded models (created during setup)
│   └── fastcomposer/
│       └── pytorch_model.bin  # Pretrained checkpoint
├── data/                  # Training/evaluation data (optional)
├── setup.py              # Package installation
├── cog.yaml              # Cog container configuration
└── README.md             # Documentation
```

**Key directories:**
- `fastcomposer/`: Core Python package with model and pipeline implementations
- `model/fastcomposer/`: Storage location for downloaded model checkpoints
- `demo/`: User-facing interfaces (Gradio web UI)
- `scripts/`: Shell scripts for common operations
- `evaluation/`: Evaluation and testing utilities

**Sources:** [README.md:1-87](), [setup.py:1-6](), [.gitignore:4]()

## Quick Start Guide

Once the environment is set up and the model is downloaded, you can immediately start generating images using one of three approaches.

### Option 1: Gradio Web Demo (Recommended for First-Time Users)

The Gradio demo provides an interactive web interface for exploring FastComposer's capabilities. Launch the demo server:

```bash
python demo/run_gradio.py \
    --finetuned_model_path model/fastcomposer/pytorch_model.bin \
    --mixed_precision "fp16"
```

**Parameters:**
- `--finetuned_model_path`: Path to the downloaded `pytorch_model.bin` checkpoint
- `--mixed_precision`: Use `"fp16"` for faster inference with lower memory usage

The server will start on `http://0.0.0.0:8080`. Open this URL in your browser to access the interface where you can:
1. Upload reference images for subjects
2. Enter text prompts with `<|image|>` tokens as placeholders
3. Adjust generation parameters (guidance scale, merge step, alpha)
4. Generate and download images

For detailed documentation of the Gradio interface, see [Gradio Web Demo](#6.1).

**Sources:** [README.md:30-36]()

### Option 2: Command-Line Inference

For batch generation or scripted workflows, use the inference shell script:

```bash
bash scripts/run_inference.sh
```

This script executes [fastcomposer/inference.py]() with preconfigured parameters. You can modify the script to customize:
- Input prompts and reference images
- Output directories
- Generation parameters (num_images, guidance_scale, etc.)
- CUDA device selection

For comprehensive inference configuration options, see [Running Inference](#5.2) and [Generation Parameters](#5.3).

**Sources:** [README.md:39-42]()

### Option 3: Python API (Programmatic Access)

For integration into Python applications, load the model and pipeline directly:

```python
from demo.pipeline import convert_model_to_pipeline

# Convert checkpoint to pipeline
pipe = convert_model_to_pipeline(
    finetuned_model_path="model/fastcomposer/pytorch_model.bin",
    mixed_precision="fp16"
)

# Generate image
output = pipe(
    prompt="a photo of <|image|> person",
    reference_images=[reference_image_tensor],
    num_inference_steps=50,
    guidance_scale=5.0
)

generated_image = output.images[0]
```

The `convert_model_to_pipeline` function from [demo/pipeline.py]() loads the checkpoint and returns a `StableDiffusionFastCompposerPipeline` instance ready for generation. See [Pipeline System](#3.2) for architectural details.

**Sources:** [README.md:30-42]()

---

### Quick Start Execution Paths

```mermaid
graph TB
    USER["User Ready to Generate"]
    
    subgraph "Path 1: Interactive Web UI"
        GRADIO_CMD["python demo/run_gradio.py<br/>--finetuned_model_path<br/>--mixed_precision fp16"]
        GRADIO_SERVER["Gradio Server<br/>http://0.0.0.0:8080"]
        BROWSER["Web Browser Interface"]
        UPLOAD["Upload reference images<br/>Enter prompt"]
        GEN1["Generate images<br/>with delayed conditioning"]
    end
    
    subgraph "Path 2: Command-Line Batch"
        BASH_CMD["bash scripts/run_inference.sh"]
        INF_PY["fastcomposer/inference.py<br/>parse_args"]
        PIPELINE["StableDiffusionFastCompposerPipeline"]
        GEN2["Generate images<br/>save to output_dir"]
    end
    
    subgraph "Path 3: Python API"
        IMPORT["from demo.pipeline import<br/>convert_model_to_pipeline"]
        PIPE_LOAD["pipe = convert_model_to_pipeline"]
        PIPE_CALL["pipe(prompt, reference_images)"]
        GEN3["Return generated images"]
    end
    
    subgraph "Shared Components"
        MODEL_BIN["model/fastcomposer/<br/>pytorch_model.bin"]
        FCMODEL["FastComposerModel"]
        UNET_VAE["UNet + VAE denoising"]
    end
    
    USER -->|"Interactive exploration"| GRADIO_CMD
    USER -->|"Batch generation"| BASH_CMD
    USER -->|"Programmatic use"| IMPORT
    
    GRADIO_CMD --> GRADIO_SERVER
    GRADIO_SERVER --> BROWSER
    BROWSER --> UPLOAD
    UPLOAD --> GEN1
    
    BASH_CMD --> INF_PY
    INF_PY --> PIPELINE
    PIPELINE --> GEN2
    
    IMPORT --> PIPE_LOAD
    PIPE_LOAD --> PIPE_CALL
    PIPE_CALL --> GEN3
    
    GEN1 --> MODEL_BIN
    GEN2 --> MODEL_BIN
    GEN3 --> MODEL_BIN
    
    MODEL_BIN --> FCMODEL
    FCMODEL --> UNET_VAE
```

**Sources:** [README.md:30-42]()

## Verification

To verify your installation is complete and functional, run a simple test:

```python
# Activate the environment
conda activate fastcomposer

# Launch Python and test imports
python -c "import fastcomposer; import diffusers; import transformers; print('Installation successful!')"
```

If the command executes without errors, your environment is correctly configured.

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| **Import errors for `fastcomposer` module** | Ensure `python setup.py install` completed successfully |
| **CUDA out of memory during inference** | Use `--mixed_precision "fp16"` flag to reduce memory usage |
| **Missing model checkpoint error** | Verify `model/fastcomposer/pytorch_model.bin` exists and is ~5GB |
| **Gradio port already in use** | Change port with `--port` argument to `run_gradio.py` |
| **Incompatible dependency versions** | Use exact versions specified: `transformers==4.25.1`, `diffusers==0.16.1` |

**Sources:** [README.md:15-21](), [setup.py:1-6](), [cog.yaml:4-15]()

## Next Steps

After completing the setup, you can:

1. **Explore the Gradio demo** to understand FastComposer's capabilities interactively. See [Gradio Web Demo](#6.1).

2. **Generate images with your own subjects** using the command-line inference. See [Running Inference](#5.2).

3. **Fine-tune the model on custom data** if you have domain-specific images. See [Training](#4) and [Data Preparation](#4.2).

4. **Deploy as a production API** using the Cog containerized interface. See [Cog API Interface](#6.2).

5. **Evaluate model performance** on test datasets. See [Running Evaluations](#8.1).

For detailed architectural understanding of how FastComposer works, see [Core Architecture](#3) and [FastComposerModel](#3.1).

**Sources:** [README.md:1-87]()

---

### Setup Completion Checklist

```mermaid
graph TB
    START["Start Installation"]
    
    CHECK1{"Conda environment<br/>created and activated?"}
    CHECK2{"PyTorch + dependencies<br/>installed?"}
    CHECK3{"FastComposer package<br/>installed?"}
    CHECK4{"Model checkpoint<br/>downloaded?"}
    CHECK5{"Import test<br/>passes?"}
    
    FIX1["Run conda create + activate"]
    FIX2["Run pip install commands"]
    FIX3["Run python setup.py install"]
    FIX4["Run wget for pytorch_model.bin"]
    FIX5["Check error messages"]
    
    READY["Ready to Generate Images"]
    
    START --> CHECK1
    CHECK1 -->|No| FIX1
    FIX1 --> CHECK1
    CHECK1 -->|Yes| CHECK2
    
    CHECK2 -->|No| FIX2
    FIX2 --> CHECK2
    CHECK2 -->|Yes| CHECK3
    
    CHECK3 -->|No| FIX3
    FIX3 --> CHECK3
    CHECK3 -->|Yes| CHECK4
    
    CHECK4 -->|No| FIX4
    FIX4 --> CHECK4
    CHECK4 -->|Yes| CHECK5
    
    CHECK5 -->|No| FIX5
    FIX5 --> CHECK5
    CHECK5 -->|Yes| READY
```

**Sources:** [README.md:15-42]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/model.py](fastcomposer/model.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

This document provides an overview of FastComposer's core architectural components and their interactions. It covers the major building blocks that enable tuning-free multi-subject image generation, including the model structure, encoding mechanisms, and the fusion strategy that combines text and image information.

For detailed implementation of the model components, see [FastComposerModel](#3.1). For the inference pipeline and delayed conditioning mechanism, see [Pipeline System](#3.2). For data preprocessing and tokenization, see [Data Processing](#3.3).

## System Overview

FastComposer extends Stable Diffusion with custom components that enable personalized, multi-subject image generation without fine-tuning. The architecture consists of three major subsystems:

1. **Encoding Layer** - Processes text prompts and reference images into embeddings
2. **Fusion Layer** - Combines text and image embeddings at special token positions
3. **Generation Layer** - Denoises latents conditioned on fused embeddings

The system operates in two modes: **training** (fine-tunes components with localization supervision) and **inference** (generates images using delayed conditioning).

### Component Hierarchy

```mermaid
graph TB
    subgraph Orchestrators["System Orchestrators"]
        FCM["FastComposerModel<br/>(Training)"]
        PIPE["StableDiffusionFastCompposerPipeline<br/>(Inference)"]
    end
    
    subgraph Encoding["Encoding Components"]
        TE["FastComposerTextEncoder<br/>model.py:191-278"]
        IE["FastComposerCLIPImageEncoder<br/>model.py:45-91"]
    end
    
    subgraph Fusion["Fusion Component"]
        PF["FastComposerPostfuseModule<br/>model.py:163-188"]
    end
    
    subgraph Generation["Generation Components"]
        UNET["UNet2DConditionModel<br/>(from diffusers)"]
        VAE["AutoencoderKL<br/>(from diffusers)"]
    end
    
    subgraph Training["Training Enhancements"]
        ATTN["Cross-Attention Capture<br/>model.py:280-322"]
        LOC["BalancedL1Loss<br/>model.py:325-348"]
    end
    
    FCM --> TE
    FCM --> IE
    FCM --> PF
    FCM --> UNET
    FCM --> VAE
    FCM --> ATTN
    FCM --> LOC
    
    PIPE --> TE
    PIPE --> IE
    PIPE --> PF
    PIPE --> UNET
    PIPE --> VAE
    
    TE --> PF
    IE --> PF
    PF --> UNET
    UNET --> VAE
    
    ATTN --> LOC
```

**Sources:** [fastcomposer/model.py:418-494](), [fastcomposer/pipeline.py:16-46]()

## Core Components

### FastComposerModel

The `FastComposerModel` class serves as the primary orchestrator during training. It owns and coordinates all model components:

| Component | Type | Role |
|-----------|------|------|
| `text_encoder` | `FastComposerTextEncoder` | Encodes text prompts to embeddings |
| `image_encoder` | `FastComposerCLIPImageEncoder` | Extracts visual features from reference images |
| `postfuse_module` | `FastComposerPostfuseModule` | Fuses text and image embeddings |
| `unet` | `UNet2DConditionModel` | Denoises latents with cross-attention |
| `vae` | `AutoencoderKL` | Encodes/decodes between pixel and latent space |

The model is instantiated from pretrained Stable Diffusion components via `FastComposerModel.from_pretrained(args)`, which loads the base models and wraps the text encoder and image encoder with FastComposer-specific functionality.

**Sources:** [fastcomposer/model.py:418-478]()

### FastComposerTextEncoder

A modified CLIP text encoder that outputs text embeddings without performing object fusion. The fusion is delegated to the `PostfuseModule`. The encoder inherits from `CLIPPreTrainedModel` and wraps the CLIP text transformer:

```mermaid
graph LR
    IDS["input_ids<br/>(token indices)"] --> EMB["embeddings layer"]
    EMB --> ENC["CLIP encoder<br/>(12 transformer layers)"]
    ENC --> NORM["final_layer_norm"]
    NORM --> HS["hidden_states<br/>(sequence embeddings)"]
    NORM --> POOL["pooled_output<br/>(EOS token)"]
```

The encoder produces sequence-level embeddings that preserve positional information for token-level fusion.

**Sources:** [fastcomposer/model.py:191-278]()

### FastComposerCLIPImageEncoder

Extracts visual features from reference subject images using CLIP's vision model:

```mermaid
graph LR
    PIX["object_pixel_values<br/>(b, num_objects, 3, h, w)"] --> RESIZE["Resize to 224x224<br/>(if needed)"]
    RESIZE --> NORM["Vision normalization<br/>CLIP statistics"]
    NORM --> VM["vision_model<br/>CLIP ViT-L/14"]
    VM --> PROJ["visual_projection"]
    PROJ --> EMB["object_embeds<br/>(b, num_objects, 1, 768)"]
```

The encoder processes multiple reference images in batch, producing one embedding per subject.

**Sources:** [fastcomposer/model.py:45-91]()

### FastComposerPostfuseModule

The core innovation that fuses text and image embeddings at special token positions marked by `<|image|>` placeholders:

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        TE_OUT["text_embeds<br/>(b, seq_len, 768)"]
        OE["object_embeds<br/>(b, num_objects, 1, 768)"]
        MASK["image_token_mask<br/>(boolean mask)"]
    end
    
    subgraph FusionLogic["Fusion Logic"]
        EXT["Extract embeddings<br/>at masked positions"]
        CAT["Concatenate<br/>text + object features"]
        MLP1["mlp1<br/>(1536 -> 768)"]
        ADD["Add residual<br/>(text embedding)"]
        MLP2["mlp2<br/>(768 -> 768, residual)"]
        LN["layer_norm"]
    end
    
    subgraph Output["Output"]
        FUSED["fused_embeds<br/>(b, seq_len, 768)"]
    end
    
    TE_OUT --> EXT
    MASK --> EXT
    OE --> CAT
    EXT --> CAT
    CAT --> MLP1
    MLP1 --> ADD
    TE_OUT --> ADD
    ADD --> MLP2
    MLP2 --> LN
    LN --> FUSED
```

The module performs element-wise fusion at specific token positions rather than replacing tokens entirely, preserving contextual information from the text encoder.

**Sources:** [fastcomposer/model.py:163-188](), [fastcomposer/model.py:128-160]()

## Training Architecture

During training, the model processes batches with multiple subjects and uses localization supervision:

```mermaid
graph TB
    subgraph Input["Training Batch"]
        PIX["pixel_values<br/>(target images)"]
        TXT["input_ids<br/>(tokenized prompts)"]
        OBJ["object_pixel_values<br/>(reference subjects)"]
        SEG["object_segmaps<br/>(localization masks)"]
    end
    
    subgraph Forward["Forward Pass"]
        VAE_ENC["VAE Encoder<br/>pixel -> latent"]
        NOISE["Add noise<br/>at timestep t"]
        IMG_ENC["Image Encoder<br/>extract object features"]
        TXT_ENC["Text Encoder<br/>tokenize & embed"]
        FUSE["PostFuse<br/>merge features"]
        UNET_FWD["UNet Forward<br/>predict noise"]
    end
    
    subgraph Loss["Loss Computation"]
        MSE["MSE Loss<br/>(predicted vs target noise)"]
        ATTN_MAP["Extract cross-attention<br/>from UNet layers"]
        BAL_L1["BalancedL1Loss<br/>(attention vs segmaps)"]
        TOTAL["Total Loss<br/>denoise + λ * localization"]
    end
    
    PIX --> VAE_ENC
    VAE_ENC --> NOISE
    OBJ --> IMG_ENC
    TXT --> TXT_ENC
    IMG_ENC --> FUSE
    TXT_ENC --> FUSE
    FUSE --> UNET_FWD
    NOISE --> UNET_FWD
    
    UNET_FWD --> MSE
    UNET_FWD --> ATTN_MAP
    ATTN_MAP --> BAL_L1
    SEG --> BAL_L1
    MSE --> TOTAL
    BAL_L1 --> TOTAL
```

### Object Localization Supervision

The localization loss encourages cross-attention maps to focus on correct spatial regions:

| Component | Purpose | Location |
|-----------|---------|----------|
| `unet_store_cross_attention_scores` | Intercepts attention computations | [model.py:280-322]() |
| `BalancedL1Loss` | Computes balanced foreground/background loss | [model.py:325-348]() |
| `get_object_localization_loss` | Aggregates loss across UNet layers | [model.py:401-415]() |

The loss is computed as: `loss = Σ(attention × background) / |background| - Σ(attention × object) / |object|`, encouraging attention to concentrate on object regions and avoid background.

**Sources:** [fastcomposer/model.py:496-584](), [fastcomposer/model.py:280-416]()

## Inference Architecture

During inference, the `StableDiffusionFastCompposerPipeline` orchestrates generation with delayed conditioning:

```mermaid
graph TB
    subgraph InputPrep["Input Preparation"]
        PROMPT["Text prompt with<br/>&lt;|image|&gt; tokens"]
        REF["Reference images"]
        TOK["Tokenize & extract<br/>image token positions"]
        ENC_IMG["Encode reference<br/>images"]
        ENC_TXT_ONLY["Encode text-only<br/>version (no img)"]
        ENC_AUG["Encode augmented<br/>version (with img)"]
    end
    
    subgraph Denoising["Denoising Loop"]
        INIT["Initialize latents<br/>(random noise)"]
        STEP["Current step i"]
        CHECK{"i <= α * num_steps?"}
        TEXT_ONLY["Use text-only<br/>conditioning"]
        FULL_COND["Use augmented<br/>conditioning"]
        UNET_PRED["UNet prediction"]
        SCHED["Scheduler step<br/>update latents"]
        NEXT{"More steps?"}
    end
    
    subgraph Output["Output Generation"]
        VAE_DEC["VAE Decoder"]
        IMG_OUT["Generated image"]
    end
    
    PROMPT --> TOK
    REF --> ENC_IMG
    PROMPT --> ENC_TXT_ONLY
    TOK --> ENC_AUG
    ENC_IMG --> ENC_AUG
    
    ENC_TXT_ONLY --> INIT
    ENC_AUG --> INIT
    INIT --> STEP
    STEP --> CHECK
    CHECK -->|"Yes (early steps)"| TEXT_ONLY
    CHECK -->|"No (late steps)"| FULL_COND
    TEXT_ONLY --> UNET_PRED
    FULL_COND --> UNET_PRED
    UNET_PRED --> SCHED
    SCHED --> NEXT
    NEXT -->|Yes| STEP
    NEXT -->|No| VAE_DEC
    VAE_DEC --> IMG_OUT
```

### Delayed Conditioning Strategy

The `alpha_` parameter (default 0.7) controls when subject conditioning begins:

- **Steps 0 to (1-α) × num_steps**: Text-only conditioning establishes layout and composition
- **Steps (1-α) × num_steps to num_steps**: Full text+image conditioning preserves subject identity

This two-phase approach prevents subject overfitting while maintaining editability.

**Sources:** [fastcomposer/pipeline.py:112-371](), [fastcomposer/pipeline.py:282-307]()

## Token Masking and Embedding Injection

FastComposer uses special tokens to mark where subject embeddings should be injected:

```mermaid
graph LR
    subgraph Tokenization["Special Tokenization"]
        RAW["'a dog and a cat'"]
        MARKED["'a dog <|image|> and a cat <|image|>'"]
        CLEAN["Clean: [a, dog, and, a, cat]"]
        MASK["Mask: [F, T, F, F, T]"]
    end
    
    subgraph Embedding["Embedding Process"]
        TXT_EMB["Text embeddings<br/>(CLIP encoder)"]
        OBJ_EMB["Object embeddings<br/>(Image encoder)"]
        SCATTER["Fuse at mask=True<br/>positions"]
        FINAL["Final embeddings"]
    end
    
    RAW --> MARKED
    MARKED --> CLEAN
    MARKED --> MASK
    CLEAN --> TXT_EMB
    OBJ_EMB --> SCATTER
    TXT_EMB --> SCATTER
    MASK --> SCATTER
    SCATTER --> FINAL
```

The tokenizer (defined by `special_tokenizer` with `image_token_id`) identifies `<|image|>` tokens and creates a boolean mask marking the preceding token positions where object embeddings should be fused.

**Sources:** [fastcomposer/pipeline.py:49-80](), [fastcomposer/model.py:94-125]()

## Model Conversion Flow

The system supports conversion between training and inference representations:

| Method | Direction | Purpose |
|--------|-----------|---------|
| `FastComposerModel.to_pipeline()` | Model → Pipeline | Wraps trained model for inference |
| `convert_model_to_pipeline()` | Checkpoint → Pipeline | Loads saved weights into pipeline |

The conversion process transfers the following components:
- Text encoder (with learned parameters)
- Image encoder (with learned parameters)
- PostFuse module (learned fusion weights)
- UNet (with potential LoRA adapters)
- VAE (typically frozen)

**Sources:** [fastcomposer/model.py:479-494]()

## Parameter Efficiency: LoRA Integration

FastComposer supports Low-Rank Adaptation (LoRA) for parameter-efficient training. While not implemented in the core model classes, the training system can inject LoRA adapters into:

- Text encoder attention layers
- Image encoder (specific layers configurable)
- UNet cross-attention layers

This reduces trainable parameters from ~860M to ~2-10M, enabling faster training and reduced storage requirements.

**Sources:** Based on training configuration (see [Training Configuration](#4.4) for details)

## Summary

FastComposer's architecture extends Stable Diffusion with three key innovations:

1. **Dual Encoding**: Separate pathways for text (CLIP text encoder) and images (CLIP vision encoder)
2. **Position-Aware Fusion**: PostFuse module merges features at specific token positions using MLPs
3. **Delayed Conditioning**: Two-phase inference separates layout generation from identity preservation

The modular design allows independent training of components, with optional LoRA for efficiency and localization loss for spatial accuracy. The system maintains compatibility with Stable Diffusion's pipeline interface while adding multi-subject capabilities.

---

# Page: FastComposerModel

# FastComposerModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/model.py](fastcomposer/model.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the `FastComposerModel` class and its constituent components defined in [fastcomposer/model.py](). The `FastComposerModel` orchestrates the core architecture that enables tuning-free multi-subject image generation through text-image fusion mechanisms.

This page covers:
- The `FastComposerModel` orchestrator and its component encoders
- Text and image encoding with object embedding fusion
- The `FastComposerPostfuseModule` for feature integration
- Object localization supervision mechanisms
- Model initialization and forward pass logic

For information about how the model is used in the training loop, see [Training Pipeline](#4.1). For inference usage including delayed conditioning, see [Pipeline System](#3.2) and [Inference Pipeline](#5.1).

**Sources:** [fastcomposer/model.py:1-585](), [README.md:1-88]()

---

## Model Architecture Overview

The `FastComposerModel` integrates multiple specialized components to enable subject-driven image generation. The architecture builds on Stable Diffusion by augmenting text conditioning with visual subject embeddings at specific token positions marked by `<|image|>` tokens.

### Component Hierarchy

```mermaid
graph TB
    FastComposerModel["FastComposerModel<br/>(model.py:418-584)"]
    
    subgraph "Encoding Components"
        TextEncoder["FastComposerTextEncoder<br/>(model.py:191-278)"]
        ImageEncoder["FastComposerCLIPImageEncoder<br/>(model.py:45-92)"]
        PostfuseModule["FastComposerPostfuseModule<br/>(model.py:163-189)"]
    end
    
    subgraph "Generation Components"
        UNet["UNet2DConditionModel<br/>(from diffusers)"]
        VAE["AutoencoderKL<br/>(from diffusers)"]
    end
    
    subgraph "Supporting Modules"
        MLP["MLP<br/>(model.py:23-43)"]
        ScatterFn["scatter_object_embeddings<br/>(model.py:94-126)"]
        FuseFn["fuse_object_embeddings<br/>(model.py:128-161)"]
    end
    
    subgraph "Training Enhancement"
        AttnTracker["unet_store_cross_attention_scores<br/>(model.py:280-322)"]
        LocLoss["BalancedL1Loss<br/>(model.py:325-349)"]
        GetLocLoss["get_object_localization_loss<br/>(model.py:401-416)"]
    end
    
    FastComposerModel --> TextEncoder
    FastComposerModel --> ImageEncoder
    FastComposerModel --> PostfuseModule
    FastComposerModel --> UNet
    FastComposerModel --> VAE
    
    PostfuseModule --> MLP
    PostfuseModule --> FuseFn
    
    FastComposerModel -.training.-> AttnTracker
    FastComposerModel -.training.-> LocLoss
    FastComposerModel -.training.-> GetLocLoss
    
    UNet --> AttnTracker
```

**Architecture Pattern:** The model follows a multi-stage encoding-fusion-generation pattern where text and image embeddings are encoded separately, fused at token positions, further processed through a postfuse module, and finally fed to the UNet for denoising.

**Sources:** [fastcomposer/model.py:418-494]()

---

## Core Components

### FastComposerModel

The `FastComposerModel` class serves as the main orchestrator that combines all components and manages the forward pass during training.

#### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text_encoder` | `FastComposerTextEncoder` | Modified CLIP text encoder |
| `image_encoder` | `FastComposerCLIPImageEncoder` | CLIP vision encoder |
| `vae` | `AutoencoderKL` | Variational autoencoder for latent space |
| `unet` | `UNet2DConditionModel` | Denoising UNet |
| `args` | Various | Configuration object with model settings |

#### Key Configuration Flags

From the constructor at [fastcomposer/model.py:419-448]():

| Attribute | Source | Purpose |
|-----------|--------|---------|
| `object_localization` | `args.object_localization` | Enable localization supervision |
| `object_localization_weight` | `args.object_localization_weight` | Weight for localization loss |
| `localization_layers` | `args.localization_layers` | Number of UNet layers to supervise |
| `mask_loss` | `args.mask_loss` | Enable masked loss computation |
| `mask_loss_prob` | `args.mask_loss_prob` | Probability of applying mask loss |

#### Static Factory Method

The `from_pretrained()` method at [fastcomposer/model.py:458-477]() loads all components from pretrained checkpoints:

```python
@staticmethod
def from_pretrained(args):
    text_encoder = FastComposerTextEncoder.from_pretrained(
        args.pretrained_model_name_or_path,
        subfolder="text_encoder",
        revision=args.revision,
    )
    vae = AutoencoderKL.from_pretrained(...)
    unet = UNet2DConditionModel.from_pretrained(...)
    image_encoder = FastComposerCLIPImageEncoder.from_pretrained(
        args.image_encoder_name_or_path,
    )
    return FastComposerModel(text_encoder, image_encoder, vae, unet, args)
```

**Sources:** [fastcomposer/model.py:418-477]()

---

### FastComposerTextEncoder

A modified CLIP text encoder that supports object embedding injection at specific token positions. This component is based on `CLIPTextModel` but with custom forward pass logic.

#### Architecture

```mermaid
graph LR
    InputIDs["input_ids<br/>Token IDs"]
    Embeddings["embeddings<br/>(CLIPTextEmbeddings)"]
    Encoder["encoder<br/>(CLIPEncoder)"]
    LayerNorm["final_layer_norm<br/>(LayerNorm)"]
    Pooling["Pooling<br/>(argmax + index)"]
    
    InputIDs --> Embeddings
    Embeddings --> Encoder
    Encoder --> LayerNorm
    LayerNorm --> Pooling
    
    ObjectEmbeds["object_embeds<br/>(from image encoder)"]
    ImageTokenMask["image_token_mask<br/>(boolean mask)"]
    
    ObjectEmbeds -.fusion.-> Encoder
    ImageTokenMask -.fusion.-> Encoder
```

#### Forward Pass Signature

From [fastcomposer/model.py:207-217]():

```python
def forward(
    self,
    input_ids,
    image_token_mask=None,      # Boolean mask for <|image|> token positions
    object_embeds=None,         # (batch, max_objects, 1, embed_dim)
    num_objects=None,           # (batch,) actual number of objects per sample
    attention_mask=None,
    output_attentions=None,
    output_hidden_states=None,
    return_dict=None,
)
```

**Key Innovation:** Unlike standard CLIP text encoders, this encoder does not directly inject object embeddings at this stage. The embeddings are passed through but actual fusion happens in the `FastComposerPostfuseModule`. The text encoder produces standard text embeddings that will be fused later.

#### Output Structure

Returns `BaseModelOutputWithPooling` with:
- `last_hidden_state`: Shape `(batch_size, sequence_length, hidden_size)`
- `pooler_output`: EOT token embedding for compatibility
- `hidden_states` and `attentions` if requested

**Sources:** [fastcomposer/model.py:191-278]()

---

### FastComposerCLIPImageEncoder

Extracts visual embeddings from reference subject images using CLIP's vision model.

#### Component Structure

```mermaid
graph TB
    Input["object_pixel_values<br/>(B, num_objects, C, H, W)"]
    
    Reshape["Reshape<br/>(B*num_objects, C, H, W)"]
    
    Interpolate["F.interpolate<br/>to image_size x image_size"]
    
    Normalize["vision_processor<br/>Normalize(CLIP stats)"]
    
    VisionModel["vision_model<br/>(CLIPVisionModel)"]
    
    Projection["visual_projection<br/>(Linear layer)"]
    
    ReshapeOut["Reshape<br/>(B, num_objects, 1, embed_dim)"]
    
    Input --> Reshape
    Reshape --> Interpolate
    Interpolate --> Normalize
    Normalize --> VisionModel
    VisionModel --> Projection
    Projection --> ReshapeOut
```

#### Implementation Details

At [fastcomposer/model.py:76-91]():

1. **Batch Processing:** Flattens batch and object dimensions for efficient parallel processing
2. **Resize:** Interpolates images to `self.image_size` (typically 224x224) using bilinear interpolation with antialiasing
3. **Normalization:** Applies CLIP-specific normalization with mean `(0.48145466, 0.4578275, 0.40821073)` and std `(0.26862954, 0.26130258, 0.27577711)`
4. **Vision Encoding:** Extracts `vision_model(...)[1]` which is the pooled output
5. **Projection:** Projects to text embedding space using `visual_projection` linear layer
6. **Reshape:** Returns `(batch, num_objects, 1, embed_dim)` where the `1` dimension represents a single token per object

#### Factory Method

At [fastcomposer/model.py:46-61](), loads from a pretrained CLIP model:

```python
@staticmethod
def from_pretrained(global_model_name_or_path):
    model = CLIPModel.from_pretrained(global_model_name_or_path)
    vision_model = model.vision_model
    visual_projection = model.visual_projection
    vision_processor = T.Normalize(...)  # CLIP statistics
    return FastComposerCLIPImageEncoder(...)
```

**Sources:** [fastcomposer/model.py:45-92]()

---

### FastComposerPostfuseModule

The postfuse module performs the critical fusion of text and object embeddings after initial text encoding. This is where visual subject information is actually integrated into the text conditioning.

#### Architecture

```mermaid
graph TB
    TextEmbeds["text_embeds<br/>(B, seq_len, embed_dim)"]
    ObjectEmbeds["object_embeds<br/>(B, max_objects, 1, embed_dim)"]
    ImageTokenMask["image_token_mask<br/>(boolean mask)"]
    
    Concat["Concatenate<br/>at image token positions<br/>[text, object] -> 2*embed_dim"]
    
    MLP1["mlp1<br/>MLP(2*embed_dim -> embed_dim)<br/>use_residual=False"]
    
    Residual1["Add residual<br/>+ text_embeds"]
    
    MLP2["mlp2<br/>MLP(embed_dim -> embed_dim)<br/>use_residual=True"]
    
    LayerNorm["layer_norm<br/>LayerNorm(embed_dim)"]
    
    Output["fused_embeds<br/>(B, seq_len, embed_dim)"]
    
    TextEmbeds --> Concat
    ObjectEmbeds --> Concat
    ImageTokenMask --> Concat
    
    Concat --> MLP1
    MLP1 --> Residual1
    TextEmbeds -.residual.-> Residual1
    Residual1 --> MLP2
    MLP2 --> LayerNorm
    LayerNorm --> Output
```

#### Fusion Process

The `fuse_fn` method at [fastcomposer/model.py:170-175]() implements the fusion:

1. **Concatenation:** Concatenates text and object embeddings at image token positions: `[text_embeds, object_embeds]` → `2*embed_dim`
2. **First MLP:** Projects concatenated features back to `embed_dim` without residual
3. **First Residual:** Adds original text embeddings to preserve text information
4. **Second MLP:** Further processes with residual connection inside
5. **Layer Normalization:** Normalizes final output

#### Forward Pass

At [fastcomposer/model.py:177-188](), calls `fuse_object_embeddings()` helper with the custom `fuse_fn`:

```python
def forward(self, text_embeds, object_embeds, image_token_mask, num_objects):
    text_object_embeds = fuse_object_embeddings(
        text_embeds, 
        image_token_mask, 
        object_embeds, 
        num_objects, 
        self.fuse_fn
    )
    return text_object_embeds
```

**Design Rationale:** The two-stage MLP with residual connections allows the model to both integrate object information and preserve text semantic meaning, preventing object overfitting while maintaining identity.

**Sources:** [fastcomposer/model.py:163-189]()

---

### MLP Building Block

A simple but configurable multi-layer perceptron used throughout the architecture.

#### Structure

From [fastcomposer/model.py:23-43]():

```python
class MLP(nn.Module):
    def __init__(self, in_dim, out_dim, hidden_dim, use_residual=True):
        super().__init__()
        self.layernorm = nn.LayerNorm(in_dim)
        self.fc1 = nn.Linear(in_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, out_dim)
        self.use_residual = use_residual
        self.act_fn = nn.GELU()
```

#### Configuration

| Parameter | Description |
|-----------|-------------|
| `in_dim` | Input dimension |
| `out_dim` | Output dimension |
| `hidden_dim` | Hidden layer dimension |
| `use_residual` | If True, adds input to output (requires `in_dim == out_dim`) |

#### Forward Pass

1. Layer normalization on input
2. Linear projection to `hidden_dim`
3. GELU activation
4. Linear projection to `out_dim`
5. Optional residual addition

**Sources:** [fastcomposer/model.py:23-43]()

---

## Object Embedding Integration Functions

Two helper functions handle the mechanics of placing object embeddings into text embedding sequences.

### scatter_object_embeddings

Replaces text embeddings at image token positions with object embeddings (used in alternative fusion strategies, not in the main forward pass).

#### Function Signature

From [fastcomposer/model.py:94-126]():

```python
def scatter_object_embeddings(
    inputs_embeds,              # (B, seq_len, embed_dim)
    image_token_mask,           # (B, seq_len) boolean
    object_embeds,              # (B, max_objects, 1, embed_dim)
    num_objects,                # (B,) actual object counts
    image_embedding_transform=None,  # Optional transformation
):
```

#### Process Flow

```mermaid
graph LR
    ObjectEmbeds["object_embeds<br/>(B, max_objects, 1, D)"]
    ValidMask["Create valid_object_mask<br/>using num_objects"]
    Flatten["Flatten valid objects"]
    Transform["Apply transform<br/>(optional)"]
    Scatter["masked_scatter_<br/>into inputs_embeds"]
    Output["Modified inputs_embeds"]
    
    ObjectEmbeds --> ValidMask
    ValidMask --> Flatten
    Flatten --> Transform
    Transform --> Scatter
    Scatter --> Output
```

**Key Detail:** Uses `torch.arange` comparison with `num_objects` to create a mask that filters out padding objects, ensuring only actual subject embeddings are scattered.

**Sources:** [fastcomposer/model.py:94-126]()

---

### fuse_object_embeddings

Fuses object embeddings with text embeddings at image token positions using a custom fusion function.

#### Function Signature

From [fastcomposer/model.py:128-161]():

```python
def fuse_object_embeddings(
    inputs_embeds,       # (B, seq_len, embed_dim)
    image_token_mask,    # (B, seq_len) boolean
    object_embeds,       # (B, max_objects, 1, embed_dim)
    num_objects,         # (B,) actual object counts
    fuse_fn=torch.add,   # Fusion function
):
```

#### Process Flow

1. **Flatten:** Reshape embeddings for efficient masking
2. **Filter Valid Objects:** Use `num_objects` to mask out padding
3. **Extract Image Tokens:** Slice out embeddings at `image_token_mask` positions
4. **Apply Fusion Function:** Call `fuse_fn(image_token_embeds, valid_object_embeds)`
5. **Scatter Back:** Use `masked_scatter_` to place fused embeddings back

**Default Behavior:** With `fuse_fn=torch.add`, simply adds object embeddings to text embeddings. The `FastComposerPostfuseModule` provides a more sophisticated fusion function.

**Sources:** [fastcomposer/model.py:128-161]()

---

## Training Enhancements

### Object Localization Supervision

FastComposer's key training innovation is supervising cross-attention maps to enforce that subject references attend to correct spatial regions.

#### BalancedL1Loss

A custom loss function at [fastcomposer/model.py:325-349]() that balances attention between object and background regions.

```mermaid
graph TB
    Input["object_token_attn_prob<br/>(attention scores)"]
    Segmaps["object_segmaps<br/>(ground truth masks)"]
    
    Normalize["Optional normalization<br/>divide by max"]
    
    BgMask["background_segmaps<br/>= 1 - object_segmaps"]
    
    BgLoss["background_loss<br/>= attention on background"]
    ObjLoss["object_loss<br/>= attention on object"]
    
    Loss["loss = background_loss - object_loss<br/>(encourage object attention)"]
    
    Input --> Normalize
    Segmaps --> BgMask
    Normalize --> BgLoss
    Normalize --> ObjLoss
    BgMask --> BgLoss
    Segmaps --> ObjLoss
    
    BgLoss --> Loss
    ObjLoss --> Loss
```

#### Loss Computation

From [fastcomposer/model.py:331-348]():

```python
def forward(self, object_token_attn_prob, object_segmaps):
    background_segmaps = 1 - object_segmaps
    background_loss = (object_token_attn_prob * background_segmaps).sum(dim=2) / (background_segmaps.sum(dim=2) + 1e-5)
    object_loss = (object_token_attn_prob * object_segmaps).sum(dim=2) / (object_segmaps.sum(dim=2) + 1e-5)
    return background_loss - object_loss  # Negative when attention is localized correctly
```

**Rationale:** The loss penalizes attention on background regions and encourages attention on object regions, preventing identity blending in multi-subject scenarios.

**Sources:** [fastcomposer/model.py:325-349]()

---

### Cross-Attention Score Tracking

The function `unet_store_cross_attention_scores` at [fastcomposer/model.py:280-322]() modifies the UNet to capture attention maps during forward passes.

#### Implementation Strategy

```mermaid
graph TB
    UNet["UNet2DConditionModel"]
    
    LayerNames["UNET_LAYER_NAMES<br/>down_blocks, mid_block, up_blocks"]
    
    SelectLayers["Select applicable_layers<br/>based on localization_layers count"]
    
    FindAttn["Find Attention modules<br/>where 'attn2' in name"]
    
    ReplaceProc["Replace AttnProcessor2_0<br/>with AttnProcessor"]
    
    Wrap["Wrap get_attention_scores<br/>to store in attention_scores dict"]
    
    UNet --> LayerNames
    LayerNames --> SelectLayers
    SelectLayers --> FindAttn
    FindAttn --> ReplaceProc
    ReplaceProc --> Wrap
```

#### Layer Selection

At [fastcomposer/model.py:287-299]():

- **All Layers:** `["down_blocks.0", "down_blocks.1", "down_blocks.2", "mid_block", "up_blocks.1", "up_blocks.2", "up_blocks.3"]`
- **Selection Logic:** Takes middle `layers` count from the list (e.g., if `layers=5`, uses `mid_block` ± 2 layers)

#### Attention Capture

The wrapper function at [fastcomposer/model.py:301-309]() stores attention probabilities in the provided dictionary:

```python
def new_get_attention_scores(module, query, key, attention_mask=None):
    attention_probs = module.old_get_attention_scores(query, key, attention_mask)
    attention_scores[name] = attention_probs  # Store by layer name
    return attention_probs
```

**Memory Management:** The `_clear_cross_attention_scores()` method at [fastcomposer/model.py:450-456]() manually deletes stored attention maps and calls `gc.collect()` to prevent memory accumulation.

**Sources:** [fastcomposer/model.py:280-322](), [fastcomposer/model.py:450-456]()

---

### Localization Loss Computation

The function `get_object_localization_loss` at [fastcomposer/model.py:401-416]() aggregates losses across all tracked UNet layers.

#### Per-Layer Loss

At [fastcomposer/model.py:351-398](), `get_object_localization_loss_for_one_layer` computes:

1. **Resize Segmaps:** Interpolate ground truth masks to match attention map resolution
2. **Gather Attention:** Extract attention scores for object token positions using `torch.gather`
3. **Apply Loss Function:** Call `BalancedL1Loss` on attention probabilities and segmaps
4. **Mask Invalid Objects:** Multiply by `object_token_idx_mask` to ignore padding
5. **Average:** Normalize by actual object count

#### Multi-Layer Aggregation

```python
def get_object_localization_loss(cross_attention_scores, object_segmaps, 
                                  image_token_idx, image_token_idx_mask, loss_fn):
    num_layers = len(cross_attention_scores)
    loss = 0
    for k, v in cross_attention_scores.items():
        layer_loss = get_object_localization_loss_for_one_layer(
            v, object_segmaps, image_token_idx, image_token_idx_mask, loss_fn
        )
        loss += layer_loss
    return loss / num_layers
```

**Sources:** [fastcomposer/model.py:351-416]()

---

## Model Forward Pass

The `forward` method at [fastcomposer/model.py:496-584]() orchestrates the complete training pass.

### Forward Pass Flow

```mermaid
graph TB
    Batch["batch dict<br/>pixel_values, input_ids,<br/>image_token_mask, etc."]
    
    VAEEncode["VAE encode<br/>latents = vae.encode(pixel_values)"]
    
    AddNoise["Add noise<br/>noisy_latents = add_noise(latents, timesteps)"]
    
    ImgEncode["Image encoder<br/>object_embeds = image_encoder(object_pixel_values)"]
    
    TxtEncode["Text encoder<br/>encoder_hidden_states = text_encoder(...)"]
    
    Postfuse["Postfuse module<br/>encoder_hidden_states = postfuse_module(...)"]
    
    UNetPred["UNet prediction<br/>pred = unet(noisy_latents, timesteps, encoder_hidden_states)"]
    
    MaskLoss["Optional mask loss<br/>mask pred and target by object regions"]
    
    DenoiseLoss["Denoise loss<br/>MSE(pred, target)"]
    
    LocLoss["Optional localization loss<br/>from cross_attention_scores"]
    
    TotalLoss["Total loss<br/>= denoise_loss + weight * localization_loss"]
    
    Batch --> VAEEncode
    VAEEncode --> AddNoise
    Batch --> ImgEncode
    Batch --> TxtEncode
    ImgEncode --> TxtEncode
    TxtEncode --> Postfuse
    ImgEncode --> Postfuse
    Postfuse --> UNetPred
    AddNoise --> UNetPred
    UNetPred --> MaskLoss
    MaskLoss --> DenoiseLoss
    UNetPred -.attn scores.-> LocLoss
    DenoiseLoss --> TotalLoss
    LocLoss --> TotalLoss
```

### Step-by-Step Process

#### 1. Latent Encoding

At [fastcomposer/model.py:497-520]():

```python
latents = self.vae.encode(pixel_values).latent_dist.sample()
latents = latents * self.vae.config.scaling_factor
noise = torch.randn_like(latents)
timesteps = torch.randint(0, noise_scheduler.num_train_timesteps, (bsz,), device=latents.device)
noisy_latents = noise_scheduler.add_noise(latents, noise, timesteps)
```

#### 2. Embedding Extraction and Fusion

At [fastcomposer/model.py:522-536]():

```python
object_embeds = self.image_encoder(object_pixel_values)  # (B, max_objects, 1, D)
encoder_hidden_states = self.text_encoder(
    input_ids, image_token_mask, object_embeds, num_objects
)[0]  # (B, seq_len, D)
encoder_hidden_states = self.postfuse_module(
    encoder_hidden_states, object_embeds, image_token_mask, num_objects
)
```

#### 3. Target Determination

At [fastcomposer/model.py:538-546](), determines the target based on noise scheduler configuration:

| Prediction Type | Target |
|-----------------|--------|
| `epsilon` | `noise` (standard DDPM) |
| `v_prediction` | `noise_scheduler.get_velocity(latents, noise, timesteps)` |

#### 4. UNet Prediction

At [fastcomposer/model.py:548]():

```python
pred = self.unet(noisy_latents, timesteps, encoder_hidden_states).sample
```

#### 5. Optional Mask Loss

At [fastcomposer/model.py:550-560](), applies spatial masking with probability `mask_loss_prob`:

```python
if self.mask_loss and torch.rand(1) < self.mask_loss_prob:
    object_segmaps = batch["object_segmaps"]
    mask = (object_segmaps.sum(dim=1) > 0).float()  # Binary mask of object regions
    mask = F.interpolate(mask.unsqueeze(1), size=(pred.shape[-2], pred.shape[-1]), ...)
    pred = pred * mask
    target = target * mask
```

**Purpose:** Focuses the denoising loss on regions containing subjects, improving localization.

#### 6. Loss Computation

At [fastcomposer/model.py:562-583]():

```python
denoise_loss = F.mse_loss(pred.float(), target.float(), reduction="mean")

if self.object_localization:
    localization_loss = get_object_localization_loss(
        self.cross_attention_scores,
        batch["object_segmaps"],
        batch["image_token_idx"],
        batch["image_token_idx_mask"],
        self.object_localization_loss_fn,
    )
    loss = self.object_localization_weight * localization_loss + denoise_loss
    self._clear_cross_attention_scores()  # Prevent memory leak
else:
    loss = denoise_loss
```

**Return Dictionary:** Contains `denoise_loss`, optional `localization_loss`, and total `loss`.

**Sources:** [fastcomposer/model.py:496-584]()

---

## Pipeline Conversion

The `to_pipeline()` method at [fastcomposer/model.py:479-494]() converts the model into a `StableDiffusionPipeline` for inference.

### Conversion Process

```python
def to_pipeline(self):
    pipe = StableDiffusionPipeline.from_pretrained(
        self.pretrained_model_name_or_path,
        revision=self.revision,
        non_ema_revision=self.non_ema_revision,
        text_encoder=self.text_encoder,
        vae=self.vae,
        unet=self.unet,
    )
    pipe.safety_checker = None
    pipe.image_encoder = self.image_encoder
    pipe.postfuse_module = self.postfuse_module
    return pipe
```

### Attached Components

| Component | Purpose |
|-----------|---------|
| `pipe.image_encoder` | Added as custom attribute for reference image encoding |
| `pipe.postfuse_module` | Added as custom attribute for text-image fusion |
| `pipe.safety_checker` | Disabled (`None`) for research use |

**Note:** The returned pipeline is a standard `StableDiffusionPipeline` with additional custom attributes. For the full inference pipeline with delayed conditioning, see [Pipeline System](#3.2) which uses `StableDiffusionFastCompposerPipeline`.

**Sources:** [fastcomposer/model.py:479-494]()

---

## Configuration Summary

### Model Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` | str | Required | Base Stable Diffusion model path |
| `image_encoder_name_or_path` | str | Required | CLIP model path (e.g., `"openai/clip-vit-large-patch14"`) |
| `revision` | str | `None` | Model revision for main components |
| `non_ema_revision` | str | `None` | Revision for UNet without EMA weights |
| `object_localization` | bool | `False` | Enable localization supervision |
| `object_localization_weight` | float | `0.01` | Weight for localization loss |
| `object_localization_threshold` | float | `1.0` | Threshold for `BalancedL1Loss` |
| `object_localization_normalize` | bool | `False` | Normalize attention scores in loss |
| `localization_layers` | int | `5` | Number of UNet layers to supervise |
| `mask_loss` | bool | `False` | Enable spatial masking of denoising loss |
| `mask_loss_prob` | float | `0.5` | Probability of applying mask loss |

**Sources:** [fastcomposer/model.py:418-448]()

---

## Data Type and Precision

The global variable `inference_dtype` at [fastcomposer/model.py:20]() determines computation precision:

```python
inference_dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
```

**Usage:** This variable is used throughout the codebase for mixed-precision inference. Training typically uses the same precision controlled by the `accelerate` library's `mixed_precision` flag.

**Sources:** [fastcomposer/model.py:20]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/pipeline.py](demo/pipeline.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

The Pipeline System provides the inference interface for FastComposer, enabling multi-subject image generation from text prompts with reference images. This document covers the `StableDiffusionFastCompposerPipeline` class, the delayed conditioning mechanism, prompt augmentation, and the two-phase denoising process.

For information about training the model that feeds into this pipeline, see [Training Pipeline](#4.1). For details about running inference using this pipeline, see [Inference Pipeline](#5.1). For the underlying model architecture, see [FastComposerModel](#3.1).

---

## Pipeline Architecture Overview

The Pipeline System is built around the `StableDiffusionFastCompposerPipeline` class, which extends Hugging Face's `StableDiffusionPipeline` to support reference subject conditioning and delayed conditioning strategies.

```mermaid
graph TB
    subgraph "Pipeline Components"
        SDF["StableDiffusionFastCompposerPipeline<br/>(fastcomposer/pipeline.py)"]
        
        subgraph "Inherited from StableDiffusionPipeline"
            VAE["AutoencoderKL<br/>(vae)"]
            UNET["UNet2DConditionModel<br/>(unet)"]
            SCHED["KarrasDiffusionSchedulers<br/>(scheduler)"]
            SAFETY["StableDiffusionSafetyChecker<br/>(safety_checker)"]
        end
        
        subgraph "FastComposer Extensions"
            TE["FastComposerTextEncoder<br/>(text_encoder)"]
            IE["FastComposerCLIPImageEncoder<br/>(image_encoder)"]
            PF["FastComposerPostfuseModule<br/>(postfuse_module)"]
            OT["object_transforms<br/>(PadToSquare + Resize)"]
            TOK["CLIPTokenizer + special tokens<br/>(special_tokenizer)"]
        end
    end
    
    SDF --> VAE
    SDF --> UNET
    SDF --> SCHED
    SDF --> SAFETY
    SDF --> TE
    SDF --> IE
    SDF --> PF
    SDF --> OT
    SDF --> TOK
```

**Sources:** [fastcomposer/pipeline.py:16-46](), [demo/pipeline.py:11-59]()

The pipeline maintains both standard Stable Diffusion components (VAE, UNet, scheduler) and FastComposer-specific extensions (text encoder, image encoder, postfuse module). These components are initialized in the `__init__` method and used throughout the generation process.

---

## Model Conversion Process

Before using the pipeline for inference, the trained `FastComposerModel` must be converted to a `StableDiffusionFastCompposerPipeline`. This conversion is performed by the `convert_model_to_pipeline` function.

### Conversion Workflow

```mermaid
graph LR
    subgraph "Input"
        ARGS["args<br/>(model paths + config)"]
        CKPT["pytorch_model.bin<br/>(trained checkpoint)"]
    end
    
    subgraph "convert_model_to_pipeline"
        LOAD["FastComposerModel.from_pretrained"]
        SD["StableDiffusionFastCompposerPipeline.from_pretrained"]
        STATE["load_state_dict"]
        TRANS["Setup object_transforms"]
        ASSIGN["Assign model components"]
    end
    
    subgraph "Output"
        PIPE["StableDiffusionFastCompposerPipeline<br/>(ready for inference)"]
    end
    
    ARGS --> LOAD
    CKPT --> STATE
    LOAD --> STATE
    SD --> ASSIGN
    STATE --> ASSIGN
    TRANS --> ASSIGN
    ASSIGN --> PIPE
```

**Sources:** [demo/pipeline.py:11-59]()

### Conversion Steps

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Load base model | Create FastComposerModel from pretrained weights | [demo/pipeline.py:12]() |
| 2. Set dtype | Configure float32/float16/bfloat16 based on mixed_precision | [demo/pipeline.py:14-18]() |
| 3. Initialize tokenizer | Load CLIPTokenizer and add "img" special token | [demo/pipeline.py:20-26]() |
| 4. Create pipeline | Instantiate StableDiffusionFastCompposerPipeline | [demo/pipeline.py:28-30]() |
| 5. Load checkpoint | Load finetuned weights into model | [demo/pipeline.py:32-33]() |
| 6. Setup transforms | Configure object_transforms for reference images | [demo/pipeline.py:35-50]() |
| 7. Assign components | Transfer model components to pipeline | [demo/pipeline.py:51-56]() |

**Sources:** [demo/pipeline.py:11-59]()

---

## Delayed Conditioning Mechanism

The core innovation of the Pipeline System is **delayed conditioning**, a two-phase denoising strategy that balances prompt consistency and identity preservation.

### Two-Phase Denoising

```mermaid
graph TB
    subgraph "Phase 1: Layout Establishment"
        P1_START["Start (t=T)"]
        P1_COND["Text-only conditioning<br/>(prompt without image info)"]
        P1_DENOISE["UNet denoising<br/>(establish layout)"]
        P1_END["Merge step reached"]
    end
    
    subgraph "Phase 2: Identity Injection"
        P2_START["Merge step"]
        P2_COND["Augmented conditioning<br/>(prompt + reference images)"]
        P2_DENOISE["UNet denoising<br/>(inject subject identity)"]
        P2_END["End (t=0)"]
    end
    
    P1_START --> P1_COND
    P1_COND --> P1_DENOISE
    P1_DENOISE --> P1_END
    P1_END --> P2_START
    P2_START --> P2_COND
    P2_COND --> P2_DENOISE
    P2_DENOISE --> P2_END
```

**Sources:** [fastcomposer/pipeline.py:282-329]()

### Phase Selection Logic

The pipeline switches between phases based on the current denoising step and a threshold parameter:

**In `StableDiffusionFastCompposerPipeline.__call__`:**

```
start_subject_conditioning_step = (1 - alpha_) * num_inference_steps
```

- **Phase 1 (i ≤ start_subject_conditioning_step)**: Uses `text_prompt_embeds` (text-only)
- **Phase 2 (i > start_subject_conditioning_step)**: Uses `augmented_prompt_embeds` (text + image)

**In `stable_diffusion_call_with_references_delayed_conditioning`:**

```
if i <= start_merge_step:
    current_prompt_embeds = [null_prompt_embeds, text_prompt_embeds]
else:
    current_prompt_embeds = [null_prompt_embeds, augmented_prompt_embeds]
```

**Sources:** [fastcomposer/pipeline.py:282](), [fastcomposer/pipeline.py:300-307](), [fastcomposer/pipeline.py:473-480]()

### Alpha Parameter

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `alpha_` | Controls the ratio of subject conditioning (default: 0.7) | Higher α → more identity preservation<br/>Lower α → more prompt consistency |
| Calculation | `start_subject_conditioning_step = (1-alpha_) * num_inference_steps` | α=0.7 means 30% text-only, 70% augmented |

**Sources:** [fastcomposer/pipeline.py:131](), [fastcomposer/pipeline.py:194-196](), [fastcomposer/pipeline.py:282]()

---

## Prompt Processing and Token Masking

The pipeline processes prompts containing special `<|image|>` tokens that mark insertion points for subject conditioning.

### Token Processing Flow

```mermaid
graph LR
    subgraph "Input"
        PROMPT["prompt: str<br/>'a <|image|> dog and a <|image|> cat'"]
    end
    
    subgraph "_tokenize_and_mask_noun_phrases_ends"
        ENCODE["special_tokenizer.encode"]
        SCAN["Scan for image_token_id"]
        MASK["Create noun_phrase_end_mask"]
        CLEAN["Remove image tokens"]
        PAD["Pad to model_max_length"]
    end
    
    subgraph "Output"
        IDS["clean_input_ids<br/>(without img tokens)"]
        NMASK["noun_phrase_end_mask<br/>(marks subject positions)"]
    end
    
    PROMPT --> ENCODE
    ENCODE --> SCAN
    SCAN --> MASK
    MASK --> CLEAN
    CLEAN --> PAD
    PAD --> IDS
    PAD --> NMASK
```

**Sources:** [fastcomposer/pipeline.py:49-80]()

### Tokenization Algorithm

The `_tokenize_and_mask_noun_phrases_ends` method performs the following operations:

1. **Encode prompt**: Convert text to token IDs using `special_tokenizer`
2. **Identify image tokens**: Find positions where `image_token_id` appears
3. **Mark noun phrase ends**: Set `noun_phrase_end_mask[clean_index - 1] = True` for each image token
4. **Remove image tokens**: Create `clean_input_ids` without the special image tokens
5. **Pad sequences**: Extend to `model_max_length` with pad tokens

**Sources:** [fastcomposer/pipeline.py:49-80]()

### Example Tokenization

| Input | Output |
|-------|--------|
| Prompt: `"a <|image|> dog and a <|image|> cat"` | `clean_input_ids`: `[a, dog, and, a, cat, <pad>, ...]` |
| | `noun_phrase_end_mask`: `[False, True, False, False, True, False, ...]` |

The mask indicates that "dog" and "cat" are noun phrase ends where subject embeddings should be fused.

**Sources:** [fastcomposer/pipeline.py:49-80]()

---

## Prompt Augmentation

The pipeline augments text embeddings with visual information from reference subject images through the `_encode_augmented_prompt` method.

### Augmentation Pipeline

```mermaid
graph TB
    subgraph "Inputs"
        PROMPT["prompt<br/>(with <|image|> tokens)"]
        REFS["reference_images<br/>(List[PIL.Image])"]
    end
    
    subgraph "Processing"
        OBJ_TRANS["object_transforms<br/>(PadToSquare + Resize)"]
        IMG_ENC["image_encoder<br/>(CLIP ViT-L/14)"]
        TOK["_tokenize_and_mask_noun_phrases_ends"]
        TXT_ENC["text_encoder<br/>(CLIP + object slots)"]
        POSTFUSE["postfuse_module<br/>(feature integration)"]
    end
    
    subgraph "Output"
        AUG["augmented_prompt_embeds<br/>(text + image features)"]
    end
    
    REFS --> OBJ_TRANS
    OBJ_TRANS --> IMG_ENC
    IMG_ENC --> POSTFUSE
    
    PROMPT --> TOK
    TOK --> TXT_ENC
    TXT_ENC --> POSTFUSE
    
    POSTFUSE --> AUG
```

**Sources:** [fastcomposer/pipeline.py:83-108]()

### Augmentation Steps

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Transform images | Apply PadToSquare and Resize to reference images | [fastcomposer/pipeline.py:86-92]() |
| 2. Encode images | Extract visual features using `image_encoder` | [fastcomposer/pipeline.py:94]() |
| 3. Tokenize prompt | Process prompt and create noun phrase mask | [fastcomposer/pipeline.py:97]() |
| 4. Encode text | Generate text embeddings with object slots | [fastcomposer/pipeline.py:103]() |
| 5. Fuse features | Integrate image features at marked positions | [fastcomposer/pipeline.py:102-107]() |

**Sources:** [fastcomposer/pipeline.py:83-108]()

### Image Transforms

The `object_transforms` pipeline preprocesses reference images:

```
object_transforms = torch.nn.Sequential(
    PadToSquare(fill=0, padding_mode="constant"),
    T.Resize((object_resolution, object_resolution)),
    T.ConvertImageDtype(torch.float32)
)
```

**Sources:** [demo/pipeline.py:35-50]()

---

## Image Generation Flow

The main generation logic is implemented in the `__call__` method of `StableDiffusionFastCompposerPipeline`.

### Complete Generation Workflow

```mermaid
graph TB
    INPUT_VALID["0. Validate inputs<br/>(check_inputs)"]
    HEIGHT_WIDTH["1. Set default height/width<br/>(512x512 or unet.sample_size)"]
    BATCH["2. Determine batch_size<br/>(from prompt or prompt_embeds)"]
    CFG_CHECK["3. Assert classifier-free guidance<br/>(guidance_scale > 1.0)"]
    
    subgraph "Encoding Phase"
        TXT_ONLY["4a. Encode text-only prompt<br/>(remove 'img', call _encode_prompt)"]
        AUG_ENC["4b. Encode augmented prompt<br/>(call _encode_augmented_prompt)"]
        CONCAT["4c. Concatenate embeddings<br/>([negative, text_only, augmented])"]
    end
    
    subgraph "Preparation Phase"
        TIMESTEPS["5. Prepare timesteps<br/>(scheduler.set_timesteps)"]
        LATENTS["6. Prepare latent variables<br/>(prepare_latents)"]
        ALPHA["7. Calculate merge step<br/>((1-alpha_) * num_inference_steps)"]
        CHUNK["8. Split embeddings<br/>(chunk into 3 parts)"]
    end
    
    subgraph "Denoising Loop"
        LOOP_START["For each timestep t"]
        SELECT_PHASE["Select conditioning<br/>(based on current step)"]
        SCALE["Scale model input<br/>(scheduler.scale_model_input)"]
        UNET_PRED["UNet prediction<br/>(noise residual)"]
        GUIDANCE["Apply CFG<br/>(guidance_scale)"]
        STEP["Scheduler step<br/>(compute x_t-1)"]
        CALLBACK["Callback (optional)"]
    end
    
    subgraph "Post-processing"
        DECODE["Decode latents<br/>(VAE decoder)"]
        SAFETY["Run safety checker"]
        TO_PIL["Convert to PIL"]
    end
    
    INPUT_VALID --> HEIGHT_WIDTH
    HEIGHT_WIDTH --> BATCH
    BATCH --> CFG_CHECK
    CFG_CHECK --> TXT_ONLY
    TXT_ONLY --> AUG_ENC
    AUG_ENC --> CONCAT
    CONCAT --> TIMESTEPS
    TIMESTEPS --> LATENTS
    LATENTS --> ALPHA
    ALPHA --> CHUNK
    CHUNK --> LOOP_START
    LOOP_START --> SELECT_PHASE
    SELECT_PHASE --> SCALE
    SCALE --> UNET_PRED
    UNET_PRED --> GUIDANCE
    GUIDANCE --> STEP
    STEP --> CALLBACK
    CALLBACK --> LOOP_START
    LOOP_START --> DECODE
    DECODE --> SAFETY
    SAFETY --> TO_PIL
```

**Sources:** [fastcomposer/pipeline.py:112-371]()

### Key Generation Steps

#### Step 0-3: Initialization

The pipeline validates inputs and checks that classifier-free guidance is enabled:

```python
assert do_classifier_free_guidance  # guidance_scale > 1.0 required
```

**Sources:** [fastcomposer/pipeline.py:212-244]()

#### Step 4: Encoding

Three types of embeddings are prepared:

1. **Negative prompt embeddings**: Unconditional guidance baseline
2. **Text-only embeddings**: Prompt with "img" tokens removed
3. **Augmented embeddings**: Prompt with image features fused

**Sources:** [fastcomposer/pipeline.py:247-263]()

#### Step 5-8: Preparation

```python
self.scheduler.set_timesteps(num_inference_steps, device=device)
timesteps = self.scheduler.timesteps
latents = self.prepare_latents(...)
start_subject_conditioning_step = (1-alpha_) * num_inference_steps
(null_prompt_embeds, text_prompt_embeds, augmented_prompt_embeds) = prompt_embeds.chunk(3)
```

**Sources:** [fastcomposer/pipeline.py:265-289]()

#### Denoising Loop

The core denoising loop iterates through timesteps, applying different conditioning based on the current phase:

| Iteration Variable | Purpose |
|-------------------|---------|
| `i` | Current step index (0 to num_inference_steps-1) |
| `t` | Current timestep (from scheduler) |
| `latent_model_input` | Duplicated latents for CFG (batch_size * 2) |
| `current_prompt_embeds` | Phase-specific conditioning ([null, text] or [null, augmented]) |

**Sources:** [fastcomposer/pipeline.py:294-337]()

#### Classifier-Free Guidance

At each step, the UNet predicts noise residuals for both unconditional and conditional inputs:

```python
noise_pred_uncond, noise_pred_text = noise_pred.chunk(2)
noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)
```

**Sources:** [fastcomposer/pipeline.py:318-322]()

#### Step 9-11: Post-processing

After denoising completes, the pipeline:

1. **Decodes latents**: Converts latent space to pixel space using VAE
2. **Runs safety checker**: Detects potentially unsafe content
3. **Converts to PIL**: Creates PIL.Image objects for output

**Sources:** [fastcomposer/pipeline.py:339-361]()

---

## Pipeline Configuration Parameters

The `__call__` method accepts numerous configuration parameters that control generation behavior.

### Core Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str` or `List[str]` | None | Text prompt(s) with `<|image|>` tokens |
| `height` | `int` | `unet.sample_size * vae_scale_factor` | Output image height in pixels |
| `width` | `int` | `unet.sample_size * vae_scale_factor` | Output image width in pixels |
| `num_inference_steps` | `int` | 50 | Number of denoising steps |
| `guidance_scale` | `float` | 7.5 | Classifier-free guidance weight |
| `negative_prompt` | `str` or `List[str]` | None | Negative conditioning prompt |
| `num_images_per_prompt` | `int` | 1 | Number of images to generate per prompt |

**Sources:** [fastcomposer/pipeline.py:114-120]()

### FastComposer-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `alpha_` | `float` | 0.7 | Ratio of subject conditioning (higher = more identity) |
| `reference_subject_images` | `List[PIL.Image]` | None | Reference images for subjects |
| `augmented_prompt_embeds` | `torch.FloatTensor` | None | Pre-computed augmented embeddings |

**Sources:** [fastcomposer/pipeline.py:131-133]()

### Advanced Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eta` | `float` | 0.0 | DDIM parameter (only applies to DDIMScheduler) |
| `generator` | `torch.Generator` | None | Random seed generator for reproducibility |
| `latents` | `torch.FloatTensor` | None | Pre-generated initial latents |
| `prompt_embeds` | `torch.FloatTensor` | None | Pre-computed prompt embeddings |
| `negative_prompt_embeds` | `torch.FloatTensor` | None | Pre-computed negative embeddings |
| `output_type` | `str` | `"pil"` | Output format ("pil", "latent", or np.array) |
| `return_dict` | `bool` | True | Return StableDiffusionPipelineOutput or tuple |
| `callback` | `Callable` | None | Function called at each denoising step |
| `callback_steps` | `int` | 1 | Frequency of callback invocations |
| `cross_attention_kwargs` | `dict` | None | Additional kwargs for cross-attention |

**Sources:** [fastcomposer/pipeline.py:121-133]()

---

## Alternative Pipeline Function

The module also provides `stable_diffusion_call_with_references_delayed_conditioning`, a standalone function that implements delayed conditioning with a different parameter interface.

### Differences from `__call__`

| Aspect | `__call__` | `stable_diffusion_call_with_references_delayed_conditioning` |
|--------|-----------|-------------------------------------------------------------|
| Alpha parameter | `alpha_` (ratio, 0.7 default) | `start_merge_step` (absolute step index) |
| Text-only embeddings | Computed internally | Passed as `prompt_embeds_text_only` |
| Embedding order | `[null, text_only, augmented]` | `[null, augmented, text_only]` |
| Phase logic | `i <= (1-alpha_) * steps` | `i <= start_merge_step` |

**Sources:** [fastcomposer/pipeline.py:374-544]()

### start_merge_step Parameter

Instead of using a ratio (`alpha_`), this function accepts an absolute step index:

```python
if i <= start_merge_step:
    current_prompt_embeds = torch.cat([null_prompt_embeds, text_prompt_embeds], dim=0)
else:
    current_prompt_embeds = torch.cat([null_prompt_embeds, augmented_prompt_embeds], dim=0)
```

This provides finer control over the exact transition point between phases.

**Sources:** [fastcomposer/pipeline.py:394](), [fastcomposer/pipeline.py:473-480]()

---

## Pipeline Initialization

The `StableDiffusionFastCompposerPipeline` inherits initialization from `StableDiffusionPipeline` but expects FastComposer-specific components.

### Required Components

```mermaid
graph TB
    INIT["StableDiffusionFastCompposerPipeline.__init__"]
    
    subgraph "Standard Components"
        VAE["vae: AutoencoderKL"]
        UNET["unet: UNet2DConditionModel"]
        SCHED["scheduler: KarrasDiffusionSchedulers"]
        SAFETY["safety_checker: StableDiffusionSafetyChecker"]
        FEAT["feature_extractor: CLIPImageProcessor"]
    end
    
    subgraph "FastComposer Components"
        TE["text_encoder: FastComposerTextEncoder"]
        TOK["tokenizer: CLIPTokenizer"]
    end
    
    subgraph "Added After Init"
        IE["image_encoder: FastComposerCLIPImageEncoder"]
        PF["postfuse_module: FastComposerPostfuseModule"]
        OT["object_transforms: torch.nn.Sequential"]
        STOK["special_tokenizer: CLIPTokenizer (with 'img')"]
        ITOK["image_token_id: int"]
    end
    
    VAE --> INIT
    TE --> INIT
    TOK --> INIT
    UNET --> INIT
    SCHED --> INIT
    SAFETY --> INIT
    FEAT --> INIT
    
    INIT -.assigned by convert_model_to_pipeline.-> IE
    INIT -.assigned by convert_model_to_pipeline.-> PF
    INIT -.assigned by convert_model_to_pipeline.-> OT
    INIT -.assigned by convert_model_to_pipeline.-> STOK
    INIT -.assigned by convert_model_to_pipeline.-> ITOK
```

**Sources:** [fastcomposer/pipeline.py:23-46](), [demo/pipeline.py:28-56]()

The pipeline initialization passes most components to the parent `StableDiffusionPipeline`, then additional FastComposer-specific components are assigned during model conversion.

**Sources:** [fastcomposer/pipeline.py:23-46](), [demo/pipeline.py:11-59]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/data.py](fastcomposer/data.py)

</details>



## Purpose and Scope

This document explains the data processing pipeline in FastComposer, covering how training and inference data are loaded, preprocessed, and transformed into model-compatible formats. This includes dataset classes, image tokenization mechanisms, object extraction, and probabilistic conditioning strategies.

For information about preparing training data files and dataset structure, see [Data Preparation](#4.2). For training loop implementation, see [Training Pipeline](#4.1). For inference-specific data handling, see [Inference Pipeline](#5.1).

---

## Data Processing Pipeline Overview

FastComposer's data processing pipeline transforms raw images and text captions into structured tensors that the model can consume. The pipeline handles two distinct scenarios:

1. **Training Mode**: Processes images with segmentation maps, extracts objects, and applies probabilistic conditioning
2. **Inference Mode**: Processes user-provided reference images and text prompts with `<|image|>` tokens

```mermaid
graph TB
    subgraph "Training Data Flow"
        IMG_TRAIN["Image File<br/>(FFHQ .jpg)"]
        SEG_TRAIN["Segmentation Map<br/>(.npy file)"]
        INFO_TRAIN["Metadata<br/>(.json file)"]
        
        IMG_TRAIN --> LOAD["Load & Transform<br/>train_transforms"]
        SEG_TRAIN --> LOAD
        INFO_TRAIN --> EXTRACT["Extract Objects<br/>object_processor"]
        
        LOAD --> EXTRACT
        EXTRACT --> OBJ_TRANS["Object Transform<br/>object_transforms"]
        OBJ_TRANS --> TOKEN["Tokenize Caption<br/>_tokenize_and_mask_noun_phrases_ends"]
        TOKEN --> PROB["Probabilistic Conditioning<br/>uncondition_prob<br/>text_only_prob<br/>object_appear_prob"]
        PROB --> BATCH["Batch Data<br/>collate_fn"]
    end
    
    subgraph "Inference Data Flow"
        IMG_INF["Reference Images<br/>(User uploads)"]
        CAP_INF["Text Caption<br/>(with <|image|> tokens)"]
        
        IMG_INF --> OBJ_TRANS_INF["Object Transform<br/>object_transforms"]
        CAP_INF --> TOKEN_INF["Tokenize & Mask<br/>_tokenize_and_mask_noun_phrases_ends"]
        OBJ_TRANS_INF --> PREP["Prepare Data<br/>DemoDataset.prepare_data"]
        TOKEN_INF --> PREP
    end
    
    BATCH --> OUTPUT["Model Input Tensors<br/>pixel_values<br/>input_ids<br/>object_pixel_values<br/>image_token_idx"]
    PREP --> OUTPUT
    
    style EXTRACT fill:#f9f9f9
    style TOKEN fill:#f9f9f9
    style PROB fill:#f9f9f9
```

**Key Components**:
- `FastComposerDataset`: Training dataset with object extraction and probabilistic conditioning
- `DemoDataset`: Inference dataset for user-provided references
- Token masking: Special handling of `<|image|>` placeholders
- Object processor: Extracts individual objects from segmented images

**Sources**: [fastcomposer/data.py:1-425]()

---

## Dataset Classes

### FastComposerDataset

The primary training dataset class that loads FFHQ images with segmentation maps and extracts objects.

```mermaid
graph TB
    FCD["FastComposerDataset<br/>__init__"]
    
    FCD --> PARAMS["Configuration Parameters"]
    PARAMS --> ROOT["root: Dataset path"]
    PARAMS --> TOK["tokenizer: CLIPTokenizer"]
    PARAMS --> TRANS["train_transforms<br/>object_transforms"]
    PARAMS --> PROC["object_processor"]
    PARAMS --> PROB["Conditioning Probabilities<br/>uncondition_prob<br/>text_only_prob<br/>object_appear_prob"]
    PARAMS --> MAX["max_num_objects: int (default=4)"]
    
    FCD --> METHODS["Key Methods"]
    METHODS --> GET["__getitem__(idx)<br/>Load & preprocess single sample"]
    METHODS --> PREPROC["preprocess()<br/>Transform image & extract objects"]
    METHODS --> TOKMASK["_tokenize_and_mask_noun_phrases_ends()<br/>Insert image tokens"]
    
    GET --> LOAD_DATA["Load Data Files"]
    LOAD_DATA --> IMG_FILE["image_path: chunk/ID.jpg"]
    LOAD_DATA --> JSON_FILE["info_path: chunk/ID.json"]
    LOAD_DATA --> SEG_FILE["segmap_path: chunk/ID.npy"]
    
    PREPROC --> OUT["Output Dictionary"]
    OUT --> PV["pixel_values: [3, H, W]"]
    OUT --> IID["input_ids: [1, 77]"]
    OUT --> ITM["image_token_mask: [1, 77]"]
    OUT --> OPV["object_pixel_values: [max_num_objects, 3, 256, 256]"]
    OUT --> OSEG["object_segmaps: [max_num_objects, H, W]"]
```

**Initialization Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `root` | str | - | Path to dataset directory containing image chunks |
| `tokenizer` | CLIPTokenizer | - | Tokenizer for text encoding |
| `train_transforms` | callable | - | Transforms for full images |
| `object_transforms` | callable | - | Transforms for extracted objects |
| `object_processor` | ObjectProcessor | - | Handles object extraction from segmaps |
| `max_num_objects` | int | 4 | Maximum objects per image |
| `image_token` | str | `"<\|image\|>"` | Special token marking object positions |
| `object_appear_prob` | float | 1.0 | Probability of including each object |
| `uncondition_prob` | float | 0.0 | Probability of unconditional generation |
| `text_only_prob` | float | 0.0 | Probability of text-only (no objects) |
| `object_types` | list | None | Filter objects by COCO labels |
| `split` | str | "all" | Dataset split: "all", "train", or "test" |

**Sources**: [fastcomposer/data.py:153-225]()

### DemoDataset

A simplified dataset for inference that processes user-provided reference images and captions.

```mermaid
graph TB
    DD["DemoDataset"]
    
    DD --> INIT["__init__()"]
    INIT --> CAP["test_caption: str"]
    INIT --> REF["test_reference_folder: str"]
    INIT --> IMGIDS["image_ids: List[str]"]
    
    DD --> SETTERS["Setter Methods"]
    SETTERS --> SETCAP["set_caption(caption)"]
    SETTERS --> SETREF["set_reference_folder(folder)"]
    SETTERS --> SETIDS["set_image_ids(image_ids)"]
    
    DD --> PREP["prepare_data()"]
    PREP --> LOAD["Load Reference Images"]
    LOAD --> GLOB["glob: *.jpg, *.png, *.jpeg"]
    PREP --> TOK["Tokenize Caption"]
    PREP --> RET["Return Dictionary<br/>input_ids<br/>object_pixel_values<br/>image_token_idx<br/>filenames"]
```

Unlike `FastComposerDataset`, `DemoDataset`:
- Does not require segmentation maps
- Loads pre-extracted reference images from folders
- Processes a single caption at a time
- Designed for interactive inference scenarios

**Sources**: [fastcomposer/data.py:37-151]()

---

## Token Processing and Masking

### Special Image Token Handling

FastComposer uses a special `<|image|>` token to mark positions in text where object embeddings should be inserted. The tokenization process removes these tokens but creates a mask indicating where they appeared.

```mermaid
graph LR
    INPUT["Input Caption<br/>'A photo of a <|image|> dog<br/>and a <|image|> cat'"]
    
    INPUT --> INSERT["Insert Tokens<br/>_tokenize_and_mask_noun_phrases_ends"]
    
    INSERT --> TOKENIZE["Standard Tokenization<br/>tokenizer.encode()"]
    
    TOKENIZE --> PROCESS["Process Token IDs"]
    
    PROCESS --> CLEAN["clean_input_ids<br/>[1, 1125, 539, ..., 2368, 539, ..., 2368]<br/>(image tokens removed)"]
    PROCESS --> MASK["noun_phrase_end_mask<br/>[False, False, ..., True, ..., True]<br/>(marks positions before image tokens)"]
    
    CLEAN --> PAD["Pad to max_length (77)"]
    MASK --> PAD
    
    PAD --> OUTPUT["Output Tensors<br/>input_ids: [1, 77]<br/>image_token_mask: [1, 77]"]
```

**Algorithm** ([fastcomposer/data.py:229-265]()):

1. **Insert image tokens** at segment end positions in caption
2. **Encode** the modified caption using standard CLIP tokenizer
3. **Iterate** through token IDs:
   - If token is `image_token_id`: mark previous position as `True` in mask, skip token
   - Otherwise: add to clean_input_ids, increment clean_index
4. **Pad** both arrays to `tokenizer.model_max_length` (77)

**Example**:

```
Caption: "A photo of a dog and a cat"
Segments: [{"end": 17, "phrase": "dog"}, {"end": 29, "phrase": "cat"}]

After insertion: "A photo of a dog<|image|> and a cat<|image|>"

Token IDs: [49406, 320, 1125, ..., 2368, <IMAGE_ID>, ..., 2368, <IMAGE_ID>, 49407]

Clean IDs: [49406, 320, 1125, ..., 2368, ..., 2368, 49407]
Mask:      [False, False, False, ..., True, ..., True, False]
                                     ^            ^
                                   (after "dog") (after "cat")
```

**Sources**: [fastcomposer/data.py:72-104](), [fastcomposer/data.py:229-265]()

### Image Token Index Preparation

The `prepare_image_token_idx` function converts the boolean mask into integer indices for efficient lookup.

```mermaid
graph TB
    MASK["image_token_mask<br/>[1, 77] bool tensor"]
    
    MASK --> NONZERO["torch.nonzero()<br/>Find True positions"]
    
    NONZERO --> IDX["image_token_idx<br/>e.g., [10, 25] for 2 objects"]
    
    IDX --> CHECK["Check length<br/>< max_num_objects?"]
    
    CHECK -->|Yes| PAD["Pad with zeros<br/>e.g., [10, 25, 0, 0]"]
    CHECK -->|No| KEEP["Keep as is"]
    
    PAD --> UNSQUEEZE["Unsqueeze dimension"]
    KEEP --> UNSQUEEZE
    
    UNSQUEEZE --> IDXOUT["image_token_idx<br/>[1, max_num_objects]"]
    
    IDX --> CREATEMASK["Create validity mask"]
    CREATEMASK --> MASKVEC["image_token_idx_mask<br/>[1, max_num_objects] bool"]
    MASKVEC --> PADMASK["Pad with False if needed"]
    PADMASK --> MASKOUT["image_token_idx_mask<br/>e.g., [True, True, False, False]"]
```

**Purpose**: The model needs fixed-size tensors for batching. This function ensures:
- `image_token_idx`: Always has length `max_num_objects` (padded with zeros)
- `image_token_idx_mask`: Indicates which indices are valid (True) vs padding (False)

**Sources**: [fastcomposer/data.py:12-34]()

---

## Object Extraction and Preprocessing

### Object Extraction Pipeline

The training process extracts individual objects from full images using segmentation maps.

```mermaid
graph TB
    FULL_IMG["Full Image<br/>[3, H, W]"]
    SEGMAP["Segmentation Map<br/>[H, W] int"]
    INFO["Segment Info<br/>{id, bbox, coco_label, end}"]
    
    FULL_IMG --> BG["object_processor.get_background()<br/>Compute background"]
    
    FULL_IMG --> PROC["object_processor()"]
    SEGMAP --> PROC
    INFO --> PROC
    BG --> PROC
    
    PROC --> EXTRACT["Extract & Composite"]
    EXTRACT --> DESC["1. Mask out object pixels<br/>2. Composite onto background<br/>3. Crop to bbox<br/>4. Handle boundaries"]
    
    DESC --> OBJ_IMG["Object Image<br/>[3, H', W']"]
    
    OBJ_IMG --> TRANS["object_transforms<br/>(resize, normalize)"]
    
    TRANS --> FINAL["object_pixel_values<br/>[3, 256, 256]"]
    
    SEGMAP --> TRANS_SEG["Transform segmentation"]
    TRANS_SEG --> OBJ_SEG["object_segmaps<br/>[256, 256]<br/>(boolean mask)"]
```

**Process** ([fastcomposer/data.py:303-312]()):

1. **Get background**: Compute or load background image for compositing
2. **For each segment**:
   - Extract segment ID, bounding box, and label
   - Call `object_processor(image, background, segmap, id, bbox)`
   - Apply `object_transforms` (resize to 256×256, normalize)
   - Create binary mask from transformed segmentation map
3. **Pad to max_num_objects**: Add zero tensors if fewer objects than maximum

**Sources**: [fastcomposer/data.py:268-363]()

### Object Tensor Structure

The final object tensors have consistent shapes for batching:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `object_pixel_values` | `[max_num_objects, 3, 256, 256]` | RGB images of extracted objects |
| `object_segmaps` | `[max_num_objects, 256, 256]` | Binary segmentation masks (float) |
| `image_token_idx` | `[1, max_num_objects]` | Token positions for each object |
| `image_token_idx_mask` | `[1, max_num_objects]` | Validity mask (True=real object, False=padding) |
| `num_objects` | `[1]` | Actual number of objects (before padding) |

**Example** for 2 objects with `max_num_objects=4`:
- `num_objects = 2`
- `image_token_idx = [10, 25, 0, 0]`  (positions in tokenized caption)
- `image_token_idx_mask = [True, True, False, False]`
- `object_pixel_values[0:2]` contain actual objects
- `object_pixel_values[2:4]` are zero-filled padding
- `object_segmaps[0:2]` contain actual masks
- `object_segmaps[2:4]` are zero-filled padding

**Sources**: [fastcomposer/data.py:326-351]()

---

## Probabilistic Conditioning Strategy

FastComposer employs a probabilistic conditioning strategy during training to enable classifier-free guidance at inference time.

```mermaid
graph TB
    SAMPLE["Sample random value<br/>prob = random.random()"]
    
    SAMPLE --> CHECK1{"prob <<br/>uncondition_prob?"}
    
    CHECK1 -->|Yes| UNCOND["Unconditional Mode<br/>caption = ''<br/>segments = []"]
    
    CHECK1 -->|No| CHECK2{"prob <<br/>uncondition_prob +<br/>text_only_prob?"}
    
    CHECK2 -->|Yes| TEXT_ONLY["Text-Only Mode<br/>Keep caption<br/>segments = []<br/>(no object images)"]
    
    CHECK2 -->|No| FULL["Full Conditioning<br/>Keep caption<br/>Keep segments"]
    
    FULL --> APPEAR["Apply object_appear_prob<br/>Randomly drop some segments"]
    
    UNCOND --> PREPROC["Continue Preprocessing"]
    TEXT_ONLY --> PREPROC
    APPEAR --> PREPROC
    
    PREPROC --> LIMIT["Limit to max_num_objects<br/>Random sample if needed"]
```

**Conditioning Modes** ([fastcomposer/data.py:284-295]()):

| Mode | Caption | Objects | Probability | Use Case |
|------|---------|---------|-------------|----------|
| **Unconditional** | Empty | None | `uncondition_prob` | Enables classifier-free guidance null condition |
| **Text-Only** | Full | None | `text_only_prob` | Text-conditioned generation without identity |
| **Full** | Full | All/Some | `1 - uncondition_prob - text_only_prob` | Standard multi-subject generation |

**Per-Object Filtering**:
- Even in full conditioning mode, each object is included with probability `object_appear_prob`
- This allows the model to learn with varying numbers of subjects

**Example Configuration**:
```python
uncondition_prob = 0.05    # 5% unconditional samples
text_only_prob = 0.05      # 5% text-only samples
object_appear_prob = 0.9   # 90% chance each object appears
```

**Rationale**: This strategy trains the model to:
1. Generate without any conditioning (unconditional)
2. Generate from text alone (for comparison baseline)
3. Generate from text + object images (primary use case)
4. Handle variable numbers of subjects

**Sources**: [fastcomposer/data.py:284-295]()

---

## Batch Collation and Data Loading

### Collate Function

The `collate_fn` combines individual samples into batched tensors.

```mermaid
graph LR
    SAMPLES["List of Samples<br/>[{dict}, {dict}, ...]"]
    
    SAMPLES --> STACK1["torch.stack()<br/>pixel_values"]
    SAMPLES --> CAT1["torch.cat()<br/>input_ids"]
    SAMPLES --> CAT2["torch.cat()<br/>image_token_mask"]
    SAMPLES --> STACK2["torch.stack()<br/>object_pixel_values"]
    
    STACK1 --> PV["pixel_values<br/>[B, 3, H, W]"]
    CAT1 --> IID["input_ids<br/>[B, 77]"]
    CAT2 --> ITM["image_token_mask<br/>[B, 77]"]
    STACK2 --> OPV["object_pixel_values<br/>[B, max_num_objects, 3, 256, 256]"]
    
    PV --> BATCH["Batched Dictionary"]
    IID --> BATCH
    ITM --> BATCH
    OPV --> BATCH
```

**Tensor Stacking** ([fastcomposer/data.py:385-412]()):

| Field | Operation | Output Shape |
|-------|-----------|--------------|
| `pixel_values` | `torch.stack()` | `[batch_size, 3, H, W]` |
| `input_ids` | `torch.cat()` | `[batch_size, 77]` |
| `image_token_mask` | `torch.cat()` | `[batch_size, 77]` |
| `image_token_idx` | `torch.cat()` | `[batch_size, max_num_objects]` |
| `image_token_idx_mask` | `torch.cat()` | `[batch_size, max_num_objects]` |
| `object_pixel_values` | `torch.stack()` | `[batch_size, max_num_objects, 3, 256, 256]` |
| `object_segmaps` | `torch.stack()` | `[batch_size, max_num_objects, 256, 256]` |
| `num_objects` | `torch.stack()` | `[batch_size]` |
| `image_ids` | `torch.stack()` | `[batch_size]` |

**Sources**: [fastcomposer/data.py:385-412]()

### Data Loader Creation

The `get_data_loader` function creates a PyTorch DataLoader with the custom collate function.

```python
# Usage example (conceptual)
dataset = FastComposerDataset(root="data/ffhq", ...)
dataloader = get_data_loader(dataset, batch_size=8, shuffle=True)

for batch in dataloader:
    # batch contains all required tensors in correct shapes
    pixel_values = batch["pixel_values"]  # [8, 3, 512, 512]
    object_pixel_values = batch["object_pixel_values"]  # [8, 4, 3, 256, 256]
    # ...
```

**Configuration** ([fastcomposer/data.py:415-424]()):
- `shuffle`: Controls data ordering (True for training)
- `collate_fn`: Custom function for batching
- `num_workers`: Set to 0 (data loading in main process)
- `batch_size`: Configurable batch size

**Sources**: [fastcomposer/data.py:415-424]()

---

## Complete Data Flow Example

Here's a complete walkthrough of data processing for a single training sample:

```mermaid
graph TB
    subgraph "Input Files"
        IMG["00000/12345.jpg<br/>(512x512 RGB)"]
        JSON["00000/12345.json<br/>{caption, segments}"]
        SEG["00000/12345.npy<br/>(512x512 segmap)"]
    end
    
    subgraph "Loading"
        LOAD["__getitem__(idx)"]
        IMG --> LOAD
        JSON --> LOAD
        SEG --> LOAD
    end
    
    subgraph "Preprocessing"
        LOAD --> TRANS["train_transforms<br/>Apply to full image"]
        LOAD --> PROB["Probabilistic Selection<br/>Keep/drop objects"]
        PROB --> EXTRACT["Extract 2 objects<br/>from 3 segments"]
        EXTRACT --> OBJ_TRANS["object_transforms<br/>Resize to 256x256"]
    end
    
    subgraph "Tokenization"
        LOAD --> TOKEN["Insert image tokens<br/>at segment ends"]
        TOKEN --> ENCODE["Tokenize caption<br/>Remove image tokens<br/>Create mask"]
    end
    
    subgraph "Output Tensors"
        TRANS --> PV["pixel_values<br/>[3, 512, 512]"]
        OBJ_TRANS --> OPV["object_pixel_values<br/>[4, 3, 256, 256]<br/>(2 real + 2 padding)"]
        ENCODE --> IID["input_ids<br/>[1, 77]"]
        ENCODE --> ITM["image_token_mask<br/>[1, 77]<br/>(2 True positions)"]
    end
    
    PV --> DICT["Sample Dictionary"]
    OPV --> DICT
    IID --> DICT
    ITM --> DICT
```

**Step-by-Step**:

1. **Load** ([fastcomposer/data.py:365-382]()):
   - Read image: `00000/12345.jpg`
   - Load JSON: `{"caption": "...", "segments": [...]}`
   - Load segmap: `00000/12345.npy`

2. **Transform** ([fastcomposer/data.py:279]()):
   - Apply `train_transforms` to full image and segmap
   - Output: `pixel_values` [3, 512, 512]

3. **Object Extraction** ([fastcomposer/data.py:291-312]()):
   - Filter segments by type (if `object_types` specified)
   - Apply probabilistic conditioning
   - Extract objects using `object_processor`
   - Transform each object to 256×256
   - Create segmentation masks

4. **Tokenization** ([fastcomposer/data.py:314-316]()):
   - Insert `<|image|>` tokens at segment ends
   - Tokenize and create mask
   - Prepare token indices

5. **Padding** ([fastcomposer/data.py:332-340]()):
   - Pad to `max_num_objects=4`
   - Add zero tensors for missing objects

6. **Return** ([fastcomposer/data.py:353-363]()):
   - Dictionary with all processed tensors
   - Ready for collation and batching

**Sources**: [fastcomposer/data.py:365-382](), [fastcomposer/data.py:268-363]()

---

## Summary

FastComposer's data processing pipeline provides:

- **Flexible Dataset Classes**: `FastComposerDataset` for training with segmentation, `DemoDataset` for inference
- **Special Token Handling**: Insertion and masking of `<|image|>` tokens to mark object positions
- **Object Extraction**: Segmentation-based extraction and transformation of individual objects
- **Probabilistic Conditioning**: Training strategy enabling classifier-free guidance
- **Efficient Batching**: Fixed-size tensors with padding and validity masks

All components work together to transform raw images and captions into structured model inputs that support multi-subject image generation with precise identity preservation.

**Sources**: [fastcomposer/data.py:1-425]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/train.py](fastcomposer/train.py)
- [scripts/run_training.sh](scripts/run_training.sh)

</details>



## Purpose and Scope

This page provides an overview of the FastComposer training system, including its distributed architecture, training objectives, and key components. The training system enables fine-tuning the FastComposer model on subject-centric datasets to learn personalized multi-subject image generation without requiring test-time fine-tuning.

For detailed information about:
- The training loop implementation and forward pass mechanics, see [Training Pipeline](#4.1)
- Preparing and formatting training datasets, see [Data Preparation](#4.2)
- Executing training scripts and distributed commands, see [Running Training](#4.3)
- Complete parameter descriptions and hyperparameter tuning, see [Training Configuration](#4.4)

Sources: [README.md:52-66](), [scripts/run_training.sh:1-56](), [fastcomposer/train.py:1-452]()

---

## Training System Architecture

The FastComposer training system consists of several interconnected components that work together to enable efficient distributed training:

```mermaid
graph TB
    subgraph "Entry Point"
        SHELL["run_training.sh<br/>Environment configuration"]
        ACCEL["accelerate launch<br/>Multi-GPU orchestration"]
    end
    
    subgraph "Training Script Core"
        TRAIN["train.py::train()<br/>Main training function"]
        ARGS["parse_args()<br/>Configuration parsing"]
        ACCEL_OBJ["Accelerator<br/>Distributed coordinator"]
    end
    
    subgraph "Model Initialization"
        MODEL_LOAD["FastComposerModel.from_pretrained()"]
        FREEZE["Selective freezing<br/>requires_grad control"]
        TRAINABLE["Configure trainable:<br/>unet, postfuse_module,<br/>text_encoder, image_encoder"]
    end
    
    subgraph "Data Pipeline"
        TRANSFORMS["get_train_transforms_with_segmap()"]
        OBJ_TRANS["get_object_transforms()"]
        OBJ_PROC["get_object_processor()"]
        DATASET["FastComposerDataset"]
        LOADER["get_data_loader()"]
    end
    
    subgraph "Training Components"
        OPTIMIZER["AdamW optimizer<br/>Separate LR for UNet"]
        SCHEDULER["get_scheduler()<br/>LR warmup + decay"]
        NOISE_SCHED["DDPMScheduler<br/>Noise injection"]
        EMA["EMAModel<br/>Weight averaging"]
    end
    
    subgraph "Training Loop"
        FORWARD["model(batch, noise_scheduler)"]
        LOSSES["Loss computation:<br/>denoise_loss + localization_loss"]
        BACKWARD["accelerator.backward(loss)"]
        STEP["optimizer.step()"]
        EMA_UPDATE["ema_param.step()"]
    end
    
    subgraph "Checkpointing"
        SAVE["accelerator.save_state()"]
        PIPELINE["model.to_pipeline()"]
        CLEANUP["Checkpoint cleanup<br/>keep_only_last_checkpoint"]
    end
    
    SHELL --> ACCEL
    ACCEL --> TRAIN
    TRAIN --> ARGS
    TRAIN --> ACCEL_OBJ
    
    TRAIN --> MODEL_LOAD
    MODEL_LOAD --> FREEZE
    FREEZE --> TRAINABLE
    
    TRAIN --> TRANSFORMS
    TRAIN --> OBJ_TRANS
    TRAIN --> OBJ_PROC
    TRANSFORMS --> DATASET
    OBJ_TRANS --> DATASET
    OBJ_PROC --> DATASET
    DATASET --> LOADER
    
    TRAIN --> OPTIMIZER
    TRAIN --> SCHEDULER
    TRAIN --> NOISE_SCHED
    TRAIN --> EMA
    
    LOADER --> FORWARD
    NOISE_SCHED --> FORWARD
    FORWARD --> LOSSES
    LOSSES --> BACKWARD
    BACKWARD --> STEP
    SCHEDULER --> STEP
    STEP --> EMA_UPDATE
    
    FORWARD --> SAVE
    SAVE --> PIPELINE
    SAVE --> CLEANUP
```

**Training System Flow**

The training system begins with [scripts/run_training.sh:1-56]() which sets environment variables and invokes `accelerate launch` with distributed configuration. The [fastcomposer/train.py:50-98]() function initializes the `Accelerator` object, which coordinates multi-GPU training, mixed precision, and logging.

Sources: [scripts/run_training.sh:1-56](), [fastcomposer/train.py:50-98]()

---

## Distributed Training Setup

FastComposer uses HuggingFace Accelerate for distributed training across multiple GPUs with automatic gradient synchronization and mixed precision support.

### Accelerate Configuration

The training script configures distributed execution through [fastcomposer/train.py:53-58]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gradient_accumulation_steps` | Configurable | Accumulate gradients over multiple batches |
| `mixed_precision` | `bf16` or `fp16` | Reduce memory and accelerate training |
| `log_with` | `wandb` | Experiment tracking integration |
| `num_processes` | 8 | Number of GPUs to use |
| `multi_gpu` | True | Enable multi-GPU training |

### Multi-GPU Execution

The [scripts/run_training.sh:12-18]() command demonstrates the distributed setup:

```bash
accelerate launch \
    --mixed_precision=bf16 \
    --machine_rank 0 \
    --num_machines 1 \
    --main_process_port 11135 \
    --num_processes 8 \
    --multi_gpu
```

The `Accelerator` automatically handles:
- **Model Distribution**: Wraps the model for distributed data parallelism at [fastcomposer/train.py:258-260]()
- **Gradient Synchronization**: Manages gradient accumulation and all-reduce operations
- **Device Placement**: Moves tensors to appropriate GPU devices
- **Mixed Precision**: Automatic casting to bfloat16/float16 for efficiency

### Gradient Accumulation

Training uses gradient accumulation to simulate larger batch sizes. The effective batch size is:

```
total_batch_size = train_batch_size × num_processes × gradient_accumulation_steps
```

This is computed at [fastcomposer/train.py:285-289]() and logged for verification.

Sources: [fastcomposer/train.py:53-58](), [scripts/run_training.sh:12-18](), [fastcomposer/train.py:258-260](), [fastcomposer/train.py:285-289]()

---

## Model Component Trainability

FastComposer employs selective training where different model components can be independently configured as trainable or frozen:

```mermaid
graph LR
    subgraph "Model Components"
        UNET["UNet2DConditionModel<br/>ALWAYS trainable"]
        POST["postfuse_module<br/>Trainable if not frozen"]
        TXT["text_encoder<br/>Optional: train_text_encoder"]
        IMG["image_encoder<br/>Optional: train_image_encoder"]
    end
    
    subgraph "Freezing Process"
        INIT["Initialize from pretrained"]
        FREEZE_ALL["Freeze all parameters<br/>requires_grad = False"]
        CAST["Cast to weight_dtype"]
    end
    
    subgraph "Selective Training"
        UNET_TRAIN["unet.requires_grad_(True)<br/>unet.to(float32)"]
        POST_TRAIN["postfuse_module conditional"]
        TXT_TRAIN["text_encoder conditional"]
        IMG_TRAIN["image_encoder layers conditional"]
    end
    
    INIT --> FREEZE_ALL
    FREEZE_ALL --> CAST
    CAST --> UNET_TRAIN
    CAST --> POST_TRAIN
    CAST --> TXT_TRAIN
    CAST --> IMG_TRAIN
    
    UNET_TRAIN --> UNET
    POST_TRAIN --> POST
    TXT_TRAIN --> TXT
    IMG_TRAIN --> IMG
```

**Component Training Strategy**

The training script at [fastcomposer/train.py:118-151]() implements a three-phase approach:

1. **Global Freezing** ([fastcomposer/train.py:119-121]()): All parameters are initially frozen and cast to `weight_dtype` (fp16/bf16) to save memory
2. **Selective Unfreezing** ([fastcomposer/train.py:128-150]()): Specific components are unfrozen and cast to float32 for training stability
3. **Optimizer Configuration** ([fastcomposer/train.py:195-209]()): Separate learning rates for UNet and other components

### Trainable Components

| Component | Control Flag | Lines | Behavior |
|-----------|--------------|-------|----------|
| UNet | Always trained | [train.py:128-129]() | Full backpropagation |
| PostFuse Module | `--freeze_postfuse_module` | [train.py:131-133]() | Trains by default unless frozen |
| Text Encoder | `--train_text_encoder` | [train.py:135-137]() | Optional full training |
| Image Encoder | `--train_image_encoder` | [train.py:139-150]() | Optional layered training |

### Image Encoder Layered Training

When `--train_image_encoder` is enabled, the `--image_encoder_trainable_layers` parameter controls how many final layers are trained at [fastcomposer/train.py:140-150]():

```python
if args.image_encoder_trainable_layers > 0:
    for idx in range(args.image_encoder_trainable_layers):
        model.image_encoder.vision_model.encoder.layers[-1 - idx].requires_grad_(True)
        model.image_encoder.vision_model.encoder.layers[-1 - idx].to(torch.float32)
```

This enables fine-tuning only the final transformer layers of CLIP while keeping earlier layers frozen.

Sources: [fastcomposer/train.py:118-151](), [fastcomposer/train.py:195-209]()

---

## Training Objectives

FastComposer optimizes a composite loss function that combines standard diffusion denoising with object localization supervision:

```mermaid
graph TB
    subgraph "Forward Pass"
        BATCH["Training batch:<br/>images, captions,<br/>object_images, segmaps"]
        MODEL["model(batch, noise_scheduler)"]
        RETURN["return_dict:<br/>loss, denoise_loss,<br/>localization_loss"]
    end
    
    subgraph "Loss Components"
        DENOISE["denoise_loss<br/>MSE between predicted<br/>and actual noise"]
        LOCAL["localization_loss<br/>BalancedL1Loss on<br/>cross-attention maps"]
        WEIGHT["object_localization_weight<br/>default: 1e-3"]
    end
    
    subgraph "Total Loss"
        TOTAL["loss = denoise_loss +<br/>weight × localization_loss"]
    end
    
    BATCH --> MODEL
    MODEL --> RETURN
    RETURN --> DENOISE
    RETURN --> LOCAL
    DENOISE --> TOTAL
    LOCAL --> WEIGHT
    WEIGHT --> TOTAL
```

**Loss Computation Flow**

### Denoising Loss

The primary training objective is standard diffusion model denoising. During each training step at [fastcomposer/train.py:352-353]():

```python
return_dict = model(batch, noise_scheduler)
loss = return_dict["loss"]
```

The model's forward pass adds noise to the latent image, predicts the noise, and computes MSE loss between predicted and actual noise. This follows the standard DDPM training objective.

### Localization Loss

When `--object_localization` is enabled in [scripts/run_training.sh:51-53](), the training adds supervision on cross-attention maps:

```bash
--object_localization \
--object_localization_weight 1e-3 \
--object_localization_loss balanced_l1
```

The localization loss uses segmentation maps from the training data to supervise where the model should attend when generating specific subjects. The `BalancedL1Loss` ensures balanced supervision between object and background regions.

### Loss Tracking

During training, both components are tracked separately at [fastcomposer/train.py:359-372]():

- `denoise_loss`: Standard diffusion objective
- `localization_loss`: Attention map supervision (when enabled)

These are logged to Weights & Biases at [fastcomposer/train.py:389-396]() for monitoring training progress.

Sources: [fastcomposer/train.py:352-353](), [scripts/run_training.sh:51-53](), [fastcomposer/train.py:359-372](), [fastcomposer/train.py:389-396]()

---

## Training Enhancements

Several advanced techniques stabilize training and improve final model quality:

### Exponential Moving Average (EMA)

EMA maintains a smoothed copy of model weights that often generalizes better than the final training weights. When `--use_ema` is enabled, the training script at [fastcomposer/train.py:152-166]() initializes an EMA model:

```python
if args.use_ema:
    ema_unet = UNet2DConditionModel.from_pretrained(...)
    model.load_ema(ema_unet)
```

During training at [fastcomposer/train.py:385-386](), EMA weights are updated after each gradient step:

```python
if args.use_ema:
    model.module.ema_param.step(model.module.unet.parameters())
```

At the end of training at [fastcomposer/train.py:441-442](), EMA weights replace the final model weights:

```python
if args.use_ema:
    model.ema_param.copy_to(model.unet.parameters())
```

### Gradient Checkpointing

When `--gradient_checkpointing` is enabled at [fastcomposer/train.py:176-178](), the text encoder uses activation checkpointing to trade compute for memory:

```python
if args.gradient_checkpointing:
    if args.train_text_encoder:
        model.text_encoder.gradient_checkpointing_enable()
```

This allows training with larger batch sizes by recomputing activations during backpropagation instead of storing them.

### XFormers Memory Efficient Attention

When `--enable_xformers_memory_efficient_attention` is enabled at [fastcomposer/train.py:168-174](), the UNet uses optimized attention implementations:

```python
if args.enable_xformers_memory_efficient_attention:
    if is_xformers_available():
        model.unet.enable_xformers_memory_efficient_attention()
```

This significantly reduces memory usage during attention operations.

### TensorFloat32 Acceleration

On Ampere GPUs, TF32 can be enabled for faster matrix multiplications at [fastcomposer/train.py:182-183]():

```python
if args.allow_tf32:
    torch.backends.cuda.matmul.allow_tf32 = True
```

### Flash Attention Control

The training loop at [fastcomposer/train.py:349-351]() can disable flash attention during forward passes:

```python
with accelerator.accumulate(model), torch.backends.cuda.sdp_kernel(
    enable_flash=not args.disable_flashattention
):
```

This is controlled by the `--disable_flashattention` flag in [scripts/run_training.sh:45]().

Sources: [fastcomposer/train.py:152-166](), [fastcomposer/train.py:385-386](), [fastcomposer/train.py:441-442](), [fastcomposer/train.py:176-178](), [fastcomposer/train.py:168-174](), [fastcomposer/train.py:182-183](), [fastcomposer/train.py:349-351](), [scripts/run_training.sh:45]()

---

## Optimizer Configuration

The training script uses AdamW optimizer with separate learning rates for UNet and other components:

```mermaid
graph TB
    subgraph "Parameter Groups"
        UNET_P["unet.parameters()<br/>where requires_grad=True"]
        OTHER_P["other parameters<br/>postfuse, encoders"]
    end
    
    subgraph "Learning Rates"
        BASE["learning_rate<br/>base rate for non-UNet"]
        SCALE["unet_lr_scale<br/>multiplier for UNet"]
        UNET_LR["UNet LR = base × scale"]
    end
    
    subgraph "Optimizer"
        ADAMW["AdamW optimizer<br/>weight_decay, betas, eps"]
        PARAM_GROUPS["Parameter groups:<br/>1. UNet with scaled LR<br/>2. Others with base LR"]
    end
    
    subgraph "Scheduler"
        SCHED["get_scheduler()<br/>warmup + decay"]
        WARMUP["lr_warmup_steps"]
    end
    
    UNET_P --> PARAM_GROUPS
    OTHER_P --> PARAM_GROUPS
    BASE --> UNET_LR
    SCALE --> UNET_LR
    BASE --> PARAM_GROUPS
    UNET_LR --> PARAM_GROUPS
    PARAM_GROUPS --> ADAMW
    ADAMW --> SCHED
    WARMUP --> SCHED
```

**Optimizer Setup**

The optimizer is configured at [fastcomposer/train.py:195-209]() with two parameter groups:

```python
optimizer = optimizer_cls(
    [
        {"params": unet_params, "lr": args.learning_rate * args.unet_lr_scale},
        {"params": other_params, "lr": args.learning_rate},
    ],
    betas=(args.adam_beta1, args.adam_beta2),
    weight_decay=args.adam_weight_decay,
    eps=args.adam_epsilon,
)
```

### Parameter Groups

1. **UNet Parameters**: Receives `learning_rate × unet_lr_scale` (default scale = 1.0 in [scripts/run_training.sh:28]())
2. **Other Parameters**: PostFuse module, text encoder, image encoder receive base `learning_rate`

### Learning Rate Scheduling

A learning rate scheduler is created at [fastcomposer/train.py:250-255]() with warmup and decay:

```python
lr_scheduler = get_scheduler(
    args.lr_scheduler,
    optimizer=optimizer,
    num_warmup_steps=args.lr_warmup_steps * args.gradient_accumulation_steps,
    num_training_steps=args.max_train_steps * args.gradient_accumulation_steps,
)
```

The scheduler steps after each optimizer update at [fastcomposer/train.py:380]().

Sources: [fastcomposer/train.py:195-209](), [scripts/run_training.sh:28](), [fastcomposer/train.py:250-255](), [fastcomposer/train.py:380]()

---

## Checkpoint Management

The training system implements sophisticated checkpoint management with periodic saving and optional cleanup:

### Checkpoint Saving

Checkpoints are saved every `checkpointing_steps` (default: 200 in [scripts/run_training.sh:29]()) at [fastcomposer/train.py:401-409]():

```python
if global_step % args.checkpointing_steps == 0 and accelerator.is_local_main_process:
    save_path = os.path.join(args.output_dir, f"checkpoint-{global_step}")
    accelerator.save_state(save_path)
    logger.info(f"Saved state to {save_path}")
```

Each checkpoint directory contains:
- Model weights for all trainable components
- Optimizer state
- Learning rate scheduler state
- Random number generator states
- EMA weights (if enabled) via [fastcomposer/train.py:263-264]()

### Checkpoint Cleanup

To manage storage, the `--keep_only_last_checkpoint` flag enables automatic cleanup at [fastcomposer/train.py:410-422]():

```python
if args.keep_only_last_checkpoint:
    for file in os.listdir(args.output_dir):
        if file.startswith("checkpoint") and file != os.path.basename(save_path):
            ckpt_num = int(file.split("-")[1])
            if args.keep_interval is None or ckpt_num % args.keep_interval != 0:
                logger.info(f"Removing {file}")
                shutil.rmtree(os.path.join(args.output_dir, file))
```

The `--keep_interval` parameter (default: 10000 in [scripts/run_training.sh:33]()) preserves checkpoints at regular intervals (e.g., every 10000 steps) even when cleanup is enabled.

### Resume Training

Training can resume from a previous checkpoint using `--resume_from_checkpoint` at [fastcomposer/train.py:304-333]():

```python
if args.resume_from_checkpoint:
    if args.resume_from_checkpoint != "latest":
        path = os.path.basename(args.resume_from_checkpoint)
    else:
        # Get the most recent checkpoint
        dirs = os.listdir(args.output_dir)
        dirs = [d for d in dirs if d.startswith("checkpoint")]
        dirs = sorted(dirs, key=lambda x: int(x.split("-")[1]))
        path = dirs[-1] if len(dirs) > 0 else None
```

The script automatically finds the latest checkpoint when `--resume_from_checkpoint latest` is specified (as in [scripts/run_training.sh:54]()).

### Final Pipeline Export

After training completes, the model is exported as a Diffusers pipeline at [fastcomposer/train.py:437-445]():

```python
accelerator.wait_for_everyone()
if accelerator.is_main_process:
    model = accelerator.unwrap_model(model)
    if args.use_ema:
        model.ema_param.copy_to(model.unet.parameters())
    
    pipeline = model.to_pipeline()
    pipeline.save_pretrained(args.output_dir)
```

This creates a `pytorch_model.bin` file that can be loaded for inference without needing the training code.

Sources: [scripts/run_training.sh:29](), [fastcomposer/train.py:401-409](), [fastcomposer/train.py:263-264](), [fastcomposer/train.py:410-422](), [scripts/run_training.sh:33](), [fastcomposer/train.py:304-333](), [scripts/run_training.sh:54](), [fastcomposer/train.py:437-445]()

---

## Training Data Flow

The following diagram shows how training data flows through the system from dataset initialization to model input:

```mermaid
graph TB
    subgraph "Dataset Loading"
        FFHQ["FFHQ dataset path<br/>data/ffhq_wild_files"]
        TYPES["object_types filter<br/>e.g., 'person'"]
    end
    
    subgraph "Transform Pipeline"
        TRAIN_TRANS["get_train_transforms_with_segmap()<br/>Image + segmap transforms"]
        OBJ_TRANS["get_object_transforms()<br/>Object-specific transforms"]
        OBJ_PROC["get_object_processor()<br/>Background handling"]
    end
    
    subgraph "Dataset Construction"
        FC_DATASET["FastComposerDataset<br/>__init__ + __getitem__"]
        PARAMS["max_num_objects=4<br/>object_appear_prob=0.9<br/>uncondition_prob=0.1<br/>text_only_prob"]
    end
    
    subgraph "DataLoader"
        LOADER["get_data_loader()<br/>train_batch_size=16"]
        DIST["Distributed sampling<br/>across 8 GPUs"]
    end
    
    subgraph "Training Batch"
        BATCH["Batch dict:<br/>pixel_values<br/>input_ids<br/>object_pixel_values<br/>image_token_mask<br/>segmentation_mask"]
    end
    
    FFHQ --> FC_DATASET
    TYPES --> FC_DATASET
    TRAIN_TRANS --> FC_DATASET
    OBJ_TRANS --> FC_DATASET
    OBJ_PROC --> FC_DATASET
    PARAMS --> FC_DATASET
    FC_DATASET --> LOADER
    LOADER --> DIST
    DIST --> BATCH
```

**Data Pipeline Configuration**

The data pipeline is initialized at [fastcomposer/train.py:211-239]():

1. **Transform Creation** ([train.py:211-213]()): Separate transforms for full images with segmaps, object crops, and object background processing
2. **Dataset Instantiation** ([train.py:221-237]()): `FastComposerDataset` with probabilistic conditioning parameters
3. **DataLoader Creation** ([train.py:239]()): Wraps dataset with distributed sampling

The dataset applies several probabilistic strategies during training:
- `object_appear_prob=0.9`: Objects appear in 90% of samples
- `uncondition_prob=0.1`: 10% of samples are fully unconditioned (for classifier-free guidance)
- `text_only_prob`: Probability of text-only conditioning without object images
- `mask_loss_prob=0.5`: 50% of batches include mask supervision

These probabilities enable the model to learn classifier-free guidance and handle various conditioning scenarios during inference.

Sources: [fastcomposer/train.py:211-239](), [scripts/run_training.sh:38-50]()

---

## Experiment Tracking

Training progress is tracked using Weights & Biases integration:

### Tracker Initialization

The tracker is initialized at [fastcomposer/train.py:277-278]() on the main process:

```python
if accelerator.is_main_process:
    accelerator.init_trackers("FastComposer", config=vars(args))
```

### Logged Metrics

Three primary metrics are logged at [fastcomposer/train.py:389-396]():

```python
accelerator.log(
    {
        "train_loss": train_loss,
        "denoise_loss": denoise_loss,
        "localization_loss": localization_loss,
    },
    step=global_step,
)
```

The progress bar also displays real-time metrics at [fastcomposer/train.py:424-432]():
- `l_noise`: Instantaneous denoising loss
- `l_loc`: Instantaneous localization loss (when enabled)
- `lr`: Current learning rate

### Environment Configuration

The experiment name is set via environment variable in [scripts/run_training.sh:1-2]():

```bash
export WANDB_NAME=postfuse-localize-ffhq-1_5-1e-5
export WANDB_DISABLE_SERVICE=true
```

Sources: [fastcomposer/train.py:277-278](), [fastcomposer/train.py:389-396](), [fastcomposer/train.py:424-432](), [scripts/run_training.sh:1-2]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/model.py](fastcomposer/model.py)
- [fastcomposer/train.py](fastcomposer/train.py)

</details>



## Purpose and Scope

This document describes the detailed mechanics of the FastComposer training loop, including the forward pass through the model, loss computation (denoising loss and object localization loss), backpropagation, gradient clipping, and EMA parameter updates. This page focuses on what happens during each training iteration.

For information about executing training (shell scripts, distributed setup, and hardware configuration), see [Running Training](#4.3). For a comprehensive list of training hyperparameters and configuration options, see [Training Configuration](#4.4). For dataset preparation and loading, see [Data Preparation](#4.2).

---

## Training Loop Overview

The training pipeline follows a standard PyTorch training loop structure, enhanced with Hugging Face Accelerate for distributed training and mixed precision. Each iteration performs a forward pass through the model, computes combined losses, backpropagates gradients, and updates model parameters.

**Training Loop Flow Diagram**

```mermaid
graph TB
    Start["Start Training Loop"]
    LoadBatch["Load Batch from<br/>FastComposerDataset"]
    Forward["Model Forward Pass<br/>model(batch, noise_scheduler)"]
    ComputeLoss["Compute Combined Loss<br/>denoise_loss + localization_loss"]
    Backward["Backpropagation<br/>accelerator.backward(loss)"]
    ClipGrad["Gradient Clipping<br/>accelerator.clip_grad_norm_()"]
    OptStep["Optimizer Step<br/>optimizer.step()"]
    LRStep["LR Scheduler Step<br/>lr_scheduler.step()"]
    EMAUpdate["EMA Update<br/>ema_param.step()"]
    CheckSync["accelerator.sync_gradients?"]
    LogMetrics["Log Metrics to W&B"]
    CheckCkpt["Checkpoint Step?"]
    SaveCkpt["Save Checkpoint<br/>accelerator.save_state()"]
    CheckDone["Max Steps Reached?"]
    End["End Training"]
    
    Start --> LoadBatch
    LoadBatch --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> ClipGrad
    ClipGrad --> OptStep
    OptStep --> LRStep
    LRStep --> CheckSync
    CheckSync -->|"Yes"| EMAUpdate
    CheckSync -->|"No"| LoadBatch
    EMAUpdate --> LogMetrics
    LogMetrics --> CheckCkpt
    CheckCkpt -->|"Yes"| SaveCkpt
    CheckCkpt -->|"No"| CheckDone
    SaveCkpt --> CheckDone
    CheckDone -->|"No"| LoadBatch
    CheckDone -->|"Yes"| End
```

Sources: [fastcomposer/train.py:341-435]()

---

## Main Training Loop Structure

The training loop is implemented in [fastcomposer/train.py:341-435](). It iterates over epochs and batches, with gradient accumulation support for larger effective batch sizes.

### Loop Initialization

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `progress_bar` | tqdm progress bar tracking global steps | [train.py:336-339]() |
| `global_step` | Total optimization steps across all epochs | [train.py:300]() |
| `train_loss` | Accumulated loss for logging | [train.py:343]() |
| `denoise_loss` | Accumulated denoising loss component | [train.py:344]() |
| `localization_loss` | Accumulated localization loss component | [train.py:345]() |

### Iteration Structure

Each training iteration operates within an `accelerator.accumulate(model)` context manager that handles gradient accumulation and synchronization across distributed processes:

```python
with accelerator.accumulate(model), torch.backends.cuda.sdp_kernel(
    enable_flash=not args.disable_flashattention
):
    return_dict = model(batch, noise_scheduler)
    loss = return_dict["loss"]
    # ... loss gathering and backpropagation
```

The `torch.backends.cuda.sdp_kernel` context enables or disables Flash Attention based on configuration.

Sources: [fastcomposer/train.py:341-435]()

---

## Forward Pass

The forward pass is implemented in [fastcomposer/model.py:496-584]() and performs the complete diffusion model training objective.

**Forward Pass Data Flow**

```mermaid
graph TB
    subgraph "Input Processing"
        Input["Batch Dictionary<br/>{pixel_values, input_ids,<br/>image_token_mask, etc.}"]
        PixelVals["pixel_values<br/>(b, c, h, w)"]
        InputIDs["input_ids<br/>(b, seq_len)"]
        ObjPixels["object_pixel_values<br/>(b, max_objs, c, h, w)"]
    end
    
    subgraph "Latent Encoding"
        VAEEncode["VAE Encoder<br/>vae.encode()"]
        Latents["latents<br/>(b, 4, h/8, w/8)"]
        AddNoise["Add Noise<br/>noise_scheduler.add_noise()"]
        NoisyLatents["noisy_latents<br/>(b, 4, h/8, w/8)"]
    end
    
    subgraph "Text & Image Encoding"
        ImgEnc["Image Encoder<br/>FastComposerCLIPImageEncoder"]
        ObjEmbeds["object_embeds<br/>(b, max_objs, 1, dim)"]
        TxtEnc["Text Encoder<br/>FastComposerTextEncoder"]
        TxtEmbeds["text_embeds<br/>(b, seq_len, dim)"]
        PostFuse["PostFuse Module<br/>FastComposerPostfuseModule"]
        FusedEmbeds["encoder_hidden_states<br/>(b, seq_len, dim)"]
    end
    
    subgraph "Denoising & Loss"
        UNet["UNet2DConditionModel<br/>unet(noisy_latents, timesteps, ...)"]
        Pred["pred<br/>(b, 4, h/8, w/8)"]
        Target["target<br/>(noise or velocity)"]
        MSE["MSE Loss<br/>F.mse_loss()"]
        DenoiseLoss["denoise_loss"]
    end
    
    Input --> PixelVals
    Input --> InputIDs
    Input --> ObjPixels
    
    PixelVals --> VAEEncode
    VAEEncode --> Latents
    Latents --> AddNoise
    AddNoise --> NoisyLatents
    
    ObjPixels --> ImgEnc
    ImgEnc --> ObjEmbeds
    InputIDs --> TxtEnc
    ObjEmbeds --> TxtEnc
    TxtEnc --> TxtEmbeds
    TxtEmbeds --> PostFuse
    ObjEmbeds --> PostFuse
    PostFuse --> FusedEmbeds
    
    NoisyLatents --> UNet
    FusedEmbeds --> UNet
    UNet --> Pred
    Target --> MSE
    Pred --> MSE
    MSE --> DenoiseLoss
```

Sources: [fastcomposer/model.py:496-584]()

### Latent Space Encoding

The forward pass begins by encoding input images into the VAE latent space:

1. **VAE Encoding** [model.py:503-507](): Images are encoded using the VAE encoder
   - Input: `pixel_values` with shape `(batch_size, 3, 512, 512)`
   - Output: `latents` with shape `(batch_size, 4, 64, 64)`
   - Scaling: Latents are scaled by `vae.config.scaling_factor` (typically 0.18215)

2. **Noise Addition** [model.py:509-520](): Implements the forward diffusion process
   - Sample Gaussian noise: `noise = torch.randn_like(latents)`
   - Sample random timesteps: `t ~ Uniform(0, num_train_timesteps)`
   - Add noise: `noisy_latents = sqrt(alpha_t) * latents + sqrt(1 - alpha_t) * noise`

### Encoder Processing

Two encoders process the text and reference images:

1. **Image Encoder** [model.py:523](): `FastComposerCLIPImageEncoder` processes reference object images
   - Input: `object_pixel_values` with shape `(b, max_num_objects, 3, h, w)`
   - Resizes to CLIP input size (224x224) and normalizes
   - Extracts CLIP vision features and projects to embedding space
   - Output: `object_embeds` with shape `(b, max_num_objects, 1, 768)`

2. **Text Encoder** [model.py:525-529](): `FastComposerTextEncoder` processes text with object integration
   - Takes `input_ids` and integrates `object_embeds` at `<|image|>` token positions
   - Uses `image_token_mask` to identify where to insert object features
   - Output: `encoder_hidden_states` with shape `(b, seq_len, 768)`

3. **PostFuse Module** [model.py:531-536](): Additional fusion layer
   - Performs MLP-based fusion of text and object embeddings
   - Applies residual connections and layer normalization
   - Refines the combined representations

Sources: [fastcomposer/model.py:496-536]()

### Target Preparation

The training target depends on the noise scheduler's prediction type [model.py:538-546]():

| Prediction Type | Target | Description |
|-----------------|--------|-------------|
| `"epsilon"` | `noise` | Predict the noise added to latents |
| `"v_prediction"` | `velocity` | Predict velocity parameterization |

The velocity is computed as: `v = sqrt(alpha_t) * noise - sqrt(1 - alpha_t) * latents`

### UNet Prediction

The UNet performs denoising prediction [model.py:548]():

```python
pred = self.unet(noisy_latents, timesteps, encoder_hidden_states).sample
```

**Inputs:**
- `noisy_latents`: Noisy latent representations
- `timesteps`: Diffusion timestep for each sample
- `encoder_hidden_states`: Fused text and object embeddings from PostFuse module

**Output:**
- `pred`: Predicted noise or velocity with shape `(b, 4, 64, 64)`

Sources: [fastcomposer/model.py:496-548]()

---

## Loss Computation

FastComposer combines two loss components: denoising loss (required) and localization loss (optional).

**Loss Computation Flow**

```mermaid
graph TB
    subgraph "Denoising Loss"
        Pred["UNet Prediction<br/>pred"]
        Target["Target<br/>(noise or velocity)"]
        MaskCheck{"mask_loss enabled<br/>and random < mask_loss_prob?"}
        ApplyMask["Apply Object Mask<br/>F.interpolate(segmaps)"]
        MSELoss["MSE Loss<br/>F.mse_loss(pred, target)"]
        DenoiseLoss["denoise_loss"]
    end
    
    subgraph "Localization Loss (Optional)"
        LocCheck{"object_localization<br/>enabled?"}
        CrossAttn["Cross-Attention Scores<br/>unet.cross_attention_scores"]
        ObjSegmaps["Object Segmentation Maps<br/>object_segmaps"]
        TokenIdx["Image Token Indices<br/>image_token_idx"]
        BalancedL1["BalancedL1Loss<br/>balance object/background"]
        LocLoss["localization_loss"]
    end
    
    subgraph "Combined Loss"
        WeightLoc["Weight Localization Loss<br/>object_localization_weight"]
        CombineLoss["Total Loss<br/>denoise + weighted_loc"]
        FinalLoss["loss"]
    end
    
    Pred --> MaskCheck
    Target --> MaskCheck
    MaskCheck -->|"Yes"| ApplyMask
    MaskCheck -->|"No"| MSELoss
    ApplyMask --> MSELoss
    MSELoss --> DenoiseLoss
    
    LocCheck -->|"Yes"| CrossAttn
    CrossAttn --> BalancedL1
    ObjSegmaps --> BalancedL1
    TokenIdx --> BalancedL1
    BalancedL1 --> LocLoss
    
    DenoiseLoss --> CombineLoss
    LocLoss --> WeightLoc
    WeightLoc --> CombineLoss
    CombineLoss --> FinalLoss
```

Sources: [fastcomposer/model.py:550-584]()

### Denoising Loss

The primary training objective is the denoising loss [model.py:550-562]():

```python
denoise_loss = F.mse_loss(pred.float(), target.float(), reduction="mean")
```

**Optional Mask Loss** [model.py:550-560](): When enabled with probability `mask_loss_prob`, the loss is masked to focus on object regions:

1. Compute object mask: `mask = (object_segmaps.sum(dim=1) > 0).float()`
2. Interpolate mask to prediction resolution
3. Apply mask: `pred = pred * mask` and `target = target * mask`

This encourages the model to focus on regions containing objects rather than background.

### Object Localization Loss

When `object_localization=True`, an additional loss supervises cross-attention maps [model.py:566-579]():

**Localization Loss Components:**

| Component | Function | Code Reference |
|-----------|----------|----------------|
| `cross_attention_scores` | Attention maps from UNet layers | [model.py:441-444]() |
| `object_segmaps` | Ground truth object masks | Batch input |
| `image_token_idx` | Token positions for `<|image|>` | Batch input |
| `BalancedL1Loss` | Custom loss balancing object/background | [model.py:325-348]() |

**Loss Computation Process** [model.py:351-416]():

1. **Attention Extraction**: Cross-attention scores are collected from specified UNet layers during forward pass
2. **Segmap Resizing**: Object segmentation maps are interpolated to match attention resolution
3. **Token Gathering**: Attention weights at `<|image|>` token positions are extracted
4. **Balanced Loss**: Computes difference between background attention and object attention:
   ```
   loss = (attn * background_mask).mean() - (attn * object_mask).mean()
   ```
5. **Aggregation**: Losses are averaged across layers specified by `localization_layers`

The localization loss encourages the model to attend to correct spatial regions when generating objects.

**Combined Loss** [model.py:578]():
```python
loss = object_localization_weight * localization_loss + denoise_loss
```

Sources: [fastcomposer/model.py:325-416](), [fastcomposer/model.py:550-584]()

---

## Backpropagation and Optimization

After computing the loss, gradients are computed and model parameters are updated [train.py:374-381]().

**Optimization Step Sequence**

```mermaid
graph LR
    Loss["Computed Loss"] --> Backward["accelerator.backward(loss)"]
    Backward --> SyncCheck{"accelerator.sync_gradients?"}
    SyncCheck -->|"Yes (end of accumulation)"| ClipGrad["Clip Gradients<br/>accelerator.clip_grad_norm_()"]
    SyncCheck -->|"No (accumulating)"| Skip["Skip Updates"]
    ClipGrad --> OptStep["optimizer.step()"]
    OptStep --> LRStep["lr_scheduler.step()"]
    LRStep --> ZeroGrad["optimizer.zero_grad()"]
    ZeroGrad --> Continue["Continue Training"]
    Skip --> Continue
```

Sources: [fastcomposer/train.py:374-381]()

### Gradient Computation

**Backpropagation** [train.py:375]():
```python
accelerator.backward(loss)
```

The `accelerator.backward()` method handles:
- Mixed precision automatic casting
- Gradient scaling for numerical stability
- Distributed gradient synchronization across GPUs

### Gradient Clipping

**Conditional Gradient Clipping** [train.py:376-377]():
```python
if accelerator.sync_gradients:
    accelerator.clip_grad_norm_(parameters, args.max_grad_norm)
```

Gradient clipping only occurs when `accelerator.sync_gradients=True`, which happens after completing gradient accumulation steps. The default `max_grad_norm=1.0` prevents exploding gradients.

### Parameter Updates

**Optimizer Step** [train.py:379]():
```python
optimizer.step()
```

Updates model parameters using AdamW optimizer with separate learning rates:
- UNet parameters: `learning_rate * unet_lr_scale`
- Other parameters (PostFuse, encoders): `learning_rate`

**Learning Rate Scheduling** [train.py:380]():
```python
lr_scheduler.step()
```

Applies the configured learning rate schedule (e.g., constant, linear, cosine) after each optimization step.

**Zero Gradients** [train.py:381]():
```python
optimizer.zero_grad()
```

Resets accumulated gradients for the next iteration.

Sources: [fastcomposer/train.py:374-381](), [fastcomposer/train.py:193-209]()

---

## EMA Updates

When `use_ema=True`, the training loop maintains exponential moving average weights for the UNet [train.py:384-387]().

**EMA Update Process:**

```mermaid
graph LR
    SyncCheck{"accelerator.sync_gradients?"}
    SyncCheck -->|"Yes"| EMAStep["EMA Parameter Update<br/>ema_param.step(unet.parameters())"]
    SyncCheck -->|"No"| Skip["Skip EMA Update"]
    EMAStep --> Continue["Continue Training"]
    Skip --> Continue
```

**EMA Update Formula:**
```python
ema_weights = decay * ema_weights + (1 - decay) * current_weights
```

The EMA decay rate is typically set to 0.9999, providing a slowly-updating averaged version of the model that often produces more stable results during inference.

**EMA Initialization** [train.py:152-167]():
- EMA UNet is loaded from pretrained checkpoint
- If resuming from checkpoint, EMA state is loaded separately
- EMA parameters are registered for checkpointing with `accelerator.register_for_checkpointing()`

**Final EMA Application** [train.py:441-442]():
At the end of training, EMA weights are copied to the main model:
```python
model.ema_param.copy_to(model.unet.parameters())
```

Sources: [fastcomposer/train.py:152-167](), [fastcomposer/train.py:384-387](), [fastcomposer/train.py:441-442]()

---

## Logging and Monitoring

Training metrics are logged to Weights & Biases (or other configured trackers) at each optimization step [train.py:389-399]().

### Logged Metrics

| Metric | Description | Code Reference |
|--------|-------------|----------------|
| `train_loss` | Combined loss (denoise + localization) | [train.py:391]() |
| `denoise_loss` | MSE between prediction and target | [train.py:392]() |
| `localization_loss` | Attention supervision loss | [train.py:393]() |
| `lr` | Current learning rate | [train.py:426]() |

**Loss Gathering:**
Losses are gathered across all processes using `accelerator.gather()` to compute accurate averages in distributed settings:

```python
avg_loss = accelerator.gather(loss.repeat(args.train_batch_size)).mean()
```

The `.repeat(args.train_batch_size)` ensures proper averaging when the last batch has fewer samples.

**Progress Bar Display** [train.py:424-432]():
The tqdm progress bar shows real-time metrics:
- `l_noise`: Current denoising loss
- `l_loc`: Current localization loss (if enabled)
- `lr`: Current learning rate

Sources: [fastcomposer/train.py:356-399](), [fastcomposer/train.py:424-432]()

---

## Checkpointing

Checkpoints are saved periodically to preserve training state [train.py:401-422]().

**Checkpoint Saving Flow**

```mermaid
graph TB
    Check{"global_step %<br/>checkpointing_steps == 0?"}
    Check -->|"Yes"| IsMain{"accelerator.is_local_main_process?"}
    Check -->|"No"| Continue["Continue Training"]
    IsMain -->|"Yes"| SaveState["Save State<br/>accelerator.save_state()"]
    IsMain -->|"No"| Continue
    SaveState --> KeepCheck{"keep_only_last_checkpoint?"}
    KeepCheck -->|"Yes"| RemoveOld["Remove Old Checkpoints<br/>(respect keep_interval)"]
    KeepCheck -->|"No"| Continue
    RemoveOld --> Continue
```

Sources: [fastcomposer/train.py:401-422]()

### Checkpoint Contents

Each checkpoint directory contains:

| File/Directory | Contents | Description |
|----------------|----------|-------------|
| `pytorch_model.bin` | Model state dict | All trainable parameters |
| `optimizer.bin` | Optimizer state | AdamW momentum and variance |
| `scheduler.bin` | LR scheduler state | Step count and schedule info |
| `random_states_*.pkl` | Random states | RNG states for reproducibility |
| `custom_checkpoint_0.pkl` | EMA state | EMA parameters (if enabled) |

### Checkpoint Management

**Checkpoint Frequency** [train.py:402]():
Checkpoints are saved every `checkpointing_steps` optimization steps (default: 200).

**Checkpoint Retention** [train.py:410-422]():
When `keep_only_last_checkpoint=True`, old checkpoints are removed except:
- The most recent checkpoint
- Checkpoints at intervals of `keep_interval` (if specified)

This prevents excessive disk usage during long training runs.

### Resume from Checkpoint

Training can be resumed from a saved checkpoint [train.py:304-333]():

1. **Load State**: `accelerator.load_state()` restores all training state
2. **Extract Step**: Parse `global_step` from checkpoint directory name
3. **Move to Device**: Ensure all parameters are on the correct device
4. **Resume Epoch/Step**: Calculate which epoch and step to resume from

Sources: [fastcomposer/train.py:304-333](), [fastcomposer/train.py:401-422]()

---

## Pipeline Conversion

After training completes, the model is converted to a `StableDiffusionPipeline` for inference [train.py:437-445]().

**Post-Training Pipeline Creation:**

```mermaid
graph LR
    UnwrapModel["Unwrap Model<br/>accelerator.unwrap_model()"] --> CopyEMA{"use_ema?"}
    CopyEMA -->|"Yes"| ApplyEMA["Copy EMA Weights<br/>ema_param.copy_to(unet.parameters())"]
    CopyEMA -->|"No"| CreatePipe["Create Pipeline<br/>model.to_pipeline()"]
    ApplyEMA --> CreatePipe
    CreatePipe --> SavePipe["Save Pipeline<br/>pipeline.save_pretrained()"]
    SavePipe --> End["Training Complete"]
```

**Pipeline Components** [model.py:479-494]():
The `to_pipeline()` method creates a `StableDiffusionPipeline` containing:
- `text_encoder`: `FastComposerTextEncoder`
- `vae`: `AutoencoderKL`
- `unet`: `UNet2DConditionModel` (with EMA weights if enabled)
- `image_encoder`: `FastComposerCLIPImageEncoder`
- `postfuse_module`: `FastComposerPostfuseModule`

The saved pipeline can be loaded for inference using the custom pipeline class. See [Inference Pipeline](#5.1) for details on how the pipeline is used for generation.

Sources: [fastcomposer/train.py:437-445](), [fastcomposer/model.py:479-494]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/data.py](fastcomposer/data.py)
- [scripts/run_training.sh](scripts/run_training.sh)

</details>



## Purpose and Scope

This document describes how to prepare training data for FastComposer, including the FFHQ dataset structure, segmentation maps, and metadata format. It covers the expected directory layout, file formats, and data organization required by the `FastComposerDataset` class.

For information about the training loop and how this data is used during training, see [Training Pipeline](#4.1). For details about data augmentation and preprocessing transforms, see [Data Processing](#3.3).

---

## Overview

FastComposer training requires three types of files for each training image:

| File Type | Extension | Content | Usage |
|-----------|-----------|---------|-------|
| **Image** | `.jpg` | RGB training image (512×512 or larger) | Main training target for generation |
| **Metadata** | `.json` | Caption and object segment information | Text conditioning and object localization |
| **Segmentation** | `.npy` | Pixel-wise object IDs | Spatial supervision for cross-attention |

The training pipeline uses the `FastComposerDataset` class [fastcomposer/data.py:153-383]() to load and preprocess this data during training.

**Sources:** [fastcomposer/data.py:365-382](), [README.md:54-60]()

---

## FFHQ Dataset Download

The official FFHQ training dataset is hosted on HuggingFace and can be downloaded as follows:

```bash
cd data
wget https://huggingface.co/datasets/mit-han-lab/ffhq-fastcomposer/resolve/main/ffhq_fastcomposer.tgz
tar -xvzf ffhq_fastcomposer.tgz
```

This creates the directory `data/ffhq_wild_files` which is referenced in the training script [scripts/run_training.sh:5]() as `DATASET_PATH`.

**Sources:** [README.md:54-60](), [scripts/run_training.sh:5]()

---

## Directory Structure

### File Organization

The dataset follows a chunked directory structure to avoid filesystem limitations with large numbers of files in a single directory:

```
data/ffhq_wild_files/
├── image_ids.txt              # All image IDs (one per line)
├── image_ids_train.txt        # Training split IDs
├── image_ids_test.txt         # Test split IDs
├── 00000/                     # Chunk folder (first 5 chars of ID)
│   ├── 00000.jpg
│   ├── 00000.json
│   ├── 00000.npy
│   ├── 00001.jpg
│   ├── 00001.json
│   └── 00001.npy
├── 00002/
│   ├── 00002.jpg
│   ├── 00002.json
│   └── 00002.npy
└── ...
```

### Directory Structure Diagram

```mermaid
graph TB
    Root["data/ffhq_wild_files/"]
    
    subgraph "Split Files"
        IDs["image_ids.txt<br/>Complete list"]
        Train["image_ids_train.txt<br/>Training subset"]
        Test["image_ids_test.txt<br/>Test subset"]
    end
    
    subgraph "Chunk: 00000/"
        Chunk0["Chunk folder<br/>first 5 chars"]
        Img0["00000.jpg<br/>RGB image"]
        Meta0["00000.json<br/>Metadata"]
        Seg0["00000.npy<br/>Segmentation"]
    end
    
    subgraph "Chunk: 00002/"
        Chunk2["Chunk folder"]
        Img2["00002.jpg"]
        Meta2["00002.json"]
        Seg2["00002.npy"]
    end
    
    Root --> IDs
    Root --> Train
    Root --> Test
    Root --> Chunk0
    Root --> Chunk2
    
    Chunk0 --> Img0
    Chunk0 --> Meta0
    Chunk0 --> Seg0
    
    Chunk2 --> Img2
    Chunk2 --> Meta2
    Chunk2 --> Seg2
    
    style Root fill:#f9f9f9
    style Chunk0 fill:#e8f4f8
    style Chunk2 fill:#e8f4f8
```

**Dataset Loading Logic:**

The `FastComposerDataset` constructor [fastcomposer/data.py:187-197]() reads the appropriate split file based on the `split` parameter:
- `split="all"` → `image_ids.txt`
- `split="train"` → `image_ids_train.txt`
- `split="test"` → `image_ids_test.txt`

For each image ID, the dataset constructs file paths using the chunk prefix [fastcomposer/data.py:366-370]():
```python
chunk = image_id[:5]  # First 5 characters
image_path = os.path.join(root, chunk, image_id + ".jpg")
info_path = os.path.join(root, chunk, image_id + ".json")
segmap_path = os.path.join(root, chunk, image_id + ".npy")
```

**Sources:** [fastcomposer/data.py:187-197](), [fastcomposer/data.py:365-370]()

---

## Metadata Format

### JSON Structure

Each `.json` file contains metadata for one training image with the following structure:

```json
{
  "caption": "A person in a blue shirt and glasses",
  "segments": [
    {
      "id": 1,
      "start": 2,
      "end": 8,
      "bbox": [50, 30, 450, 480],
      "coco_label": "person"
    },
    {
      "id": 2,
      "start": 14,
      "end": 25,
      "bbox": [100, 80, 300, 250],
      "coco_label": "glasses"
    }
  ]
}
```

### Metadata Fields

| Field | Type | Description |
|-------|------|-------------|
| `caption` | string | Natural language description of the image |
| `segments` | array | List of object segments in the image |

### Segment Object Fields

| Field | Type | Description | Usage |
|-------|------|-------------|-------|
| `id` | int | Unique segment ID matching the segmentation map | Links to `.npy` segmentation pixels |
| `start` | int | Character start position of object phrase in caption | Token position calculation |
| `end` | int | Character end position of object phrase in caption | `<\|image\|>` token insertion point |
| `bbox` | [h1, w1, h2, w2] | Bounding box coordinates in pixels | Object extraction region |
| `coco_label` | string | Object category (e.g., "person", "car") | Optional filtering by `object_types` |

### Token Insertion Logic

The `_tokenize_and_mask_noun_phrases_ends` method [fastcomposer/data.py:229-265]() uses the `end` position to insert the special `<|image|>` token after each object phrase:

```mermaid
graph LR
    subgraph "Caption Processing"
        C1["Original caption:<br/>'A person in a shirt'"]
        C2["Insert token at end=8:<br/>'A person<|image|> in a shirt'"]
        C3["Tokenize with<br/>CLIPTokenizer"]
        C4["Mark position before<br/>image token as True"]
    end
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    subgraph "Output"
        O1["input_ids:<br/>[49406, 320, 2533, ...]"]
        O2["image_token_mask:<br/>[F, F, T, F, ...]"]
    end
    
    C4 --> O1
    C4 --> O2
```

**Sources:** [fastcomposer/data.py:229-265]()

---

## Segmentation Maps

### Format

Segmentation maps are stored as NumPy arrays (`.npy` files) with dtype `int32` or `int64`. Each pixel value corresponds to a segment ID from the metadata:

- **Shape:** `(H, W)` matching the image dimensions
- **Values:** Integer segment IDs (0 = background, 1+ = object segments)
- **Loading:** [fastcomposer/data.py:376]() uses `torch.from_numpy(np.load(segmap_path))`

### Segmentation Map Usage

```mermaid
graph TB
    subgraph "Loading Process"
        NPY["segmap.npy<br/>NumPy array<br/>(512, 512)"]
        Torch["torch.Tensor<br/>Long dtype"]
        Transform["train_transforms()<br/>Resize + augment"]
        Final["transformed_segmap<br/>Matches pixel_values size"]
    end
    
    subgraph "Object Extraction"
        JSON["metadata.json<br/>segment id=1, bbox=[...]"]
        Extract["object_segmaps.append()<br/>segmap == id"]
        Mask["Binary mask<br/>(512, 512) bool"]
    end
    
    subgraph "Supervision"
        Attn["Cross-attention maps<br/>from UNet"]
        Loss["BalancedL1Loss<br/>Localization supervision"]
    end
    
    NPY --> Torch
    Torch --> Transform
    Transform --> Final
    
    JSON --> Extract
    Final --> Extract
    Extract --> Mask
    
    Mask --> Loss
    Attn --> Loss
```

The segmentation map is used in two ways:

1. **Object Extraction:** [fastcomposer/data.py:312]() creates binary masks `object_segmaps.append(transformed_segmap == id)` for each object
2. **Localization Loss:** [fastcomposer/data.py:360]() provides ground truth spatial locations for supervising cross-attention during training (see [Training Pipeline](#4.1))

**Sources:** [fastcomposer/data.py:268-363](), [fastcomposer/data.py:376]()

---

## Data Loading Pipeline

### From Disk to Model

```mermaid
graph TB
    subgraph "Filesystem"
        IMG["image_id.jpg"]
        JSON["image_id.json"]
        SEG["image_id.npy"]
    end
    
    subgraph "FastComposerDataset.__getitem__"
        Load["read_image()<br/>ImageReadMode.RGB"]
        LoadJSON["json.load()"]
        LoadSeg["np.load()"]
        Preprocess["preprocess()<br/>Apply transforms"]
    end
    
    subgraph "Preprocessing Steps"
        Filter["Filter segments<br/>by object_types"]
        Prob["Apply probabilistic<br/>conditioning"]
        Trans["train_transforms()<br/>Resize, normalize"]
        ObjProc["object_processor()<br/>Extract objects"]
        Token["Tokenize caption<br/>Insert image tokens"]
    end
    
    subgraph "Batch Output"
        PV["pixel_values<br/>(B, 3, 512, 512)"]
        IDS["input_ids<br/>(B, 77)"]
        OPV["object_pixel_values<br/>(B, 4, 3, 224, 224)"]
        OSM["object_segmaps<br/>(B, 4, 512, 512)"]
    end
    
    IMG --> Load
    JSON --> LoadJSON
    SEG --> LoadSeg
    
    Load --> Preprocess
    LoadJSON --> Preprocess
    LoadSeg --> Preprocess
    
    Preprocess --> Filter
    Filter --> Prob
    Prob --> Trans
    Trans --> ObjProc
    ObjProc --> Token
    
    Token --> PV
    Token --> IDS
    Token --> OPV
    Token --> OSM
```

### Key Processing Steps

| Step | Location | Description |
|------|----------|-------------|
| **Load files** | [fastcomposer/data.py:365-376]() | Read image, JSON metadata, and segmentation map |
| **Filter segments** | [fastcomposer/data.py:272-277]() | Keep only segments matching `object_types` if specified |
| **Probabilistic conditioning** | [fastcomposer/data.py:284-295]() | Apply `uncondition_prob`, `text_only_prob`, `object_appear_prob` |
| **Sample objects** | [fastcomposer/data.py:297-299]() | Randomly sample up to `max_num_objects` if too many |
| **Transform image** | [fastcomposer/data.py:279]() | Resize to `train_resolution` (512×512), normalize |
| **Extract objects** | [fastcomposer/data.py:303-312]() | Use `object_processor` to extract object regions |
| **Tokenize caption** | [fastcomposer/data.py:314-316]() | Insert `<|image|>` tokens and create masks |
| **Pad tensors** | [fastcomposer/data.py:332-340]() | Pad to `max_num_objects` with zeros |

**Sources:** [fastcomposer/data.py:268-363]()

---

## Dataset Splits

### Split Files

The dataset provides predefined train/test splits through text files:

- **`image_ids.txt`**: All image IDs in the dataset
- **`image_ids_train.txt`**: IDs designated for training
- **`image_ids_test.txt`**: IDs designated for evaluation

Each file contains one image ID per line (e.g., `00000`, `00001`, `00002`).

### Split Selection

The `split` parameter in `FastComposerDataset` [fastcomposer/data.py:169]() controls which split to load:

```python
FastComposerDataset(
    root="data/ffhq_wild_files",
    split="train",  # or "test" or "all"
    ...
)
```

During training [scripts/run_training.sh:21](), the entire dataset is typically used (default `split="all"`).

**Sources:** [fastcomposer/data.py:187-197](), [scripts/run_training.sh:21]()

---

## Object Filtering

### By Object Type

The `object_types` parameter [scripts/run_training.sh:48]() filters segments to include only specific COCO categories:

```bash
--object_types person
```

This is implemented in two places:
1. **During loading** [fastcomposer/data.py:272-277](): Filters segments by `coco_label`
2. **At initialization** [fastcomposer/data.py:212-217](): Can filter entire images if `min_num_objects` is set

### By Object Count

The `min_num_objects` parameter [fastcomposer/data.py:202-221]() filters out images with too few objects:

```python
FastComposerDataset(
    root=...,
    min_num_objects=2,  # Only include images with 2+ objects
    object_types=["person"],  # Only count person objects
    ...
)
```

This is useful for ensuring the dataset contains sufficient multi-object examples.

**Sources:** [fastcomposer/data.py:202-221](), [fastcomposer/data.py:272-277](), [scripts/run_training.sh:48]()

---

## Training Configuration

### Key Dataset Parameters

The following parameters from [scripts/run_training.sh]() control data preparation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--dataset_name` | `data/ffhq_wild_files` | Root directory for training data |
| `--max_num_objects` | `4` | Maximum objects per image |
| `--train_resolution` | `512` | Image size for training |
| `--object_resolution` | `224` | Size of extracted object crops |
| `--object_appear_prob` | `0.9` | Probability each object appears in conditioning |
| `--uncondition_prob` | `0.1` | Probability of unconditional generation |
| `--object_types` | `person` | Filter to only person objects |

### Probabilistic Conditioning Strategy

The dataset implements probabilistic conditioning [fastcomposer/data.py:284-295]() to enable classifier-free guidance during inference:

```mermaid
graph TB
    Start["Sample random<br/>probability p"]
    
    Uncond{"p < uncondition_prob?"}
    TextOnly{"p < uncondition_prob<br/>+ text_only_prob?"}
    Partial{"For each segment:<br/>random() < object_appear_prob?"}
    
    UC["Caption = ''<br/>Segments = []<br/>Unconditional"]
    TO["Segments = []<br/>Text-only conditioning"]
    PC["Keep segment<br/>Partial conditioning"]
    FC["Keep all segments<br/>Full conditioning"]
    
    Start --> Uncond
    Uncond -->|Yes| UC
    Uncond -->|No| TextOnly
    TextOnly -->|Yes| TO
    TextOnly -->|No| Partial
    Partial -->|Yes| PC
    Partial -->|No| FC
```

This strategy trains the model to generate images with:
- **10% unconditional** (no text or objects)
- **Text-only** (caption but no object images)
- **Partial conditioning** (some objects removed)
- **Full conditioning** (all objects present)

**Sources:** [fastcomposer/data.py:284-295](), [scripts/run_training.sh:42-43]()

---

## Custom Dataset Preparation

To prepare a custom dataset for FastComposer training:

### Step 1: Organize Files

Create the directory structure:
```
custom_dataset/
├── image_ids.txt
├── {chunk}/
│   ├── {image_id}.jpg
│   ├── {image_id}.json
│   └── {image_id}.npy
```

### Step 2: Generate Metadata

For each image, create a JSON file with:
- **caption**: Natural language description
- **segments**: List of objects with:
  - `id`: Unique integer (matches segmentation map)
  - `start`, `end`: Character positions in caption
  - `bbox`: [h1, w1, h2, w2] bounding box
  - `coco_label`: Object category string

### Step 3: Create Segmentation Maps

Generate `.npy` files where:
- Pixel value 0 = background
- Pixel value N = object with segment id=N
- Same dimensions as corresponding image

### Step 4: Update Training Script

Modify the dataset path in your training configuration:
```bash
--dataset_name path/to/custom_dataset
```

**Sources:** [fastcomposer/data.py:153-383]()

---

## Summary

FastComposer's data preparation system requires:

1. **Organized directory structure** with chunked folders and split files
2. **Three file types per image**: JPG image, JSON metadata, NPY segmentation
3. **Structured metadata** with captions and object segments
4. **Segmentation maps** for spatial supervision
5. **Probabilistic conditioning** for classifier-free guidance training

The `FastComposerDataset` class handles loading, filtering, and preprocessing this data to produce batches suitable for training the FastComposerModel. For details on how this data flows through the training loop, see [Training Pipeline](#4.1).

**Sources:** [fastcomposer/data.py:153-425](), [README.md:54-66](), [scripts/run_training.sh]()

---

# Page: Running Training

# Running Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/train.py](fastcomposer/train.py)
- [scripts/run_training.sh](scripts/run_training.sh)

</details>



This page covers the practical execution of FastComposer model training. It explains how to launch the training script, configure distributed training across multiple GPUs, and manage checkpoints. For details about the training loop internals and loss computation, see [Training Pipeline](#4.1). For information about preparing training data, see [Data Preparation](#4.2). For configuration parameter descriptions, see [Training Configuration](#4.4).

## Prerequisites

Before running training, ensure the following are in place:

1. **Environment Setup**: Conda environment with all dependencies installed (see [Getting Started](#2))
2. **Training Data**: FFHQ dataset downloaded and extracted to `data/ffhq_wild_files` (see [Data Preparation](#4.2))
3. **Pretrained Models**: Stable Diffusion base models will be automatically downloaded from HuggingFace on first run
4. **GPU Resources**: 8 GPUs are recommended for the default configuration (can be adjusted)
5. **Weights & Biases (Optional)**: Account configured if using W&B for experiment tracking

Sources: [README.md:52-66](), [scripts/run_training.sh:1-56]()

## Training Execution Overview

Training is executed through a shell script that sets up the environment and launches the training process using the HuggingFace `accelerate` library for distributed training.

### Basic Execution

```bash
bash scripts/run_training.sh
```

This single command orchestrates the entire training pipeline:

```mermaid
graph TB
    User["User runs<br/>bash scripts/run_training.sh"]
    ShellScript["run_training.sh<br/>Environment Setup"]
    EnvVars["Environment Variables<br/>WANDB_NAME<br/>WANDB_DISABLE_SERVICE<br/>CUDA_VISIBLE_DEVICES"]
    AccelLaunch["accelerate launch<br/>Distributed Training Orchestration"]
    TrainPy["fastcomposer/train.py<br/>Training Loop Execution"]
    
    subgraph "Process Flow"
        AccelInit["Accelerator Initialization<br/>mixed_precision=bf16<br/>num_processes=8"]
        ModelLoad["Model Loading<br/>FastComposerModel.from_pretrained"]
        DataLoad["Data Loading<br/>FastComposerDataset"]
        TrainLoop["Training Loop<br/>Forward/Backward Passes"]
        CheckpointSave["Checkpoint Saving<br/>accelerator.save_state"]
    end
    
    User --> ShellScript
    ShellScript --> EnvVars
    ShellScript --> AccelLaunch
    AccelLaunch --> TrainPy
    TrainPy --> AccelInit
    AccelInit --> ModelLoad
    ModelLoad --> DataLoad
    DataLoad --> TrainLoop
    TrainLoop --> CheckpointSave
    
    style AccelLaunch fill:#f9f9f9
    style TrainLoop fill:#f9f9f9
```

**Execution Flow**: The shell script sets environment variables, configures GPU visibility, and invokes `accelerate launch` with distributed training parameters. Accelerate then spawns multiple processes (one per GPU) and executes `train.py` in each process, coordinating gradient synchronization.

Sources: [scripts/run_training.sh:1-56](), [fastcomposer/train.py:50-97]()

## Shell Script Configuration

The training shell script `scripts/run_training.sh` performs three main functions:

### Environment Variables

```bash
export WANDB_NAME=postfuse-localize-ffhq-1_5-1e-5
export WANDB_DISABLE_SERVICE=true
export CUDA_VISIBLE_DEVICES="0,1,2,3,4,5,6,7"
```

| Variable | Purpose |
|----------|---------|
| `WANDB_NAME` | Experiment name for Weights & Biases logging |
| `WANDB_DISABLE_SERVICE` | Disables W&B background service for stability |
| `CUDA_VISIBLE_DEVICES` | Specifies which GPUs to use (0-7 for 8 GPUs) |

### Model and Data Paths

```bash
DATASET_PATH="data/ffhq_wild_files"
DATASET_NAME="ffhq"
FAMILY=runwayml
MODEL=stable-diffusion-v1-5
IMAGE_ENCODER=openai/clip-vit-large-patch14
```

These variables define:
- **Dataset location**: Path to training data
- **Base model**: Stable Diffusion variant to use as initialization
- **Image encoder**: CLIP model for encoding reference images

### Accelerate Launch Command

The core of the script is the `accelerate launch` invocation that sets up distributed training:

```bash
accelerate launch \
    --mixed_precision=bf16 \
    --machine_rank 0 \
    --num_machines 1 \
    --main_process_port 11135 \
    --num_processes 8 \
    --multi_gpu \
    fastcomposer/train.py \
    [... training arguments ...]
```

Sources: [scripts/run_training.sh:1-23]()

## Distributed Training with Accelerate

FastComposer uses HuggingFace Accelerate for seamless distributed training across multiple GPUs. The configuration enables efficient training of large models on 512x512 resolution images.

```mermaid
graph LR
    subgraph "Accelerate Configuration"
        MPrecision["--mixed_precision=bf16<br/>BFloat16 for memory efficiency"]
        NumProc["--num_processes=8<br/>One process per GPU"]
        MultiGPU["--multi_gpu<br/>Enable multi-GPU mode"]
        Port["--main_process_port=11135<br/>Inter-process communication"]
    end
    
    subgraph "GPU Allocation"
        GPU0["GPU 0<br/>Process 0"]
        GPU1["GPU 1<br/>Process 1"]
        GPU2["GPU 2<br/>Process 2"]
        GPU3["GPU 3<br/>Process 3"]
        GPU4["GPU 4<br/>Process 4"]
        GPU5["GPU 5<br/>Process 5"]
        GPU6["GPU 6<br/>Process 6"]
        GPU7["GPU 7<br/>Process 7"]
    end
    
    subgraph "Training Orchestration"
        Accelerator["Accelerator Instance<br/>train.py:53-58"]
        GradAccum["Gradient Accumulation<br/>accelerator.accumulate"]
        GradSync["Gradient Synchronization<br/>accelerator.sync_gradients"]
        SaveState["State Management<br/>accelerator.save_state"]
    end
    
    MPrecision --> Accelerator
    NumProc --> GPU0
    NumProc --> GPU1
    NumProc --> GPU2
    NumProc --> GPU3
    NumProc --> GPU4
    NumProc --> GPU5
    NumProc --> GPU6
    NumProc --> GPU7
    MultiGPU --> Accelerator
    
    Accelerator --> GradAccum
    GradAccum --> GradSync
    GradSync --> SaveState
```

**Distributed Training Mechanics**: Each GPU runs a separate process with identical model and data loader. During each training step, each process computes gradients on its batch subset. When `accelerator.sync_gradients` is True (after accumulation steps), gradients are averaged across all processes before optimizer steps.

### Key Accelerate Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--mixed_precision` | `bf16` | Uses BFloat16 for reduced memory usage and faster computation |
| `--num_processes` | `8` | Number of parallel training processes (one per GPU) |
| `--multi_gpu` | flag | Enables multi-GPU distributed training mode |
| `--machine_rank` | `0` | Machine identifier for multi-node training (single node here) |
| `--num_machines` | `1` | Total number of machines (single machine setup) |
| `--main_process_port` | `11135` | Port for inter-process communication |

### Accelerator Initialization in Code

The `Accelerator` object is created in [fastcomposer/train.py:53-58]():

```python
accelerator = Accelerator(
    gradient_accumulation_steps=args.gradient_accumulation_steps,
    mixed_precision=args.mixed_precision,
    log_with=args.report_to,
    logging_dir=args.logging_dir,
)
```

This object handles:
- **Model/optimizer wrapping**: Automatically distributes models across GPUs via [train.py:258-260]()
- **Gradient synchronization**: Coordinates gradient averaging at [train.py:384]()
- **Mixed precision**: Manages FP16/BF16 operations and loss scaling
- **Checkpointing**: Saves/loads distributed training state

Sources: [scripts/run_training.sh:12-18](), [fastcomposer/train.py:53-58](), [fastcomposer/train.py:258-260]()

## Training Process Details

### Model Preparation

The training script initializes and configures model components before training:

```mermaid
graph TB
    LoadArgs["parse_args<br/>Load configuration"]
    InitAccel["Initialize Accelerator<br/>train.py:53-58"]
    LoadModel["FastComposerModel.from_pretrained<br/>train.py:109"]
    
    subgraph "Parameter Configuration"
        FreezeAll["Freeze all parameters<br/>train.py:119-121"]
        UnfreezeUNet["Unfreeze UNet<br/>train.py:128-129"]
        UnfreezePostfuse["Unfreeze PostfuseModule<br/>train.py:131-133"]
        UnfreezeImageEnc["Unfreeze Image Encoder layers<br/>train.py:139-150"]
    end
    
    subgraph "Optimizer Setup"
        ParamGroups["Create parameter groups<br/>UNet + Other"]
        CreateOptim["AdamW optimizer<br/>train.py:201-209"]
        LRScheduler["Learning rate scheduler<br/>train.py:250-255"]
    end
    
    EMAInit["Initialize EMA<br/>train.py:153-166"]
    PrepareAccel["accelerator.prepare<br/>train.py:258-260"]
    
    LoadArgs --> InitAccel
    InitAccel --> LoadModel
    LoadModel --> FreezeAll
    FreezeAll --> UnfreezeUNet
    UnfreezeUNet --> UnfreezePostfuse
    UnfreezePostfuse --> UnfreezeImageEnc
    UnfreezeImageEnc --> ParamGroups
    ParamGroups --> CreateOptim
    CreateOptim --> LRScheduler
    LRScheduler --> EMAInit
    EMAInit --> PrepareAccel
```

**Selective Training**: By default, the UNet, PostfuseModule, and 2 layers of the image encoder are trained while other components remain frozen. This enables efficient fine-tuning focused on the novel FastComposer components.

Sources: [fastcomposer/train.py:109-209]()

### Training Loop Execution

Once models and optimizers are prepared, the training loop executes:

| Step | Code Location | Description |
|------|---------------|-------------|
| **Forward Pass** | [train.py:352]() | `model(batch, noise_scheduler)` computes losses |
| **Loss Gathering** | [train.py:356-372]() | Aggregate losses across GPUs for logging |
| **Backpropagation** | [train.py:375]() | `accelerator.backward(loss)` computes gradients |
| **Gradient Clipping** | [train.py:377]() | Clip gradients to `max_grad_norm` |
| **Optimizer Step** | [train.py:379-381]() | Update parameters and learning rate |
| **EMA Update** | [train.py:386]() | Update exponential moving average weights |
| **Logging** | [train.py:389-396]() | Log metrics to W&B/TensorBoard |

The loop is wrapped in `accelerator.accumulate(model)` context at [train.py:349-382]() to enable gradient accumulation across multiple batches before synchronization.

Sources: [fastcomposer/train.py:346-400]()

## Checkpoint Management

FastComposer implements comprehensive checkpoint management for training resumption and model deployment.

```mermaid
graph TB
    subgraph "Checkpoint Saving"
        CheckInterval["Every 200 steps<br/>checkpointing_steps=200"]
        SavePath["checkpoint-{global_step}<br/>train.py:405-407"]
        SaveState["accelerator.save_state<br/>train.py:408"]
        SaveContents["Saved Contents:<br/>- Model state<br/>- Optimizer state<br/>- LR scheduler state<br/>- Random states<br/>- EMA weights"]
    end
    
    subgraph "Checkpoint Cleanup"
        KeepLast["keep_only_last_checkpoint=True<br/>train.py:410"]
        KeepInterval["keep_interval=10000<br/>Keep every 10k steps<br/>train.py:418"]
        RemoveOld["Remove intermediate checkpoints<br/>train.py:412-422"]
    end
    
    subgraph "Checkpoint Resumption"
        ResumeArg["--resume_from_checkpoint=latest<br/>scripts/run_training.sh:54"]
        FindLatest["Find latest checkpoint<br/>train.py:309-312"]
        LoadState["accelerator.load_state<br/>train.py:321"]
        RestoreStep["Restore global_step<br/>train.py:322"]
        RestoreEpoch["Calculate first_epoch<br/>train.py:325"]
    end
    
    CheckInterval --> SavePath
    SavePath --> SaveState
    SaveState --> SaveContents
    SaveContents --> KeepLast
    KeepLast --> KeepInterval
    KeepInterval --> RemoveOld
    
    ResumeArg --> FindLatest
    FindLatest --> LoadState
    LoadState --> RestoreStep
    RestoreStep --> RestoreEpoch
```

**Checkpoint Strategy**: Checkpoints are saved every 200 training steps to the output directory. By default, only the most recent checkpoint is retained (unless it's a multiple of 10,000 steps), reducing storage requirements while maintaining recovery capability.

### Checkpoint Saving

Checkpoints are automatically saved during training at [fastcomposer/train.py:401-422]():

```python
if global_step % args.checkpointing_steps == 0:
    save_path = os.path.join(args.output_dir, f"checkpoint-{global_step}")
    accelerator.save_state(save_path)
```

Each checkpoint directory contains:
- `pytorch_model.bin` - Model weights
- `optimizer.bin` - Optimizer state  
- `scheduler.bin` - Learning rate scheduler state
- `random_states_*.pkl` - Random number generator states for reproducibility
- `custom_checkpoint_0.pkl` - EMA weights (if `use_ema=True`)

### Checkpoint Resumption

To resume training from a checkpoint, the script uses `--resume_from_checkpoint=latest`:

```mermaid
graph LR
    Start["Training Start"]
    CheckResume{"resume_from_checkpoint<br/>specified?"}
    FindCheckpoint["Find latest checkpoint<br/>in output_dir<br/>train.py:309-312"]
    LoadState["Load checkpoint state<br/>accelerator.load_state<br/>train.py:321"]
    RestoreProgress["Restore training progress:<br/>- global_step<br/>- first_epoch<br/>- resume_step"]
    MoveToDevice["Move model to device<br/>train.py:331-333"]
    ContinueTraining["Continue training loop"]
    
    Start --> CheckResume
    CheckResume -->|"Yes"| FindCheckpoint
    CheckResume -->|"No"| ContinueTraining
    FindCheckpoint --> LoadState
    LoadState --> RestoreProgress
    RestoreProgress --> MoveToDevice
    MoveToDevice --> ContinueTraining
```

**Resume Logic**: The script scans the output directory for folders named `checkpoint-{step}`, sorts them numerically, and loads the most recent one. Training progress metrics are restored to continue from the exact step where it left off.

The resumption code at [fastcomposer/train.py:304-333]() handles:
1. Finding the latest checkpoint directory
2. Loading all training state via `accelerator.load_state()`
3. Extracting `global_step` from checkpoint name
4. Calculating which epoch and step to resume from
5. Moving model and EMA weights to the correct device

### Final Pipeline Export

After training completes, the model is converted to a pipeline and saved at [fastcomposer/train.py:437-445]():

```python
if accelerator.is_main_process:
    model = accelerator.unwrap_model(model)
    if args.use_ema:
        model.ema_param.copy_to(model.unet.parameters())
    
    pipeline = model.to_pipeline()
    pipeline.save_pretrained(args.output_dir)
```

This creates a `StableDiffusionPipeline`-compatible structure that can be loaded for inference using the pipeline system (see [Pipeline System](#3.2)).

Sources: [fastcomposer/train.py:304-333](), [fastcomposer/train.py:401-422](), [fastcomposer/train.py:437-445]()

## Monitoring and Logging

FastComposer integrates with Weights & Biases for experiment tracking and uses multiple logging mechanisms.

### Weights & Biases Integration

W&B tracking is configured via environment variables and command-line arguments:

```bash
export WANDB_NAME=postfuse-localize-ffhq-1_5-1e-5
export WANDB_DISABLE_SERVICE=true

# In accelerate launch command
--report_to wandb
```

The tracker is initialized at [fastcomposer/train.py:277-278]():

```python
if accelerator.is_main_process:
    accelerator.init_trackers("FastComposer", config=vars(args))
```

### Logged Metrics

During training, the following metrics are logged every gradient accumulation step at [fastcomposer/train.py:389-396]():

| Metric | Description |
|--------|-------------|
| `train_loss` | Combined total loss (denoise + localization) |
| `denoise_loss` | Diffusion denoising loss |
| `localization_loss` | Object localization loss (if enabled) |
| `lr` | Current learning rate |

Progress bar displays:
- `l_noise` - Current denoising loss
- `l_loc` - Current localization loss (if enabled)
- `lr` - Current learning rate

### File Logging

Training logs are written to both stdout and a timestamped file at [fastcomposer/train.py:71-83]():

```
logs/{MODEL}/{DATASET_NAME}/{WANDB_NAME}/{timestamp}.log
```

The logger outputs:
- Training configuration summary
- Number of trainable parameters
- Training progress messages
- Checkpoint save confirmations

Sources: [scripts/run_training.sh:1-2](), [scripts/run_training.sh:55](), [fastcomposer/train.py:71-83](), [fastcomposer/train.py:277-278](), [fastcomposer/train.py:389-432]()

## Training Duration and Resources

### Expected Training Time

With the default configuration:
- **Steps**: 150,000 training steps
- **Batch Size**: 16 per GPU × 8 GPUs = 128 total batch size
- **Dataset Size**: FFHQ with ~70k images
- **Duration**: Approximately 3-5 days on 8× A100 GPUs

The training script specifies at [scripts/run_training.sh:24-26]():
```bash
--max_train_steps 150000
--num_train_epochs 150000
--train_batch_size 16
```

### Resource Requirements

| Resource | Requirement |
|----------|-------------|
| **GPUs** | 8× high-memory GPUs (A100 40GB recommended) |
| **RAM** | 128GB+ system memory |
| **Storage** | 500GB+ for checkpoints and logs |
| **Disk I/O** | Fast SSD for dataset loading |

### Memory Optimization

The training configuration uses several techniques to fit 512×512 image training in GPU memory:

1. **Mixed Precision**: BF16 reduces memory by ~50% via `--mixed_precision bf16`
2. **Gradient Accumulation**: Accumulates gradients across multiple batches before update
3. **Selective Training**: Only UNet, PostfuseModule, and 2 image encoder layers are trainable
4. **XFormers**: Memory-efficient attention implementation (or Flash Attention)

Sources: [scripts/run_training.sh:24-40](), [fastcomposer/train.py:168-174](), [fastcomposer/train.py:182-183]()

## Common Training Commands

### Standard Training Run

```bash
bash scripts/run_training.sh
```

### Resume from Checkpoint

Already configured in the script at [scripts/run_training.sh:54]():
```bash
--resume_from_checkpoint latest
```

### Adjust Number of GPUs

Modify both environment variable and accelerate flag:
```bash
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # Use 4 GPUs

accelerate launch \
    --num_processes 4 \
    ...
```

### Change Checkpoint Frequency

Modify in shell script:
```bash
--checkpointing_steps 500  # Save every 500 steps instead of 200
```

### Disable W&B Logging

Remove or comment out:
```bash
# --report_to wandb
```

Or set `--report_to` to a different value like `tensorboard`.

Sources: [scripts/run_training.sh:1-56]()

## Troubleshooting

### Out of Memory Errors

If training runs out of GPU memory:

1. **Reduce batch size**: Decrease `--train_batch_size` in shell script
2. **Increase gradient accumulation**: Add/increase `--gradient_accumulation_steps`
3. **Reduce resolution**: Change `--train_resolution 512` to `384`
4. **Disable gradient checkpointing**: Remove `--gradient_checkpointing` if enabled

### Port Already in Use

If port 11135 is occupied, change it in the shell script:
```bash
--main_process_port 11136  # Use different port
```

### Checkpoint Loading Failures

If checkpoint resumption fails:
- Verify checkpoint directory structure is intact
- Check that EMA checkpoint file exists if `use_ema=True`
- Try starting fresh without `--resume_from_checkpoint`

### W&B Connection Issues

If W&B logging fails:
- Ensure `wandb login` was run with valid API key
- Check `WANDB_DISABLE_SERVICE=true` is set
- Verify network connectivity to wandb.ai

Sources: [scripts/run_training.sh:12-18](), [fastcomposer/train.py:53-58](), [fastcomposer/train.py:304-333]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/utils.py](fastcomposer/utils.py)
- [scripts/run_training.sh](scripts/run_training.sh)

</details>



This page documents all available training configuration parameters for the FastComposer model. These parameters control model architecture choices, training hyperparameters, LoRA settings, object localization, data augmentation, and distributed training setup.

For information about the training pipeline and workflow, see [Training Pipeline](#4.1). For data preparation requirements, see [Data Preparation](#4.2). For executing training runs, see [Running Training](#4.3).

## Configuration Overview

FastComposer's training system is configured through command-line arguments parsed by the `parse_args()` function. Parameters are organized into several functional categories that control different aspects of the training process:

```mermaid
graph TB
    subgraph "Configuration Categories"
        MA["Model Architecture<br/>--image_encoder_type<br/>--image_encoder_name_or_path<br/>--text_image_linking"]
        TE["Trainable Components<br/>--train_text_encoder<br/>--train_image_encoder<br/>--freeze_unet<br/>--freeze_postfuse_module"]
        LR["LoRA Settings<br/>--text_encoder_use_lora<br/>--image_encoder_use_lora<br/>--unet_use_lora"]
        HP["Training Hyperparameters<br/>--learning_rate<br/>--train_batch_size<br/>--max_train_steps<br/>--gradient_accumulation_steps"]
        OL["Object Localization<br/>--object_localization<br/>--object_localization_weight<br/>--localization_layers"]
        DA["Data Augmentation<br/>--object_appear_prob<br/>--uncondition_prob<br/>--text_only_prob<br/>--mask_loss"]
        DS["Dataset Configuration<br/>--dataset_name<br/>--train_resolution<br/>--object_resolution<br/>--max_num_objects"]
        CP["Checkpointing<br/>--checkpointing_steps<br/>--resume_from_checkpoint<br/>--keep_only_last_checkpoint"]
    end
    
    subgraph "System Components"
        FCM["FastComposerModel"]
        TRAIN["Training Loop"]
        DATA["Data Pipeline"]
        OPT["Optimizer"]
    end
    
    MA --> FCM
    TE --> FCM
    LR --> FCM
    HP --> TRAIN
    HP --> OPT
    OL --> TRAIN
    DA --> DATA
    DS --> DATA
    CP --> TRAIN
    
    FCM --> TRAIN
    DATA --> TRAIN
```

**Configuration Flow Diagram**: Parameters are categorized by their primary function. Model architecture parameters configure the FastComposerModel components. Trainable component flags determine which modules are updated during training. LoRA settings enable parameter-efficient fine-tuning. Training hyperparameters control the optimization process. Object localization parameters add supervision from segmentation masks. Data augmentation applies probabilistic conditioning strategies. Dataset configuration specifies input data characteristics. Checkpointing controls model persistence.

Sources: [fastcomposer/utils.py:12-680]()

## Model Architecture Parameters

These parameters configure the core model architecture, including encoder selection and image-text fusion strategy:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pretrained_model_name_or_path` | str | `"runwayml/stable-diffusion-v1-5"` | Base Stable Diffusion model path or HuggingFace identifier |
| `--revision` | str | None | Specific revision/branch of pretrained model |
| `--image_encoder_type` | str | `"clip"` | Type of image encoder: `"clip"` or `"vae"` |
| `--image_encoder_name_or_path` | str | `"openai/clip-vit-large-patch14"` | Image encoder model identifier |
| `--num_image_tokens` | int | 1 | Number of tokens to represent each image embedding |
| `--text_image_linking` | str | `"postfuse"` | Strategy for fusing text and image features |
| `--load_model` | str | None | Path to pre-trained FastComposer checkpoint to resume from |

**Architecture Selection**: The `image_encoder_type` parameter determines which encoder extracts features from reference images. The default `"clip"` uses CLIP ViT-L/14 for robust visual representations. The `text_image_linking` parameter controls how image embeddings are integrated into text conditioning - `"postfuse"` applies the PostFuseModule after initial text encoding.

Sources: [fastcomposer/utils.py:14-19](), [fastcomposer/utils.py:335-351](), [fastcomposer/utils.py:665-668]()

## Trainable Component Configuration

These flags control which model components are updated during training:

```mermaid
graph LR
    subgraph "Trainable Flags"
        TTE["--train_text_encoder"]
        TIE["--train_image_encoder"]
        FU["--freeze_unet"]
        FPF["--freeze_postfuse_module"]
    end
    
    subgraph "Model Components"
        TE["Text Encoder<br/>FastComposerTextEncoder"]
        IE["Image Encoder<br/>FastComposerCLIPImageEncoder"]
        UN["UNet<br/>UNet2DConditionModel"]
        PF["PostFuse Module<br/>FastComposerPostfuseModule"]
    end
    
    TTE -->|"enables training"| TE
    TIE -->|"enables training"| IE
    FU -->|"disables training"| UN
    FPF -->|"disables training"| PF
    
    IE -->|"partial training"| ITL["--image_encoder_trainable_layers"]
```

**Trainable Component Mapping**: Flags map directly to model components in the FastComposerModel architecture. By default, only the UNet and PostFuseModule are trainable unless explicitly enabled.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--train_text_encoder` | flag | False | Enable training of the text encoder |
| `--train_image_encoder` | flag | False | Enable training of the image encoder |
| `--freeze_unet` | flag | False | Freeze UNet weights (keep pretrained) |
| `--freeze_postfuse_module` | flag | False | Freeze PostFuseModule weights |
| `--image_encoder_trainable_layers` | int | 0 | Number of image encoder layers to make trainable (from output backward) |

**Layer-wise Fine-tuning**: The `image_encoder_trainable_layers` parameter enables partial fine-tuning of the image encoder. For example, setting it to `2` makes only the last 2 layers trainable while keeping earlier layers frozen.

Sources: [fastcomposer/utils.py:291-298](), [fastcomposer/utils.py:401-404](), [fastcomposer/utils.py:551-553](), [fastcomposer/utils.py:670]()

## Training Hyperparameters

Core optimization settings that control the training process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--learning_rate` | float | 1e-4 | Initial learning rate for optimizer |
| `--unet_lr_scale` | float | 1.0 | Learning rate multiplier for UNet (relative to base lr) |
| `--scale_lr` | flag | False | Scale learning rate by num_gpus × gradient_accumulation_steps × batch_size |
| `--lr_scheduler` | str | `"constant"` | Scheduler type: `"linear"`, `"cosine"`, `"cosine_with_restarts"`, `"polynomial"`, `"constant"`, `"constant_with_warmup"` |
| `--lr_warmup_steps` | int | 500 | Number of warmup steps for learning rate scheduler |
| `--train_batch_size` | int | 16 | Batch size per GPU device |
| `--gradient_accumulation_steps` | int | 1 | Number of gradient accumulation steps before optimizer step |
| `--max_train_steps` | int | None | Total training steps (overrides num_train_epochs if set) |
| `--num_train_epochs` | int | 100 | Maximum number of training epochs |
| `--max_grad_norm` | float | 1.0 | Maximum gradient norm for clipping |

**Optimizer Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--adam_beta1` | float | 0.9 | Beta1 parameter for Adam optimizer |
| `--adam_beta2` | float | 0.999 | Beta2 parameter for Adam optimizer |
| `--adam_weight_decay` | float | 1e-2 | Weight decay coefficient |
| `--adam_epsilon` | float | 1e-8 | Epsilon value for numerical stability |
| `--use_8bit_adam` | flag | False | Use 8-bit Adam from bitsandbytes for memory efficiency |

**Learning Rate Scaling**: The `unet_lr_scale` parameter allows differential learning rates for the UNet versus other components. For example, with `--learning_rate 1e-5` and `--unet_lr_scale 1.0`, the UNet uses 1e-5 while other components might use different rates.

Sources: [fastcomposer/utils.py:130-155](), [fastcomposer/utils.py:191-213](), [fastcomposer/utils.py:531]()

## LoRA Configuration

Low-Rank Adaptation (LoRA) parameters for memory-efficient fine-tuning:

```mermaid
graph TB
    subgraph "Text Encoder LoRA"
        TEL_EN["--text_encoder_use_lora"]
        TEL_R["--lora_text_encoder_r<br/>rank=16"]
        TEL_A["--lora_text_encoder_alpha<br/>scaling=16"]
        TEL_D["--lora_text_encoder_dropout<br/>dropout=0.1"]
        TEL_B["--lora_text_encoder_bias<br/>bias='none'"]
    end
    
    subgraph "Image Encoder LoRA"
        IEL_EN["--image_encoder_use_lora"]
        IEL_R["--lora_image_encoder_r<br/>rank=16"]
        IEL_A["--lora_image_encoder_alpha<br/>scaling=16"]
        IEL_D["--lora_image_encoder_dropout<br/>dropout=0.1"]
        IEL_B["--lora_image_encoder_bias<br/>bias='none'"]
    end
    
    subgraph "UNet LoRA"
        UL_EN["--unet_use_lora"]
        UL_A["--unet_lora_alpha<br/>scaling=1.0"]
    end
    
    TEL_EN --> TEL_R
    TEL_EN --> TEL_A
    TEL_EN --> TEL_D
    TEL_EN --> TEL_B
    
    IEL_EN --> IEL_R
    IEL_EN --> IEL_A
    IEL_EN --> IEL_D
    IEL_EN --> IEL_B
    
    UL_EN --> UL_A
```

**LoRA Parameter Hierarchy**: Each encoder has independent LoRA configuration. The enable flags (`*_use_lora`) must be set to activate LoRA for that component.

### Text Encoder LoRA

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text_encoder_use_lora` | flag | False | Enable LoRA for text encoder |
| `--lora_text_encoder_r` | int | 16 | Rank of LoRA decomposition matrices |
| `--lora_text_encoder_alpha` | int | 16 | LoRA scaling parameter (controls magnitude) |
| `--lora_text_encoder_dropout` | float | 0.1 | Dropout probability in LoRA layers |
| `--lora_text_encoder_bias` | str | `"none"` | Bias handling: `"none"`, `"all"`, or `"lora_only"` |

### Image Encoder LoRA

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--image_encoder_use_lora` | flag | False | Enable LoRA for image encoder |
| `--lora_image_encoder_r` | int | 16 | Rank of LoRA decomposition matrices |
| `--lora_image_encoder_alpha` | int | 16 | LoRA scaling parameter |
| `--lora_image_encoder_dropout` | float | 0.1 | Dropout probability in LoRA layers |
| `--lora_image_encoder_bias` | str | `"none"` | Bias handling strategy |

### UNet LoRA

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--unet_use_lora` | flag | False | Enable LoRA for UNet |
| `--unet_lora_alpha` | float | 1.0 | LoRA scaling factor for UNet |

**LoRA Rank Selection**: Lower ranks (e.g., 4-8) reduce parameters further but may limit expressiveness. Higher ranks (e.g., 32-64) allow more capacity but increase memory usage. The default rank of 16 balances efficiency and performance.

Sources: [fastcomposer/utils.py:425-451](), [fastcomposer/utils.py:454-480](), [fastcomposer/utils.py:483-491]()

## Object Localization Parameters

Parameters controlling the object localization supervision using cross-attention maps and segmentation masks:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--object_localization` | flag | False | Enable object localization loss |
| `--object_localization_weight` | float | 0.01 | Weight of localization loss relative to denoising loss |
| `--localization_layers` | int | 5 | Number of UNet layers to compute localization loss on |
| `--object_localization_loss` | str | `"balanced_l1"` | Loss function type for localization |
| `--object_localization_threshold` | float | 1.0 | Threshold parameter for loss computation |
| `--object_localization_normalize` | flag | False | Normalize attention maps before loss computation |
| `--object_localization_skip_special_tokens` | flag | False | Exclude special tokens from localization supervision |

**Localization Loss Mechanism**: When enabled, the training loop extracts cross-attention maps from the UNet's attention layers and compares them against ground-truth segmentation masks. The `balanced_l1` loss balances attention between object and background regions to prevent collapse to trivial solutions.

Sources: [fastcomposer/utils.py:525-530](), [fastcomposer/utils.py:643-645]()

## Data Augmentation and Conditioning

Parameters that control probabilistic conditioning strategies and data augmentation:

```mermaid
graph TB
    subgraph "Probabilistic Conditioning"
        UC["--uncondition_prob<br/>default: 0"]
        TO["--text_only_prob<br/>default: 0"]
        AP["--object_appear_prob<br/>default: 1"]
    end
    
    subgraph "Data Samples"
        S1["Full Conditioning<br/>text + images"]
        S2["Text-Only<br/>no images"]
        S3["Unconditional<br/>no text, no images"]
        S4["Partial Objects<br/>some objects removed"]
    end
    
    subgraph "Training Effects"
        CFG["Enables Classifier-Free<br/>Guidance"]
        LAYOUT["Improves Layout<br/>Understanding"]
        ROBUST["Robustness to<br/>Missing Objects"]
    end
    
    UC -->|"probability"| S3
    TO -->|"probability"| S2
    AP -->|"1 - prob"| S4
    
    S1 --> CFG
    S2 --> LAYOUT
    S3 --> CFG
    S4 --> ROBUST
```

**Conditioning Strategy Diagram**: Different conditioning probabilities enable various training behaviors. Unconditional and text-only samples support classifier-free guidance at inference time.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--uncondition_prob` | float | 0 | Probability of dropping both text and image conditioning |
| `--text_only_prob` | float | 0 | Probability of using text-only (no image) conditioning |
| `--object_appear_prob` | float | 1.0 | Probability that each object appears in the training sample |
| `--object_background_processor` | str | `"random"` | Background handling for extracted objects: `"random"`, `"white"`, etc. |
| `--no_object_augmentation` | flag | False | Disable object-level augmentation |

**Mask Loss Configuration**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--mask_loss` | flag | False | Enable masked denoising loss (only compute loss on object regions) |
| `--mask_loss_prob` | float | 0.5 | Probability of applying mask loss to a training sample |

**Conditioning Probabilities**: These probabilities are applied during data loading to create diverse training samples. For example, with `--uncondition_prob 0.1` and `--text_only_prob 0.05`, 10% of samples have no conditioning, 5% have text-only conditioning, and 85% have full text+image conditioning.

Sources: [fastcomposer/utils.py:390-398](), [fastcomposer/utils.py:413-422](), [fastcomposer/utils.py:516-519](), [fastcomposer/utils.py:540-548]()

## Dataset Configuration

Parameters specifying dataset paths, resolutions, and multi-object settings:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset_name` | str | None | HuggingFace dataset name or local path |
| `--train_data_dir` | str | None | Folder containing training data with metadata.jsonl |
| `--dataset_config_name` | str | None | Configuration name for HuggingFace dataset |
| `--train_resolution` | int | 256 | Resolution for training images (square) |
| `--object_resolution` | int | 256 | Resolution for cropped object images |
| `--test_resolution` | int | 512 | Resolution for inference/evaluation |
| `--max_num_objects` | int | 4 | Maximum number of objects per training sample |
| `--min_num_objects` | int | None | Minimum number of objects (filters samples if set) |
| `--object_types` | str | None | Comma-separated list of object types to include (e.g., "person") |

**Image Transformations**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--center_crop` | flag | False | Use center crop instead of random crop |
| `--random_flip` | flag | False | Apply random horizontal flipping |

**Multi-Dataset Support**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_multiple_datasets` | flag | False | Enable training on multiple datasets simultaneously |
| `--num_datasets` | int | 1 | Number of datasets to use |
| `--dataset_name1` | str | None | First dataset name |
| `--dataset_name2` | str | None | Second dataset name |
| `--dataset_name3` | str | None | Third dataset name |
| `--dataset_type1` | str | `"original"` | Type of first dataset: `"original"` or `"retrieval"` |
| `--dataset_type2` | str | `"original"` | Type of second dataset |
| `--dataset_type3` | str | `"original"` | Type of third dataset |
| `--retrieval_identity_path1` | str | None | Identity mapping for retrieval dataset 1 |
| `--retrieval_identity_path2` | str | None | Identity mapping for retrieval dataset 2 |
| `--retrieval_identity_path3` | str | None | Identity mapping for retrieval dataset 3 |
| `--balance_num_objects` | flag | False | Balance sampling across different numbers of objects |

**Resolution Guidelines**: The `train_resolution` should match the capacity of your GPUs (e.g., 512 for 80GB A100s, 256 for smaller GPUs). The `object_resolution` is used for cropped object images fed to the image encoder.

Sources: [fastcomposer/utils.py:28-74](), [fastcomposer/utils.py:92-104](), [fastcomposer/utils.py:354-398](), [fastcomposer/utils.py:523](), [fastcomposer/utils.py:556-650]()

## Checkpointing and Logging

Parameters controlling model persistence, experiment tracking, and checkpoint management:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--output_dir` | str | `"log/fine_generator"` | Directory for saving model checkpoints |
| `--checkpointing_steps` | int | 500 | Save checkpoint every N training steps |
| `--resume_from_checkpoint` | str | None | Path to checkpoint to resume from, or `"latest"` for automatic selection |
| `--keep_only_last_checkpoint` | flag | False | Delete previous checkpoints, keeping only the most recent |
| `--keep_interval` | int | None | If set, keep checkpoints at this interval even with `--keep_only_last_checkpoint` |

**Logging and Experiment Tracking**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--logging_dir` | str | `"logs"` | TensorBoard logging directory |
| `--report_to` | str | None | Experiment tracking platform: `"tensorboard"`, `"wandb"`, `"comet_ml"`, or `"all"` |
| `--seed` | int | None | Random seed for reproducibility |

**Model Hub Integration**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--push_to_hub` | flag | False | Push trained model to HuggingFace Hub |
| `--hub_token` | str | None | HuggingFace Hub authentication token |
| `--hub_model_id` | str | None | Repository name for Hub upload |

**EMA Configuration**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_ema` | flag | False | Use Exponential Moving Average of model weights |
| `--non_ema_revision` | str | None | Revision of pretrained model without EMA |

**Checkpoint Management Strategy**: Using `--keep_only_last_checkpoint` saves disk space during long training runs. However, combining it with `--keep_interval 10000` preserves checkpoints every 10,000 steps for later analysis or recovery.

Sources: [fastcomposer/utils.py:76-86](), [fastcomposer/utils.py:88-89](), [fastcomposer/utils.py:170-181](), [fastcomposer/utils.py:215-239](), [fastcomposer/utils.py:267-310]()

## Performance and System Configuration

Parameters for distributed training, mixed precision, and performance optimizations:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--mixed_precision` | str | None | Mixed precision training: `"no"`, `"fp16"`, or `"bf16"` |
| `--allow_tf32` | flag | False | Enable TensorFloat-32 on Ampere GPUs for speedup |
| `--gradient_checkpointing` | flag | False | Enable gradient checkpointing to reduce memory at cost of speed |
| `--enable_xformers_memory_efficient_attention` | flag | False | Use xformers for memory-efficient attention |
| `--disable_flashattention` | flag | False | Disable FlashAttention implementation |
| `--dataloader_num_workers` | int | 0 | Number of parallel data loading workers |
| `--local_rank` | int | -1 | Local rank for distributed training (set by launcher) |

**Memory Optimization**: Gradient checkpointing trades compute for memory by recomputing activations during backward pass. This enables training with larger batch sizes or higher resolutions.

**Mixed Precision**: Using `bf16` (bfloat16) is recommended for Ampere GPUs (A100, A6000) as it provides better numerical stability than `fp16` without requiring loss scaling.

Sources: [fastcomposer/utils.py:124-128](), [fastcomposer/utils.py:157-168](), [fastcomposer/utils.py:184-189](), [fastcomposer/utils.py:241-250](), [fastcomposer/utils.py:261-265](), [fastcomposer/utils.py:285-288](), [fastcomposer/utils.py:521]()

## Example Training Configuration

Below is the complete training command from `run_training.sh` demonstrating a typical configuration:

```mermaid
graph TB
    subgraph "Training Script Configuration"
        ENV["Environment Variables<br/>WANDB_NAME<br/>CUDA_VISIBLE_DEVICES"]
        ACCEL["accelerate launch<br/>--num_processes 8<br/>--mixed_precision bf16"]
        SCRIPT["train.py"]
        
        subgraph "Model Config"
            M1["--pretrained_model_name_or_path<br/>runwayml/stable-diffusion-v1-5"]
            M2["--image_encoder_type clip"]
            M3["--text_image_linking postfuse"]
        end
        
        subgraph "Training Config"
            T1["--learning_rate 1e-5<br/>--train_batch_size 16"]
            T2["--max_train_steps 150000"]
            T3["--checkpointing_steps 200"]
        end
        
        subgraph "Feature Config"
            F1["--train_image_encoder<br/>--image_encoder_trainable_layers 2"]
            F2["--object_localization<br/>--object_localization_weight 1e-3"]
            F3["--mask_loss<br/>--mask_loss_prob 0.5"]
        end
        
        subgraph "Data Config"
            D1["--dataset_name data/ffhq_wild_files"]
            D2["--train_resolution 512<br/>--object_resolution 224"]
            D3["--max_num_objects 4"]
        end
    end
    
    ENV --> ACCEL
    ACCEL --> SCRIPT
    SCRIPT --> M1
    SCRIPT --> M2
    SCRIPT --> M3
    SCRIPT --> T1
    SCRIPT --> T2
    SCRIPT --> T3
    SCRIPT --> F1
    SCRIPT --> F2
    SCRIPT --> F3
    SCRIPT --> D1
    SCRIPT --> D2
    SCRIPT --> D3
```

**Example Training Configuration Structure**: The shell script sets environment variables, configures distributed training via accelerate, and passes numerous parameters to train.py.

**Command Breakdown**:

```bash
# Environment setup
export WANDB_NAME=postfuse-localize-ffhq-1_5-1e-5
export CUDA_VISIBLE_DEVICES="0,1,2,3,4,5,6,7"

# Accelerate launcher for 8-GPU distributed training
accelerate launch \
    --mixed_precision=bf16 \
    --num_processes 8 \
    --multi_gpu \
    fastcomposer/train.py \
    
    # Model architecture
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --image_encoder_type clip \
    --image_encoder_name_or_path openai/clip-vit-large-patch14 \
    --text_image_linking postfuse \
    
    # Training hyperparameters
    --learning_rate 1e-5 \
    --unet_lr_scale 1.0 \
    --train_batch_size 16 \
    --max_train_steps 150000 \
    --checkpointing_steps 200 \
    
    # Trainable components
    --train_image_encoder \
    --image_encoder_trainable_layers 2 \
    
    # Object localization
    --object_localization \
    --object_localization_weight 1e-3 \
    --object_localization_loss balanced_l1 \
    
    # Mask loss
    --mask_loss \
    --mask_loss_prob 0.5 \
    
    # Data configuration
    --dataset_name data/ffhq_wild_files \
    --train_resolution 512 \
    --object_resolution 224 \
    --max_num_objects 4 \
    --object_types person \
    --object_appear_prob 0.9 \
    --uncondition_prob 0.1 \
    --object_background_processor random \
    
    # Performance optimizations
    --mixed_precision bf16 \
    --allow_tf32 \
    --disable_flashattention \
    
    # Checkpointing strategy
    --keep_only_last_checkpoint \
    --keep_interval 10000 \
    --resume_from_checkpoint latest \
    
    # Logging
    --report_to wandb
```

**Key Configuration Decisions**:

1. **8-GPU Distributed Training**: Uses `accelerate` with 8 processes for data-parallel training
2. **Mixed Precision**: `bf16` for memory efficiency and numerical stability
3. **Image Encoder Fine-tuning**: Last 2 layers trainable for task adaptation
4. **Object Localization**: Enabled with balanced L1 loss at weight 1e-3
5. **Mask Loss**: Applied to 50% of samples for focused learning on object regions
6. **Probabilistic Conditioning**: 90% object appearance, 10% unconditional for classifier-free guidance
7. **Checkpoint Management**: Keep only last checkpoint but preserve every 10,000 steps
8. **Resolution**: 512×512 training resolution with 224×224 object crops

Sources: [scripts/run_training.sh:1-56]()

## Configuration Validation

The `parse_args()` function performs automatic validation and environment synchronization:

| Validation | Behavior |
|------------|----------|
| `LOCAL_RANK` environment variable | Automatically overrides `--local_rank` if set by launcher |
| Mutual exclusivity | `dataset_name` takes precedence over `train_data_dir` |
| Default values | All parameters have sensible defaults for quick experimentation |

**Environment Synchronization**: The function checks for the `LOCAL_RANK` environment variable set by distributed training launchers and uses it to override the command-line `--local_rank` argument, ensuring consistency in multi-GPU setups.

Sources: [fastcomposer/utils.py:676-679]()

---

This configuration system provides extensive control over FastComposer training while maintaining reasonable defaults. Start with the example configuration in `run_training.sh` and adjust individual parameters based on your specific requirements, GPU capacity, and dataset characteristics.

---

# Page: Inference & Generation

# Inference & Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/inference.py](fastcomposer/inference.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

This page provides an overview of the inference and generation system in FastComposer, which enables text-to-image generation with personalized subject identities. Inference is the process of using a trained FastComposer model to generate images from text prompts augmented with reference subject images.

This overview covers:
- The inference workflow from model loading to image output
- Key components involved in the generation process
- Different interfaces for running inference
- Core concepts like delayed conditioning and prompt augmentation

For detailed information about specific aspects of inference:
- For the internal mechanics of the inference pipeline, see [Inference Pipeline](#5.1)
- For command-line usage and batch inference, see [Running Inference](#5.2)
- For tuning generation parameters, see [Generation Parameters](#5.3)
- For user interfaces including Gradio and Cog, see [User Interfaces](#6)

**Sources:** [README.md:1-87](), [fastcomposer/inference.py:1-173](), [fastcomposer/pipeline.py:1-545]()

---

## Inference Overview

FastComposer inference generates images from text prompts containing special `<|image|>` tokens that reference subject images. Unlike traditional text-to-image models, FastComposer performs **tuning-free multi-subject generation**, meaning it can incorporate multiple personalized subjects without fine-tuning on those specific subjects.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Tuning-Free** | No subject-specific fine-tuning required; only forward passes |
| **Multi-Subject** | Can handle multiple reference subjects in a single generation |
| **Delayed Conditioning** | Two-phase denoising: text-only → text+image conditioning |
| **Identity Preservation** | Maintains subject identity while allowing creative variations |
| **Fast** | 300x-2500x speedup compared to fine-tuning-based methods |

**Sources:** [README.md:5-7](), [fastcomposer/pipeline.py:16-22]()

---

## High-Level Inference Workflow

The following diagram illustrates the complete inference process from inputs to generated images:

```mermaid
graph TB
    subgraph Input["Input Preparation"]
        PROMPT["Text Prompt<br/>'a <|image|> and <|image|> sitting'"]
        REF_IMGS["Reference Images<br/>subject1.jpg, subject2.jpg"]
    end
    
    subgraph Loading["Model Loading"]
        CKPT["Checkpoint File<br/>pytorch_model.bin"]
        PIPE_INIT["Pipeline Initialization<br/>StableDiffusionFastCompposerPipeline"]
        COMPONENTS["Load Components:<br/>text_encoder, image_encoder,<br/>postfuse_module, unet, vae"]
    end
    
    subgraph Encoding["Encoding Phase"]
        TOK["Tokenize Prompt<br/>_tokenize_and_mask_noun_phrases_ends()"]
        IMG_ENC["Encode Reference Images<br/>image_encoder()"]
        TXT_ENC["Encode Text<br/>text_encoder()"]
        POSTFUSE["Fuse Embeddings<br/>postfuse_module()"]
    end
    
    subgraph Generation["Generation Phase"]
        INIT_NOISE["Initialize Latent Noise<br/>prepare_latents()"]
        DENOISE["Denoising Loop<br/>50 steps default"]
        DELAYED["Delayed Conditioning:<br/>Steps 0-15: text-only<br/>Steps 16-50: text+image"]
        VAE_DEC["VAE Decode<br/>decode_latents()"]
    end
    
    subgraph Output["Output"]
        IMGS["Generated Images<br/>512x512 RGB PIL Images"]
    end
    
    PROMPT --> TOK
    REF_IMGS --> IMG_ENC
    
    CKPT --> PIPE_INIT
    PIPE_INIT --> COMPONENTS
    COMPONENTS --> TOK
    COMPONENTS --> IMG_ENC
    
    TOK --> TXT_ENC
    IMG_ENC --> POSTFUSE
    TXT_ENC --> POSTFUSE
    
    POSTFUSE --> INIT_NOISE
    INIT_NOISE --> DENOISE
    DENOISE --> DELAYED
    DELAYED --> VAE_DEC
    VAE_DEC --> IMGS
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:112-371]()

---

## Core Components

### FastComposerModel Loading

Inference begins by loading a trained model checkpoint. The model consists of multiple components that must be initialized and configured:

[fastcomposer/inference.py:45-75]()

```python
# Load base Stable Diffusion pipeline
pipe = StableDiffusionPipeline.from_pretrained(
    args.pretrained_model_name_or_path, torch_dtype=weight_dtype
)

# Load FastComposer model with trained weights
model = FastComposerModel.from_pretrained(args)
model.load_state_dict(
    torch.load(Path(args.finetuned_model_path) / ckpt_name, map_location="cpu")
)

# Replace pipeline components with FastComposer components
pipe.unet = model.unet
pipe.text_encoder = model.text_encoder
pipe.image_encoder = model.image_encoder
pipe.postfuse_module = model.postfuse_module
```

**Components loaded:**

| Component | Type | Purpose |
|-----------|------|---------|
| `text_encoder` | `FastComposerTextEncoder` | Encodes text tokens with object fusion capability |
| `image_encoder` | `FastComposerCLIPImageEncoder` | Extracts visual features from reference images |
| `postfuse_module` | `FastComposerPostfuseModule` | Fuses text and image embeddings |
| `unet` | `UNet2DConditionModel` | Denoising network for generation |
| `vae` | `AutoencoderKL` | Encodes/decodes between pixel and latent space |

**Sources:** [fastcomposer/inference.py:45-75](), [fastcomposer/model.py:1-10]()

### StableDiffusionFastCompposerPipeline

The `StableDiffusionFastCompposerPipeline` class extends the standard Stable Diffusion pipeline with FastComposer-specific functionality:

[fastcomposer/pipeline.py:16-46]()

Key additions:
- **Prompt augmentation** via `_encode_augmented_prompt()` [fastcomposer/pipeline.py:83-108]()
- **Token masking** via `_tokenize_and_mask_noun_phrases_ends()` [fastcomposer/pipeline.py:49-80]()
- **Delayed conditioning** in the `__call__()` method [fastcomposer/pipeline.py:300-307]()

**Sources:** [fastcomposer/pipeline.py:16-371]()

---

## Inference Modes

FastComposer supports multiple inference modes optimized for different use cases:

```mermaid
graph LR
    subgraph Modes["Inference Modes"]
        CLI["Command-Line Inference<br/>fastcomposer/inference.py<br/>Batch processing"]
        GRADIO["Gradio Web Demo<br/>demo/run_gradio.py<br/>Interactive exploration"]
        COG["Cog API<br/>predict.py<br/>Production deployment"]
    end
    
    subgraph Core["Shared Core"]
        PIPELINE["StableDiffusionFastCompposerPipeline<br/>pipeline.py"]
        DELAYED["stable_diffusion_call_with_references_delayed_conditioning<br/>pipeline.py:374-544"]
    end
    
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COG --> PIPELINE
    
    PIPELINE --> DELAYED
```

### Mode Comparison

| Mode | Entry Point | Use Case | Key Features |
|------|-------------|----------|--------------|
| **CLI** | `fastcomposer/inference.py` | Batch generation, evaluation | Full parameter control, scriptable |
| **Gradio** | `demo/run_gradio.py` | Interactive demo | Web UI, image upload, real-time preview |
| **Cog** | `predict.py` | Production API | Containerized, versioned, reproducible |

**Sources:** [README.md:30-50](), [fastcomposer/inference.py:1-173]()

---

## The Prompt System

FastComposer uses a special token-based prompting system to reference subjects:

### Special Token Format

The `<|image|>` token marks positions where subject identities should be injected:

```
"a <|image|> and <|image|> sitting on a couch"
         ^              ^
    subject 1      subject 2
```

### Token Processing Flow

```mermaid
graph TB
    INPUT["Input Prompt:<br/>'a &lt;|image|&gt; and &lt;|image|&gt; on beach'"]
    
    TOKENIZE["Tokenize with Special Handler<br/>_tokenize_and_mask_noun_phrases_ends()"]
    
    MASK["Create Token Mask:<br/>[F,F,T,F,F,T,F,F]<br/>T = position before &lt;|image|&gt;"]
    
    CLEAN["Clean Token IDs:<br/>Remove &lt;|image|&gt; tokens<br/>'a and on beach'"]
    
    ENCODE["Text Encoding:<br/>text_encoder(input_ids)"]
    
    FUSION["Object Fusion:<br/>postfuse_module inserts<br/>image embeddings at mask positions"]
    
    AUGMENTED["Augmented Embeddings:<br/>Text + image features combined"]
    
    INPUT --> TOKENIZE
    TOKENIZE --> MASK
    TOKENIZE --> CLEAN
    CLEAN --> ENCODE
    MASK --> FUSION
    ENCODE --> FUSION
    FUSION --> AUGMENTED
```

The mask identifies positions where image embeddings should be fused with text embeddings, enabling seamless integration of subject identity information.

**Sources:** [fastcomposer/pipeline.py:49-80](), [fastcomposer/pipeline.py:83-108]()

---

## Delayed Conditioning Strategy

A key innovation in FastComposer is **delayed conditioning**, which addresses the identity-editability tradeoff:

### Two-Phase Denoising

[fastcomposer/pipeline.py:282-307]()

```python
start_subject_conditioning_step = (1 - alpha_) * num_inference_steps

for i, t in enumerate(timesteps):
    if i <= start_subject_conditioning_step:
        # Phase 1: Text-only conditioning (layout establishment)
        current_prompt_embeds = torch.cat([null_prompt_embeds, text_prompt_embeds], dim=0)
    else:
        # Phase 2: Text+image conditioning (identity preservation)
        current_prompt_embeds = torch.cat([null_prompt_embeds, augmented_prompt_embeds], dim=0)
```

### Phase Characteristics

| Phase | Steps | Conditioning | Purpose |
|-------|-------|--------------|---------|
| **Phase 1** | 0 to `(1-alpha) * num_steps` | Text-only embeddings | Establish composition, layout, scene |
| **Phase 2** | `(1-alpha) * num_steps` to end | Text + image embeddings | Inject subject identity, preserve features |

**Parameter `alpha_`** (default: 0.7):
- Controls the merge point between phases
- Higher values (e.g., 0.8) → more identity preservation
- Lower values (e.g., 0.5) → more prompt consistency

**Sources:** [fastcomposer/pipeline.py:282-307](), [fastcomposer/pipeline.py:194-196]()

---

## Inference Workflow Detail

### Step-by-Step Execution

The following diagram maps the inference process to specific code locations:

```mermaid
graph TD
    START["Inference Start<br/>main() or __call__()"]
    
    LOAD["Load Checkpoint<br/>inference.py:49-56"]
    
    SETUP["Setup Pipeline<br/>inference.py:59-75"]
    
    PREP_DATA["Prepare Input Data<br/>inference.py:86-106"]
    
    ENC_IMG["Encode Reference Images<br/>inference.py:125-128<br/>image_encoder()"]
    
    ENC_TXT["Encode Text<br/>inference.py:130-132<br/>text_encoder()"]
    
    FUSE["Fuse Embeddings<br/>inference.py:141-146<br/>postfuse_module()"]
    
    INIT_LAT["Initialize Latents<br/>pipeline.py:271-280<br/>prepare_latents()"]
    
    LOOP["Denoising Loop<br/>pipeline.py:294-337<br/>50 iterations"]
    
    SWITCH["Check Step<br/>i <= start_subject_conditioning_step"]
    
    TEXT_ONLY["Use Text-Only Embeds<br/>pipeline.py:301-303"]
    
    AUGMENTED["Use Augmented Embeds<br/>pipeline.py:305-307"]
    
    UNET["UNet Forward<br/>pipeline.py:310-315<br/>unet()"]
    
    GUIDANCE["Apply CFG<br/>pipeline.py:318-322<br/>guidance_scale"]
    
    STEP["Scheduler Step<br/>pipeline.py:327-329<br/>scheduler.step()"]
    
    DECODE["VAE Decode<br/>pipeline.py:344<br/>decode_latents()"]
    
    OUTPUT["Output Images<br/>pipeline.py:352<br/>PIL Images"]
    
    START --> LOAD
    LOAD --> SETUP
    SETUP --> PREP_DATA
    PREP_DATA --> ENC_IMG
    PREP_DATA --> ENC_TXT
    ENC_IMG --> FUSE
    ENC_TXT --> FUSE
    FUSE --> INIT_LAT
    INIT_LAT --> LOOP
    LOOP --> SWITCH
    SWITCH -->|"Early steps"| TEXT_ONLY
    SWITCH -->|"Later steps"| AUGMENTED
    TEXT_ONLY --> UNET
    AUGMENTED --> UNET
    UNET --> GUIDANCE
    GUIDANCE --> STEP
    STEP -->|"Next iteration"| LOOP
    STEP -->|"Done"| DECODE
    DECODE --> OUTPUT
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:112-371]()

---

## Key Inference Parameters

The following table summarizes critical parameters that control generation behavior:

| Parameter | Type | Default | Purpose | Defined In |
|-----------|------|---------|---------|-----------|
| `prompt` | str | Required | Text with `<|image|>` tokens | [pipeline.py:114]() |
| `reference_subject_images` | List[Image] | Required | Subject photos | [pipeline.py:132]() |
| `num_inference_steps` | int | 50 | Denoising iterations | [pipeline.py:117]() |
| `guidance_scale` | float | 7.5 | CFG strength | [pipeline.py:118]() |
| `alpha_` | float | 0.7 | Subject conditioning ratio | [pipeline.py:131]() |
| `height` / `width` | int | 512 | Output resolution | [pipeline.py:115-116]() |
| `num_images_per_prompt` | int | 1 | Batch size | [pipeline.py:120]() |
| `seed` | int | None | Random seed | [inference.py:37]() |

For comprehensive parameter documentation, see [Generation Parameters](#5.3).

**Sources:** [fastcomposer/pipeline.py:112-134](), [fastcomposer/inference.py:24-44]()

---

## Example Usage Patterns

### Basic Command-Line Inference

[README.md:38-42]()

```bash
bash scripts/run_inference.sh
```

This script executes [fastcomposer/inference.py]() with predefined arguments.

### Gradio Demo

[README.md:30-36]()

```bash
python demo/run_gradio.py \
    --finetuned_model_path model/fastcomposer/pytorch_model.bin \
    --mixed_precision "fp16"
```

Launches an interactive web interface on port 8080.

### Programmatic Usage

```python
# Load pipeline
pipe = StableDiffusionFastCompposerPipeline(...)

# Generate with delayed conditioning
images = pipe(
    prompt="a <|image|> wearing sunglasses",
    reference_subject_images=[subject_img],
    alpha_=0.7,
    guidance_scale=7.5,
    num_inference_steps=50
).images
```

**Sources:** [README.md:30-50](), [fastcomposer/pipeline.py:112-371]()

---

## Inference Data Flow

The following diagram shows how data flows through the inference pipeline:

```mermaid
graph LR
    subgraph Inputs["Input Data"]
        P["Text Prompt<br/>str"]
        R["Reference Images<br/>List[PIL.Image]"]
    end
    
    subgraph Preprocessing["Preprocessing"]
        PT["PadToSquare<br/>transforms.py"]
        TOK["CLIPTokenizer<br/>tokenizer"]
    end
    
    subgraph Encoders["Encoding Stage"]
        TE["FastComposerTextEncoder<br/>text_encoder"]
        IE["FastComposerCLIPImageEncoder<br/>image_encoder"]
        PF["FastComposerPostfuseModule<br/>postfuse_module"]
    end
    
    subgraph Denoising["Denoising Stage"]
        UN["UNet2DConditionModel<br/>unet"]
        SCH["DDPMScheduler<br/>scheduler"]
    end
    
    subgraph Decoding["Decoding Stage"]
        VAE["AutoencoderKL<br/>vae.decoder"]
    end
    
    subgraph Outputs["Output Data"]
        OUT["PIL Images<br/>512x512 RGB"]
    end
    
    P --> TOK
    R --> PT
    
    TOK --> TE
    PT --> IE
    
    TE --> PF
    IE --> PF
    
    PF --> UN
    UN --> SCH
    SCH --> UN
    
    UN --> VAE
    VAE --> OUT
```

**Sources:** [fastcomposer/inference.py:22-173](), [fastcomposer/pipeline.py:83-371]()

---

## Performance Considerations

### Memory Usage

| Configuration | Memory | Speed |
|--------------|--------|-------|
| Full precision (fp32) | ~12GB | Baseline |
| Half precision (fp16) | ~8GB | 1.5x faster |
| bfloat16 (bf16) | ~8GB | 1.5x faster |
| xformers enabled | ~6GB | 2x faster |

[fastcomposer/inference.py:61-62]()

```python
if args.enable_xformers_memory_efficient_attention:
    pipe.unet.enable_xformers_memory_efficient_attention()
```

### Speedup vs Fine-Tuning Methods

FastComposer achieves **300x-2500x speedup** compared to subject-specific fine-tuning approaches because:
- No optimization loops per subject
- No gradient computation
- Only forward passes required
- Zero extra storage for new subjects

**Sources:** [README.md:7](), [fastcomposer/inference.py:61-62]()

---

## Common Inference Patterns

### Single-Subject Generation

```
Prompt: "a <|image|> standing in a garden"
References: [subject1.jpg]
```

### Multi-Subject Generation

```
Prompt: "a <|image|> and <|image|> shaking hands"
References: [subject1.jpg, subject2.jpg]
```

The number of `<|image|>` tokens must match the number of reference images.

**Sources:** [README.md:1-7](), [fastcomposer/inference.py:99-118]()

---

## Error Handling

Common validation checks in the pipeline:

[fastcomposer/pipeline.py:227-228]()

```python
assert (prompt != None and reference_subject_images != None) or \
       (prompt_embeds != None and augmented_prompt_embeds != None), \
       "Prompt and reference subject images or prompt_embeds and augmented_prompt_embeds must be provided."
```

[fastcomposer/pipeline.py:242-244]()

```python
assert do_classifier_free_guidance
```

Classifier-free guidance must be enabled (guidance_scale > 1.0).

**Sources:** [fastcomposer/pipeline.py:216-244]()

---

## Next Steps

For more detailed information:
- **[Inference Pipeline](#5.1)**: Deep dive into the denoising loop, embedding fusion, and delayed conditioning mechanics
- **[Running Inference](#5.2)**: Command-line usage, shell scripts, and batch processing
- **[Generation Parameters](#5.3)**: Comprehensive parameter tuning guide
- **[Gradio Web Demo](#6.1)**: Interactive web interface usage
- **[Cog API Interface](#6.2)**: Production API deployment

**Sources:** [README.md:1-87](), [fastcomposer/inference.py:1-173](), [fastcomposer/pipeline.py:1-545]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/pipeline.py](demo/pipeline.py)
- [fastcomposer/inference.py](fastcomposer/inference.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)

</details>



## Purpose and Scope

This page documents the detailed inference process in FastComposer, explaining how the `StableDiffusionFastCompposerPipeline` generates images from text prompts and reference subject images. The pipeline implements a key innovation called **delayed conditioning**, where early denoising steps use text-only guidance for layout establishment, then switch to image-augmented guidance for identity preservation.

For information about:
- Running inference from the command line, see [Running Inference](#5.2)
- Configuring generation parameters, see [Generation Parameters](#5.3)
- Interactive web-based inference, see [Gradio Web Demo](#6.1)
- The underlying model architecture, see [FastComposerModel](#3.1)

---

## Pipeline Architecture Overview

The `StableDiffusionFastCompposerPipeline` class extends the standard Stable Diffusion pipeline with FastComposer-specific components for multi-subject generation.

### Core Components

```mermaid
graph TB
    subgraph "StableDiffusionFastCompposerPipeline"
        INIT["__init__()<br/>Pipeline Initialization"]
        
        subgraph "Encoding Components"
            TE["text_encoder<br/>FastComposerTextEncoder"]
            IE["image_encoder<br/>FastComposerCLIPImageEncoder"]
            PF["postfuse_module<br/>FastComposerPostfuseModule"]
            TOK["tokenizer & special_tokenizer<br/>CLIPTokenizer with 'img' token"]
            OBJ_TRANS["object_transforms<br/>PadToSquare + Resize"]
        end
        
        subgraph "Generation Components"
            UNET["unet<br/>UNet2DConditionModel"]
            VAE["vae<br/>AutoencoderKL"]
            SCHED["scheduler<br/>KarrasDiffusionSchedulers"]
        end
        
        subgraph "Main Methods"
            CALL["__call__()<br/>Main generation entry point"]
            TOK_MASK["_tokenize_and_mask_noun_phrases_ends()<br/>Token processing"]
            ENC_AUG["_encode_augmented_prompt()<br/>Text + image fusion"]
        end
    end
    
    INIT --> TE
    INIT --> IE
    INIT --> PF
    INIT --> UNET
    INIT --> VAE
    INIT --> SCHED
    
    CALL --> TOK_MASK
    CALL --> ENC_AUG
    TOK_MASK --> TE
    ENC_AUG --> IE
    ENC_AUG --> PF
    ENC_AUG --> TE
    
    TE --> UNET
    PF --> UNET
    UNET --> VAE
```

**Sources:** [fastcomposer/pipeline.py:16-46]()

The pipeline inherits from `StableDiffusionPipeline` and adds three critical FastComposer components:
- `text_encoder`: Modified to accept object embeddings
- `image_encoder`: Extracts visual features from reference images
- `postfuse_module`: Performs additional fusion of text and image features

**Note:** The pipeline class is initialized with standard Stable Diffusion components, and FastComposer-specific modules are added later via the `convert_model_to_pipeline` function.

---

## Pipeline Initialization and Conversion

### Converting a Trained Model to Pipeline

The `convert_model_to_pipeline` function transforms a trained `FastComposerModel` into an inference-ready pipeline:

```mermaid
graph LR
    subgraph "Conversion Process"
        ARGS["args<br/>Model configuration"]
        LOAD_MODEL["FastComposerModel.from_pretrained()"]
        LOAD_CKPT["Load pytorch_model.bin<br/>Trained weights"]
        LOAD_BASE["StableDiffusionPipeline.from_pretrained()"]
        
        SETUP_TOK["Add 'img' special token<br/>Get image_token_id"]
        SETUP_TRANS["Configure object_transforms<br/>PadToSquare + Resize"]
        
        REPLACE["Replace pipeline components:<br/>unet, text_encoder, postfuse_module, image_encoder"]
        
        OUTPUT["StableDiffusionFastCompposerPipeline<br/>Ready for inference"]
    end
    
    ARGS --> LOAD_MODEL
    ARGS --> LOAD_BASE
    LOAD_MODEL --> LOAD_CKPT
    LOAD_CKPT --> REPLACE
    LOAD_BASE --> REPLACE
    
    ARGS --> SETUP_TOK
    ARGS --> SETUP_TRANS
    
    SETUP_TOK --> REPLACE
    SETUP_TRANS --> REPLACE
    
    REPLACE --> OUTPUT
```

**Sources:** [demo/pipeline.py:11-59]()

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Load base model | `FastComposerModel.from_pretrained(args)` | [demo/pipeline.py:12]() |
| 2. Load checkpoint | `torch.load(args.finetuned_model_path)` | [demo/pipeline.py:32]() |
| 3. Load base pipeline | `StableDiffusionPipeline.from_pretrained()` | [demo/pipeline.py:28-30]() |
| 4. Add special token | `tokenizer.add_tokens(["img"])` | [demo/pipeline.py:25]() |
| 5. Configure transforms | `PadToSquare` + `T.Resize` | [demo/pipeline.py:35-50]() |
| 6. Replace components | Assign `unet`, `text_encoder`, etc. | [demo/pipeline.py:51-56]() |

---

## Input Processing and Encoding

### Tokenization and Masking

The pipeline processes prompts containing `<|image|>` tokens using the `_tokenize_and_mask_noun_phrases_ends` method:

```mermaid
graph TB
    INPUT["Input prompt:<br/>'A &lt;|image|&gt; dog and a &lt;|image|&gt; cat'"]
    
    ENCODE["special_tokenizer.encode()<br/>Convert to token IDs"]
    
    SCAN["Scan for image_token_id<br/>Mark preceding positions"]
    
    CLEAN["Remove image tokens<br/>Create clean_input_ids"]
    
    MASK["Create noun_phrase_end_mask<br/>True at marked positions"]
    
    PAD["Pad to model_max_length<br/>Default: 77 tokens"]
    
    OUTPUT["clean_input_ids: [101, 1037, 3899, ...]<br/>noun_phrase_end_mask: [False, False, True, ...]"]
    
    INPUT --> ENCODE
    ENCODE --> SCAN
    SCAN --> CLEAN
    SCAN --> MASK
    CLEAN --> PAD
    MASK --> PAD
    PAD --> OUTPUT
```

**Sources:** [fastcomposer/pipeline.py:49-80]()

The key insight: `<|image|>` tokens are removed from the input sequence, but their positions are tracked via `noun_phrase_end_mask`. This mask indicates where object embeddings should be inserted during text encoding.

### Augmented Prompt Encoding

The `_encode_augmented_prompt` method fuses text and image information:

```mermaid
graph TB
    subgraph "Input Processing"
        PROMPT["prompt:<br/>'A &lt;|image|&gt; dog'"]
        REF_IMGS["reference_images:<br/>[PIL.Image]"]
    end
    
    subgraph "Image Encoding"
        IMG_TRANS["object_transforms<br/>Pad + Resize to 224x224"]
        IMG_ENC["image_encoder()<br/>Extract visual features"]
        OBJ_EMB["object_embeds<br/>[batch, num_objects, 768]"]
    end
    
    subgraph "Text Processing"
        TOK_MASK["_tokenize_and_mask_noun_phrases_ends()"]
        INPUT_IDS["input_ids"]
        MASK["image_token_mask"]
    end
    
    subgraph "Fusion"
        TXT_ENC["text_encoder(input_ids)"]
        TXT_EMB["Text embeddings"]
        POSTFUSE["postfuse_module()"]
        AUG_EMB["augmented_prompt_embeds<br/>[batch, 77, 768]"]
    end
    
    REF_IMGS --> IMG_TRANS
    IMG_TRANS --> IMG_ENC
    IMG_ENC --> OBJ_EMB
    
    PROMPT --> TOK_MASK
    TOK_MASK --> INPUT_IDS
    TOK_MASK --> MASK
    
    INPUT_IDS --> TXT_ENC
    TXT_ENC --> TXT_EMB
    
    TXT_EMB --> POSTFUSE
    OBJ_EMB --> POSTFUSE
    MASK --> POSTFUSE
    
    POSTFUSE --> AUG_EMB
```

**Sources:** [fastcomposer/pipeline.py:83-108]()

Key operations:
1. **Image preprocessing:** Reference images are padded to square, resized to 224×224 resolution [fastcomposer/pipeline.py:86-92]()
2. **Visual encoding:** `image_encoder` extracts CLIP-based features [fastcomposer/pipeline.py:94]()
3. **Text encoding:** Base text embeddings are generated [fastcomposer/pipeline.py:103]()
4. **Fusion:** `postfuse_module` integrates object embeddings at masked positions [fastcomposer/pipeline.py:102-107]()

---

## Delayed Conditioning Mechanism

The core innovation of FastComposer's inference pipeline is **delayed conditioning**, implemented in the denoising loop.

### Two-Phase Generation Strategy

```mermaid
graph LR
    subgraph "Phase 1: Layout Establishment"
        PHASE1["Steps 0 to start_subject_conditioning_step<br/>Use text_prompt_embeds<br/>(text-only, no identity info)"]
    end
    
    subgraph "Phase 2: Identity Preservation"
        PHASE2["Steps start_subject_conditioning_step to end<br/>Use augmented_prompt_embeds<br/>(text + image features)"]
    end
    
    INIT["Initial latent noise<br/>Random Gaussian"]
    
    PHASE1_OUT["Coarse layout established<br/>Subject-agnostic structure"]
    
    FINAL["Final image<br/>Layout + subject identity"]
    
    INIT --> PHASE1
    PHASE1 --> PHASE1_OUT
    PHASE1_OUT --> PHASE2
    PHASE2 --> FINAL
```

**Sources:** [fastcomposer/pipeline.py:282-307]()

### Alpha Parameter and Merge Step

The transition point is controlled by the `alpha_` parameter:

```python
start_subject_conditioning_step = (1 - alpha_) * num_inference_steps
```

| `alpha_` Value | Start Step (50 total) | Behavior |
|----------------|----------------------|----------|
| 0.7 | 15 | 30% text-only, 70% augmented (default) |
| 0.9 | 5 | 10% text-only, 90% augmented (more identity) |
| 0.5 | 25 | 50% text-only, 50% augmented (more layout flexibility) |

**Trade-offs:**
- **Higher alpha** (e.g., 0.9): Stronger identity preservation, may reduce prompt adherence
- **Lower alpha** (e.g., 0.5): Better layout/prompt consistency, may weaken subject identity

**Sources:** [fastcomposer/pipeline.py:282](), [fastcomposer/pipeline.py:194-196]()

---

## Main Generation Loop

### Complete Inference Flow

```mermaid
graph TB
    START["__call__() invoked"]
    
    subgraph "Preparation"
        CHECK["check_inputs()<br/>Validate parameters"]
        PREP_TEXT["Encode text-only prompt<br/>prompt.replace('img', '')"]
        PREP_AUG["_encode_augmented_prompt()<br/>Fuse text + image"]
        CONCAT["Concatenate embeddings:<br/>[null, text_only, augmented]"]
    end
    
    subgraph "Latent Initialization"
        PREP_LAT["prepare_latents()<br/>Sample from N(0,1)"]
        PREP_TS["Set timesteps<br/>scheduler.set_timesteps()"]
    end
    
    subgraph "Denoising Loop"
        LOOP_START{{"for i, t in timesteps"}}
        
        CHECK_STEP{"i <= start_subject_conditioning_step?"}
        
        USE_TEXT["current_prompt_embeds =<br/>[null, text_only]"]
        USE_AUG["current_prompt_embeds =<br/>[null, augmented]"]
        
        UNET_PRED["unet(latent_model_input, t,<br/>current_prompt_embeds)"]
        
        CFG["Classifier-free guidance:<br/>uncond + scale * (cond - uncond)"]
        
        STEP["scheduler.step()<br/>x_t → x_{t-1}"]
        
        LOOP_END{{"Next timestep"}}
    end
    
    subgraph "Post-processing"
        DECODE["decode_latents()<br/>VAE decoder"]
        SAFETY["run_safety_checker()"]
        TO_PIL["numpy_to_pil()"]
        RETURN["Return images"]
    end
    
    START --> CHECK
    CHECK --> PREP_TEXT
    PREP_TEXT --> PREP_AUG
    PREP_AUG --> CONCAT
    
    CONCAT --> PREP_LAT
    PREP_LAT --> PREP_TS
    
    PREP_TS --> LOOP_START
    LOOP_START --> CHECK_STEP
    
    CHECK_STEP -->|"Yes (early steps)"| USE_TEXT
    CHECK_STEP -->|"No (later steps)"| USE_AUG
    
    USE_TEXT --> UNET_PRED
    USE_AUG --> UNET_PRED
    
    UNET_PRED --> CFG
    CFG --> STEP
    STEP --> LOOP_END
    
    LOOP_END --> LOOP_START
    LOOP_END -->|"Done"| DECODE
    
    DECODE --> SAFETY
    SAFETY --> TO_PIL
    TO_PIL --> RETURN
```

**Sources:** [fastcomposer/pipeline.py:112-371]()

### Embedding Structure

During the denoising loop, three types of embeddings are prepared:

```mermaid
graph LR
    subgraph "Embedding Types"
        NULL["null_prompt_embeds<br/>Empty string embedding<br/>For unconditional guidance"]
        TEXT["text_prompt_embeds<br/>Text-only (no image info)<br/>For layout establishment"]
        AUG["augmented_prompt_embeds<br/>Text + image features<br/>For identity preservation"]
    end
    
    subgraph "Usage in Loop"
        EARLY["Early steps (i ≤ start_step):<br/>[null, text]"]
        LATE["Late steps (i > start_step):<br/>[null, augmented]"]
    end
    
    NULL --> EARLY
    TEXT --> EARLY
    
    NULL --> LATE
    AUG --> LATE
```

**Sources:** [fastcomposer/pipeline.py:286-307]()

The embeddings are chunked from the concatenated tensor:
```python
null_prompt_embeds, text_prompt_embeds, augmented_prompt_embeds = prompt_embeds.chunk(3)
```

---

## Detailed Denoising Step Operations

### Per-Step Processing

Each denoising iteration performs these operations:

| Operation | Code | Description |
|-----------|------|-------------|
| 1. Scale input | `scheduler.scale_model_input(latent_model_input, t)` | Apply noise schedule scaling |
| 2. Select embeddings | Conditional on step index `i` | Choose text-only or augmented |
| 3. UNet prediction | `unet(latent_model_input, t, current_prompt_embeds)` | Predict noise residual |
| 4. CFG | `uncond + guidance_scale * (cond - uncond)` | Apply classifier-free guidance |
| 5. Scheduler step | `scheduler.step(noise_pred, t, latents)` | Update latents |

**Sources:** [fastcomposer/pipeline.py:294-329]()

### Classifier-Free Guidance Implementation

```mermaid
graph TB
    LAT_IN["latent_model_input<br/>[batch*2, 4, 64, 64]<br/>Duplicated for CFG"]
    
    PROMPT["current_prompt_embeds<br/>[2, 77, 768]<br/>[null, text or augmented]"]
    
    UNET["unet(latent_model_input, t,<br/>current_prompt_embeds)"]
    
    SPLIT["noise_pred.chunk(2)"]
    
    UNCOND["noise_pred_uncond<br/>From null prompt"]
    
    COND["noise_pred_text<br/>From text/augmented"]
    
    COMBINE["noise_pred = uncond +<br/>guidance_scale * (cond - uncond)"]
    
    LAT_IN --> UNET
    PROMPT --> UNET
    
    UNET --> SPLIT
    
    SPLIT --> UNCOND
    SPLIT --> COND
    
    UNCOND --> COMBINE
    COND --> COMBINE
```

**Sources:** [fastcomposer/pipeline.py:295-322]()

The guidance scale (typically 7.5) controls the strength of conditioning:
- **Higher values** (e.g., 10-15): Stronger adherence to prompt, may reduce diversity
- **Lower values** (e.g., 5-7): More creative freedom, may drift from prompt

---

## Alternative Interface: Delayed Conditioning Function

FastComposer also provides a standalone function `stable_diffusion_call_with_references_delayed_conditioning` that can be monkey-patched onto existing pipelines:

```python
pipe.inference = types.MethodType(
    stable_diffusion_call_with_references_delayed_conditioning, pipe
)
```

**Sources:** [fastcomposer/inference.py:69-71]()

### Differences from `__call__` Method

| Aspect | `__call__` Method | `stable_diffusion_call_with_references_delayed_conditioning` |
|--------|-------------------|-------------------------------------------------------------|
| Parameter | `alpha_` | `start_merge_step` (absolute step number) |
| Prompt handling | Removes "img" internally | Expects pre-encoded embeddings |
| Embedding order | `[null, text, augmented]` | `[null, augmented, text]` (reversed!) |
| Use case | Gradio/Cog interfaces | Batch inference scripts |

**Sources:** [fastcomposer/pipeline.py:374-544](), [fastcomposer/inference.py:150-160]()

The `start_merge_step` parameter directly specifies the step number (0-50) where switching occurs, rather than computing it from `alpha_`:

```python
if i <= start_merge_step:
    current_prompt_embeds = torch.cat([null_prompt_embeds, text_prompt_embeds], dim=0)
else:
    current_prompt_embeds = torch.cat([null_prompt_embeds, augmented_prompt_embeds], dim=0)
```

**Sources:** [fastcomposer/pipeline.py:473-480]()

---

## Complete Inference Example

### Typical Inference Script Usage

```mermaid
sequenceDiagram
    participant Script as inference.py
    participant Model as FastComposerModel
    participant Pipe as StableDiffusionPipeline
    participant Dataset as DemoDataset
    
    Script->>Model: FastComposerModel.from_pretrained(args)
    Script->>Model: load_state_dict(pytorch_model.bin)
    Script->>Pipe: StableDiffusionPipeline.from_pretrained()
    Script->>Pipe: Replace unet, text_encoder, etc.
    Script->>Pipe: Monkey-patch inference method
    
    Script->>Dataset: DemoDataset(test_caption, test_reference_folder)
    Dataset-->>Script: batch with input_ids, object_pixel_values
    
    Script->>Pipe: image_encoder(object_pixel_values)
    Pipe-->>Script: object_embeds
    
    Script->>Pipe: text_encoder(input_ids, image_token_mask, object_embeds)
    Pipe-->>Script: encoder_hidden_states
    
    Script->>Pipe: postfuse_module(encoder_hidden_states, object_embeds)
    Pipe-->>Script: fused_embeddings
    
    Script->>Pipe: _encode_prompt(text_only_prompt)
    Pipe-->>Script: encoder_hidden_states_text_only
    
    Script->>Pipe: pipe.inference(prompt_embeds, prompt_embeds_text_only, start_merge_step)
    Pipe-->>Script: Generated images
    
    Script->>Script: Save to output_dir
```

**Sources:** [fastcomposer/inference.py:23-169]()

### Key Initialization Steps

1. **Load model and checkpoint** [fastcomposer/inference.py:49-56]()
2. **Set up pipeline** [fastcomposer/inference.py:45-75]()
3. **Prepare dataset** [fastcomposer/inference.py:86-97]()
4. **Encode inputs** [fastcomposer/inference.py:108-146]()
5. **Generate images** [fastcomposer/inference.py:150-160]()
6. **Save outputs** [fastcomposer/inference.py:162-168]()

---

## Summary: Pipeline Data Flow

```mermaid
graph TB
    subgraph "Inputs"
        TXT_IN["Text prompt with &lt;|image|&gt; tokens"]
        IMG_IN["Reference images (PIL)"]
    end
    
    subgraph "Tokenization"
        TOK["Tokenize and mask"]
        IDS["input_ids + image_token_mask"]
    end
    
    subgraph "Encoding"
        IMG_ENC["Image encoder → object_embeds"]
        TXT_ENC["Text encoder → text_embeds"]
        POSTFUSE["PostFuse → augmented_embeds"]
    end
    
    subgraph "Dual Embeddings"
        TEXT_ONLY["Text-only embeddings<br/>(layout guidance)"]
        AUGMENTED["Augmented embeddings<br/>(identity guidance)"]
    end
    
    subgraph "Denoising"
        LATENT["Random latent initialization"]
        LOOP["Iterative denoising<br/>50 steps"]
        SWITCH["Step-dependent embedding selection"]
    end
    
    subgraph "Output"
        VAE_DEC["VAE decode"]
        FINAL["Generated images"]
    end
    
    TXT_IN --> TOK
    IMG_IN --> IMG_ENC
    TOK --> IDS
    IDS --> TXT_ENC
    
    TXT_ENC --> POSTFUSE
    IMG_ENC --> POSTFUSE
    
    POSTFUSE --> AUGMENTED
    TXT_IN --> TEXT_ONLY
    
    TEXT_ONLY --> SWITCH
    AUGMENTED --> SWITCH
    
    LATENT --> LOOP
    SWITCH --> LOOP
    LOOP --> VAE_DEC
    VAE_DEC --> FINAL
```

**Sources:** [fastcomposer/pipeline.py:1-545](), [demo/pipeline.py:1-64](), [fastcomposer/inference.py:1-173]()

The inference pipeline orchestrates a complex flow where text and image information are encoded separately, fused through the postfuse module, and then selectively applied during denoising to achieve both prompt consistency and identity preservation.

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fastcomposer/inference.py](fastcomposer/inference.py)
- [scripts/run_inference.sh](scripts/run_inference.sh)

</details>



## Purpose and Scope

This document covers the practical execution of FastComposer inference for generating images from text prompts and reference subject images. It focuses on command-line batch inference workflows using shell scripts and direct Python invocation. For detailed explanations of the inference algorithm and delayed conditioning mechanism, see [Inference Pipeline](#5.1). For comprehensive parameter documentation and tuning guidance, see [Generation Parameters](#5.3). For interactive inference via web interface, see [Gradio Web Demo](#6.1).

## Execution Flow Overview

FastComposer inference can be executed through shell scripts or directly via `accelerate launch`. Both approaches follow the same execution flow:

```mermaid
graph TB
    USER["User/Developer"]
    SHELL["run_inference.sh<br/>Shell Script"]
    ENV["Environment Setup<br/>CUDA_VISIBLE_DEVICES"]
    ACCEL["accelerate launch<br/>--mixed_precision=fp16"]
    INFER["inference.py<br/>main() function"]
    
    subgraph "Initialization Phase"
        ARGS["parse_args()<br/>Command-line arguments"]
        PIPE["Load StableDiffusionPipeline<br/>from pretrained"]
        MODEL["Load FastComposerModel<br/>from checkpoint"]
        MERGE["Merge model into pipeline<br/>unet, text_encoder, image_encoder"]
    end
    
    subgraph "Data Preparation"
        TOKEN["CLIPTokenizer<br/>Load tokenizer"]
        TRANS["get_object_transforms()<br/>Image preprocessing"]
        DATASET["DemoDataset<br/>Load caption + references"]
        BATCH["get_data()<br/>Prepare batch"]
    end
    
    subgraph "Encoding Phase"
        ENCODE_IMG["Encode reference images<br/>image_encoder()"]
        ENCODE_TXT["Encode text + objects<br/>text_encoder()"]
        POSTFUSE["PostFuse module<br/>postfuse_module()"]
        TXT_ONLY["Encode text-only prompt<br/>_encode_prompt()"]
    end
    
    subgraph "Generation Phase"
        INFERENCE["pipe.inference()<br/>delayed conditioning"]
        DENOISE["Denoising loop<br/>50 steps default"]
        SAVE["Save output images<br/>output_dir/output_*.png"]
    end
    
    USER --> SHELL
    SHELL --> ENV
    ENV --> ACCEL
    ACCEL --> INFER
    
    INFER --> ARGS
    ARGS --> PIPE
    PIPE --> MODEL
    MODEL --> MERGE
    
    MERGE --> TOKEN
    TOKEN --> TRANS
    TRANS --> DATASET
    DATASET --> BATCH
    
    BATCH --> ENCODE_IMG
    ENCODE_IMG --> ENCODE_TXT
    ENCODE_TXT --> POSTFUSE
    POSTFUSE --> TXT_ONLY
    
    TXT_ONLY --> INFERENCE
    INFERENCE --> DENOISE
    DENOISE --> SAVE
    SAVE --> USER
```

**Sources:** [scripts/run_inference.sh:1-27](), [fastcomposer/inference.py:1-173]()

## Shell Script Execution

The primary method for running inference is through the provided shell script, which configures environment variables and invokes the Python inference script with appropriate parameters.

### Basic Shell Script Structure

The `run_inference.sh` script defines the test configuration and launches inference:

```bash
CAPTION="a man <|image|> and a man <|image|> are reading book together"
DEMO_NAME="newton_einstein"

CUDA_VISIBLE_DEVICES=0 accelerate launch \
    --mixed_precision=fp16 \
    fastcomposer/inference.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --finetuned_model_path model/fastcomposer \
    --test_reference_folder data/${DEMO_NAME} \
    --test_caption "${CAPTION}" \
    --output_dir outputs/${DEMO_NAME} \
    [additional parameters...]
```

**Sources:** [scripts/run_inference.sh:1-27]()

### Key Configuration Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CAPTION` | Text prompt with `<\|image\|>` tokens for subject positions | `"a man <\|image\|> and a man <\|image\|> are reading book together"` |
| `DEMO_NAME` | Identifier for the test case, used in paths | `"newton_einstein"` |
| `CUDA_VISIBLE_DEVICES` | GPU device selection | `0` (single GPU) or `0,1` (multi-GPU) |

**Sources:** [scripts/run_inference.sh:1-3]()

### Standard Invocation

To run inference with the default configuration:

```bash
bash scripts/run_inference.sh
```

This executes inference with parameters defined in the script. To customize without modifying the script, override shell variables:

```bash
CAPTION="a woman <|image|> wearing a hat" \
DEMO_NAME="my_test" \
bash scripts/run_inference.sh
```

**Sources:** [README.md:40-42](), [scripts/run_inference.sh:1-27]()

## Direct Python Execution

For more control, invoke `inference.py` directly using `accelerate launch`:

```mermaid
graph LR
    CMD["accelerate launch command"]
    
    subgraph "Accelerate Configuration"
        MP["--mixed_precision<br/>fp16 or bf16"]
        DEVICE["Device selection<br/>via CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Model Arguments"
        PRETRAIN["--pretrained_model_name_or_path<br/>Base Stable Diffusion"]
        FINETUNE["--finetuned_model_path<br/>FastComposer checkpoint"]
        IMG_ENC["--image_encoder_type<br/>--image_encoder_name_or_path"]
    end
    
    subgraph "Input Arguments"
        CAPTION["--test_caption<br/>Prompt with tokens"]
        REF_FOLDER["--test_reference_folder<br/>Subject image directory"]
        MAX_OBJ["--max_num_objects<br/>Maximum subjects"]
    end
    
    subgraph "Generation Arguments"
        STEPS["--inference_steps<br/>Denoising steps"]
        GUIDE["--guidance_scale<br/>CFG scale"]
        MERGE["--start_merge_step<br/>Delayed conditioning"]
        SIZE["--generate_height<br/>--generate_width"]
    end
    
    subgraph "Output Arguments"
        OUT_DIR["--output_dir<br/>Save location"]
        NUM_IMG["--num_images_per_prompt<br/>Images per prompt"]
        SEED["--seed<br/>Random seed"]
    end
    
    CMD --> MP
    CMD --> DEVICE
    CMD --> PRETRAIN
    CMD --> FINETUNE
    CMD --> IMG_ENC
    CMD --> CAPTION
    CMD --> REF_FOLDER
    CMD --> MAX_OBJ
    CMD --> STEPS
    CMD --> GUIDE
    CMD --> MERGE
    CMD --> SIZE
    CMD --> OUT_DIR
    CMD --> NUM_IMG
    CMD --> SEED
```

**Sources:** [scripts/run_inference.sh:4-26](), [fastcomposer/inference.py:7-24]()

### Example Direct Invocation

```bash
CUDA_VISIBLE_DEVICES=0 accelerate launch \
    --mixed_precision=fp16 \
    fastcomposer/inference.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --finetuned_model_path model/fastcomposer \
    --test_reference_folder data/my_subjects \
    --test_caption "a person <|image|> at the beach" \
    --output_dir outputs/beach_test \
    --mixed_precision fp16 \
    --image_encoder_type clip \
    --image_encoder_name_or_path openai/clip-vit-large-patch14 \
    --num_image_tokens 1 \
    --max_num_objects 1 \
    --object_resolution 224 \
    --generate_height 512 \
    --generate_width 512 \
    --num_images_per_prompt 4 \
    --seed 42 \
    --guidance_scale 5 \
    --inference_steps 50 \
    --start_merge_step 10
```

**Sources:** [scripts/run_inference.sh:4-26]()

## Input Specification

FastComposer inference requires two types of inputs: a text prompt with subject tokens and reference images for each subject.

### Text Prompt Format

The text prompt uses special `<|image|>` tokens to mark positions where subject identities should be inserted:

```mermaid
graph LR
    PROMPT["Test Caption String"]
    
    subgraph "Token Processing"
        PARSE["Parse <|image|> tokens<br/>Identify subject positions"]
        MASK["Create image_token_mask<br/>Boolean mask for tokens"]
        IDS["Generate input_ids<br/>CLIP tokenizer"]
    end
    
    subgraph "Prompt Variants"
        FULL["Full prompt<br/>With <|image|> tokens"]
        TEXT["Text-only prompt<br/>Tokens replaced with empty"]
    end
    
    PROMPT --> PARSE
    PARSE --> MASK
    PARSE --> IDS
    
    IDS --> FULL
    IDS --> TEXT
    
    FULL --> ENC_FULL["Encode with subject embeddings"]
    TEXT --> ENC_TEXT["Encode text-only<br/>For delayed conditioning"]
```

**Example prompts:**

| Subjects | Prompt Example |
|----------|----------------|
| Single | `"a person <\|image\|> wearing a red jacket"` |
| Two | `"a man <\|image\|> and a woman <\|image\|> dancing"` |
| Three | `"<\|image\|>, <\|image\|>, and <\|image\|> at a party"` |

The prompt is specified via `--test_caption` and processed at [fastcomposer/inference.py:101-102]():

```python
prompt = args.test_caption
prompt_text_only = prompt.replace(unique_token, "")
```

**Sources:** [fastcomposer/inference.py:99-110](), [scripts/run_inference.sh:1]()

### Reference Image Directory Structure

Reference images are organized in a directory specified by `--test_reference_folder`. The directory structure determines subject assignment:

```
test_reference_folder/
├── subject_id_1/
│   └── image.png
├── subject_id_2/
│   └── image.png
└── subject_id_3/
    └── image.png
```

Each subdirectory represents one subject. The subdirectory name serves as the subject ID. The order of `<|image|>` tokens in the prompt corresponds to the alphabetical order of subject IDs.

**Directory Reading Process:**

[fastcomposer/inference.py:95-97]()
```python
image_ids = os.listdir(args.test_reference_folder)
print(f"Image IDs: {image_ids}")
demo_dataset.set_image_ids(image_ids)
```

**Sources:** [fastcomposer/inference.py:86-97](), [scripts/run_inference.sh:9]()

## Inference Execution Workflow

The `main()` function in `inference.py` orchestrates the complete inference process:

```mermaid
graph TB
    START["main() entry point"]
    
    subgraph "Setup Phase [Lines 24-76]"
        PARSE["parse_args()<br/>Load configuration"]
        ACCEL["Initialize Accelerator<br/>mixed_precision setup"]
        SEED["set_seed()<br/>Reproducibility"]
        DTYPE["Set weight_dtype<br/>fp16/bf16/fp32"]
        LOAD_PIPE["Load StableDiffusionPipeline<br/>from pretrained"]
        LOAD_MODEL["Load FastComposerModel<br/>from checkpoint"]
        MERGE["Merge into pipeline<br/>unet, encoders, postfuse"]
        BIND["Bind inference method<br/>delayed conditioning"]
    end
    
    subgraph "Data Preparation [Lines 77-118]"
        TOKENIZER["Load CLIPTokenizer"]
        TRANSFORMS["get_object_transforms()<br/>Image preprocessing"]
        DATASET["Create DemoDataset<br/>caption + references"]
        BATCH["demo_dataset.get_data()<br/>Create batch dict"]
        EXTRACT["Extract tensors<br/>input_ids, image_token_mask, etc."]
    end
    
    subgraph "Encoding Phase [Lines 124-146]"
        ENC_IMG["Encode reference images<br/>image_encoder()"]
        ENC_TXT["Encode text with objects<br/>text_encoder()"]
        ENC_TEXT_ONLY["Encode text-only<br/>_encode_prompt()"]
        POSTFUSE_OP["Apply postfuse_module<br/>Feature fusion"]
    end
    
    subgraph "Generation Phase [Lines 150-160]"
        GENERATE["pipe.inference()<br/>Delayed conditioning"]
        DENOISE["Denoising loop<br/>merge at start_merge_step"]
    end
    
    subgraph "Output Phase [Lines 162-168]"
        SAVE["Save images<br/>output_*.png"]
    end
    
    START --> PARSE
    PARSE --> ACCEL
    ACCEL --> SEED
    SEED --> DTYPE
    DTYPE --> LOAD_PIPE
    LOAD_PIPE --> LOAD_MODEL
    LOAD_MODEL --> MERGE
    MERGE --> BIND
    
    BIND --> TOKENIZER
    TOKENIZER --> TRANSFORMS
    TRANSFORMS --> DATASET
    DATASET --> BATCH
    BATCH --> EXTRACT
    
    EXTRACT --> ENC_IMG
    ENC_IMG --> ENC_TXT
    ENC_TXT --> ENC_TEXT_ONLY
    ENC_TEXT_ONLY --> POSTFUSE_OP
    
    POSTFUSE_OP --> GENERATE
    GENERATE --> DENOISE
    
    DENOISE --> SAVE
```

**Key Code Sections:**

1. **Model Loading** [fastcomposer/inference.py:45-57](): Loads base Stable Diffusion pipeline and FastComposer checkpoint
2. **Pipeline Integration** [fastcomposer/inference.py:59-71](): Merges FastComposer components into pipeline and binds delayed conditioning method
3. **Batch Preparation** [fastcomposer/inference.py:106-122](): Extracts batch data including input_ids, masks, and pixel values
4. **Encoding** [fastcomposer/inference.py:125-146](): Encodes images and text, applies postfuse module
5. **Generation** [fastcomposer/inference.py:150-160](): Calls inference with delayed conditioning parameters
6. **Saving** [fastcomposer/inference.py:162-168](): Saves generated images to output directory

**Sources:** [fastcomposer/inference.py:22-173]()

## Output Organization

Generated images are saved to the directory specified by `--output_dir` with a standardized naming convention:

```
output_dir/
├── output_0.png
├── output_1.png
├── output_2.png
└── output_3.png
```

The number of output images corresponds to `--num_images_per_prompt`. Output generation occurs at [fastcomposer/inference.py:162-168]():

```python
for instance_id in range(args.num_images_per_prompt):
    images[instance_id].save(
        os.path.join(
            args.output_dir,
            f"output_{instance_id}.png",
        )
    )
```

The output directory is created automatically if it doesn't exist [fastcomposer/inference.py:30-33]().

**Sources:** [fastcomposer/inference.py:104-168](), [scripts/run_inference.sh:11]()

## Common Invocation Patterns

### Single Subject Generation

```bash
CAPTION="a person <|image|> at the beach"
DEMO_NAME="single_subject_test"

CUDA_VISIBLE_DEVICES=0 accelerate launch \
    --mixed_precision=fp16 \
    fastcomposer/inference.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --finetuned_model_path model/fastcomposer \
    --test_reference_folder data/${DEMO_NAME} \
    --test_caption "${CAPTION}" \
    --output_dir outputs/${DEMO_NAME} \
    --max_num_objects 1 \
    --num_images_per_prompt 4 \
    --seed 42
```

### Multi-Subject Generation (Default Example)

```bash
CAPTION="a man <|image|> and a man <|image|> are reading book together"
DEMO_NAME="newton_einstein"

# Full invocation as shown in scripts/run_inference.sh
```

**Sources:** [scripts/run_inference.sh:1-27]()

### High-Quality Generation

For higher quality outputs, increase inference steps and adjust guidance:

```bash
--inference_steps 100 \
--guidance_scale 7.5 \
--start_merge_step 15 \
--num_images_per_prompt 8
```

### Fast Generation

For faster inference with acceptable quality:

```bash
--inference_steps 25 \
--guidance_scale 5 \
--start_merge_step 5 \
--num_images_per_prompt 1
```

**Sources:** [scripts/run_inference.sh:23-25]()

## Required Parameters

The following parameters must be specified for successful inference:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `--pretrained_model_name_or_path` | Base Stable Diffusion model | `runwayml/stable-diffusion-v1-5` |
| `--finetuned_model_path` | FastComposer checkpoint directory | `model/fastcomposer` |
| `--test_reference_folder` | Subject image directory | `data/my_test` |
| `--test_caption` | Text prompt with tokens | `"a person <\|image\|> ..."` |
| `--output_dir` | Output image directory | `outputs/my_test` |
| `--image_encoder_type` | Image encoder architecture | `clip` |
| `--image_encoder_name_or_path` | Image encoder checkpoint | `openai/clip-vit-large-patch14` |

**Sources:** [scripts/run_inference.sh:7-14](), [fastcomposer/inference.py:24-49]()

## Parameter Verification

Before running inference, verify that:

1. **Model files exist**: Check that `--finetuned_model_path` contains `pytorch_model.bin`
2. **Reference images exist**: Ensure `--test_reference_folder` contains subdirectories with subject images
3. **Token count matches**: Number of `<|image|>` tokens in caption matches number of subject directories
4. **max_num_objects sufficient**: `--max_num_objects` is ≥ number of subjects in prompt

The script performs basic validation but does not catch all misconfigurations. Output errors typically manifest as:
- Missing file errors: Check paths
- Shape mismatches: Verify token count and max_num_objects alignment
- CUDA OOM: Reduce `--num_images_per_prompt` or image resolution

**Sources:** [fastcomposer/inference.py:22-173]()

---

# Page: Generation Parameters

# Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/run_gradio.py](demo/run_gradio.py)
- [fastcomposer/pipeline.py](fastcomposer/pipeline.py)
- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



This page provides a comprehensive guide to the parameters that control image generation during inference in FastComposer. These parameters affect image quality, identity preservation, prompt adherence, and generation speed.

For information about running inference workflows, see [Running Inference](#5.2). For details on the inference pipeline mechanics, see [Inference Pipeline](#5.1).

---

## Overview

FastComposer's generation process is controlled by several categories of parameters:

1. **Denoising parameters** - Control the diffusion process (steps, guidance)
2. **Delayed conditioning parameters** - Control when subject information is injected (alpha, merge step)
3. **Prompt parameters** - Define generation content (positive/negative prompts)
4. **Output parameters** - Specify image dimensions and format
5. **Sampling parameters** - Control randomness and batch size

These parameters are exposed through multiple interfaces: the Gradio web demo [demo/run_gradio.py](), the Cog API [predict.py](), and command-line scripts [fastcomposer/utils.py:311-332]().

---

## Core Denoising Parameters

### guidance_scale

The classifier-free guidance scale controls how strongly the model follows the text prompt versus generating unconditional samples.

**Type:** `float`  
**Default:** `7.5` (pipeline), `5` (Gradio/CLI)  
**Range:** `> 1.0` (typically 1-15)  
**Effect:**
- Higher values → stronger adherence to text prompt, but may reduce image quality
- Lower values → more natural/diverse images, but less prompt alignment

```mermaid
graph LR
    GS["guidance_scale"]
    UP["Unconditional<br/>Prediction"]
    CP["Conditional<br/>Prediction"]
    NOISE["Final Noise<br/>Prediction"]
    
    GS --> CALC["noise_uncond +<br/>guidance_scale *<br/>(noise_cond - noise_uncond)"]
    UP --> CALC
    CP --> CALC
    CALC --> NOISE
```

**Code Implementation:**

The guidance scale is applied during each denoising step in the UNet forward pass:

[fastcomposer/pipeline.py:318-322]()

**Interface Definitions:**
- Gradio: Slider, 1-10, default 5 [demo/run_gradio.py:142-148]()
- CLI: `--guidance_scale`, default 5 [fastcomposer/utils.py:313]()
- Pipeline: `guidance_scale` parameter, default 7.5 [fastcomposer/pipeline.py:118]()

**Sources:** [fastcomposer/pipeline.py:149-154](), [demo/run_gradio.py:142-148](), [fastcomposer/utils.py:313]()

---

### num_inference_steps

The number of denoising steps in the diffusion process. More steps generally produce higher quality but take longer.

**Type:** `int`  
**Default:** `50`  
**Range:** 1-300 (practical range: 20-100)  
**Effect:**
- More steps → higher quality, better detail, longer generation time
- Fewer steps → faster generation, but may lose detail or introduce artifacts

| Steps | Quality | Time (relative) | Use Case |
|-------|---------|-----------------|----------|
| 20-30 | Medium | 1x | Quick previews |
| 40-60 | High | 2x | Standard generation |
| 80-100 | Very High | 3x | Final outputs |
| 150+ | Marginal gains | 5x+ | Rarely beneficial |

**Code Implementation:**

The scheduler uses this value to compute the timestep sequence:

[fastcomposer/pipeline.py:266-267]()

**Interface Definitions:**
- Gradio: `num_steps`, slider 1-300, default 50 [demo/run_gradio.py:149-155]()
- CLI: `--inference_steps`, default 50 [fastcomposer/utils.py:312]()
- Pipeline: `num_inference_steps`, default 50 [fastcomposer/pipeline.py:117]()

**Sources:** [fastcomposer/pipeline.py:117](), [fastcomposer/pipeline.py:266-267](), [demo/run_gradio.py:149-155](), [fastcomposer/utils.py:312]()

---

### seed

Random seed for reproducible generation. Controls the initial latent noise.

**Type:** `int`  
**Default:** `-1` (random)  
**Range:** -1 (random) or 0-1000000  
**Effect:**
- Same seed → identical generation (with same other parameters)
- `-1` → different random seed each time

**Code Implementation:**

[demo/run_gradio.py:51-54]()

The generator is passed to latent initialization:

[fastcomposer/pipeline.py:271-280]()

**Interface Definitions:**
- Gradio: Slider -1 to 1000000, default -1 [demo/run_gradio.py:134-141]()

**Sources:** [demo/run_gradio.py:51-54](), [fastcomposer/pipeline.py:271-280]()

---

### num_images_per_prompt

Number of images to generate for each prompt in a single batch.

**Type:** `int`  
**Default:** `1`  
**Range:** 1-8 (limited by GPU memory)  
**Effect:**
- Generates multiple variations with different latent initializations
- All images share the same prompt embeddings

**Code Implementation:**

This parameter affects batch size and latent preparation:

[fastcomposer/pipeline.py:261]() - Repeat augmented embeddings
[fastcomposer/pipeline.py:272]() - Prepare latents with multiplied batch size

**Interface Definitions:**
- Gradio: `num_images`, slider 1-8, default 4 [demo/run_gradio.py:125-131]()
- CLI: `--num_images_per_prompt`, default 1 [fastcomposer/utils.py:314]()
- Pipeline: `num_images_per_prompt`, default 1 [fastcomposer/pipeline.py:120]()

**Sources:** [fastcomposer/pipeline.py:120](), [fastcomposer/pipeline.py:261](), [fastcomposer/pipeline.py:272](), [demo/run_gradio.py:125-131]()

---

## Delayed Conditioning Parameters

FastComposer's key innovation is **delayed conditioning**: starting with text-only guidance for layout, then merging in subject-specific guidance for identity preservation.

### alpha_

The primary parameter controlling delayed conditioning. Determines what fraction of denoising steps use subject-augmented prompts.

**Type:** `float`  
**Default:** `0.7` (pipeline), `0.75` (Gradio)  
**Range:** 0.0-1.0  
**Effect:**
- `alpha_ = 0.7` → first 30% steps use text-only, last 70% use image-augmented
- **Higher alpha** (e.g., 0.8-0.9) → more identity preservation, may reduce prompt flexibility
- **Lower alpha** (e.g., 0.5-0.6) → better prompt adherence, may lose subject identity

```mermaid
graph TB
    subgraph "Generation Timeline (50 steps)"
        direction LR
        START["Step 0<br/>(most noisy)"]
        MERGE["Step 15<br/>(merge point)<br/>alpha=0.7"]
        END["Step 50<br/>(clean image)"]
        
        START -->|"Text-only<br/>conditioning"| MERGE
        MERGE -->|"Subject-augmented<br/>conditioning"| END
    end
    
    ALPHA["alpha_ = 0.7"]
    STEPS["num_inference_steps = 50"]
    
    ALPHA --> CALC["start_subject_conditioning_step<br/>= (1 - 0.7) * 50 = 15"]
    STEPS --> CALC
    CALC --> MERGE
```

**Code Implementation:**

The merge step is computed from alpha:

[fastcomposer/pipeline.py:282]()

Conditioning switches based on step index:

[fastcomposer/pipeline.py:300-307]()

**Tuning Guidelines:**

| Use Case | Recommended Alpha | Rationale |
|----------|------------------|-----------|
| Strong identity match required | 0.80-0.90 | More subject conditioning steps |
| Creative/stylized outputs | 0.50-0.65 | More prompt flexibility |
| Multi-subject balance | 0.70-0.75 | Default balanced setting |
| Exact pose/composition | 0.60-0.70 | Layout established earlier |

**Interface Definitions:**
- Gradio: `alpha_`, slider 0-1 step 0.05, default 0.75 [demo/run_gradio.py:117-124]()
- Pipeline: `alpha_`, default 0.7 [fastcomposer/pipeline.py:131]()

**Sources:** [fastcomposer/pipeline.py:131](), [fastcomposer/pipeline.py:194-196](), [fastcomposer/pipeline.py:282](), [fastcomposer/pipeline.py:300-307](), [demo/run_gradio.py:117-124]()

---

### start_merge_step

An alternative way to specify delayed conditioning by directly setting the step number when subject conditioning begins.

**Type:** `int`  
**Default:** `0`  
**Range:** 0 to `num_inference_steps`  
**Effect:**
- Used in the alternative pipeline function `stable_diffusion_call_with_references_delayed_conditioning`
- `start_merge_step = 0` → subject conditioning from the beginning
- Higher values → more text-only steps before subject conditioning

**Code Implementation:**

This parameter is used in the alternative delayed conditioning implementation:

[fastcomposer/pipeline.py:473-480]()

**Relationship to alpha_:**

When using the main pipeline with `alpha_`, the effective merge step is:
```
merge_step = (1 - alpha_) * num_inference_steps
```

When using `start_merge_step` directly, you specify the exact step number.

**Interface Definitions:**
- CLI: `--start_merge_step`, default 0 [fastcomposer/utils.py:328-332]()
- Pipeline function: `start_merge_step` parameter, default 0 [fastcomposer/pipeline.py:394]()

**Sources:** [fastcomposer/utils.py:328-332](), [fastcomposer/pipeline.py:394](), [fastcomposer/pipeline.py:473-480]()

---

## Delayed Conditioning Logic Flow

```mermaid
flowchart TD
    START["Start Denoising Loop"]
    GET_STEP["Get current step i"]
    CHECK{"i <= merge_step?"}
    TEXT_ONLY["Use text-only<br/>prompt embeddings"]
    AUGMENTED["Use image-augmented<br/>prompt embeddings"]
    DENOISE["UNet denoising step"]
    CONTINUE{"More steps?"}
    
    START --> GET_STEP
    GET_STEP --> CHECK
    CHECK -->|Yes| TEXT_ONLY
    CHECK -->|No| AUGMENTED
    TEXT_ONLY --> DENOISE
    AUGMENTED --> DENOISE
    DENOISE --> CONTINUE
    CONTINUE -->|Yes| GET_STEP
    CONTINUE -->|No| END["Final Image"]
    
    MERGE_CALC["merge_step =<br/>(1 - alpha_) * num_steps"]
    MERGE_CALC -.-> CHECK
```

**Sources:** [fastcomposer/pipeline.py:294-307](), [fastcomposer/pipeline.py:467-480]()

---

## Prompt Parameters

### prompt

The main text prompt describing the desired image. Must contain `img` or `<|image|>` tokens to mark where subject images should be inserted.

**Type:** `str` or `List[str]`  
**Format:** Use `img` after the subject noun (e.g., "A woman img in a park")  
**Required:** Yes (unless `prompt_embeds` provided)

**Special Token Handling:**

The prompt is processed to extract token positions:

[fastcomposer/pipeline.py:49-80]()

**Example Prompts:**
- Single subject: `"A painting of a man img in the style of Van Gogh"`
- Two subjects: `"A woman img and a man img sitting in a park"`
- With attributes: `"A young girl img wearing a red dress"`

**Interface Definitions:**
- Gradio: Text input [demo/run_gradio.py:106-111]()
- Pipeline: `prompt` parameter [fastcomposer/pipeline.py:114]()

**Sources:** [fastcomposer/pipeline.py:49-80](), [fastcomposer/pipeline.py:114](), [demo/run_gradio.py:106-111]()

---

### negative_prompt

Describes features to avoid in the generated image. Uses negative guidance to steer generation away from unwanted attributes.

**Type:** `str` or `List[str]` (optional)  
**Default:** `None`  
**Common values:** Descriptions of bad anatomy, artifacts, deformities

**Typical Negative Prompt:**
```
"((((ugly)))), (((duplicate))), ((morbid)), ((mutilated)), 
[out of frame], extra fingers, mutated hands, ((poorly drawn hands)), 
((poorly drawn face)), (((mutation))), (((deformed))), ((ugly)), 
blurry, ((bad anatomy)), (((bad proportions))), ((extra limbs)), 
cloned face, (((disfigured))). out of frame, ugly, extra limbs, 
(bad anatomy), gross proportions, (malformed limbs), ((missing arms)), 
((missing legs)), (((extra arms))), (((extra legs))), mutated hands, 
(fused fingers), (too many fingers), (((long neck)))"
```

**Code Implementation:**

[fastcomposer/pipeline.py:249-257]()

**Interface Definitions:**
- Gradio: Text input with default value [demo/run_gradio.py:112-116]()
- Pipeline: `negative_prompt` parameter [fastcomposer/pipeline.py:119]()

**Sources:** [fastcomposer/pipeline.py:119](), [fastcomposer/pipeline.py:249-257](), [demo/run_gradio.py:112-116]()

---

### reference_subject_images

List of PIL images used as reference subjects. Number must match the number of `img` tokens in the prompt.

**Type:** `List[PIL.Image.Image]`  
**Required:** Yes (unless `augmented_prompt_embeds` provided)  
**Validation:** Number of images must equal number of `img` tokens

**Code Implementation:**

Image count validation:

[demo/run_gradio.py:41-49]()

Images are encoded and fused with text:

[fastcomposer/pipeline.py:83-108]()

**Interface Definitions:**
- Gradio: Two image upload widgets [demo/run_gradio.py:94-103]()
- Pipeline: `reference_subject_images` parameter [fastcomposer/pipeline.py:132]()

**Sources:** [demo/run_gradio.py:41-49](), [fastcomposer/pipeline.py:83-108](), [fastcomposer/pipeline.py:132]()

---

## Output Parameters

### height and width

Dimensions of the generated image in pixels.

**Type:** `int` (optional)  
**Default:** `unet.config.sample_size * vae_scale_factor` (typically 512)  
**Common values:** 512, 768 (must be multiples of 8)  
**Effect:**
- Larger sizes → more detail, more VRAM usage
- Model is trained at 512x512, other sizes may reduce quality

**Code Implementation:**

[fastcomposer/pipeline.py:213-214]()

**Interface Definitions:**
- Gradio: Fixed at 512x512 [demo/run_gradio.py:60-61]()
- CLI: `--generate_width`, `--generate_height`, default 512 [fastcomposer/utils.py:378-387]()

**Sources:** [fastcomposer/pipeline.py:142-145](), [fastcomposer/pipeline.py:213-214](), [demo/run_gradio.py:60-61]()

---

### output_type

Format of the output images.

**Type:** `str` (optional)  
**Default:** `"pil"`  
**Options:**
- `"pil"` → PIL Image objects
- `"np"` → NumPy arrays
- `"latent"` → Raw latent tensors (no VAE decoding)

**Code Implementation:**

[fastcomposer/pipeline.py:339-361]()

**Sources:** [fastcomposer/pipeline.py:178-180](), [fastcomposer/pipeline.py:339-361]()

---

## Parameter Interaction Matrix

Understanding how parameters interact is crucial for effective generation tuning:

| Parameter Pair | Interaction | Recommendation |
|---------------|-------------|----------------|
| `guidance_scale` + `alpha_` | Both affect prompt adherence | Lower guidance with higher alpha for balanced results |
| `num_steps` + `alpha_` | Merge step = `(1-alpha) * num_steps` | Adjust alpha based on total steps |
| `num_steps` + `guidance_scale` | More steps allow higher guidance | 50 steps: guidance 5-7; 100 steps: guidance 7-10 |
| `alpha_` + multiple subjects | Identity preservation per subject | Higher alpha (0.8+) for multi-subject identity |
| `seed` + `num_images_per_prompt` | Independent variations | Use same seed with num_images=1 for exact reproduction |

**Sources:** Analysis based on [fastcomposer/pipeline.py:282](), [fastcomposer/pipeline.py:300-322]()

---

## Complete Parameter Flow Diagram

```mermaid
flowchart TB
    subgraph "Input Parameters"
        PROMPT["prompt<br/>(with img tokens)"]
        REF_IMG["reference_subject_images<br/>(PIL Images)"]
        ALPHA["alpha_<br/>(0.0-1.0)"]
        GUIDE["guidance_scale<br/>(1.0-15.0)"]
        STEPS["num_inference_steps<br/>(20-100)"]
        SEED["seed<br/>(-1 or 0-1000000)"]
        NEG["negative_prompt"]
    end
    
    subgraph "Encoding Stage"
        TOK["Tokenize & Mask<br/>_tokenize_and_mask_noun_phrases_ends"]
        IMG_ENC["Encode Reference Images<br/>image_encoder"]
        TXT_ENC["Encode Text<br/>text_encoder"]
        FUSE["Fuse Embeddings<br/>postfuse_module"]
    end
    
    subgraph "Generation Stage"
        SCHED["Set Timesteps<br/>scheduler.set_timesteps"]
        CALC_MERGE["Calculate Merge Step<br/>merge_step = (1-alpha_) * num_steps"]
        INIT_LAT["Initialize Latents<br/>prepare_latents(generator)"]
        LOOP["Denoising Loop"]
        SWITCH{"Step <= merge_step?"}
        TEXT_COND["Text-only<br/>Conditioning"]
        AUG_COND["Augmented<br/>Conditioning"]
        UNET["UNet Forward<br/>+ Guidance"]
    end
    
    subgraph "Output Stage"
        DECODE["VAE Decode<br/>decode_latents"]
        SAFETY["Safety Check"]
        OUTPUT["PIL Images"]
    end
    
    PROMPT --> TOK
    PROMPT --> TXT_ENC
    REF_IMG --> IMG_ENC
    NEG --> TXT_ENC
    
    TOK --> FUSE
    IMG_ENC --> FUSE
    TXT_ENC --> FUSE
    
    STEPS --> SCHED
    STEPS --> CALC_MERGE
    ALPHA --> CALC_MERGE
    SEED --> INIT_LAT
    
    FUSE --> LOOP
    SCHED --> LOOP
    INIT_LAT --> LOOP
    GUIDE --> UNET
    
    LOOP --> SWITCH
    SWITCH -->|Yes| TEXT_COND
    SWITCH -->|No| AUG_COND
    TEXT_COND --> UNET
    AUG_COND --> UNET
    UNET --> LOOP
    
    LOOP --> DECODE
    DECODE --> SAFETY
    SAFETY --> OUTPUT
```

**Sources:** [fastcomposer/pipeline.py:112-371](), [demo/run_gradio.py:18-70]()

---

## Interface-Specific Parameter Access

Different interfaces expose parameters in different ways:

### Gradio Web Demo

Parameters are exposed as interactive UI elements:

```mermaid
graph TB
    subgraph "Main Controls"
        IMG1["image1<br/>Image Upload"]
        IMG2["image2<br/>Image Upload"]
        PROMPT_UI["prompt<br/>Text Input"]
        NEG_UI["negative_prompt<br/>Text Input"]
        ALPHA_UI["alpha_<br/>Slider: 0-1, step 0.05"]
        NUM_IMG["num_images<br/>Slider: 1-8"]
        RUN["Run Button"]
    end
    
    subgraph "Advanced Options (Accordion)"
        SEED_UI["seed<br/>Slider: -1 to 1000000"]
        GUIDE_UI["guidance_scale<br/>Slider: 1-10"]
        STEPS_UI["num_steps<br/>Slider: 1-300"]
    end
    
    IMG1 --> RUN
    IMG2 --> RUN
    PROMPT_UI --> RUN
    NEG_UI --> RUN
    ALPHA_UI --> RUN
    NUM_IMG --> RUN
    SEED_UI --> RUN
    GUIDE_UI --> RUN
    STEPS_UI --> RUN
    
    RUN --> INFER["model.inference()"]
```

**Sources:** [demo/run_gradio.py:88-176]()

---

### Command-Line Interface

Parameters are passed as command-line arguments:

```bash
python fastcomposer/inference.py \
    --test_caption "A man img in a suit" \
    --test_reference_folder ./references \
    --inference_steps 50 \
    --guidance_scale 5 \
    --num_images_per_prompt 4 \
    --start_merge_step 0
```

**Key CLI Arguments:**
- `--inference_steps` [fastcomposer/utils.py:312]()
- `--guidance_scale` [fastcomposer/utils.py:313]()
- `--num_images_per_prompt` [fastcomposer/utils.py:314]()
- `--start_merge_step` [fastcomposer/utils.py:328-332]()

**Sources:** [fastcomposer/utils.py:311-332]()

---

### Direct Pipeline API

Parameters are passed directly to the `__call__` method:

```python
from demo.pipeline import convert_model_to_pipeline

pipe = convert_model_to_pipeline(args, device)
images = pipe(
    prompt="A woman img and a man img in a park",
    reference_subject_images=[image1, image2],
    num_inference_steps=50,
    guidance_scale=5.0,
    alpha_=0.75,
    num_images_per_prompt=4,
    generator=torch.manual_seed(42)
).images
```

**Complete Parameter List:**
[fastcomposer/pipeline.py:112-133]()

**Sources:** [fastcomposer/pipeline.py:112-211]()

---

## Advanced Parameter Combinations

### High Identity Preservation

For strong identity match (e.g., portrait replacement):

```python
alpha_ = 0.85  # 85% subject conditioning
guidance_scale = 6.0  # Moderate guidance
num_inference_steps = 60  # More steps for quality
```

**Effect:** Subject identity is strongly preserved, prompt flexibility is reduced.

---

### Creative Composition

For artistic variations with subject inspiration:

```python
alpha_ = 0.55  # 55% subject conditioning
guidance_scale = 7.5  # Higher guidance for prompt
num_inference_steps = 50  # Standard steps
```

**Effect:** More freedom for creative interpretation, some identity drift possible.

---

### Multi-Subject Balance

For scenes with multiple subjects requiring balanced identity:

```python
alpha_ = 0.75  # Default balanced setting
guidance_scale = 5.0  # Lower guidance to avoid conflicts
num_inference_steps = 50  # Standard steps
```

**Effect:** Good balance between multiple subject identities and scene composition.

---

### Fast Preview Generation

For quick iterations during experimentation:

```python
alpha_ = 0.70  # Standard setting
guidance_scale = 5.0  # Standard guidance
num_inference_steps = 25  # Half the steps
num_images_per_prompt = 1  # Single image
```

**Effect:** 2x faster generation with acceptable quality loss.

---

## Parameter Validation

The pipeline performs validation on input parameters:

```mermaid
flowchart TD
    START["Pipeline __call__"]
    
    CHECK1{"prompt and<br/>reference_images<br/>provided?"}
    CHECK2{"Number of img tokens<br/>== Number of images?"}
    CHECK3{"guidance_scale > 1.0?"}
    CHECK4{"Valid height/width?"}
    
    ERROR1["Error: Must provide<br/>prompt + images"]
    ERROR2["Error: Token-image<br/>count mismatch"]
    ERROR3["Error: CFG requires<br/>guidance_scale > 1"]
    ERROR4["Error: Invalid<br/>dimensions"]
    
    PROCEED["Proceed with<br/>Generation"]
    
    START --> CHECK1
    CHECK1 -->|No| ERROR1
    CHECK1 -->|Yes| CHECK2
    CHECK2 -->|No| ERROR2
    CHECK2 -->|Yes| CHECK3
    CHECK3 -->|No| ERROR3
    CHECK3 -->|Yes| CHECK4
    CHECK4 -->|No| ERROR4
    CHECK4 -->|Yes| PROCEED
```

**Validation Code:**

Image count validation: [demo/run_gradio.py:41-49]()  
Input validation: [fastcomposer/pipeline.py:217-228]()  
CFG validation: [fastcomposer/pipeline.py:242-244]()

**Sources:** [demo/run_gradio.py:41-49](), [fastcomposer/pipeline.py:217-244]()

---

## Troubleshooting Parameter Issues

| Issue | Likely Cause | Solution |
|-------|-------------|----------|
| Subject identity lost | `alpha_` too low | Increase to 0.80-0.85 |
| Prompt not followed | `guidance_scale` too low or `alpha_` too high | Increase guidance or decrease alpha |
| Artifacts/noise | `num_inference_steps` too low | Increase to 50+ steps |
| Images too similar | Same `seed` used | Use `seed=-1` for random seeds |
| Out of memory | `num_images_per_prompt` too high | Reduce to 1-2 images |
| Mismatch error | Wrong number of reference images | Ensure img token count == image count |
| Subject appears wrong step | Incorrect `alpha_` or `start_merge_step` | Verify merge step calculation |

**Sources:** Analysis based on parameter effects documented throughout [fastcomposer/pipeline.py]() and [demo/run_gradio.py]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/run_gradio.py](demo/run_gradio.py)
- [predict.py](predict.py)

</details>



## Purpose and Scope

This document provides an overview of the three primary user interfaces for interacting with FastComposer: the Gradio web demo, the Cog API interface, and the command-line inference tools. These interfaces provide different access patterns for the same underlying model, enabling interactive experimentation, production deployment, and automated evaluation respectively.

For detailed configuration of model parameters used across these interfaces, see [Configuration System](#7). For information about the underlying pipeline and generation process, see [Pipeline System](#3.2) and [Inference Pipeline](#5.1).

## Overview

FastComposer provides three distinct user interfaces, each optimized for different use cases:

1. **Gradio Web Demo**: An interactive browser-based interface for experimenting with multi-subject image generation
2. **Cog API Interface**: A containerized prediction API for production deployments and external integrations
3. **Command-Line Interface**: Shell scripts for batch inference and automated evaluation workflows

All three interfaces share the same core components and pipeline, ensuring consistent behavior and image quality across different access methods. They differ primarily in their input/output handling, deployment model, and user interaction patterns.

**Sources:** [README.md:1-87](), [demo/run_gradio.py:1-187](), [predict.py:1-285]()

## System Architecture

The following diagram illustrates how the three user interfaces connect to the shared pipeline infrastructure:

```mermaid
graph TB
    subgraph "User Interfaces"
        GradioUI["Gradio Web UI<br/>run_gradio.py<br/>Browser-based"]
        CogAPI["Cog Predictor<br/>predict.py<br/>HTTP API"]
        CLI["CLI Scripts<br/>run_inference.sh<br/>run.py"]
    end
    
    subgraph "Interface Adapters"
        ModelWrapper["ModelWrapper<br/>inference() method"]
        PredictorSetup["Predictor.setup()<br/>Predictor.predict()"]
        CLIRunner["Script execution<br/>parse_args()"]
    end
    
    subgraph "Pipeline Layer"
        ConvertModel["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        SDPipeline["StableDiffusionFastCompposerPipeline<br/>pipeline.py"]
    end
    
    subgraph "Core Components"
        FCModel["FastComposerModel<br/>model.py"]
        UNet["UNet2DConditionModel"]
        TextEnc["Text Encoder + PostFuse"]
        ImgEnc["Image Encoder"]
        Tokenizer["CLIPTokenizer<br/>special token: img"]
    end
    
    subgraph "Outputs"
        GradioOut["Gallery display<br/>PIL Images"]
        CogOut["File paths<br/>/tmp/out_*.png"]
        CLIOut["Saved images<br/>output directories"]
    end
    
    GradioUI --> ModelWrapper
    CogAPI --> PredictorSetup
    CLI --> CLIRunner
    
    ModelWrapper --> ConvertModel
    PredictorSetup --> SDPipeline
    CLIRunner --> ConvertModel
    
    ConvertModel --> SDPipeline
    
    SDPipeline --> FCModel
    FCModel --> UNet
    FCModel --> TextEnc
    FCModel --> ImgEnc
    SDPipeline --> Tokenizer
    
    ModelWrapper --> GradioOut
    PredictorSetup --> CogOut
    CLIRunner --> CLIOut
```

**Sources:** [demo/run_gradio.py:4-86](), [predict.py:22-76](), [README.md:30-50]()

## Interface Comparison

The following table summarizes the key characteristics of each interface:

| Feature | Gradio Web Demo | Cog API Interface | Command-Line Interface |
|---------|----------------|-------------------|------------------------|
| **Entry Point** | `demo/run_gradio.py` | `predict.py` | `scripts/run_inference.sh` |
| **User Interaction** | Web browser UI | HTTP API calls | Shell commands |
| **Input Method** | File upload + form | JSON parameters + file paths | Command-line arguments + config files |
| **Output Format** | Gallery display in browser | File paths to saved images | Directory of saved images |
| **Deployment** | Local server (port 8080) | Docker container via Cog | Direct Python execution |
| **Primary Use Case** | Interactive exploration | Production API, external integrations | Batch processing, evaluation |
| **Concurrency** | Queue-based (via Gradio) | Single prediction per container | Script-level parallelization |
| **Configuration** | UI controls + defaults | Function parameters + defaults | Command-line args + config files |
| **Dependencies** | Gradio library | Cog framework | Accelerate library |
| **Number of Images** | Up to 2 reference images | Up to 2 reference images | Configurable (dataset-based) |

**Sources:** [demo/run_gradio.py:1-187](), [predict.py:1-285](), [README.md:30-66]()

## Gradio Web Demo

The Gradio interface provides an interactive web application accessible through a browser at `http://0.0.0.0:8080`. Users can:

- Upload up to 2 reference subject images (`image1`, `image2`)
- Enter text prompts with special `img` tokens marking subject positions
- Adjust generation parameters via sliders and text inputs
- View generated images in a gallery layout
- Receive real-time error messages about input validation

The interface is implemented through the `ModelWrapper` class [demo/run_gradio.py:13-71]() which wraps the pipeline and provides the `inference()` method. The demo validates that the number of `img` tokens in the prompt matches the number of uploaded images [demo/run_gradio.py:41-49]().

Key parameters exposed in the UI:
- `alpha_`: Controls identity preservation vs. prompt consistency (slider: 0-1)
- `guidance_scale`: Classifier-free guidance strength (slider: 1-10)
- `num_steps`: Number of denoising steps (slider: 1-300)
- `num_images`: Number of images to generate (slider: 1-8)
- `seed`: Random seed for reproducibility (slider: -1 to 1000000)

For detailed usage instructions, see [Gradio Web Demo](#6.1).

**Sources:** [demo/run_gradio.py:13-176](), [README.md:30-36]()

## Cog API Interface

The Cog interface provides a containerized prediction API suitable for production deployments. It implements the Cog `BasePredictor` interface with two key methods:

- `setup()`: Loads the model into memory once during container initialization [predict.py:23-76]()
- `predict()`: Processes individual prediction requests with input validation [predict.py:78-160]()

The predictor loads the FastComposer model checkpoint from `model/fastcomposer/pytorch_model.bin` and constructs a `StableDiffusionFastCompposerPipeline` with all necessary components (UNet, text encoder, image encoder, postfuse module) [predict.py:36-74]().

Input parameters are defined using Cog's `Input` type annotations with validation constraints:
- `image1`: Required first reference image (Path)
- `image2`: Optional second reference image (Path, default=None)
- `prompt`: Text description with `img` tokens (str)
- `alpha`: Identity preservation weight (float, range: 0-1)
- `num_steps`: Denoising steps (int, range: 1-300)
- `num_images_per_prompt`: Number of outputs (int, range: 1-4)
- `guidance_scale`: CFG scale (float, range: 1.5-50)
- `width`, `height`: Output dimensions (int, default: 512)
- `seed`: Random seed (int, optional)

The predictor returns a list of `Path` objects pointing to saved PNG files [predict.py:154-160]().

For deployment details and API usage, see [Cog API Interface](#6.2).

**Sources:** [predict.py:22-161](), [README.md:1-87]()

## Command-Line Interface

The command-line interface provides shell scripts for batch inference and evaluation workflows. Two primary scripts are available:

1. **Batch Inference**: `scripts/run_inference.sh` - Generates images for predefined prompts and subjects
2. **Single Object Evaluation**: `evaluation/single_object/run.py` - Automated quality assessment

Both interfaces use the same underlying pipeline but differ in their orchestration:

```mermaid
graph LR
    ShellScript["run_inference.sh<br/>Environment setup<br/>CUDA config"]
    InferencePy["inference.py<br/>Generation loop"]
    EvalScript["run.py<br/>Test combinations"]
    EvalMetrics["single_object_evaluation.py<br/>Quality metrics"]
    
    Pipeline["convert_model_to_pipeline()<br/>Model loading"]
    
    ShellScript --> InferencePy
    EvalScript --> Pipeline
    InferencePy --> Pipeline
    EvalScript --> EvalMetrics
    
    Pipeline --> Output["Generated images<br/>Saved to disk"]
```

The inference script accepts command-line arguments through `parse_args()` [demo/run_gradio.py:5]() and supports:
- `--finetuned_model_path`: Path to model checkpoint
- `--mixed_precision`: Precision mode (fp16, bf16)
- `--dataset_name`: Dataset directory for batch processing
- `--output_dir`: Directory for saving generated images
- `--seed`: Random seed for reproducibility
- `--num_images_per_prompt`: Number of outputs per prompt

The evaluation interface extends this with additional functionality for generating test combinations and computing quality metrics [README.md:44-50]().

For detailed command-line usage, see [Command Line Interface](#6.3).

**Sources:** [README.md:39-50](), [demo/run_gradio.py:4-6]()

## Common Pipeline Integration

All three interfaces converge on a shared pipeline construction pattern that ensures consistent behavior:

```mermaid
graph TB
    Interface["Any Interface<br/>Gradio / Cog / CLI"]
    
    subgraph "Model Loading"
        LoadArgs["parse_args() or<br/>load_default_args()"]
        LoadCheckpoint["Load pytorch_model.bin<br/>from disk or HuggingFace"]
        CreateModel["FastComposerModel.from_pretrained()"]
    end
    
    subgraph "Pipeline Construction"
        LoadPipeline["StableDiffusionFastCompposerPipeline<br/>.from_pretrained()"]
        SetComponents["Assign components:<br/>unet, text_encoder,<br/>image_encoder, postfuse_module"]
        SetTokenizer["Setup CLIPTokenizer<br/>Add special token: img"]
        SetTransforms["Setup object_transforms:<br/>PadToSquare + Resize"]
    end
    
    subgraph "Inference Execution"
        PrepareInputs["Process reference images<br/>Parse prompt tokens"]
        ValidateInputs["Validate #img tokens<br/>matches #images"]
        RunPipeline["pipeline.__call__()<br/>Delayed conditioning"]
        ReturnImages["Return PIL Images"]
    end
    
    Interface --> LoadArgs
    LoadArgs --> LoadCheckpoint
    LoadCheckpoint --> CreateModel
    CreateModel --> LoadPipeline
    LoadPipeline --> SetComponents
    SetComponents --> SetTokenizer
    SetTokenizer --> SetTransforms
    SetTransforms --> PrepareInputs
    PrepareInputs --> ValidateInputs
    ValidateInputs --> RunPipeline
    RunPipeline --> ReturnImages
```

**Key Shared Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `FastComposerModel` | Model class | Core model with UNet, encoders, and postfuse module |
| `StableDiffusionFastCompposerPipeline` | Pipeline class | Orchestrates delayed conditioning and generation |
| `CLIPTokenizer` | Tokenizer | Processes prompts with special `img` tokens |
| `PadToSquare` + `Resize` | Transforms | Preprocesses reference images to 224×224 or 256×256 |
| `image_token_id` | int | Token ID for `img` special token |
| `object_transforms` | torch.nn.Sequential | Image preprocessing pipeline |

**Validation Pattern:**

All interfaces validate that the number of `img` tokens in the prompt matches the number of reference images provided:

```
num_subject_in_text = (tokenizer.encode(prompt) == image_token_id).sum()
assert num_subject_in_text == len(reference_images)
```

This validation occurs at [demo/run_gradio.py:41-49](), [predict.py:128-135](), ensuring consistent error handling across interfaces.

**Sources:** [demo/run_gradio.py:13-86](), [predict.py:23-76](), [README.md:1-87]()

## Input Format Specification

All interfaces accept the same logical input format but differ in how users provide these inputs:

### Text Prompts

Prompts must include the special token `img` at positions where reference subjects should appear. The token must come **after** the subject noun:

- Valid: `"A woman img and a man img in the snow"`
- Valid: `"A painting of a man img in the style of Van Gogh"`
- Invalid: `"A img woman and a img man in the snow"` (token before noun)

### Reference Images

- **Number**: 1-2 images (single or multi-subject generation)
- **Order**: Must match the order of `img` tokens in the prompt
- **Format**: PIL Image or file path (depending on interface)
- **Preprocessing**: Automatically padded to square and resized to `object_resolution` (224×224 or 256×256)

### Generation Parameters

Standard parameters across all interfaces:

- `alpha` (or `alpha_`): Range [0, 1], controls identity preservation
- `guidance_scale`: Range [1, 50], controls prompt adherence
- `num_inference_steps` (or `num_steps`): Range [1, 300], typically 50
- `num_images_per_prompt`: Number of output images to generate
- `seed`: Random seed for reproducibility
- `width`, `height`: Output image dimensions (default: 512×512)

**Sources:** [demo/run_gradio.py:106-124](), [predict.py:83-118]()

## Error Handling and Validation

All interfaces implement common validation checks:

1. **Image Upload Validation**: At least one reference image must be provided
   - Gradio: Returns empty gallery with error message [demo/run_gradio.py:38-39]()
   - Cog: Raises assertion error [predict.py:126]()

2. **Token Count Validation**: Number of `img` tokens must match number of images
   - Gradio: Returns error message to UI [demo/run_gradio.py:46-49]()
   - Cog: Raises assertion with descriptive message [predict.py:132-135]()

3. **Seed Handling**: Random seed generation when not specified
   - Gradio: `-1` triggers random seed [demo/run_gradio.py:51-52]()
   - Cog: `None` triggers random seed from OS entropy [predict.py:137-139]()

These consistent validation patterns ensure predictable behavior regardless of which interface is used.

**Sources:** [demo/run_gradio.py:38-54](), [predict.py:126-139]()

---

# Page: Gradio Web Demo

# Gradio Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/pipeline.py](demo/pipeline.py)
- [demo/run_gradio.py](demo/run_gradio.py)

</details>



**Purpose**: This document describes the interactive web interface for FastComposer, implemented using the Gradio framework. It covers how to launch the demo, the UI components available to users, and the implementation details of how user inputs are processed and converted into generated images.

For command-line batch inference, see [Command Line Interface](#6.3). For production API deployment, see [Cog API Interface](#6.2). For detailed information about the underlying generation process, see [Inference Pipeline](#5.1).

---

## Overview

The Gradio web demo provides an interactive browser-based interface for exploring FastComposer's multi-subject image generation capabilities. Users can upload reference subject images, enter text prompts with `<|image|>` placeholders (represented as `img` tokens), and adjust generation parameters through an intuitive interface. The demo runs a local web server accessible at `0.0.0.0:8080`.

**Key Features**:
- Upload up to 2 reference subject images
- Interactive prompt editing with live validation
- Real-time parameter adjustment (guidance scale, alpha, steps, seed)
- Gallery view of generated images
- Error reporting and job status feedback

**Sources**: [demo/run_gradio.py:1-186](), [README.md:30-36]()

---

## System Architecture

The Gradio demo consists of three primary layers: the Gradio UI layer, the wrapper layer that adapts the pipeline for Gradio, and the underlying FastComposer pipeline.

```mermaid
graph TB
    subgraph "Browser UI Layer"
        UI["Gradio Interface<br/>(create_demo)"]
        IMG1["Image1 Upload<br/>gr.Image"]
        IMG2["Image2 Upload<br/>gr.Image"]
        PROMPT["Prompt Input<br/>gr.Text"]
        PARAMS["Parameter Sliders<br/>alpha_, guidance_scale, etc."]
        GALLERY["Result Gallery<br/>gr.Gallery"]
        STATUS["Job Status<br/>gr.Text"]
    end
    
    subgraph "Wrapper Layer"
        MW["ModelWrapper<br/>class"]
        INF_METHOD["inference()<br/>method"]
    end
    
    subgraph "Pipeline Layer"
        CONV["convert_model_to_pipeline()"]
        PIPE["StableDiffusionFastCompposerPipeline"]
        TOKENIZER["CLIPTokenizer<br/>+ img token"]
    end
    
    subgraph "Model Layer"
        FCM["FastComposerModel"]
        UNET["unet"]
        TENC["text_encoder"]
        IENC["image_encoder"]
        PF["postfuse_module"]
    end
    
    UI --> IMG1
    UI --> IMG2
    UI --> PROMPT
    UI --> PARAMS
    UI --> GALLERY
    UI --> STATUS
    
    IMG1 --> INF_METHOD
    IMG2 --> INF_METHOD
    PROMPT --> INF_METHOD
    PARAMS --> INF_METHOD
    
    INF_METHOD --> MW
    MW --> PIPE
    
    CONV --> PIPE
    CONV --> TOKENIZER
    CONV --> FCM
    
    PIPE --> UNET
    PIPE --> TENC
    PIPE --> IENC
    PIPE --> PF
    
    INF_METHOD --> GALLERY
    INF_METHOD --> STATUS
```

**Sources**: [demo/run_gradio.py:13-176](), [demo/pipeline.py:11-60]()

---

## Running the Demo

### Prerequisites

1. Environment setup (see [Getting Started](#2))
2. Downloaded model checkpoint at `model/fastcomposer/pytorch_model.bin`

### Launch Command

```bash
python demo/run_gradio.py --finetuned_model_path model/fastcomposer/pytorch_model.bin --mixed_precision "fp16"
```

**Required Arguments**:
| Argument | Description | Example Value |
|----------|-------------|---------------|
| `--finetuned_model_path` | Path to trained FastComposer checkpoint | `model/fastcomposer/pytorch_model.bin` |
| `--mixed_precision` | Precision mode for inference | `"fp16"`, `"bf16"`, or `"no"` |

### Server Configuration

The demo launches on [demo/run_gradio.py:182-186]():
- **Host**: `0.0.0.0` (accessible from any network interface)
- **Port**: `8080`
- **Queue**: Enabled with `api_open=False` for sequential request processing
- **Error Display**: Enabled for debugging

Access the interface by navigating to `http://localhost:8080` in your browser.

**Sources**: [demo/run_gradio.py:179-186](), [README.md:30-36]()

---

## Interface Components

The Gradio interface is structured into left and right columns for inputs and outputs respectively [demo/run_gradio.py:88-176]().

### Input Components (Left Column)

#### Image Upload Section

```mermaid
graph LR
    subgraph "Image Upload UI"
        IMG1["image1<br/>gr.Image(type='pil')"]
        EX1["Example: newton.jpeg"]
        IMG2["image2<br/>gr.Image(type='pil')"]
        EX2["Example: einstein.jpeg"]
    end
    
    IMG1 --> VALIDATION["Subject Count Validation"]
    IMG2 --> VALIDATION
    
    VALIDATION --> ERROR["Error: Mismatch<br/>returns empty list + error msg"]
    VALIDATION --> SUCCESS["Success: Proceed to inference"]
```

- **Image 1**: Primary subject reference [demo/run_gradio.py:94]()
- **Image 2**: Secondary subject reference (optional) [demo/run_gradio.py:99]()
- **Examples**: Pre-loaded sample images (`data/newton.jpeg`, `data/einstein.jpeg`)
- **Format**: PIL.Image.Image objects

#### Text Input Section

| Component | Type | Default Value | Description |
|-----------|------|---------------|-------------|
| `prompt` | gr.Text | `"A man img and a man img sitting in a park"` | Main generation prompt with `img` tokens |
| `negative_prompt` | gr.Text | Long exclusion list | Features to avoid (ugly, mutation, etc.) |

**Prompt Format**: Use `img` immediately after the subject word to mark augmentation positions (e.g., `"A woman img and a man img in the snow"`).

#### Parameter Controls

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `alpha_` | Slider | 0.0 - 1.0 (step 0.05) | 0.75 | Identity-text balance. Higher = stronger identity preservation |
| `num_images` | Slider | 1 - 8 (step 1) | 4 | Number of images to generate |
| `seed` | Slider (Advanced) | -1 - 1000000 | -1 | Random seed (-1 for random) |
| `guidance_scale` | Slider (Advanced) | 1 - 10 | 5 | Classifier-free guidance strength |
| `num_steps` | Slider (Advanced) | 1 - 300 | 50 | Denoising steps |

Advanced options are collapsed by default [demo/run_gradio.py:133]().

**Sources**: [demo/run_gradio.py:92-155]()

### Output Components (Right Column)

- **Generated Images**: `gr.Gallery` with 2-column grid layout [demo/run_gradio.py:157-159]()
- **Job Status**: `gr.Text` displaying success/error messages [demo/run_gradio.py:160]()

### Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant RunButton as "Run Button"
    participant InferenceMethod as "model.inference()"
    participant Validation as "Input Validation"
    participant Pipeline as "FastComposer Pipeline"
    participant Gallery as "Result Gallery"
    participant Status as "Job Status"
    
    User->>RunButton: Click
    RunButton->>InferenceMethod: Pass inputs
    InferenceMethod->>Validation: Check image count vs img tokens
    
    alt Validation Failed
        Validation->>Status: Error message
        Validation->>Gallery: Empty list
    else Validation Passed
        Validation->>InferenceMethod: Continue
        InferenceMethod->>Pipeline: Call pipeline
        Pipeline->>Gallery: Generated images
        InferenceMethod->>Status: "run successfully"
    end
```

**Sources**: [demo/run_gradio.py:162-176]()

---

## Implementation Details

### ModelWrapper Class

The `ModelWrapper` class [demo/run_gradio.py:13-71]() encapsulates the FastComposer pipeline and provides the `inference()` method that Gradio calls.

**Key Responsibilities**:
1. Input validation and preprocessing
2. Subject image collection
3. Token count validation
4. Seed handling
5. Pipeline invocation
6. Error message generation

#### Inference Method Signature

```python
def inference(
    self,
    image1: PIL.Image.Image,      # First reference image
    image2: PIL.Image.Image,      # Second reference image (optional)
    prompt: str,                  # Text prompt with 'img' tokens
    negative_prompt: str,         # Features to exclude
    seed: int,                    # Random seed (-1 for random)
    guidance_scale: float,        # CFG scale
    alpha_: float,                # Identity-text balance
    num_steps: int,               # Denoising steps
    num_images: int,              # Batch size
) -> Tuple[List[PIL.Image.Image], str]  # (images, status_message)
```

#### Input Processing Logic

```mermaid
graph TD
    START["inference() called"] --> COLLECT["Collect non-None images<br/>into list"]
    COLLECT --> CHECK_EMPTY{"len(image) == 0?"}
    CHECK_EMPTY -->|Yes| ERROR1["Return [], error message"]
    CHECK_EMPTY -->|No| COUNT_TOKENS["Count img tokens<br/>in prompt text"]
    
    COUNT_TOKENS --> VALIDATE{"num_tokens ==<br/>len(image)?"}
    VALIDATE -->|No| ERROR2["Return [], mismatch error"]
    VALIDATE -->|Yes| SEED_CHECK{"seed == -1?"}
    
    SEED_CHECK -->|Yes| RANDOM["Generate random seed<br/>np.random.randint(0, 1000000)"]
    SEED_CHECK -->|No| USE_SEED["Use provided seed"]
    
    RANDOM --> CREATE_GEN["Create torch generator"]
    USE_SEED --> CREATE_GEN
    
    CREATE_GEN --> CALL_PIPE["Call self.model()<br/>with all parameters"]
    CALL_PIPE --> RETURN["Return images, 'run successfully'"]
```

**Token Counting**: [demo/run_gradio.py:41-49]()
```python
num_subject_in_text = (
    np.array(self.model.special_tokenizer.encode(prompt))
    == self.model.image_token_id
).sum()
```

This counts occurrences of the special `img` token ID in the encoded prompt and validates it matches the number of uploaded images.

**Sources**: [demo/run_gradio.py:13-71]()

### Pipeline Initialization

The demo initialization process [demo/run_gradio.py:81-86]():

```mermaid
graph LR
    ARGS["parse_args()"] --> ACCEL["Create Accelerator<br/>with mixed_precision"]
    ACCEL --> CONV["convert_model_to_pipeline()"]
    
    subgraph "convert_model_to_pipeline()"
        LOAD_MODEL["Load FastComposerModel"]
        SETUP_PIPE["Setup Pipeline<br/>+ tokenizer"]
        LOAD_WEIGHTS["Load checkpoint weights"]
        ATTACH_COMPONENTS["Attach unet, encoders,<br/>postfuse_module"]
    end
    
    CONV --> LOAD_MODEL
    LOAD_MODEL --> SETUP_PIPE
    SETUP_PIPE --> LOAD_WEIGHTS
    LOAD_WEIGHTS --> ATTACH_COMPONENTS
    
    ATTACH_COMPONENTS --> WRAP["Wrap in ModelWrapper"]
    WRAP --> DEMO["create_demo()"]
```

**Pipeline Conversion**: [demo/pipeline.py:11-60]()

The `convert_model_to_pipeline()` function:
1. Loads `FastComposerModel` from pretrained base
2. Determines weight dtype based on mixed precision setting
3. Creates `CLIPTokenizer` and adds special `img` token [demo/pipeline.py:20-26]()
4. Instantiates `StableDiffusionFastCompposerPipeline` [demo/pipeline.py:28-30]()
5. Loads fine-tuned weights from checkpoint [demo/pipeline.py:32]()
6. Configures object transforms (PadToSquare, Resize) [demo/pipeline.py:35-50]()
7. Attaches model components to pipeline [demo/pipeline.py:51-56]()

**Sources**: [demo/run_gradio.py:81-86](), [demo/pipeline.py:11-60]()

---

## Data Flow Through the Demo

This diagram traces how user inputs flow from the Gradio interface through to generated images:

```mermaid
graph TB
    subgraph "User Input"
        UI_IMG["Upload Images<br/>(PIL.Image)"]
        UI_PROMPT["Enter Prompt<br/>(str with 'img')"]
        UI_PARAMS["Set Parameters<br/>(sliders)"]
    end
    
    subgraph "ModelWrapper.inference()"
        VALIDATE["Validate:<br/>- At least 1 image<br/>- Token count matches"]
        SEED_GEN["Handle Seed:<br/>random if -1"]
        COLLECT_IMGS["Collect images<br/>into reference list"]
    end
    
    subgraph "StableDiffusionFastCompposerPipeline"
        PREPROCESS["Preprocess:<br/>- Tokenize prompt<br/>- Transform images"]
        ENCODE["Encode:<br/>- Text embeddings<br/>- Image embeddings"]
        FUSE["Fuse with<br/>postfuse_module"]
        DENOISE["Denoising Loop:<br/>delayed conditioning"]
        DECODE["VAE Decode:<br/>latents to pixels"]
    end
    
    subgraph "Output"
        IMAGES["Generated Images<br/>(List[PIL.Image])"]
        STATUS["Status Message<br/>(str)"]
    end
    
    UI_IMG --> VALIDATE
    UI_PROMPT --> VALIDATE
    UI_PARAMS --> SEED_GEN
    
    VALIDATE -->|Valid| COLLECT_IMGS
    VALIDATE -->|Invalid| STATUS
    
    SEED_GEN --> COLLECT_IMGS
    COLLECT_IMGS --> PREPROCESS
    
    PREPROCESS --> ENCODE
    ENCODE --> FUSE
    FUSE --> DENOISE
    DENOISE --> DECODE
    
    DECODE --> IMAGES
    IMAGES --> STATUS
```

**Pipeline Call**: [demo/run_gradio.py:56-70]()

The wrapper calls the pipeline with these key parameters:
- `prompt`: Text with `img` tokens
- `negative_prompt`: Features to avoid
- `height`, `width`: Fixed at 512x512
- `num_inference_steps`: Denoising steps
- `guidance_scale`: CFG strength
- `num_images_per_prompt`: Batch size
- `generator`: Torch RNG with seed
- `alpha_`: Identity preservation parameter
- `reference_subject_images`: List of PIL images

**Sources**: [demo/run_gradio.py:56-70](), [demo/pipeline.py:35-50]()

---

## Error Handling and Validation

The demo implements several validation checks:

### Validation Rules

| Validation | Location | Error Message |
|------------|----------|---------------|
| At least one image uploaded | [demo/run_gradio.py:38-39]() | `"You need to upload at least one image."` |
| Token count matches image count | [demo/run_gradio.py:45-49]() | `"Number of subjects in the text description doesn't match..."` |

### Error Display

Errors are returned as a tuple `([], error_message)` where:
- First element: Empty list (no images generated)
- Second element: Descriptive error string displayed in Job Status field

**Example Error Flow**:
```python
if num_subject_in_text != len(image):
    return (
        [],
        f"Number of subjects in the text description doesn't match the number of reference images, #text subjects: {num_subject_in_text} #reference image: {len(image)}",
    )
```

**Sources**: [demo/run_gradio.py:38-49]()

---

## Configuration and Customization

### Command-Line Arguments

The demo uses `parse_args()` from [fastcomposer/utils.py]() to parse configuration. Key arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--finetuned_model_path` | Required | Path to `pytorch_model.bin` checkpoint |
| `--pretrained_model_name_or_path` | `"stabilityai/stable-diffusion-2-1-base"` | Base model |
| `--mixed_precision` | `"no"` | `"fp16"`, `"bf16"`, or `"no"` |
| `--object_resolution` | 224 | Resolution for reference image encoding |
| `--revision` | `None` | Model revision for base model |

### Image Transform Pipeline

Reference images undergo transformation before encoding [demo/pipeline.py:35-50]():

```python
pipe.object_transforms = torch.nn.Sequential(
    OrderedDict([
        ("pad_to_square", PadToSquare(fill=0, padding_mode="constant")),
        ("resize", T.Resize(
            (args.object_resolution, args.object_resolution),
            interpolation=T.InterpolationMode.BILINEAR,
            antialias=True,
        )),
        ("convert_to_float", T.ConvertImageDtype(torch.float32)),
    ])
)
```

**Transform Steps**:
1. **PadToSquare**: Adds padding to make image square
2. **Resize**: Scales to `object_resolution` (default 224x224)
3. **ConvertImageDtype**: Converts to float32 for model input

### Server Configuration

Modify server settings in [demo/run_gradio.py:182-186]():
- Change port: `server_port=8080` → `server_port=YOUR_PORT`
- Restrict access: `server_name="0.0.0.0"` → `server_name="127.0.0.1"`
- Disable queue: `demo.queue(api_open=False)` → remove queue call

**Sources**: [demo/run_gradio.py:81-86](), [demo/pipeline.py:35-50](), [demo/run_gradio.py:182-186]()

---

## UI Component Mapping to Code

This table maps UI components to their code definitions:

| UI Element | Gradio Component | Code Location | Key Properties |
|------------|------------------|---------------|----------------|
| Image 1 Upload | `gr.Image` | [demo/run_gradio.py:94]() | `label="Image 1"`, `type="pil"` |
| Image 2 Upload | `gr.Image` | [demo/run_gradio.py:99]() | `label="Image 2"`, `type="pil"` |
| Prompt Input | `gr.Text` | [demo/run_gradio.py:106-111]() | Default: `"A man img and a man img..."` |
| Negative Prompt | `gr.Text` | [demo/run_gradio.py:112-116]() | Long default exclusion list |
| Alpha Slider | `gr.Slider` | [demo/run_gradio.py:117-124]() | Range: 0-1, step 0.05, default 0.75 |
| Num Images Slider | `gr.Slider` | [demo/run_gradio.py:125-131]() | Range: 1-8, default 4 |
| Run Button | `gr.Button` | [demo/run_gradio.py:132]() | Triggers `model.inference()` |
| Seed Slider | `gr.Slider` | [demo/run_gradio.py:134-141]() | Range: -1 to 1000000, default -1 |
| Guidance Scale | `gr.Slider` | [demo/run_gradio.py:142-148]() | Range: 1-10, default 5 |
| Steps Slider | `gr.Slider` | [demo/run_gradio.py:149-155]() | Range: 1-300, default 50 |
| Result Gallery | `gr.Gallery` | [demo/run_gradio.py:157-159]() | Grid: 2 columns |
| Job Status | `gr.Text` | [demo/run_gradio.py:160]() | Display-only |

**Sources**: [demo/run_gradio.py:88-176]()

---

## Performance Considerations

### Precision Mode Impact

| Mode | Memory Usage | Speed | Quality |
|------|--------------|-------|---------|
| `fp16` | ~4-6 GB VRAM | Fast | Good |
| `bf16` | ~4-6 GB VRAM | Fast | Better numerical stability |
| `no` (fp32) | ~8-12 GB VRAM | Slower | Best quality |

**Recommendation**: Use `fp16` for consumer GPUs (RTX 20xx/30xx series) and `bf16` for newer architectures (A100, RTX 40xx) that support it natively.

### Queue Management

The demo uses `demo.queue(api_open=False)` [demo/run_gradio.py:181]() to:
- Process requests sequentially (prevents OOM from parallel requests)
- Maintain order of submissions
- Disable external API access for security

**Sources**: [demo/run_gradio.py:81-86](), [demo/run_gradio.py:181]()

---

## Related Documentation

- **[Inference Pipeline](#5.1)**: Detailed explanation of delayed conditioning and generation process
- **[Generation Parameters](#5.3)**: Comprehensive guide to `alpha_`, `guidance_scale`, and other parameters
- **[Cog API Interface](#6.2)**: Alternative production-ready API interface
- **[Command Line Interface](#6.3)**: Batch inference without web interface

**Sources**: [demo/run_gradio.py:1-186](), [demo/pipeline.py:1-64](), [README.md:30-36]()

---

# Page: Cog API Interface

# Cog API Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



## Purpose and Scope

This document describes FastComposer's production-ready containerized API interface built using the Cog framework. The Cog API provides a standardized HTTP endpoint for generating images with FastComposer, enabling reproducible deployments with precise dependency management and GPU configuration. 

For interactive web-based usage, see [Gradio Web Demo](#6.1). For command-line batch inference, see [Running Inference](#5.2). For details on the underlying generation pipeline, see [Pipeline System](#3.2).

**Sources:** [predict.py:1-18](), [cog.yaml:1-18]()

---

## Cog Framework Overview

Cog is a containerization tool that packages machine learning models as standard Docker containers with well-defined APIs. FastComposer uses Cog to create a reproducible environment that:

- Specifies exact CUDA version (11.6) and Python version (3.10)
- Manages all Python dependencies with pinned versions
- Exposes a standardized `predict()` interface for inference
- Enables deployment to cloud platforms via Docker containers

The Cog interface is defined by two files:
- `cog.yaml`: Container build configuration
- `predict.py`: Python predictor implementation

**Sources:** [cog.yaml:1-18](), [predict.py:1-4]()

---

## System Architecture

The Cog API system consists of three main layers: container configuration, model initialization, and prediction execution.

```mermaid
graph TB
    subgraph "Container Layer"
        CY["cog.yaml<br/>Build Configuration"]
        DOCKER["Docker Container<br/>CUDA 11.6 + Python 3.10"]
    end
    
    subgraph "Predictor Layer"
        PRED["Predictor Class<br/>predict.py"]
        SETUP["setup() method<br/>Model initialization"]
        PREDICT["predict() method<br/>Inference execution"]
    end
    
    subgraph "Model Components"
        FCM["FastComposerModel<br/>from_pretrained()"]
        CKPT["pytorch_model.bin<br/>Pretrained weights"]
        PIPE["StableDiffusionFastCompposerPipeline<br/>Generation engine"]
        TOK["CLIPTokenizer<br/>Special token handling"]
    end
    
    subgraph "Inputs/Outputs"
        IN_IMG["Input: Path objects<br/>image1, image2"]
        IN_TXT["Input: str<br/>prompt with img tokens"]
        IN_PARAMS["Input: Hyperparameters<br/>alpha, guidance_scale, etc"]
        OUT["Output: List[Path]<br/>Generated images"]
    end
    
    CY --> DOCKER
    DOCKER --> PRED
    
    PRED --> SETUP
    PRED --> PREDICT
    
    SETUP --> FCM
    SETUP --> CKPT
    SETUP --> PIPE
    SETUP --> TOK
    
    IN_IMG --> PREDICT
    IN_TXT --> PREDICT
    IN_PARAMS --> PREDICT
    
    PREDICT --> PIPE
    PREDICT --> OUT
    
    FCM --> PIPE
```

**Diagram: Cog API System Architecture**

The container layer defines the execution environment. The predictor layer implements the `BasePredictor` interface with `setup()` for initialization and `predict()` for inference. Model components are loaded once during setup and reused across predictions for efficiency.

**Sources:** [predict.py:22-76](), [cog.yaml:4-17]()

---

## Predictor Class Structure

The `Predictor` class inherits from `cog.BasePredictor` and implements two required methods:

### Class Definition

[predict.py:22]() defines the `Predictor` class:

```python
class Predictor(BasePredictor):
```

This class serves as the entry point for the Cog API, handling model initialization and inference requests.

### Setup Method

The `setup()` method [predict.py:23-76]() loads the model into memory once when the container starts. This initialization phase:

1. **Loads default arguments** via `load_default_args()` [predict.py:163-284]()
2. **Initializes accelerator** with fp16 mixed precision [predict.py:27-34]()
3. **Loads FastComposerModel** from pretrained weights [predict.py:36-38]()
4. **Loads trained checkpoint** from `model/fastcomposer/pytorch_model.bin` [predict.py:37-38]()
5. **Creates tokenizer** with special `img` token [predict.py:41-47]()
6. **Builds pipeline** with `StableDiffusionFastCompposerPipeline` [predict.py:49-74]()
7. **Configures transforms** for image preprocessing [predict.py:53-68]()

The method stores the pipeline in `self.pipe` for reuse across predictions, significantly improving efficiency for multiple API calls.

### Predict Method

The `predict()` method [predict.py:78-160]() handles individual inference requests with strongly-typed inputs and outputs.

**Sources:** [predict.py:22-160]()

---

## Input Parameters

The `predict()` method accepts the following parameters, all defined using Cog's `Input` type for automatic API schema generation:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `image1` | Path | Required | - | First reference subject image |
| `image2` | Path | None | - | Second reference subject image (optional) |
| `prompt` | str | "A man img and a man img singing in the park together." | - | Text prompt with `img` token placeholders |
| `alpha` | float | 0.7 | [0, 1] | Identity preservation weight. Higher = better identity, lower = better prompt adherence |
| `num_steps` | int | 50 | [1, 300] | Number of diffusion denoising steps |
| `num_images_per_prompt` | int | 1 | [1, 4] | Number of output images to generate |
| `guidance_scale` | float | 5.0 | [1.5, 50] | Classifier-free guidance scale |
| `width` | int | 512 | - | Output image width in pixels |
| `height` | int | 512 | - | Output image height in pixels |
| `seed` | int | None (random) | - | Random seed for reproducibility |

### Key Parameter Details

**Alpha Parameter** [predict.py:87-92](): Controls the balance between identity preservation and prompt consistency. The description explicitly guides users: "Increase alpha to improve identity preservation, decrease it for prompt consistency."

**Image Inputs** [predict.py:80-82](): Supports 1-2 reference images. The API validates that the number of `img` tokens in the prompt matches the number of uploaded images [predict.py:128-135]().

**Seed Handling** [predict.py:137-140](): If no seed is provided, generates a random one using `os.urandom()` for non-deterministic generation.

**Sources:** [predict.py:78-119]()

---

## Model Loading Workflow

The following diagram illustrates the detailed model loading process during the `setup()` phase:

```mermaid
graph TB
    START["setup() invoked"]
    
    ARGS["load_default_args()<br/>Create argparse.Namespace"]
    ACCEL["Accelerator(mixed_precision='fp16')<br/>Device management"]
    DTYPE["Determine weight_dtype<br/>fp16 or bf16"]
    
    LOAD_MODEL["FastComposerModel.from_pretrained(args)<br/>Initialize architecture"]
    LOAD_CKPT["torch.load('model/fastcomposer/pytorch_model.bin')<br/>Load trained weights"]
    STATE["model.load_state_dict()<br/>Apply weights"]
    TO_DEVICE["model.to(dtype, device)<br/>Move to GPU"]
    
    CREATE_TOK["CLIPTokenizer.from_pretrained()<br/>runwayml/stable-diffusion-v1-5"]
    ADD_TOKEN["tokenizer.add_tokens(['img'])<br/>Register special token"]
    GET_ID["image_token_id = tokenizer.convert_tokens_to_ids('img')<br/>Token ID for validation"]
    
    CREATE_PIPE["StableDiffusionFastCompposerPipeline.from_pretrained()<br/>Base Stable Diffusion pipeline"]
    
    TRANS["pipe.object_transforms = Sequential<br/>PadToSquare + Resize + ConvertImageDtype"]
    
    ASSIGN_UNET["pipe.unet = model.unet"]
    ASSIGN_TE["pipe.text_encoder = model.text_encoder"]
    ASSIGN_PF["pipe.postfuse_module = model.postfuse_module"]
    ASSIGN_IE["pipe.image_encoder = model.image_encoder"]
    ASSIGN_TOK["pipe.special_tokenizer = tokenizer"]
    ASSIGN_ID["pipe.image_token_id = image_token_id"]
    
    CLEANUP["del model<br/>Free memory"]
    
    STORE["self.pipe = pipeline<br/>Store for predictions"]
    
    START --> ARGS
    ARGS --> ACCEL
    ACCEL --> DTYPE
    DTYPE --> LOAD_MODEL
    LOAD_MODEL --> LOAD_CKPT
    LOAD_CKPT --> STATE
    STATE --> TO_DEVICE
    
    TO_DEVICE --> CREATE_TOK
    CREATE_TOK --> ADD_TOKEN
    ADD_TOKEN --> GET_ID
    
    GET_ID --> CREATE_PIPE
    CREATE_PIPE --> TRANS
    
    TRANS --> ASSIGN_UNET
    ASSIGN_UNET --> ASSIGN_TE
    ASSIGN_TE --> ASSIGN_PF
    ASSIGN_PF --> ASSIGN_IE
    ASSIGN_IE --> ASSIGN_TOK
    ASSIGN_TOK --> ASSIGN_ID
    
    ASSIGN_ID --> CLEANUP
    CLEANUP --> STORE
```

**Diagram: Model Loading Sequence in setup() Method**

The setup process loads components from two sources: the base Stable Diffusion model from HuggingFace, and the FastComposer-specific weights from a local checkpoint file. The pipeline is then configured by replacing its components with the FastComposer-trained modules.

**Sources:** [predict.py:23-76]()

---

## Prediction Execution Flow

The `predict()` method executes the following workflow for each inference request:

```mermaid
graph TB
    START["predict() called with inputs"]
    
    LOAD_IMGS["Load images from Path objects<br/>Image.open() for each"]
    VALIDATE_COUNT["assert len(image) > 0<br/>Require at least one image"]
    
    ENCODE_PROMPT["special_tokenizer.encode(prompt)<br/>Tokenize to find img tokens"]
    COUNT_TOKENS["count image_token_id occurrences<br/>num_subject_in_text"]
    VALIDATE_MATCH["assert num_subject_in_text == len(image)<br/>Validate token-image correspondence"]
    
    SEED_CHECK{"seed is None?"}
    GEN_SEED["seed = int.from_bytes(os.urandom(2), 'big')<br/>Generate random seed"]
    USE_SEED["Use provided seed"]
    CREATE_GEN["torch.Generator('cuda').manual_seed(seed)"]
    
    CALL_PIPE["pipe(<br/>  prompt=prompt,<br/>  height=height,<br/>  width=width,<br/>  num_inference_steps=num_steps,<br/>  guidance_scale=guidance_scale,<br/>  num_images_per_prompt=num_images_per_prompt,<br/>  generator=generator,<br/>  alpha_=alpha,<br/>  reference_subject_images=image<br/>)"]
    
    GET_IMAGES["images = result.images<br/>List of PIL Images"]
    
    SAVE_LOOP["For each generated image:"]
    SAVE_FILE["img.save('/tmp/out_{i}.png')"]
    CREATE_PATH["output.append(Path(out))"]
    
    RETURN["return output<br/>List[Path]"]
    
    START --> LOAD_IMGS
    LOAD_IMGS --> VALIDATE_COUNT
    VALIDATE_COUNT --> ENCODE_PROMPT
    ENCODE_PROMPT --> COUNT_TOKENS
    COUNT_TOKENS --> VALIDATE_MATCH
    
    VALIDATE_MATCH --> SEED_CHECK
    SEED_CHECK -->|Yes| GEN_SEED
    SEED_CHECK -->|No| USE_SEED
    GEN_SEED --> CREATE_GEN
    USE_SEED --> CREATE_GEN
    
    CREATE_GEN --> CALL_PIPE
    CALL_PIPE --> GET_IMAGES
    GET_IMAGES --> SAVE_LOOP
    SAVE_LOOP --> SAVE_FILE
    SAVE_FILE --> CREATE_PATH
    CREATE_PATH --> RETURN
```

**Diagram: Prediction Execution Workflow**

Key validation steps ensure correctness:
1. At least one reference image must be provided [predict.py:126]()
2. The number of `img` tokens in the prompt must exactly match the number of reference images [predict.py:132-135]()

Generated images are saved to temporary files and returned as `Path` objects [predict.py:154-160]().

**Sources:** [predict.py:120-160]()

---

## Container Configuration

The `cog.yaml` file defines the containerized environment:

### Build Configuration

```yaml
build:
  gpu: true
  cuda: "11.6"
  python_version: "3.10"
  python_packages:
   - "diffusers==0.16.1"
   - "torch==1.13.0"
   - "torchvision==0.14.0"
   - "scipy==1.9.3"
   - "transformers==4.29.2"
   - "accelerate==0.19.0"
   - "clip==0.2.0"
```

**GPU Requirement** [cog.yaml:5](): Specifies that this model requires GPU acceleration. The container will fail to build without GPU support.

**CUDA Version** [cog.yaml:6](): Pins CUDA 11.6 for compatibility with PyTorch 1.13.0.

**Python Dependencies** [cog.yaml:8-15](): All packages use exact version pinning to ensure reproducibility. Key dependencies:
- `diffusers==0.16.1`: Provides base Stable Diffusion pipeline
- `torch==1.13.0`: Deep learning framework
- `transformers==4.29.2`: CLIP tokenizer and encoders
- `accelerate==0.19.0`: Distributed training utilities (used for device management in inference)

### Predictor Configuration

```yaml
predict: "predict.py:Predictor"
```

[cog.yaml:17]() specifies the entry point as the `Predictor` class in `predict.py`.

**Sources:** [cog.yaml:1-18]()

---

## Default Arguments Configuration

The `load_default_args()` function [predict.py:163-284]() creates a comprehensive `argparse.Namespace` with 122 parameters. This function provides default values for all model configuration options used during training, ensuring the inference setup matches the training configuration.

### Critical Default Values

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `pretrained_model_name_or_path` | `"runwayml/stable-diffusion-v1-5"` | Base Stable Diffusion model |
| `image_encoder_name_or_path` | `"openai/clip-vit-large-patch14"` | CLIP image encoder |
| `object_resolution` | 256 | Resolution for reference image encoding |
| `test_resolution` | 512 | Resolution for generated images |
| `mixed_precision` | None | Defaults to fp16 in setup |
| `inference_steps` | 50 | Default denoising steps |
| `guidance_scale` | 5 | Default CFG scale |

The function returns a complete namespace that can be passed to `FastComposerModel.from_pretrained()` without requiring a full argument parser.

**Sources:** [predict.py:163-284]()

---

## Image Preprocessing Pipeline

The Cog API configures a specialized transform pipeline for reference images:

```mermaid
graph LR
    INPUT["Input Image<br/>Arbitrary size"]
    
    PAD["PadToSquare<br/>fill=0, padding_mode='constant'<br/>Make square"]
    
    RESIZE["Resize<br/>256x256<br/>BILINEAR interpolation"]
    
    CONVERT["ConvertImageDtype<br/>torch.float32"]
    
    OUTPUT["Preprocessed Tensor<br/>256x256 float32"]
    
    INPUT --> PAD
    PAD --> RESIZE
    RESIZE --> CONVERT
    CONVERT --> OUTPUT
```

**Diagram: Reference Image Transform Pipeline**

This pipeline is created in [predict.py:53-68]() as a `torch.nn.Sequential` module with an `OrderedDict`:

1. **PadToSquare**: Pads non-square images with zeros to create square aspect ratio
2. **Resize**: Resizes to 256x256 resolution (matching `args.object_resolution`)
3. **ConvertImageDtype**: Converts to float32 tensor format

The pipeline is assigned to `self.pipe.object_transforms` and automatically applied to reference images during generation.

**Sources:** [predict.py:53-68]()

---

## Deployment Process

### Building the Container

To build the Cog container:

```bash
cog build
```

This command reads `cog.yaml` and creates a Docker image with all dependencies installed.

### Running Predictions

To run a single prediction locally:

```bash
cog predict \
  -i image1=@path/to/subject1.jpg \
  -i image2=@path/to/subject2.jpg \
  -i prompt="A woman img and a man img at the beach" \
  -i alpha=0.7 \
  -i num_steps=50
```

### Deploying to Cloud

Cog containers can be deployed to cloud platforms that support Docker containers with GPU support. The standardized API makes it compatible with platforms like Replicate, AWS, and GCP.

**Sources:** [cog.yaml:1-18](), [predict.py:1-4]()

---

## Error Handling and Validation

The Cog API implements several validation checks:

### Image Count Validation

[predict.py:126]() ensures at least one reference image is provided:
```python
assert len(image) > 0, "You need to upload at least one image."
```

### Token-Image Correspondence

[predict.py:128-135]() validates that the number of `img` tokens matches the number of reference images:
```python
num_subject_in_text = (
    np.array(self.pipe.special_tokenizer.encode(prompt))
    == self.pipe.image_token_id
).sum()
assert num_subject_in_text == len(image), (
    f"Number of subjects in the text description doesn't match..."
)
```

This prevents mismatches that would cause undefined behavior during generation.

### Seed Logging

[predict.py:139]() logs the seed used for each generation, enabling reproducibility:
```python
print(f"Using seed: {seed}")
```

**Sources:** [predict.py:126-140]()

---

## Memory Management

The Cog API implements memory optimization strategies:

### Model Deletion

After transferring components to the pipeline, the original model is deleted [predict.py:76]():
```python
del model
```

This frees GPU memory that would otherwise be occupied by duplicate references to the same weights.

### Output Management

Generated images are saved to `/tmp/` [predict.py:156]() rather than kept in memory, allowing the container to handle multiple requests without memory accumulation.

### Batch Size Limitation

The `num_images_per_prompt` parameter is capped at 4 [predict.py:96-101]() with guidance to "Lower this setting if OOM." This prevents out-of-memory errors on typical GPU configurations.

**Sources:** [predict.py:76](), [predict.py:96-101](), [predict.py:156]()

---

## Comparison with Other Interfaces

| Feature | Cog API | Gradio Demo | CLI Inference |
|---------|---------|-------------|---------------|
| **Deployment** | Containerized Docker | Local server | Command-line script |
| **Interface** | HTTP API | Web UI | Shell script |
| **Reproducibility** | High (pinned deps) | Medium | Medium |
| **Ease of Use** | API clients | Browser | Terminal |
| **Production Ready** | Yes | No | No |
| **Multiple Images** | Yes (1-2) | Yes (unlimited) | Yes (configurable) |
| **Parameter Control** | Type-safe inputs | Interactive sliders | Command-line args |
| **Model Loading** | Once at startup | Once at startup | Per invocation |

The Cog API is optimized for production deployments requiring reliability and reproducibility. For experimentation, the Gradio demo [see page 6.1] offers easier iteration. For batch processing, the CLI interface [see page 5.2] provides more flexibility.

**Sources:** [predict.py:22-160](), [cog.yaml:1-18]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/single_object/run.py](evaluation/single_object/run.py)
- [scripts/run_inference.sh](scripts/run_inference.sh)

</details>



## Purpose and Scope

This document covers the command-line interface (CLI) tools for running FastComposer inference and evaluation tasks via shell scripts. These tools are designed for batch processing, automated evaluation, and integration into pipelines where programmatic control is preferred over interactive interfaces.

For interactive web-based usage, see [Gradio Web Demo](#6.1). For production API deployment, see [Cog API Interface](#6.2). For detailed parameter documentation, see [Generation Parameters](#5.3) and [Configuration System](#7).

**Sources:** N/A (introductory section)

---

## CLI Tool Overview

FastComposer provides two primary command-line interfaces:

| Tool | Purpose | Entry Point | Use Case |
|------|---------|-------------|----------|
| **Inference Shell Script** | Generate images for custom prompts | `scripts/run_inference.sh` | Quick demos, manual testing, custom subject combinations |
| **Evaluation Script** | Generate images for predefined test sets | `evaluation/single_object/run.py` | Automated evaluation, benchmarking, systematic testing |

Both tools invoke the same underlying pipeline (`StableDiffusionFastCompposerPipeline`) but differ in how inputs are specified and outputs are organized.

**Sources:** [scripts/run_inference.sh:1-27](), [evaluation/single_object/run.py:1-68]()

---

## CLI Architecture

```mermaid
graph TB
    subgraph "Shell Script Layer"
        RIS["scripts/run_inference.sh<br/>Environment + Arguments"]
    end
    
    subgraph "Python Script Layer"
        INF_PY["fastcomposer/inference.py<br/>Inference execution"]
        EVAL_PY["evaluation/single_object/run.py<br/>Evaluation execution"]
    end
    
    subgraph "Core Components"
        PARSE["parse_args()<br/>utils.py"]
        CONVERT["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        ACCEL["Accelerator<br/>accelerate library"]
    end
    
    subgraph "Data Sources"
        MANUAL["Manual Input<br/>--test_caption<br/>--test_reference_folder"]
        AUTO["Automated Input<br/>get_combinations()<br/>single_object/data.py"]
    end
    
    subgraph "Execution"
        PIPE["StableDiffusionFastCompposerPipeline<br/>__call__() method"]
    end
    
    subgraph "Outputs"
        OUT_INF["outputs/${DEMO_NAME}/<br/>Generated images"]
        OUT_EVAL["output_dir/<br/>subject_*_prompt_*_instance_*.jpg"]
    end
    
    RIS --> INF_PY
    RIS --> EVAL_PY
    
    INF_PY --> PARSE
    EVAL_PY --> PARSE
    
    PARSE --> CONVERT
    PARSE --> ACCEL
    
    MANUAL --> INF_PY
    AUTO --> EVAL_PY
    
    CONVERT --> PIPE
    ACCEL --> PIPE
    
    PIPE --> OUT_INF
    PIPE --> OUT_EVAL
    
    style RIS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PIPE fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram: Command-Line Interface Architecture**

The shell script layer provides convenient environment setup and parameter bundling. Both Python scripts use the same configuration parsing (`parse_args`) and model conversion (`convert_model_to_pipeline`) mechanisms. The key difference is input sourcing: inference scripts use manually specified prompts and images, while evaluation scripts use predefined test combinations.

**Sources:** [scripts/run_inference.sh:1-27](), [evaluation/single_object/run.py:1-68]()

---

## Inference Shell Script

### Basic Usage

The inference shell script provides a convenient wrapper for generating images with custom prompts and reference subjects.

**File:** [scripts/run_inference.sh:1-27]()

### Script Structure

```mermaid
graph LR
    subgraph "Environment Variables"
        ENV_CAP["CAPTION<br/>'a man &lt;|image|&gt; and...'"]
        ENV_NAME["DEMO_NAME<br/>'newton_einstein'"]
        ENV_GPU["CUDA_VISIBLE_DEVICES<br/>'0'"]
    end
    
    subgraph "Accelerate Launch"
        ACC_CMD["accelerate launch<br/>--mixed_precision=fp16"]
    end
    
    subgraph "Script Arguments"
        ARG_MODEL["--pretrained_model_name_or_path<br/>--finetuned_model_path"]
        ARG_DATA["--test_reference_folder<br/>--test_caption"]
        ARG_OUTPUT["--output_dir<br/>outputs/${DEMO_NAME}"]
        ARG_PARAMS["--guidance_scale<br/>--inference_steps<br/>--start_merge_step"]
    end
    
    subgraph "Target"
        TARGET["fastcomposer/inference.py"]
    end
    
    ENV_CAP --> ACC_CMD
    ENV_NAME --> ACC_CMD
    ENV_GPU --> ACC_CMD
    
    ACC_CMD --> TARGET
    ARG_MODEL --> TARGET
    ARG_DATA --> TARGET
    ARG_OUTPUT --> TARGET
    ARG_PARAMS --> TARGET
```

**Diagram: Inference Shell Script Structure**

**Sources:** [scripts/run_inference.sh:1-27]()

### Key Parameters

The shell script demonstrates essential parameters for inference:

| Parameter | Example Value | Description |
|-----------|---------------|-------------|
| `CAPTION` | `"a man <\|image\|> and a man <\|image\|> are reading book together"` | Prompt with `<\|image\|>` placeholders for subjects |
| `DEMO_NAME` | `"newton_einstein"` | Name for output directory organization |
| `--test_reference_folder` | `data/${DEMO_NAME}` | Directory containing reference subject images |
| `--output_dir` | `outputs/${DEMO_NAME}` | Where generated images are saved |
| `--num_images_per_prompt` | `1` | Number of images to generate per prompt |
| `--guidance_scale` | `5` | Classifier-free guidance strength |
| `--inference_steps` | `50` | Number of denoising steps |
| `--start_merge_step` | `10` | When to merge text+image conditioning (delayed conditioning) |

**Sources:** [scripts/run_inference.sh:1-27]()

### Customizing for Your Use Case

To adapt the script for your own subjects:

1. **Set Environment Variables** [scripts/run_inference.sh:1-2]()
   ```bash
   CAPTION="a <|image|> dog and a <|image|> cat playing"
   DEMO_NAME="my_pets"
   ```

2. **Prepare Reference Images**
   - Place subject images in `data/${DEMO_NAME}/`
   - Images will be automatically detected and used in order

3. **Adjust Generation Parameters** [scripts/run_inference.sh:18-26]()
   - Modify `--generate_height` and `--generate_width` for different resolutions
   - Adjust `--start_merge_step` to balance layout vs. identity (see [Generation Parameters](#5.3))
   - Change `--guidance_scale` for stronger/weaker prompt adherence

4. **GPU Selection** [scripts/run_inference.sh:4]()
   ```bash
   CUDA_VISIBLE_DEVICES=0  # Use GPU 0
   CUDA_VISIBLE_DEVICES=1,2  # Use GPUs 1 and 2
   ```

**Sources:** [scripts/run_inference.sh:1-27]()

---

## Evaluation Script

### Purpose

The evaluation script automates image generation for predefined prompt-subject combinations, enabling systematic quality assessment and benchmarking.

**File:** [evaluation/single_object/run.py:1-68]()

### Execution Flow

```mermaid
graph TB
    START["main() entry point"]
    ARGS["parse_args()<br/>Load configuration"]
    ACCEL["Initialize Accelerator<br/>GPU + mixed precision"]
    SEED["set_seed(args.seed)<br/>Reproducibility"]
    CONVERT["convert_model_to_pipeline()<br/>Load model"]
    SAFETY["Disable safety_checker"]
    MKDIR["Create output_dir"]
    
    COMBOS["get_combinations()<br/>Load prompt-subject pairs"]
    
    LOOP_START["For each case_id, pair"]
    LOAD_IMG["Load reference_image<br/>glob first .jpg"]
    
    LOOP_PROMPT["For each prompt_id, prompt"]
    GENERATE["model() call<br/>Generate images"]
    
    LOOP_INST["For each instance_id"]
    SAVE["Save image<br/>subject_*_prompt_*_instance_*.jpg"]
    
    START --> ARGS
    ARGS --> ACCEL
    ACCEL --> SEED
    SEED --> CONVERT
    CONVERT --> SAFETY
    SAFETY --> MKDIR
    MKDIR --> COMBOS
    
    COMBOS --> LOOP_START
    LOOP_START --> LOAD_IMG
    LOAD_IMG --> LOOP_PROMPT
    LOOP_PROMPT --> GENERATE
    GENERATE --> LOOP_INST
    LOOP_INST --> SAVE
    
    SAVE --> LOOP_PROMPT
    LOOP_PROMPT --> LOOP_START
```

**Diagram: Evaluation Script Execution Flow**

**Sources:** [evaluation/single_object/run.py:13-68]()

### Key Components

#### Argument Parsing [evaluation/single_object/run.py:14]()

Uses the shared `parse_args()` function from [fastcomposer/utils.py]() to read command-line arguments. All parameters from [Configuration System](#7) are available.

#### Test Case Loading [evaluation/single_object/run.py:30-32]()

```python
prompt_subject_pairs = get_combinations(
    unique_token, is_fastcomposer=True, split="eval"
)
```

The `get_combinations()` function returns predefined test cases from [evaluation/single_object/data.py](). Each case pairs multiple prompts with a specific subject.

#### Reference Image Loading [evaluation/single_object/run.py:37-43]()

```python
reference_image_path = sorted(
    glob.glob(
        os.path.join(args.dataset_name, subject, "*.jpg")
    )
)[0]
reference_image = PIL.Image.open(reference_image_path).convert("RGB")
```

Loads the first `.jpg` image from the subject's directory as the reference.

#### Image Generation [evaluation/single_object/run.py:46-55]()

```python
output_images = model(
    prompt=prompt,
    height=512,
    width=512,
    num_inference_steps=50,
    guidance_scale=5.0,
    num_images_per_prompt=args.num_images_per_prompt,
    alpha_=0.5,
    reference_subject_images=[reference_image],
).images
```

Invokes the pipeline with fixed parameters. The `alpha_` parameter controls the strength of image conditioning (see [Generation Parameters](#5.3)).

#### Output Naming [evaluation/single_object/run.py:59-64]()

Generated images are saved with structured filenames:
```
subject_{case_id:04d}_prompt_{prompt_id:04d}_instance_{instance_id:04d}.jpg
```

This naming scheme enables systematic analysis and metric computation.

**Sources:** [evaluation/single_object/run.py:1-68]()

### Running Evaluation

#### Basic Invocation

```bash
accelerate launch \
    --mixed_precision=fp16 \
    evaluation/single_object/run.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --finetuned_model_path model/fastcomposer \
    --dataset_name data/evaluation_subjects \
    --output_dir outputs/eval \
    --num_images_per_prompt 4 \
    --seed 42
```

#### Partial Evaluation with Start Index [evaluation/single_object/run.py:35]()

```bash
# Process cases 100-199
python evaluation/single_object/run.py \
    --start_idx 100 \
    ... other args ...
```

The `--start_idx` parameter allows distributing evaluation across multiple processes or resuming interrupted runs.

**Sources:** [evaluation/single_object/run.py:13-68]()

---

## Parameter Comparison

### Inference vs. Evaluation

The following table highlights key differences in parameter usage between the two CLI modes:

| Parameter | Inference Shell Script | Evaluation Script | Notes |
|-----------|------------------------|-------------------|-------|
| **Input Specification** | Manual via `--test_caption` and `--test_reference_folder` | Automated via `get_combinations()` | Evaluation uses predefined test sets |
| **Output Naming** | Directory-based (`outputs/${DEMO_NAME}/`) | Structured filenames (`subject_*_prompt_*`) | Evaluation enables metric computation |
| **Reproducibility** | `--seed` optional | `--seed` recommended | Evaluation benefits from deterministic generation |
| **Batch Size** | Single prompt per run | Multiple prompts per subject | Evaluation processes entire test sets |
| **Start Index** | N/A | `--start_idx` for partial runs | Enables distributed evaluation |

**Sources:** [scripts/run_inference.sh:1-27](), [evaluation/single_object/run.py:1-68]()

---

## Advanced Usage Patterns

### Distributed Evaluation

Run evaluation across multiple GPUs or machines:

```bash
# Machine 1: Process first 50 cases
CUDA_VISIBLE_DEVICES=0 python evaluation/single_object/run.py \
    --start_idx 0 \
    --output_dir outputs/eval_part1 \
    ... other args ...

# Machine 2: Process next 50 cases
CUDA_VISIBLE_DEVICES=1 python evaluation/single_object/run.py \
    --start_idx 50 \
    --output_dir outputs/eval_part2 \
    ... other args ...
```

Merge outputs by combining the numbered files from each directory.

**Sources:** [evaluation/single_object/run.py:35]()

### Custom Test Sets

To create custom evaluation sets:

1. Implement a new function in `evaluation/single_object/data.py` following the `get_combinations()` pattern
2. Modify [evaluation/single_object/run.py:30-32]() to call your function
3. Ensure your function returns the same data structure: list of (prompt_list, subject) tuples

**Sources:** [evaluation/single_object/run.py:30-32]()

### Mixed Precision Control

Both CLI tools support mixed precision via the `accelerate` library [evaluation/single_object/run.py:16]():

```bash
# Use FP16 (faster, less memory)
accelerate launch --mixed_precision=fp16 ...

# Use BF16 (better numerical stability)
accelerate launch --mixed_precision=bf16 ...

# Use FP32 (highest precision)
accelerate launch --mixed_precision=no ...
```

**Sources:** [scripts/run_inference.sh:4-5](), [evaluation/single_object/run.py:15-17]()

---

## Integration with Other Systems

### Pre-processing

Before running CLI tools, ensure:

1. **Model weights are available** - Downloaded from HuggingFace or trained locally (see [Training](#4))
2. **Reference images are prepared** - Placed in appropriate directories with consistent naming
3. **Environment is configured** - Conda environment activated with dependencies installed (see [Getting Started](#2))

**Sources:** [scripts/run_inference.sh:7-8](), [evaluation/single_object/run.py:23]()

### Post-processing

After generation:

1. **Inference outputs** [scripts/run_inference.sh:11]() are saved to `outputs/${DEMO_NAME}/`
2. **Evaluation outputs** [evaluation/single_object/run.py:59-64]() use structured naming for metric computation
3. Use the structured filenames with [evaluation/single_object/single_object_evaluation.py]() to compute quality metrics (see [Evaluation](#8))

**Sources:** [scripts/run_inference.sh:11](), [evaluation/single_object/run.py:59-64]()

---

## Troubleshooting

### Common Issues

**CUDA Out of Memory:**
- Reduce `--generate_height` and `--generate_width`
- Decrease `--num_images_per_prompt`
- Use `--mixed_precision=fp16` instead of FP32

**Reference Images Not Found:**
- Verify directory structure: [evaluation/single_object/run.py:37-41]() expects `{dataset_name}/{subject}/*.jpg`
- Check file extensions - script only looks for `.jpg` files
- Ensure at least one image exists per subject

**Model Loading Errors:**
- Verify `--pretrained_model_name_or_path` points to valid Stable Diffusion checkpoint
- Check `--finetuned_model_path` contains `pytorch_model.bin`
- Ensure image encoder path is correct: [scripts/run_inference.sh:14]()

**Sources:** [scripts/run_inference.sh:1-27](), [evaluation/single_object/run.py:37-43]()

---

## Summary

FastComposer's command-line interfaces provide flexible access to the generation system:

- **Inference Shell Script** offers quick, manual control for exploring prompts and subjects
- **Evaluation Script** enables systematic benchmarking with predefined test sets
- Both use the same underlying pipeline and configuration system
- Integration with `accelerate` enables distributed processing and mixed precision
- Structured output naming supports downstream metric computation

For parameter details, see [Configuration System](#7). For generation quality tuning, see [Generation Parameters](#5.3). For systematic quality assessment, see [Evaluation](#8).

**Sources:** [scripts/run_inference.sh:1-27](), [evaluation/single_object/run.py:1-68]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



## Purpose and Scope

The Configuration System in FastComposer provides centralized argument parsing and parameter management for all training, inference, and evaluation workflows. All configurable parameters are defined in a single location using Python's `argparse` module and accessed consistently across the codebase.

This page covers the overall architecture and usage patterns of the configuration system. For detailed documentation of specific parameter categories, see:
- [Model Configuration](#7.1) - model architecture, encoders, and LoRA settings
- [Data Configuration](#7.2) - dataset paths, preprocessing, and augmentation
- [Training & Inference Parameters](#7.3) - learning rates, batch sizes, and generation settings

## System Architecture

The configuration system is built around the `parse_args()` function in [fastcomposer/utils.py:12-680](), which defines all command-line arguments using Python's `argparse.ArgumentParser`. This centralized approach ensures consistent parameter handling across all entry points.

### Configuration Flow

```mermaid
graph TB
    subgraph "Configuration Definition"
        PA["parse_args()<br/>utils.py:12-680"]
        AP["ArgumentParser<br/>argparse module"]
        ENV["Environment Variables<br/>LOCAL_RANK"]
    end
    
    subgraph "Entry Points"
        TRAIN["train.py<br/>Training script"]
        INF["inference.py<br/>Inference script"]
        EVAL["single_object/run.py<br/>Evaluation script"]
        GRADIO["run_gradio.py<br/>Web interface"]
        COG["predict.py<br/>API interface"]
    end
    
    subgraph "Configuration Categories"
        MODEL["Model Config<br/>pretrained paths<br/>encoder types<br/>LoRA settings"]
        DATA["Data Config<br/>dataset paths<br/>resolutions<br/>augmentation"]
        TRAIN_PARAM["Training Params<br/>learning rates<br/>batch sizes<br/>optimization"]
        INF_PARAM["Inference Params<br/>guidance scale<br/>merge step<br/>num steps"]
    end
    
    subgraph "Component Usage"
        FCM["FastComposerModel<br/>model.py"]
        DS["FastComposerDataset<br/>data.py"]
        PIPE["Pipeline<br/>pipeline.py"]
        OPT["Optimizer<br/>AdamW/8-bit"]
    end
    
    PA --> AP
    ENV --> PA
    
    TRAIN --> PA
    INF --> PA
    EVAL --> PA
    GRADIO --> PA
    COG -.indirect.-> PA
    
    PA --> MODEL
    PA --> DATA
    PA --> TRAIN_PARAM
    PA --> INF_PARAM
    
    MODEL --> FCM
    DATA --> DS
    TRAIN_PARAM --> OPT
    INF_PARAM --> PIPE
    
    style PA fill:#f9f9f9,stroke:#333,stroke-width:3px
    style TRAIN fill:#fff4e1,stroke:#333,stroke-width:2px
    style INF fill:#e1ffe1,stroke:#333,stroke-width:2px
    style EVAL fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:1-681]()

### Entry Point Integration

Each major script imports and calls `parse_args()` to obtain configuration:

| Script | Purpose | Key Arguments Used |
|--------|---------|-------------------|
| `train.py` | Model training | `learning_rate`, `train_batch_size`, `output_dir`, `train_data_dir`, LoRA flags |
| `inference.py` | Batch inference | `finetuned_model_path`, `inference_steps`, `guidance_scale`, `start_merge_step` |
| `single_object/run.py` | Evaluation | `test_caption`, `test_reference_folder`, `evaluation_batch_size` |
| `run_gradio.py` | Web demo | Model paths, inference parameters |

**Sources:** [fastcomposer/utils.py:12-680]()

## Argument Parser Structure

The configuration system uses a standard Python `argparse.ArgumentParser` with over 150 arguments organized by functionality. Arguments are defined with:

- **Type specification**: `type=str`, `type=int`, `type=float`
- **Default values**: Sensible defaults for all parameters
- **Action flags**: `action="store_true"` for boolean switches
- **Choices**: `choices=["clip", "vae"]` for constrained options
- **Help text**: Documentation strings for each parameter

### Argument Definition Pattern

```mermaid
graph LR
    subgraph "Argument Components"
        NAME["--argument_name<br/>CLI flag"]
        TYPE["type=str/int/float<br/>Type specification"]
        DEFAULT["default=value<br/>Default value"]
        HELP["help='...'<br/>Documentation"]
        ACTION["action='store_true'<br/>Boolean flags"]
        CHOICES["choices=[...]<br/>Valid options"]
    end
    
    subgraph "Example: Image Encoder"
        IE_TYPE["--image_encoder_type<br/>Line 335-339"]
        IE_NAME["--image_encoder_name_or_path<br/>Line 342-345"]
        IE_TRAIN["--train_image_encoder<br/>Line 295-298"]
        IE_LORA["--image_encoder_use_lora<br/>Line 454-456"]
    end
    
    subgraph "Parsed Result"
        ARGS["args Namespace<br/>args.image_encoder_type<br/>args.train_image_encoder"]
    end
    
    NAME --> IE_TYPE
    TYPE --> IE_TYPE
    DEFAULT --> IE_TYPE
    CHOICES --> IE_TYPE
    
    ACTION --> IE_TRAIN
    
    IE_TYPE --> ARGS
    IE_NAME --> ARGS
    IE_TRAIN --> ARGS
    IE_LORA --> ARGS
    
    style ARGS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:335-480]()

## Configuration Categories

The arguments are organized into functional categories, each controlling different aspects of the system:

### Overview of Configuration Groups

```mermaid
graph TB
    subgraph "Model Architecture"
        PM["pretrained_model_name_or_path<br/>Line 15-19"]
        IE["image_encoder_type<br/>image_encoder_name_or_path<br/>Line 335-345"]
        TIL["text_image_linking<br/>Line 665-668"]
        TOKENS["num_image_tokens<br/>max_num_objects<br/>Line 348-357"]
    end
    
    subgraph "LoRA Configuration"
        TL["text_encoder_use_lora<br/>lora_text_encoder_r/alpha/dropout<br/>Line 425-451"]
        IL["image_encoder_use_lora<br/>lora_image_encoder_r/alpha/dropout<br/>Line 454-480"]
        UL["unet_use_lora<br/>unet_lora_alpha<br/>Line 483-491"]
    end
    
    subgraph "Training Control"
        TRAIN["train_text_encoder<br/>train_image_encoder<br/>Line 292-298"]
        FREEZE["freeze_unet<br/>freeze_postfuse_module<br/>Line 551-670"]
        LR["learning_rate<br/>unet_lr_scale<br/>Line 130-531"]
    end
    
    subgraph "Data Processing"
        DS["train_data_dir<br/>dataset_name<br/>Line 28-53"]
        RES["train_resolution<br/>object_resolution<br/>Line 360-375"]
        AUG["no_object_augmentation<br/>object_background_processor<br/>Line 396-519"]
        MULTI["use_multiple_datasets<br/>dataset_name1/2/3<br/>Line 556-640"]
    end
    
    subgraph "Training Hyperparameters"
        BS["train_batch_size<br/>gradient_accumulation_steps<br/>Line 106-123"]
        OPT["adam_beta1/beta2<br/>adam_weight_decay<br/>Line 191-210"]
        SCHED["lr_scheduler<br/>lr_warmup_steps<br/>Line 142-155"]
    end
    
    subgraph "Object Localization"
        LOC["object_localization<br/>localization_layers<br/>Line 525-530"]
        LOSS["object_localization_loss<br/>object_localization_weight<br/>Line 527-531"]
        MASK["mask_loss<br/>mask_loss_prob<br/>Line 540-548"]
    end
    
    subgraph "Inference Parameters"
        STEPS["inference_steps<br/>guidance_scale<br/>Line 312-313"]
        MERGE["start_merge_step<br/>Line 328-332"]
        GEN["generate_width<br/>generate_height<br/>Line 378-387"]
    end
    
    subgraph "Probabilistic Conditioning"
        UNCOND["uncondition_prob<br/>Line 413-416"]
        TONLY["text_only_prob<br/>Line 418-422"]
        APPEAR["object_appear_prob<br/>Line 390-393"]
    end
    
    MODEL_CAT["Model Configuration<br/>Page 7.1"]
    DATA_CAT["Data Configuration<br/>Page 7.2"]
    TRAIN_CAT["Training & Inference<br/>Page 7.3"]
    
    PM --> MODEL_CAT
    IE --> MODEL_CAT
    TL --> MODEL_CAT
    IL --> MODEL_CAT
    UL --> MODEL_CAT
    
    DS --> DATA_CAT
    RES --> DATA_CAT
    AUG --> DATA_CAT
    MULTI --> DATA_CAT
    
    BS --> TRAIN_CAT
    OPT --> TRAIN_CAT
    LR --> TRAIN_CAT
    STEPS --> TRAIN_CAT
    MERGE --> TRAIN_CAT
    
    style MODEL_CAT fill:#e1f5ff,stroke:#333,stroke-width:2px
    style DATA_CAT fill:#ffe1e1,stroke:#333,stroke-width:2px
    style TRAIN_CAT fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [fastcomposer/utils.py:12-680]()

## Default Values and Behavior

The `parse_args()` function provides two modes of operation controlled by the `default` parameter:

### Default Mode Selection

```python
def parse_args(default=False):
    parser = argparse.ArgumentParser(...)
    # ... argument definitions ...
    
    if default:
        return parser.parse_args([])  # Returns all defaults
    
    args = parser.parse_args()  # Parses command line
```

**Sources:** [fastcomposer/utils.py:12-680]()

### Key Default Values

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `pretrained_model_name_or_path` | `"runwayml/stable-diffusion-v1-5"` | Base Stable Diffusion model |
| `image_encoder_name_or_path` | `"openai/clip-vit-large-patch14"` | CLIP image encoder |
| `learning_rate` | `1e-4` | Initial learning rate |
| `train_batch_size` | `16` | Per-device batch size |
| `train_resolution` | `256` | Training image resolution |
| `object_resolution` | `256` | Object crop resolution |
| `test_resolution` | `512` | Inference resolution |
| `inference_steps` | `50` | Number of denoising steps |
| `guidance_scale` | `5` | Classifier-free guidance scale |
| `start_merge_step` | `0` | Delayed conditioning merge step |

**Sources:** [fastcomposer/utils.py:15-332]()

## Environment Variable Integration

The configuration system integrates with the distributed training environment by checking the `LOCAL_RANK` environment variable:

```python
args = parser.parse_args()
env_local_rank = int(os.environ.get("LOCAL_RANK", -1))
if env_local_rank != -1 and env_local_rank != args.local_rank:
    args.local_rank = env_local_rank
```

This ensures compatibility with frameworks like `accelerate` that set `LOCAL_RANK` for distributed training processes.

**Sources:** [fastcomposer/utils.py:676-678]()

## Usage Patterns

### Basic Training Configuration

```bash
python fastcomposer/train.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --train_data_dir data/ffhq_wild_files \
    --output_dir models/fastcomposer \
    --train_batch_size 2 \
    --learning_rate 2e-5 \
    --max_train_steps 30000
```

### Advanced Training with LoRA

```bash
python fastcomposer/train.py \
    --text_encoder_use_lora \
    --lora_text_encoder_r 16 \
    --lora_text_encoder_alpha 16 \
    --image_encoder_use_lora \
    --lora_image_encoder_r 16 \
    --object_localization \
    --object_localization_weight 0.01
```

### Inference Configuration

```bash
python fastcomposer/inference.py \
    --finetuned_model_path models/fastcomposer/pytorch_model.bin \
    --test_caption "a <|image|> and a <|image|> sitting on a couch" \
    --test_reference_folder examples/references \
    --inference_steps 50 \
    --guidance_scale 5 \
    --start_merge_step 10
```

**Sources:** [fastcomposer/utils.py:12-680]()

## Configuration to Component Mapping

The following diagram shows how configuration arguments flow to specific model components:

```mermaid
graph TB
    subgraph "Arguments"
        ARG_TE["train_text_encoder<br/>text_encoder_use_lora<br/>lora_text_encoder_r"]
        ARG_IE["train_image_encoder<br/>image_encoder_use_lora<br/>lora_image_encoder_r"]
        ARG_UN["freeze_unet<br/>unet_use_lora<br/>unet_lr_scale"]
        ARG_PF["freeze_postfuse_module"]
        ARG_LOC["object_localization<br/>localization_layers<br/>object_localization_weight"]
        ARG_DATA["train_data_dir<br/>train_resolution<br/>object_resolution"]
    end
    
    subgraph "Model Components"
        TE["FastComposerTextEncoder<br/>CLIP text encoder<br/>+ object fusion"]
        IE["FastComposerCLIPImageEncoder<br/>CLIP ViT-L/14"]
        PF["FastComposerPostfuseModule<br/>MLP fusion layers"]
        UN["UNet2DConditionModel<br/>Cross-attention denoising"]
        LOC_MOD["Localization Loss<br/>BalancedL1Loss"]
    end
    
    subgraph "Data Pipeline"
        DS["FastComposerDataset<br/>data.py"]
        TRANS["Image Transforms<br/>PadToSquare, Resize"]
        OBJ["Object Processor<br/>Background handling"]
    end
    
    ARG_TE --> TE
    ARG_IE --> IE
    ARG_UN --> UN
    ARG_PF --> PF
    ARG_LOC --> LOC_MOD
    ARG_DATA --> DS
    
    TE --> FCM["FastComposerModel"]
    IE --> FCM
    PF --> FCM
    UN --> FCM
    LOC_MOD --> FCM
    
    DS --> TRANS
    DS --> OBJ
    
    style FCM fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Sources:** [fastcomposer/utils.py:292-670]()

## Argument Validation and Constraints

Several arguments have built-in validation through `choices` constraints:

| Argument | Valid Choices | Purpose |
|----------|---------------|---------|
| `image_encoder_type` | `["clip", "vae"]` | Type of image encoder |
| `mixed_precision` | `["no", "fp16", "bf16"]` | Precision mode |
| `lr_scheduler` | `["linear", "cosine", "constant", ...]` | Learning rate schedule |
| `dataset_type` | `["original", "retrieval"]` | Dataset format |
| `text_image_linking` | `["postfuse"]` | Fusion method |
| `object_background_processor` | `["random"]` | Background handling |
| `object_localization_loss` | `["balanced_l1"]` | Loss function type |

**Sources:** [fastcomposer/utils.py:335-668]()

## Configuration Persistence

While the configuration system primarily handles command-line arguments, trained models save relevant configuration in their checkpoints. The key parameters that affect model architecture (encoder types, LoRA settings, token counts) must match between training and inference.

**Sources:** [fastcomposer/utils.py:12-680]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



This page documents the configuration parameters that control the FastComposer model architecture, component selection, and training strategies. These settings determine which model components are used, how they are initialized, which layers are trainable, and whether parameter-efficient fine-tuning (LoRA) is applied.

For data-related configuration (datasets, augmentation, object handling), see [Data Configuration](#7.2). For training hyperparameters (learning rates, batch sizes, optimization settings), see [Training & Inference Parameters](#7.3). For an architectural overview of the model components, see [FastComposerModel](#3.1).

---

## Configuration Overview

FastComposer's model configuration is organized into five major categories:

| Category | Purpose | Key Components |
|----------|---------|----------------|
| **Pretrained Models** | Specify base model initialization paths | Stable Diffusion base, image encoder, existing checkpoints |
| **Image Encoder** | Configure the visual feature extractor | CLIP vs VAE, trainable layers, token count |
| **Trainable Components** | Control which modules are updated during training | Text encoder, image encoder, UNet, postfuse module |
| **LoRA Configuration** | Enable parameter-efficient fine-tuning | Per-component LoRA settings (rank, alpha, dropout) |
| **Architectural Options** | Model-level settings and optimizations | Text-image linking, EMA, memory optimizations |

All configuration parameters are defined in [fastcomposer/utils.py:12-680]() within the `parse_args()` function and can be provided via command-line arguments.

**Sources:** [fastcomposer/utils.py:12-680]()

---

## Pretrained Model Paths

FastComposer initializes from pretrained components and can load previously trained checkpoints for fine-tuning or inference.

### Base Model Configuration

```mermaid
graph LR
    subgraph "Model Initialization"
        PTM["--pretrained_model_name_or_path<br/>Default: runwayml/stable-diffusion-v1-5"]
        REV["--revision<br/>Model version/branch"]
        CACHE["--cache_dir<br/>Download location"]
    end
    
    subgraph "Image Encoder"
        IE_PATH["--image_encoder_name_or_path<br/>Default: openai/clip-vit-large-patch14"]
        IE_TYPE["--image_encoder_type<br/>clip or vae"]
    end
    
    subgraph "Checkpoint Loading"
        LOAD["--load_model<br/>Load FastComposer checkpoint"]
        FINETUNED["--finetuned_model_path<br/>For inference"]
        MERGED["--load_merged_lora_model<br/>Load merged LoRA weights"]
    end
    
    PTM --> INIT["Model Initialization"]
    REV --> INIT
    IE_PATH --> INIT
    IE_TYPE --> INIT
    
    LOAD --> RESUME["Resume Training"]
    FINETUNED --> INFERENCE["Inference Pipeline"]
    MERGED --> INFERENCE
    
    CACHE -.storage.-> PTM
    CACHE -.storage.-> IE_PATH
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pretrained_model_name_or_path` | str | `"runwayml/stable-diffusion-v1-5"` | HuggingFace identifier or local path for base Stable Diffusion model |
| `--revision` | str | `None` | Specific revision/branch of the pretrained model |
| `--cache_dir` | str | `None` | Directory for caching downloaded models |
| `--image_encoder_name_or_path` | str | `"openai/clip-vit-large-patch14"` | HuggingFace identifier or local path for image encoder |
| `--load_model` | str | `None` | Path to existing FastComposer checkpoint for continued training |
| `--finetuned_model_path` | str | `None` | Path to trained model for inference (contains `pytorch_model.bin`) |
| `--load_merged_lora_model` | flag | `False` | Whether to load model with LoRA weights already merged |

**Usage Examples:**

```bash
# Use default pretrained models
python train.py --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5

# Load custom image encoder
python train.py --image_encoder_name_or_path openai/clip-vit-large-patch14

# Resume from checkpoint
python train.py --load_model models/fastcomposer/checkpoint-1000/pytorch_model.bin

# Inference with finetuned model
python inference.py --finetuned_model_path models/fastcomposer/
```

**Sources:** [fastcomposer/utils.py:15-27](), [fastcomposer/utils.py:342-345](), [fastcomposer/utils.py:407-410](), [fastcomposer/utils.py:316](), [fastcomposer/utils.py:511-513]()

---

## Image Encoder Configuration

The image encoder extracts visual features from reference subject images. FastComposer supports CLIP and VAE-based encoders with configurable architecture.

### Image Encoder Architecture

```mermaid
graph TB
    subgraph "Image Encoder Selection"
        TYPE["image_encoder_type<br/>(clip or vae)"]
        
        CLIP["CLIP Encoder<br/>openai/clip-vit-large-patch14<br/>Vision Transformer"]
        VAE["VAE Encoder<br/>From Stable Diffusion<br/>Convolutional"]
    end
    
    subgraph "Configuration"
        TOKENS["num_image_tokens<br/>Default: 1<br/>Feature dimension"]
        LAYERS["image_encoder_trainable_layers<br/>Default: 0<br/>Number of trainable layers"]
    end
    
    TYPE -->|"clip"| CLIP
    TYPE -->|"vae"| VAE
    
    TOKENS --> CLIP
    TOKENS --> VAE
    LAYERS --> CLIP
    LAYERS --> VAE
    
    CLIP --> OUTPUT["Image Embeddings"]
    VAE --> OUTPUT
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--image_encoder_type` | str | `"clip"` | Type of image encoder: `"clip"` (CLIP ViT) or `"vae"` (Stable Diffusion VAE) |
| `--num_image_tokens` | int | `1` | Number of image tokens to extract per reference image |
| `--image_encoder_trainable_layers` | int | `0` | Number of top layers to make trainable (0 = frozen, >0 = partial training) |

**Image Encoder Types:**

- **CLIP (`clip`)**: Uses OpenAI's CLIP ViT-L/14 vision transformer. Provides semantically rich features aligned with text representations. This is the default and recommended option.
  
- **VAE (`vae`)**: Uses the Stable Diffusion VAE encoder. Provides lower-level visual features in the latent space.

**Trainable Layers:**

The `image_encoder_trainable_layers` parameter controls partial fine-tuning:
- `0`: Image encoder is completely frozen (most memory efficient)
- `1`: Only the final projection layer is trainable
- `2+`: Last N layers become trainable (higher memory usage)

**Usage Examples:**

```bash
# Default: CLIP encoder, frozen
python train.py --image_encoder_type clip --image_encoder_trainable_layers 0

# Train last 2 layers of image encoder
python train.py --image_encoder_type clip --image_encoder_trainable_layers 2

# Use VAE encoder instead
python train.py --image_encoder_type vae
```

**Sources:** [fastcomposer/utils.py:335-345](), [fastcomposer/utils.py:348-351](), [fastcomposer/utils.py:401-404]()

---

## Trainable Components

FastComposer allows fine-grained control over which model components are updated during training. This enables flexible training strategies balancing expressiveness and efficiency.

### Component Training Configuration

```mermaid
graph TB
    subgraph "FastComposerModel Components"
        TE["Text Encoder<br/>CLIPTextModel"]
        IE["Image Encoder<br/>CLIP ViT-L/14"]
        PF["PostFuse Module<br/>MLP fusion"]
        UN["UNet<br/>Denoising network"]
    end
    
    subgraph "Training Flags"
        TE_FLAG["--train_text_encoder<br/>Enable text encoder training"]
        IE_FLAG["--train_image_encoder<br/>Enable image encoder training"]
        PF_FLAG["--freeze_postfuse_module<br/>Disable postfuse training"]
        UN_FLAG["--freeze_unet<br/>Disable UNet training"]
    end
    
    TE_FLAG -->|"True"| TE
    IE_FLAG -->|"True"| IE
    PF_FLAG -->|"False (default)"| PF
    UN_FLAG -->|"False (default)"| UN
    
    TE -.trainable.-> TRAIN["Training Loop"]
    IE -.trainable.-> TRAIN
    PF -.trainable.-> TRAIN
    UN -.trainable.-> TRAIN
    
    style TE_FLAG fill:#f9f9f9
    style IE_FLAG fill:#f9f9f9
    style PF_FLAG fill:#f9f9f9
    style UN_FLAG fill:#f9f9f9
```

**Configuration Flags:**

| Flag | Default | Effect | Use Case |
|------|---------|--------|----------|
| `--train_text_encoder` | `False` | Enable gradient updates for text encoder | Fine-tune text embeddings for domain adaptation |
| `--train_image_encoder` | `False` | Enable gradient updates for image encoder | Adapt visual features to specific object types |
| `--freeze_postfuse_module` | `False` | Freeze the postfuse MLP module | Prevent overfitting when training other components |
| `--freeze_unet` | `False` | Freeze the UNet denoising network | Train only encoders for identity preservation |

**Training Strategy Matrix:**

| Strategy | Text Encoder | Image Encoder | PostFuse | UNet | Description |
|----------|--------------|---------------|----------|------|-------------|
| **Minimal** | ❌ | ❌ | ✅ | ✅ | Default: Train only postfuse and UNet (most stable) |
| **Full Fine-tuning** | ✅ | ✅ | ✅ | ✅ | Train all components (highest expressiveness) |
| **Encoder Focus** | ✅ | ✅ | ✅ | ❌ | Fine-tune encoders, freeze generation |
| **UNet Only** | ❌ | ❌ | ❌ | ✅ | Train only UNet (fast convergence) |
| **LoRA Hybrid** | LoRA | LoRA | ✅ | LoRA | Parameter-efficient with LoRA (see next section) |

**Component Interaction:**

By default, the **postfuse module** and **UNet** are trainable, while encoders are frozen. The postfuse module learns to fuse text and image embeddings, while the UNet learns to denoise with the fused conditioning.

**Usage Examples:**

```bash
# Default: Train postfuse + UNet only
python train.py

# Full fine-tuning of all components
python train.py --train_text_encoder --train_image_encoder

# Train only encoders and postfuse, freeze UNet
python train.py --train_text_encoder --train_image_encoder --freeze_unet

# Train only UNet (all other components frozen)
python train.py --freeze_postfuse_module
```

**Sources:** [fastcomposer/utils.py:292-298](), [fastcomposer/utils.py:551-553](), [fastcomposer/utils.py:670]()

---

## LoRA Configuration

Low-Rank Adaptation (LoRA) enables parameter-efficient fine-tuning by adding trainable low-rank decomposition matrices to model components. FastComposer supports independent LoRA configuration for the text encoder, image encoder, and UNet.

### LoRA Architecture

```mermaid
graph TB
    subgraph "Text Encoder LoRA"
        TE_USE["--text_encoder_use_lora<br/>Enable LoRA"]
        TE_R["--lora_text_encoder_r<br/>Rank (default: 16)"]
        TE_ALPHA["--lora_text_encoder_alpha<br/>Scaling (default: 16)"]
        TE_DROP["--lora_text_encoder_dropout<br/>Dropout (default: 0.1)"]
        TE_BIAS["--lora_text_encoder_bias<br/>Bias handling (default: none)"]
    end
    
    subgraph "Image Encoder LoRA"
        IE_USE["--image_encoder_use_lora<br/>Enable LoRA"]
        IE_R["--lora_image_encoder_r<br/>Rank (default: 16)"]
        IE_ALPHA["--lora_image_encoder_alpha<br/>Scaling (default: 16)"]
        IE_DROP["--lora_image_encoder_dropout<br/>Dropout (default: 0.1)"]
        IE_BIAS["--lora_image_encoder_bias<br/>Bias handling (default: none)"]
    end
    
    subgraph "UNet LoRA"
        UN_USE["--unet_use_lora<br/>Enable LoRA"]
        UN_ALPHA["--unet_lora_alpha<br/>Scaling (default: 1.0)"]
    end
    
    TE_USE --> TE_CONFIG["Text Encoder LoRA Config"]
    TE_R --> TE_CONFIG
    TE_ALPHA --> TE_CONFIG
    TE_DROP --> TE_CONFIG
    TE_BIAS --> TE_CONFIG
    
    IE_USE --> IE_CONFIG["Image Encoder LoRA Config"]
    IE_R --> IE_CONFIG
    IE_ALPHA --> IE_CONFIG
    IE_DROP --> IE_CONFIG
    IE_BIAS --> IE_CONFIG
    
    UN_USE --> UN_CONFIG["UNet LoRA Config"]
    UN_ALPHA --> UN_CONFIG
    
    TE_CONFIG --> MODEL["FastComposerModel"]
    IE_CONFIG --> MODEL
    UN_CONFIG --> MODEL
```

### Text Encoder LoRA Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text_encoder_use_lora` | flag | `False` | Enable LoRA for text encoder |
| `--lora_text_encoder_r` | int | `16` | LoRA rank (dimensionality of low-rank matrices) |
| `--lora_text_encoder_alpha` | int | `16` | LoRA alpha (scaling factor, typically equals rank) |
| `--lora_text_encoder_dropout` | float | `0.1` | Dropout rate applied to LoRA layers |
| `--lora_text_encoder_bias` | str | `"none"` | Bias handling: `"none"`, `"all"`, or `"lora_only"` |

### Image Encoder LoRA Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--image_encoder_use_lora` | flag | `False` | Enable LoRA for image encoder |
| `--lora_image_encoder_r` | int | `16` | LoRA rank |
| `--lora_image_encoder_alpha` | int | `16` | LoRA alpha scaling factor |
| `--lora_image_encoder_dropout` | float | `0.1` | Dropout rate |
| `--lora_image_encoder_bias` | str | `"none"` | Bias handling |

**Note:** When `--image_encoder_use_lora` is enabled, it works in conjunction with `--image_encoder_trainable_layers`. Typically, only the last 2 layers have LoRA applied.

### UNet LoRA Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--unet_use_lora` | flag | `False` | Enable LoRA for UNet |
| `--unet_lora_alpha` | float | `1.0` | LoRA alpha scaling factor for UNet |

**Note:** UNet LoRA configuration is simpler, with only the alpha parameter exposed. The rank and other settings are typically handled internally.

### LoRA Training Strategies

```mermaid
graph LR
    subgraph "Strategy 1: Encoder LoRA Only"
        S1_TE["Text Encoder LoRA<br/>Rank 16"]
        S1_IE["Image Encoder LoRA<br/>Rank 16"]
        S1_PF["PostFuse<br/>Full training"]
        S1_UN["UNet<br/>Full training"]
    end
    
    subgraph "Strategy 2: Full LoRA"
        S2_TE["Text Encoder LoRA<br/>Rank 16"]
        S2_IE["Image Encoder LoRA<br/>Rank 16"]
        S2_PF["PostFuse<br/>Full training"]
        S2_UN["UNet LoRA<br/>Alpha 1.0"]
    end
    
    subgraph "Strategy 3: Hybrid"
        S3_TE["Text Encoder<br/>Frozen"]
        S3_IE["Image Encoder LoRA<br/>Rank 16"]
        S3_PF["PostFuse<br/>Full training"]
        S3_UN["UNet LoRA<br/>Alpha 1.0"]
    end
```

**Recommended Configurations:**

1. **Memory-Constrained Training:**
   ```bash
   python train.py \
       --text_encoder_use_lora \
       --lora_text_encoder_r 8 \
       --image_encoder_use_lora \
       --lora_image_encoder_r 8 \
       --unet_use_lora \
       --unet_lora_alpha 0.5
   ```
   Uses low rank (8) across all components for minimal memory footprint.

2. **Balanced Training:**
   ```bash
   python train.py \
       --text_encoder_use_lora \
       --lora_text_encoder_r 16 \
       --lora_text_encoder_alpha 16 \
       --image_encoder_use_lora \
       --lora_image_encoder_r 16 \
       --lora_image_encoder_alpha 16
   ```
   Default rank 16 for encoders, full training for postfuse and UNet.

3. **Maximum Expressiveness:**
   ```bash
   python train.py \
       --text_encoder_use_lora \
       --lora_text_encoder_r 32 \
       --lora_text_encoder_alpha 32 \
       --image_encoder_use_lora \
       --lora_image_encoder_r 32 \
       --lora_image_encoder_alpha 32 \
       --unet_use_lora \
       --unet_lora_alpha 1.0
   ```
   Higher rank (32) provides more capacity but uses more memory.

### LoRA Parameter Guidelines

**Rank Selection:**
- **Rank 4-8**: Very memory efficient, suitable for domain adaptation
- **Rank 16**: Good balance (default), works for most cases
- **Rank 32-64**: High capacity, use when abundant data and compute available

**Alpha Scaling:**
- Typically set `alpha = rank` for balanced scaling
- Lower alpha (e.g., `alpha = rank / 2`) reduces adaptation strength
- Higher alpha (e.g., `alpha = rank * 2`) increases adaptation strength

**Dropout:**
- Default `0.1` provides regularization
- Increase to `0.2-0.3` for small datasets to prevent overfitting
- Decrease to `0.0-0.05` for large datasets

**Sources:** [fastcomposer/utils.py:425-451](), [fastcomposer/utils.py:454-480](), [fastcomposer/utils.py:483-491]()

---

## Architectural Options

Additional configuration options control model-level architectural choices and optimizations.

### Model Architecture Settings

```mermaid
graph TB
    subgraph "Text-Image Fusion"
        LINKING["--text_image_linking<br/>Default: postfuse<br/>Fusion strategy"]
        POSTFUSE["PostFuse Module<br/>MLP-based fusion"]
        
        LINKING --> POSTFUSE
    end
    
    subgraph "Object Handling"
        MAX_OBJ["--max_num_objects<br/>Default: 4<br/>Max subjects per image"]
        MIN_OBJ["--min_num_objects<br/>Optional minimum"]
        
        MAX_OBJ --> CAPACITY["Model Capacity"]
        MIN_OBJ --> CAPACITY
    end
    
    subgraph "Training Enhancements"
        EMA_FLAG["--use_ema<br/>Exponential Moving Average"]
        EMA_MODEL["EMAModel<br/>Weight averaging"]
        
        EMA_FLAG -->|"True"| EMA_MODEL
    end
    
    subgraph "Memory Optimizations"
        XFORMERS["--enable_xformers_memory_efficient_attention<br/>xformers optimization"]
        FLASH["--disable_flashattention<br/>Disable flash attention"]
        GRAD_CKPT["--gradient_checkpointing<br/>Trade compute for memory"]
        
        XFORMERS --> ATTN["Attention Mechanism"]
        FLASH --> ATTN
        GRAD_CKPT --> MEMORY["Memory Usage"]
    end
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text_image_linking` | str | `"postfuse"` | Strategy for fusing text and image embeddings |
| `--max_num_objects` | int | `4` | Maximum number of reference subjects per generated image |
| `--min_num_objects` | int | `None` | Minimum number of objects (for balanced sampling) |
| `--use_ema` | flag | `False` | Enable exponential moving average of model weights |
| `--non_ema_revision` | str | `None` | Revision for non-EMA pretrained model |
| `--enable_xformers_memory_efficient_attention` | flag | `False` | Use xformers for efficient attention computation |
| `--disable_flashattention` | flag | `False` | Disable flash attention optimization |
| `--gradient_checkpointing` | flag | `False` | Enable gradient checkpointing to reduce memory |
| `--allow_tf32` | flag | `False` | Allow TensorFloat-32 on Ampere GPUs for speedup |

### Text-Image Linking

The `--text_image_linking` parameter controls how image embeddings are integrated with text embeddings:

- **`postfuse`** (default): Image features are fused with text features through the PostFuse MLP module after encoding. This is the primary method used in FastComposer.

### Object Capacity

The `--max_num_objects` parameter defines the maximum number of reference subjects that can be included in a single generation:

- **`4`** (default): Supports up to 4 subjects per image
- Can be increased for more complex compositions (requires more memory)
- Model must be trained with the same or higher `max_num_objects` value

### Exponential Moving Average (EMA)

When `--use_ema` is enabled, a separate EMA model maintains smoothed weights:

- Reduces training variance and improves stability
- EMA model is used for evaluation and inference
- Adds moderate memory overhead (2x model size)
- Recommended for long training runs

### Memory Optimizations

**xformers (--enable_xformers_memory_efficient_attention):**
- Replaces standard attention with memory-efficient xformers implementation
- Reduces memory usage by ~40% with minimal speed impact
- Requires `xformers` library installation
- Recommended for large resolutions (512x512+)

**Flash Attention (--disable_flashattention):**
- Flash attention is enabled by default if available
- Use `--disable_flashattention` to turn off if encountering compatibility issues
- Provides 2-3x speedup for attention operations

**Gradient Checkpointing (--gradient_checkpointing):**
- Trades computation for memory by recomputing activations during backward pass
- Reduces memory usage by ~30-50%
- Increases training time by ~20-30%
- Essential for training at high resolutions with limited VRAM

**Usage Examples:**

```bash
# Enable all memory optimizations
python train.py \
    --enable_xformers_memory_efficient_attention \
    --gradient_checkpointing \
    --allow_tf32

# Use EMA for stable training
python train.py --use_ema

# Support more subjects per image
python train.py --max_num_objects 6

# Disable flash attention if causing issues
python train.py --disable_flashattention
```

**Sources:** [fastcomposer/utils.py:665-668](), [fastcomposer/utils.py:354-357](), [fastcomposer/utils.py:567-570](), [fastcomposer/utils.py:170-181](), [fastcomposer/utils.py:285-288](), [fastcomposer/utils.py:521](), [fastcomposer/utils.py:125-128](), [fastcomposer/utils.py:162-168]()

---

## Complete Configuration Example

This section provides a complete example showing all model configuration parameters together.

### Full Training Configuration

```bash
python train.py \
    # Pretrained models
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --image_encoder_name_or_path openai/clip-vit-large-patch14 \
    --image_encoder_type clip \
    \
    # Image encoder configuration
    --num_image_tokens 1 \
    --image_encoder_trainable_layers 2 \
    \
    # Trainable components
    --train_text_encoder \
    --train_image_encoder \
    # PostFuse and UNet are trainable by default
    \
    # LoRA configuration
    --text_encoder_use_lora \
    --lora_text_encoder_r 16 \
    --lora_text_encoder_alpha 16 \
    --lora_text_encoder_dropout 0.1 \
    \
    --image_encoder_use_lora \
    --lora_image_encoder_r 16 \
    --lora_image_encoder_alpha 16 \
    --lora_image_encoder_dropout 0.1 \
    \
    --unet_use_lora \
    --unet_lora_alpha 1.0 \
    \
    # Architectural options
    --text_image_linking postfuse \
    --max_num_objects 4 \
    --use_ema \
    \
    # Memory optimizations
    --enable_xformers_memory_efficient_attention \
    --gradient_checkpointing \
    --allow_tf32 \
    \
    # Other training parameters (see section 7.3)
    --output_dir models/my_fastcomposer
```

### Minimal Configuration (Frozen Encoders)

```bash
python train.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    --image_encoder_name_or_path openai/clip-vit-large-patch14 \
    --output_dir models/fastcomposer_minimal
```

This minimal configuration:
- Uses default pretrained models
- Keeps text and image encoders frozen
- Trains only PostFuse module and UNet (default behavior)
- No LoRA, no EMA
- Standard attention mechanisms

### Memory-Efficient Configuration

```bash
python train.py \
    --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
    \
    # Use LoRA for all components
    --text_encoder_use_lora \
    --lora_text_encoder_r 8 \
    --lora_text_encoder_alpha 8 \
    \
    --image_encoder_use_lora \
    --lora_image_encoder_r 8 \
    --lora_image_encoder_alpha 8 \
    \
    --unet_use_lora \
    --unet_lora_alpha 0.5 \
    \
    # Enable all memory optimizations
    --enable_xformers_memory_efficient_attention \
    --gradient_checkpointing \
    --allow_tf32 \
    \
    --output_dir models/fastcomposer_efficient
```

This configuration is optimized for limited GPU memory (e.g., 16GB VRAM).

**Sources:** [fastcomposer/utils.py:12-680]()

---

## Configuration Validation

The configuration system performs validation and applies defaults in [fastcomposer/utils.py:12-680](). Key validation logic:

### Local Rank Handling

```python
env_local_rank = int(os.environ.get("LOCAL_RANK", -1))
if env_local_rank != -1 and env_local_rank != args.local_rank:
    args.local_rank = env_local_rank
```

The `LOCAL_RANK` environment variable (set by `accelerate launch`) takes precedence over the command-line argument for distributed training.

### Default Argument Access

```python
parse_args(default=False)  # Standard parsing
parse_args(default=True)   # Returns defaults without parsing sys.argv
```

The `default` parameter allows programmatic access to default values without command-line parsing, useful for notebooks and scripts.

**Sources:** [fastcomposer/utils.py:672-680]()

---

## Summary

FastComposer's model configuration system provides fine-grained control over:

1. **Model Initialization**: Specify base models and checkpoints
2. **Image Encoding**: Choose between CLIP and VAE with configurable training depth
3. **Training Strategy**: Control which components are trainable (text encoder, image encoder, postfuse, UNet)
4. **Parameter Efficiency**: Enable LoRA with per-component rank, alpha, and dropout settings
5. **Architectural Options**: Configure text-image fusion, object capacity, EMA, and memory optimizations

The modular design allows flexible training strategies ranging from minimal fine-tuning (only postfuse + UNet) to full fine-tuning with LoRA for memory efficiency. All parameters are exposed via command-line arguments in [fastcomposer/utils.py:12-680]() for reproducible configuration management.

For data pipeline configuration, see [Data Configuration](#7.2). For training and inference hyperparameters, see [Training & Inference Parameters](#7.3).

**Sources:** [fastcomposer/utils.py:12-680]()

---

# Page: Data Configuration

# Data Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/data.py](fastcomposer/data.py)
- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



This page documents all data pipeline configuration parameters in FastComposer. These parameters control dataset loading, image preprocessing, object extraction, data augmentation, and the probabilistic conditioning strategy used during training.

For model architecture parameters (LoRA settings, encoder types, etc.), see [Model Configuration](#7.1). For training hyperparameters (learning rates, batch sizes, etc.), see [Training & Inference Parameters](#7.3). For information on the actual data processing implementation, see [Data Processing](#3.3).

---

## Configuration Overview

Data configuration parameters are defined in the `parse_args` function and used by the data pipeline to control how training and validation data are loaded and preprocessed.

**Diagram: Data Configuration Flow**

```mermaid
graph TB
    subgraph "Dataset Source Config"
        DSN["--dataset_name<br/>HuggingFace dataset"]
        TDD["--train_data_dir<br/>Local directory"]
        VDN["--val_dataset_name<br/>Validation dataset"]
    end
    
    subgraph "Resolution Config"
        TR["--train_resolution<br/>Default: 256"]
        OR["--object_resolution<br/>Default: 256"]
        TSR["--test_resolution<br/>Default: 512"]
        GW["--generate_width<br/>Default: 512"]
        GH["--generate_height<br/>Default: 512"]
    end
    
    subgraph "Object Handling Config"
        MNO["--max_num_objects<br/>Default: 4"]
        OAP["--object_appear_prob<br/>Default: 1.0"]
        OBP["--object_background_processor<br/>Default: random"]
        NOA["--no_object_augmentation<br/>Flag"]
    end
    
    subgraph "Probabilistic Conditioning"
        UCP["--uncondition_prob<br/>Default: 0"]
        TOP["--text_only_prob<br/>Default: 0"]
    end
    
    subgraph "Data Pipeline"
        FCD["FastComposerDataset"]
        TF["train_transforms"]
        OTF["object_transforms"]
        OP["object_processor"]
    end
    
    DSN --> FCD
    TDD --> FCD
    TR --> TF
    OR --> OTF
    MNO --> FCD
    OAP --> FCD
    OBP --> OP
    UCP --> FCD
    TOP --> FCD
    
    TF --> FCD
    OTF --> FCD
    OP --> FCD
    
    style FCD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [fastcomposer/utils.py:12-680](), [fastcomposer/data.py:153-383]()

---

## Dataset Source Configuration

These parameters specify where training and validation data are loaded from.

### Primary Dataset Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataset_name` | str | None | HuggingFace dataset name or local path |
| `--dataset_config_name` | str | None | Dataset configuration (if multiple configs exist) |
| `--train_data_dir` | str | None | Local folder with training data (metadata.jsonl format) |
| `--image_column` | str | "image" | Column name containing images |
| `--caption_column` | str | "caption" | Column name containing captions |
| `--val_dataset_name` | str | None | Validation dataset name |
| `--cache_dir` | str | None | Cache directory for downloaded models/datasets |

**Usage Notes:**
- Either `--dataset_name` or `--train_data_dir` must be specified
- `--train_data_dir` expects ImageFolder structure with `metadata.jsonl`
- FastComposer's default training uses FFHQ dataset from local directories

**File Structure Example:**
```
data/ffhq_wild_files/
├── image_ids.txt
├── image_ids_train.txt
├── image_ids_test.txt
├── 00000/
│   ├── 00000.jpg
│   ├── 00000.json
│   └── 00000.npy
├── 00001/
│   ├── 00001.jpg
│   ├── 00001.json
│   └── 00001.npy
...
```

Sources: [fastcomposer/utils.py:28-86](), [fastcomposer/data.py:187-198]()

---

## Image Resolution Configuration

Resolution parameters control the size of images at different stages of the pipeline.

**Diagram: Resolution Pipeline**

```mermaid
graph LR
    subgraph "Training Images"
        RAW["Raw Image<br/>Variable size"]
        TRAIN["train_resolution<br/>256x256"]
    end
    
    subgraph "Object Images"
        OBJ_RAW["Object Crop"]
        OBJ["object_resolution<br/>256x256"]
    end
    
    subgraph "Inference"
        TEST["test_resolution<br/>512x512"]
        GEN["generate_width x<br/>generate_height<br/>512x512"]
    end
    
    RAW -->|"train_transforms"| TRAIN
    OBJ_RAW -->|"object_transforms"| OBJ
    TEST --> GEN
    
    style TRAIN fill:#f9f9f9,stroke:#333
    style OBJ fill:#f9f9f9,stroke:#333
    style GEN fill:#f9f9f9,stroke:#333
```

### Resolution Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--train_resolution` | int | 256 | Training image resolution (square) |
| `--object_resolution` | int | 256 | Object/reference image resolution (square) |
| `--test_resolution` | int | 512 | Test/inference image resolution (square) |
| `--generate_width` | int | 512 | Generated image width |
| `--generate_height` | int | 512 | Generated image height |

**Implementation:**
- `train_resolution` is used in [fastcomposer/train.py]() for creating `train_transforms`
- `object_resolution` is used for creating `object_transforms`
- During training, full images are resized to `train_resolution`
- Object crops are resized to `object_resolution` before feeding to image encoder
- Inference uses `test_resolution` or `generate_width`/`generate_height`

Sources: [fastcomposer/utils.py:360-387]()

---

## Object Handling Configuration

These parameters control how objects are extracted, processed, and conditioned during training.

### Object Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--max_num_objects` | int | 4 | Maximum objects per image |
| `--min_num_objects` | int | None | Minimum objects required (filters dataset) |
| `--num_image_tokens` | int | 1 | Number of tokens per object |
| `--object_appear_prob` | float | 1.0 | Probability each object appears in conditioning |
| `--object_types` | str | None | Comma-separated COCO labels to filter |
| `--object_background_processor` | str | "random" | Background processing method |
| `--no_object_augmentation` | flag | False | Disable object augmentation |
| `--balance_num_objects` | flag | False | Balance dataset by number of objects |

**Diagram: Object Processing Pipeline**

```mermaid
graph TB
    subgraph "Input"
        IMG["Full Image"]
        SEG["Segmentation Map"]
        JSON["Metadata JSON<br/>caption + segments"]
    end
    
    subgraph "Object Extraction"
        FILTER["Filter by object_types<br/>if specified"]
        SAMPLE["Random sample if > max_num_objects<br/>Respect object_appear_prob"]
        EXTRACT["Extract object crops<br/>using bbox + segmap"]
    end
    
    subgraph "Object Processing"
        BG["object_background_processor<br/>random/white/blur/original"]
        TRANS["object_transforms<br/>Resize to object_resolution"]
    end
    
    subgraph "Output"
        OPV["object_pixel_values<br/>[batch, max_num_objects, 3, H, W]"]
        MASK["image_token_idx_mask<br/>Which objects are valid"]
    end
    
    IMG --> EXTRACT
    SEG --> EXTRACT
    JSON --> FILTER
    FILTER --> SAMPLE
    SAMPLE --> EXTRACT
    EXTRACT --> BG
    BG --> TRANS
    TRANS --> OPV
    SAMPLE --> MASK
    
    style OPV fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Object Extraction Details

**Segmentation-based Extraction** ([fastcomposer/data.py:268-313]()):
1. Load image, segmentation map, and metadata
2. Filter segments by `object_types` if specified
3. Apply probabilistic filtering with `object_appear_prob`
4. Sample up to `max_num_objects` if more exist
5. For each object:
   - Extract using bounding box from metadata
   - Apply background processor to isolate object
   - Transform to `object_resolution`

**Background Processor Options** ([fastcomposer/object_transforms.py]()):
- `"random"`: Random background color
- `"white"`: White background
- `"blur"`: Blurred original background
- `"original"`: Original background (no isolation)

Sources: [fastcomposer/utils.py:354-398](), [fastcomposer/utils.py:516-523](), [fastcomposer/utils.py:567-570](), [fastcomposer/utils.py:648-650](), [fastcomposer/data.py:268-363]()

---

## Data Augmentation Configuration

Configuration for image augmentation during training.

### Augmentation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--center_crop` | flag | False | Center crop images (vs random crop) |
| `--random_flip` | flag | False | Apply random horizontal flips |
| `--no_object_augmentation` | flag | False | Disable augmentation on object crops |

**Augmentation Strategy:**
- By default, images are **randomly cropped** to `train_resolution` after resizing
- With `--center_crop`, images are **center cropped** instead
- Horizontal flipping is applied when `--random_flip` is set
- Object crops can be augmented unless `--no_object_augmentation` is set

**Implementation Location:**
- Image transforms are created in training script using these flags
- Applied through `train_transforms` and `object_transforms` in `FastComposerDataset`

Sources: [fastcomposer/utils.py:92-104](), [fastcomposer/utils.py:396-398]()

---

## Probabilistic Conditioning Configuration

FastComposer uses probabilistic conditioning during training to enable classifier-free guidance at inference time.

**Diagram: Probabilistic Conditioning Strategy**

```mermaid
graph TB
    START["Sample random<br/>probability p"]
    
    UNCOND{"p < uncondition_prob"}
    TEXTONLY{"p < uncondition_prob<br/>+ text_only_prob"}
    FULL["Full conditioning:<br/>Text + Image"]
    
    UNCOND_OUT["Unconditional:<br/>Empty caption<br/>No objects"]
    TEXTONLY_OUT["Text-only:<br/>Caption only<br/>No objects"]
    FULL_OUT["Full conditioning:<br/>Caption + Objects"]
    
    START --> UNCOND
    UNCOND -->|Yes| UNCOND_OUT
    UNCOND -->|No| TEXTONLY
    TEXTONLY -->|Yes| TEXTONLY_OUT
    TEXTONLY -->|No| FULL
    FULL --> FULL_OUT
    
    style UNCOND_OUT fill:#f9f9f9,stroke:#333
    style TEXTONLY_OUT fill:#f9f9f9,stroke:#333
    style FULL_OUT fill:#f9f9f9,stroke:#333
```

### Conditioning Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--uncondition_prob` | float | 0.0 | Probability of unconditional generation |
| `--text_only_prob` | float | 0.0 | Probability of text-only conditioning |
| `--object_appear_prob` | float | 1.0 | Probability each individual object appears |

**Training Behavior** ([fastcomposer/data.py:284-295]()):
```python
prob = random.random()
if prob < uncondition_prob:
    caption = ""
    segments = []  # No objects
elif prob < uncondition_prob + text_only_prob:
    segments = []  # No objects, but keep caption
else:
    segments = [seg for seg in segments 
                if random.random() < object_appear_prob]
```

**Recommended Settings:**
- Standard training: `--uncondition_prob 0.05 --text_only_prob 0.05`
- This creates 5% unconditional, 5% text-only, 90% full conditioning
- Enables classifier-free guidance at inference time

Sources: [fastcomposer/utils.py:413-422](), [fastcomposer/data.py:284-295]()

---

## Multi-Dataset Configuration

FastComposer supports training on multiple datasets simultaneously.

### Multi-Dataset Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_multiple_datasets` | flag | False | Enable multi-dataset training |
| `--num_datasets` | int | 1 | Number of datasets to use |
| `--dataset_name1` | str | None | First dataset name |
| `--dataset_name2` | str | None | Second dataset name |
| `--dataset_name3` | str | None | Third dataset name |
| `--dataset_type1` | str | "original" | First dataset type (original/retrieval) |
| `--dataset_type2` | str | "original" | Second dataset type |
| `--dataset_type3` | str | "original" | Third dataset type |
| `--retrieval_identity_path1` | str | None | Retrieval identity path for dataset 1 |
| `--retrieval_identity_path2` | str | None | Retrieval identity path for dataset 2 |
| `--retrieval_identity_path3` | str | None | Retrieval identity path for dataset 3 |

**Dataset Types:**
- `"original"`: Standard dataset with segmentation maps
- `"retrieval"`: Dataset using retrieval-based identity matching

**Example Configuration:**
```bash
python train.py \
  --use_multiple_datasets \
  --num_datasets 2 \
  --dataset_name1 data/ffhq_wild \
  --dataset_type1 original \
  --dataset_name2 data/coco_stuff \
  --dataset_type2 original
```

Sources: [fastcomposer/utils.py:556-640]()

---

## Dataset Filtering Configuration

Parameters for filtering the dataset based on object properties.

### Filtering Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--min_num_objects` | int | None | Filter images with fewer objects |
| `--max_train_samples` | int | None | Limit total training samples |
| `--object_types` | str | None | Comma-separated COCO labels to keep |
| `--balance_num_objects` | flag | False | Balance dataset by object count |

**Filtering Implementation** ([fastcomposer/data.py:202-224]()):
```python
if min_num_objects is not None:
    filtered_image_ids = []
    for image_id in self.image_ids:
        # Load metadata
        with open(info_path, "r") as f:
            info_dict = json.load(f)
        segments = info_dict["segments"]
        
        # Filter by object_types if specified
        if object_types is not None:
            segments = [s for s in segments 
                       if s["coco_label"] in object_types]
        
        # Keep only if enough objects
        if len(segments) >= min_num_objects:
            filtered_image_ids.append(image_id)
```

**Object Types:**
- Specified as comma-separated COCO category names
- Example: `--object_types "person,dog,cat"`
- Filtering happens at dataset initialization and during preprocessing

**Balancing:**
- `--balance_num_objects` ensures even distribution across object counts
- Useful for preventing bias toward single-object images

Sources: [fastcomposer/utils.py:67-74](), [fastcomposer/utils.py:523](), [fastcomposer/utils.py:567-570](), [fastcomposer/utils.py:648-650](), [fastcomposer/data.py:202-224]()

---

## Dataset Split Configuration

Parameters controlling how datasets are split between training and validation.

### Split Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--inference_split` | str | "eval" | Dataset split for inference (train/test/eval/all) |

**Split Files:**
- `image_ids.txt`: All images
- `image_ids_train.txt`: Training split
- `image_ids_test.txt`: Test split

**FastComposerDataset Split Selection** ([fastcomposer/data.py:187-194]()):
```python
if split == "all":
    image_ids_path = os.path.join(root, "image_ids.txt")
elif split == "train":
    image_ids_path = os.path.join(root, "image_ids_train.txt")
elif split == "test":
    image_ids_path = os.path.join(root, "image_ids_test.txt")
```

Sources: [fastcomposer/utils.py:653-656](), [fastcomposer/data.py:187-194]()

---

## Mask Loss Configuration

Configuration for mask-based loss during training (optional supervision).

### Mask Loss Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--mask_loss` | flag | False | Enable mask loss |
| `--mask_loss_prob` | float | 0.5 | Probability of applying mask loss |

**Mask Loss Details:**
- Applies additional supervision using segmentation masks
- Used in conjunction with object localization loss
- Masks guide the model to focus on correct regions
- Probabilistic application prevents overfitting to masks

Sources: [fastcomposer/utils.py:540-548]()

---

## DataLoader Configuration

Parameters controlling PyTorch DataLoader behavior.

### DataLoader Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--dataloader_num_workers` | int | 0 | Number of data loading subprocesses |
| `--train_batch_size` | int | 16 | Batch size per device |

**DataLoader Implementation** ([fastcomposer/data.py:415-424]()):
```python
def get_data_loader(dataset, batch_size, shuffle=True):
    dataloader = torch.utils.data.DataLoader(
        dataset,
        shuffle=shuffle,
        collate_fn=collate_fn,
        batch_size=batch_size,
        num_workers=0,  # Set by --dataloader_num_workers
    )
    return dataloader
```

**Notes:**
- `num_workers=0` loads data in main process (simpler debugging)
- Increase for faster data loading with multiple workers
- Actual batch size = `train_batch_size` × `num_gpus` × `gradient_accumulation_steps`

Sources: [fastcomposer/utils.py:183-189](), [fastcomposer/utils.py:106-110](), [fastcomposer/data.py:415-424]()

---

## Complete Configuration Example

**Example: Training with Full Data Configuration**

```bash
python fastcomposer/train.py \
  --pretrained_model_name_or_path runwayml/stable-diffusion-v1-5 \
  \
  # Dataset source
  --train_data_dir data/ffhq_wild_files \
  --val_dataset_name data/ffhq_wild_files \
  \
  # Resolution
  --train_resolution 256 \
  --object_resolution 256 \
  --test_resolution 512 \
  \
  # Object handling
  --max_num_objects 4 \
  --min_num_objects 1 \
  --object_appear_prob 0.9 \
  --object_background_processor random \
  \
  # Augmentation
  --random_flip \
  \
  # Probabilistic conditioning
  --uncondition_prob 0.05 \
  --text_only_prob 0.05 \
  \
  # Dataset filtering
  --object_types "person" \
  \
  # DataLoader
  --train_batch_size 16 \
  --dataloader_num_workers 4 \
  \
  # Output
  --output_dir models/my_model
```

Sources: [fastcomposer/utils.py:12-680]()

---

## Summary Table

**Key Data Configuration Parameters**

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Dataset Source** | `dataset_name`, `train_data_dir`, `val_dataset_name` | Specify data location |
| **Resolution** | `train_resolution`, `object_resolution`, `test_resolution` | Control image sizes |
| **Objects** | `max_num_objects`, `object_appear_prob`, `object_background_processor` | Object extraction and processing |
| **Conditioning** | `uncondition_prob`, `text_only_prob` | Enable classifier-free guidance |
| **Augmentation** | `center_crop`, `random_flip`, `no_object_augmentation` | Data augmentation strategy |
| **Filtering** | `min_num_objects`, `object_types`, `balance_num_objects` | Dataset filtering |
| **Multi-Dataset** | `use_multiple_datasets`, `num_datasets`, `dataset_name1/2/3` | Multiple dataset training |
| **DataLoader** | `dataloader_num_workers`, `train_batch_size` | Data loading configuration |

Sources: [fastcomposer/utils.py:12-680]()

---

# Page: Training & Inference Parameters

# Training & Inference Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastcomposer/utils.py](fastcomposer/utils.py)

</details>



This page documents the hyperparameters that control training and inference behavior in FastComposer. These parameters affect learning dynamics, generation quality, computational efficiency, and memory usage.

For model architecture parameters (pretrained paths, LoRA settings, encoder configurations), see [Model Configuration](#7.1). For data loading and preprocessing parameters, see [Data Configuration](#7.2).

---

## Overview

FastComposer's training and inference behavior is controlled through command-line arguments parsed by the `parse_args()` function in [fastcomposer/utils.py](). The parameters fall into five main categories:

1. **Training Hyperparameters**: Learning rates, batch sizes, epochs
2. **Optimization Settings**: Adam optimizer configuration, gradient control
3. **Scheduling Parameters**: Learning rate schedules, warmup steps
4. **Inference Settings**: Guidance scales, denoising steps, merge timing
5. **Performance Controls**: Mixed precision, memory optimization, checkpointing

```mermaid
graph TB
    subgraph "Parameter Categories"
        TRAIN["Training Hyperparameters<br/>learning_rate, train_batch_size<br/>num_train_epochs, max_train_steps"]
        OPT["Optimization Settings<br/>adam_beta1, adam_beta2<br/>adam_weight_decay, max_grad_norm"]
        SCHED["Scheduling Parameters<br/>lr_scheduler, lr_warmup_steps<br/>scale_lr"]
        INF["Inference Settings<br/>inference_steps, guidance_scale<br/>start_merge_step"]
        PERF["Performance Controls<br/>mixed_precision, gradient_accumulation_steps<br/>gradient_checkpointing, use_ema"]
    end
    
    subgraph "Parse Function"
        PARSER["parse_args()<br/>utils.py:12-680"]
    end
    
    subgraph "Consuming Systems"
        TRAIN_SCRIPT["train.py<br/>Training Loop"]
        INF_SCRIPT["inference.py<br/>Generation Loop"]
        PIPE["StableDiffusionFastCompposerPipeline<br/>Denoising Process"]
    end
    
    PARSER --> TRAIN
    PARSER --> OPT
    PARSER --> SCHED
    PARSER --> INF
    PARSER --> PERF
    
    TRAIN --> TRAIN_SCRIPT
    OPT --> TRAIN_SCRIPT
    SCHED --> TRAIN_SCRIPT
    INF --> INF_SCRIPT
    INF --> PIPE
    PERF --> TRAIN_SCRIPT
    PERF --> INF_SCRIPT
```

**Sources**: [fastcomposer/utils.py:12-680]()

---

## Training Hyperparameters

These parameters control the fundamental training dynamics and batch processing.

### Learning Rate Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | float | 1e-4 | Base learning rate for optimizer |
| `scale_lr` | flag | False | Scale LR by (num_gpus × grad_accum × batch_size) |
| `unet_lr_scale` | float | 1.0 | Multiplier for UNet learning rate |
| `lr_scheduler` | str | "constant" | Scheduler type: linear, cosine, constant, etc. |
| `lr_warmup_steps` | int | 500 | Number of warmup steps for scheduler |

The learning rate can be scaled automatically based on the effective batch size when `scale_lr` is enabled. The `unet_lr_scale` parameter allows differential learning rates for the UNet component relative to other trainable components.

**Sources**: [fastcomposer/utils.py:130-155](), [fastcomposer/utils.py:531]()

### Batch Size and Epochs

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `train_batch_size` | int | 16 | Per-device batch size for training dataloader |
| `num_train_epochs` | int | 100 | Number of training epochs |
| `max_train_steps` | int | None | Total training steps (overrides num_train_epochs) |
| `gradient_accumulation_steps` | int | 1 | Steps to accumulate gradients before update |

The effective batch size is: `train_batch_size × gradient_accumulation_steps × num_gpus`

**Sources**: [fastcomposer/utils.py:106-123]()

### Training Duration Control

```mermaid
graph LR
    subgraph "Duration Specification"
        EPOCHS["num_train_epochs<br/>default: 100"]
        MAX_STEPS["max_train_steps<br/>default: None"]
    end
    
    subgraph "Priority Logic"
        CHECK{"max_train_steps<br/>specified?"}
    end
    
    subgraph "Effective Duration"
        USE_STEPS["Use max_train_steps<br/>Ignores num_train_epochs"]
        USE_EPOCHS["Use num_train_epochs<br/>Steps = epochs × dataset_size / batch_size"]
    end
    
    EPOCHS --> CHECK
    MAX_STEPS --> CHECK
    
    CHECK -->|"Yes"| USE_STEPS
    CHECK -->|"No"| USE_EPOCHS
```

**Sources**: [fastcomposer/utils.py:111-117]()

---

## Optimization Settings

These parameters configure the Adam optimizer and gradient processing.

### Adam Optimizer Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `adam_beta1` | float | 0.9 | Beta1 parameter for Adam optimizer |
| `adam_beta2` | float | 0.999 | Beta2 parameter for Adam optimizer |
| `adam_weight_decay` | float | 1e-2 | Weight decay (L2 regularization) |
| `adam_epsilon` | float | 1e-8 | Epsilon value for numerical stability |
| `use_8bit_adam` | flag | False | Use bitsandbytes 8-bit Adam for memory efficiency |

**Sources**: [fastcomposer/utils.py:190-210]()

### Gradient Control

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_grad_norm` | float | 1.0 | Maximum gradient norm for clipping |
| `gradient_accumulation_steps` | int | 1 | Number of steps to accumulate gradients |
| `gradient_checkpointing` | flag | False | Trade compute for memory in backward pass |

Gradient clipping prevents training instability by limiting the norm of gradients. Gradient accumulation allows larger effective batch sizes without increasing memory usage.

**Sources**: [fastcomposer/utils.py:119-128](), [fastcomposer/utils.py:211-213]()

```mermaid
graph TB
    subgraph "Gradient Processing Pipeline"
        FORWARD["Forward Pass<br/>Compute loss"]
        BACKWARD["Backward Pass<br/>Compute gradients"]
        ACCUM{"Accumulation<br/>step complete?"}
        CLIP["Gradient Clipping<br/>max_grad_norm=1.0"]
        UPDATE["Optimizer Update<br/>Adam step"]
    end
    
    FORWARD --> BACKWARD
    BACKWARD --> ACCUM
    ACCUM -->|"No"| FORWARD
    ACCUM -->|"Yes"| CLIP
    CLIP --> UPDATE
    UPDATE --> FORWARD
```

**Sources**: [fastcomposer/utils.py:119-213]()

---

## Learning Rate Scheduling

The learning rate scheduler controls how the learning rate changes during training.

### Scheduler Types

| Scheduler | Description | Use Case |
|-----------|-------------|----------|
| `constant` | Fixed learning rate | Simple training, default |
| `constant_with_warmup` | Fixed LR after warmup | Stable training with warmup |
| `linear` | Linear decay to zero | Long training runs |
| `cosine` | Cosine decay curve | Smooth LR reduction |
| `cosine_with_restarts` | Periodic cosine restarts | Cyclic training |
| `polynomial` | Polynomial decay | Custom decay curves |

**Sources**: [fastcomposer/utils.py:141-149]()

### Warmup Configuration

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        START["Step 0<br/>LR = 0"]
        WARMUP["Warmup Phase<br/>lr_warmup_steps"]
        TARGET["Target LR<br/>learning_rate"]
        SCHEDULE["Main Schedule<br/>lr_scheduler"]
    end
    
    START --> WARMUP
    WARMUP --> TARGET
    TARGET --> SCHEDULE
```

The `lr_warmup_steps` parameter (default: 500) gradually increases the learning rate from 0 to the target `learning_rate` over the specified number of steps. This prevents training instability at the beginning.

**Sources**: [fastcomposer/utils.py:150-155]()

---

## Inference Parameters

These parameters control image generation behavior during inference.

### Generation Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `inference_steps` | int | 50 | Number of denoising steps |
| `guidance_scale` | int | 5 | Classifier-free guidance scale |
| `num_images_per_prompt` | int | 1 | Number of images to generate per prompt |
| `evaluation_batch_size` | int | 4 | Batch size for evaluation/inference |

Higher `inference_steps` produces higher quality images but takes longer. Higher `guidance_scale` increases adherence to the prompt but may reduce diversity.

**Sources**: [fastcomposer/utils.py:312-315]()

### Delayed Conditioning Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_merge_step` | int | 0 | Step to begin merging image conditioning |
| `text_prompt_only` | flag | False | Disable all image conditioning |
| `use_multiple_conditioning` | flag | False | Use multiple conditioning images |

The `start_merge_step` parameter controls FastComposer's delayed conditioning strategy. Setting it to a positive value (e.g., 10-20) performs text-only conditioning for initial layout establishment, then switches to full text+image conditioning for identity preservation.

**Sources**: [fastcomposer/utils.py:328-332](), [fastcomposer/utils.py:320-326]()

```mermaid
graph TB
    subgraph "Delayed Conditioning Workflow"
        INIT["Initial Noise<br/>Step 0"]
        EARLY["Early Denoising<br/>Steps 0 to start_merge_step<br/>Text-only conditioning"]
        MERGE["Merge Point<br/>Step = start_merge_step"]
        LATE["Late Denoising<br/>Steps start_merge_step to inference_steps<br/>Text + Image conditioning"]
        OUTPUT["Generated Image<br/>Final output"]
    end
    
    INIT --> EARLY
    EARLY --> MERGE
    MERGE --> LATE
    LATE --> OUTPUT
```

**Sources**: [fastcomposer/utils.py:328-332]()

### Output Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generate_width` | int | 512 | Width of generated images |
| `generate_height` | int | 512 | Height of generated images |
| `num_rows` | int | 1 | Number of rows in output grid |

**Sources**: [fastcomposer/utils.py:378-387](), [fastcomposer/utils.py:493-495]()

---

## Performance and Memory Settings

These parameters optimize computational efficiency and memory usage.

### Mixed Precision Training

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mixed_precision` | str | None | Precision mode: "no", "fp16", "bf16" |
| `allow_tf32` | flag | False | Enable TensorFloat-32 on Ampere GPUs |

Using `bf16` (bfloat16) is recommended for Ampere GPUs (RTX 3000+, A100) as it provides better numerical stability than `fp16` while maintaining memory efficiency.

**Sources**: [fastcomposer/utils.py:241-250](), [fastcomposer/utils.py:162-168]()

### Memory Optimization

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gradient_checkpointing` | flag | False | Recompute activations in backward pass |
| `enable_xformers_memory_efficient_attention` | flag | False | Use xformers for efficient attention |
| `disable_flashattention` | flag | False | Disable flash attention optimization |
| `dataloader_num_workers` | int | 0 | Number of data loading subprocesses |

Gradient checkpointing reduces memory usage by ~2x at the cost of ~20% slower training. The xformers library provides memory-efficient attention implementations.

**Sources**: [fastcomposer/utils.py:125-128](), [fastcomposer/utils.py:285-288](), [fastcomposer/utils.py:521](), [fastcomposer/utils.py:184-189]()

```mermaid
graph TB
    subgraph "Memory Optimization Strategy"
        BASE["Baseline Memory Usage<br/>All activations stored"]
        
        GRAD_CKPT["gradient_checkpointing=True<br/>-50% memory<br/>+20% time"]
        
        XFORMERS["enable_xformers_memory_efficient_attention=True<br/>-30% memory<br/>+0% time"]
        
        BOTH["Both optimizations<br/>-65% memory<br/>+20% time"]
        
        MIXED["mixed_precision='bf16'<br/>-50% memory<br/>+30% speed"]
    end
    
    BASE --> GRAD_CKPT
    BASE --> XFORMERS
    BASE --> MIXED
    GRAD_CKPT --> BOTH
    XFORMERS --> BOTH
```

**Sources**: [fastcomposer/utils.py:125-288]()

---

## Checkpointing and Logging

These parameters control model saving and experiment tracking.

### Checkpoint Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `checkpointing_steps` | int | 500 | Save checkpoint every X steps |
| `keep_only_last_checkpoint` | flag | False | Delete old checkpoints to save space |
| `keep_interval` | int | None | Keep checkpoints at specified intervals |
| `resume_from_checkpoint` | str | None | Path to resume from, or "latest" |

**Sources**: [fastcomposer/utils.py:267-283](), [fastcomposer/utils.py:301-309]()

### Logging and Experiment Tracking

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `output_dir` | str | "log/fine_generator" | Output directory for checkpoints |
| `logging_dir` | str | "logs" | TensorBoard log directory |
| `report_to` | str | None | Reporting platform: "tensorboard", "wandb", "comet_ml", "all" |

The `report_to` parameter enables integration with experiment tracking platforms. Setting it to "wandb" enables Weights & Biases logging, which is used in the training script.

**Sources**: [fastcomposer/utils.py:76-80](), [fastcomposer/utils.py:232-239](), [fastcomposer/utils.py:251-259]()

```mermaid
graph TB
    subgraph "Checkpoint Management"
        TRAIN["Training Step"]
        CHECK{"step % checkpointing_steps<br/>== 0?"}
        SAVE["Save Checkpoint<br/>pytorch_model.bin"]
        KEEP_CHECK{"keep_only_last_checkpoint?"}
        DELETE["Delete Previous<br/>Checkpoint"]
        RETAIN["Retain All<br/>Checkpoints"]
    end
    
    TRAIN --> CHECK
    CHECK -->|"Yes"| SAVE
    CHECK -->|"No"| TRAIN
    SAVE --> KEEP_CHECK
    KEEP_CHECK -->|"True"| DELETE
    KEEP_CHECK -->|"False"| RETAIN
    DELETE --> TRAIN
    RETAIN --> TRAIN
```

**Sources**: [fastcomposer/utils.py:267-309]()

---

## EMA (Exponential Moving Average)

The EMA system maintains a smoothed version of model weights for more stable inference.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_ema` | flag | False | Enable EMA model tracking |
| `non_ema_revision` | str | None | Revision for non-EMA pretrained model |

When `use_ema` is enabled, the training loop maintains two sets of weights: the actively trained weights and an exponentially smoothed version. The EMA weights are typically used for inference as they provide more stable generation.

**Sources**: [fastcomposer/utils.py:170-181]()

---

## Distributed Training Settings

These parameters are automatically managed by the `accelerate` library but can be overridden.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `local_rank` | int | -1 | Process rank for distributed training |

The `local_rank` parameter is automatically set by the `accelerate launch` command and is used internally for multi-GPU training coordination. It is typically not set manually.

**Sources**: [fastcomposer/utils.py:261-265](), [fastcomposer/utils.py:676-679]()

---

## Validation and Testing Parameters

These parameters control evaluation during and after training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_train_samples` | int | None | Limit training samples for debugging |
| `start_idx` | int | 0 | Start index for evaluation |
| `end_idx` | int | 50 | End index for evaluation |
| `inference_split` | str | "eval" | Dataset split for inference |
| `num_batches` | int | 1 | Number of batches to process |

**Sources**: [fastcomposer/utils.py:67-74](), [fastcomposer/utils.py:317-318](), [fastcomposer/utils.py:653-662]()

---

## Complete Parameter Reference Table

The following table provides a quick reference for all training and inference hyperparameters:

| Category | Parameter | Type | Default | Location |
|----------|-----------|------|---------|----------|
| **Learning Rate** | `learning_rate` | float | 1e-4 | Line 130 |
| | `scale_lr` | flag | False | Line 136 |
| | `unet_lr_scale` | float | 1.0 | Line 531 |
| | `lr_scheduler` | str | "constant" | Line 142 |
| | `lr_warmup_steps` | int | 500 | Line 151 |
| **Training** | `train_batch_size` | int | 16 | Line 106 |
| | `num_train_epochs` | int | 100 | Line 111 |
| | `max_train_steps` | int | None | Line 113 |
| | `gradient_accumulation_steps` | int | 1 | Line 119 |
| **Optimizer** | `adam_beta1` | float | 0.9 | Line 191 |
| | `adam_beta2` | float | 0.999 | Line 197 |
| | `adam_weight_decay` | float | 1e-2 | Line 203 |
| | `adam_epsilon` | float | 1e-8 | Line 206 |
| | `max_grad_norm` | float | 1.0 | Line 212 |
| | `use_8bit_adam` | flag | False | Line 157 |
| **Inference** | `inference_steps` | int | 50 | Line 312 |
| | `guidance_scale` | int | 5 | Line 313 |
| | `num_images_per_prompt` | int | 1 | Line 314 |
| | `start_merge_step` | int | 0 | Line 328 |
| | `evaluation_batch_size` | int | 4 | Line 315 |
| **Performance** | `mixed_precision` | str | None | Line 241 |
| | `gradient_checkpointing` | flag | False | Line 125 |
| | `enable_xformers_memory_efficient_attention` | flag | False | Line 285 |
| | `use_ema` | flag | False | Line 170 |
| **Checkpointing** | `checkpointing_steps` | int | 500 | Line 267 |
| | `keep_only_last_checkpoint` | flag | False | Line 301 |
| | `resume_from_checkpoint` | str | None | Line 276 |
| **Logging** | `output_dir` | str | "log/fine_generator" | Line 76 |
| | `report_to` | str | None | Line 252 |

**Sources**: [fastcomposer/utils.py:12-680]()

---

## Usage Examples

### Training Configuration Example

```bash
# High-quality training with memory optimization
python -m fastcomposer.train \
  --learning_rate 1e-4 \
  --train_batch_size 4 \
  --gradient_accumulation_steps 4 \
  --num_train_epochs 100 \
  --mixed_precision bf16 \
  --gradient_checkpointing \
  --enable_xformers_memory_efficient_attention \
  --use_ema \
  --checkpointing_steps 200 \
  --lr_scheduler cosine \
  --lr_warmup_steps 1000 \
  --report_to wandb
```

### Inference Configuration Example

```bash
# High-quality generation with delayed conditioning
python -m fastcomposer.inference \
  --inference_steps 50 \
  --guidance_scale 5 \
  --start_merge_step 15 \
  --num_images_per_prompt 4 \
  --generate_width 512 \
  --generate_height 512
```

**Sources**: [fastcomposer/utils.py:12-680]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/single_object/run.py](evaluation/single_object/run.py)

</details>



## Purpose and Scope

This page documents FastComposer's evaluation system, which assesses model performance on standardized test datasets using automated image generation and quality metric computation. The evaluation system generates images for predefined prompt-subject combinations and computes quantitative metrics to measure identity preservation, prompt alignment, and generation quality.

For detailed instructions on executing evaluations, see [Running Evaluations](#8.1). For information about inference parameters used during evaluation, see [Generation Parameters](#5.3). For training configuration that affects evaluation results, see [Training Configuration](#4.4).

## Evaluation System Architecture

The evaluation system consists of three primary components that work together to automate quality assessment:

```mermaid
graph TB
    subgraph "Evaluation Components"
        ES["evaluation/single_object/run.py<br/>Main evaluation script"]
        ED["evaluation/single_object/data.py<br/>get_combinations function"]
        EM["evaluation/single_object/single_object_evaluation.py<br/>Metric computation"]
    end
    
    subgraph "Supporting Systems"
        PC["demo/pipeline.py<br/>convert_model_to_pipeline"]
        PIPE["StableDiffusionFastCompposerPipeline<br/>Image generation"]
        UTILS["fastcomposer/utils.py<br/>parse_args"]
    end
    
    subgraph "Test Data"
        TD["data/celeba_test_single/<br/>Reference images<br/>organized by subject"]
        PC_PAIRS["Prompt-Subject Pairs<br/>Generated by get_combinations"]
    end
    
    subgraph "Outputs"
        GEN_IMG["Generated Images<br/>subject_XXXX_prompt_XXXX_instance_XXXX.jpg"]
        METRICS["Evaluation Metrics<br/>Identity score<br/>Prompt alignment<br/>Quality metrics"]
    end
    
    ES --> ED
    ES --> PC
    ES --> UTILS
    PC --> PIPE
    ED --> PC_PAIRS
    TD --> ES
    PC_PAIRS --> PIPE
    PIPE --> GEN_IMG
    GEN_IMG --> EM
    TD --> EM
    EM --> METRICS
    
    style ES fill:#e1f5ff
    style EM fill:#ffe1e1
    style GEN_IMG fill:#e1ffe1
```

**Diagram: Evaluation System Component Architecture**

Sources: [evaluation/single_object/run.py:1-68](), [README.md:44-50]()

### Component Descriptions

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Main Evaluation Script** | `evaluation/single_object/run.py` | Orchestrates the evaluation workflow: loads model, generates test images, saves results |
| **Combination Generator** | `evaluation/single_object/data.py` | Provides `get_combinations()` function that generates prompt-subject test pairs |
| **Metric Computation** | `evaluation/single_object/single_object_evaluation.py` | Computes quantitative metrics comparing generated images to references |
| **Pipeline Converter** | `demo/pipeline.py` | Converts trained model checkpoint to inference pipeline |
| **Test Dataset** | `data/celeba_test_single/` | CelebA test images organized by subject, used as reference inputs |

Sources: [evaluation/single_object/run.py:1-10](), [README.md:44-50]()

## Evaluation Workflow

The evaluation process follows a two-phase workflow: image generation followed by metric computation.

```mermaid
graph TB
    subgraph "Phase 1: Image Generation"
        A1["Load Arguments<br/>parse_args"]
        A2["Initialize Accelerator<br/>Set mixed_precision<br/>Set seed"]
        A3["Load Model<br/>convert_model_to_pipeline<br/>Disable safety_checker"]
        A4["Generate Test Cases<br/>get_combinations<br/>unique_token='img'<br/>split='eval'"]
        A5["For Each Subject"]
        A6["Load Reference Image<br/>First .jpg in subject folder"]
        A7["For Each Prompt"]
        A8["Generate Images<br/>num_images_per_prompt=4<br/>guidance_scale=5.0<br/>alpha=0.5"]
        A9["Save Generated Images<br/>Structured naming scheme"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        A4 --> A5
        A5 --> A6
        A6 --> A7
        A7 --> A8
        A8 --> A9
        A9 -.next prompt.-> A7
        A7 -.next subject.-> A5
    end
    
    subgraph "Phase 2: Metric Computation"
        B1["Load Generated Images<br/>prediction_folder"]
        B2["Load Reference Images<br/>reference_folder"]
        B3["Compute Metrics<br/>Identity preservation<br/>Image quality<br/>Prompt alignment"]
        B4["Output Results<br/>Quantitative scores"]
        
        B1 --> B3
        B2 --> B3
        B3 --> B4
    end
    
    A9 --> B1
    
    style A3 fill:#e1f5ff
    style A8 fill:#e1ffe1
    style B3 fill:#ffe1e1
```

**Diagram: Evaluation Workflow**

Sources: [evaluation/single_object/run.py:13-65](), [README.md:44-50]()

### Workflow Details

#### Phase 1: Image Generation

The image generation phase ([evaluation/single_object/run.py:13-65]()) executes the following steps:

1. **Initialization**: Parses command-line arguments, sets up Accelerator with specified mixed precision, and sets random seed for reproducibility [evaluation/single_object/run.py:14-21]()

2. **Model Loading**: Converts the trained checkpoint to an inference pipeline and disables the safety checker for evaluation purposes [evaluation/single_object/run.py:23-24]()

3. **Test Case Generation**: Uses `get_combinations()` with `unique_token="img"` and `split="eval"` to generate standardized prompt-subject pairs [evaluation/single_object/run.py:28-32]()

4. **Image Generation Loop**: For each subject and prompt combination:
   - Loads the first reference image from the subject's directory [evaluation/single_object/run.py:37-43]()
   - Generates multiple images (default 4) with fixed parameters [evaluation/single_object/run.py:46-55]()
   - Saves images with structured naming: `subject_{id}_prompt_{id}_instance_{id}.jpg` [evaluation/single_object/run.py:58-64]()

#### Phase 2: Metric Computation

The metric computation phase ([README.md:49]()) processes generated images to compute quality metrics:

```bash
python evaluation/single_object/single_object_evaluation.py \
  --prediction_folder OUTPUT_DIR \
  --reference_folder data/celeba_test_single/
```

Sources: [evaluation/single_object/run.py:13-68](), [README.md:44-50]()

## Test Data Structure

The evaluation system expects test data organized in a specific directory structure:

```
data/celeba_test_single/
├── subject_0001/
│   ├── image_001.jpg
│   ├── image_002.jpg
│   └── ...
├── subject_0002/
│   ├── image_001.jpg
│   └── ...
└── ...
```

### Test Data Organization

| Element | Format | Purpose |
|---------|--------|---------|
| **Root Directory** | `data/celeba_test_single/` | Top-level test dataset directory |
| **Subject Directories** | Named by subject identifier | Contains all reference images for a single subject |
| **Reference Images** | `.jpg` files | Source images used as reference for identity preservation |
| **Selection Logic** | First `.jpg` in sorted order | Evaluation script uses `sorted(glob.glob())[0]` to select reference image |

The evaluation script loads reference images using the following logic [evaluation/single_object/run.py:37-43]():

```python
reference_image_path = sorted(
    glob.glob(
        os.path.join(args.dataset_name, subject, "*.jpg")
    )
)[0]
```

This ensures deterministic reference image selection for reproducible evaluation results.

Sources: [evaluation/single_object/run.py:37-43](), [README.md:47]()

## Prompt-Subject Combinations

The `get_combinations()` function generates standardized test cases by pairing prompts with subjects:

```mermaid
graph LR
    subgraph "Combination Generator"
        GC["get_combinations<br/>unique_token='img'<br/>is_fastcomposer=True<br/>split='eval'"]
    end
    
    subgraph "Inputs"
        UT["unique_token<br/>Token used in prompts<br/>e.g., 'img'"]
        FLAG["is_fastcomposer flag<br/>Enables FastComposer-specific<br/>prompt formatting"]
        SPLIT["split parameter<br/>'eval' for evaluation set"]
    end
    
    subgraph "Outputs"
        PAIRS["List of tuples<br/>(prompt_list, subject_id)"]
        PL["prompt_list<br/>Multiple prompts per subject"]
        SID["subject_id<br/>Maps to dataset directory"]
    end
    
    UT --> GC
    FLAG --> GC
    SPLIT --> GC
    GC --> PAIRS
    PAIRS --> PL
    PAIRS --> SID
    
    style GC fill:#e1f5ff
    style PAIRS fill:#e1ffe1
```

**Diagram: Prompt-Subject Combination Generation**

### Combination Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `unique_token` | `"img"` | Special token placeholder inserted in prompts to mark subject position |
| `is_fastcomposer` | `True` | Enables FastComposer-specific prompt formatting with `<\|image\|>` tokens |
| `split` | `"eval"` | Specifies evaluation set rather than training or validation splits |

The combination generator creates tuples of `(prompt_list, subject)` where each subject is paired with multiple prompts testing different scenarios (e.g., different styles, actions, contexts) [evaluation/single_object/run.py:30-32]().

Sources: [evaluation/single_object/run.py:28-32](), [evaluation/single_object/run.py:1]()

## Generation Parameters

During evaluation, the system uses standardized generation parameters to ensure reproducible and comparable results:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `height` | 512 | Output image height in pixels |
| `width` | 512 | Output image width in pixels |
| `num_inference_steps` | 50 | Number of denoising steps |
| `guidance_scale` | 5.0 | Classifier-free guidance strength |
| `num_images_per_prompt` | 4 (configurable) | Number of images generated per prompt-subject pair |
| `alpha_` | 0.5 | Subject embedding weight in delayed conditioning |

These parameters are fixed in the evaluation script [evaluation/single_object/run.py:46-55]() to enable fair comparison across different model checkpoints and configurations.

Sources: [evaluation/single_object/run.py:46-55]()

## Output Naming Convention

Generated images follow a structured naming scheme that encodes metadata:

```
subject_{case_id:04d}_prompt_{prompt_id:04d}_instance_{instance_id:04d}.jpg
```

### Naming Components

| Component | Format | Description | Example |
|-----------|--------|-------------|---------|
| `case_id` | 4-digit zero-padded | Sequential subject identifier | `0001`, `0042` |
| `prompt_id` | 4-digit zero-padded | Index of prompt within subject's prompt list | `0000`, `0003` |
| `instance_id` | 4-digit zero-padded | Index when generating multiple images per prompt | `0000`, `0003` |

Example filename: `subject_0001_prompt_0002_instance_0003.jpg`

This naming convention enables:
- **Automated parsing** of evaluation results
- **Correspondence tracking** between generated images and test cases
- **Batch processing** of metrics across multiple instances

The naming is implemented in [evaluation/single_object/run.py:58-64]():

```python
output_images[instance_id].save(
    os.path.join(
        args.output_dir,
        f"subject_{real_case_id:04d}_prompt_{prompt_id:04d}_instance_{instance_id:04d}.jpg",
    )
)
```

Sources: [evaluation/single_object/run.py:58-64]()

## Command-Line Interface

The evaluation system provides two primary commands:

### Image Generation Command

```bash
python evaluation/single_object/run.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16" \
  --dataset_name data/celeba_test_single/ \
  --seed 42 \
  --num_images_per_prompt 4 \
  --object_resolution 224 \
  --output_dir OUTPUT_DIR
```

### Metric Computation Command

```bash
python evaluation/single_object/single_object_evaluation.py \
  --prediction_folder OUTPUT_DIR \
  --reference_folder data/celeba_test_single/
```

### Key Arguments

| Argument | Type | Purpose |
|----------|------|---------|
| `--finetuned_model_path` | str | Path to trained model checkpoint (`pytorch_model.bin`) |
| `--mixed_precision` | str | Precision mode: `"fp16"`, `"bf16"`, or `"no"` |
| `--dataset_name` | str | Path to test dataset directory |
| `--seed` | int | Random seed for reproducible generation |
| `--num_images_per_prompt` | int | Number of images to generate per prompt-subject pair |
| `--object_resolution` | int | Resolution for object encoding (typically 224) |
| `--output_dir` | str | Directory for saving generated images |
| `--prediction_folder` | str | Directory containing generated images for metric computation |
| `--reference_folder` | str | Directory containing reference images for comparison |

Sources: [README.md:44-50](), [evaluation/single_object/run.py:14]()

## Integration with Other Systems

The evaluation system integrates with multiple FastComposer subsystems:

```mermaid
graph TB
    subgraph "Evaluation System"
        EVAL["evaluation/single_object/run.py"]
    end
    
    subgraph "Model Pipeline"
        CONVERT["convert_model_to_pipeline<br/>demo/pipeline.py"]
        PIPELINE["StableDiffusionFastCompposerPipeline"]
        MODEL["FastComposerModel checkpoint<br/>pytorch_model.bin"]
    end
    
    subgraph "Configuration"
        ARGS["parse_args<br/>fastcomposer/utils.py"]
        ACCEL["Accelerator<br/>Mixed precision<br/>Device management"]
    end
    
    subgraph "Data Systems"
        COMBO["get_combinations<br/>evaluation/single_object/data.py"]
        DATASET["Test Dataset<br/>data/celeba_test_single/"]
    end
    
    EVAL --> ARGS
    EVAL --> ACCEL
    EVAL --> CONVERT
    EVAL --> COMBO
    CONVERT --> MODEL
    CONVERT --> PIPELINE
    COMBO --> DATASET
    PIPELINE --> EVAL
    
    style EVAL fill:#e1f5ff
    style PIPELINE fill:#e1ffe1
    style COMBO fill:#ffe1e1
```

**Diagram: Evaluation System Integration**

### Integration Points

1. **Configuration System**: Uses `parse_args()` from [fastcomposer/utils.py]() to handle command-line arguments, inheriting all model and inference parameters

2. **Pipeline System**: Uses `convert_model_to_pipeline()` from [demo/pipeline.py]() to transform the trained checkpoint into an inference-ready pipeline, leveraging the delayed conditioning mechanism (see [Pipeline System](#3.2))

3. **Model System**: Loads the `FastComposerModel` checkpoint and configures the `StableDiffusionFastCompposerPipeline` with evaluation-specific settings

4. **Data Systems**: Uses domain-specific test data structures and the `get_combinations()` function to generate standardized evaluation cases

Sources: [evaluation/single_object/run.py:1-10](), [evaluation/single_object/run.py:14-24]()

## Reproducibility Features

The evaluation system implements several mechanisms to ensure reproducible results:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Seed Setting** | `set_seed(args.seed)` | Ensures deterministic random number generation |
| **Reference Image Selection** | `sorted(glob.glob())[0]` | Deterministic selection of first image in sorted order |
| **Fixed Parameters** | Hardcoded generation parameters | Consistent generation settings across runs |
| **Structured Output** | Systematic filename convention | Traceable correspondence between inputs and outputs |
| **Split Management** | `split="eval"` parameter | Separates evaluation set from training/validation data |

The seed is set immediately after accelerator initialization [evaluation/single_object/run.py:19-21]():

```python
if args.seed is not None:
    set_seed(args.seed)
```

This ensures all random operations (noise initialization, sampling, etc.) produce identical results across runs with the same seed.

Sources: [evaluation/single_object/run.py:19-21](), [evaluation/single_object/run.py:37-43]()

## Evaluation Scope

The current evaluation system focuses on **single-subject generation** as indicated by the `single_object` directory structure. This evaluates:

- **Identity preservation**: How well the generated image preserves the reference subject's visual identity
- **Prompt alignment**: How accurately the generated image follows the text prompt
- **Generation quality**: Overall image quality and realism

While FastComposer's core innovation is multi-subject generation (see [Multi-Subject Examples](#9.2)), the single-subject evaluation provides a controlled baseline for measuring model performance.

For multi-subject evaluation scenarios and examples, refer to the [Examples & Use Cases](#9) section.

Sources: [evaluation/single_object/run.py:1](), [README.md:1-7]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/single_object/run.py](evaluation/single_object/run.py)

</details>



## Purpose and Scope

This page documents how to execute evaluation scripts to assess FastComposer model performance on test datasets. The evaluation system generates images for predefined prompt-subject combinations and saves them in a structured format for subsequent metric computation. For information about configuring model parameters during evaluation, see [Generation Parameters](#5.3). For details on the underlying inference pipeline used during evaluation, see [Inference Pipeline](#5.1).

## Evaluation Workflow Overview

The evaluation system follows a two-phase workflow: **image generation** and **metric computation**. The generation phase produces images for all test cases, and the metric computation phase analyzes these outputs against reference data.

```mermaid
graph LR
    TestData["Test Dataset<br/>(celeba_test_single/)"]
    Combos["get_combinations()<br/>Prompt-subject pairs"]
    Pipeline["convert_model_to_pipeline()<br/>Load model"]
    Generate["Image Generation Loop<br/>For each prompt-subject"]
    Save["Save Outputs<br/>Structured naming"]
    Metrics["single_object_evaluation.py<br/>Compute metrics"]
    Results["Evaluation Results"]
    
    TestData --> Combos
    Combos --> Generate
    Pipeline --> Generate
    Generate --> Save
    Save --> Metrics
    Metrics --> Results
```

Sources: [evaluation/single_object/run.py:1-68](), [README.md:44-50]()

## Evaluation Script Architecture

The evaluation script at [evaluation/single_object/run.py]() orchestrates the image generation process. It integrates several key components to transform test cases into generated images.

```mermaid
graph TB
    subgraph "Evaluation Entry Point"
        Main["main()<br/>evaluation/single_object/run.py:13-68"]
    end
    
    subgraph "Argument Processing"
        Args["parse_args()<br/>fastcomposer/utils.py"]
        Accel["Accelerator<br/>mixed_precision config"]
        Seed["set_seed()<br/>args.seed"]
    end
    
    subgraph "Model Loading"
        Convert["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        Device["accelerator.device"]
        SafetyOff["model.safety_checker = None<br/>line 24"]
    end
    
    subgraph "Test Case Generation"
        GetCombos["get_combinations()<br/>evaluation/single_object/data.py"]
        Token["unique_token = 'img'<br/>line 28"]
        Pairs["prompt_subject_pairs<br/>List of tuples"]
    end
    
    subgraph "Generation Loop"
        Iterate["For case_id, prompt_list, subject"]
        LoadRef["Load reference_image_path<br/>glob *.jpg"]
        CallPipeline["model(prompt, guidance_scale=5.0,<br/>alpha_=0.5, num_inference_steps=50)"]
        SaveImages["Save with naming convention<br/>subject_XXXX_prompt_XXXX_instance_XXXX.jpg"]
    end
    
    Main --> Args
    Main --> Accel
    Main --> Seed
    Main --> Convert
    Convert --> Device
    Convert --> SafetyOff
    Main --> GetCombos
    GetCombos --> Token
    GetCombos --> Pairs
    Pairs --> Iterate
    Iterate --> LoadRef
    Iterate --> CallPipeline
    CallPipeline --> SaveImages
```

Sources: [evaluation/single_object/run.py:1-68]()

### Key Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Argument Parser | `parse_args()` | Loads configuration including model path, dataset path, seed, and output directory |
| Accelerator | `Accelerator(mixed_precision=...)` | Manages device placement and mixed precision (fp16/bf16) |
| Model Converter | `convert_model_to_pipeline(args, device)` | Loads checkpoint and constructs `StableDiffusionFastCompposerPipeline` |
| Test Case Generator | `get_combinations(unique_token, is_fastcomposer=True, split="eval")` | Generates all prompt-subject pairs for evaluation |
| Safety Checker | `model.safety_checker = None` | Disables NSFW filtering for unbiased evaluation |

Sources: [evaluation/single_object/run.py:4-24]()

## Running the Evaluation Script

### Command Structure

The evaluation script is invoked via command line with the following structure:

```bash
python evaluation/single_object/run.py \
    --finetuned_model_path model/fastcomposer/pytorch_model.bin \
    --mixed_precision "fp16" \
    --dataset_name data/celeba_test_single/ \
    --seed 42 \
    --num_images_per_prompt 4 \
    --object_resolution 224 \
    --output_dir OUTPUT_DIR
```

Sources: [README.md:47-47]()

### Required Arguments

| Argument | Type | Description | Example Value |
|----------|------|-------------|---------------|
| `--finetuned_model_path` | String | Path to trained model checkpoint (`pytorch_model.bin`) | `model/fastcomposer/pytorch_model.bin` |
| `--mixed_precision` | String | Precision mode for inference (`fp16`, `bf16`, or `no`) | `"fp16"` |
| `--dataset_name` | String | Path to test dataset directory containing subject folders | `data/celeba_test_single/` |
| `--output_dir` | String | Directory to save generated evaluation images | `OUTPUT_DIR` |

Sources: [README.md:47-47](), [evaluation/single_object/run.py:14-14]()

### Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--seed` | Integer | None | Random seed for reproducible generation |
| `--num_images_per_prompt` | Integer | 1 | Number of images to generate per prompt-subject pair |
| `--object_resolution` | Integer | 224 | Resolution for object extraction from reference images |
| `--start_idx` | Integer | 0 | Starting index for case numbering (for parallel execution) |

Sources: [evaluation/single_object/run.py:21-35]()

## Generation Process Details

### Test Case Structure

The evaluation script processes test cases by iterating through all combinations returned by `get_combinations()`:

```mermaid
graph TB
    GetCombos["get_combinations(unique_token='img',<br/>is_fastcomposer=True, split='eval')"]
    PairsList["List of (prompt_list, subject) tuples"]
    
    subgraph "For each pair"
        CaseID["case_id (enumeration index)"]
        PromptList["prompt_list: List of prompt strings"]
        Subject["subject: String (subject identifier)"]
        
        subgraph "Find reference image"
            GlobPath["glob.glob(dataset_name/subject/*.jpg)"]
            Sorted["sorted() - deterministic selection"]
            FirstImage["[0] - use first image"]
        end
        
        subgraph "For each prompt"
            PromptID["prompt_id (enumeration index)"]
            CallModel["model(prompt, reference_subject_images,<br/>guidance_scale=5.0, alpha_=0.5)"]
            MultiImages["num_images_per_prompt outputs"]
        end
        
        subgraph "For each instance"
            InstanceID["instance_id (0 to num_images-1)"]
            SaveFile["subject_{case_id:04d}_prompt_{prompt_id:04d}_instance_{instance_id:04d}.jpg"]
        end
    end
    
    GetCombos --> PairsList
    PairsList --> CaseID
    PairsList --> PromptList
    PairsList --> Subject
    Subject --> GlobPath
    GlobPath --> Sorted
    Sorted --> FirstImage
    PromptList --> PromptID
    PromptID --> CallModel
    FirstImage --> CallModel
    CallModel --> MultiImages
    MultiImages --> InstanceID
    InstanceID --> SaveFile
```

Sources: [evaluation/single_object/run.py:30-64]()

### Reference Image Loading

The script loads reference images for each subject using a deterministic selection process at [evaluation/single_object/run.py:37-43]():

1. Glob all `.jpg` files in `{dataset_name}/{subject}/` directory
2. Sort paths alphabetically for consistency
3. Select the first image `[0]`
4. Open as RGB PIL Image

This ensures reproducible evaluation across runs.

Sources: [evaluation/single_object/run.py:37-43]()

### Generation Parameters

The evaluation script uses fixed generation parameters at [evaluation/single_object/run.py:46-55]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `height` | 512 | Output image height in pixels |
| `width` | 512 | Output image width in pixels |
| `num_inference_steps` | 50 | Number of denoising steps |
| `guidance_scale` | 5.0 | Classifier-free guidance strength |
| `alpha_` | 0.5 | Subject conditioning strength parameter |
| `num_images_per_prompt` | User-specified | Number of samples per prompt (typically 4) |
| `reference_subject_images` | `[reference_image]` | List containing single reference PIL Image |

These parameters are chosen to balance generation quality and diversity for evaluation purposes.

Sources: [evaluation/single_object/run.py:46-55]()

## Output File Structure

### Naming Convention

Generated images follow a structured naming pattern for easy organization and retrieval:

```
subject_{case_id:04d}_prompt_{prompt_id:04d}_instance_{instance_id:04d}.jpg
```

Where:
- `case_id`: Zero-padded 4-digit case number (adjusted by `start_idx`)
- `prompt_id`: Zero-padded 4-digit prompt index within the case
- `instance_id`: Zero-padded 4-digit instance number (0 to `num_images_per_prompt - 1`)

**Example**: `subject_0042_prompt_0003_instance_0001.jpg` represents:
- Case 42 (43rd subject, accounting for 0-indexing)
- Prompt 3 (4th prompt for that subject)
- Instance 1 (2nd generated image for that prompt)

Sources: [evaluation/single_object/run.py:59-64]()

### Directory Structure

```
OUTPUT_DIR/
├── subject_0000_prompt_0000_instance_0000.jpg
├── subject_0000_prompt_0000_instance_0001.jpg
├── subject_0000_prompt_0000_instance_0002.jpg
├── subject_0000_prompt_0000_instance_0003.jpg
├── subject_0000_prompt_0001_instance_0000.jpg
├── ...
└── subject_NNNN_prompt_MMMM_instance_KKKK.jpg
```

This flat directory structure simplifies metric computation and result analysis.

Sources: [evaluation/single_object/run.py:26-64]()

## Computing Evaluation Metrics

After generating images, metrics are computed using a separate script:

```bash
python evaluation/single_object/single_object_evaluation.py \
    --prediction_folder OUTPUT_DIR \
    --reference_folder data/celeba_test_single/
```

This script compares generated images in `OUTPUT_DIR` against reference images in `data/celeba_test_single/` to compute quality metrics.

Sources: [README.md:49-49]()

### Metric Computation Workflow

```mermaid
graph LR
    PredFolder["--prediction_folder<br/>Generated images"]
    RefFolder["--reference_folder<br/>Reference images"]
    Eval["single_object_evaluation.py"]
    Match["Match generated to reference<br/>by filename parsing"]
    Compute["Compute metrics:<br/>Identity preservation,<br/>Text alignment"]
    Results["Quantitative results"]
    
    PredFolder --> Eval
    RefFolder --> Eval
    Eval --> Match
    Match --> Compute
    Compute --> Results
```

Sources: [README.md:49-49]()

## Parallel Execution

For large-scale evaluations, the script supports parallel execution across multiple processes or machines using the `--start_idx` parameter at [evaluation/single_object/run.py:35]().

### Example: Splitting Across 4 Workers

```bash
# Worker 0: processes cases 0-249
python evaluation/single_object/run.py ... --start_idx 0

# Worker 1: processes cases 250-499  
python evaluation/single_object/run.py ... --start_idx 250

# Worker 2: processes cases 500-749
python evaluation/single_object/run.py ... --start_idx 500

# Worker 3: processes cases 750-999
python evaluation/single_object/run.py ... --start_idx 750
```

Each worker increments `case_id` by `start_idx` when saving files, ensuring unique filenames without collisions.

Sources: [evaluation/single_object/run.py:35-35]()

## Test Dataset Requirements

The evaluation script expects test datasets to follow this directory structure:

```
data/celeba_test_single/
├── subject_001/
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── subject_002/
│   ├── image1.jpg
│   └── ...
└── ...
```

Each subject folder must contain at least one `.jpg` image. The script will use the first image (after sorting) as the reference.

Sources: [evaluation/single_object/run.py:37-43](), [README.md:47-47]()

## Reproducibility

To ensure reproducible evaluation results:

1. **Set seed**: Use `--seed 42` or another fixed value at [evaluation/single_object/run.py:21]()
2. **Fixed parameters**: The script uses fixed generation parameters (guidance_scale=5.0, alpha_=0.5, num_steps=50)
3. **Deterministic reference selection**: Alphabetically sorted glob ensures consistent reference image selection
4. **Disabled safety checker**: `model.safety_checker = None` at [evaluation/single_object/run.py:24]() prevents non-deterministic filtering

Sources: [evaluation/single_object/run.py:19-24]()

## Complete Evaluation Pipeline

Putting it all together, a complete evaluation run consists of:

```mermaid
graph TB
    Prepare["1. Prepare test dataset<br/>data/celeba_test_single/"]
    Download["2. Download trained model<br/>model/fastcomposer/pytorch_model.bin"]
    CreateOut["3. Create output directory<br/>mkdir -p OUTPUT_DIR"]
    RunGen["4. Run generation script<br/>evaluation/single_object/run.py"]
    CheckOut["5. Verify outputs<br/>ls OUTPUT_DIR/*.jpg"]
    RunMetrics["6. Compute metrics<br/>single_object_evaluation.py"]
    Analyze["7. Analyze results"]
    
    Prepare --> Download
    Download --> CreateOut
    CreateOut --> RunGen
    RunGen --> CheckOut
    CheckOut --> RunMetrics
    RunMetrics --> Analyze
```

Sources: [README.md:44-50](), [evaluation/single_object/run.py:1-68]()

---

# Page: Examples & Use Cases

# Examples & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/einstein.jpeg](data/einstein.jpeg)
- [data/newton.jpeg](data/newton.jpeg)
- [figures/multi-subject.png](figures/multi-subject.png)
- [outputs/newton_einstein/output_0.png](outputs/newton_einstein/output_0.png)

</details>



This page provides an overview of practical usage scenarios for FastComposer, demonstrating how to generate personalized multi-subject images using the system. It covers the main use cases, typical workflows, input/output formats, and the different interfaces available for interacting with the model.

**Scope:** This page focuses on concrete examples of using FastComposer for image generation tasks. For detailed single-subject generation examples, see [Single Subject Examples](#9.1). For multi-subject generation examples, see [Multi-Subject Examples](#9.2). For configuration parameters, see [Generation Parameters](#5.3). For detailed interface documentation, see [User Interfaces](#6).

## Overview of Use Cases

FastComposer addresses the following key use cases:

| Use Case | Description | Key Benefit |
|----------|-------------|-------------|
| **Multi-Subject Personalization** | Generate images containing multiple specific individuals with accurate identity preservation | Core capability - no identity blending |
| **Single-Subject Generation** | Create personalized images of a single subject in various contexts | Fast, tuning-free alternative to DreamBooth/LoRA |
| **Style Transfer** | Apply different artistic styles while maintaining subject identity | Flexible conditioning without retraining |
| **Action/Pose Control** | Place subjects in specific poses or actions via text prompts | Natural language control of composition |
| **Scene Composition** | Insert subjects into complex scenes with multiple objects/backgrounds | Cross-attention localization prevents feature mixing |
| **Batch Evaluation** | Systematically test model quality across subject-prompt combinations | Reproducible quality assessment |

**Sources:** [README.md:5-7](), [README.md:44-50]()

## Main Workflows

### Workflow 1: Interactive Exploration via Gradio

```mermaid
graph LR
    subgraph "User Actions"
        U1["Upload reference images<br/>(1-2 subject photos)"]
        U2["Enter text prompt<br/>with &lt;|image|&gt; tokens"]
        U3["Adjust parameters<br/>(guidance_scale, alpha, etc)"]
    end
    
    subgraph "Gradio Interface"
        GR["run_gradio.py<br/>ModelWrapper.inference()"]
        CONV["demo/pipeline.py<br/>convert_model_to_pipeline()"]
    end
    
    subgraph "Pipeline Execution"
        PIPE["StableDiffusionFastComposerPipeline<br/>Delayed conditioning"]
        ENC["Encode: text+image fusion<br/>PostFuseModule"]
        GEN["Generate: UNet denoising<br/>+ VAE decode"]
    end
    
    subgraph "Output"
        OUT["Generated images<br/>512x512 RGB"]
        DISP["Display in browser"]
    end
    
    U1 --> GR
    U2 --> GR
    U3 --> GR
    GR --> CONV
    CONV --> PIPE
    PIPE --> ENC
    ENC --> GEN
    GEN --> OUT
    OUT --> DISP
```

**Sources:** [README.md:30-36](), Diagram 1 (Gradio Demo System), Diagram 4 (User Interface Ecosystem)

### Workflow 2: Production API Integration via Cog

```mermaid
graph TB
    subgraph "Client Application"
        API["HTTP POST request"]
        PARAMS["Parameters:<br/>- prompt: str<br/>- image_paths: List[str]<br/>- alpha_: float<br/>- guidance_scale: float"]
    end
    
    subgraph "Cog Container"
        PRED["predict.py<br/>Predictor.predict()"]
        SETUP["Predictor.setup()<br/>Load pytorch_model.bin"]
        MODEL["FastComposerModel"]
    end
    
    subgraph "Generation Pipeline"
        PROC["Process inputs<br/>PadToSquare, Resize"]
        ENCODE["Text+Image encoding<br/>FastComposerTextEncoder<br/>FastComposerCLIPImageEncoder"]
        DENOISE["Denoising loop<br/>UNet2DConditionModel"]
        DECODE["VAE decode<br/>AutoencoderKL"]
    end
    
    subgraph "Response"
        IMG["Generated image files"]
        JSON["Metadata JSON"]
    end
    
    API --> PRED
    PARAMS --> PRED
    PRED --> SETUP
    SETUP --> MODEL
    MODEL --> PROC
    PROC --> ENCODE
    ENCODE --> DENOISE
    DENOISE --> DECODE
    DECODE --> IMG
    IMG --> JSON
```

**Sources:** [README.md:1](), Diagram 4 (Cog Prediction System), Diagram 6 (Production Deployment)

### Workflow 3: Batch Inference for Evaluation

```mermaid
graph LR
    subgraph "Input Specification"
        DATASET["Dataset folder<br/>data/celeba_test_single/"]
        COMBOS["get_combinations()<br/>single_object/run.py"]
        METADATA["JSON metadata files<br/>celeba_test_single.json"]
    end
    
    subgraph "Generation Loop"
        SCRIPT["evaluation/single_object/run.py"]
        PIPELINE["convert_model_to_pipeline()"]
        GEN["Generate multiple images<br/>per prompt-subject pair"]
    end
    
    subgraph "Outputs"
        IMGS["Generated images<br/>OUTPUT_DIR/*.jpg"]
        METRICS["Evaluation metrics<br/>single_object_evaluation.py"]
    end
    
    DATASET --> COMBOS
    METADATA --> COMBOS
    COMBOS --> SCRIPT
    SCRIPT --> PIPELINE
    PIPELINE --> GEN
    GEN --> IMGS
    IMGS --> METRICS
```

**Sources:** [README.md:44-50](), Diagram 3 (Evaluation System), Diagram 4 (Evaluation System)

## Input Formats

### Text Prompts with Special Tokens

FastComposer uses special `<|image|>` tokens to mark where subject identities should be inserted:

| Pattern | Description | Example |
|---------|-------------|---------|
| Single token | One subject | `"a photo of <|image|> person"` |
| Multiple tokens | Multiple subjects | `"<|image|> and <|image|> sitting together"` |
| Ordered positioning | Token order matters | First `<|image|>` → first reference image |

**Code Reference:** The tokenizer handles special tokens in [fastcomposer/model.py]() via `CLIPTokenizer` with custom token handling.

**Sources:** README.md context, Diagram 2 (Preprocessing Layer)

### Reference Images

Reference images must be processed through the image encoder:

```python
# Image preprocessing pipeline (conceptual, not actual code)
# Implemented in: data.py, PadToSquare transform

Input: Raw image (any size, RGB)
  ↓
PadToSquare (make square with padding)
  ↓
Resize to 224x224 (CLIP ViT-L/14 input size)
  ↓
Normalize (CLIP preprocessing)
  ↓
FastComposerCLIPImageEncoder
  ↓
Output: Image embeddings (768-dim features)
```

**Sources:** Diagram 2 (Preprocessing Layer), [fastcomposer/data.py]()

### Configuration Parameters

Common parameters for generation:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `prompt` | str | - | Text prompt with `<|image|>` tokens |
| `alpha_` | float | 0.7 | Weight for image conditioning vs text |
| `guidance_scale` | float | 5.0 | Classifier-free guidance strength |
| `num_inference_steps` | int | 50 | Number of denoising steps |
| `start_merge_step` | int | 15 | When to enable full text+image conditioning |
| `num_images_per_prompt` | int | 1 | Batch size for generation |
| `seed` | int | - | Random seed for reproducibility |

**Sources:** [README.md:35](), Diagram 3 (Inference Workflow), [fastcomposer/pipeline.py]()

## Usage Patterns by Interface

### Pattern A: Gradio Web Demo

**Launch command:**
```bash
python demo/run_gradio.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16"
```

**User interaction flow:**
1. Open browser to `http://localhost:8080`
2. Upload 1-2 reference images using file upload widget
3. Type prompt in text box (e.g., `"a photo of <|image|> person wearing a hat"`)
4. Adjust sliders for `alpha`, `guidance_scale`, `num_steps`
5. Click "Generate" button
6. View generated images in output gallery

**Key files:**
- [demo/run_gradio.py]() - Main Gradio app entry point
- [demo/pipeline.py]() - Model loading and pipeline conversion

**Sources:** [README.md:30-36](), [scripts/run_gradio.sh]()

### Pattern B: Command-Line Batch Inference

**Launch command:**
```bash
bash scripts/run_inference.sh
```

**Internal process:**
1. Script sets CUDA environment variables
2. Calls [fastcomposer/inference.py]() with parameters
3. Loads model from checkpoint via [fastcomposer/utils.py:parse_args()]()
4. Iterates through prompt-image combinations
5. Saves outputs to `outputs/` directory

**Output structure:**
```
outputs/
├── sample_001.png
├── sample_002.png
├── sample_003.png
└── metadata.json
```

**Sources:** [README.md:39-42](), [scripts/run_inference.sh](), Diagram 3 (Inference Execution)

### Pattern C: Evaluation on Test Sets

**Launch command:**
```bash
python evaluation/single_object/run.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16" \
  --dataset_name data/celeba_test_single/ \
  --seed 42 \
  --num_images_per_prompt 4 \
  --output_dir outputs/evaluation/
```

**Process:**
1. [evaluation/single_object/run.py]() loads test dataset
2. `get_combinations()` generates all prompt-subject pairs
3. For each combination, generate `num_images_per_prompt` images
4. Save with structured naming: `{subject_id}_{prompt_id}_{sample_num}.jpg`
5. Run metrics: `python evaluation/single_object/single_object_evaluation.py`

**Metrics computed:**
- CLIP-T (text-image similarity)
- CLIP-I (reference-generated similarity)
- FID (distribution quality)
- Identity preservation scores

**Sources:** [README.md:44-50](), Diagram 3 (Evaluation Workflow)

### Pattern D: Programmatic API via Cog

**Cog prediction input format:**
```json
{
  "input": {
    "prompt": "a photo of <|image|> person and <|image|> person at the beach",
    "image_paths": ["subject1.jpg", "subject2.jpg"],
    "alpha_": 0.7,
    "guidance_scale": 5.0,
    "num_inference_steps": 50,
    "start_merge_step": 15,
    "seed": 42
  }
}
```

**Container configuration:**
- Defined in [cog.yaml]() 
- GPU: CUDA 11.6
- Python 3.10
- Pre-loaded model in `Predictor.setup()`

**Output format:**
```json
{
  "output": [
    "https://.../output_0.png",
    "https://.../output_1.png"
  ]
}
```

**Sources:** [predict.py](), [cog.yaml](), Diagram 6 (Production Deployment)

## Example Use Case: Multi-Subject Portrait

### Scenario
Generate an image of two specific people (Alice and Bob) having coffee together.

### Inputs
- **Reference Image 1:** `alice_portrait.jpg` (headshot of Alice)
- **Reference Image 2:** `bob_portrait.jpg` (headshot of Bob)
- **Prompt:** `"<|image|> and <|image|> having coffee at a cafe, sitting at a table, smiling, natural lighting"`

### Code Entities Involved

```mermaid
graph TB
    subgraph "Input Processing"
        IMG1["alice_portrait.jpg"]
        IMG2["bob_portrait.jpg"]
        PROMPT["Text prompt with 2 tokens"]
        TRANS["data.py<br/>PadToSquare<br/>Resize(224)"]
    end
    
    subgraph "Encoding"
        IMGENC["FastComposerCLIPImageEncoder<br/>model.py:300-400"]
        TXTENC["FastComposerTextEncoder<br/>model.py:200-300"]
        POSTFUSE["FastComposerPostfuseModule<br/>model.py:500-600"]
    end
    
    subgraph "Generation"
        SCHED["DDIMScheduler<br/>num_steps=50"]
        UNET["UNet2DConditionModel<br/>Cross-attention layers"]
        MERGE["start_merge_step=15<br/>Delayed conditioning"]
        VAE["AutoencoderKL.decode()"]
    end
    
    subgraph "Output"
        OUT["output.png<br/>512x512 RGB<br/>Alice & Bob at cafe"]
    end
    
    IMG1 --> TRANS
    IMG2 --> TRANS
    TRANS --> IMGENC
    PROMPT --> TXTENC
    IMGENC --> POSTFUSE
    TXTENC --> POSTFUSE
    POSTFUSE --> SCHED
    SCHED --> UNET
    UNET --> MERGE
    MERGE --> VAE
    VAE --> OUT
```

### Key Mechanism: Delayed Conditioning

The generation process uses a two-phase approach implemented in [demo/pipeline.py]():

**Phase 1 (Steps 0-14):** Text-only conditioning
- Establishes overall scene layout and composition
- `start_merge_step = 15` controls the transition point

**Phase 2 (Steps 15-49):** Full text+image conditioning
- Incorporates subject identities from reference images
- `alpha_ = 0.7` controls the weight of image features

This prevents identity blending between subjects.

**Sources:** [fastcomposer/pipeline.py](), Diagram 3 (Training vs Inference Workflows), Diagram 5 (PostFuse Module)

## Example Use Case: Single Subject with Style Transfer

### Scenario
Generate an artistic portrait of Einstein in various painting styles.

### Inputs
- **Reference Image:** `data/einstein.jpeg` (provided sample)
- **Prompts:**
  - `"<|image|> person in the style of Van Gogh, oil painting"`
  - `"<|image|> person in watercolor style, soft colors"`
  - `"<|image|> person as a comic book character, bold lines"`

### Expected Outputs
Three 512x512 images maintaining Einstein's identity while applying different artistic styles.

### Parameters Tuning

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `alpha_` | 0.8 | Higher weight for identity preservation |
| `guidance_scale` | 7.0 | Stronger adherence to text prompt for style |
| `num_inference_steps` | 50 | Standard quality |
| `start_merge_step` | 10 | Earlier identity injection for portraits |

**Sources:** [data/einstein.jpeg](), [evaluation/single_object/run.py]()

## Common Patterns and Tips

### Pattern: Balanced Multi-Subject Generation

For best results with multiple subjects:
1. Use high-quality, well-lit reference images
2. Keep subjects roughly the same distance from camera
3. Use clear positional language: `"<|image|> on the left and <|image|> on the right"`
4. Set `alpha_` between 0.6-0.8 (higher = stronger identity)
5. Use `guidance_scale` 5.0-7.0 for good text adherence

### Pattern: Background Replacement

To change only the background while preserving subject:
```
Prompt: "<|image|> person standing in [new location], photorealistic"
Alpha: 0.75 (strong identity preservation)
Guidance scale: 6.0
```

### Pattern: Reproducible Generation

For reproducible results:
```bash
python demo/run_gradio.py --seed 42
```

Or via API:
```python
# In predict.py Predictor.predict()
generator = torch.Generator(device="cuda").manual_seed(seed)
```

**Sources:** [fastcomposer/inference.py](), [predict.py](), [demo/pipeline.py]()

## Supported vs. Unsupported Use Cases

### ✅ Supported

- 1-2 subjects per image (tested configuration)
- Human subjects (trained on FFHQ dataset)
- 512x512 output resolution
- Natural language prompts
- Various artistic styles
- Different poses, actions, contexts
- Batch generation for evaluation

### ❌ Currently Unsupported/Untested

- More than 2 subjects (may cause identity blending)
- Non-human subjects (animals, objects)
- Resolutions other than 512x512
- Real-time video generation
- Fine-grained attribute editing (e.g., "make smile wider")
- 3D/multi-view consistency

**Sources:** [README.md:5-7](), [fastcomposer/data.py]() (FFHQ training data), Diagram 2 (Training Data)

## Next Steps

- For concrete single-subject examples with reference images and outputs, see [Single Subject Examples](#9.1)
- For concrete multi-subject examples demonstrating the core capability, see [Multi-Subject Examples](#9.2)
- For detailed parameter effects and tuning guidance, see [Generation Parameters](#5.3)
- For setting up the Gradio demo, see [Gradio Web Demo](#6.1)
- For production API deployment, see [Cog API Interface](#6.2)

**Sources:** [README.md]() (entire file), All architecture diagrams provided in context

---

# Page: Single Subject Examples

# Single Subject Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/einstein.jpeg](data/einstein.jpeg)
- [data/newton.jpeg](data/newton.jpeg)

</details>



## Purpose and Scope

This page demonstrates how to generate personalized images using FastComposer with a single reference subject. Single-subject generation is the simplest use case where one person's identity from a reference image is incorporated into a generated image based on a text prompt. 

For multi-subject generation (FastComposer's core innovation), see [Multi-Subject Examples](#9.2). For detailed configuration parameters, see [Generation Parameters](#5.3). For information on running batch inference, see [Running Inference](#5.2).

**Sources:** [README.md:1-88]()

---

## Single Subject Generation Overview

Single-subject generation in FastComposer involves providing:
1. **One reference image** of the subject whose identity should be preserved
2. **A text prompt** containing the special `<|image|>` token as a placeholder for the subject
3. **Generation parameters** controlling image quality and identity preservation

The system extracts visual features from the reference image using the CLIP image encoder, then fuses these features with the text embeddings at the position of the `<|image|>` token. The delayed conditioning mechanism ensures both identity preservation and editability.

### Single Subject Data Flow

```mermaid
graph TD
    REF["Reference Image<br/>(e.g., person.jpg)"]
    PROMPT["Text Prompt<br/>(&lt;|image|&gt; in a park)"]
    
    subgraph "Preprocessing"
        IMG_LOAD["Load & Transform<br/>PadToSquare, Resize(224)"]
        TOK["CLIPTokenizer<br/>Replace &lt;|image|&gt; with<br/>special token (49408)"]
    end
    
    subgraph "Encoding Phase"
        IMG_ENC["FastComposerCLIPImageEncoder<br/>CLIP ViT-L/14<br/>Extract features"]
        TXT_ENC["FastComposerTextEncoder<br/>CLIP text encoder<br/>Fuse at token position"]
        POSTFUSE["PostFuseModule<br/>MLP fusion"]
    end
    
    subgraph "Generation Phase"
        DELAY["Delayed Conditioning<br/>Steps 0-alpha: text-only<br/>Steps alpha-T: text+image"]
        UNET["UNet Denoising<br/>Cross-attention"]
        VAE["VAE Decoder<br/>Latent to RGB"]
    end
    
    OUTPUT["Generated Image<br/>512x512 RGB"]
    
    REF --> IMG_LOAD
    PROMPT --> TOK
    
    IMG_LOAD --> IMG_ENC
    TOK --> TXT_ENC
    
    IMG_ENC --> POSTFUSE
    TXT_ENC --> POSTFUSE
    
    POSTFUSE --> DELAY
    DELAY --> UNET
    UNET --> VAE
    VAE --> OUTPUT
```

**Sources:** [README.md:1-88](), System Architecture Diagrams (Diagram 2)

---

## Running Single Subject Inference

### Command Line Interface

The simplest way to generate single-subject images is using the inference script:

```bash
bash scripts/run_inference.sh
```

This shell script internally calls the Python inference module with appropriate parameters. For single-subject generation, the script should be configured to provide one reference image path.

**Sources:** [README.md:39-42]()

### Gradio Web Interface

For interactive experimentation, use the Gradio demo:

```bash
python demo/run_gradio.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16"
```

The Gradio interface allows:
- Uploading a single reference image
- Entering a text prompt with `<|image|>` placeholder
- Adjusting generation parameters in real-time
- Previewing generated results immediately

**Sources:** [README.md:30-36]()

### Programmatic Usage via Cog API

For production deployments, the Cog predictor interface accepts:

```python
# Cog API input structure (single subject)
{
  "prompt": "a photo of <|image|> at the beach",
  "image1": <Path to reference image>,
  "image2": None,  # Not used for single subject
  "image3": None,
  "guidance_scale": 5.0,
  "num_steps": 50,
  "alpha": 0.7,
  "seed": 42
}
```

**Sources:** System Architecture Diagrams (Diagram 4, Diagram 6)

---

## Single Subject Workflow Diagram

```mermaid
graph TB
    subgraph "User Inputs"
        USER_IMG["Reference Image<br/>person1.jpg<br/>(JPEG/PNG)"]
        USER_PROMPT["Text Prompt<br/>'a photo of &lt;|image|&gt;<br/>playing guitar'"]
        USER_PARAMS["Generation Params<br/>--num_steps 50<br/>--guidance_scale 5.0<br/>--alpha 0.7"]
    end
    
    subgraph "Pipeline Initialization"
        LOAD_CKPT["Load Model Checkpoint<br/>pytorch_model.bin<br/>from HuggingFace or local"]
        CONVERT["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        PIPELINE["StableDiffusionFastCompposerPipeline<br/>Ready for generation"]
    end
    
    subgraph "Image Encoding"
        PREPROCESS["Image Preprocessing<br/>PadToSquare<br/>Resize(224, 224)<br/>Normalize"]
        CLIP_IMG["CLIP Image Encoder<br/>Extract embeddings<br/>Shape: [1, 257, 1024]"]
    end
    
    subgraph "Text Processing"
        TOKENIZE["Tokenize Prompt<br/>Map &lt;|image|&gt; to<br/>token_id 49408"]
        CLIP_TXT["CLIP Text Encoder<br/>Process tokens<br/>Inject image features"]
    end
    
    subgraph "Denoising Process"
        INIT_NOISE["Initialize Latent<br/>Random noise<br/>Shape: [1, 4, 64, 64]"]
        SCHEDULER["LMSDiscreteScheduler<br/>Define timesteps"]
        
        STEP_LOOP["For each denoising step"]
        CHECK_ALPHA["Check step < start_merge_step?"]
        COND_TEXT["Use text-only conditioning<br/>(No image features)"]
        COND_FULL["Use full text+image conditioning<br/>(With image features)"]
        
        DENOISE["UNet Denoising Step<br/>Cross-attention with<br/>text/image embeddings"]
    end
    
    subgraph "Output Generation"
        VAE_DEC["VAE Decode<br/>Latent to pixel space"]
        POST_PROC["Post-processing<br/>Denormalize, Clamp<br/>Convert to PIL Image"]
        SAVE["Save Image<br/>outputs/*.png"]
    end
    
    USER_IMG --> PREPROCESS
    USER_PROMPT --> TOKENIZE
    USER_PARAMS --> PIPELINE
    
    LOAD_CKPT --> CONVERT
    CONVERT --> PIPELINE
    
    PREPROCESS --> CLIP_IMG
    TOKENIZE --> CLIP_TXT
    CLIP_IMG --> CLIP_TXT
    
    CLIP_TXT --> INIT_NOISE
    PIPELINE --> SCHEDULER
    SCHEDULER --> STEP_LOOP
    INIT_NOISE --> STEP_LOOP
    
    STEP_LOOP --> CHECK_ALPHA
    CHECK_ALPHA -->|"Yes (early steps)"| COND_TEXT
    CHECK_ALPHA -->|"No (later steps)"| COND_FULL
    COND_TEXT --> DENOISE
    COND_FULL --> DENOISE
    DENOISE --> STEP_LOOP
    
    STEP_LOOP --> VAE_DEC
    VAE_DEC --> POST_PROC
    POST_PROC --> SAVE
```

**Sources:** System Architecture Diagrams (Diagram 2, Diagram 3), [README.md:39-42]()

---

## Example Prompts and Token Syntax

### Basic Prompt Structure

For single-subject generation, the prompt must contain exactly one `<|image|>` token:

| Prompt Template | Description |
|----------------|-------------|
| `a photo of <|image|>` | Basic subject in default context |
| `<|image|> wearing a red hat` | Subject with specific attribute |
| `<|image|> in a park during sunset` | Subject in specific location and time |
| `portrait of <|image|>, oil painting style` | Stylized rendering |
| `<|image|> as a superhero` | Subject in fictional context |

### Token Replacement Mechanism

When the prompt is processed:

1. The `CLIPTokenizer` maps `<|image|>` to a special token ID (typically 49408)
2. The `FastComposerTextEncoder` identifies this token position
3. At that position, visual features from the reference image are injected
4. The `PostFuseModule` performs additional fusion of text and image features

```mermaid
graph LR
    PROMPT["Prompt Text:<br/>'a photo of &lt;|image|&gt; smiling'"]
    TOKEN["Token IDs:<br/>[49406, 320, 1125, 539,<br/>49408, 9152, 49407]"]
    POS["Special Token Position:<br/>index = 4"]
    INJECT["Inject Image Features<br/>at position 4"]
    FUSED["Fused Embeddings<br/>Text + Image @ pos 4"]
    
    PROMPT --> TOKEN
    TOKEN --> POS
    POS --> INJECT
    INJECT --> FUSED
```

**Sources:** System Architecture Diagrams (Diagram 2), [README.md:1-88]()

---

## Example Single Subject Scenarios

### Scenario 1: Portrait with Style Transfer

**Reference Image:** Professional headshot of a person  
**Prompt:** `a portrait of <|image|>, impressionist painting style`  
**Parameters:**
- `guidance_scale`: 5.0 (balance between prompt and identity)
- `num_steps`: 50 (standard quality)
- `alpha`: 0.7 (merge conditioning at 70% of denoising)

**Expected Output:** The generated image preserves facial identity while applying impressionist artistic style.

### Scenario 2: Subject in New Context

**Reference Image:** Casual photo of a person  
**Prompt:** `<|image|> giving a presentation at a conference`  
**Parameters:**
- `guidance_scale`: 6.0 (stronger prompt adherence)
- `num_steps`: 50
- `alpha`: 0.6 (earlier merge for stronger identity)

**Expected Output:** The person appears in professional conference setting while maintaining their facial features.

### Scenario 3: Subject with Accessories

**Reference Image:** Face image without glasses  
**Prompt:** `<|image|> wearing sunglasses at the beach`  
**Parameters:**
- `guidance_scale`: 5.5
- `num_steps`: 50
- `alpha`: 0.7

**Expected Output:** The person with sunglasses in beach setting, combining new attributes with original identity.

### Parameter Effects on Single Subject Generation

| Parameter | Low Value | High Value | Effect on Single Subject |
|-----------|-----------|------------|--------------------------|
| `guidance_scale` | 3.0-4.0 | 7.0-10.0 | Controls balance between prompt creativity and image quality |
| `alpha` | 0.5-0.6 | 0.8-0.9 | Lower = stronger identity, Higher = more editability |
| `num_steps` | 30-40 | 50-100 | More steps = finer details but slower generation |
| `seed` | Any integer | Same seed | Reproducibility of random variations |

**Sources:** System Architecture Diagrams (Diagram 3), [README.md:39-42]()

---

## Single Subject Evaluation

FastComposer includes an evaluation pipeline specifically for single-subject generation quality assessment.

### Running Single Subject Evaluation

```bash
python evaluation/single_object/run.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16" \
  --dataset_name data/celeba_test_single/ \
  --seed 42 \
  --num_images_per_prompt 4 \
  --object_resolution 224 \
  --output_dir OUTPUT_DIR
```

### Evaluation Script Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `--dataset_name` | Path to test dataset with reference images | `data/celeba_test_single/` |
| `--num_images_per_prompt` | Generate multiple variations per subject | 4 |
| `--object_resolution` | Resolution for reference image processing | 224 |
| `--output_dir` | Directory to save generated evaluation images | Custom path |
| `--seed` | Random seed for reproducible evaluation | 42 |

### Computing Evaluation Metrics

After generating images, compute quality metrics:

```bash
python evaluation/single_object/single_object_evaluation.py \
  --prediction_folder OUTPUT_DIR \
  --reference_folder data/celeba_test_single/
```

This script calculates:
- **Face similarity scores** (identity preservation)
- **CLIP similarity scores** (prompt adherence)
- **Image quality metrics** (FID, IS)

**Sources:** [README.md:44-50]()

---

## Single Subject Evaluation Workflow

```mermaid
graph TB
    subgraph "Test Dataset Structure"
        DATASET["data/celeba_test_single/"]
        IMGS["Reference Images<br/>person1.jpg, person2.jpg, ..."]
        META["Metadata<br/>Prompt templates<br/>Subject annotations"]
    end
    
    subgraph "Evaluation Execution"
        RUN_SCRIPT["evaluation/single_object/run.py"]
        GET_COMBOS["get_combinations()<br/>Create test pairs<br/>(subject, prompt)"]
        GEN_LOOP["For each combination:<br/>Generate images"]
        SAVE_OUTPUT["Save to output_dir<br/>Organized by subject"]
    end
    
    subgraph "Generated Outputs"
        OUT_DIR["OUTPUT_DIR/"]
        OUT_IMGS["subject1_prompt1_0.png<br/>subject1_prompt1_1.png<br/>subject2_prompt1_0.png<br/>..."]
    end
    
    subgraph "Metric Computation"
        EVAL_SCRIPT["single_object_evaluation.py"]
        FACE_SIM["Face Similarity<br/>FaceNet embeddings<br/>Compare with reference"]
        CLIP_SIM["CLIP Similarity<br/>Image-text alignment<br/>Prompt adherence"]
        QUALITY["Image Quality<br/>FID, Inception Score"]
        REPORT["Evaluation Report<br/>Mean scores<br/>Per-subject breakdown"]
    end
    
    DATASET --> IMGS
    DATASET --> META
    
    IMGS --> RUN_SCRIPT
    META --> GET_COMBOS
    GET_COMBOS --> GEN_LOOP
    RUN_SCRIPT --> GEN_LOOP
    GEN_LOOP --> SAVE_OUTPUT
    SAVE_OUTPUT --> OUT_DIR
    OUT_DIR --> OUT_IMGS
    
    OUT_IMGS --> EVAL_SCRIPT
    IMGS --> EVAL_SCRIPT
    
    EVAL_SCRIPT --> FACE_SIM
    EVAL_SCRIPT --> CLIP_SIM
    EVAL_SCRIPT --> QUALITY
    
    FACE_SIM --> REPORT
    CLIP_SIM --> REPORT
    QUALITY --> REPORT
```

**Sources:** [README.md:44-50](), System Architecture Diagrams (Diagram 4)

---

## Comparison: Single vs Multi-Subject

While this page focuses on single-subject examples, it's helpful to understand key differences from multi-subject generation:

| Aspect | Single Subject | Multi-Subject (see [9.2](#9.2)) |
|--------|---------------|----------------------------------|
| Token count | One `<|image|>` token | Multiple `<|image|>` tokens |
| Reference images | 1 image | 2-5 images typically |
| Identity blending | Not a concern | Requires localization supervision |
| Complexity | Simpler conditioning | More complex cross-attention |
| Use case | Individual portraits, style transfer | Group photos, interactions |
| Processing time | Faster | Slightly slower |

### Single Subject Code Path

The key distinction in code flow for single subject generation:

1. Only one image is passed through `FastComposerCLIPImageEncoder`
2. Only one position in the text embedding sequence receives image features
3. The `PostFuseModule` processes a single image-text fusion
4. Cross-attention maps have only one subject to localize (no blending risk)

**Sources:** System Architecture Diagrams (Diagram 1, Diagram 5)

---

## Common Single Subject Use Cases

### Use Case 1: Personal Avatar Generation

**Goal:** Generate avatar images in various styles  
**Setup:**
- Reference: Clear face photo
- Prompts: Different artistic styles (anime, cartoon, realistic portrait)
- Parameters: `alpha=0.6` for strong identity preservation

### Use Case 2: Virtual Try-On

**Goal:** Visualize person wearing different outfits  
**Setup:**
- Reference: Full body or upper body photo
- Prompts: Descriptions of clothing items
- Parameters: `guidance_scale=6.0` for accurate clothing rendering

### Use Case 3: Professional Headshots

**Goal:** Generate professional photos from casual images  
**Setup:**
- Reference: Any face photo
- Prompts: Professional contexts (suit, office background)
- Parameters: `num_steps=100` for high quality

### Use Case 4: Historical/Fictional Contexts

**Goal:** Place person in different time periods or fictional settings  
**Setup:**
- Reference: Modern photo
- Prompts: Historical or fantasy contexts
- Parameters: `alpha=0.7` to balance identity and context

### Recommended Parameter Ranges by Use Case

```mermaid
graph TB
    subgraph "Identity-Critical Use Cases"
        UC1["Avatar Generation<br/>Personal Branding"]
        P1["alpha: 0.5-0.6<br/>guidance_scale: 5.0<br/>num_steps: 50+"]
    end
    
    subgraph "Context-Heavy Use Cases"
        UC2["Historical Scenes<br/>Fictional Settings"]
        P2["alpha: 0.7-0.8<br/>guidance_scale: 6.0-7.0<br/>num_steps: 50"]
    end
    
    subgraph "Balanced Use Cases"
        UC3["Professional Photos<br/>Lifestyle Images"]
        P3["alpha: 0.6-0.7<br/>guidance_scale: 5.0-6.0<br/>num_steps: 50"]
    end
    
    UC1 --> P1
    UC2 --> P2
    UC3 --> P3
```

**Sources:** [README.md:1-88](), System Architecture Diagrams (Diagram 3)

---

## Troubleshooting Single Subject Generation

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Identity loss | Generated face doesn't match reference | Lower `alpha` value (e.g., 0.5-0.6) |
| Over-fitting | Subject appears exactly as reference, ignoring prompt | Raise `alpha` value (e.g., 0.8) |
| Poor image quality | Artifacts, blurriness | Increase `num_steps` to 100 |
| Prompt not followed | Generated image ignores text description | Increase `guidance_scale` to 7.0-8.0 |
| Reference image issues | Model fails to extract features | Ensure image is 224x224+ and contains clear face |

### Image Requirements for Reference

For optimal results, reference images should:

- **Resolution:** At least 224x224 pixels (higher is better)
- **Face visibility:** Clear, unobstructed face
- **Lighting:** Well-lit, not overexposed or underexposed
- **Format:** JPEG or PNG
- **Orientation:** Upright, properly oriented

The preprocessing pipeline handles:
- Padding to square aspect ratio
- Resizing to 224x224 for CLIP encoder
- Normalization for model input

**Sources:** System Architecture Diagrams (Diagram 2), [README.md:1-88]()

---

## Example Code Integration

For integrating single-subject generation into custom applications:

### Pipeline Loading and Configuration

```python
# Conceptual usage (not executable code)
# See demo/pipeline.py and demo/run_gradio.py for actual implementation

# Load the model
model_path = "model/fastcomposer/pytorch_model.bin"
pipeline = convert_model_to_pipeline(model_path)

# Prepare single subject inputs
reference_image = load_and_preprocess("person1.jpg")
prompt = "a photo of <|image|> in a garden"

# Configure generation parameters for single subject
params = {
    "prompt": prompt,
    "image_objects": [reference_image],  # Single element list
    "num_inference_steps": 50,
    "guidance_scale": 5.0,
    "alpha": 0.7,  # Delayed conditioning merge point
    "seed": 42
}

# Generate image
output_image = pipeline.generate(**params)
```

### Key Classes and Functions

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `convert_model_to_pipeline()` | [demo/pipeline.py]() | Converts checkpoint to pipeline |
| `StableDiffusionFastCompposerPipeline` | [demo/pipeline.py]() | Main generation pipeline |
| `FastComposerCLIPImageEncoder` | [fastcomposer/model.py]() | Extracts image features |
| `FastComposerTextEncoder` | [fastcomposer/model.py]() | Fuses text and image embeddings |
| `ModelWrapper.inference()` | [demo/run_gradio.py]() | Gradio interface method |

**Sources:** System Architecture Diagrams (Diagram 1, Diagram 5, Diagram 6), [README.md:30-42]()

---

## Performance Characteristics

### Single Subject Generation Performance

| Metric | Value | Notes |
|--------|-------|-------|
| Generation time | ~5-10 seconds | On single GPU (V100/A100) |
| Memory usage | ~8-12 GB | With fp16 mixed precision |
| Input processing | <1 second | Image encoding and tokenization |
| Fine-tuning required | **0** | Tuning-free inference |
| Model loading | ~10-20 seconds | One-time initialization |

### Speedup Compared to Fine-Tuning Methods

FastComposer achieves **300x-2500x speedup** compared to traditional subject-driven methods that require per-subject fine-tuning (e.g., DreamBooth, Textual Inversion).

**Comparison:**
- **Traditional methods:** 5-30 minutes fine-tuning per subject + inference time
- **FastComposer:** Only forward passes (~5-10 seconds total)

**Sources:** [README.md:1-88]()

---

## Summary

Single-subject generation with FastComposer provides:

1. **Tuning-free personalization** - No per-subject fine-tuning required
2. **Fast inference** - Generate in seconds, not minutes
3. **Identity preservation** - Configurable via `alpha` parameter
4. **Flexible contexts** - Place subjects in any scene described by text
5. **Multiple interfaces** - Command-line, Gradio demo, or Cog API

For more complex scenarios involving multiple subjects in one image, see [Multi-Subject Examples](#9.2). For detailed parameter tuning guidance, see [Generation Parameters](#5.3).

**Sources:** [README.md:1-88](), System Architecture Diagrams (All diagrams)

---

# Page: Multi-Subject Examples

# Multi-Subject Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/newton_einstein/einstein/0.png](data/newton_einstein/einstein/0.png)
- [data/newton_einstein/newton/0.png](data/newton_einstein/newton/0.png)
- [figures/multi-subject.png](figures/multi-subject.png)
- [outputs/newton_einstein/output_0.png](outputs/newton_einstein/output_0.png)

</details>



## Purpose and Scope

This page demonstrates FastComposer's core capability: generating images with multiple distinct subjects while preserving their individual identities. Multi-subject generation is FastComposer's key innovation, achieved through cross-attention localization supervision during training and delayed conditioning during inference.

For single-subject examples, see [Single Subject Examples](#9.1). For detailed parameter explanations, see [Generation Parameters](#5.3). For the underlying technical architecture, see [Core Architecture](#3).

---

## Multi-Subject Prompt Structure

Multi-subject prompts use multiple `<|image|>` placeholder tokens, each corresponding to a different reference subject image. The position of each token in the prompt determines where that subject appears conceptually in the generated image.

### Prompt Format

```
"a <|image|> and a <|image|> [description of scene/action/style]"
```

### Example Prompts

| Scenario | Prompt Template | Number of Subjects |
|----------|----------------|-------------------|
| Two people portrait | `"a <|image|> and a <|image|> sitting on a bench"` | 2 |
| Group scene | `"a <|image|>, a <|image|>, and a <|image|> at a party"` | 3 |
| Action scene | `"a <|image|> teaching a <|image|> how to paint"` | 2 |
| Stylized portrait | `"a <|image|> and a <|image|> in Van Gogh style"` | 2 |

**Sources:** [README.md:1-7](), [figures/multi-subject.png:1-4]()

---

## Running Multi-Subject Generation

### Command Line Inference

```bash
# Example with two subjects
python fastcomposer/inference.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --prompt "a <|image|> and a <|image|> at a beach" \
  --image_path subject1.jpg subject2.jpg \
  --start_merge_step 10 \
  --guidance_scale 5.0 \
  --num_inference_steps 50 \
  --output_dir outputs/two_subjects/
```

The `--image_path` argument accepts multiple images in the same order as the `<|image|>` tokens appear in the prompt.

**Sources:** [scripts/run_inference.sh:1-42]()

### Gradio Demo Interface

The Gradio demo provides an interactive way to experiment with multi-subject generation:

```bash
python demo/run_gradio.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16"
```

In the web interface:
1. Upload multiple reference images (up to 4 subjects)
2. Enter a prompt with corresponding `<|image|>` tokens
3. Adjust `start_merge_step` (recommended: 10-15 for multi-subject)
4. Generate images

**Sources:** [README.md:30-36](), [demo/run_gradio.py:1-50]()

---

## Multi-Subject Data Flow

```mermaid
graph TB
    subgraph "Input Processing"
        P["Prompt with multiple &lt;|image&gt; tokens<br/>Example: 'a &lt;|image&gt; and a &lt;|image&gt; at beach'"]
        I1["Reference Image 1<br/>subject1.jpg"]
        I2["Reference Image 2<br/>subject2.jpg"]
        IN["Reference Image N<br/>subjectN.jpg"]
    end
    
    subgraph "Encoding Layer"
        TOK["CLIPTokenizer<br/>Identifies &lt;|image&gt; token positions"]
        TENC["FastComposerTextEncoder<br/>Processes text tokens"]
        IENC["FastComposerCLIPImageEncoder<br/>Extracts subject features"]
    end
    
    subgraph "Feature Fusion"
        EMB1["Subject Embedding 1"]
        EMB2["Subject Embedding 2"]
        EMBN["Subject Embedding N"]
        PF["FastComposerPostfuseModule<br/>Fuses text + image embeddings<br/>at token positions"]
    end
    
    subgraph "Generation with Localization"
        UNET["UNet2DConditionModel<br/>Cross-attention layers"]
        LOC["Cross-Attention Maps<br/>Separate attention for each subject"]
        VAE["VAE Decoder"]
    end
    
    subgraph "Output"
        OUT["Generated Image<br/>Multiple distinct subjects"]
    end
    
    P --> TOK
    I1 --> IENC
    I2 --> IENC
    IN --> IENC
    
    TOK --> TENC
    IENC --> EMB1
    IENC --> EMB2
    IENC --> EMBN
    
    TENC --> PF
    EMB1 --> PF
    EMB2 --> PF
    EMBN --> PF
    
    PF --> UNET
    UNET --> LOC
    LOC --> VAE
    VAE --> OUT
```

**Diagram: Multi-Subject Generation Pipeline Flow**

The key difference from single-subject generation is that multiple subject embeddings are fused at their corresponding token positions, and cross-attention maps maintain separate attention regions for each subject.

**Sources:** [fastcomposer/model.py:1-800](), [fastcomposer/pipeline.py:1-500]()

---

## Technical Architecture for Multi-Subject

### Subject Embedding Extraction and Fusion

```mermaid
graph LR
    subgraph "Multiple Subject Images"
        S1["Subject 1<br/>224x224 RGB"]
        S2["Subject 2<br/>224x224 RGB"]
        S3["Subject N<br/>224x224 RGB"]
    end
    
    subgraph "Image Encoder"
        CLIP["FastComposerCLIPImageEncoder<br/>CLIP ViT-L/14<br/>image_encoder.forward"]
    end
    
    subgraph "Subject Features"
        F1["Feature Vector 1<br/>768-dim"]
        F2["Feature Vector 2<br/>768-dim"]
        F3["Feature Vector N<br/>768-dim"]
    end
    
    subgraph "Text Processing"
        PROMPT["Tokenized Prompt<br/>Token IDs with positions"]
        POS["Token Positions<br/>[5, 9, ...] for &lt;|image&gt;"]
    end
    
    subgraph "PostFuse Module"
        MLP["postfuse_module.mlp<br/>Linear + GELU + Linear"]
        LN["postfuse_module.layer_norm"]
        INJECT["Inject at token positions<br/>text_emb[pos] += subject_emb"]
    end
    
    S1 --> CLIP
    S2 --> CLIP
    S3 --> CLIP
    
    CLIP --> F1
    CLIP --> F2
    CLIP --> F3
    
    F1 --> MLP
    F2 --> MLP
    F3 --> MLP
    
    MLP --> LN
    LN --> INJECT
    
    PROMPT --> POS
    POS --> INJECT
```

**Diagram: Multi-Subject Feature Extraction and Fusion Mechanism**

Each subject image is independently encoded by the CLIP image encoder. The resulting feature vectors are processed through the PostFuse module's MLP and layer normalization, then injected into the text embeddings at positions corresponding to their `<|image|>` tokens.

**Sources:** [fastcomposer/model.py:150-250](), [fastcomposer/model.py:450-550]()

### Cross-Attention Localization

During training, FastComposer uses cross-attention localization loss to ensure each subject's attention is focused on the correct spatial region. This prevents identity blending between multiple subjects.

```mermaid
graph TB
    subgraph "Training Data"
        IMG["Training Image<br/>512x512"]
        SEG1["Subject 1 Mask<br/>Binary segmentation"]
        SEG2["Subject 2 Mask<br/>Binary segmentation"]
    end
    
    subgraph "Forward Pass"
        NOISE["Add Noise<br/>Diffusion process"]
        UNET["UNet Forward<br/>Cross-attention enabled"]
        ATTN["Cross-Attention Maps<br/>Per subject, per layer"]
    end
    
    subgraph "Loss Computation"
        ATTN1["Attention Map 1<br/>Spatial distribution"]
        ATTN2["Attention Map 2<br/>Spatial distribution"]
        COMP1["Compare with<br/>Subject 1 Mask"]
        COMP2["Compare with<br/>Subject 2 Mask"]
        LOCL["BalancedL1Loss<br/>Localization loss"]
    end
    
    subgraph "Optimization"
        DENOISE["Denoising Loss<br/>MSE loss"]
        TOTAL["Total Loss<br/>denoise + λ*localization"]
        GRAD["Gradient Update"]
    end
    
    IMG --> NOISE
    NOISE --> UNET
    UNET --> ATTN
    
    ATTN --> ATTN1
    ATTN --> ATTN2
    
    SEG1 --> COMP1
    SEG2 --> COMP2
    ATTN1 --> COMP1
    ATTN2 --> COMP2
    
    COMP1 --> LOCL
    COMP2 --> LOCL
    
    UNET --> DENOISE
    LOCL --> TOTAL
    DENOISE --> TOTAL
    TOTAL --> GRAD
```

**Diagram: Cross-Attention Localization Training Process**

The localization loss encourages the model to attend to the correct spatial regions for each subject, preventing one subject's features from leaking into another subject's region.

**Sources:** [fastcomposer/train.py:400-500](), [fastcomposer/model.py:600-700]()

### Delayed Conditioning for Multi-Subject

Delayed conditioning is especially important for multi-subject generation. Early denoising steps use text-only conditioning to establish spatial layout, then switch to full text+image conditioning to preserve identities.

```mermaid
graph TB
    subgraph "Denoising Timeline"
        T0["Step 0<br/>Pure noise<br/>xt"]
        T5["Step 5<br/>Layout forming"]
        T10["Step 10<br/>start_merge_step<br/>SWITCH POINT"]
        T25["Step 25<br/>Identity refinement"]
        T50["Step 50<br/>Final image<br/>x0"]
    end
    
    subgraph "Conditioning Strategy"
        PHASE1["Phase 1: Text-Only<br/>Steps 0-10<br/>Only text embeddings used"]
        PHASE2["Phase 2: Text+Image<br/>Steps 10-50<br/>Text + subject embeddings"]
    end
    
    subgraph "Why This Works"
        LAYOUT["Early steps establish<br/>spatial composition<br/>where subjects are positioned"]
        IDENTITY["Later steps add<br/>subject identities<br/>preserving features"]
    end
    
    T0 --> T5
    T5 --> T10
    T10 --> T25
    T25 --> T50
    
    T0 -.-> PHASE1
    T5 -.-> PHASE1
    T10 -.-> PHASE2
    T25 -.-> PHASE2
    T50 -.-> PHASE2
    
    PHASE1 --> LAYOUT
    PHASE2 --> IDENTITY
```

**Diagram: Delayed Conditioning Timeline for Multi-Subject Generation**

The `start_merge_step` parameter (typically 10-15 for multi-subject) controls when the switch occurs. Lower values give stronger identity preservation but may affect layout; higher values improve layout but may weaken identity.

**Sources:** [fastcomposer/pipeline.py:200-350](), [README.md:6-7]()

---

## Example Multi-Subject Scenarios

### Common Multi-Subject Use Cases

| Use Case | Prompt Example | Recommended Settings |
|----------|---------------|---------------------|
| Portrait Pair | `"a <|image|> and a <|image|> smiling portrait"` | `start_merge_step=10, guidance_scale=5.0` |
| Historical Figures | `"a <|image|> and a <|image|> having a conversation"` | `start_merge_step=12, guidance_scale=6.0` |
| Action Scene | `"a <|image|> shaking hands with a <|image|>"` | `start_merge_step=15, guidance_scale=5.5` |
| Stylized Group | `"a <|image|>, a <|image|>, and a <|image|> in anime style"` | `start_merge_step=10, guidance_scale=5.0` |
| Context Scene | `"a <|image|> and a <|image|> at a wedding"` | `start_merge_step=12, guidance_scale=5.5` |

**Sources:** [README.md:1-7](), [evaluation/single_object/run.py:1-100]()

### Example Output Structure

The directory structure for multi-subject outputs typically follows this pattern:

```
outputs/
├── newton_einstein/
│   ├── output_0.png
│   ├── output_1.png
│   ├── output_2.png
│   └── output_3.png
├── three_people/
│   └── output_0.png
└── custom_prompt/
    └── ...
```

**Sources:** [outputs/newton_einstein/output_0.png:1-10]()

---

## Parameter Tuning for Multi-Subject

### Critical Parameters

**`start_merge_step`**: Most critical for multi-subject generation
- **Range**: 0-50 (for 50 total steps)
- **Recommended for multi-subject**: 10-15
- **Lower values (5-10)**: Stronger identity preservation, may reduce layout flexibility
- **Higher values (15-20)**: Better spatial composition, may weaken identities
- **Implementation**: [fastcomposer/pipeline.py:200-250]()

**`guidance_scale`**: Controls prompt adherence
- **Range**: 1.0-10.0
- **Recommended for multi-subject**: 5.0-6.0
- **Lower values**: More creative, may blend identities
- **Higher values**: Stronger prompt adherence, sharper identities
- **Implementation**: [fastcomposer/pipeline.py:300-350]()

**`alpha`**: Controls subject embedding strength
- **Range**: 0.0-1.0
- **Default**: 0.7
- **For multi-subject**: Keep at 0.7 or slightly lower (0.6-0.7)
- **Implementation**: [fastcomposer/pipeline.py:150-200]()

### Multi-Subject Parameter Matrix

```mermaid
graph TD
    subgraph "Start Merge Step Trade-offs"
        SMS["start_merge_step"]
        LOW["Low 5-10<br/>+ Strong identity<br/>- May affect layout"]
        MED["Medium 10-15<br/>+ Balanced<br/>RECOMMENDED"]
        HIGH["High 15-20<br/>+ Better composition<br/>- Weaker identity"]
    end
    
    subgraph "Guidance Scale Trade-offs"
        GS["guidance_scale"]
        GSLOW["Low 3-4<br/>+ Creative<br/>- Identity blending risk"]
        GSMED["Medium 5-6<br/>+ Balanced<br/>RECOMMENDED"]
        GSHIGH["High 7-10<br/>+ Strong adherence<br/>- May be rigid"]
    end
    
    subgraph "Common Issues & Solutions"
        BLEND["Identity Blending<br/>Solution: Decrease start_merge_step"]
        LAYOUT["Poor Layout<br/>Solution: Increase start_merge_step"]
        WEAK["Weak Identity<br/>Solution: Increase guidance_scale"]
    end
    
    SMS --> LOW
    SMS --> MED
    SMS --> HIGH
    
    GS --> GSLOW
    GS --> GSMED
    GS --> GSHIGH
```

**Diagram: Parameter Tuning Strategies for Multi-Subject Generation**

**Sources:** [fastcomposer/utils.py:1-200](), [fastcomposer/pipeline.py:1-500]()

---

## Identity Blending Prevention

FastComposer's key innovation for multi-subject generation is preventing identity blending through two mechanisms:

### 1. Cross-Attention Localization (Training)

The `BalancedL1Loss` ensures attention maps align with segmentation masks:

```python
# Simplified concept from training
# Source: fastcomposer/train.py:450-500
attention_map_subject1  # Shape: [H, W]
segmentation_mask_subject1  # Shape: [H, W]

# Loss encourages attention to focus on correct regions
localization_loss = balanced_l1_loss(
    attention_map_subject1, 
    segmentation_mask_subject1
)
```

**Sources:** [fastcomposer/train.py:450-500](), [fastcomposer/model.py:650-700]()

### 2. Delayed Conditioning (Inference)

The conditional embedding schedule switches at `start_merge_step`:

```python
# Simplified concept from pipeline
# Source: fastcomposer/pipeline.py:200-250
for t in timesteps:
    if t >= start_merge_step:
        # Use full text + image embeddings
        cond_emb = text_emb_with_subjects
    else:
        # Use text-only embeddings
        cond_emb = text_emb_only
```

This allows the model to establish spatial layout first (text-only), then add identities (text+image).

**Sources:** [fastcomposer/pipeline.py:200-350]()

---

## Evaluation Examples

The evaluation system includes multi-subject test cases:

```bash
# Run multi-subject evaluation
python evaluation/single_object/run.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --dataset_name data/celeba_test_multi/ \
  --num_images_per_prompt 4 \
  --start_merge_step 10
```

The evaluation computes:
- **Identity preservation**: CLIP similarity between reference and generated
- **Prompt adherence**: CLIP text-image similarity
- **Identity separation**: Ensuring subjects remain distinct

**Sources:** [README.md:44-50](), [evaluation/single_object/run.py:1-100](), [evaluation/single_object/single_object_evaluation.py:1-200]()

---

## Advanced Multi-Subject Techniques

### Mixing Subjects with Different Characteristics

```
"a <|image|> man and a <|image|> woman dancing"
```

Explicitly specifying gender/age in text helps guide the model.

### Asymmetric Compositions

```
"a large portrait of a <|image|> with a <|image|> in the background"
```

Text descriptions guide relative importance and positioning.

### Style Transfer with Multiple Subjects

```
"a <|image|> and a <|image|> in Picasso cubism style"
```

Combine subject preservation with artistic styles.

**Sources:** [README.md:1-7](), [fastcomposer/pipeline.py:1-500]()

---

## Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Identity Blending | Subjects look similar | Decrease `start_merge_step` to 8-10 |
| Poor Spatial Layout | Subjects overlap incorrectly | Increase `start_merge_step` to 15-18 |
| Weak Identity | Subjects don't match reference | Increase `guidance_scale` to 6.0-7.0 |
| Overfitting | Generated looks too similar to reference | Increase `start_merge_step`, decrease `alpha` |
| Inconsistent Results | High variance across seeds | Use more inference steps (75-100) |

**Sources:** [fastcomposer/utils.py:1-200](), [fastcomposer/pipeline.py:1-500]()

---

# Page: License & Credits

# License & Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides licensing information for the FastComposer codebase, citation guidelines for academic use, and acknowledgments of contributors and dependencies. For information about setting up the environment and installing dependencies, see [Getting Started](#2). For details on the model architecture and technical implementation, see [Core Architecture](#3).

---

## License

FastComposer is released under the **MIT License**, which permits free use, modification, and distribution of the software with minimal restrictions.

### MIT License Terms

The complete license is defined in [LICENSE:1-22]():

```
MIT License

Copyright (c) 2023 MIT HAN Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

### What the MIT License Allows

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Use the software for commercial purposes |
| **Modification** | Modify the source code |
| **Distribution** | Distribute the original or modified software |
| **Private Use** | Use the software privately without disclosure |
| **Sublicense** | Grant sublicenses to the software |

### License Requirements

When using FastComposer, you must:

1. **Include Copyright Notice**: Include the above copyright notice in all copies or substantial portions of the software
2. **Include License Text**: Include the full MIT License text with distributions
3. **No Warranty**: Understand that the software is provided "as is" without warranty

**Sources:** [LICENSE:1-22]()

---

## Component Licensing Overview

```mermaid
graph TB
    subgraph "FastComposer Codebase (MIT License)"
        CORE["Core Model Implementation<br/>fastcomposer/model.py"]
        PIPE["Pipeline System<br/>demo/pipeline.py"]
        TRAIN["Training Scripts<br/>fastcomposer/train.py"]
        INF["Inference Scripts<br/>fastcomposer/inference.py"]
        DEMO["Demo Applications<br/>demo/run_gradio.py"]
        EVAL["Evaluation Scripts<br/>evaluation/"]
    end
    
    subgraph "Pretrained Model Weights"
        HF_MODEL["HuggingFace Model<br/>mit-han-lab/fastcomposer<br/>pytorch_model.bin"]
        SD_BASE["Stable Diffusion Base<br/>CompVis/stable-diffusion-v1-4"]
    end
    
    subgraph "Third-Party Dependencies"
        DIFFUSERS["diffusers==0.16.1<br/>Apache 2.0"]
        TRANSFORMERS["transformers==4.25.1<br/>Apache 2.0"]
        PYTORCH["PyTorch<br/>BSD-style"]
        XFORMERS["xformers<br/>BSD-3-Clause"]
        ACCELERATE["accelerate<br/>Apache 2.0"]
        GRADIO["gradio<br/>Apache 2.0"]
        CLIP_PKG["clip<br/>MIT"]
        FACENET["facenet-pytorch<br/>MIT"]
    end
    
    CORE --> HF_MODEL
    PIPE --> HF_MODEL
    TRAIN --> SD_BASE
    INF --> HF_MODEL
    
    CORE --> DIFFUSERS
    CORE --> TRANSFORMERS
    CORE --> PYTORCH
    TRAIN --> ACCELERATE
    TRAIN --> XFORMERS
    DEMO --> GRADIO
    CORE --> CLIP_PKG
    DEMO --> FACENET
```

**Diagram: License and Dependency Structure**

The FastComposer codebase itself is MIT licensed, but depends on several third-party libraries with their own licenses. All major dependencies use permissive open-source licenses (Apache 2.0, BSD, MIT).

**Sources:** [LICENSE:1-22](), [README.md:18]()

---

## Citation

If you use FastComposer in your research or applications, please cite the original paper as specified in [README.md:78-86]().

### Academic Citation

```bibtex
@article{xiao2023fastcomposer,
  title={FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention},
  author={Xiao, Guangxuan and Yin, Tianwei and Freeman, William T. and Durand, Frédo and Han, Song},
  journal={International Journal of Computer Vision},
  year={2024}
}
```

### Publication Details

| Field | Value |
|-------|-------|
| **Title** | FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention |
| **Authors** | Guangxuan Xiao, Tianwei Yin, William T. Freeman, Frédo Durand, Song Han |
| **Journal** | International Journal of Computer Vision |
| **Year** | 2024 |
| **Institution** | MIT HAN Lab |

### When to Cite

```mermaid
graph LR
    USE_CASE["Usage Scenario"]
    
    USE_CASE --> RESEARCH["Research Paper"]
    USE_CASE --> DERIVATIVE["Derivative Work"]
    USE_CASE --> COMPARISON["Benchmark/Comparison"]
    USE_CASE --> COMMERCIAL["Commercial Application"]
    
    RESEARCH --> CITE_REQ["Citation Required"]
    DERIVATIVE --> CITE_REQ
    COMPARISON --> CITE_REQ
    COMMERCIAL --> CITE_OPT["Citation Optional<br/>but Appreciated"]
    
    CITE_REQ --> BIB["Include BibTeX entry<br/>in references"]
    CITE_REQ --> ACK["Acknowledge in paper"]
    
    CITE_OPT --> ATTR["Attribution in<br/>documentation"]
```

**Diagram: Citation Requirements by Use Case**

**Academic Use**: Citation is expected when FastComposer contributes to research, including:
- Using the model for experiments
- Building upon the architecture
- Comparing against FastComposer in benchmarks
- Incorporating FastComposer techniques

**Commercial Use**: While not legally required by the MIT License, citation and acknowledgment are appreciated when:
- Deploying FastComposer in production systems
- Offering services based on FastComposer
- Creating derivative products

**Sources:** [README.md:78-86]()

---

## Authors & Contributors

### Primary Authors

The FastComposer system was developed by researchers at MIT:

| Author | Affiliation | Role |
|--------|-------------|------|
| **Guangxuan Xiao** | MIT | Lead researcher and implementation |
| **Tianwei Yin** | MIT | Research contributor |
| **William T. Freeman** | MIT | Research advisor |
| **Frédo Durand** | MIT | Research advisor |
| **Song Han** | MIT | Principal investigator |

### Organization

**MIT HAN Lab** (MIT Hardware-Aware Neural Design Lab)

The MIT HAN Lab specializes in efficient deep learning, focusing on making neural networks faster and more energy-efficient. FastComposer represents their research in efficient personalized image generation.

- **Website**: [https://fastcomposer.mit.edu/](https://fastcomposer.mit.edu/)
- **Lab**: MIT HAN Lab
- **Repository**: [https://github.com/mit-han-lab/fastcomposer](https://github.com/mit-han-lab/fastcomposer)
- **Model Hub**: [https://huggingface.co/mit-han-lab/fastcomposer](https://huggingface.co/mit-han-lab/fastcomposer)

**Sources:** [README.md:1](), [README.md:81-85](), [LICENSE:3]()

---

## Third-Party Dependencies

FastComposer builds upon several open-source libraries and frameworks. Each dependency has its own license and should be acknowledged when redistributing or modifying FastComposer.

### Core Dependencies

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| **PyTorch** | Latest | BSD-style | Deep learning framework |
| **transformers** | 4.25.1 | Apache 2.0 | CLIP text/image encoders |
| **diffusers** | 0.16.1 | Apache 2.0 | Stable Diffusion base models |
| **accelerate** | Latest | Apache 2.0 | Distributed training |
| **xformers** | Latest | BSD-3-Clause | Memory-efficient attention |

### UI and Utilities

| Package | Version | License | Purpose |
|---------|---------|---------|---------|
| **gradio** | Latest | Apache 2.0 | Web demo interface |
| **clip** | Latest | MIT | Image preprocessing |
| **facenet-pytorch** | Latest | MIT | Face detection utilities |
| **scipy** | Latest | BSD | Scientific computing |
| **triton** | Latest | MIT | GPU kernel optimization |

### Base Models

FastComposer is built on top of pretrained models that have their own licensing terms:

1. **Stable Diffusion v1.4** (`CompVis/stable-diffusion-v1-4`)
   - Base generative model
   - Subject to CreativeML Open RAIL-M License
   - Used for initialization in training and inference

2. **CLIP ViT-L/14** (OpenAI)
   - Image encoder architecture
   - Used for extracting subject embeddings
   - Integrated via transformers library

**Sources:** [README.md:18]()

---

## Acknowledgments

### Research Foundations

FastComposer builds upon foundational work in diffusion models and personalized generation:

- **Stable Diffusion**: Base architecture for diffusion-based image generation
- **CLIP**: Vision-language embeddings for text-image alignment
- **Diffusers Library**: HuggingFace's implementation of diffusion models
- **LoRA**: Low-rank adaptation techniques for efficient fine-tuning

### Data Sources

Training and evaluation data:

- **FFHQ Dataset**: Flickr-Faces-HQ dataset used for training
  - Available at: `https://huggingface.co/datasets/mit-han-lab/ffhq-fastcomposer`
  - Preprocessed with segmentation maps for localization supervision
  
- **CelebA**: Celebrity faces dataset used for evaluation
  - Single-subject evaluation data in `data/celeba_test_single/`

### Community Contributions

- **Replicate API**: Community deployment at [https://replicate.com/cjwbw/fastcomposer](https://replicate.com/cjwbw/fastcomposer)
- **HuggingFace Hub**: Model hosting and distribution
- **GitHub Community**: Issue reports and feedback

**Sources:** [README.md:1](), [README.md:57-59](), [README.md:47-49]()

---

## Proper Attribution Example

When using FastComposer in your project, consider including attribution in your documentation:

### For Research Papers

```markdown
We use FastComposer (Xiao et al., 2024) for multi-subject image generation.
FastComposer enables tuning-free personalized generation with localized 
attention mechanisms.
```

### For Software Projects

```markdown
# Attribution

This project uses FastComposer for personalized image generation.

FastComposer: Tuning-Free Multi-Subject Image Generation with Localized Attention
Copyright (c) 2023 MIT HAN Lab
Licensed under the MIT License
https://github.com/mit-han-lab/fastcomposer

Please cite:
[BibTeX citation here]
```

### For Commercial Applications

```markdown
Image generation powered by FastComposer (MIT HAN Lab)
https://fastcomposer.mit.edu/
```

**Sources:** [README.md:78-86](), [LICENSE:1-22]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Copyright Holder** | MIT HAN Lab (2023) |
| **Usage Rights** | Commercial use, modification, distribution, private use |
| **Requirements** | Include copyright notice and license text |
| **Citation Format** | BibTeX entry provided in README |
| **Repository** | https://github.com/mit-han-lab/fastcomposer |
| **Model Weights** | https://huggingface.co/mit-han-lab/fastcomposer |

FastComposer's permissive MIT License allows broad usage in both academic and commercial contexts. While the license does not legally require citation, academic convention and professional courtesy suggest citing the original paper when FastComposer contributes to your research or product. All third-party dependencies used by FastComposer also employ permissive open-source licenses, ensuring compatibility for most use cases.

**Sources:** [LICENSE:1-22](), [README.md:1-87]()