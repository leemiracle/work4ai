<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 2 Installation · fetched 2026-11-12 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- requirements.txt

</details>



This document covers the complete installation process for Wan-Alpha, including environment setup, dependency installation, and model checkpoint downloads. Installation differs depending on whether you plan to use the CLI interface or ComfyUI integration.

For information about using the installed system, see [Quick Start](#3). For details about the models being installed, see [Model Architecture](#7).

---

## System Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| **GPU** | NVIDIA GPU with 40GB+ VRAM | 8x A100/H100 GPUs (80GB each) |
| **CUDA** | CUDA 11.8+ | CUDA 12.1+ |
| **Python** | Python 3.11 | Python 3.11 |
| **RAM** | 64GB | 128GB+ |
| **Storage** | 100GB free space | 200GB+ SSD |
| **OS** | Linux (Ubuntu 20.04+) | Ubuntu 22.04 |

**Note**: The 14B parameter base model with LoRAs requires substantial VRAM. Distributed execution across 8 GPUs is recommended for the full model. Single-GPU inference is not supported for the T2V-14B variant.

**Sources**: [readme.md:76-89]()

---

## Installation Overview

```mermaid
flowchart TB
    START["Installation Start"] --> CLONE["Clone Repository<br/>git clone"]
    CLONE --> ENV["Create Conda Environment<br/>python=3.11"]
    ENV --> DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    DEPS --> CHOICE{"Installation<br/>Target?"}
    
    CHOICE -->|"CLI Usage"| CLI_MODELS["Download CLI Models<br/>- Wan2.1-T2V-14B<br/>- LightX2V LoRA<br/>- RGBA Dora LoRA<br/>- decoder.bin"]
    CHOICE -->|"ComfyUI Usage"| COMFY_MODELS["Download ComfyUI Models<br/>- wan2.1_t2v_14B_fp16.safetensors<br/>- umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>- LoRAs (lightx2v + rgba)<br/>- RGB/Alpha VAE decoders"]
    
    CLI_MODELS --> CLI_VERIFY["Verify CLI Installation<br/>Run test script"]
    COMFY_MODELS --> COMFY_SETUP["Setup ComfyUI Structure<br/>Organize in models/ folder"]
    COMFY_SETUP --> COMFY_NODE["Install Custom Node<br/>RGBA_save_tools.py"]
    COMFY_NODE --> COMFY_VERIFY["Verify ComfyUI Installation<br/>Load workflow"]
    
    CLI_VERIFY --> END["Installation Complete"]
    COMFY_VERIFY --> END
    
    style START fill:#f9f9f9
    style CHOICE fill:#fff4e1
    style END fill:#e1ffe1
```

**Sources**: [readme.md:52-134]()

---

## Environment Setup

### 1. Clone Repository

```bash
git clone https://github.com/WeChatCV/Wan-Alpha.git
cd Wan-Alpha
```

This clones the Wan-Alpha repository containing the inference code, configuration files, and example prompts.

**Sources**: [readme.md:54-56]()

### 2. Create Conda Environment

```bash
# Create isolated Python 3.11 environment
conda create -n Wan-Alpha python=3.11 -y

# Activate environment
conda activate Wan-Alpha
```

Python 3.11 is required for compatibility with the specific versions of `torch`, `transformers`, and `xfuser` used in the project.

**Sources**: [readme.md:58-60]()

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages listed in [requirements.txt:1-17](). The installation process may take 10-20 minutes depending on network speed and whether pre-built wheels are available.

**Sources**: [readme.md:62-64]()

---

## Dependency Breakdown

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | ≥2.4.0 | PyTorch deep learning framework |
| `torchvision` | ≥0.19.0 | Image/video processing utilities |
| `diffusers` | 0.31.0 | Diffusion model pipeline (exact version required) |
| `transformers` | ≥4.49.0 | T5 text encoder and tokenization |
| `xfuser` | ≥0.4.1 | Distributed inference with Ulysses parallelism |

### Acceleration Libraries

| Package | Purpose |
|---------|---------|
| `flash_attn` | Flash Attention 2 for efficient attention computation |
| `accelerate` | Distributed training/inference utilities |

### Media Processing

| Package | Purpose |
|---------|---------|
| `opencv-python` | Video frame manipulation |
| `imageio` | Image and video I/O operations |
| `imageio-ffmpeg` | FFmpeg backend for video encoding |

### Utilities

| Package | Purpose |
|---------|---------|
| `easydict` | Dictionary-like configuration objects |
| `ftfy` | Text normalization for prompts |
| `tqdm` | Progress bars during generation |

**Important**: `numpy` version must be <2.0 due to compatibility issues with some dependencies. The constraint `numpy>=1.23.5,<2` in [requirements.txt:16]() enforces this.

**Sources**: [requirements.txt:1-17]()

---

## Model Downloads: CLI Version

The CLI version requires downloading models from Hugging Face and organizing them in a local directory structure.

### Model Download Checklist

```mermaid
graph LR
    subgraph "Required Models"
        BASE["Wan2.1-T2V-14B<br/>~28GB<br/>Base DiT model"]
        LIGHTX2V["lightx2v_T2V_14B...safetensors<br/>~500MB<br/>Inference acceleration LoRA"]
        DORA["epoch-13-1500.safetensors<br/>~2GB<br/>RGBA Dora LoRA"]
        VAE["decoder.bin<br/>~300MB<br/>Combined RGB+Alpha VAE"]
    end
    
    BASE --> LOCAL["Local Storage"]
    LIGHTX2V --> LOCAL
    DORA --> LOCAL
    VAE --> LOCAL
    
    LOCAL --> CLI["generate_dora_lightx2v.py<br/>References via paths"]
```

**Sources**: [readme.md:66-90]()

### 1. Base Model: Wan2.1-T2V-14B

Download the complete Wan2.1-T2V-14B checkpoint from Hugging Face:

```bash
# Using huggingface-cli (recommended)
huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir /path/to/models/Wan2.1-T2V-14B

# Or using git-lfs
git lfs install
git clone https://huggingface.co/Wan-AI/Wan2.1-T2V-14B /path/to/models/Wan2.1-T2V-14B
```

This directory contains:
- Base DiT model weights (multiple checkpoint files)
- T5 text encoder weights (`t5-encoder` subdirectory)
- Configuration files

**Sources**: [readme.md:67]()

### 2. LightX2V LoRA

Download the LightX2V inference acceleration LoRA:

```bash
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
     -O /path/to/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
```

This LoRA enables 4-step inference (vs. 50+ steps for the base model). The `rank64_bf16` indicates:
- **rank64**: LoRA rank of 64
- **bf16**: BFloat16 precision for reduced memory usage

**Sources**: [readme.md:69]()

### 3. RGBA Dora LoRA

Download the RGBA Dora LoRA checkpoint:

```bash
# From Wan-Alpha Hugging Face repository
huggingface-cli download htdong/Wan-Alpha epoch-13-1500.safetensors \
     --local-dir /path/to/models/wan-alpha
```

The `epoch-13-1500` indicates this checkpoint is from epoch 13, step 1500 of RGBA training.

**Sources**: [readme.md:80]()

### 4. Wan-Alpha VAE

Download the combined VAE decoder:

```bash
huggingface-cli download htdong/Wan-Alpha decoder.bin \
     --local-dir /path/to/models/wan-alpha
```

This `decoder.bin` file contains the dual VAE architecture (RGB and Alpha decoders) in a single checkpoint file.

**Sources**: [readme.md:71](), [readme.md:79]()

---

## Model Downloads: ComfyUI Version

ComfyUI uses a different model organization with split components. These models are **repackaged** versions that differ from CLI models and are **not interchangeable**.

### ComfyUI Model Architecture

```mermaid
graph TB
    subgraph "ComfyUI Models Directory"
        DIFF["diffusion_models/<br/>wan2.1_t2v_14B_fp16.safetensors"]
        TEXT["text_encoders/<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        
        subgraph "loras/"
            LORA1["lightx2v_T2V_14B...safetensors"]
            LORA2["epoch-13-1500_changed.safetensors"]
        end
        
        subgraph "vae/"
            VAE_RGB["wan_alpha_2.1_vae_rgb_channel.safetensors"]
            VAE_ALPHA["wan_alpha_2.1_vae_alpha_channel.safetensors"]
        end
    end
    
    DIFF --> WORKFLOW["wan_alpha_t2v_14B.json<br/>ComfyUI Workflow"]
    TEXT --> WORKFLOW
    LORA1 --> WORKFLOW
    LORA2 --> WORKFLOW
    VAE_RGB --> WORKFLOW
    VAE_ALPHA --> WORKFLOW
```

**Sources**: [readme.md:99-134]()

### Download ComfyUI Models

Execute these commands to download all required ComfyUI models:

```bash
# Create directory structure
mkdir -p ComfyUI/models/{diffusion_models,text_encoders,loras,vae}

# Base DiT model (fp16 format)
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors \
     -O ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors

# Text encoder (fp8 quantized)
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors \
     -O ComfyUI/models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors

# LightX2V LoRA
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
     -O ComfyUI/models/loras/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors

# RGBA Dora LoRA (changed version for ComfyUI)
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/epoch-13-1500_changed.safetensors \
     -O ComfyUI/models/loras/epoch-13-1500_changed.safetensors

# RGB VAE decoder
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors \
     -O ComfyUI/models/vae/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors

# Alpha VAE decoder
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors \
     -O ComfyUI/models/vae/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Key Differences from CLI Version**:
- **Base model**: `wan2.1_t2v_14B_fp16.safetensors` is a repackaged single-file version
- **Text encoder**: Stored separately as `umt5_xxl_fp8_e4m3fn_scaled.safetensors` with fp8 quantization
- **VAE**: Split into separate RGB and Alpha decoder files
- **RGBA Dora**: `epoch-13-1500_changed.safetensors` has modified structure for ComfyUI compatibility

**Sources**: [readme.md:103-125]()

### Install Custom ComfyUI Node

Copy the custom RGBA save node into ComfyUI's custom nodes directory:

```bash
cp comfyui/RGBA_save_tools.py ComfyUI/custom_nodes/
```

The `RGBA_save_tools.py` file provides the `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node for RGBA video preview and frame export. See [RGBA Save Tools Node](#5.3) for detailed documentation.

**Alternative**: An improved WebP version is available in [GitHub Issue #4](https://github.com/WeChatCV/Wan-Alpha/issues/4) contributed by @mr-lab.

**Sources**: [readme.md:127-129]()

---

## Directory Structure Validation

### CLI Directory Structure

After downloading CLI models, your directory structure should resemble:

```
/path/to/models/
├── Wan2.1-T2V-14B/
│   ├── model/
│   │   ├── dit_model.safetensors
│   │   └── [other checkpoint files]
│   ├── t5-encoder/
│   │   ├── model.safetensors
│   │   └── config.json
│   └── config.json
├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
└── wan-alpha/
    ├── epoch-13-1500.safetensors
    └── decoder.bin
```

### ComfyUI Directory Structure

After downloading ComfyUI models, your structure should match:

```
ComfyUI/models/
├── diffusion_models/
│   └── wan2.1_t2v_14B_fp16.safetensors
├── text_encoders/
│   └── umt5_xxl_fp8_e4m3fn_scaled.safetensors
├── loras/
│   ├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
│   └── epoch-13-1500_changed.safetensors
└── vae/
    ├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
    └── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Note**: The double `.safetensors.safetensors` extension on VAE files is intentional and matches the upstream naming.

**Sources**: [readme.md:111-125]()

---

## Verification Steps

### Verify Python Environment

Check that all dependencies are correctly installed:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import xfuser; print(f'xFuser: {xfuser.__version__}')"
python -c "import flash_attn; print('Flash Attention: OK')"
```

Expected output should show versions matching or exceeding [requirements.txt:1-17]() specifications.

### Verify CUDA and GPU

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}')"
python -c "import torch; print(f'GPU 0: {torch.cuda.get_device_name(0)}')"
```

For distributed execution with 8 GPUs, `device_count()` should return `8`.

### Verify Model Files

Check that all required model files exist:

```bash
# CLI version
ls -lh /path/to/models/Wan2.1-T2V-14B/model/dit_model.safetensors
ls -lh /path/to/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
ls -lh /path/to/models/wan-alpha/epoch-13-1500.safetensors
ls -lh /path/to/models/wan-alpha/decoder.bin

# ComfyUI version
ls -lh ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors
ls -lh ComfyUI/models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
ls -lh ComfyUI/models/loras/epoch-13-1500_changed.safetensors
ls -lh ComfyUI/models/vae/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
```

All files should exist and have non-zero sizes matching expected model weights.

---

## Installation Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `ImportError: No module named 'flash_attn'` | Install Flash Attention from source: `pip install flash-attn --no-build-isolation` |
| `CUDA out of memory` | Reduce batch size or ensure 8 GPUs are available for distributed execution |
| `safetensors.SafetensorError` | Re-download corrupted checkpoint file |
| `FileNotFoundError` for model paths | Verify model paths in command match actual file locations |
| `numpy` version conflicts | Ensure `numpy<2.0` is installed: `pip install "numpy>=1.23.5,<2"` |

### Flash Attention Installation

If `flash_attn` fails to install via `pip install -r requirements.txt`, build from source:

```bash
pip install packaging ninja
pip install flash-attn --no-build-isolation
```

This requires:
- CUDA toolkit installed
- Compatible C++ compiler (gcc 7+)
- Sufficient time (compilation takes 5-10 minutes)

### Model Download Issues

If Hugging Face downloads fail:

```bash
# Set Hugging Face mirror (China users)
export HF_ENDPOINT=https://hf-mirror.com

# Resume interrupted downloads
huggingface-cli download --resume-download <model-id>
```

**Sources**: [requirements.txt:14](), common deployment issues from distributed systems

---

## Next Steps

After successful installation:

1. **CLI Usage**: Proceed to [CLI Quick Start](#3.1) to generate your first RGBA video using the command-line interface
2. **ComfyUI Usage**: Proceed to [ComfyUI Quick Start](#3.2) to load the example workflow and generate videos visually
3. **Advanced Configuration**: See [Distributed Execution](#4.2) for multi-GPU setup and [Configuration System](#8) for model variants

For prompt writing guidance, see [Prompt Engineering](#6). For troubleshooting generation issues, see [Troubleshooting](#12).

**Sources**: [readme.md:73-134]()

---

