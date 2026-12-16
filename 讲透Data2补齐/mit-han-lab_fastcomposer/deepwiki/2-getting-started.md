<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 2 Getting Started · fetched 2026-11-22 -->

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

