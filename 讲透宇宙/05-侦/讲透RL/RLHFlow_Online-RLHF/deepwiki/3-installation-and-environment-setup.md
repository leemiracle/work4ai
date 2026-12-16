<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 3 Installation and Environment Setup · fetched 2026-12-07 -->

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step instructions for setting up the three required conda environments needed to run the Online RLHF system. The system requires separate environments to handle different phases of the training pipeline: supervised fine-tuning, high-throughput inference, and iterative RLHF training.

For information about the overall system architecture, see [System Architecture](#2). For details about running the complete iterative training process, see [Iterative RLHF Process](#5).

## Environment Architecture Overview

The Online RLHF system requires three distinct conda environments, each optimized for specific computational tasks:

```mermaid
graph TB
    subgraph "SFT Environment"
        A[axolotl] --> B["axolotl.cli.train"]
        C[FastChat] --> B
        D[torch==2.1.2] --> B
        E[flash-attn] --> B
        F[deepspeed] --> B
        B --> G["llama3-8b-it.yaml"]
    end
    
    subgraph "Inference Environment (vllm)"
        H[vllm==0.5.4] --> I["gen_hf2.py"]
        J[accelerate==0.33.0] --> I
        K[transformers==4.43.4] --> I
        L[numpy==1.26.4] --> I
        I --> M["Response Generation"]
    end
    
    subgraph "Training Environment (rlhflow)"
        N[alignment-handbook] --> O["run_dpo.py"]
        P[torch==2.1.2] --> O
        Q[flash-attn==2.6.3] --> O
        R[accelerate==0.33.0] --> O
        O --> S["DPO Training"]
    end
    
    subgraph "External Authentication"
        T[wandb] --> U["Experiment Tracking"]
        V[huggingface-cli] --> W["Model Access"]
    end
    
    G --> M
    M --> S
    S --> M
    
    U --> B
    U --> O
    W --> B
    W --> I
    W --> O
```

**Sources:** [README.md:42-129]()

## Critical Version Requirements

**Warning:** The system requires `numpy<2.0`. NumPy 2.0 will cause unexpected issues throughout the pipeline.

| Component | Version | Environment | Critical Notes |
|-----------|---------|-------------|----------------|
| Python | 3.10.9 | All | Base requirement |
| PyTorch | 2.1.2 | sft, rlhflow | Solves flash-attn CUDA errors |
| NumPy | 1.26.4 | vllm | Must be <2.0 |
| vLLM | 0.5.4 | vllm | High-throughput inference |
| flash-attn | 2.6.3 | rlhflow | Memory optimization |
| accelerate | 0.33.0 | vllm, rlhflow | Distributed training |

**Sources:** [README.md:46, 103, 115, 117]()

## SFT Environment Setup

The SFT environment handles supervised fine-tuning using the axolotl framework. This environment is used by [run_loop2.sh]() during the initial model preparation phase.

### Base Environment Creation

```bash
conda create -n sft python=3.10.9
conda activate sft
```

### Axolotl Installation

```bash
git clone https://github.com/OpenAccess-AI-Collective/axolotl
cd axolotl
git checkout 55cc214c767741e83ee7b346e5e13e6c03b7b9fa
pip install -e .
```

### Core Dependencies

```bash
# PyTorch installation (CUDA 12.1, 12.2 tested)
pip3 install torch==2.1.2 torchvision torchaudio
pip install flash-attn

# Fix axolotl pynvml dependency
pip install nvidia-ml-py3
```

**Important:** Edit [axolotl/src/axolotl/utils/bench.py:6]() to change the import to `from pynvml import NVMLError`.

### FastChat Integration

```bash
git clone https://github.com/lm-sys/FastChat.git
cd FastChat
pip install -e .

git clone https://github.com/WeiXiongUST/RLHF-Reward-Modeling.git
pip install deepspeed
```

**Sources:** [README.md:50-77]()

## Inference Environment Setup

The inference environment uses vLLM for high-throughput response generation. This environment is used by [generation/gen_hf2.py]() and [generation/gen_hf.py]().

### Environment Creation

```bash
conda create -n vllm python=3.10.9
conda activate vllm
```

### vLLM and Dependencies

```bash
pip install datasets
pip install vllm==0.5.4
pip install accelerate==0.33.0
pip install deepspeed==0.14.5
pip install transformers==4.43.4
pip install numpy==1.26.4
```

**Compatibility:** Tested with CUDA 12.0-12.2 and CUDA 12.6. Supports LLaMA-3, Mistral, Gemma-1, Gemma-1.1, Gemma-2, and DeepSeek models.

**Sources:** [README.md:91-104]()

## Training Environment Setup

The training environment uses the alignment-handbook for DPO training. This environment is used by [dpo_iteration/run_dpo.py]() and [annotate_data/get_rewards.py]().

### Environment Creation

```bash
conda create -n rlhflow python=3.10.9
conda activate rlhflow
```

### Alignment Handbook Installation

```bash
git clone https://github.com/huggingface/alignment-handbook.git
cd ./alignment-handbook/
git checkout 27f7dbf00663dab66ad7334afb7a1311fa251f41
pip3 install torch==2.1.2 torchvision torchaudio
python -m pip install .
```

### Training Dependencies

```bash
pip install flash-attn==2.6.3
pip install accelerate==0.33.0
pip install huggingface-hub==0.24.7
pip install wandb==0.17.7
```

**Sources:** [README.md:108-129]()

## Authentication Setup

Both training environments require authentication for model access and experiment tracking.

### Weights & Biases

```bash
pip install wandb
wandb login
```

### Hugging Face Hub

```bash
huggingface-cli login
```

These credentials are required for:
- Accessing LLaMA-3 models from Meta
- Downloading SFT datasets like [RLHFlow/RLHFlow-SFT-Dataset-ver2]()
- Uploading trained models to Hugging Face Hub
- Experiment tracking during training

**Sources:** [README.md:79-86, 122-129]()

## Environment Usage Mapping

```mermaid
graph LR
    subgraph "Pipeline Stages"
        A["Supervised Fine-Tuning"] --> B["Data Generation"]
        B --> C["Reward Annotation"]
        C --> D["DPO Training"]
        D --> B
    end
    
    subgraph "Environment Mapping"
        E["conda activate sft"] --> A
        F["conda activate vllm"] --> B
        G["conda activate rlhflow"] --> C
        H["conda activate rlhflow"] --> D
    end
    
    subgraph "Key Scripts"
        I["axolotl.cli.train"] --> A
        J["gen_hf2.py"] --> B
        K["get_rewards.py"] --> C
        L["run_dpo.py"] --> D
    end
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Sources:** [README.md:134-219]()

## Verification Steps

### SFT Environment Verification

```bash
conda activate sft
python -c "import axolotl; print('Axolotl installed successfully')"
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
python -c "import flash_attn; print('Flash attention installed')"
```

### Inference Environment Verification

```bash
conda activate vllm
python -c "import vllm; print(f'vLLM version: {vllm.__version__}')"
python -c "import numpy; print(f'NumPy version: {numpy.__version__}')"
python -c "import transformers; print(f'Transformers version: {transformers.__version__}')"
```

### Training Environment Verification

```bash
conda activate rlhflow
python -c "import torch; print(f'PyTorch version: {torch.__version__}')"
python -c "import accelerate; print('Accelerate installed')"
python -c "from alignment import __version__; print(f'Alignment handbook version: {__version__}')"
```

## Common Installation Issues

### CUDA Symbol Errors

If you encounter undefined symbol errors related to CUDA and flash-attn, ensure PyTorch 2.1.2 is installed:

```bash
pip3 install torch==2.1.2 torchvision torchaudio
```

### pynvml Import Error

Edit [axolotl/src/axolotl/utils/bench.py:6]() to fix the import:

```python
from pynvml import NVMLError
```

### Transformer Version Compatibility

If you encounter `TypeError: Got unsupported ScalarType BFloat16` during reward annotation, adjust your transformers version:

```bash
pip install transformers==4.43.4
```

**Sources:** [README.md:61-67, 204]()

---

