<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/duo-attention · page 5 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for implementing and using DuoAttention in your applications. It covers environment setup, implementation steps, and how to run the demo script. For more details on how DuoAttention works, refer to the [Architecture](#2) page, and for information about training attention patterns, see the [Attention Pattern Training](#3) page.

## Environment Setup

DuoAttention requires specific environments for training/evaluation and for running the demo. Below are the setup instructions for both environments.

### Training and Evaluation Environment

To set up the environment for training attention patterns and evaluating DuoAttention performance:

```bash
conda create -yn duo python=3.10
conda activate duo

conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev
conda install -y pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia

pip install transformers==4.45.2 accelerate sentencepiece datasets wandb zstandard matplotlib huggingface_hub==0.25.2
pip install tensor_parallel==2.0.0

pip install ninja packaging
pip install flash-attn==2.6.3 --no-build-isolation

# LongBench evaluation
pip install seaborn rouge_score einops pandas

pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.4/

# Install DuoAttention
pip install -e .

# Install Block Sparse Streaming Attention
git clone https://github.com/mit-han-lab/Block-Sparse-Attention
cd Block-Sparse-Attention
python setup.py install
```

### Demo Environment

For running the demo with quantized models:

```bash
conda create -yn duo_demo python=3.10
conda activate duo_demo

# Install DuoAttention
pip install -e .

conda install -y git
conda install -y nvidia/label/cuda-12.4.0::cuda-toolkit
conda install -y nvidia::cuda-cudart-dev

# Install QServe
git clone https://github.com:mit-han-lab/qserve
cd qserve
pip install -e .
pip install ninja packaging
pip install flash-attn==2.4.1 --no-build-isolation
cd kernels
python setup.py install

# Install FlashInfer
pip install flashinfer -i https://flashinfer.ai/whl/cu121/torch2.3/
pip install tensor_parallel
```

Sources: [README.md:27-85]()

### Model Preparation

Before using DuoAttention, you need to download the supported models:

```bash
mkdir -p models
cd models

# Models that DuoAttention currently supports for evaluation
huggingface-cli download togethercomputer/Llama-2-7B-32K-Instruct --local-dir Llama-2-7B-32K-Instruct
huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-1048k --local-dir Llama-3-8B-Instruct-Gradient-1048k
huggingface-cli download gradientai/Llama-3-8B-Instruct-Gradient-4194k --local-dir Llama-3-8B-Instruct-Gradient-4194k
huggingface-cli download mistralai/Mistral-7B-Instruct-v0.2 --local-dir Mistral-7B-Instruct-v0.2
huggingface-cli download mistralai/Mistral-7B-Instruct-v0.3 --local-dir Mistral-7B-Instruct-v0.3

# W8A8KV4 models using SmoothQuant and QServe for demo purposes
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-1048k-w8a8kv4-per-channel
huggingface-cli download mit-han-lab/Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel --local-dir Llama-3-8B-Instruct-Gradient-4194k-w8a8kv4-per-channel
```

Sources: [README.md:98-113]()

## DuoAttention Implementation Workflow

The diagram below illustrates the workflow for implementing DuoAttention with a pre-trained model:

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Load pretrained model"] --> B["Load attention pattern"]
        B --> C["Sparsify attention heads"]
    end
    
    subgraph "DuoAttention Enablement"
        C --> D["Enable DuoAttention"]
        D --> E["Move model to GPU"]
    end
    
    subgraph "Inference"
        E --> F["Text generation with reduced memory/latency"]
    end
    
    classDef default stroke-width:2px;
```

Sources: [README.md:115-153]()

## Quick Start Implementation

DuoAttention can be easily integrated with HuggingFace models. Pre-trained attention patterns are available in the `attn_patterns` directory for the following models:
- Llama-2-7B-32K-Instruct
- Llama-3-8B-Instruct-Gradient-1048k
- Llama-3-8B-Instruct-Gradient-4194k
- Mistral-7B-Instruct-v0.2
- Mistral-7B-Instruct-v0.3
- Meta-Llama-3.1-8B-Instruct

Below is a step-by-step guide to enable DuoAttention on a pre-trained model:

```python
from duo_attn.utils import load_attn_pattern, sparsify_attention_heads
from duo_attn.patch import enable_duo_attention_eval
import transformers
import torch

# Load the model
model = transformers.AutoModelForCausalLM.from_pretrained(
    "models/Llama-3-8B-Instruct-Gradient-1048k",
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    attn_implementation="eager",
)

# Load the attention pattern
attn_heads, sink_size, recent_size = load_attn_pattern(
    "attn_patterns/Llama-3-8B-Instruct-Gradient-1048k/lr=0.02-reg=0.05-ctx=1000_32000-multi_passkey10"
)

# Sparsify attention heads
attn_heads, sparsity = sparsify_attention_heads(attn_heads, sparsity=0.5)

# Enable DuoAttention
enable_duo_attention_eval(
    model,
    attn_heads,
    sink_size=64,
    recent_size=256,
)

# Move model to GPU
model = model.cuda()

# Ready for inference!
```

This code does the following:
1. Loads a pre-trained model
2. Loads pre-trained attention patterns for identifying retrieval heads
3. Sparsifies the attention heads with a defined sparsity ratio (e.g., 0.5 means 50% of heads are retrieval heads)
4. Enables DuoAttention with specified sink and recent sizes for streaming heads
5. Moves the model to GPU for inference

Sources: [README.md:115-153]()

## DuoAttention Code Components

```mermaid
graph TD
    subgraph "DuoAttention API Components"
        utils["duo_attn.utils"] --> load["load_attn_pattern()"]
        utils --> sparsify["sparsify_attention_heads()"]
        patch["duo_attn.patch"] --> enable["enable_duo_attention_eval()"]
    end
    
    subgraph "DuoAttention Parameters"
        params["Key Parameters"] --> sink["sink_size: Number of tokens in attention sink"]
        params --> recent["recent_size: Number of recent tokens to attend to"]
        params --> spars["sparsity: Ratio of retrieval heads\n(0.25 for MHA, 0.5 for GQA recommended)"]
    end
    
    load --> sparsify
    sparsify --> enable
    sink --> enable
    recent --> enable
    
    classDef default stroke-width:2px;
```

Sources: [README.md:115-153]()

## Key API Functions

The DuoAttention implementation relies on three main API functions:

| Function | Module | Purpose | Parameters |
|----------|--------|---------|------------|
| `load_attn_pattern` | `duo_attn.utils` | Loads pre-trained attention patterns | `pattern_path`: Path to the attention pattern directory |
| `sparsify_attention_heads` | `duo_attn.utils` | Configures ratio of retrieval vs. streaming heads | `attn_heads`: Attention head data<br>`sparsity`: Target sparsity ratio |
| `enable_duo_attention_eval` | `duo_attn.patch` | Patches model to use DuoAttention | `model`: HF model<br>`attn_heads`: Sparsified patterns<br>`sink_size`: Size of attention sink<br>`recent_size`: Size of recent token cache |

Sources: [README.md:115-153]()

## Parameters and Recommendations

DuoAttention's performance can be tuned using these key parameters:

1. **Sparsity Ratio**: 
   - For MHA models (e.g., Llama-2): 0.25 (25% retrieval heads)
   - For GQA models (e.g., Llama-3, Mistral): 0.50 (50% retrieval heads)

2. **KV Cache Parameters**:
   - `sink_size`: Typically 64 (tokens in attention sink)
   - `recent_size`: Typically 256 (recent tokens to attend to)

These values offer a good balance between efficiency and accuracy based on evaluations shown in the [Performance Improvements](#7) page.

Sources: [README.md:175-208]()

## Demo Execution

After setting up the environment, you can run the DuoAttention demo on the Llama-3-8B model. The demo uses a W4A8KV4 quantized model with DuoAttention, supporting a context length of up to 3.3 million tokens on a single A100 GPU:

```bash
bash scripts/run_demo.sh
```

The demo showcases the memory efficiency of DuoAttention, particularly when combined with quantization techniques.

Sources: [README.md:155-160]()

## Demo Architecture

```mermaid
sequenceDiagram
    participant User
    participant run_demo.sh as "run_demo.sh"
    participant QServe as "QServe Quantization"
    participant DuoAttention as "DuoAttention"
    participant Model as "Llama-3-8B-4194k-w8a8kv4"
    
    User->>run_demo.sh: Execute demo script
    run_demo.sh->>QServe: Load quantized model (W8A8KV4)
    QServe->>Model: Initialize model
    run_demo.sh->>DuoAttention: load_attn_pattern()
    DuoAttention->>run_demo.sh: Return attention patterns
    run_demo.sh->>DuoAttention: sparsify_attention_heads()
    DuoAttention->>run_demo.sh: Return sparsified patterns
    run_demo.sh->>DuoAttention: enable_duo_attention_eval()
    DuoAttention->>Model: Patch model with DuoAttention
    run_demo.sh->>Model: Generate text with long context
    Model->>User: Return generated output
```

Sources: [README.md:155-160]()

## Memory Comparison

The following table shows the approximate memory usage for different configurations with a context length of 1M tokens for Llama-3-8B:

| Configuration | Decoding Memory Usage | Maximum Context Length (A100-80GB) |
|---------------|----------------------|-------------------------|
| Full Attention | ~150 GB | ~512K tokens |
| DuoAttention (50% retrieval) | ~80 GB | ~1M tokens |
| DuoAttention + W8A8KV4 | ~35 GB | ~3.3M tokens |

DuoAttention with quantization enables handling of extremely long contexts (up to 3.3M tokens) on a single A100 GPU, far beyond what's possible with standard attention mechanisms.

Sources: [README.md:193-214]()

---

