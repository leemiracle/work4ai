<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 5 Installation and Setup · fetched 2026-11-22 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/HunyuanVideo/README.md](eval/HunyuanVideo/README.md)
- [xattn/src/utils.py](xattn/src/utils.py)

</details>



This document provides comprehensive installation instructions for the XAttention framework and HunyuanVideo system. It covers environment setup, dependency installation, and initial configuration required to run XAttention's block sparse attention algorithms and HunyuanVideo's video generation capabilities.

For information about using XAttention after installation, see [Demo and Usage Examples](#2.2). For HunyuanVideo-specific configuration details, see [Configuration and Setup](#3.4).

## Prerequisites

The XAttention framework requires specific hardware and software configurations:

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| GPU | NVIDIA A100 or equivalent | Required for CUDA acceleration |
| CUDA | 11.8 or 12.4 | Recommended versions for stability |
| Memory | 16GB+ GPU memory | For long-context sequences |
| Python | 3.10 | Tested version |

### System Dependencies

The installation process requires several system-level packages and CUDA toolkit components that must be configured before installing Python dependencies.

Sources: [README.md:42-73]()

## XAttention Environment Setup

### Core Installation Flow

The XAttention installation follows a multi-stage process that sets up the conda environment, installs CUDA dependencies, and configures the sparse attention kernels.

```mermaid
flowchart TD
    START["Installation Start"] --> CONDA["conda create -yn xattn python=3.10"]
    CONDA --> ACTIVATE["conda activate xattn"]
    ACTIVATE --> GIT["conda install -y git"]
    GIT --> CUDA_TOOLKIT["nvidia/label/cuda-12.4.0::cuda-toolkit"]
    CUDA_TOOLKIT --> CUDA_DEV["nvidia::cuda-cudart-dev"]
    CUDA_DEV --> PYTORCH["pytorch torchvision torchaudio pytorch-cuda=12.4"]
    PYTORCH --> PIP_DEPS["pip install transformers accelerate vllm"]
    PIP_DEPS --> FLASH_ATTN["pip install flash-attn==2.6.3"]
    FLASH_ATTN --> XATTN_INSTALL["pip install -e ."]
    XATTN_INSTALL --> BLOCK_SPARSE["Block-Sparse-Attention setup"]
    BLOCK_SPARSE --> PYTHONPATH["export PYTHONPATH"]
    PYTHONPATH --> COMPLETE["Installation Complete"]
```

**Installation Flow for XAttention Environment**

Sources: [README.md:42-73]()

### Step-by-Step Installation

1. **Create Conda Environment**
```bash
conda create -yn xattn python=3.10
conda activate xattn
```

2. **Install CUDA Components**
```bash
conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev
conda install -y pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia
```

3. **Install Python Dependencies**
```bash
pip install transformers==4.46 accelerate sentencepiece minference datasets wandb zstandard matplotlib huggingface_hub==0.23.2 torch torchaudio torchvision xformers vllm==0.6.3.post1 vllm-flash-attn==2.6.1
pip install tensor_parallel==2.0.0
```

4. **Install Performance Libraries**
```bash
pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation
pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.4/
```

5. **Install Evaluation Dependencies**
```bash
pip install seaborn rouge_score einops pandas
pip install fuzzywuzzy rouge
```

6. **Install XAttention Package**
```bash
pip install -e .
```

7. **Install Block Sparse Attention**
```bash
git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git
cd Block-Sparse-Attention
python setup.py install
cd ..
export PYTHONPATH="$PYTHONPATH:$(pwd)"
```

Sources: [README.md:42-73]()

## HunyuanVideo Environment Setup

### Installation Options

HunyuanVideo provides multiple installation paths depending on your CUDA version and deployment requirements:

```mermaid
graph TD
    HUNYUAN_START["HunyuanVideo Installation"] --> CUDA_CHOICE{"CUDA Version?"}
    CUDA_CHOICE -->|"11.8"| CUDA11["CUDA 11.8 Path"]
    CUDA_CHOICE -->|"12.4"| CUDA12["CUDA 12.4 Path"]
    CUDA_CHOICE -->|"Docker"| DOCKER["Docker Installation"]
    
    CUDA11 --> PYTORCH11["pytorch==2.4.0 pytorch-cuda=11.8"]
    CUDA12 --> PYTORCH12["pytorch==2.4.0 pytorch-cuda=12.4"]
    
    PYTORCH11 --> REQ11["pip install -r requirements.txt"]
    PYTORCH12 --> REQ12["pip install -r requirements.txt"]
    
    REQ11 --> FLASH11["flash-attention v2.6.3"]
    REQ12 --> FLASH12["flash-attention v2.6.3"]
    
    FLASH11 --> XDIT11["xfuser==0.4.0"]
    FLASH12 --> XDIT12["xfuser==0.4.0"]
    
    DOCKER --> DOCKER_PULL["docker pull hunyuanvideo/hunyuanvideo"]
    DOCKER_PULL --> DOCKER_RUN["docker run with GPU access"]
    
    XDIT11 --> COMPLETE1["Manual Installation Complete"]
    XDIT12 --> COMPLETE2["Manual Installation Complete"]
    DOCKER_RUN --> COMPLETE3["Docker Installation Complete"]
```

**HunyuanVideo Installation Paths**

Sources: [eval/HunyuanVideo/README.md:9-54]()

### Manual Installation for CUDA 12.4

```bash
# Install PyTorch
conda install pytorch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 pytorch-cuda=12.4 -c pytorch -c nvidia

# Install dependencies
python -m pip install -r requirements.txt

# Install flash attention
python -m pip install ninja
python -m pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3

# Install xDiT for parallel inference
python -m pip install xfuser==0.4.0
```

### Docker Installation

```bash
# For CUDA 12.4
docker pull hunyuanvideo/hunyuanvideo:cuda_12
docker run -itd --gpus all --init --net=host --uts=host --ipc=host --name hunyuanvideo --security-opt=seccomp=unconfined --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged hunyuanvideo/hunyuanvideo:cuda_12

# For CUDA 11.8
docker pull hunyuanvideo/hunyuanvideo:cuda_11
docker run -itd --gpus all --init --net=host --uts=host --ipc=host --name hunyuanvideo --security-opt=seccomp=unconfined --ulimit=stack=67108864 --ulimit=memlock=-1 --privileged hunyuanvideo/hunyuanvideo:cuda_11
```

### Troubleshooting Float Point Exceptions

If encountering float point exceptions on specific GPU types:

**Option 1: Update CUBLAS**
```bash
pip install nvidia-cublas-cu12==12.4.5.8
export LD_LIBRARY_PATH=/opt/conda/lib/python3.8/site-packages/nvidia/cublas/lib/
```

**Option 2: Force CUDA 11.8 Versions**
```bash
pip uninstall -r requirements.txt
pip uninstall -y xfuser
pip install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
pip install ninja
pip install git+https://github.com/Dao-AILab/flash-attention.git@v2.6.3
pip install xfuser==0.4.0
```

Sources: [eval/HunyuanVideo/README.md:27-42]()

## Installation Verification

### XAttention Quick Test

After installation, verify XAttention functionality with this minimal test:

```python
import torch
from xattn.src.Xattention import Xattention_prefill

bsz = 1
heads = 32
seq_len = 1024
dim = 128
q = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")
k = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")
v = torch.randn((bsz,heads,seq_len,dim),dtype=torch.bfloat16).to("cuda")

attention_output = Xattention_prefill(query_states=q,key_states=k,value_states=v,stride=16,block_size=128,use_triton=True,chunk_size=2048)
```

This test verifies:
- CUDA device access
- `Xattention_prefill` function availability
- Triton kernel compilation
- Basic sparse attention computation

Sources: [README.md:76-90]()

### Environment Dependencies Map

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON["python=3.10"]
        PYTORCH["pytorch pytorch-cuda=12.4"]
        CUDA["cuda-toolkit cuda-cudart-dev"]
    end
    
    subgraph "XAttention Components"
        XATTN_PKG["xattn package"]
        BLOCK_SPARSE["Block-Sparse-Attention"]
        TRITON["triton kernels"]
    end
    
    subgraph "Performance Libraries"
        FLASH_ATTN["flash-attn==2.6.3"]
        FLASHINFER["flashinfer"]
        XFORMERS["xformers"]
        VLLM["vllm==0.6.3.post1"]
    end
    
    subgraph "Evaluation Tools"
        TRANSFORMERS["transformers==4.46"]
        DATASETS["datasets"]
        SEABORN["seaborn"]
        ROUGE["rouge_score"]
    end
    
    subgraph "HunyuanVideo Specific"
        XFUSER["xfuser==0.4.0"]
        HV_REQUIREMENTS["requirements.txt"]
    end
    
    PYTHON --> PYTORCH
    CUDA --> PYTORCH
    PYTORCH --> XATTN_PKG
    PYTORCH --> FLASH_ATTN
    XATTN_PKG --> BLOCK_SPARSE
    XATTN_PKG --> TRITON
    PYTORCH --> PERFORMANCE_LIBS
    PYTORCH --> EVAL_TOOLS
    PYTORCH --> XFUSER
```

**Dependency Structure for XAttention Installation**

Sources: [README.md:42-73](), [eval/HunyuanVideo/README.md:9-25]()

## Getting Started Commands

### Demo Execution

Run the XAttention demo after installation:

```bash
bash scripts/run_demo.sh
```

This executes a demonstration on the `gradientai/Llama-3-8B-Instruct-Gradient-1048k` model with support for up to 4.3 million tokens on a single A100 GPU.

### Evaluation Scripts

Test different benchmarks:

```bash
# RULER benchmark with strides S=8,16
bash scripts/run_ruler.sh

# LongBench evaluation
bash scripts/run_longbench.sh

# VLLM with τ=0.9, S=16
bash scripts/run_vllms.sh

# HunyuanVideo with τ=0.9/0.95, S=8
bash scripts/run_hunyuan.sh

# Efficiency testing
CUDA_VISIBLE_DEVICES=<device_idx> python eval/efficiecy/attention_speedup.py
```

### Key Configuration Files

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `scripts/run_demo.sh` | Basic demonstration | Model: Llama-3-8B, Context: 4.3M tokens |
| `scripts/run_ruler.sh` | RULER benchmark | Strides: S=8,16 |
| `scripts/run_vllms.sh` | VLLM evaluation | τ=0.9, S=16 |
| `scripts/run_hunyuan.sh` | HunyuanVideo testing | τ=0.9/0.95, S=8 |

Before running evaluations, update the `$MODEL_DIR` variable in the respective scripts to point to your model directory.

Sources: [README.md:92-148]()

---

