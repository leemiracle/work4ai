<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · page 3 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ckpts/README.md](ckpts/README.md)
- [gradio_server.py](gradio_server.py)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing HunyuanVideo and preparing the runtime environment. It covers dependency installation, hardware requirements, model weight downloads, and text encoder preprocessing. For information about running inference after setup, see [Basic Usage](#4). For advanced optimization techniques, see [Advanced Features](#5).

## Overview

The installation process involves four main steps:
1. Setting up the Python environment with required dependencies
2. Downloading pretrained model weights (~200GB)
3. Preprocessing text encoder models to optimize memory usage
4. Verifying the installation

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["Clone Repository<br/>git clone"]
    EnvSetup["Environment Setup<br/>Conda + PyTorch"]
    Dependencies["Install Dependencies<br/>requirements.txt"]
    FlashAttn["Install Flash Attention v2<br/>Optional acceleration"]
    xDiT["Install xFuser<br/>Multi-GPU support"]
    DownloadModels["Download Model Weights<br/>huggingface-cli"]
    Preprocess["Preprocess Text Encoders<br/>preprocess_text_encoder_tokenizer_utils.py"]
    Verify["Verify Installation<br/>sample_video.py"]
    Complete["Installation Complete"]
    
    Start --> Clone
    Clone --> EnvSetup
    EnvSetup --> Dependencies
    Dependencies --> FlashAttn
    FlashAttn --> xDiT
    xDiT --> DownloadModels
    DownloadModels --> Preprocess
    Preprocess --> Verify
    Verify --> Complete
```

**Installation Workflow Diagram**

Sources: [README.md:238-274](), [README.md:306-309]()

---

## Hardware Requirements

HunyuanVideo requires significant computational resources. The following table specifies the minimum hardware requirements for inference:

| Component | Requirement | Details |
|-----------|-------------|---------|
| **GPU** | NVIDIA GPU with CUDA support | Tested on single 80GB GPU |
| **GPU Memory (720p)** | 60GB minimum | For 720×1280×129f generation |
| **GPU Memory (540p)** | 45GB minimum | For 544×960×129f generation |
| **CUDA Version** | 11.8 or 12.4+ | CUDA 12.4 recommended |
| **Operating System** | Linux | Primary tested platform |
| **Disk Space** | ~200GB | For model checkpoints |

Memory optimization techniques in [Memory Optimization Techniques](#5.3) can reduce GPU memory requirements through CPU offloading, FP8 quantization, and VAE tiling.

```mermaid
graph LR
    subgraph "Memory Requirements by Resolution"
        R720["720×1280×129f<br/>60GB VRAM"]
        R540["544×960×129f<br/>45GB VRAM"]
    end
    
    subgraph "Optimization Options"
        CPUOffload["--use-cpu-offload<br/>Offload inactive layers"]
        FP8["--use-fp8<br/>~10GB savings"]
        Tiling["--vae-tiling<br/>Tile-based processing"]
        MultiGPU["Multi-GPU<br/>xDiT parallelism"]
    end
    
    R720 --> CPUOffload
    R720 --> FP8
    R720 --> Tiling
    R720 --> MultiGPU
    R540 --> CPUOffload
```

**Memory Requirements and Optimization Strategies**

Sources: [README.md:221-235]()

---

## Environment Preparation

### Python Environment Setup

HunyuanVideo requires Python 3.10.9 and specific versions of PyTorch and other dependencies. The installation uses Conda for environment management.

**Step 1: Clone Repository**

```bash
git clone https://github.com/Tencent-Hunyuan/HunyuanVideo
cd HunyuanVideo
```

**Step 2: Create Conda Environment**

```bash
conda create -n HunyuanVideo python==3.10.9
conda activate HunyuanVideo
```

**Step 3: Install PyTorch**

Choose the appropriate command based on your CUDA version:

For CUDA 11.8:
```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=11.8 -c pytorch -c nvidia
```

For CUDA 12.4:
```bash
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=12.4 -c pytorch -c nvidia
```

**Step 4: Install Dependencies**

```bash
python -m pip install -r requirements.txt
```

The `requirements.txt` includes:
- `diffusers==0.31.0` - Hugging Face diffusion pipelines
- `transformers==4.46.3` - Text encoder models
- `accelerate==1.1.1` - Model loading and optimization
- `gradio==5.0.0` - Web interface
- Additional utilities (opencv-python, einops, loguru, etc.)

**Step 5: Install Flash Attention v2 (Optional)**

Flash Attention v2 accelerates attention operations. Requires CUDA 11.8 or above:

```bash
python -m pip install ninja
python -m pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
```

**Step 6: Install xFuser for Multi-GPU Support (Optional)**

For parallel inference across multiple GPUs:

```bash
python -m pip install xfuser==0.4.0
```

Sources: [README.md:238-274](), [requirements.txt:1-15]()

### Troubleshooting Float Point Exceptions

Some GPU types may encounter float point exceptions (core dumps). Two solutions are available:

**Option 1: Update CUDA Dependencies**

Ensure CUDA 12.4 with updated CUBLAS and CUDNN:

```bash
pip install nvidia-cublas-cu12==12.4.5.8
export LD_LIBRARY_PATH=/opt/conda/lib/python3.8/site-packages/nvidia/cublas/lib/
```

**Option 2: Force CUDA 11.8 Versions**

Explicitly use CUDA 11.8 compiled packages:

```bash
pip uninstall -r requirements.txt
pip uninstall -y xfuser
pip install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pip install ninja
pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
pip install xfuser==0.4.0
```

Sources: [README.md:276-291]()

### Docker Installation

Pre-built Docker images are available for both CUDA versions:

**CUDA 12.4 (Recommended):**
```bash
docker pull hunyuanvideo/hunyuanvideo:cuda_12
docker run -itd --gpus all --init --net=host --uts=host --ipc=host \
  --name hunyuanvideo --security-opt=seccomp=unconfined \
  --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged \
  hunyuanvideo/hunyuanvideo:cuda_12
```

**CUDA 11.8:**
```bash
docker pull hunyuanvideo/hunyuanvideo:cuda_11
docker run -itd --gpus all --init --net=host --uts=host --ipc=host \
  --name hunyuanvideo --security-opt=seccomp=unconfined \
  --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged \
  hunyuanvideo/hunyuanvideo:cuda_11
```

Sources: [README.md:293-303]()

---

## Model Weights

### Directory Structure

All model checkpoints are stored in the `ckpts/` directory with the following structure:

```
HunyuanVideo/
├── ckpts/
│   ├── README.md
│   ├── hunyuan-video-t2v-720p/
│   │   ├── transformers/
│   │   │   ├── mp_rank_00_model_states.pt          # Standard weights
│   │   │   ├── mp_rank_00_model_states_fp8.pt      # FP8 quantized weights
│   │   │   └── mp_rank_00_model_states_fp8_map.pt  # FP8 scale mapping
│   │   └── vae/
│   ├── text_encoder/                                # MLLM (preprocessed)
│   └── text_encoder_2/                              # CLIP
```

```mermaid
graph TB
    Root["ckpts/"]
    HV["hunyuan-video-t2v-720p/"]
    Trans["transformers/"]
    VAE["vae/"]
    TE1["text_encoder/"]
    TE2["text_encoder_2/"]
    
    StandardW["mp_rank_00_model_states.pt<br/>~30GB standard weights"]
    FP8W["mp_rank_00_model_states_fp8.pt<br/>~20GB FP8 weights"]
    FP8Map["mp_rank_00_model_states_fp8_map.pt<br/>Scale mappings"]
    
    Root --> HV
    Root --> TE1
    Root --> TE2
    HV --> Trans
    HV --> VAE
    Trans --> StandardW
    Trans --> FP8W
    Trans --> FP8Map
    
    TE1 -.Preprocessed from.-> LLaVA["llava-llama-3-8b-v1_1-transformers"]
    TE2 -.Downloaded from.-> CLIP["openai/clip-vit-large-patch14"]
```

**Model Directory Structure**

Sources: [ckpts/README.md:3-17]()

### Downloading HunyuanVideo Model

**Step 1: Install Hugging Face CLI**

```bash
python -m pip install "huggingface_hub[cli]"
```

**Step 2: Download Model Weights**

```bash
cd HunyuanVideo
huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

Download time varies from 10 minutes to 1 hour depending on network conditions. The command downloads:
- Transformer model weights (~30GB standard, ~20GB FP8)
- 3D VAE weights
- Configuration files

**Network Optimization Tips:**

For users in China experiencing slow downloads, use HF-Mirror:
```bash
HF_ENDPOINT=https://hf-mirror.com huggingface-cli download tencent/HunyuanVideo --local-dir ./ckpts
```

The `huggingface-cli` supports resuming interrupted downloads. If an error occurs during download (e.g., `.huggingface/.gitignore.lock`), ignore it and rerun the command.

Sources: [ckpts/README.md:19-56]()

### Downloading Text Encoders

HunyuanVideo uses two text encoders: an MLLM (Multimodal Large Language Model) and CLIP. Both require separate downloads.

**MLLM Text Encoder**

Download the llava-llama-3-8b-v1_1-transformers model:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download xtuner/llava-llama-3-8b-v1_1-transformers --local-dir ./llava-llama-3-8b-v1_1-transformers
```

**CLIP Text Encoder**

Download the CLIP ViT-L/14 model:

```bash
cd HunyuanVideo/ckpts
huggingface-cli download openai/clip-vit-large-patch14 --local-dir ./text_encoder_2
```

Sources: [ckpts/README.md:59-86]()

### Text Encoder Preprocessing

The MLLM model must be preprocessed to separate the language model components and optimize GPU memory usage. This step is **required** before running inference.

```mermaid
flowchart LR
    Input["llava-llama-3-8b-v1_1-transformers/<br/>Complete MLLM model"]
    Script["preprocess_text_encoder_tokenizer_utils.py"]
    Output["text_encoder/<br/>Language model only"]
    
    Input -->|"--input_dir"| Script
    Script -->|"--output_dir"| Output
    
    Details["Extracts:<br/>• Language model weights<br/>• Tokenizer files<br/>• Configuration<br/><br/>Excludes:<br/>• Vision tower<br/>• Multimodal projector"]
    
    Script -.-> Details
```

**Text Encoder Preprocessing Workflow**

Run the preprocessing script:

```bash
cd HunyuanVideo
python hyvideo/utils/preprocess_text_encoder_tokenizer_utils.py \
  --input_dir ckpts/llava-llama-3-8b-v1_1-transformers \
  --output_dir ckpts/text_encoder
```

This script extracts only the language model components from the full MLLM, reducing memory requirements during model loading. The `text_encoder/` directory will contain:
- Language model weights
- Tokenizer configuration
- Model configuration files

Sources: [ckpts/README.md:72-76](), [README.md:163-170]()

---

## Installation Verification

After completing the installation and model downloads, verify the setup by running a simple inference test:

```bash
cd HunyuanVideo

python3 sample_video.py \
    --video-size 720 1280 \
    --video-length 129 \
    --infer-steps 50 \
    --prompt "A cat walks on the grass, realistic style." \
    --flow-reverse \
    --use-cpu-offload \
    --save-path ./results
```

This command:
- Loads the `HunyuanVideoSampler` from pretrained weights
- Generates a 5-second (129 frames) 720p video
- Uses CPU offloading to reduce memory requirements
- Saves output to `./results/`

If successful, you should see:
1. Model loading messages
2. Progress bars for the 50 denoising steps
3. A saved video file in `./results/`

```mermaid
graph TD
    Verify["Verification Test"]
    LoadModels["Load Models<br/>HunyuanVideoSampler.from_pretrained"]
    CheckTransformer["Check Transformer<br/>mp_rank_00_model_states.pt"]
    CheckVAE["Check VAE<br/>vae/"]
    CheckTE1["Check Text Encoder 1<br/>text_encoder/"]
    CheckTE2["Check Text Encoder 2<br/>text_encoder_2/"]
    RunInference["Run Inference<br/>50 steps denoising"]
    SaveOutput["Save Video<br/>./results/"]
    Success["✓ Installation Verified"]
    
    Verify --> LoadModels
    LoadModels --> CheckTransformer
    LoadModels --> CheckVAE
    LoadModels --> CheckTE1
    LoadModels --> CheckTE2
    CheckTransformer --> RunInference
    CheckVAE --> RunInference
    CheckTE1 --> RunInference
    CheckTE2 --> RunInference
    RunInference --> SaveOutput
    SaveOutput --> Success
```

**Installation Verification Flow**

Sources: [README.md:321-334](), [gradio_server.py:14-21]()

---

## Configuration Reference

The installation supports various runtime configurations through command-line arguments. Key configuration categories include:

| Category | Arguments | Purpose |
|----------|-----------|---------|
| **Model Paths** | `--model-base`, `--dit-weight`, `--vae`, `--text-encoder`, `--text-encoder-2` | Specify custom model checkpoint locations |
| **Memory Optimization** | `--use-cpu-offload`, `--use-fp8`, `--vae-tiling` | Reduce GPU memory requirements |
| **Precision** | `--precision` | Set inference precision (bf16, fp32) |
| **Parallelism** | `--ulysses-degree`, `--ring-degree` | Configure multi-GPU distribution |

The default configuration assumes models are located at:
- Transformer: `ckpts/hunyuan-video-t2v-720p/transformers/mp_rank_00_model_states.pt`
- VAE: `ckpts/hunyuan-video-t2v-720p/vae/`
- Text Encoder 1: `ckpts/text_encoder/`
- Text Encoder 2: `ckpts/text_encoder_2/`

For detailed parameter documentation, see [Configuration Parameters](#4.3). For multi-GPU setup, see [Multi-GPU Inference](#5.2). For FP8 usage, see [FP8 Quantization](#5.1).

```mermaid
graph LR
    subgraph "parse_args Configuration System"
        Parser["parse_args<br/>config.py"]
        
        NetArgs["Network Args<br/>--model, --precision<br/>--latent-channels"]
        ModelArgs["Model Args<br/>--vae, --text-encoder<br/>--dit-weight"]
        InferArgs["Inference Args<br/>--video-size, --video-length<br/>--infer-steps"]
        MemArgs["Memory Args<br/>--use-cpu-offload<br/>--use-fp8, --vae-tiling"]
        ParallelArgs["Parallel Args<br/>--ulysses-degree<br/>--ring-degree"]
    end
    
    Parser --> NetArgs
    Parser --> ModelArgs
    Parser --> InferArgs
    Parser --> MemArgs
    Parser --> ParallelArgs
    
    LoadSampler["HunyuanVideoSampler<br/>.from_pretrained"]
    
    NetArgs --> LoadSampler
    ModelArgs --> LoadSampler
    InferArgs --> LoadSampler
    MemArgs --> LoadSampler
    ParallelArgs --> LoadSampler
```

**Configuration System Architecture**

Sources: [README.md:344-360](), [gradio_server.py:15]()

---

## Next Steps

After completing the installation:

1. **Basic Usage**: Generate your first video using the command-line interface or Gradio web server. See [Basic Usage](#4).

2. **Optimize Performance**: Enable FP8 quantization to save ~10GB GPU memory, or use multi-GPU inference for faster generation. See [Advanced Features](#5).

3. **Explore Parameters**: Experiment with different video resolutions, lengths, guidance scales, and flow parameters. See [Configuration Parameters](#4.3).

4. **Community Integrations**: Integrate with HuggingFace Diffusers, ComfyUI, or other platforms. See [External Integrations](#5.4).

Sources: [README.md:312-473]()

---

