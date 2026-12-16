# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical overview of the TinyLlama project - a 1.1 billion parameter language model pretrained on 3 trillion tokens. It covers the model architecture, training methodology, available checkpoints, and potential applications. For setting up the environment, see [Installation and Dependencies](#1.1). For specific model checkpoints, refer to [Available Models](#1.2).

## Project Scope and Goals

TinyLlama aims to demonstrate that a compact 1.1B parameter model can achieve impressive capabilities when trained on a sufficiently large dataset (3 trillion tokens). The project showcases how proper optimization allows this extensive training to be completed in approximately 90 days using 16 A100-40G GPUs. TinyLlama adopts the same architecture and tokenizer as Llama 2, ensuring compatibility with the broader Llama ecosystem while maintaining a significantly smaller footprint.

```mermaid
graph TD
    subgraph "System Components"
        Model["TinyLlama Model"]
        Training["Training Pipeline"]
        Evaluation["Evaluation System"]
        Applications["Usage & Applications"]
    end
    
    subgraph "Model Architecture"
        Arch["Llama-compatible Architecture"]
        Params["1.1B Parameters"]
        Vocab["Llama 2 Tokenizer"]
    end
    
    subgraph "Training Data"
        SlimPajama["SlimPajama Dataset"]
        Starcoder["Starcoderdata"]
        Ratio["7:3 NL:Code Ratio"]
    end
    
    SlimPajama --> Training
    Starcoder --> Training
    Arch --> Model
    Params --> Model
    Vocab --> Model
    Training --> Model
    Model --> Evaluation
    Model --> Applications
```

Sources: [README.md:9-15]()

## Model Architecture

TinyLlama implements a scaled-down version of the Llama architecture with the following specifications:

- **Parameters**: 1.1 billion
- **Transformer Layers**: 22
- **Attention Mechanism**: Grouped Query Attention
- **Attention Heads**: 32 (organized into 4 query groups)
- **Embedding Size**: 2048
- **Intermediate Size (SwiGLU)**: 5632
- **Sequence Length**: 2048
- **Tokenizer**: Identical to Llama 2

```mermaid
graph TD
    subgraph "TinyLlama Model Architecture"
        Embed["Token Embeddings (wte)"]
        Layers["22 Transformer Layers"]
        LN["Final LayerNorm (ln_f)"]
        LMHead["Language Model Head (lm_head)"]
        
        subgraph "Attention Mechanism"
            GQA["Grouped Query Attention"]
            Heads["32 Attention Heads"]
            QG["4 Query Groups"]
        end
        
        subgraph "Dimensions"
            ES["Embedding Size: 2048"]
            IS["Intermediate Size: 5632"]
            HS["Head Size: 64"]
        end
    end
    
    Embed --> Layers
    Layers --> LN
    LN --> LMHead
    
    Attention --> Layers
    Dimensions --> Layers
    GQA --> Attention
    Heads --> Attention
    QG --> Attention
    ES --> Dimensions
    IS --> Dimensions
    HS --> Dimensions
```

Sources: [README.md:69-74]()

## Training Methodology

TinyLlama's training process involves several key components:

- **Data Sources**: SlimPajama (excluding GitHub subset) and Starcoderdata
- **Data Ratio**: 7:3 natural language to code
- **Batch Size**: 2 million tokens (2048 sequence length × 1024 batch size)
- **Learning Rate**: 4e-4 with cosine schedule and 2000 warmup steps
- **Total Training**: 3 trillion tokens (approximately 3 epochs over the ~950B token dataset)
- **Hardware**: 16 A100-40G GPUs

The training pipeline incorporates numerous optimizations to achieve high throughput (24k tokens/second/GPU):

```mermaid
flowchart TD
    subgraph "Data Processing"
        SP["SlimPajama Dataset"] --> PrepSP["prepare_slimpajama.py"]
        SC["Starcoderdata"] --> PrepSC["prepare_starcoder.py"]
        PrepSP --> TD["Tokenized Data"]
        PrepSC --> TD
    end
    
    subgraph "Pretraining System"
        TD --> PT["pretrain/tinyllama.py"]
        PT --> |"FSDP"| Dist["Distributed Training"]
        Dist --> Opt["Optimizations"]
        Opt --> |"Flash Attention 2"| FA
        Opt --> |"Fused LayerNorm"| FLN
        Opt --> |"Fused SwiGLU"| FS
        Opt --> |"Fused Rotary PE"| FRPE
        FA & FLN & FS & FRPE --> Ckpt["Checkpoints"]
    end
    
    subgraph "Fine-tuning"
        Ckpt --> SFT["sft/finetune.py"]
        OASST["OpenAssistant Dataset"] --> SFT
        SFT --> ChatModel["TinyLlama-Chat Models"]
    end
```

Sources: [README.md:66-88](), [README.md:91-100](), [README.md:127-128]()

## Available Models and Checkpoints

The TinyLlama project provides both base models (at different training milestones) and fine-tuned chat models:

| Type | Model Name | Tokens | Training Step | Commonsense Avg |
|------|------------|--------|--------------|-----------------|
| Base | intermediate-step-50k-105b | 105B | 50k | 46.11 |
| Base | intermediate-step-240k-503b | 503B | 240K | 48.28 |
| Base | intermediate-step-480k-1T | 1T | 480k | 50.22 |
| Base | intermediate-step-715k-1.5T | 1.5T | 715k | 51.28 |
| Base | intermediate-step-955k-2T | 2T | 955k | 51.64 |
| Base | intermediate-step-1195k-2.5T | 2.5T | 1195k | 53.86 |
| Base | intermediate-step-1431k-3T | 3T | 1431k | 52.99 |
| Chat | Chat-v0.1 | 503B base | 240K | 49.57 |
| Chat | Chat-v0.3 | 1T base | 480K | 51.36 |
| Chat | Chat-v0.4 | 1.5T base | 715K | 52.30 |

```mermaid
graph TD
    subgraph "Model Progression"
        B1["Base: 105B tokens"]
        B2["Base: 503B tokens"]
        B3["Base: 1T tokens"]
        B4["Base: 1.5T tokens"]
        B5["Base: 2T tokens"]
        B6["Base: 2.5T tokens"]
        B7["Base: 3T tokens (Final)"]
        
        C1["Chat-V0.1"]
        C2["Chat-V0.3"]
        C3["Chat-V0.4"]
    end
    
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
    B2 --> C1
    B3 --> C2
    B4 --> C3
    
    subgraph "Evaluation"
        Eval["EVAL.md Benchmarks"]
    end
    
    B1 & B2 & B3 & B4 & B5 & B6 & B7 & C1 & C2 & C3 --> Eval
```

Sources: [README.md:31-52]()

## Performance Benchmarks

TinyLlama achieves impressive efficiency in both training and inference:

| Metric | Value | Details |
|--------|-------|---------|
| Training Throughput | 24k tokens/sec/GPU | A100-40G GPU |
| Model Flops Utilization | 56% | Without activation checkpointing |
| A100 GPU Hours (300B tokens) | 3,456 | vs. 4,830 for Pythia-1.0B |
| Inference (llama.cpp) | 71.8 tokens/sec | Mac M2, 4-bit inference, batch size 1 |
| Inference (vLLM) | 7,094.5 tokens/sec | A40 GPU, batch size 100 |

These metrics demonstrate that TinyLlama delivers exceptional performance across different hardware configurations, making it feasible to train or use on consumer-grade hardware like RTX 3090/4090 GPUs with smaller batch sizes.

Sources: [README.md:102-120]()

## Applications and Use Cases

TinyLlama's compact yet capable design enables several key applications:

1. **Speculative Decoding Assistant**: Helps accelerate larger models by predicting initial tokens
2. **Edge Computing**: The 4-bit quantized model weighs only 637MB, enabling deployment on devices with restricted memory
3. **Real-time Applications**: Suitable for applications requiring low-latency responses, such as video game dialogue
4. **Reference Implementation**: Serves as a practical reference for enthusiasts interested in pretraining language models under 5B parameters

```mermaid
graph TD
    subgraph "TinyLlama Models"
        Base["Base Models"]
        Chat["Chat Models"]
    end
    
    subgraph "Inference Methods"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        LlamaCPP["llama.cpp"]
        SpecDec["speculative_decoding/"]
    end
    
    subgraph "Applications"
        GradioUI["Gradio Chat Interface"]
        EdgeDev["Edge Devices"]
        SpecAsst["Speculative Assistance"]
        Games["Real-time Applications"]
    end
    
    Base --> HF & VLLM & LlamaCPP & SpecDec
    Chat --> HF & VLLM & LlamaCPP
    
    HF --> GradioUI
    LlamaCPP --> EdgeDev
    SpecDec --> SpecAsst
    HF & VLLM & LlamaCPP --> Games
```

Sources: [README.md:58-64](), [README.md:19-20](), [README.md:114-120]()

The TinyLlama project demonstrates that even relatively small language models can achieve meaningful capabilities when trained on sufficient data with appropriate optimizations. This makes advanced language model technology more accessible to researchers and developers with limited computational resources.

Sources: [README.md:9-15](), [README.md:58-64](), [README.md:177-188]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRETRAIN.md](PRETRAIN.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the TinyLlama environment, including all required dependencies and environment configuration. It covers the installation process from scratch, focusing on the specific requirements needed to support TinyLlama's high-performance training and inference capabilities.

For information about the available models after installation, see [Available Models](#1.2).

## System Requirements

TinyLlama has been optimized to run efficiently on modern GPUs while maintaining reasonable resource requirements.

### Hardware Requirements

```mermaid
graph TD
    Hardware["Hardware Requirements"]
    Hardware --> GPU["GPU"]
    Hardware --> RAM["RAM"]
    Hardware --> Storage["Storage"]
    
    GPU --> TrainingGPU["Training GPUs:\n- A100-40G (recommended)\n- RTX 3090/4090 (smaller batch size)"]
    GPU --> InferenceGPU["Inference GPUs:\n- A40\n- Consumer GPUs\n- Apple Silicon (via llama.cpp)"]
    
    RAM --> TrainingRAM["Training RAM:\n≥ 40GB GPU RAM for optimal batch size"]
    RAM --> InferenceRAM["Inference RAM:\n- 16GB for quantized models\n- More for full precision"]
    
    Storage --> DataStorage["Data Storage:\n~2.8TB for full dataset\n- SlimPajama: 893GB\n- Starcoderdata: 290GB\n- Processed data: ~1.8TB"]
    Storage --> ModelStorage["Model Storage:\n~2.1GB for base model\n~637MB for 4-bit quantized"]
```

Sources: [README.md:68-80](), [README.md:106-120](), [PRETRAIN.md:46-56]()

### CUDA Requirements

TinyLlama requires CUDA 11.8 for optimal compatibility with the acceleration libraries used throughout the codebase.

Sources: [PRETRAIN.md:4]()

## Installation Process

The TinyLlama installation process involves several steps to ensure all dependencies and optimization libraries are properly configured.

```mermaid
flowchart TD
    subgraph "Installation Process"
        Start["Start Installation"] --> CUDA["Install CUDA 11.8"]
        CUDA --> PyTorch["Install PyTorch Nightly"]
        PyTorch --> XFormers["Build XFormers from Source"]
        XFormers --> FlashAttention["Install Flash-Attention 2"]
        FlashAttention --> FusedOps["Install Fused Operators"]
        FusedOps --> Requirements["Install Remaining Dependencies"]
        Requirements --> End["Installation Complete"]
    end
```

Sources: [PRETRAIN.md:3-35]()

### 1. Install PyTorch Nightly

TinyLlama requires PyTorch version 2.1.0dev or higher to support the advanced optimization techniques used throughout the codebase.

```bash
pip install --index-url https://download.pytorch.org/whl/nightly/cu118 --pre 'torch>=2.1.0dev'
```

Sources: [PRETRAIN.md:5-8]()

### 2. Build XFormers from Source

As of the time of writing, XFormers does not provide pre-built binaries for PyTorch 2.1, necessitating a build from source:

```bash
pip uninstall ninja -y && pip install ninja -U
pip install -v -U git+https://github.com/facebookresearch/xformers.git@main#egg=xformers
```

Sources: [PRETRAIN.md:9-14]()

### 3. Install Flash-Attention 2 and Fused Operators

Flash-Attention 2 and several fused operators are critical for TinyLlama's training performance:

```bash
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention
python setup.py install
cd csrc/rotary && pip install .
cd ../layer_norm && pip install .
cd ../xentropy && pip install .
cd ../.. && rm -rf flash-attention
```

Sources: [PRETRAIN.md:17-26]()

### 4. Install Remaining Dependencies

Complete the installation by installing the remaining dependencies:

```bash
pip install -r requirements.txt tokenizers sentencepiece
```

Sources: [PRETRAIN.md:28-30]()

## Dependency Overview

TinyLlama's dependencies can be categorized into several groups based on their purpose in the system.

### Core Dependencies

These foundational libraries power TinyLlama's basic functionalities:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | >=2.1.0dev | Neural network framework |
| lightning | 2.1.2 | Training framework |
| tokenizers | latest | Tokenization support |
| sentencepiece | 0.1.99 | Tokenization support |
| pandas | latest | Data manipulation |
| pyarrow | latest | Efficient data storage |
| wandb | 0.15.3 | Experiment tracking |

Sources: [requirements.txt:1-10]()

### Optimization Dependencies

These dependencies enable TinyLlama's high training throughput and efficiency:

| Dependency | Purpose |
|------------|---------|
| XFormers | Provides fused SwiGLU implementation |
| Flash-Attention 2 | Efficient attention implementation |
| Fused rotary positional embedding | Optimized positional encoding |
| Fused layer normalization | Faster layer normalization |
| Fused cross entropy loss | Optimized loss calculation |

Sources: [README.md:92-100](), [PRETRAIN.md:17-26]()

### Finetuning Dependencies

These additional dependencies are required for fine-tuning TinyLlama models:

| Dependency | Version | Purpose |
|------------|---------|---------|
| bitsandbytes | 0.40.0 | Quantization support |
| transformers | 4.31.0 | Hugging Face model compatibility |
| peft | 0.4.0 | Parameter-Efficient Fine-Tuning |
| accelerate | 0.21.0 | Distributed training support |
| einops | 0.6.1 | Tensor operations |
| evaluate | 0.4.0 | Model evaluation |
| scikit-learn | 1.2.2 | Metrics calculation |

Sources: [requirements.txt:12-29]()

## Architecture-Specific Optimizations

TinyLlama implements several optimization techniques that directly impact its dependency requirements.

```mermaid
graph TD
    subgraph "TinyLlama Optimization Components"
        FSDP["Fully Sharded Data Parallel (FSDP)"]
        FA2["Flash Attention 2"]
        FLN["Fused LayerNorm"]
        FSG["Fused SwiGLU"]
        FCEL["Fused Cross Entropy Loss"]
        FRPE["Fused Rotary Positional Embedding"]
    end
    
    FSDP --> |"Enables"| MultiGPU["Multi-GPU Training"]
    FSDP --> |"Enables"| MultiNode["Multi-Node Training"]
    
    FA2 --> |"Provides"| AttentionOpt["Optimized Attention"]
    FLN --> |"Provides"| NormOpt["Optimized Normalization"]
    FSG --> |"Provides"| ActivationOpt["Optimized Activation"]
    FCEL --> |"Provides"| LossOpt["Optimized Loss Calculation"]
    FRPE --> |"Provides"| PositionOpt["Optimized Positional Encoding"]
    
    AttentionOpt & NormOpt & ActivationOpt & LossOpt & PositionOpt --> |"Result in"| Performance["24k tokens/sec/A100-40G\n56% Model FLOPS Utilization"]
```

Sources: [README.md:90-100](), [README.md:102-110]()

## Verification

After installation, you can verify that all dependencies are correctly installed by running the provided training or inference scripts with minimal data.

### Expected Performance

With all optimizations enabled, you should achieve the following performance metrics:

- **Training throughput**: ~24k tokens per second per A100-40G GPU
- **Model FLOPS utilization**: ~56% without activation checkpointing
- **Training time for 22B tokens**: ~32 hours with 8 A100s
- **Inference throughput (llama.cpp)**: ~71.8 tokens/sec on Mac M2
- **Inference throughput (vLLM)**: ~7094.5 tokens/sec on A40 GPU

Sources: [README.md:102-120]()

## Troubleshooting

### Common Installation Issues

- **XFormers Build Failures**: The XFormers installation may take ≥5 minutes and show warnings. This is normal behavior.
- **CUDA Version Mismatch**: Ensure you're using CUDA 11.8 as specified in the requirements.
- **Memory Issues During Training**: If encountering OOM errors, reduce the batch size parameter.

Sources: [PRETRAIN.md:31-34]()

---

# Page: Available Models

# Available Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [README.md](README.md)

</details>



## Purpose
This document provides a comprehensive overview of all available TinyLlama models, including base pretrained models and chat models fine-tuned for conversational use cases. It details model checkpoints released at different training stages, their respective token counts, and performance metrics. For information about the underlying model architecture, see [Model Architecture](#2).

## Overview of TinyLlama Models

TinyLlama is a collection of 1.1B parameter language models trained on up to 3 trillion tokens. The project follows a progressive release strategy, publishing intermediate checkpoints at various stages of training along with fine-tuned chat models derived from selected base checkpoints.

All TinyLlama models share the same architecture specifications:
- 1.1B parameters total
- 22 transformer layers
- 32 attention heads with 4 query groups (Grouped Query Attention)
- Embedding size: 2048
- Intermediate size (SwiGLU): 5632

Sources: [README.md:71-74]()

## Base Models

Base models represent the core pretrained TinyLlama models released at different checkpoints during the training process. Each checkpoint corresponds to a specific number of tokens processed during training.

```mermaid
flowchart LR
    subgraph "TinyLlama Base Model Progression"
        direction LR
        B1["TinyLlama-1.1B-step-50k-105b
        (105B tokens)"]
        B2["TinyLlama-1.1B-step-240k-503b
        (503B tokens)"]
        B3["TinyLlama-1.1B-step-480k-1T
        (1T tokens)"]
        B4["TinyLlama-1.1B-step-715k-1.5T
        (1.5T tokens)"]
        B5["TinyLlama-1.1B-step-955k-2T
        (2T tokens)"]
        B6["TinyLlama-1.1B-step-1195k-2.5T
        (2.5T tokens)"]
        B7["TinyLlama-1.1B-step-1431k-3T
        (3T tokens)"]
    end
    
    B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
```

The following table provides details on all available base models:

| Model Name | Training Tokens | Training Steps | HuggingFace Repository |
|------------|-----------------|----------------|------------------------|
| TinyLlama-1.1B-step-50k-105b | 105B | 50k | PY007/TinyLlama-1.1B-step-50K-105b |
| TinyLlama-1.1B-step-240k-503b | 503B | 240k | PY007/TinyLlama-1.1B-intermediate-step-240k-503b |
| TinyLlama-1.1B-step-480k-1T | 1T | 480k | PY007/TinyLlama-1.1B-intermediate-step-480k-1T |
| TinyLlama-1.1B-step-715k-1.5T | 1.5T | 715k | PY007/TinyLlama-1.1B-intermediate-step-715k-1.5T |
| TinyLlama-1.1B-step-955k-2T | 2T | 955k | TinyLlama/TinyLlama-1.1B-intermediate-step-955k-token-2T |
| TinyLlama-1.1B-step-1195k-2.5T | 2.5T | 1195k | TinyLlama/TinyLlama-1.1B-intermediate-step-1195k-token-2.5T |
| TinyLlama-1.1B-step-1431k-3T | 3T | 1431k | TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T |

Sources: [README.md:31-42]()

## Chat Models

Chat models are fine-tuned versions of the base models, specifically optimized for conversational applications. These models are fine-tuned on the [OpenAssistant-Guanaco dataset](https://huggingface.co/datasets/timdettmers/openassistant-guanaco) using the scripts in the `sft` directory.

```mermaid
flowchart TD
    subgraph "Base Models"
        B2["TinyLlama-1.1B-step-240k-503b
        (503B tokens)"]
        B3["TinyLlama-1.1B-step-480k-1T
        (1T tokens)"]
        B4["TinyLlama-1.1B-step-715k-1.5T
        (1.5T tokens)"]
    end
    
    subgraph "Chat Models"
        C1["TinyLlama-1.1B-Chat-v0.1"]
        C3["TinyLlama-1.1B-Chat-v0.3"]
        C4["TinyLlama-1.1B-Chat-v0.4"]
    end
    
    B2 -->|"sft/finetune.py"| C1
    B3 -->|"sft/finetune.py"| C3
    B4 -->|"sft/finetune.py"| C4
```

The following table provides details on all available chat models:

| Model Name | Base Model (Tokens) | HuggingFace Repository |
|------------|---------------------|------------------------|
| TinyLlama-1.1B-Chat-v0.1 | 503B | PY007/TinyLlama-1.1B-Chat-v0.1 |
| TinyLlama-1.1B-Chat-v0.3 | 1T | PY007/TinyLlama-1.1B-Chat-v0.3 |
| TinyLlama-1.1B-Chat-v0.4 | 1.5T | TinyLlama/TinyLlama-1.1B-Chat-v0.4 |

Sources: [README.md:46-52](), [README.md:126-127]()

## Performance Metrics

The performance of TinyLlama models generally improves with increased training tokens. Below are the evaluation results on various benchmarks.

### GPT4All Benchmark Results

GPT4All benchmarks measure commonsense reasoning ability across multiple tasks.

#### Base Models Performance

| Model | Tokens | HellaSwag | OBQA | WinoGrande | ARC-C | ARC-E | BoolQ | PIQA | Average |
|-------|--------|-----------|------|------------|-------|-------|-------|------|---------|
| Pythia-1.0B (baseline) | 300B | 47.16 | 31.40 | 53.43 | 27.05 | 48.99 | 60.83 | 69.21 | 48.30 |
| TinyLlama-1.1B (105B) | 105B | 43.50 | 29.80 | 53.28 | 24.32 | 44.91 | 59.66 | 67.30 | 46.11 |
| TinyLlama-1.1B (503B) | 503B | 49.56 | 31.40 | 55.80 | 26.54 | 48.32 | 56.91 | 69.42 | 48.28 |
| TinyLlama-1.1B (1T) | 1T | 52.54 | 33.40 | 55.96 | 27.82 | 52.36 | 59.54 | 69.91 | 50.22 |
| TinyLlama-1.1B (1.5T) | 1.5T | 53.68 | 35.20 | 58.33 | 29.18 | 51.89 | 59.08 | 71.65 | 51.29 |
| TinyLlama-1.1B (2T) | 2T | 54.63 | 33.40 | 56.83 | 28.07 | 54.67 | 63.21 | 70.67 | 51.64 |
| TinyLlama-1.1B (2.5T) | 2.5T | 58.96 | 34.40 | 58.72 | 31.91 | 56.78 | 63.21 | 73.07 | 53.86 |
| TinyLlama-1.1B (3T) | 3T | 59.20 | 36.00 | 59.12 | 30.12 | 55.25 | 57.83 | 73.29 | 52.99 |

```mermaid
flowchart LR
    subgraph "GPT4All Average Performance Progression"
        direction LR
        P["Pythia-1.0B (300B tokens)
        48.30%"]
        T1["TinyLlama (105B)
        46.11%"]
        T2["TinyLlama (503B)
        48.28%"]
        T3["TinyLlama (1T)
        50.22%"]
        T4["TinyLlama (1.5T)
        51.29%"]
        T5["TinyLlama (2T)
        51.64%"]
        T6["TinyLlama (2.5T)
        53.86%"]
        T7["TinyLlama (3T)
        52.99%"]
    end
    
    P --> T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7
```

#### Chat Models Performance

| Model | Base Tokens | HellaSwag | OBQA | WinoGrande | ARC-C | ARC-E | BoolQ | PIQA | Average |
|-------|-------------|-----------|------|------------|-------|-------|-------|------|---------|
| TinyLlama-1.1B-Chat-v0.1 | 503B | 53.81 | 32.20 | 55.01 | 28.67 | 49.62 | 58.04 | 69.64 | 49.57 |
| TinyLlama-1.1B-Chat-v0.3 | 1T | 56.81 | 34.20 | 55.80 | 30.03 | 53.20 | 59.57 | 69.91 | 51.36 |
| TinyLlama-1.1B-Chat-v0.4 | 1.5T | 58.59 | 35.40 | 58.80 | 30.80 | 54.04 | 57.31 | 71.16 | 52.30 |

Sources: [EVAL.md:3-31]()

### Instruct-Eval Benchmark Results

Instruct-Eval benchmarks focus on problem-solving capabilities across various tasks.

| Model | Tokens | MMLU | BBH | HumanEval | DROP |
|-------|--------|------|-----|-----------|------|
| Pythia-1.0B | 300B | 25.70 | 28.19 | 1.83 | 4.25 |
| TinyLlama-1.1B (105B) | 105B | 26.45 | 28.82 | 5.49 | 11.42 |
| TinyLlama-1.1B (503B) | 503B | 26.16 | 28.83 | 4.88 | 12.43 |
| TinyLlama-1.1B (1T) | 1T | 24.65 | 29.21 | 6.10 | 13.03 |
| TinyLlama-1.1B (1.5T) | 1.5T | 24.85 | 28.20 | 7.93 | 14.43 |
| TinyLlama-1.1B (2T) | 2T | 25.97 | 29.07 | 6.71 | 13.14 |
| TinyLlama-1.1B (2.5T) | 2.5T | 25.92 | 29.32 | 9.15 | 15.45 |

Sources: [EVAL.md:43-56]()

## Using TinyLlama Models

All TinyLlama models are available on Hugging Face and can be loaded using the Transformers library.

### Loading Models

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load a base model
model_id = "TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T"
model = AutoModelForCausalLM.from_pretrained(model_id)
tokenizer = AutoTokenizer.from_pretrained(model_id)

# Load a chat model
chat_model_id = "TinyLlama/TinyLlama-1.1B-Chat-v0.4"
chat_model = AutoModelForCausalLM.from_pretrained(chat_model_id)
chat_tokenizer = AutoTokenizer.from_pretrained(chat_model_id)
```

### Evaluation

For evaluating models using the lm-eval-harness:

```bash
python main.py \
    --model hf-causal \
    --model_args pretrained=TinyLlama/TinyLlama-1.1B-Chat-v0.4,dtype="float" \
    --tasks hellaswag,openbookqa,winogrande,arc_easy,arc_challenge,boolq,piqa \
    --device cuda:0 --batch_size 32
```

For Instruct-Eval benchmarks:

```bash
CUDA_VISIBLE_DEVICES=0 python main.py mmlu --model_name llama --model_path TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T
```

Sources: [EVAL.md:32-39](), [EVAL.md:57-62]()

## Model Applications and Deployment

```mermaid
flowchart TD
    subgraph "TinyLlama Models"
        BaseModels["Base Models"]
        ChatModels["Chat Models"]
    end
    
    subgraph "Inference Frameworks"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        LlamaCPP["llama.cpp"]
    end
    
    subgraph "Applications"
        SpecDec["Speculative Decoding
        for larger models"]
        Edge["Edge Deployment
        (637MB with 4-bit quantization)"]
        RealTime["Real-time Dialogue
        in applications"]
        ChatInterface["Chat Interface
        (Gradio Demo)"]
    end
    
    BaseModels --> HF
    BaseModels --> VLLM
    BaseModels --> LlamaCPP
    ChatModels --> HF
    ChatModels --> VLLM
    ChatModels --> LlamaCPP
    
    HF --> ChatInterface
    HF --> SpecDec
    VLLM --> RealTime
    LlamaCPP --> Edge
```

TinyLlama models, despite their compact size (1.1B parameters), are suitable for various applications:

1. **Speculative Decoding Assistant**: Help larger models generate content more efficiently (see `speculative_decoding` directory)
2. **Edge Computing**: Deploy on devices with limited memory (4-bit quantized models only require 637MB)
3. **Real-time Applications**: Enable responsive dialogue generation in video games or interactive applications
4. **Chat Interfaces**: Power conversational AI applications using the fine-tuned chat models

### Inference Performance

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

Sources: [README.md:58-63](), [README.md:114-120]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lit_gpt/config.py](lit_gpt/config.py)
- [lit_gpt/model.py](lit_gpt/model.py)

</details>



This document describes the technical architecture of the TinyLlama model, including its structure, components, and configuration details. For information about the tokenizer used in TinyLlama, see [Tokenizer](#2.1). For specific configuration options available when using the model, see [Model Configuration](#2.2).

TinyLlama is a 1.1B parameter language model that adopts the same architecture as Llama 2 but at a smaller scale. It maintains the key architectural features of larger Llama models while being compact enough for applications with limited computational resources.

## Overview

TinyLlama follows the standard decoder-only transformer architecture with several optimizations that make it efficient while maintaining strong performance. The model consists of an embedding layer, a stack of transformer blocks, and an output layer (language model head).

```mermaid
graph TD
    subgraph "TinyLlama Model Architecture"
        Input["Input Tokens"] --> Embed["Token Embeddings (wte)"]
        Embed --> Blocks["Transformer Blocks (22 layers)"]
        Blocks --> LN["Final Layer Normalization (ln_f)"]
        LN --> LMHead["Language Model Head (lm_head)"]
        LMHead --> Output["Output Logits"]
    end
```

Sources: [README.md:15-15](), [lit_gpt/model.py:22-114]()

## Key Specifications

TinyLlama has the following key architectural specifications:

| Feature | Value |
|---------|-------|
| Parameters | 1.1B |
| Layers | 22 |
| Attention Heads | 32 |
| Query Groups | 4 |
| Embedding Size | 2048 |
| Intermediate Size (MLP) | 5632 |
| Context Length | 2048 tokens |
| Attention Variant | Grouped Query Attention (GQA) |

Sources: [README.md:69-77](), [lit_gpt/config.py:246-265]()

## Detailed Architecture

The following diagram shows the detailed architecture of TinyLlama, including the internal components of the transformer blocks:

```mermaid
graph TD
    subgraph "TinyLlama Architecture Details"
        Input["Input Tokens"] --> Embed["Token Embeddings (wte)"]
        
        subgraph "Transformer Block x 22"
            Embed --> Norm1["Layer Normalization (norm_1)"]
            Norm1 --> Attn["Attention Layer (attn)"]
            Attn --> Add1["Add & Residual"]
            Add1 --> Norm2["Layer Normalization (norm_2)"]
            Norm2 --> MLP["MLP Layer (mlp)"]
            MLP --> Add2["Add & Residual"]
        end
        
        Add2 --> FinalNorm["Final Layer Normalization (ln_f)"]
        FinalNorm --> LMHead["Language Model Head (lm_head)"]
        LMHead --> Output["Output Logits"]
    end
```

Sources: [lit_gpt/model.py:22-39](), [lit_gpt/model.py:150-183]()

## Core Components

### 1. Token Embeddings

The token embedding layer (`wte`) converts input token IDs into continuous vector representations. For TinyLlama, these embeddings have a dimension of 2048.

```mermaid
graph LR
    subgraph "Token Embedding Layer"
        TokenIDs["Token IDs"] --> Embedding["Embedding Lookup (wte)"]
        Embedding --> EmbeddingVectors["Embedding Vectors (dimension=2048)"]
    end
```

Sources: [lit_gpt/model.py:31-31]()

### 2. Transformer Block

TinyLlama uses 22 transformer blocks, each following a standard structure with attention and MLP sub-layers. Each block implements the following operations:

1. Input normalization using RMSNorm
2. Self-attention computation
3. Residual connection
4. Second normalization
5. MLP computation
6. Second residual connection

```mermaid
graph TD
    subgraph "Transformer Block"
        In["Input"] --> Norm1["RMSNorm (norm_1)"]
        Norm1 --> Attn["Causal Self-Attention (attn)"]
        In --> Add1["Add"]
        Attn --> Add1
        Add1 --> Norm2["RMSNorm (norm_2)"]
        Norm2 --> MLP["LLaMA MLP (SwiGLU)"]
        Add1 --> Add2["Add"]
        MLP --> Add2
        Add2 --> Out["Output"]
    end
```

Sources: [lit_gpt/model.py:150-183]()

### 3. Attention Mechanism

TinyLlama uses Grouped Query Attention (GQA), a more efficient alternative to Multi-Head Attention that reduces memory requirements while maintaining performance. The key difference is that multiple query heads share the same key and value heads.

In TinyLlama:
- There are 32 total attention heads
- These are organized into 4 query groups
- Each query group has 8 query heads sharing the same key and value heads

```mermaid
graph TD
    subgraph "Grouped Query Attention (GQA)"
        Input["Input"] --> QKV["QKV Projection (attn)"]
        QKV --> Split["Split into Q, K, V"]
        
        subgraph "Query Groups (4)"
            Split --> Q["Query Heads (8 per group)"]
            Split --> K["Key Heads (1 per group)"]
            Split --> V["Value Heads (1 per group)"]
        end
        
        Q --> ScaledDotProduct["Scaled Dot-Product Attention"]
        K --> ScaledDotProduct
        V --> ScaledDotProduct
        ScaledDotProduct --> Concat["Concatenate Heads"]
        Concat --> ProjOut["Output Projection (proj)"]
    end
```

Sources: [lit_gpt/model.py:186-266](), [lit_gpt/model.py:210-214](), [lit_gpt/config.py:246-265]()

### 4. Rotary Positional Embeddings (RoPE)

TinyLlama uses Rotary Positional Embeddings (RoPE) to incorporate positional information. This technique applies a rotation to the query and key embeddings based on their positions, enabling better handling of relative positions.

```mermaid
graph LR
    subgraph "Rotary Positional Embeddings"
        Q["Query Vectors"] --> ApplyRoPE["apply_rotary_emb_func"]
        K["Key Vectors"] --> ApplyRoPE
        RotMatrix["Rotation Matrices (cos, sin)"] --> ApplyRoPE
        ApplyRoPE --> QRoped["Position-Encoded Q"]
        ApplyRoPE --> KRoped["Position-Encoded K"]
    end
```

Sources: [lit_gpt/model.py:230-235](), [lit_gpt/model.py:321-347]()

### 5. MLP Block

TinyLlama uses the LLaMA MLP architecture with SwiGLU activation, which consists of:

1. Two linear projections from input dimension to intermediate dimension
2. SiLU activation on one of the projections
3. Element-wise multiplication of the two projected vectors
4. Final linear projection back to input dimension

The SwiGLU implementation comes from the xformers library for performance optimization.

```mermaid
graph TD
    subgraph "LLaMA MLP with SwiGLU"
        Input["Input (dim=2048)"] --> SwiGLU["SwiGLU (from xformers)"]
        SwiGLU --> Output["Output (dim=2048)"]
    end
```

Sources: [lit_gpt/model.py:306-318](), [lit_gpt/config.py:262-262]()

### 6. Normalization

TinyLlama uses RMSNorm (Root Mean Square Layer Normalization) for all normalization layers. This is a simplified variant of Layer Normalization that only uses root mean square statistics, making it more efficient.

```mermaid
graph LR
    subgraph "RMSNorm"
        Input["Input"] --> RMS["Calculate RMS"]
        Input --> Scale["Scale by RMS⁻¹"]
        RMS --> Scale
        Scale --> Gamma["Multiply by Gamma Parameters"]
        Gamma --> Output["Normalized Output"]
    end
```

Sources: [lit_gpt/config.py:261-261]()

### 7. Language Model Head

The final layer of TinyLlama is the language model head, which projects the model's hidden states to logits over the vocabulary. It consists of a linear layer without bias.

```mermaid
graph LR
    subgraph "Language Model Head"
        Hidden["Hidden States (dim=2048)"] --> Linear["Linear Projection (lm_head)"]
        Linear --> Logits["Logits (dim=padded_vocab_size)"]
    end
```

Sources: [lit_gpt/model.py:28-28](), [lit_gpt/model.py:112-112]()

## Model Implementation Details

The TinyLlama model is implemented in the `GPT` class in [lit_gpt/model.py](), which consists of:

1. `transformer.wte`: Token embedding layer
2. `transformer.h`: List of transformer blocks
3. `transformer.ln_f`: Final layer normalization
4. `lm_head`: Output projection to vocabulary

Each transformer block (`Block` class) contains:
- `norm_1`: First normalization layer
- `attn`: Attention layer
- `norm_2`: Second normalization layer
- `mlp`: MLP layer

The attention mechanism is implemented in the `CausalSelfAttention` class, which:
- Projects input to query, key, and value
- Applies rotary positional embeddings
- Computes attention scores
- Projects outputs back to hidden dimension

For inference, the model supports key-value caching to avoid redundant computation across generation steps.

Sources: [lit_gpt/model.py:22-114](), [lit_gpt/model.py:150-183](), [lit_gpt/model.py:186-291]()

## Configuration

TinyLlama's configuration is defined in the `Config` class from [lit_gpt/config.py]() with the specific settings for the 1.1B model defined on lines 246-265. The model uses the following key configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `block_size` | 2048 | Maximum context length |
| `vocab_size` | 32000 | Vocabulary size |
| `n_layer` | 22 | Number of transformer layers |
| `n_head` | 32 | Number of attention heads |
| `n_embd` | 2048 | Embedding dimension |
| `rotary_percentage` | 1.0 | Fraction of head dimension for RoPE |
| `parallel_residual` | False | Whether to use parallel residual connections |
| `bias` | False | Whether to use bias in linear layers |
| `_norm_class` | "FusedRMSNorm" | Normalization type |
| `_mlp_class` | "LLaMAMLP" | MLP architecture |
| `intermediate_size` | 5632 | Intermediate dimension in MLP |
| `n_query_groups` | 4 | Number of query groups for GQA |

Sources: [lit_gpt/config.py:246-265]()

## Performance Optimizations

TinyLlama incorporates several performance optimizations:

1. **Flash Attention 2**: Efficient attention implementation for faster training and inference
2. **Fused LayerNorm**: Optimized normalization computation
3. **Fused SwiGLU**: Faster MLP computation from xformers
4. **Fused Rotary Positional Embedding**: Optimized RoPE implementation
5. **Grouped Query Attention**: Memory-efficient attention variant

These optimizations contribute to TinyLlama's efficiency, allowing it to achieve high throughput during both training and inference.

Sources: [README.md:90-100]()

## Model Size and Efficiency

At 1.1B parameters, TinyLlama is significantly smaller than most modern language models while maintaining strong capabilities. This makes it suitable for:

1. Speculative decoding to accelerate larger models
2. Edge deployment with limited resources
3. Real-time applications requiring low latency

The model can be efficiently quantized to further reduce its memory footprint, with the 4-bit quantized version requiring only 637MB of storage.

Sources: [README.md:58-63]()

---

# Page: Tokenizer

# Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lit_gpt/tokenizer.py](lit_gpt/tokenizer.py)

</details>



This document details the tokenization process and implementation used in the TinyLlama project. The tokenizer converts between human-readable text and the numerical token IDs that the neural network processes. For information about the broader model architecture, see [Model Architecture](#2).

## Purpose and Scope

The tokenizer serves as the critical interface between natural language and the model's numerical representation system. TinyLlama uses the same tokenizer as Llama 2, ensuring compatibility with the broader Llama ecosystem. This document covers:

- The tokenizer architecture and implementation
- Available backend options (SentencePiece and HuggingFace)
- Tokenization and detokenization processes
- Special token handling
- Usage examples

Sources: [README.md:15]()

## Tokenizer Architecture

The TinyLlama tokenizer is implemented as the `Tokenizer` class in the codebase, supporting two different backend implementations while providing a unified interface to the rest of the system.

```mermaid
graph TD
    A["Tokenizer Class"] --> B{"Backend Selection"}
    B -->|"tokenizer.model file exists"| C["SentencePiece Backend"]
    B -->|"tokenizer.json file exists"| D["HuggingFace Backend"]
    C --> E["Common Interface"]
    D --> E
    E --> F["encode()"]
    E --> G["decode()"]
    E --> H["token_to_id()"]
    E --> I["vocab_size property"]
```

The tokenizer automatically selects the appropriate backend based on the files present in the checkpoint directory:
- If a `tokenizer.model` file is found, it uses the SentencePiece backend
- If a `tokenizer.json` file is found, it uses the HuggingFace Tokenizers backend

Sources: [lit_gpt/tokenizer.py:8-29]()

## Tokenization Process

The tokenization process in TinyLlama converts between text and token IDs as follows:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Backend
    
    User->>Tokenizer: initialize(checkpoint_dir)
    alt SentencePiece
        Tokenizer->>Backend: Load .model file
    else HuggingFace
        Tokenizer->>Backend: Load .json file
    end
    
    User->>Tokenizer: encode(string, options)
    Tokenizer->>Backend: Process text
    Backend-->>Tokenizer: Raw token IDs
    Tokenizer->>Tokenizer: Add special tokens
    Tokenizer->>Tokenizer: Apply length constraints
    Tokenizer-->>User: Token tensor
    
    User->>Tokenizer: decode(tensor)
    Tokenizer->>Backend: Convert IDs to text
    Backend-->>Tokenizer: Decoded text
    Tokenizer-->>User: Final text
```

During encoding, the tokenizer:
1. Processes the input text through the selected backend
2. Adds special tokens (BOS/EOS) as requested
3. Applies length constraints if specified
4. Returns a PyTorch tensor of token IDs

During decoding, it simply converts token IDs back to text using the backend processor.

Sources: [lit_gpt/tokenizer.py:50-77]()

## Special Tokens

The tokenizer handles two special tokens:

- **BOS (Beginning of Sequence)**: Optional token added at the start of a sequence (controlled by the `bos` parameter)
- **EOS (End of Sequence)**: Token added at the end of a sequence by default (controlled by the `eos` parameter)

The IDs for these tokens are determined during initialization:
- For SentencePiece: Retrieved using `processor.bos_id()` and `processor.eos_id()`
- For HuggingFace: Retrieved from the tokenizer configuration file

Sources: [lit_gpt/tokenizer.py:16-17, 23-27, 64-70]()

## Implementation Details

### Initialization

The `Tokenizer` class is initialized with a checkpoint directory path:

```python
def __init__(self, checkpoint_dir: Path) -> None:
    # Determines backend type based on available files
    # Loads the appropriate tokenizer backend
    # Retrieves special token IDs
```

Sources: [lit_gpt/tokenizer.py:9-29]()

### Vocabulary Size

The vocabulary size is accessible through the `vocab_size` property:

```python
@property
def vocab_size(self) -> int:
    if self.backend == "huggingface":
        return self.processor.get_vocab_size(with_added_tokens=False)
    if self.backend == "sentencepiece":
        return self.processor.vocab_size()
    raise RuntimeError
```

Sources: [lit_gpt/tokenizer.py:31-37]()

### Token to ID Conversion

The `token_to_id` method converts a token string to its numerical ID:

```python
def token_to_id(self, token: str) -> int:
    # Uses appropriate backend method to convert token to ID
    # Raises ValueError if token not found
```

Sources: [lit_gpt/tokenizer.py:39-48]()

### Encoding

The `encode` method converts text to token IDs:

```python
def encode(
    self,
    string: str,
    device: Optional[torch.device] = None,
    bos: bool = False,
    eos: bool = True,
    max_length: int = -1,
) -> torch.Tensor:
    # Processes text through backend
    # Handles special tokens (BOS/EOS)
    # Applies length constraints
    # Returns tensor of token IDs
```

Sources: [lit_gpt/tokenizer.py:50-73]()

### Decoding

The `decode` method converts token IDs back to text:

```python
def decode(self, tensor: torch.Tensor) -> str:
    tokens = [tensor.item()] if tensor.ndim == 0 else tensor.tolist()
    return self.processor.decode(tokens)
```

Sources: [lit_gpt/tokenizer.py:75-77]()

## Usage in TinyLlama Pipeline

The tokenizer is a critical component in the TinyLlama pipeline, bridging text and model domains:

```mermaid
graph TD
    A["Raw Text Input"] --> B["Tokenizer.encode()"]
    B --> C["Token IDs Tensor"]
    C --> D["TinyLlama Model Processing"]
    D --> E["Output Token IDs"]
    E --> F["Tokenizer.decode()"]
    F --> G["Text Output"]
    
    subgraph TextDomain["Human-Readable Domain"]
        A
        G
    end
    
    subgraph ModelDomain["Model Numerical Domain"]
        C
        D
        E
    end
```

This workflow is used during both:
- **Training**: Processing training data from SlimPajama and Starcoderdata
- **Inference**: Converting user inputs and model outputs

Sources: [README.md:15, 76-80]()

## Usage Examples

### Initializing the Tokenizer

```python
from pathlib import Path
from lit_gpt.tokenizer import Tokenizer

checkpoint_dir = Path("path/to/checkpoint")
tokenizer = Tokenizer(checkpoint_dir)
```

### Encoding Text

```python
# Default encoding (adds EOS token only)
tokens = tokenizer.encode("Hello, world!")

# Encoding with both BOS and EOS tokens
tokens = tokenizer.encode("Hello, world!", bos=True, eos=True)

# Encoding with length limitation
tokens = tokenizer.encode("Hello, world!", max_length=10)

# Specifying output device
tokens = tokenizer.encode("Hello, world!", device=torch.device("cuda"))
```

### Decoding Tokens

```python
# Convert token IDs back to text
text = tokenizer.decode(tokens)
```

Sources: [lit_gpt/tokenizer.py:50-77]()

## Compatibility

Since TinyLlama uses the same tokenizer as Llama 2, it ensures compatibility with the broader Llama ecosystem. This allows TinyLlama to be easily integrated into applications built for Llama models and leverages the large vocabulary and tokenization logic of the original Llama tokenizer.

Sources: [README.md:15]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lit_gpt/config.py](lit_gpt/config.py)
- [lit_gpt/model.py](lit_gpt/model.py)

</details>



This document details the configuration options and parameters available for TinyLlama models. It focuses specifically on the architecture settings and model parameters, explaining how they're defined and used throughout the codebase. For information about tokenization, see [Tokenizer](#2.1), and for details about the overall model architecture, see [Model Architecture](#2).

## Configuration System Overview

TinyLlama uses a configuration system inherited from lit-gpt that defines all model hyperparameters and architectural choices. This configuration system provides a standardized way to specify model variants and ensure consistent initialization across the codebase.

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigClass["Config class"]
        ConfigParams["Configuration Parameters"]
        ModelVariants["Predefined Model Variants"]
    end
    
    subgraph "Model Initialization"
        GPTClass["GPT class"]
        Transformer["Transformer components"]
        Attention["Attention Mechanism"]
        MLP["MLP Implementation"]
    end
    
    ConfigClass --> ConfigParams
    ModelVariants --> ConfigClass
    ConfigClass --> GPTClass
    GPTClass --> Transformer
    Transformer --> Attention
    Transformer --> MLP
```

Sources: [lit_gpt/config.py:11-95](), [lit_gpt/model.py:22-40]()

## TinyLlama Configuration Parameters

The TinyLlama model configuration is defined in the `Config` class. Below is a comprehensive list of the configuration parameters for the TinyLlama-1.1B model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| org | "StatNLP-research" | Organization name |
| name | "tiny_LLaMA_1b" | Model name |
| block_size | 2048 | Maximum sequence length |
| vocab_size | 32000 | Vocabulary size before padding |
| padding_multiple | 64 | Padding factor for efficient vocabulary size |
| n_layer | 22 | Number of transformer layers |
| n_head | 32 | Number of attention heads |
| n_embd | 2048 | Embedding dimension (hidden size) |
| rotary_percentage | 1.0 | Percentage of dimensions to apply rotary embeddings to |
| parallel_residual | False | Whether to use parallel residual connections |
| bias | False | Whether to include bias terms in linear layers |
| _norm_class | "FusedRMSNorm" | Normalization layer implementation |
| norm_eps | 1e-5 | Epsilon value for normalization stability |
| _mlp_class | "LLaMAMLP" | MLP implementation class |
| intermediate_size | 5632 | Intermediate size for MLP layers |
| n_query_groups | 4 | Number of query groups for grouped query attention |
| condense_ratio | 1 | Ratio for condensing positional embeddings (for longer contexts) |

Sources: [lit_gpt/config.py:246-265](), [README.md:69-80]()

### Configuration Class Structure

The `Config` class in TinyLlama provides a structured way to define model hyperparameters and serves as the central reference for model architecture:

```mermaid
classDiagram
    class Config {
        +str org
        +str name
        +int block_size
        +int vocab_size
        +int padding_multiple
        +int padded_vocab_size
        +int n_layer
        +int n_head
        +int n_embd
        +float rotary_percentage
        +bool parallel_residual
        +bool bias
        +int n_query_groups
        +bool shared_attention_norm
        +str _norm_class
        +float norm_eps
        +str _mlp_class
        +int intermediate_size
        +int condense_ratio
        +__post_init__()
        +head_size() int
        +from_name(name) Config
        +mlp_class() Type
        +norm_class() Type
    }
```

Sources: [lit_gpt/config.py:11-95]()

## Available Model Variants

TinyLlama comes in multiple configurations, each with different parameter counts and use cases:

### TinyLlama-1.1B

The primary model with 1.1 billion parameters, designed as a smaller but capable alternative to larger LLMs.

### TinyLlama-120M

A much smaller variant with only 120 million parameters for very lightweight applications:

```python
dict(
    org="StatNLP-research",
    name="tiny_LLaMA_120M",
    block_size=2048,
    vocab_size=32000,
    padding_multiple=64,
    n_layer=12,
    n_head=12,
    n_embd=768,
    rotary_percentage=1.0,
    parallel_residual=False,
    bias=False,
    _norm_class="FusedRMSNorm",
    norm_eps=1e-5,
    _mlp_class="LLaMAMLP",
    intermediate_size=2048,
    n_query_groups=1,
)
```

### CodeTinyLlama-1B

A variant specifically adapted for code generation with extended context length:

```python
dict(
    org="StatNLP-research",
    name="code_tiny_LLaMA_1b",
    block_size=8192,
    vocab_size=32000,
    padding_multiple=64,
    n_layer=22,
    n_head=32,
    n_embd=2048,
    rotary_percentage=1.0,
    parallel_residual=False,
    bias=False,
    _norm_class="FusedRMSNorm",
    norm_eps=1e-5,
    _mlp_class="LLaMAMLP",
    intermediate_size=5632,
    n_query_groups=4,
    condense_ratio=4
)
```

Sources: [lit_gpt/config.py:246-302]()

## Model Architecture Configuration

The following diagram illustrates how configuration parameters define the TinyLlama model architecture:

```mermaid
flowchart TD
    subgraph "TinyLlama-1.1B"
        Input["Input Tokens"]
        Embed["Token Embeddings
        n_embd: 2048"]
        
        subgraph "Transformer Block x22 (n_layer: 22)"
            Attn["Multi-head Attention
            n_head: 32
            n_query_groups: 4
            head_size: 64"]
            RoPE["Rotary Position Embeddings
            rotary_percentage: 1.0"]
            LN1["LayerNorm (FusedRMSNorm)
            norm_eps: 1e-5"]
            MLP["SwiGLU MLP
            intermediate_size: 5632"]
            LN2["LayerNorm (FusedRMSNorm)
            norm_eps: 1e-5"]
        end
        
        LNF["Final LayerNorm
        norm_eps: 1e-5"]
        LMHead["LM Head
        vocab_size: 32000 (padded)"]
        Output["Output Logits"]
    end
    
    Input --> Embed
    Embed --> LN1
    LN1 --> Attn
    Attn --> |"residual"| LN2
    RoPE --> Attn
    LN2 --> MLP
    MLP --> |"residual"| Transformer
    Transformer --> LNF
    LNF --> LMHead
    LMHead --> Output
```

Sources: [lit_gpt/model.py:22-113](), [lit_gpt/config.py:246-265](), [README.md:72-74]()

## How Configuration is Used

### Configuration Loading

The `Config` class serves as the foundation for model initialization. It can be instantiated directly with parameters or loaded from a predefined model name using the `from_name` class method:

```python
# Direct instantiation
config = Config(n_layer=22, n_head=32, n_embd=2048, ...)

# Load from predefined configuration
config = Config.from_name("tiny_LLaMA_1b")
```

Sources: [lit_gpt/config.py:75-77]()

### Model Initialization

The GPT model class uses the configuration to initialize all model components:

```mermaid
flowchart LR
    Config["Config Object"] --> GPT["GPT Class"]
    Config --> |"n_embd"| Embeddings["Token Embeddings"]
    Config --> |"n_layer, _norm_class"| Transformer["Transformer Blocks"]
    Config --> |"n_head, n_query_groups"| Attention["Attention Mechanism"]
    Config --> |"_mlp_class, intermediate_size"| MLP["MLP Implementation"]
    Config --> |"padded_vocab_size"| LMHead["Language Model Head"]
```

Sources: [lit_gpt/model.py:22-40](), [lit_gpt/model.py:148-159]()

## Grouped Query Attention Configuration

TinyLlama uses Grouped Query Attention (GQA), a more efficient variant of multi-head attention. The configuration parameter `n_query_groups` controls this behavior:

```mermaid
flowchart TD
    subgraph "Attention Configuration"
        direction LR
        
        K["Key (K)
        Heads: 4"]
        V["Value (V)
        Heads: 4"]
        
        Q1["Query Group 1
        Heads: 8"]
        Q2["Query Group 2
        Heads: 8"]
        Q3["Query Group 3
        Heads: 8"]
        Q4["Query Group 4
        Heads: 8"]
        
        K --> Q1
        K --> Q2
        K --> Q3
        K --> Q4
        
        V --> Q1
        V --> Q2
        V --> Q3
        V --> Q4
    end
```

Key attention parameters:
- `n_head`: 32 (total attention heads)
- `n_query_groups`: 4 (number of key-value heads)
- `q_per_kv`: 8 (queries per key-value pair, derived from n_head/n_query_groups)

Sources: [lit_gpt/model.py:186-291](), [lit_gpt/config.py:25-43]()

## Extended Context Length Configuration

For models like CodeTinyLlama-1B that support longer context lengths, the `condense_ratio` parameter enables efficient handling of extended sequences:

```mermaid
flowchart LR
    subgraph "Standard Context (condense_ratio=1)"
        PE1["Position 0"] --> RE1["RoPE 0"]
        PE2["Position 1"] --> RE2["RoPE 1"]
        PE3["Position 2"] --> RE3["RoPE 2"]
        PE4["Position 3"] --> RE4["RoPE 3"]
    end
    
    subgraph "Extended Context (condense_ratio=4)"
        CP1["Position 0"] --> CRE1["RoPE 0"]
        CP2["Position 1"] --> CRE1
        CP3["Position 2"] --> CRE1
        CP4["Position 3"] --> CRE1
        CP5["Position 4"] --> CRE2["RoPE 1"]
    end
```

The `condense_ratio` parameter is used in the construction of rotary position embeddings to extend the effective context length by sharing the same rotary embeddings across multiple token positions.

Sources: [lit_gpt/model.py:321-347](), [lit_gpt/config.py:288-302]()

## Normalization and Activation Functions

TinyLlama uses specific normalization and activation functions as defined in the configuration:

| Component | Configuration Parameter | Implementation |
|-----------|-------------------------|----------------|
| Layer Normalization | `_norm_class="FusedRMSNorm"` | Optimized RMSNorm implementation |
| Activation Function | `_mlp_class="LLaMAMLP"` | SwiGLU activation from xformers |
| Epsilon Value | `norm_eps=1e-5` | Stability parameter for normalization |

Sources: [lit_gpt/model.py:294-318](), [lit_gpt/config.py:69-95]()

## Relation to Other Components

The model configuration interacts with other components in the TinyLlama system:

```mermaid
flowchart LR
    Config["Model Configuration"] --> Tokenizer["Tokenizer
    (vocab_size, padding)"]
    
    Config --> Training["Training Pipeline
    (batch size, sequence length)"]
    
    Config --> Inference["Inference System
    (context size, attention mask)"]
    
    Config --> Evaluation["Evaluation
    (model size, parameter counts)"]
```

Sources: [README.md:69-80]()

## Configuration Optimizations

TinyLlama's configuration includes several optimizations for efficiency:

1. **Grouped Query Attention**: Reduces memory requirements by sharing key-value pairs across multiple query heads.
2. **FusedRMSNorm**: Optimized implementation of RMSNorm for faster computation.
3. **SwiGLU Activation**: Efficient activation function from xformers library.
4. **No Bias Terms**: Setting `bias=False` reduces parameter count and computation.
5. **Context Length Extensions**: `condense_ratio` parameter for efficient handling of longer sequences.

Sources: [lit_gpt/config.py:246-265](), [README.md:90-100]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRETRAIN.md](PRETRAIN.md)
- [README.md](README.md)
- [script.sh](script.sh)

</details>



## Purpose and Scope

This document describes the complete training pipeline for TinyLlama, from data preparation through pretraining to model checkpointing. It covers the technical details of how TinyLlama models are trained on 3 trillion tokens using distributed computing resources. For information about fine-tuning TinyLlama models, see [Supervised Fine-Tuning](#3.3).

## Pipeline Overview

The TinyLlama training pipeline is designed for efficiency, maximizing throughput while maintaining training stability. The pipeline achieves approximately 24k tokens per second per A100-40G GPU, which translates to 56% model FLOPs utilization.

```mermaid
flowchart TD
    subgraph "Data Sources"
        SP["SlimPajama Dataset"] 
        SC["Starcoderdata"]
    end
    
    subgraph "Data Processing"
        TP["Tokenization & Chunking"]
        SP --> |"prepare_slimpajama.py"| TP
        SC --> |"prepare_starcoder.py"| TP
    end
    
    subgraph "Training Configuration"
        HP["Hyperparameters:
        - Batch size: 2M tokens
        - Learning rate: 4e-4
        - Sequence length: 2048"]
        
        DIST["Distributed Training:
        - FSDP (Fully Sharded Data Parallel)
        - Multi-node support"]
    end
    
    subgraph "Optimizations"
        FO["Fused Operations:
        - Flash Attention 2
        - Fused LayerNorm
        - Fused SwiGLU
        - Fused Cross Entropy Loss
        - Fused Rotary PE"]
    end
    
    subgraph "Model Training"
        PT["Pretraining (tinyllama.py)"]
        CKP["Checkpointing"]
    end
    
    TP --> PT
    HP --> PT
    DIST --> PT
    FO --> PT
    PT --> CKP
    
    CKP --> |"Base Models"| BM["Multiple Checkpoints:
    - 105B tokens
    - 503B tokens
    - 1T tokens
    - 1.5T tokens
    - 2T tokens
    - 2.5T tokens
    - 3T tokens"]
```

Sources: [README.md:66-84](), [README.md:90-100]()

## Data Preparation

The training data consists of two main sources: SlimPajama for natural language and Starcoderdata for code, combined at a 7:3 ratio. The total dataset size is approximately 950B tokens, which are processed and then trained on for multiple epochs to reach 3 trillion tokens.

### Data Sources and Processing

```mermaid
flowchart LR
    subgraph "Data Sources"
        SP["SlimPajama"]
        SC["Starcoderdata"]
    end
    
    subgraph "Processing Scripts"
        PSP["prepare_slimpajama.py"]
        PSC["prepare_starcoder.py"]
    end
    
    subgraph "Tokenization"
        TOK["Llama Tokenizer"]
    end
    
    subgraph "Processed Data"
        TD["Tokenized & Chunked Data"]
    end
    
    SP --> PSP
    SC --> PSC
    PSP --> |"Uses"| TOK
    PSC --> |"Uses"| TOK
    TOK --> TD
```

Sources: [PRETRAIN.md:36-56](), [README.md:78-80]()

### Data Preparation Scripts

The data preparation process involves downloading the SlimPajama and Starcoderdata datasets and then processing them with dedicated scripts:

1. **Download datasets**:
   ```bash
   git lfs install
   git clone https://huggingface.co/datasets/cerebras/SlimPajama-627B
   git clone https://huggingface.co/datasets/bigcode/starcoderdata
   ```

2. **Process and tokenize data**:
   The processing scripts tokenize the datasets and divide them into chunks suitable for training:
   
   ```bash
   python scripts/prepare_starcoder.py --source_path /path/to/starcoderdata/ --tokenizer_path data/llama --destination_path data/slim_star_combined --split train --percentage 1.0
   
   python scripts/prepare_slimpajama.py --source_path /path/to/SlimPajama --tokenizer_path data/llama  --destination_path data/slim_star_combined --split validation --percentage 1.0
   
   python scripts/prepare_slimpajama.py --source_path /path/to/SlimPajama --tokenizer_path data/llama  --destination_path data/slim_star_combined --split train --percentage 1.0
   ```

The processed data requires approximately 1.8TB of storage space.

Sources: [PRETRAIN.md:38-56]()

## Pretraining System

The pretraining system is built on top of PyTorch Lightning with multiple optimizations to achieve high throughput and memory efficiency.

### Model Architecture

TinyLlama uses the same architecture as Llama 2, but with a smaller scale:

| Parameter | Value |
|-----------|-------|
| Parameter Count | 1.1B |
| Layers | 22 |
| Heads | 32 |
| Query Groups | 4 (Grouped Query Attention) |
| Embedding Size | 2048 |
| Intermediate Size (SwiGLU) | 5632 |
| Sequence Length | 2048 |

Sources: [README.md:72-74]()

### Training Hyperparameters

| Hyperparameter | Value |
|----------------|-------|
| Batch Size | 2 million tokens (2048 * 1024) |
| Learning Rate | 4e-4 |
| Learning Rate Schedule | Cosine with 2000 warmup steps |
| Total Training Tokens | 3 trillion |
| Training Steps | 1.43 million steps |

Sources: [README.md:75-77](), [README.md:81-82]()

### Distributed Training Infrastructure

```mermaid
flowchart TD
    subgraph "Hardware Setup"
        direction LR
        N1["Node 1: 8 A100-40G GPUs"] 
        N2["Node 2: 8 A100-40G GPUs"]
    end
    
    subgraph "Lightning Framework"
        LR["lightning run model"]
        PT["pretrain/tinyllama.py"]
    end
    
    subgraph "Distributed Strategy"
        FSDP["FSDP (Fully Sharded Data Parallel)"]
    end
    
    N1 --> LR
    N2 --> LR
    LR --> PT
    PT --> FSDP
```

The training is executed using PyTorch Lightning's distributed training framework. For a setup with two nodes, each with 8 GPUs, the pretraining is initiated with:

**Node 1**:
```bash
lightning run model \
    --node-rank=0 \
    --main-address=172.16.101.5 \
    --accelerator=cuda \
    --devices=8 \
    --num-nodes=2 \
    pretrain/tinyllama.py --devices 8 --train_data_dir data/slim_star --val_data_dir data/slim_star
```

**Node 2**:
```bash
lightning run model \
    --node-rank=1 \
    --main-address=172.16.101.5 \
    --accelerator=cuda \
    --devices=8 \
    --num-nodes=2 \
    pretrain/tinyllama.py --devices 8 --train_data_dir data/slim_star --val_data_dir data/slim_star
```

Sources: [PRETRAIN.md:57-80]()

## Performance Optimizations

The TinyLlama training pipeline incorporates several performance optimizations that enable high throughput and memory efficiency.

```mermaid
flowchart TD
    subgraph "Code to Model Connections"
        PT["pretrain/tinyllama.py"]
        
        subgraph "Performance Optimizations"
            FA["Flash Attention 2"]
            FLN["Fused LayerNorm"]
            FSG["Fused SwiGLU (xformers)"]
            FCE["Fused Cross Entropy Loss"]
            FRPE["Fused Rotary Position Embedding"]
        end
    end
    
    PT --> FA
    PT --> FLN
    PT --> FSG
    PT --> FCE
    PT --> FRPE
```

These optimizations achieve:
- **Throughput**: ~24k tokens per second per A100-40G GPU
- **Model FLOPs Utilization**: 56% without activation checkpointing
- **Memory Efficiency**: Allows training the 1.1B model with a per-GPU batch size of 16k tokens on 40GB GPU RAM

The performance is significantly better than comparable models:

| Model | A100 GPU hours taken on 300B tokens |
|-------|-------------------------------------|
| TinyLlama-1.1B | 3456 |
| Pythia-1.0B | 4830 |
| MPT-1.3B | 7920 |

Sources: [README.md:90-110]()

## Checkpointing System

Checkpoints are saved at regular intervals during training and are made available publicly. The checkpoints follow this pattern:

```mermaid
flowchart LR
    subgraph "Checkpointing System"
        TRN["Training Process"]
        
        subgraph "Saving Process"
            CKP["Regular Checkpoints"]
            CONV["Checkpoint Conversion"]
        end
        
        subgraph "Checkpoint Usage"
            BASE["Base Models"]
            FT["Fine-tuning"]
            EVAL["Evaluation"]
        end
    end
    
    TRN --> CKP
    CKP --> CONV
    CONV --> BASE
    BASE --> FT
    BASE --> EVAL
```

### Available Checkpoints

The intermediate checkpoints are available at different token milestones:

| Token Count | Step | HuggingFace Checkpoint |
|-------------|------|------------------------|
| 105B | 50k | TinyLlama-1.1B-intermediate-step-50k-105b |
| 503B | 240k | TinyLlama-1.1B-intermediate-step-240k-503b |
| 1T | 480k | TinyLlama-1.1B-intermediate-step-480k-1T |
| 1.5T | 715k | TinyLlama-1.1B-intermediate-step-715k-1.5T |
| 2T | 955k | TinyLlama-1.1B-intermediate-step-955k-2T |
| 2.5T | 1195k | TinyLlama-1.1B-intermediate-step-1195k-2.5T |
| 3T | 1431k | TinyLlama-1.1B-intermediate-step-1431k-3T |

Sources: [README.md:28-42]()

### Checkpoint Conversion

Checkpoints can be converted between different formats using utility scripts:

```bash
# Convert from lit-gpt checkpoint to HuggingFace format
python scripts/convert_lit_checkpoint.py --out_dir /path/to/output --checkpoint_name iter-100000-ckpt.pth --model_name tiny_LLaMA_1b

# Convert HuggingFace checkpoint 
python scripts/convert_hf_checkpoint.py --checkpoint_dir path/to/checkpoint --model_name tiny_LLaMA_1b
```

Sources: [script.sh:1-3](), [script.sh:17]()

## Conclusion

The TinyLlama training pipeline represents a highly optimized system for pretraining a 1.1B parameter language model on 3 trillion tokens. Its efficiency allows for training a Chinchilla-optimal model (1.1B parameters, 22B tokens) in just 32 hours with 8 A100 GPUs. The codebase serves as a reference for enthusiasts interested in pretraining language models under 5 billion parameters without diving into more complex frameworks like Megatron-LM.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRETRAIN.md](PRETRAIN.md)
- [scripts/prepare_slimpajama.py](scripts/prepare_slimpajama.py)
- [scripts/prepare_starcoder.py](scripts/prepare_starcoder.py)

</details>



## Purpose and Scope

This document details the data preparation process for TinyLlama, covering the acquisition, tokenization, and formatting of training datasets. Data preparation is a critical prerequisite to the pretraining process, converting raw textual data into tokenized, chunked datasets optimized for efficient model training. For information about the actual pretraining process, see [Pretraining](#3.2).

## Dataset Overview

TinyLlama uses two primary datasets:

1. **SlimPajama** - A filtered version of the RedPajama dataset, containing 627B tokens across diverse sources
2. **Starcoderdata** - A dataset focused on code, containing approximately 290GB of programming language data

Together, these datasets provide a balanced mix of natural language and code, enabling TinyLlama to develop capabilities in both domains.

```mermaid
flowchart TD
    subgraph "Dataset Sources"
        SP["SlimPajama (627B tokens)"]
        SC["Starcoderdata (290GB)"]
    end
    
    subgraph "Data Processing"
        SPS["prepare_slimpajama.py"]
        SCS["prepare_starcoder.py"]
        TOK["Tokenizer"]
    end
    
    subgraph "Processed Output"
        TD["Tokenized Data"]
        CD["Chunked Data Files"]
    end
    
    SP --> SPS
    SC --> SCS
    SPS --> TOK
    SCS --> TOK
    TOK --> TD
    TD --> CD
```

Sources: [scripts/prepare_slimpajama.py](), [scripts/prepare_starcoder.py](), [PRETRAIN.md:36-56]()

## Data Preparation Workflow

The data preparation process follows these key steps:

1. **Download the datasets** from their respective sources
2. **Tokenize the data** using the provided preparation scripts
3. **Chunk the tokenized data** into manageable segments for training

### Dataset Download

Both datasets need to be downloaded before processing:

```bash
cd /path/to/dataset
git lfs install
git clone https://huggingface.co/datasets/cerebras/SlimPajama-627B
git clone https://huggingface.co/datasets/bigcode/starcoderdata
```

The SlimPajama dataset requires approximately 893GB of disk space, while Starcoderdata requires about 290GB.

Sources: [PRETRAIN.md:38-46]()

### Dataset Structure

```mermaid
flowchart TD
    subgraph "SlimPajama Dataset"
        SPT["Train Split"]
        SPV["Validation Split"]
        SPTest["Test Split"]
        
        subgraph "Document Structure"
            JSON["JSON Format"]
            TEXT["text field"]
            META["meta field"]
            RPSN["redpajama_set_name"]
        end
    end
    
    subgraph "Starcoderdata"
        SCP["Parquet Files"]
        SCC["content column"]
    end
    
    SPT & SPV & SPTest --> JSON
    JSON --> TEXT
    JSON --> META
    META --> RPSN
    SCP --> SCC
```

Sources: [scripts/prepare_slimpajama.py:19-23](), [scripts/prepare_slimpajama.py:61-67](), [scripts/prepare_starcoder.py:56-62]()

## Tokenization Process

The tokenization process converts raw text into token IDs for model training. The TinyLlama project uses the Llama tokenizer, which needs to be available in the `data/llama` directory.

### Tokenization Scripts

Two separate scripts handle the tokenization process for the different datasets:

1. **prepare_slimpajama.py** - Processes the SlimPajama dataset
2. **prepare_starcoder.py** - Processes the Starcoderdata dataset

Both scripts use the `Tokenizer` class and the `PackedDatasetBuilder` from the lit-gpt library to tokenize and format the data.

```mermaid
flowchart TD
    subgraph "Tokenization Process"
        direction LR
        RAW["Raw Text"]
        TOK["Tokenizer"]
        IDS["Token IDs"]
        PKD["PackedDatasetBuilder"]
        CHK["Chunked Dataset Files"]
        
        RAW --> TOK
        TOK --> IDS
        IDS --> PKD
        PKD --> CHK
    end
    
    subgraph "Implementation Components"
        TKM["tokenizer.model"]
        SPI["prepare_slimpajama.py"]
        SCI["prepare_starcoder.py"]
        PDS["packed_dataset.py"]
        
        SPI & SCI --> PDS
        TKM --> SPI & SCI
    end
    
    TOK -.- TKM
    PKD -.- PDS
```

Sources: [scripts/prepare_slimpajama.py:16-17](), [scripts/prepare_starcoder.py:15-16]()

### Key Parameters

Both tokenization scripts accept several important parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `source_path` | Path to the raw dataset | - |
| `tokenizer_path` | Path to the tokenizer model | `data/llama` |
| `destination_path` | Output directory for processed data | - |
| `chunk_size` | Size of each data chunk in tokens | 2049 * 1024 |
| `split` | Dataset split to process (train/validation/test) | "train" |
| `percentage` | Percentage of data to process | 1.0 |

Sources: [scripts/prepare_slimpajama.py:73-79](), [scripts/prepare_starcoder.py:69-75]()

## Processing Implementation Details

Both scripts implement parallelized data processing to handle the large datasets efficiently.

### Multi-Processing Approach

```mermaid
flowchart TD
    subgraph "Multi-Process Implementation"
        FLST["File List"]
        SPLT["Split Files"]
        PROC["Process 1...N"]
        TOKP["Tokenize & Pack"]
        OUT["Output Files"]
        
        FLST --> SPLT
        SPLT --> PROC
        PROC --> TOKP
        TOKP --> OUT
    end
    
    subgraph "File Structure Details"
        PFXO["Output File Prefix"]
        PID["Process ID"]
        SPLT2["Split Name"]
        FULL["final_filename.bin"]
        
        PFXO --> FULL
        PID --> PFXO
        SPLT2 --> PFXO
    end
```

Sources: [scripts/prepare_slimpajama.py:84-101](), [scripts/prepare_starcoder.py:80-100]()

### SlimPajama Processing

The SlimPajama processing script:

1. Identifies files matching the specified split pattern (train/validation/test)
2. Divides files among multiple processes
3. For each file:
   - Opens and decompresses the zstandard-compressed file
   - Parses each JSON line
   - Extracts the text content
   - **Filters out GitHub data** from RedPajama
   - Tokenizes the text
   - Adds the token IDs to the packed dataset

The script specifically excludes data with the "RedPajamaGithub" set name to avoid duplicating code data (since Starcoderdata is used for code).

Sources: [scripts/prepare_slimpajama.py:26-70]()

### Starcoder Processing

The Starcoder processing script:

1. Scans for parquet files in the specified directory
2. Divides files among multiple processes
3. For each file:
   - Reads the parquet file's 'content' column
   - Tokenizes each content entry
   - Adds the token IDs to the packed dataset

Sources: [scripts/prepare_starcoder.py:21-67]()

## Running the Data Preparation

To prepare the complete dataset, run the following commands:

```bash
python scripts/prepare_starcoder.py --source_path /path/to/starcoderdata/ --tokenizer_path data/llama --destination_path data/slim_star_combined --split train --percentage 1.0
python scripts/prepare_slimpajama.py --source_path /path/to/SlimPajama --tokenizer_path data/llama --destination_path data/slim_star_combined --split validation --percentage 1.0
python scripts/prepare_slimpajama.py --source_path /path/to/SlimPajama --tokenizer_path data/llama --destination_path data/slim_star_combined --split train --percentage 1.0
```

These commands process:
1. The Starcoder training data
2. The SlimPajama validation data
3. The SlimPajama training data

The processed data is estimated to require 1.8TB of storage space.

Sources: [PRETRAIN.md:49-55]()

## Technical Details

### PackedDatasetBuilder

Both scripts use the `PackedDatasetBuilder` class from `lit_gpt.packed_dataset` to create efficient binary data files. This builder:

1. Accumulates token IDs up to the specified chunk size
2. Uses the model's BOS (beginning-of-sequence) token as a separator
3. Writes chunks to binary files with metadata

Note that the scripts intentionally do not use the `write_reminder()` function to avoid meaningless corpora filled with BOS tokens (see issue [#83](https://github.com/jzhang38/TinyLlama/issues/83)).

### Token ID Data Format

The processed data files contain:

- Token IDs stored in binary format
- Each document separated by the BOS token
- Data chunked to the specified size (default: 2049 * 1024 tokens)
- File naming convention: `{split}_slimpajama_{process_id}` or `{split}_starcoder_{process_id}`

Sources: [scripts/prepare_slimpajama.py:45-57](), [scripts/prepare_starcoder.py:44-52]()

## Resource Requirements

The data preparation process is resource-intensive:

- **Disk Space**: ~1.2TB for raw datasets, ~1.8TB for processed data
- **CPU**: Multi-core processing (uses `cpu_count()` processes for SlimPajama, 64 processes for Starcoder)
- **Memory**: Depends on chunk size and number of parallel processes
- **Time**: Varies based on system specs, but can take several hours to process the complete datasets

Sources: [scripts/prepare_slimpajama.py:86](), [scripts/prepare_starcoder.py:86]()

---

# Page: Pretraining

# Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRETRAIN.md](PRETRAIN.md)
- [lit_gpt/speed_monitor.py](lit_gpt/speed_monitor.py)
- [pretrain/tinyllama.py](pretrain/tinyllama.py)
- [pretrain/tinyllama_code.py](pretrain/tinyllama_code.py)

</details>



This document details the pretraining process for TinyLlama, a compact 1.1B parameter language model. Pretraining is the initial training phase where the model learns general language patterns from a large corpus of text before any specialized fine-tuning. This page covers the pretraining script configuration, distributed training setup, optimization techniques, and monitoring systems used throughout the 3 trillion token training process.

For information about data preparation before pretraining, see [Data Preparation](#3.1). For supervised fine-tuning after pretraining, see [Supervised Fine-Tuning](#3.3).

## Pretraining Overview

The TinyLlama pretraining process uses a distributed training approach to efficiently process trillions of tokens across multiple GPUs and nodes. The main script (`pretrain/tinyllama.py`) orchestrates this process using PyTorch Lightning Fabric for distributed training management.

```mermaid
flowchart TD
    subgraph "TinyLlama Pretraining Process"
        Start["Start Pretraining"] --> DataPrep["Load Prepared Data"]
        DataPrep --> ModelInit["Initialize Model"]
        ModelInit --> DistSetup["Setup Distributed Training"]
        DistSetup --> TrainLoop["Training Loop"]
        
        TrainLoop --> Forward["Forward Pass"]
        Forward --> Loss["Calculate Loss"]
        Loss --> Backward["Backward Pass"]
        Backward --> OptStep["Optimizer Step"]
        OptStep --> Eval["Periodic Evaluation"]
        
        Eval --> |"Continue"| TrainLoop
        Eval --> |"Checkpoint"| SaveModel["Save Model Checkpoint"]
        SaveModel --> |"Continue"| TrainLoop
        
        TrainLoop --> |"Complete"| End["Trained Model"]
    end
```

Sources: [pretrain/tinyllama.py:110-164](), [pretrain/tinyllama.py:165-276]()

## Configuration and Hyperparameters

The pretraining script uses a set of carefully tuned hyperparameters to manage the training process. These are defined at the top of the script and control various aspects of training.

### Key Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `global_batch_size` | 512 | Total batch size across all devices |
| `learning_rate` | 4e-4 | Initial learning rate |
| `min_lr` | 4e-5 | Minimum learning rate (after decay) |
| `micro_batch_size` | 8 | Per-device batch size |
| `max_step` | 715256 * 2 | Total training steps |
| `warmup_steps` | 2000 | Steps for learning rate warmup |
| `weight_decay` | 1e-1 | L2 regularization factor |
| `grad_clip` | 1.0 | Gradient clipping norm |
| `beta1`, `beta2` | 0.9, 0.95 | Adam optimizer betas |

The pretraining script also automatically calculates several derived parameters including:
- `batch_size` = `global_batch_size` / `num_of_devices`
- `gradient_accumulation_steps` = `batch_size` / `micro_batch_size`
- `warmup_iters` = `warmup_steps` * `gradient_accumulation_steps`
- `max_iters` = `max_step` * `gradient_accumulation_steps`

Sources: [pretrain/tinyllama.py:30-60]()

### Dataset Configuration

The pretraining uses a combination of SlimPajama and Starcoder datasets with the following weights:

```python
train_data_config = [
    ("train_slim", 0.693584),  # ~69% SlimPajama
    ("train_star", 0.306416),  # ~31% Starcoder
]
```

This balanced mixture provides both general language understanding and code capabilities to the model.

Sources: [pretrain/tinyllama.py:63-67](), [pretrain/tinyllama_code.py:63-66]()

## Distributed Training Setup

TinyLlama's pretraining uses Lightning Fabric to implement distributed training across multiple GPUs and nodes.

```mermaid
flowchart TD
    subgraph "TinyLlama Distributed Training Architecture"
        fabric["Lightning Fabric"]
        
        subgraph "Strategy"
            fsdp["FSDP Strategy"]
            block["Auto-wrap: Block"]
            sd["State Dict Type: full"]
            lim["Limit All-Gathers: True"]
        end
        
        subgraph "Data Distribution"
            combined["CombinedDataset"]
            packed1["PackedDataset: SlimPajama"]
            packed2["PackedDataset: Starcoder"]
            weights["Dataset Weights"]
        end
        
        subgraph "Model Parallelism"
            device1["Device 1"]
            device2["Device 2"]
            deviceN["Device N..."]
        end
        
        fabric --> fsdp
        fsdp --> block
        fsdp --> sd
        fsdp --> lim
        
        fabric --> combined
        combined --> packed1
        combined --> packed2
        combined --> weights
        
        fabric --> device1
        fabric --> device2
        fabric --> deviceN
    end
```

Sources: [pretrain/tinyllama.py:77-106](), [pretrain/tinyllama.py:301-336](), [pretrain/tinyllama.py:339-371]()

### FSDP Strategy Implementation

When using multiple devices, the script uses the Fully Sharded Data Parallel (FSDP) strategy, which shards model parameters across devices to reduce memory overhead:

```python
strategy = FSDPStrategy(
    auto_wrap_policy={Block},  # Wrap transformer blocks
    activation_checkpointing_policy=None,
    state_dict_type="full",
    limit_all_gathers=True,
    cpu_offload=False,
)
```

This strategy is crucial for efficiently scaling the training to multiple GPUs, as it reduces the memory requirements per GPU by sharding the model parameters, gradients, and optimizer states.

Sources: [pretrain/tinyllama.py:88-99]()

### Multi-Node Training

The `PRETRAIN.md` document provides an example of launching training on two nodes with 8 GPUs each:

```bash
# On node 1
lightning run model \
    --node-rank=0  \
    --main-address=172.16.101.5 \
    --accelerator=cuda \
    --devices=8 \
    --num-nodes=2 \
    pretrain/tinyllama.py --devices 8 --train_data_dir data/slim_star  --val_data_dir data/slim_star
```

```bash
# On node 2
lightning run model \
    --node-rank=1  \
    --main-address=172.16.101.5 \
    --accelerator=cuda \
    --devices=8 \
    --num-nodes=2 \
    pretrain/tinyllama.py --devices 8 --train_data_dir data/slim_star   --val_data_dir data/slim_star
```

Sources: [PRETRAIN.md:58-79]()

## Training Loop and Optimization

The core training loop is implemented in the `train` function. It processes batches of data, computes the loss, and updates the model parameters.

```mermaid
flowchart TD
    subgraph "Training Loop Components"
        iter["Iteration Start"]
        lr["Calculate Learning Rate"]
        forward["Forward Pass: model(input_ids)"]
        loss["Compute Loss: FusedCrossEntropyLoss"]
        backward["Backward Pass: fabric.backward"]
        
        subgraph "Update Condition"
            check{"Accumulation Complete?"}
            clip["Clip Gradients: max_norm=1.0"]
            step["Optimizer Step"]
            zero["Zero Gradients"]
        end
        
        monitor["Update Speed Monitor"]
        periodic["Periodic Operations"]
        
        iter --> lr
        lr --> forward
        forward --> loss
        loss --> backward
        backward --> check
        
        check --> |"Yes"| clip
        clip --> step
        step --> zero
        check --> |"No"| monitor
        
        zero --> monitor
        monitor --> periodic
        periodic --> |"Next Iteration"| iter
    end
```

Sources: [pretrain/tinyllama.py:165-276]()

### Optimization Techniques

The training process incorporates several optimization techniques:

1. **Learning Rate Scheduling**: Implements a cosine decay with warmup
   ```python
   def get_lr(it):
       # 1) linear warmup for warmup_iters steps
       if it < warmup_iters:
           return learning_rate * it / warmup_iters
       # 2) if it > lr_decay_iters, return min learning rate
       if it > lr_decay_iters:
           return min_lr
       # 3) in between, use cosine decay down to min learning rate
       decay_ratio = (it - warmup_iters) / (lr_decay_iters - warmup_iters)
       assert 0 <= decay_ratio <= 1
       coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))  # coeff ranges 0..1
       return min_lr + coeff * (learning_rate - min_lr)
   ```

2. **Gradient Accumulation**: Accumulates gradients over multiple micro-batches before updating parameters
   ```python
   is_accumulating = (state["iter_num"] + 1) % gradient_accumulation_steps != 0
   with fabric.no_backward_sync(model, enabled=is_accumulating):
       logits = model(input_ids)
       loss = loss_func(logits, targets)
       fabric.backward(loss / gradient_accumulation_steps)
   ```

3. **Gradient Clipping**: Prevents exploding gradients
   ```python
   fabric.clip_gradients(model, optimizer, max_norm=grad_clip)
   ```

4. **High-Performance Loss Function**: Uses a fused implementation for better performance
   ```python
   loss_func = FusedCrossEntropyLoss()
   ```

Sources: [pretrain/tinyllama.py:217-236](), [pretrain/tinyllama.py:374-386]()

## Performance Monitoring and Evaluation

TinyLlama's pretraining system includes comprehensive monitoring of training progress, performance metrics, and periodic evaluation.

### SpeedMonitor

The `SpeedMonitorFabric` class tracks various training performance metrics:

- Samples/tokens per second
- FLOPs per second
- Model FLOPs Utilization (MFU)
- Training loss
- Perplexity
- Estimated time remaining

```python
monitor.on_train_batch_end(
    state["iter_num"] * micro_batch_size,
    t1 - total_t0,
    fabric.world_size,
    state["step_count"],
    flops_per_batch=estimated_flops,
    lengths=total_lengths,
    train_loss=loss.item()
)
```

Sources: [pretrain/tinyllama.py:247-256](), [lit_gpt/speed_monitor.py:182-296]()

### Periodic Validation

The training loop includes periodic validation to evaluate the model's performance on held-out data:

```python
if val_dataloader is not None and not is_accumulating and state["step_count"] % eval_step_interval == 0:
    t0 = time.perf_counter()
    val_loss = validate(fabric, model, val_dataloader)
    t1 = time.perf_counter() - t0
    monitor.eval_end(t1)
    fabric.print(f"step {state['iter_num']}: val loss {val_loss:.4f}, val time: {t1 * 1000:.2f}ms")
    fabric.log_dict({
        "metric/val_loss": val_loss.item(), 
        "metric/val_ppl": math.exp(val_loss.item()),
        "total_tokens": model.config.block_size * (state["iter_num"] + 1) * micro_batch_size * fabric.world_size
    }, state["step_count"])
```

The validation function runs the model on the validation dataset and computes the average loss:

```python
@torch.no_grad()
def validate(fabric: L.Fabric, model: torch.nn.Module, val_dataloader: DataLoader) -> torch.Tensor:
    fabric.print("Validating ...")
    model.eval()
    losses = torch.zeros(eval_iters, device=fabric.device)
    for k, val_data in enumerate(val_dataloader):
        if k >= eval_iters:
            break
        input_ids = val_data[:, 0 : model.config.block_size].contiguous()
        targets = val_data[:, 1 : model.config.block_size + 1].contiguous()
        logits = model(input_ids)
        loss = chunked_cross_entropy(logits, targets, chunk_size=0)
        losses[k] = loss.item()
    out = losses.mean()
    model.train()
    return out
```

Sources: [pretrain/tinyllama.py:265-270](), [pretrain/tinyllama.py:277-298]()

### Checkpointing

The system saves checkpoints at regular intervals to allow resuming training and preserving progress:

```python
if not is_accumulating and state["step_count"] % save_step_interval == 0:
    checkpoint_path = out_dir / f"iter-{state['iter_num']:06d}-ckpt.pth"
    fabric.print(f"Saving checkpoint to {str(checkpoint_path)!r}")
    fabric.save(checkpoint_path, state)
```

The checkpoints include the model state, optimizer state, and training metadata to enable seamless resumption.

Sources: [pretrain/tinyllama.py:271-274]()

## Performance Optimizations

TinyLlama's pretraining script incorporates several performance optimizations to maximize training efficiency:

1. **Flash Attention 2**: In the setup instructions, Flash Attention 2 is installed to speed up attention calculations
2. **Fused Operators**: The training uses fused operators for LayerNorm, rotary embeddings, and SwiGLU activation
3. **High-Precision Matrix Multiply**: Setting `torch.set_float32_matmul_precision("high")` for better performance
4. **Mixed Precision Training**: Using the appropriate precision depending on hardware

```python
# At the bottom of tinyllama.py
if __name__ == "__main__":
    # Uncomment this line if you see an error: "Expected is_sm80 to be true, but got false"
    # torch.backends.cuda.enable_flash_sdp(False)
    torch.set_float32_matmul_precision("high")
```

Sources: [pretrain/tinyllama.py:389-396](), [PRETRAIN.md:17-26]()

## Installing Dependencies for Pretraining

The `PRETRAIN.md` file details the steps required to set up the environment for pretraining:

1. Install PyTorch Nightly with CUDA 11.8 support
2. Build XFormers from source
3. Install Flash-Attention 2 and other fused operators
4. Install remaining dependencies

```bash
# Flash-Attention 2 and fused operators installation
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention
python setup.py install
cd csrc/rotary && pip install .
cd ../layer_norm && pip install .
cd ../xentropy && pip install .
cd ../.. && rm -rf flash-attention
```

Sources: [PRETRAIN.md:3-34]()

## Summary

TinyLlama's pretraining system is a well-optimized, distributed training pipeline designed to efficiently train a 1.1B parameter language model on trillions of tokens. It leverages modern distributed training techniques, performance optimizations, and careful hyperparameter tuning to achieve high training throughput and model quality.

The pretraining process is the foundation for TinyLlama's capabilities, creating a base model that can then be fine-tuned for specific applications like chat and instruction-following. The checkpoints from different stages of pretraining (at various token milestones) provide valuable snapshots of the model's development and are used for both evaluation and further adaptation.

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/finetune.py](sft/finetune.py)
- [sft/script.sh](sft/script.sh)

</details>



## Purpose and Scope

This document describes the supervised fine-tuning (SFT) system in TinyLlama, which is used to create chat-capable models from the pretrained base models. Supervised fine-tuning adapts the general language capabilities of base models to follow instructions and engage in conversations by training on high-quality instruction datasets.

For information about the pretraining process that creates the base models, see [Pretraining](#3.2). For information about evaluating the resulting models, see [Evaluation](#4).

## Fine-Tuning Process Overview

Supervised fine-tuning is the critical step that transforms TinyLlama's general language models into useful assistants that can follow instructions and engage in conversations.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Pipeline"
        BaseModel["TinyLlama Base Model\n(e.g., 503B, 1T, 1.5T tokens)"]
        Dataset["Instruction Dataset\n(e.g., OpenAssistant)"]
        SFT["Supervised Fine-Tuning\nProcess"]
        ChatModel["TinyLlama Chat Model\n(e.g., Chat-V0.1, V0.3, V0.4)"]
        
        BaseModel --> SFT
        Dataset --> SFT
        SFT --> ChatModel
    end
    
    subgraph "Configuration"
        TA["Training Arguments\n- Learning rate\n- Batch size\n- Epochs\n- etc."]
        DA["Data Arguments\n- Max sequence length\n- Dataset format\n- etc."]
        MA["Model Arguments\n- Model path\n- Trust remote code\n- etc."]
        
        TA --> SFT
        DA --> SFT
        MA --> SFT
    end
    
    Eval["Evaluation\n(Benchmarks)"] --> ChatModel
    Deploy["Deployment\n(Gradio UI, llama.cpp)"] --> ChatModel
```

Sources: [README.md:126-128](), [sft/finetune.py:493-502]()

## Implementation Details

The fine-tuning system is implemented in `sft/finetune.py` and consists of several key components:

```mermaid
classDiagram
    class DataCollatorForCausalLM {
        +tokenizer
        +source_max_len
        +target_max_len
        +train_on_source
        +predict_with_generate
        +__call__(instances)
    }
    
    class DataModule {
        +train_dataset
        +eval_dataset
        +predict_dataset
        +data_collator
    }
    
    class TrainingArguments {
        +learning_rate
        +per_device_train_batch_size
        +max_steps
        +weight_decay
        +other_parameters...
    }
    
    class ModelArguments {
        +model_name_or_path
        +trust_remote_code
    }
    
    class DataArguments {
        +eval_dataset_size
        +source_max_len
        +target_max_len
        +dataset
        +dataset_format
    }
    
    TrainingArguments --> "1" Seq2SeqTrainer
    ModelArguments --> "1" get_accelerate_model
    DataArguments --> "1" make_data_module
    DataCollatorForCausalLM --> "1" DataModule
    DataModule --> "1" Seq2SeqTrainer
```

Sources: [sft/finetune.py:51-163](), [sft/finetune.py:251-302](), [sft/finetune.py:354-476]()

### Data Processing

The system processes instruction-following datasets to create input-output pairs suitable for fine-tuning:

1. Dataset loading: The system supports various datasets like OpenAssistant, Alpaca, and more
2. Format conversion: Different dataset formats are converted to a standard input-output format
3. Tokenization: Inputs and outputs are tokenized with appropriate special tokens
4. Batching: Examples are collated into batches with padding

```mermaid
flowchart TD
    subgraph "Data Processing"
        DL["Dataset Loading"]
        DF["Dataset Formatting"]
        SP["Split Train/Eval"]
        DC["Data Collation"]
        
        DL --> DF
        DF --> SP
        SP --> DC
    end
    
    subgraph "Tokenization Process"
        IP["Input Preparation\nAdd BOS Token"]
        OP["Output Preparation\nAdd EOS Token"]
        TI["Tokenize Inputs"]
        TO["Tokenize Outputs"]
        CM["Combine & Create Masks"]
        
        IP --> TI
        OP --> TO
        TI --> CM
        TO --> CM
    end
    
    DF --> IP
    DF --> OP
    DC --> Trainer["Seq2SeqTrainer"]
```

Sources: [sft/finetune.py:354-476](), [sft/finetune.py:251-302]()

### Training Configuration

The fine-tuning process is highly configurable through various argument classes:

- **ModelArguments**: Configure the base model to fine-tune
- **DataArguments**: Configure dataset selection and processing
- **TrainingArguments**: Configure training hyperparameters
- **GenerationArguments**: Configure text generation during evaluation

Key hyperparameters used in the TinyLlama chat models include:

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| Learning rate | 1e-5 | Controls weight update size |
| Training epochs | 5 | Number of passes through the dataset |
| Batch size | 4 per device | Number of examples processed at once |
| Max sequence length | 512 | Maximum tokens in output responses |
| Warmup ratio | 0.05 | Portion of steps for learning rate warmup |

Sources: [sft/script.sh:7-39](), [sft/script.sh:43-76](), [sft/finetune.py:98-131]()

## Available Datasets

The fine-tuning system supports multiple instruction datasets:

| Dataset | Description | Use Case |
|---------|-------------|----------|
| OpenAssistant | High-quality conversational data | General assistant capabilities |
| Alpaca | Instruction-following dataset | Task completion abilities |
| Chip2 (OIG) | Open Instruction Generalist | Diverse instruction following |
| Self-instruct | Self-generated instructions | Task variety |
| HH-RLHF | Anthropic's helpful/harmless data | Safety alignment |
| Longform | Long-form response generation | Extended reasoning |

Custom datasets can be provided in JSON, JSONL, CSV, or TSV formats.

Sources: [sft/finetune.py:359-375](), [sft/finetune.py:378-404]()

## Chat Model Versions

TinyLlama has released several chat model versions fine-tuned from different base checkpoints:

```mermaid
graph TD
    subgraph "Base Models"
        B1["TinyLlama-1.1B-intermediate-step-240k-503b"]
        B2["TinyLlama-1.1B-intermediate-step-480k-1T"]
        B3["TinyLlama-1.1B-intermediate-step-715k-1.5T"]
    end
    
    subgraph "Chat Models"
        C1["TinyLlama-1.1B-Chat-v0.1"]
        C2["TinyLlama-1.1B-Chat-v0.3"]
        C3["TinyLlama-1.1B-Chat-v0.4"]
    end
    
    B1 --> |"SFT with\nOpenAssistant"| C1
    B2 --> |"SFT with\nOpenAssistant"| C2
    B3 --> |"SFT with\nOpenAssistant"| C3
```

Sources: [README.md:46-52]()

## Usage Guide

### Basic Fine-Tuning

To fine-tune a TinyLlama base model, use the `finetune.py` script with appropriate arguments. The following example shows how to fine-tune the 503B token base model:

```bash
# Basic fine-tuning command
accelerate launch --multi_gpu --num_processes 4 finetune.py \
    --model_name_or_path PY007/TinyLlama-1.1B-intermediate-step-240k-503b \
    --output_dir ./output/my_chat_model \
    --dataset oasst1 \
    --num_train_epochs 5 \
    --learning_rate 1e-5 \
    --per_device_train_batch_size 4
```

Sources: [sft/script.sh:7-39]()

### Advanced Configuration

For more control over the fine-tuning process, additional parameters can be specified:

```bash
# Advanced fine-tuning command
accelerate launch --multi_gpu --num_processes 4 finetune.py \
    --model_name_or_path PY007/TinyLlama-1.1B-intermediate-step-480k-1T \
    --output_dir ./output/advanced_chat_model \
    --dataset OpenAssistant/oasst_top1_2023-08-25 \
    --dataset_format oasst1 \
    --source_max_len 16 \
    --target_max_len 512 \
    --per_device_train_batch_size 4 \
    --num_train_epochs 5 \
    --learning_rate 1e-5 \
    --warmup_ratio 0.05 \
    --lr_scheduler_type constant \
    --weight_decay 0.0 \
    --seed 0 \
    --logging_steps 10 \
    --evaluation_strategy epoch \
    --save_strategy epoch
```

Sources: [sft/script.sh:43-76]()

## Data Collation Process

The `DataCollatorForCausalLM` class handles the preparation of training examples:

```mermaid
flowchart TD
    subgraph "DataCollatorForCausalLM"
        I["Input Examples\n(Instructions)"] --> T1["Add BOS Token to Input"]
        O["Output Examples\n(Responses)"] --> T2["Add EOS Token to Output"]
        
        T1 --> TK1["Tokenize Input"]
        T2 --> TK2["Tokenize Output"] 
        
        TK1 --> C["Combine Tokenized\nInput & Output"]
        TK2 --> C
        
        C --> M["Create Masks for Labels\n(Ignore Input Tokens)"]
        
        M --> P["Pad to Max Length"]
        
        P --> B["Batched Training Data"]
    end
```

Sources: [sft/finetune.py:251-302]()

## Performance Considerations

When fine-tuning TinyLlama models, consider the following:

1. **Memory Usage**: The entire fine-tuning process can be done on consumer GPUs with at least 24GB VRAM when distributed across multiple GPUs
2. **Training Time**: Fine-tuning typically takes a few hours on 4 A100 GPUs
3. **Parameter Efficiency**: Full parameter fine-tuning is used for TinyLlama chat models, but QLoRA or other parameter-efficient methods can be used for environments with less than 4GB GPU RAM
4. **Gradient Checkpointing**: Enabled by default to reduce memory usage at the cost of some computation overhead

Sources: [README.md:126-128](), [sft/finetune.py:122]()

## Future Improvements

The TinyLlama team is working on additional fine-tuning improvements, including:

- Adding more fine-tuning scripts 
- Supporting additional datasets
- Exploring parameter-efficient fine-tuning methods
- Community-contributed fine-tuned models

Sources: [README.md:131-138]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [README.md](README.md)

</details>



This document provides a comprehensive guide to the evaluation process and performance benchmarks for TinyLlama models. It covers the evaluation methodologies, specific benchmarks, and performance results across different model checkpoints and training stages. For information about training the models, see [Training Pipeline](#3).

## 1. Evaluation Overview

TinyLlama models are evaluated using two primary benchmark suites to assess their capabilities across different domains:

1. **GPT4All Benchmark Suite** - Focuses on commonsense reasoning abilities
2. **Instruct-Eval Benchmark Suite** - Measures problem-solving and instruction-following capabilities

The evaluation process tracks performance progression throughout the training journey, from 100B tokens to 3T tokens, for both base models and their fine-tuned chat variants.

```mermaid
flowchart TD
    subgraph "TinyLlama Models"
        BM["Base Models (Pretraining checkpoints)"]
        CM["Chat Models (Fine-tuned)"]
    end
    
    subgraph "Evaluation Frameworks"
        G4A["GPT4All Suite"]
        InstEval["Instruct-Eval Suite"]
    end
    
    subgraph "Result Analysis"
        Results["Performance Metrics"]
        Trends["Training Progression Analysis"]
    end
    
    BM --> G4A
    BM --> InstEval
    CM --> G4A
    
    G4A --> Results
    InstEval --> Results
    Results --> Trends
```

Sources: [EVAL.md:1-5](). [README.md:25-26]().

## 2. GPT4All Benchmark Suite

The GPT4All benchmark suite evaluates the model's commonsense reasoning capabilities across diverse tasks. This suite is widely used in the language model community, making it valuable for comparing TinyLlama's performance against other models.

### 2.1 Tasks and Metrics

The GPT4All evaluation for TinyLlama includes the following tasks:

| Task | Description | What it Measures |
|------|-------------|------------------|
| HellaSwag | Multiple-choice completion of scenarios | Common sense reasoning about everyday events |
| OpenBookQA (OBQA) | Multiple-choice elementary science questions | Science knowledge and reasoning |
| WinoGrande | Coreference resolution | Understanding of pronouns and entity relationships |
| ARC Challenge (ARC_c) | Multiple-choice questions from grade-school science exams (difficult subset) | Advanced scientific reasoning |
| ARC Easy (ARC_e) | Multiple-choice questions from grade-school science exams (easier subset) | Basic scientific reasoning |
| BoolQ | Yes/no questions | Reading comprehension and factual knowledge |
| PIQA | Physical commonsense reasoning | Understanding of physical interactions |

Each task produces an accuracy score, and the average across all tasks provides an overall performance metric.

```mermaid
flowchart TD
    subgraph "GPT4All Evaluation Flow"
        TLM["TinyLlama Model"]
        LMH["lm-eval-harness Tool"]
        
        subgraph "Tasks"
            HS["HellaSwag"]
            OBQA["OpenBookQA"]
            WG["WinoGrande"]
            ARC_C["ARC Challenge"]
            ARC_E["ARC Easy"]
            BQ["BoolQ"]
            PIQA["PIQA"]
        end
        
        AVG["Average Score"]
    end
    
    TLM --> LMH
    LMH --> HS & OBQA & WG & ARC_C & ARC_E & BQ & PIQA
    HS & OBQA & WG & ARC_C & ARC_E & BQ & PIQA --> AVG
```

Sources: [EVAL.md:3-8](). [EVAL.md:32-39]().

### 2.2 Running GPT4All Evaluations

TinyLlama models are evaluated using the lm-eval-harness tool from EleutherAI. The evaluation can be run with the following command:

```bash
python main.py \
    --model hf-causal \
    --model_args pretrained=MODEL_PATH,dtype="float" \
    --tasks hellaswag,openbookqa,winogrande,arc_easy,arc_challenge,boolq,piqa \
    --device cuda:0 --batch_size 32
```

Where `MODEL_PATH` should be replaced with the path to the HuggingFace model checkpoint (e.g., `PY007/TinyLlama-1.1B-Chat-v0.1`).

Sources: [EVAL.md:32-39]().

## 3. Instruct-Eval Benchmark Suite

The Instruct-Eval benchmark suite focuses on the model's ability to follow instructions and solve complex problems, complementing the commonsense reasoning evaluation from GPT4All.

### 3.1 Tasks and Metrics

The Instruct-Eval evaluation includes the following tasks:

| Task | Description | What it Measures |
|------|-------------|------------------|
| MMLU | Multi-task language understanding | Knowledge across 57 subjects (humanities, STEM, etc.) |
| BBH | Big-Bench Hard tasks | Complex reasoning capabilities |
| HumanEval | Python programming problems | Code generation ability |
| DROP | Reading comprehension with numerical reasoning | Arithmetic and logical reasoning |

```mermaid
flowchart TD
    subgraph "Instruct-Eval Flow"
        TLM["TinyLlama Model"]
        IE["instruct-eval Tool"]
        
        subgraph "Tasks"
            MMLU["MMLU (57 Subjects)"]
            BBH["Big-Bench Hard"]
            HE["HumanEval"]
            DROP["DROP"]
        end
    end
    
    TLM --> IE
    IE --> MMLU & BBH & HE & DROP
```

Sources: [EVAL.md:43-46]().

### 3.2 Running Instruct-Eval Evaluations

The Instruct-Eval benchmarks can be run using the instruct-eval tool with the following commands:

```bash
# For MMLU benchmark
CUDA_VISIBLE_DEVICES=0 python main.py mmlu --model_name llama --model_path MODEL_PATH

# For BBH benchmark
CUDA_VISIBLE_DEVICES=1 python main.py bbh --model_name llama --model_path MODEL_PATH

# For DROP benchmark
CUDA_VISIBLE_DEVICES=2 python main.py drop --model_name llama --model_path MODEL_PATH

# For HumanEval benchmark
CUDA_VISIBLE_DEVICES=3 python main.py humaneval --model_name llama --n_sample 1 --model_path MODEL_PATH
```

Replace `MODEL_PATH` with the path to the specific TinyLlama model checkpoint to evaluate.

Sources: [EVAL.md:57-63]().

## 4. Performance Results

This section presents the performance results of TinyLlama models across different training stages and benchmark suites.

### 4.1 GPT4All Results

#### 4.1.1 Base Models Performance

The following table shows the performance progression of TinyLlama base models as training advanced from 100B to 3T tokens:

| Model | Tokens | HellaSwag | OBQA | WinoGrande | ARC_c | ARC_e | BoolQ | PIQA | Average |
|-------|--------|-----------|------|------------|-------|-------|-------|------|---------|
| Pythia-1.0B (baseline) | 300B | 47.16 | 31.40 | 53.43 | 27.05 | 48.99 | 60.83 | 69.21 | 48.30 |
| TinyLlama-1.1B (50K) | 103B | 43.50 | 29.80 | 53.28 | 24.32 | 44.91 | 59.66 | 67.30 | 46.11 |
| TinyLlama-1.1B (240K) | 503B | 49.56 | 31.40 | 55.80 | 26.54 | 48.32 | 56.91 | 69.42 | 48.28 |
| TinyLlama-1.1B (480K) | 1T | 52.54 | 33.40 | 55.96 | 27.82 | 52.36 | 59.54 | 69.91 | 50.22 |
| TinyLlama-1.1B (715K) | 1.5T | 53.68 | 35.20 | 58.33 | 29.18 | 51.89 | 59.08 | 71.65 | 51.29 |
| TinyLlama-1.1B (955K) | 2T | 54.63 | 33.40 | 56.83 | 28.07 | 54.67 | 63.21 | 70.67 | 51.64 |
| TinyLlama-1.1B (1195K) | 2.5T | 58.96 | 34.40 | 58.72 | 31.91 | 56.78 | 63.21 | 73.07 | 53.86 |
| TinyLlama-1.1B (1431K) | 3T | 59.20 | 36.00 | 59.12 | 30.12 | 55.25 | 57.83 | 73.29 | 52.99 |

Sources: [EVAL.md:8-18](). [README.md:32-42]().

#### 4.1.2 Chat Models Performance

The following table displays the performance of TinyLlama chat models, which are fine-tuned versions of base models:

| Model | Base Tokens | HellaSwag | OBQA | WinoGrande | ARC_c | ARC_e | BoolQ | PIQA | Average |
|-------|-------------|-----------|------|------------|-------|-------|-------|------|---------|
| TinyLlama-1.1B-Chat-v0.1 | 503B | 53.81 | 32.20 | 55.01 | 28.67 | 49.62 | 58.04 | 69.64 | 49.57 |
| TinyLlama-1.1B-Chat-v0.2 | 503B | 53.63 | 32.80 | 54.85 | 28.75 | 49.16 | 55.72 | 69.48 | 49.20 |
| TinyLlama-1.1B-Chat-v0.3 | 1T | 56.81 | 34.20 | 55.80 | 30.03 | 53.20 | 59.57 | 69.91 | 51.36 |
| TinyLlama-1.1B-Chat-v0.4 | 1.5T | 58.59 | 35.40 | 58.80 | 30.80 | 54.04 | 57.31 | 71.16 | 52.30 |

Sources: [EVAL.md:21-27](). [README.md:47-52]().

### 4.2 Instruct-Eval Results

The following table presents the performance of TinyLlama base models on the Instruct-Eval benchmarks:

| Model | MMLU | BBH | HumanEval | DROP |
|-------|------|-----|-----------|------|
| Pythia-1.0B | 25.70 | 28.19 | 1.83 | 4.25 |
| TinyLlama-1.1B (50K) | 26.45 | 28.82 | 5.49 | 11.42 |
| TinyLlama-1.1B (240K) | 26.16 | 28.83 | 4.88 | 12.43 |
| TinyLlama-1.1B (480K) | 24.65 | 29.21 | 6.1 | 13.03 |
| TinyLlama-1.1B (715K) | 24.85 | 28.2 | 7.93 | 14.43 |
| TinyLlama-1.1B (955K) | 25.97 | 29.07 | 6.71 | 13.14 |
| TinyLlama-1.1B (1195K) | 25.92 | 29.32 | 9.15 | 15.45 |

Sources: [EVAL.md:46-56]().

## 5. Performance Analysis and Visualization

### 5.1 Training Progression Analysis

The performance of TinyLlama models consistently improves with more training tokens across most benchmarks, demonstrating the value of extended training beyond traditional Chinchilla-optimal scaling.

```mermaid
graph TD
    subgraph "GPT4All Average Score Progression"
        direction LR
        T1["103B tokens"] --> T2["503B tokens"]
        T2 --> T3["1T tokens"]
        T3 --> T4["1.5T tokens"]
        T4 --> T5["2T tokens"]
        T5 --> T6["2.5T tokens"]
        T6 --> T7["3T tokens"]
        
        style T1 fontsize:12px
        style T2 fontsize:12px
        style T3 fontsize:12px
        style T4 fontsize:12px
        style T5 fontsize:12px
        style T6 fontsize:12px
        style T7 fontsize:12px
    end
    
    T1 --"46.11"--> T2
    T2 --"48.28"--> T3
    T3 --"50.22"--> T4
    T4 --"51.29"--> T5
    T5 --"51.64"--> T6
    T6 --"53.86"--> T7
    T7 --"52.99"-->|"Slight decrease"| End["Final"]
```

Sources: [EVAL.md:8-18](). [README.md:178-186]().

### 5.2 Base vs. Chat Model Comparison

Fine-tuning into chat models consistently improves performance across most GPT4All benchmarks. This improvement can be attributed to two factors:

1. The supervised fine-tuning (SFT) process helps "cool down" the learning rate that hasn't fully decreased during pretraining
2. The instruction-tuning format better elicits the model's internal knowledge

```mermaid
flowchart LR
    subgraph "Performance Improvement Path"
        B1["Base Model\n(503B tokens)"]
        C1["Chat Model v0.1\n(fine-tuned from 503B)"]
        B2["Base Model\n(1T tokens)"]
        C2["Chat Model v0.3\n(fine-tuned from 1T)"]
        B3["Base Model\n(1.5T tokens)"]
        C3["Chat Model v0.4\n(fine-tuned from 1.5T)"]
    end
    
    B1 --"48.28 → 49.57\n(+1.29)"--> C1
    B2 --"50.22 → 51.36\n(+1.14)"--> C2
    B3 --"51.29 → 52.30\n(+1.01)"--> C3
```

Sources: [EVAL.md:21-30]().

### 5.3 Performance Anomalies

A notable anomaly is observed between the 2.5T and 3T checkpoints, where there's a slight performance regression. This is potentially related to a known bug with the beginning-of-sequence token ID that was identified and documented in the project history.

Sources: [README.md:43-44]().

## 6. Conclusion

The evaluation results demonstrate that TinyLlama achieves strong performance for its parameter count (1.1B), with results improving substantially as training progresses from 100B to 3T tokens. The 2.5T checkpoint shows the best overall performance on GPT4All benchmarks, achieving an average score of 53.86, which is 5.56 points higher than the Pythia-1.0B baseline trained on 300B tokens.

Fine-tuning into chat models provides consistent improvements to performance, indicating that the supervised fine-tuning process effectively leverages the knowledge acquired during pretraining.

For detailed information on how to use these models, refer to [Usage and Applications](#5).

Sources: [EVAL.md:1-63](). [README.md:25-52]().

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)

</details>



This page documents the benchmarking methodologies and tools used to evaluate TinyLlama models, covering both commonsense reasoning and problem-solving capabilities. For detailed performance results across different model versions, see [Performance Results](#4.2).

## Overview of TinyLlama Evaluation

TinyLlama models are evaluated using two primary benchmark suites: GPT4All for assessing commonsense reasoning and Instruct-Eval for measuring problem-solving abilities. These benchmarks provide a standardized way to compare TinyLlama's performance at different training stages and against baseline models like Pythia-1.0B.

```mermaid
graph TD
    TinyLlama["TinyLlama Models"] --> Evaluation["Benchmark Evaluation"]
    
    Evaluation --> GPT4All["GPT4All Suite"]
    Evaluation --> InstructEval["Instruct-Eval Suite"]
    
    GPT4All --> GTask["Commonsense Reasoning Tasks"]
    InstructEval --> ITask["Problem-Solving Tasks"]
    
    GTask --> GPT4AllMetrics["Performance Metrics"]
    ITask --> InstructEvalMetrics["Performance Metrics"]
```

Sources: [EVAL.md:3-5](), [EVAL.md:43-44]()

## GPT4All Benchmark Suite

The GPT4All benchmark suite evaluates commonsense reasoning abilities across seven diverse tasks. These benchmarks provide a comprehensive assessment of the model's ability to understand and reason about everyday concepts and situations.

### Tasks and Metrics

The suite includes the following tasks:

```mermaid
graph TD
    GPT4All["GPT4All Benchmark Suite"] --> HS["HellaSwag\n(Commonsense NLI)"]
    GPT4All --> OBQA["OpenBookQA\n(Knowledge-based QA)"]
    GPT4All --> WG["WinoGrande\n(Coreference Resolution)"]
    GPT4All --> ARCC["ARC Challenge\n(Science QA - Hard)"]
    GPT4All --> ARCE["ARC Easy\n(Science QA - Easy)"]
    GPT4All --> BQ["BoolQ\n(Yes/No Questions)"]
    GPT4All --> PIQA["PIQA\n(Physical Commonsense)"]
    
    HS & OBQA & WG & ARCC & ARCE & BQ & PIQA --> AVG["Average Score\n(Overall Measure)"]
```

Sources: [EVAL.md:3-5](), [EVAL.md:9-18](), [EVAL.md:22-27]()

### Evaluation Method

The GPT4All benchmarks report normalized accuracy (`acc_norm`) by default. This standardizes the comparison across different models and tasks.

The evaluation is performed using the [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) tool with the following command:

```bash
python main.py \
    --model hf-causal \
    --model_args pretrained=MODEL_PATH,dtype="float" \
    --tasks hellaswag,openbookqa,winogrande,arc_easy,arc_challenge,boolq,piqa \
    --device cuda:0 --batch_size 32
```

Sources: [EVAL.md:32-39]()

## Instruct-Eval Benchmark Suite

The Instruct-Eval suite focuses on evaluating problem-solving capabilities, specifically testing the model's ability to follow instructions and solve complex tasks.

### Tasks and Metrics

The suite includes four key tasks:

```mermaid
graph TD
    InstructEval["Instruct-Eval Benchmark Suite"] --> MMLU["MMLU\n(Massive Multitask Language Understanding)"]
    InstructEval --> BBH["BBH\n(BIG-Bench Hard)"]
    InstructEval --> HE["HumanEval\n(Code Generation)"]
    InstructEval --> DROP["DROP\n(Reading Comprehension)"]
```

Sources: [EVAL.md:43-56]()

### Task Descriptions

1. **MMLU (Massive Multitask Language Understanding)**: Tests knowledge across 57 subjects including mathematics, history, law, and more.
2. **BBH (BIG-Bench Hard)**: Focuses on challenging reasoning tasks.
3. **HumanEval**: Evaluates code generation capabilities.
4. **DROP**: Tests reading comprehension and numerical reasoning.

### Evaluation Method

The Instruct-Eval benchmarks are run using the [instruct-eval](https://github.com/declare-lab/instruct-eval) repository with commands like:

```bash
CUDA_VISIBLE_DEVICES=0 python main.py mmlu --model_name llama --model_path MODEL_PATH
CUDA_VISIBLE_DEVICES=1 python main.py bbh --model_name llama --model_path MODEL_PATH
CUDA_VISIBLE_DEVICES=2 python main.py drop --model_name llama --model_path MODEL_PATH
CUDA_VISIBLE_DEVICES=3 python main.py humaneval --model_name llama --n_sample 1 --model_path MODEL_PATH
```

Sources: [EVAL.md:57-63]()

## Benchmark Flow Process

The following diagram illustrates the overall flow from model checkpoints to benchmark results:

```mermaid
flowchart TD
    subgraph "Models"
        BaseModels["Base Models\nAt different token stages\n(100B, 500B, 1T, 1.5T, 2T, 2.5T, 3T)"]
        ChatModels["Chat Models\n(v0.1, v0.2, v0.3, v0.4)"]
    end
    
    subgraph "Evaluation Tools"
        LMEval["lm-evaluation-harness\n(GPT4All)"]
        InstEval["instruct-eval\n(Instruct-Eval)"]
    end
    
    subgraph "Results"
        CommonsenseScores["Commonsense Reasoning Scores\n(GPT4All)"]
        ProblemSolvingScores["Problem-Solving Scores\n(Instruct-Eval)"]
    end
    
    BaseModels --> LMEval
    BaseModels --> InstEval
    ChatModels --> LMEval
    
    LMEval --> CommonsenseScores
    InstEval --> ProblemSolvingScores
```

Sources: [EVAL.md:7-27](), [EVAL.md:47-56]()

## Benchmark Result Types

TinyLlama benchmark results are categorized as follows:

| Category | Benchmark Suite | Model Types | Metrics Reported |
|----------|----------------|------------|-----------------|
| Commonsense Reasoning | GPT4All | Base & Chat Models | Individual task scores & average |
| Problem-Solving | Instruct-Eval | Base Models | Individual task scores |

Each model version is evaluated at different training stages, as measured by the number of tokens processed during pretraining (e.g., 103B, 503B, 1T, 1.5T, etc.).

Sources: [EVAL.md:9-27](), [EVAL.md:47-56]()

## Observations from Benchmark Results

Some key observations from the benchmark results include:

1. **Performance Improves with Training**: There is a general upward trend in performance as models are trained on more tokens.
  
2. **Fine-tuning Benefits**: Chat models show significant improvements over their base counterparts. This is attributed to:
   - Learning rate cool-down during fine-tuning
   - Better elicitation of the model's internal knowledge during the supervised fine-tuning (SFT) stage

3. **Comparison with Pythia**: TinyLlama models trained on sufficient tokens outperform the Pythia-1.0B baseline despite Pythia being trained on 300B tokens.

Sources: [EVAL.md:30-31]()

## Conclusion

The benchmarking framework for TinyLlama provides a comprehensive evaluation of the model's capabilities across different training stages and fine-tuning approaches. The combination of GPT4All for commonsense reasoning and Instruct-Eval for problem-solving offers a balanced assessment of the model's overall performance.

These benchmarks help quantify improvements as the model trains on more data and undergoes supervised fine-tuning, providing valuable insights for further development of the TinyLlama models.

---

# Page: Performance Results

# Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [README.md](README.md)

</details>



This page documents the detailed performance evaluation results of the TinyLlama-1.1B model across various benchmarks, training milestones, and model variants. It provides comprehensive metrics to track the model's performance improvement as it was trained on increasing amounts of data, as well as comparisons between base and chat-tuned versions.

For information about the benchmarks and evaluation methodology, see [Benchmarks](#4.1). For details on usage and inference performance, see [Usage and Applications](#5).

## Training Milestones and Checkpoints

TinyLlama was trained progressively on 3 trillion tokens, with checkpoints released at various milestones. This systematic approach allows for thorough analysis of how performance scales with training data.

```mermaid
timeline
    title "TinyLlama Training Progression and Checkpoint Release Timeline"
    section Base Models
        2023-09-04 : "105B Tokens" : "Step 50k"
        2023-09-16 : "503B Tokens" : "Step 240k"
        2023-10-01 : "1T Tokens" : "Step 480k"
        2023-11-04 : "1.5T Tokens" : "Step 715k"
        2023-11-20 : "2T Tokens" : "Step 955k"
        2023-12-11 : "2.5T Tokens" : "Step 1195k"
        2023-12-28 : "3T Tokens" : "Step 1431k"
    section Chat Models
        2023-09-16 : "Chat-V0.1" : "Based on 503B checkpoint"
        2023-10-01 : "Chat-V0.3" : "Based on 1T checkpoint"
        2023-11-04 : "Chat-V0.4" : "Based on 1.5T checkpoint"
```

Sources: [README.md:33-52]()

## GPT4All Benchmark Results

TinyLlama was evaluated on the GPT4All benchmarks which test commonsense reasoning across multiple tasks. The suite includes HellaSwag, OpenBookQA, WinoGrande, ARC (Challenge and Easy), BoolQ, and PIQA.

### Base Models Performance

The table below shows performance improvements of base models as training progressed from 105B to 3T tokens:

| Model | Tokens | HellaSwag | Obqa | WinoGrande | ARC_c | ARC_e | boolq | piqa | avg |
|-------|--------|-----------|------|------------|-------|-------|-------|------|-----|
| Pythia-1.0B (baseline) | 300B | 47.16 | 31.40 | 53.43 | 27.05 | 48.99 | 60.83 | 69.21 | 48.30 |
| TinyLlama-105B | 105B | 43.50 | 29.80 | 53.28 | 24.32 | 44.91 | 59.66 | 67.30 | 46.11 |
| TinyLlama-503B | 503B | 49.56 | 31.40 | 55.80 | 26.54 | 48.32 | 56.91 | 69.42 | 48.28 |
| TinyLlama-1T | 1T | 52.54 | 33.40 | 55.96 | 27.82 | 52.36 | 59.54 | 69.91 | 50.22 |
| TinyLlama-1.5T | 1.5T | 53.68 | 35.20 | 58.33 | 29.18 | 51.89 | 59.08 | 71.65 | 51.29 |
| TinyLlama-2T | 2T | 54.63 | 33.40 | 56.83 | 28.07 | 54.67 | 63.21 | 70.67 | 51.64 |
| TinyLlama-2.5T | 2.5T | 58.96 | 34.40 | 58.72 | 31.91 | 56.78 | 63.21 | 73.07 | 53.86 |
| TinyLlama-3T | 3T | 59.20 | 36.00 | 59.12 | 30.12 | 55.25 | 57.83 | 73.29 | 52.99 |

Sources: [EVAL.md:7-18]()

### Chat Models Performance

The chat models, fine-tuned from base models, show improved performance compared to their base counterparts:

| Model | Base Tokens | HellaSwag | Obqa | WinoGrande | ARC_c | ARC_e | boolq | piqa | avg |
|-------|-------------|-----------|------|------------|-------|-------|-------|------|-----|
| TinyLlama-Chat-v0.1 | 503B | 53.81 | 32.20 | 55.01 | 28.67 | 49.62 | 58.04 | 69.64 | 49.57 |
| TinyLlama-Chat-v0.2 | 503B | 53.63 | 32.80 | 54.85 | 28.75 | 49.16 | 55.72 | 69.48 | 49.20 |
| TinyLlama-Chat-v0.3 | 1T | 56.81 | 34.20 | 55.80 | 30.03 | 53.20 | 59.57 | 69.91 | 51.36 |
| TinyLlama-Chat-v0.4 | 1.5T | 58.59 | 35.40 | 58.80 | 30.80 | 54.04 | 57.31 | 71.16 | 52.30 |

Sources: [EVAL.md:21-27]()

```mermaid
graph LR
    subgraph "CommonSense Reasoning Benchmarks"
        HS["HellaSwag"]
        OBQA["OpenBookQA"]
        WG["WinoGrande"]
        ARC_C["ARC-Challenge"]
        ARC_E["ARC-Easy"]
        BQ["BoolQ"]
        PIQA["PIQA"]
    end
    
    subgraph "Model Progression"
        direction TB
        BM["Base Models"]
        CM["Chat Models"]
        
        BM --> BM105B["105B tokens (46.11%)"]
        BM105B --> BM503B["503B tokens (48.28%)"]
        BM503B --> BM1T["1T tokens (50.22%)"]
        BM1T --> BM1_5T["1.5T tokens (51.29%)"]
        BM1_5T --> BM2T["2T tokens (51.64%)"]
        BM2T --> BM2_5T["2.5T tokens (53.86%)"]
        BM2_5T --> BM3T["3T tokens (52.99%)"]
        
        BM503B -.-> CM01["Chat v0.1 (49.57%)"]
        BM1T -.-> CM03["Chat v0.3 (51.36%)"]
        BM1_5T -.-> CM04["Chat v0.4 (52.30%)"]
    end
    
    CommonSense["Average Performance"] --- BM
    CommonSense --- CM
```

Sources: [EVAL.md:7-27]()

### Key Performance Observations (GPT4All)

1. **Consistent Improvement**: Average performance generally improves with more training data, from 46.11% at 105B tokens to a peak of 53.86% at 2.5T tokens.

2. **Chat Models Advantage**: Chat models consistently outperform their base model counterparts. For example, Chat-v0.1 (49.57%) outperforms the 503B base model (48.28%) despite being fine-tuned on the same base checkpoint.

3. **Performance Anomaly**: There's a slight performance drop from 2.5T (53.86%) to 3T tokens (52.99%), which the developers attribute to a BOS token issue that was fixed between these checkpoints.

4. **Task-Specific Patterns**: Some tasks like HellaSwag and PIQA show consistent improvement with more training data, while others like BoolQ show more variable results.

Sources: [README.md:44](, [EVAL.md:7-30]()

## Instruct-Eval Benchmark Results

TinyLlama was also evaluated on the Instruct-Eval suite, which includes benchmarks like MMLU (multiple-choice questions across 57 subjects), BBH (Big-Bench Hard tasks), HumanEval (code generation), and DROP (reading comprehension requiring numerical reasoning).

| Model | MMLU | BBH | HumanEval | DROP |
|-------|------|-----|-----------|------|
| Pythia-1.0B | 25.70 | 28.19 | 1.83 | 4.25 |
| TinyLlama-105B | 26.45 | 28.82 | 5.49 | 11.42 |
| TinyLlama-503B | 26.16 | 28.83 | 4.88 | 12.43 |
| TinyLlama-1T | 24.65 | 29.21 | 6.1 | 13.03 |
| TinyLlama-1.5T | 24.85 | 28.2 | 7.93 | 14.43 |
| TinyLlama-2T | 25.97 | 29.07 | 6.71 | 13.14 |
| TinyLlama-2.5T | 25.92 | 29.32 | 9.15 | 15.45 |

Sources: [EVAL.md:43-56]()

```mermaid
flowchart LR
    subgraph "Instruct-Eval Benchmarks"
        MMLU["MMLU (Multi-subject\nKnowledge)"]
        BBH["BBH (Reasoning\nTasks)"]
        HE["HumanEval (Code\nGeneration)"]
        DROP["DROP (Numerical\nReasoning)"]
    end
    
    subgraph "TinyLlama Evaluation Flow"
        direction TB
        Model["TinyLlama\nCheckpoints"] --> Eval["Instruct-Eval\nFramework"]
        Eval --> Results["Performance\nMetrics"]
    end
    
    MMLU --> Eval
    BBH --> Eval
    HE --> Eval
    DROP --> Eval
    
    Results --> Analysis["Analysis &\nComparison"]
```

Sources: [EVAL.md:43-63]()

### Key Performance Observations (Instruct-Eval)

1. **HumanEval and DROP**: TinyLlama shows significant improvement in code generation (HumanEval) and numerical reasoning (DROP) tasks with increased training data. HumanEval performance improved from 5.49% to 9.15%, and DROP from 11.42% to 15.45%.

2. **MMLU and BBH**: Performance on knowledge-based tasks (MMLU) and reasoning tasks (BBH) shows less consistent improvement with more training data.

3. **Comparison to Baseline**: TinyLlama consistently outperforms the Pythia-1.0B baseline on these benchmarks, particularly on HumanEval and DROP tasks.

Sources: [EVAL.md:43-56]()

## Training and Inference Efficiency

### Training Throughput

TinyLlama's training implementation achieves high efficiency compared to similar models:

| Model | A100 GPU hours taken on 300B tokens |
|-------|-------------------------------------|
| TinyLlama-1.1B | 3456 |
| Pythia-1.0B | 4830 |
| MPT-1.3B | 7920 |

Sources: [README.md:106-110]()

The codebase includes several optimizations that contribute to this efficiency:
- Flash Attention 2
- Fused LayerNorm
- Fused SwiGLU
- Fused cross entropy loss
- Fused rotary positional embedding

These optimizations enable a throughput of approximately 24,000 tokens per second per A100-40G GPU, achieving 56% model flops utilization without activation checkpointing.

Sources: [README.md:90-102]()

### Inference Performance

TinyLlama also demonstrates efficient inference across different frameworks:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| Llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

Sources: [README.md:114-120]()

```mermaid
graph TD
    subgraph "Training Optimizations"
        FA2["Flash Attention 2"]
        FLN["Fused LayerNorm"]
        FSG["Fused SwiGLU"]
        FCEL["Fused Cross Entropy Loss"]
        FRPE["Fused Rotary PE"]
    end
    
    subgraph "Inference Frameworks"
        VLLM["vLLM\n(7094.5 tokens/sec on A40)"]
        LCPP["llama.cpp\n(71.8 tokens/sec on M2)"]
        HF["HuggingFace\nTransformers"]
    end
    
    Train["Training Pipeline"] --> Perform["Performance\n(24k tokens/sec per A100)"]
    FA2 --> Train
    FLN --> Train
    FSG --> Train
    FCEL --> Train
    FRPE --> Train
    
    Models["TinyLlama Models"] --> VLLM
    Models --> LCPP
    Models --> HF
```

Sources: [README.md:90-120]()

## Practical Applications

The strong performance-to-size ratio of TinyLlama makes it suitable for several practical applications:

1. **Speculative Decoding**: Assisting larger models for faster inference (see [Speculative Decoding](#5.3))
2. **Edge Devices**: Deployment on devices with limited memory and computational capacity
3. **Real-time Applications**: Enabling responsive dialogue generation in applications like video games

A 4-bit quantized TinyLlama-1.1B model requires only 637MB of memory, making it suitable for deployment in resource-constrained environments.

Sources: [README.md:58-64]()

## Reproduction of Results

The performance metrics can be reproduced using the evaluation frameworks mentioned in the documentation:

### GPT4All Benchmarks

```
python main.py \
    --model hf-causal \
    --model_args pretrained=PY007/TinyLlama-1.1B-Chat-v0.1,dtype="float" \
    --tasks hellaswag,openbookqa,winogrande,arc_easy,arc_challenge,boolq,piqa\
    --device cuda:0 --batch_size 32
```

Sources: [EVAL.md:32-39]()

### Instruct-Eval Benchmarks

```
CUDA_VISIBLE_DEVICES=0 python main.py mmlu --model_name llama --model_path PY007/TinyLlama-1.1B-intermediate-step-480K-1T
CUDA_VISIBLE_DEVICES=1 python main.py bbh --model_name llama --model_path PY007/TinyLlama-1.1B-intermediate-step-480K-1T
CUDA_VISIBLE_DEVICES=2 python main.py drop --model_name llama --model_path PY007/TinyLlama-1.1B-intermediate-step-480K-1T
CUDA_VISIBLE_DEVICES=3 python main.py humaneval  --model_name llama  --n_sample 1 --model_path PY007/TinyLlama-1.1B-intermediate-step-480K-1T
```

Sources: [EVAL.md:57-63]()

## Summary

TinyLlama demonstrates impressive performance scaling with increasing training data, showing that even compact 1.1B parameter models can benefit significantly from extended pretraining beyond typical token counts. The model achieves competitive performance on commonsense reasoning and specialized tasks while maintaining high efficiency for both training and inference.

The performance results validate the project's approach of training a small model on a large amount of data (3T tokens), challenging the common assumption that smaller models quickly saturate in performance. The chat-tuned variants further enhance performance, showing the value of supervised fine-tuning even on models trained on large datasets.

Sources: [README.md:175-187](), [EVAL.md:1-63]()

---

# Page: Usage and Applications

# Usage and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/simple_inference.py](sft/simple_inference.py)
- [sft/simple_inference2.py](sft/simple_inference2.py)

</details>



This document provides a comprehensive guide on how to use TinyLlama models for various applications. It covers the different ways to load and run inference with TinyLlama models, demonstrates practical examples, and explains specialized application scenarios. For information about the model architecture, see [Model Architecture](#2), and for the fine-tuning process, see [Supervised Fine-Tuning](#3.3).

## Overview of TinyLlama Models

TinyLlama offers several model variants that can be used for different applications, divided into two main categories: base models and chat models.

### Base Models

Base models are the foundation models trained on the complete dataset without specific fine-tuning for conversations. These models are suitable for general-purpose text generation and as building blocks for further fine-tuning.

| Model | Tokens | Checkpoint Link |
|-------|--------|----------------|
| TinyLlama-1.1B (105B tokens) | 105B | PY007/TinyLlama-1.1B-step-50K-105b |
| TinyLlama-1.1B (503B tokens) | 503B | PY007/TinyLlama-1.1B-intermediate-step-240k-503b |
| TinyLlama-1.1B (1T tokens) | 1T | PY007/TinyLlama-1.1B-intermediate-step-480k-1T |
| TinyLlama-1.1B (1.5T tokens) | 1.5T | PY007/TinyLlama-1.1B-intermediate-step-715k-1.5T |
| TinyLlama-1.1B (2T tokens) | 2T | TinyLlama/TinyLlama-1.1B-intermediate-step-955k-token-2T |
| TinyLlama-1.1B (2.5T tokens) | 2.5T | TinyLlama/TinyLlama-1.1B-intermediate-step-1195k-token-2.5T |
| TinyLlama-1.1B (3T tokens) | 3T | TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T |

### Chat Models

Chat models are fine-tuned versions of the base models, specifically optimized for conversation scenarios.

| Model | Base | Checkpoint Link |
|-------|------|----------------|
| TinyLlama-1.1B-Chat-V0.1 | 503B tokens | PY007/TinyLlama-1.1B-Chat-v0.1 |
| TinyLlama-1.1B-Chat-V0.3 | 1T tokens | PY007/TinyLlama-1.1B-Chat-v0.3 |
| TinyLlama-1.1B-Chat-V0.4 | 1.5T tokens | TinyLlama/TinyLlama-1.1B-Chat-v0.4 |

Sources: [README.md:33-52]()

## Inference Methods

There are several ways to run inference with TinyLlama models, each with different performance characteristics and deployment requirements.

### Model Loading and Inference Flow

**Diagram: TinyLlama Inference Methods**
```mermaid
flowchart TD
    subgraph "Model Selection"
        BASEM["Base Models"]
        CHATM["Chat Models"]
    end

    subgraph "Framework Choice"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        CPP["llama.cpp"]
    end

    subgraph "Inference Configuration"
        TOK["Tokenization"]
        GEN["Generation Parameters"]
        DTY["Data Type (FP16/INT8/INT4)"]
    end

    subgraph "Output Processing"
        DETOK["Detokenization"]
        PP["Post-processing"]
    end

    BASEM --> HF & VLLM & CPP
    CHATM --> HF & VLLM & CPP
    
    HF & VLLM & CPP --> TOK
    TOK --> GEN
    GEN --> DTY
    DTY --> DETOK
    DETOK --> PP
```

Sources: [README.md:114-120]()

### Using HuggingFace Transformers

The most straightforward way to use TinyLlama is through the HuggingFace Transformers library:

```python
from transformers import AutoTokenizer
import transformers 
import torch

# Load model and tokenizer
model_name = "PY007/TinyLlama-1.1B-Chat-v0.1"
tokenizer = AutoTokenizer.from_pretrained(model_name)
pipeline = transformers.pipeline(
    "text-generation",
    model=model_name,
    torch_dtype=torch.float16,
    device_map="auto",
)

# Format prompt
prompt = "Give me detailed info about Joe Biden."
formatted_prompt = f"### Human: {prompt} ### Assistant:"

# Generate response
sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

# Print result
for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

Sources: [sft/simple_inference.py:1-29]()

### Using vLLM

vLLM provides significantly faster inference, especially for batch processing and serving:

**Diagram: vLLM Inference Pipeline**
```mermaid
flowchart LR
    subgraph "vLLM Framework"
        LOAD["Load TinyLlama Model"]
        CACHE["KV Cache Management"]
        PAGEA["Paged Attention"]
        BATCH["Continuous Batching"]
    end

    subgraph "Performance"
        THRU["7094.5 tokens/sec\non A40 GPU"]
    end

    LOAD --> CACHE --> PAGEA --> BATCH --> THRU
```

Example of using vLLM with TinyLlama:

```python
from vllm import LLM, SamplingParams

# Initialize the model
model = LLM(model="PY007/TinyLlama-1.1B-Chat-v0.1", dtype="half")

# Set sampling parameters
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.9,
    max_tokens=1024,
)

# Format prompt
prompt = "### Human: Explain quantum computing in simple terms. ### Assistant:"

# Generate completion
outputs = model.generate([prompt], sampling_params)

# Print result
print(outputs[0].outputs[0].text)
```

Sources: [README.md:118-119]()

### Using llama.cpp

For deployment on edge devices or CPU-only environments, llama.cpp provides efficient inference:

**Diagram: llama.cpp Deployment Flow**
```mermaid
flowchart TD
    subgraph "Model Conversion"
        HF["HuggingFace Model"]
        GGUF["GGUF Format"]
    end

    subgraph "Quantization"
        Q4["4-bit Quantization"]
        Q5["5-bit Quantization"]
        Q8["8-bit Quantization"]
    end

    subgraph "Deployment"
        CPU["CPU Inference"]
        EDGE["Edge Devices"]
        MOB["Mobile Deployment"]
    end

    HF --> GGUF
    GGUF --> Q4 & Q5 & Q8
    Q4 & Q5 & Q8 --> CPU & EDGE & MOB
```

Example command for using llama.cpp:

```bash
# Convert model to GGUF format (if needed)
python3 convert.py /path/to/TinyLlama-1.1B-Chat-v0.1

# Quantize and run inference
./quantize /path/to/gguf-model.bin q4_0
./main -m /path/to/gguf-model-q4_0.bin -n 1024 -p "### Human: Tell me about climate change. ### Assistant:"
```

Sources: [README.md:117-118]()

## Application Scenarios

TinyLlama can be used in a variety of application scenarios due to its small size and efficient inference.

### Speculative Decoding Assistant

One of the key applications of TinyLlama is to serve as a speculative decoding assistant for larger models, improving their inference speed.

**Diagram: Speculative Decoding with TinyLlama**
```mermaid
sequenceDiagram
    participant User
    participant "TinyLlama-1.1B" as Small
    participant "LargeModel (7B+)" as Large

    User->>Small: Input prompt
    Small->>Small: Generate candidate tokens quickly
    Small->>Large: Send prompt + candidate tokens
    Large->>Large: Verify candidates (parallel)
    Large->>User: Return verified response
    
    Note over Small,Large: TinyLlama generates candidate tokens<br>that the larger model verifies in parallel,<br>significantly accelerating inference
```

Sources: [README.md:59-61](), [README.md:19]()

### Edge Computing Applications

TinyLlama's compact size makes it suitable for deployment on devices with limited resources:

**Diagram: TinyLlama in Edge Computing**
```mermaid
flowchart TD
    subgraph "TinyLlama Model"
        QM["Quantized Model\n(~637MB at 4-bit)"]
    end

    subgraph "Edge Devices"
        PHONE["Smartphones"]
        EMB["Embedded Systems"]
        IOT["IoT Devices"]
        RASP["Raspberry Pi"]
    end

    subgraph "Applications"
        OFFT["Offline Translation"]
        ASST["Local Assistant"]
        ANAL["On-device Analysis"]
    end

    QM --> PHONE & EMB & IOT & RASP
    PHONE & EMB & IOT & RASP --> OFFT & ASST & ANAL
```

Sources: [README.md:61-62]()

### Real-time Applications

The small size and fast inference speed make TinyLlama suitable for real-time applications:

**Diagram: Real-time Application Architecture**
```mermaid
flowchart LR
    subgraph "Game Engine"
        INP["Player Input"]
        GAME["Game State"]
        RESP["NPC Response"]
    end

    subgraph "TinyLlama Integration"
        CONT["Context Builder"]
        MODEL["TinyLlama-1.1B"]
        PARSE["Response Parser"]
    end

    INP --> GAME
    GAME --> CONT
    CONT --> MODEL
    MODEL --> PARSE
    PARSE --> RESP
    RESP --> GAME
```

Sources: [README.md:62]()

## Inference Performance

TinyLlama offers impressive inference performance across different deployment options:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

This performance enables various real-time applications and efficient processing even on consumer hardware.

Sources: [README.md:114-120]()

## Example Usage Patterns

### Base Model Inference

For generic text generation with a base model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load model and tokenizer
model_name = "PY007/TinyLlama-1.1B-intermediate-step-1431k-3T"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    torch_dtype=torch.float16, 
    device_map="auto"
)

# Generate text
input_text = "The key to solving climate change is"
input_ids = tokenizer(input_text, return_tensors="pt").input_ids.to(model.device)

outputs = model.generate(
    input_ids,
    max_new_tokens=100,
    do_sample=True,
    top_p=0.95,
    top_k=50,
    temperature=0.8,
)

generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(generated_text)
```

### Chat Model Inference

For conversational applications with a chat model:

```python
from transformers import AutoTokenizer
import transformers
import torch

# Load model and tokenizer
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v0.4"
tokenizer = AutoTokenizer.from_pretrained(model_name)
pipeline = transformers.pipeline(
    "text-generation",
    model=model_name,
    torch_dtype=torch.float16,
    device_map="auto",
)

# Format prompt
prompt = "How to get into a good university?"
formatted_prompt = f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"

# Generate response
sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

# Print result
for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

Sources: [sft/simple_inference2.py:1-31]()

## Multi-turn Conversation Example

For multi-turn conversations with a chat model:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v0.4"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.float16,
    device_map="auto"
)

# Function to generate responses
def chat(message, history=[]):
    # Format conversation history
    formatted_prompt = ""
    for h in history:
        formatted_prompt += f"<|im_start|>user\n{h['user']}<|im_end|>\n<|im_start|>assistant\n{h['assistant']}<|im_end|>\n"
    
    # Add current message
    formatted_prompt += f"<|im_start|>user\n{message}<|im_end|>\n<|im_start|>assistant\n"
    
    # Generate response
    input_ids = tokenizer(formatted_prompt, return_tensors="pt").input_ids.to(model.device)
    output = model.generate(
        input_ids,
        max_new_tokens=512,
        do_sample=True,
        top_p=0.9,
        temperature=0.7,
        repetition_penalty=1.1,
    )
    
    # Decode and extract response
    response = tokenizer.decode(output[0][input_ids.shape[1]:], skip_special_tokens=False)
    response = response.split("<|im_end|>")[0].strip()
    
    # Update history
    history.append({"user": message, "assistant": response})
    return response, history

# Example usage
response, history = chat("Tell me about the solar system")
print(f"Assistant: {response}\n")

response, history = chat("What's the largest planet?", history)
print(f"Assistant: {response}\n")
```

## Summary

TinyLlama offers a versatile, efficient language model that can be deployed across various platforms and application scenarios. Its small size (1.1B parameters) and optimization for inference speed make it particularly suitable for resource-constrained environments, real-time applications, and as a speculative decoding assistant for larger models.

Whether deployed via HuggingFace Transformers, vLLM, or llama.cpp, TinyLlama provides a balance of performance and efficiency that enables many practical applications that would be challenging with larger models.

For more specific usage scenarios, refer to:
- [Chat Interface](#5.1) for details on using the Gradio-based chat interface
- [Inference Examples](#5.2) for more detailed inference examples
- [Speculative Decoding](#5.3) for implementation details of speculative decoding
- [Deployment Options](#5.4) for more information on deployment configurations

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat_gradio/README.md](chat_gradio/README.md)
- [chat_gradio/app.py](chat_gradio/app.py)
- [chat_gradio/requirements.txt](chat_gradio/requirements.txt)

</details>



The TinyLlama Chat Interface provides an interactive web-based chatbot experience for the TinyLlama language models. This document explains how to set up, use, and understand the implementation of the Gradio-based chat interface for TinyLlama's chat models. For information about inference examples with other frameworks, see [Inference Examples](#5.2). For details about deployment options, see [Deployment Options](#5.4).

## Overview

The TinyLlama project offers a user-friendly chat interface built using Gradio, allowing users to interact with the TinyLlama chat models through a web browser. This interface is available as:

1. A Hugging Face Space demo at [TinyLlama/tinyllama-chat](https://huggingface.co/spaces/TinyLlama/tinyllama-chat)
2. A local implementation that can be run on your own machine
3. A Colab notebook for quick experimentation

The chat interface works with various TinyLlama chat models, including:
- TinyLlama-1.1B-Chat-V0.1 (trained on 503B tokens)
- TinyLlama-1.1B-Chat-V0.3 (trained on 1T tokens)
- TinyLlama-1.1B-Chat-V0.4 (trained on 1.5T tokens)

Sources: [README.md:49-52](), [chat_gradio/README.md:1-4]()

## Architecture

The chat interface follows a straightforward architecture that connects the user interface with the underlying TinyLlama model:

```mermaid
graph TD
    subgraph "User Interface Layer"
        User["User"] -->|"Enters query"| GradioUI["gr.ChatInterface"]
    end
    
    subgraph "Application Layer"
        GradioUI -->|"message, history"| PredictFn["predict() function"]
        PredictFn -->|"Formatted response"| GradioUI
    end
    
    subgraph "Model Layer"
        PredictFn -->|"Formats prompt"| Tokenizer["AutoTokenizer"]
        Tokenizer -->|"model_inputs"| Model["AutoModelForCausalLM"]
        StopCriteria["StopOnTokens class"] -->|"stopping_criteria"| Model
        Model -->|"Generated tokens"| Streamer["TextIteratorStreamer"]
        Streamer -->|"Streamed tokens"| PredictFn
    end
    
    Thread["Thread"] -->|"Runs in background"| Model
```

Sources: [chat_gradio/app.py:1-25](), [chat_gradio/app.py:58-62]()

## Implementation Details

### Components

The chat interface consists of the following key components:

1. **Gradio Interface**: Provides the web-based user interface
2. **TinyLlama Model**: The underlying language model that generates responses
3. **Tokenizer**: Converts text to token IDs that the model can process
4. **Text Streamer**: Streams generated text tokens for real-time response display
5. **Custom Stopping Criteria**: Controls when text generation should stop

Sources: [chat_gradio/app.py:1-25](), [chat_gradio/app.py:58-62]()

### Text Generation Flow

The process of generating text responses follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "gr.ChatInterface"
    participant Predict as "predict() function"
    participant Tokenizer as "tokenizer"
    participant GenThread as "Thread"
    participant Model as "model.generate"
    participant Streamer as "TextIteratorStreamer"
    
    User->>GradioUI: Submit message
    GradioUI->>Predict: Call predict(message, history)
    Predict->>Predict: Format chat history
    Predict->>Tokenizer: tokenizer([messages])
    Tokenizer->>Predict: Return model_inputs
    Predict->>Predict: Initialize streamer
    Predict->>GenThread: Create Thread(target=model.generate)
    GenThread->>Model: Start generation in background
    Predict->>Predict: Initialize partial_message
    
    loop For each token
        Model->>Streamer: Stream generated token
        Streamer->>Predict: Yield new_token
        Predict->>Predict: partial_message += new_token
        
        alt if '</s>' in partial_message
            Predict->>Predict: break
        end
        
        Predict->>GradioUI: yield partial_message
        GradioUI->>User: Display updated response
    end
```

Sources: [chat_gradio/app.py:27-54]()

## Installation and Setup

### Requirements

To run the TinyLlama Chat Interface locally, you need:

- Python 3.8 or higher
- PyTorch 2.0 or higher
- Transformers 4.35.0 or higher
- Gradio 4.13.0 or higher

A GPU is recommended for optimal performance but not strictly required.

Sources: [chat_gradio/requirements.txt:1-3](), [chat_gradio/README.md:6-10]()

### Installation Steps

1. Clone the TinyLlama repository:
   ```bash
   git clone https://github.com/jzhang38/TinyLlama.git
   cd TinyLlama
   ```

2. Install the required dependencies:
   ```bash
   pip install -r chat_gradio/requirements.txt
   ```

3. Run the chat interface:
   ```bash
   python chat_gradio/app.py
   ```

4. Open the URL displayed in your terminal (typically `http://127.0.0.1:7860`) in your web browser.

For server setup, you can use SSH local port forwarding:
```bash
ssh -L [local port]:localhost:[remote port] [username]@[server address]
```

Sources: [chat_gradio/README.md:12-21]()

## Technical Implementation Details

### Model Loading

The chat interface loads the TinyLlama model and tokenizer from Hugging Face's model hub:

```python
tokenizer = AutoTokenizer.from_pretrained("TinyLlama/TinyLlama-1.1B-Chat-v1.0")
model = AutoModelForCausalLM.from_pretrained("TinyLlama/TinyLlama-1.1B-Chat-v1.0")
```

The model is moved to a CUDA device if available:

```python
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = model.to(device)
```

Sources: [chat_gradio/app.py:8-13]()

### Custom Stopping Criteria

A custom stopping criteria class is defined to control when text generation should stop:

```python
class StopOnTokens(StoppingCriteria):
    def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor, **kwargs) -> bool:
        stop_ids = [2]  # EOS token ID
        for stop_id in stop_ids:
            if input_ids[0][-1] == stop_id:
                return True
        return False
```

This class checks if the last generated token is the end-of-sequence token (ID: 2) and stops generation if it is.

Sources: [chat_gradio/app.py:17-24]()

### Text Generation

The `predict` function handles the text generation process:

1. Format the conversation history into the expected format for the model
2. Tokenize the input
3. Set up a streamer to receive generated tokens
4. Configure generation parameters (temperature, top_p, etc.)
5. Start text generation in a separate thread
6. Stream the generated tokens back to the Gradio interface

The key generation parameters used are:
- `max_new_tokens=1024`: Limits the maximum length of the generated response
- `do_sample=True`: Enables sampling-based generation
- `top_p=0.95` and `top_k=50`: Controls the diversity of the generated text
- `temperature=0.7`: Adjusts the randomness of predictions

Sources: [chat_gradio/app.py:27-54]()

### Chat Interface Configuration

The Gradio chat interface is configured with a title, description, and example prompts:

```python
gr.ChatInterface(predict,
                 title="Tinyllama_chatBot",
                 description="Ask Tiny llama any questions",
                 examples=['How to cook a fish?', 'Who is the president of US now?']
                 ).launch()
```

This creates a user-friendly interface where users can type questions or click on example prompts to interact with the model.

Sources: [chat_gradio/app.py:58-62]()

## Performance Considerations

### Hardware Requirements

While the chat interface can run on CPU, a GPU is strongly recommended for responsive performance. The TinyLlama model is small enough (1.1B parameters) to run on consumer GPUs with limited VRAM.

### Inference Speed

The small size of TinyLlama allows for relatively fast inference:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

Sources: [README.md:116-120]()

### Response Streaming

The chat interface uses token streaming to display responses as they're generated, improving the user experience by showing partial responses immediately rather than waiting for the full generation to complete.

Sources: [chat_gradio/app.py:35-54]()

## Usage Examples

### Basic Interaction

Users can interact with the chatbot by:
1. Typing a question or prompt in the input field
2. Pressing Enter or clicking the Submit button
3. Viewing the streamed response as it's generated

### Example Prompts

The interface provides example prompts to demonstrate its capabilities:
- "How to cook a fish?"
- "Who is the president of US now?"

Users can click on these examples to automatically populate the input field.

Sources: [chat_gradio/app.py:61]()

## Integration with TinyLlama Ecosystem

The chat interface serves as a demonstration of TinyLlama's capabilities as a small but powerful language model. It showcases how the model can be used for interactive applications despite its relatively small size (1.1B parameters).

As described in the TinyLlama README, such small but strong language models are useful for various applications:
- Assisting speculative decoding of larger models
- Deployment on edge devices with restricted resources
- Enabling real-time dialogue generation in applications like video games

Sources: [README.md:58-63]()

---

# Page: Inference Examples

# Inference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/simple_inference.py](sft/simple_inference.py)
- [sft/simple_inference2.py](sft/simple_inference2.py)

</details>



This document provides practical examples of how to perform inference with TinyLlama models using different frameworks. It focuses on implementation details and code samples for running inference with the 1.1B parameter TinyLlama models. For information about speculative decoding specifically, see [Speculative Decoding](#5.3). For deployment options and configurations, see [Deployment Options](#5.4).

## Available Models for Inference

TinyLlama offers several model variants that can be used for inference:

### Base Models
| Model | Tokens | HF Checkpoint |
|-------|--------|---------------|
| TinyLlama-1.1B-intermediate-step-50k-105b | 105B | PY007/TinyLlama-1.1B-step-50K-105b |
| TinyLlama-1.1B-intermediate-step-240k-503b | 503B | PY007/TinyLlama-1.1B-intermediate-step-240k-503b |
| TinyLlama-1.1B-intermediate-step-480k-1T | 1T | PY007/TinyLlama-1.1B-intermediate-step-480k-1T |
| TinyLlama-1.1B-intermediate-step-715k-1.5T | 1.5T | PY007/TinyLlama-1.1B-intermediate-step-715k-1.5T |
| TinyLlama-1.1B-intermediate-step-955k-2T | 2T | TinyLlama/TinyLlama-1.1B-intermediate-step-955k-token-2T |
| TinyLlama-1.1B-intermediate-step-1195k-2.5T | 2.5T | TinyLlama/TinyLlama-1.1B-intermediate-step-1195k-token-2.5T |
| TinyLlama-1.1B-intermediate-step-1431k-3T | 3T | TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T |

### Chat Models
| Model | Base Model Tokens | HF Checkpoint |
|-------|------------------|---------------|
| TinyLlama-1.1B-Chat-v0.1 | 503B | PY007/TinyLlama-1.1B-Chat-v0.1 |
| TinyLlama-1.1B-Chat-v0.3 | 1T | PY007/TinyLlama-1.1B-Chat-v0.3 |
| TinyLlama-1.1B-Chat-v0.4 | 1.5T | TinyLlama/TinyLlama-1.1B-Chat-v0.4 |

Sources: [README.md:31-52]()

## Inference Process

Before diving into specific frameworks, let's understand the general inference process with TinyLlama:

```mermaid
flowchart LR
    subgraph "InputProcessing"
        A["User Prompt"] --> B["Tokenization"]
        B --> C["Prompt Formatting"]
    end
    
    subgraph "ModelInference"
        C --> D["TinyLlama Model"]
        D --> E["Token Generation"]
        E --> F["Generation Parameters"]
        F --> G["Next Token Prediction"]
        G -- "loop until completion" --> E
    end
    
    subgraph "OutputProcessing"
        G --> H["Detokenization"]
        H --> I["Final Response"]
    end
```

Sources: [sft/simple_inference.py:1-29](), [sft/simple_inference2.py:1-31]()

## Inference with Hugging Face Transformers

The simplest way to run inference with TinyLlama is using the Hugging Face Transformers library. Here are examples using different chat models and prompt formats:

### Example 1: Using TinyLlama-Chat-v0.1

```python
from transformers import AutoTokenizer
import transformers 
import torch

model = "PY007/TinyLlama-1.1B-Chat-v0.1"
tokenizer = AutoTokenizer.from_pretrained(model)
pipeline = transformers.pipeline(
    "text-generation",
    model=model,
    torch_dtype=torch.float16,
    device_map="auto",
)

prompt = "Give me detailed info about Joe Biden."
formatted_prompt = f"### Human: {prompt} ### Assistant:"

sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

This example demonstrates using the TinyLlama-Chat-v0.1 model with the `### Human: ... ### Assistant:` prompt format.

Sources: [sft/simple_inference.py:1-29]()

### Example 2: Alternative Chat Format

```python
from transformers import AutoTokenizer
import transformers 
import torch

model = "PY007/TinyLlama-1.1B-Chat-v0.2"
tokenizer = AutoTokenizer.from_pretrained(model)
pipeline = transformers.pipeline(
    "text-generation",
    model=model,
    torch_dtype=torch.float16,
    device_map="auto",
)

prompt = "How to get in a good university?"
formatted_prompt = (
    f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
)

sequences = pipeline(
    formatted_prompt,
    do_sample=True,
    top_k=50,
    top_p=0.9,
    num_return_sequences=1,
    repetition_penalty=1.1,
    max_new_tokens=1024,
)

for seq in sequences:
    print(f"Result: {seq['generated_text']}")
```

This example shows using an alternative chat format with `<|im_start|>` and `<|im_end|>` tokens.

Sources: [sft/simple_inference2.py:1-31]()

### Key Inference Parameters

The above examples demonstrate several important parameters for controlling text generation:

| Parameter | Description |
|-----------|-------------|
| `do_sample` | Whether to use sampling instead of greedy decoding |
| `top_k` | Only sample from the top k most likely tokens |
| `top_p` | Only sample from tokens with cumulative probability >= top_p |
| `repetition_penalty` | Penalty applied to previously generated tokens to reduce repetition |
| `max_new_tokens` | Maximum number of tokens to generate |
| `num_return_sequences` | Number of independent sequences to generate |

Sources: [sft/simple_inference.py:19-27](), [sft/simple_inference2.py:21-29]()

## Inference with vLLM

vLLM is a high-throughput inference engine that provides significant speedup compared to standard implementations, especially for batch inference. According to benchmarks, vLLM can achieve a throughput of over 7,000 tokens/second on an A40 GPU.

```mermaid
flowchart TD
    subgraph "vLLM_Pipeline"
        A["TinyLlama Model"] --> B["vLLM Engine"]
        B --> C["PagedAttention"]
        B --> D["KV Cache Management"]
        B --> E["Continuous Batching"]
        C & D & E --> F["High-throughput Inference"]
    end
    
    subgraph "Usage"
        G["Python API"] --> B
        H["OpenAI-compatible API"] --> B
    end
```

### Using vLLM with TinyLlama

```python
from vllm import LLM, SamplingParams

# Load the TinyLlama model
model = LLM(model="PY007/TinyLlama-1.1B-Chat-v0.3", dtype="float16")

# Define sampling parameters
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.9,
    max_tokens=1024,
)

# Format prompt according to the model's expected format
prompt = "### Human: Explain quantum computing in simple terms. ### Assistant:"

# Generate text
outputs = model.generate([prompt], sampling_params)

# Process the output
for output in outputs:
    print(output.text)
```

Sources: [README.md:116-120]()

## Inference with llama.cpp

llama.cpp is a C/C++ implementation optimized for CPU inference and quantization. It's particularly useful for deploying TinyLlama models on edge devices or in environments with limited GPU resources.

```mermaid
flowchart TD
    subgraph "llama.cpp_Pipeline"
        A["TinyLlama Model (.bin)"] --> B["llama.cpp Engine"]
        B --> C["Model Quantization"]
        B --> D["CPU Optimization"]
        B --> E["Memory Efficiency"]
        C & D & E --> F["Edge Device Inference"]
    end
    
    subgraph "Applications"
        G["Mobile Devices"] --> F
        H["IoT Devices"] --> F
        I["Resource-Limited Servers"] --> F
    end
```

According to benchmarks, llama.cpp can achieve a throughput of 71.8 tokens/second on a Mac M2 with 4-bit quantized inference.

### Basic llama.cpp Usage

```bash
# Convert the HF model to ggml format
python convert.py --outfile tinyllama-1.1b.bin /path/to/tinyllama-model

# Quantize the model (optional, for faster inference)
./quantize tinyllama-1.1b.bin tinyllama-1.1b-q4_0.bin q4_0

# Run inference
./main -m tinyllama-1.1b-q4_0.bin \
       -p "### Human: Tell me a short story. ### Assistant:" \
       --temp 0.7 --top_p 0.9 -n 1024
```

Sources: [README.md:116-120]()

## Inference Framework Comparison

The TinyLlama project has benchmarked several inference frameworks, showing impressive performance for a 1.1B parameter model:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------------|-----|-----------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

```mermaid
flowchart LR
    subgraph "TinyLlama_Inference_Options"
        A["TinyLlama Models"] --> B["Hugging Face Transformers"]
        A --> C["vLLM"]
        A --> D["llama.cpp"]
        
        B --> E["Standard Python Inference"]
        C --> F["High-throughput Server Inference"]
        D --> G["Edge Device Inference"]
    end
```

Sources: [README.md:114-120]()

## Potential Use Cases

TinyLlama's small size but strong capabilities make it suitable for several inference scenarios:

1. **Speculative Decoding Assistant**: TinyLlama can be used to assist larger models in speculative decoding, significantly improving inference speed. For details, see [Speculative Decoding](#5.3).

2. **Edge Device Deployment**: The quantized model (4-bit) takes only 637MB of memory, making it suitable for deployment on resource-constrained devices.

3. **Real-time Applications**: TinyLlama's inference speed enables real-time dialogue generation in applications like video games.

Sources: [README.md:58-64]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speculative_decoding/README.md](speculative_decoding/README.md)
- [speculative_decoding/instruct_hf_assisted_decoding.py](speculative_decoding/instruct_hf_assisted_decoding.py)

</details>



## Purpose and Scope

This page documents how to use the TinyLlama model for speculative decoding (also called assisted generation), a technique that can significantly accelerate inference with larger language models. TinyLlama's compact size (1.1B parameters) and fast inference speed make it an excellent candidate for serving as a draft model in speculative decoding setups.

For information on general inference with TinyLlama, see [Inference Examples](#5.2). For deployment options like llama.cpp and vLLM, see [Deployment Options](#5.4).

## What is Speculative Decoding?

Speculative decoding is an optimization technique that uses a smaller, faster model (the draft model) to predict multiple tokens at once, which are then verified by a larger, more capable model (the target model). This approach can significantly accelerate inference because:

1. The smaller model generates token candidates much faster
2. Multiple tokens can be validated in parallel by the larger model
3. When the small model's predictions are accepted, generation advances multiple tokens at once

```mermaid
flowchart LR
    subgraph "Speculative Decoding Process"
        A["Input Prompt"] --> B["Draft Model\n(TinyLlama-1.1B)"]
        B --> |"Generate k tokens"| C["Candidate Tokens"]
        C --> D["Target Model\n(e.g., Llama-7B)"]
        D --> |"Verify candidates"| E["Accept/Reject Tokens"]
        E --> F["Final Output"]
    end
```

Sources: [README.md:59-61](), [speculative_decoding/README.md:1-2]()

## Implementations in TinyLlama

TinyLlama supports two primary methods for speculative decoding:

1. HuggingFace's Assisted Generation API
2. Llama.cpp's speculative decoding implementation

### HuggingFace Assisted Generation

HuggingFace provides a built-in mechanism for assisted generation that can be easily used with TinyLlama as the assistant model.

```mermaid
sequenceDiagram
    participant User
    participant TinyLlama as "TinyLlama-1.1B-Chat"
    participant LargeModel as "Target Model (e.g., Guanaco-13B)"
    
    User->>LargeModel: Input prompt
    LargeModel->>TinyLlama: Request draft tokens
    TinyLlama->>TinyLlama: Generate multiple tokens
    TinyLlama->>LargeModel: Return draft tokens
    LargeModel->>LargeModel: Verify tokens (accept/reject)
    LargeModel->>User: Return final output
```

Sources: [speculative_decoding/README.md:3-16](), [speculative_decoding/instruct_hf_assisted_decoding.py:1-41]()

#### Implementation Example

The following code demonstrates how to use TinyLlama as an assistant model with HuggingFace's API:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load the models
tokenizer = AutoTokenizer.from_pretrained("huggyllama/llama-13b")
large_model = AutoModelForCausalLM.from_pretrained("huggyllama/llama-13b", load_in_8bit=True)
large_model.load_adapter("timdettmers/guanaco-13b")
assistant_model = AutoModelForCausalLM.from_pretrained("PY007/TinyLlama-1.1B-Chat-v0.1").half().to("cuda")

# Prepare input
prompt = "Give me detailed info about Jeo Biden."
formatted_prompt = f"### Human: {prompt}### Assistant:"
inputs = tokenizer(formatted_prompt, return_tensors="pt").to("cuda")

# Generate with assistance
outputs = large_model.generate(**inputs, assistant_model=assistant_model, max_new_tokens=512)
```

Sources: [speculative_decoding/instruct_hf_assisted_decoding.py:1-39]()

#### Performance Benchmarks

When using TinyLlama-1.1B-Chat-v0.1 as the assistant model, the following speedups were observed:

| Large Model | Native Decoding | Assisted Decoding | Speedup |
|-------------|----------------|-------------------|---------|
| guanaco-7b  | 69 seconds     | 38 seconds        | 1.82x   |
| guanaco-13b | 84 seconds     | 45 seconds        | 1.87x   |
| guanaco-33b | 109 seconds    | 62 seconds        | 1.76x   |

These benchmarks were conducted on a single A40 GPU, with TinyLlama loaded in fp16 and the large models loaded in 8-bit quantization. The prompt used was "Give me detailed info about Jeo Biden." with max_new_tokens set to 512.

Sources: [speculative_decoding/README.md:6-12]()

### Llama.cpp Speculative Decoding

Llama.cpp also provides support for speculative decoding, which can be used with TinyLlama models converted to the GGUF format.

```mermaid
flowchart TD
    A["Input Prompt"] --> B["Convert to GGUF format"]
    B --> C["Load both models in llama.cpp"]
    C --> D["Run speculative decoding"]
    
    subgraph "Draft Model Process"
        E["TinyLlama Draft Model"] --> F["Generate draft tokens"]
    end
    
    subgraph "Target Model Process"
        G["Target Model\n(e.g., CodeLlama-7B)"] --> H["Verify draft tokens"]
    end
    
    D --> E
    D --> G
    F --> H
    H --> I["Final token stream"]
```

Sources: [speculative_decoding/README.md:20-102]()

#### Usage Example

For speculative decoding with llama.cpp, you need both the target model and TinyLlama in GGUF format. The repository includes a code-specialized TinyLlama model ([PY007/TinyLlama-1.1B-python-v0.1](https://huggingface.co/PY007/TinyLlama-1.1B-python-v0.1)) that is particularly useful when using CodeLlama as the target model.

Example command:

```bash
./speculative \
-m models/CodeLlama-7b-hf/ggml-model-f16.gguf \
-md models/TinyLlama-1.1B-500B-python/ggml-model-q4_0.gguf \
-p "# Quick-sort implementation in Python and sample usage:" \
-e -ngl 1 -t 4 -n 256 -s 20 --temp 0 --draft 8
```

This example uses:
- CodeLlama-7b as the target model
- TinyLlama-1.1B-python as the draft model
- A prompt requesting Python code implementation
- Parameters for controlling the generation process

Sources: [speculative_decoding/README.md:24-30]()

#### Performance Analysis

The acceptance rate is a key metric in speculative decoding - it indicates how often the draft model's predictions are accepted by the target model. Higher acceptance rates lead to better speedups.

In tests with the code-specialized TinyLlama and CodeLlama-7B:
- For Python code generation: 61.5% acceptance rate
- For C code generation: 71.9% acceptance rate

These rates indicate that TinyLlama's predictions align well with CodeLlama's, especially for C code, despite being trained primarily on Python data.

Sources: [speculative_decoding/README.md:31-100]()

## Technical Details

### Draft Token Generation

When using TinyLlama as a speculative decoding assistant, it generates multiple tokens ahead of the target model. The number of draft tokens can be configured (e.g., with the `--draft` parameter in llama.cpp).

```mermaid
graph LR
    subgraph "Draft Token Generation"
        A["Input Context"] --> B["TinyLlama forward pass"]
        B --> C["Sample multiple tokens"]
        C --> D["Draft token sequence"]
    end
```

Sources: [speculative_decoding/README.md:37-41](), [speculative_decoding/README.md:77-89]()

### Verification Process

The target model verifies the draft tokens by computing probabilities for each position and accepting or rejecting tokens based on these probabilities.

```mermaid
graph TD
    A["Target model receives draft tokens"] --> B["Compute probabilities at each position"]
    B --> C["Compare with draft token probabilities"]
    C --> D{"Accept or reject?"}
    D -->|"Accept"| E["Keep token and continue"]
    D -->|"Reject"| F["Discard remaining tokens and\ngenerate new token from target model"]
```

Sources: [speculative_decoding/README.md:91-97]()

## Practical Considerations

### Model Selection

For optimal speculative decoding performance:

1. The draft model (TinyLlama) should be significantly faster than the target model
2. The draft model should have reasonable token prediction accuracy
3. Domain-specific TinyLlama variants may provide better acceptance rates for specialized tasks

The repository includes:
- `PY007/TinyLlama-1.1B-Chat-v0.1` - General assistant model
- `PY007/TinyLlama-1.1B-python-v0.1` - Code-specialized model for programming tasks

Sources: [README.md:59-61](), [speculative_decoding/README.md:10-12](), [speculative_decoding/README.md:21-22]()

### Potential Applications

TinyLlama's role in speculative decoding enables several practical applications:

1. Accelerating large language models in resource-constrained environments
2. Reducing latency for interactive applications like chatbots
3. Improving code generation speed with specialized draft models
4. Extending battery life for mobile or edge deployments by reducing computation

Sources: [README.md:58-62]()

## Conclusion

Speculative decoding with TinyLlama offers a substantial speedup for inference with larger language models while maintaining output quality. The repository provides multiple implementation options through both HuggingFace and llama.cpp, making it accessible for various deployment scenarios.

For optimization of other aspects of TinyLlama performance, see [Performance Optimization](#6).

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [speculative_decoding/README.md](speculative_decoding/README.md)
- [speculative_decoding/instruct_hf_assisted_decoding.py](speculative_decoding/instruct_hf_assisted_decoding.py)

</details>



## Purpose and Scope

This page documents the various deployment options for TinyLlama models, focusing on practical methods for running inference across different environments and frameworks. For information about using TinyLlama models in applications, see [Inference Examples](#5.2), and for information about speculative decoding, see [Speculative Decoding](#5.3).

## Overview of Deployment Frameworks

TinyLlama models, being compact with only 1.1B parameters, can be deployed in various environments, from high-performance servers to resource-constrained edge devices. The 4-bit quantized version requires only 637 MB of memory, making it particularly suitable for deployment in memory-limited settings.

```mermaid
flowchart TD
    subgraph "TinyLlama Models"
        Base["Base Models"]
        Chat["Chat Models"]
    end
    
    subgraph "Deployment Frameworks"
        HF["HuggingFace Transformers"]
        VLLM["vLLM"]
        LlamaCPP["llama.cpp"]
    end
    
    subgraph "Deployment Scenarios"
        Server["Server-side Deployment"]
        Edge["Edge Device Deployment"]
        Speculative["Speculative Decoding"]
    end
    
    Base --> HF & VLLM & LlamaCPP
    Chat --> HF & VLLM & LlamaCPP
    
    HF --> Server
    HF --> Speculative
    
    VLLM --> Server
    VLLM --> Speculative
    
    LlamaCPP --> Edge
    LlamaCPP --> Speculative
```

Sources: [README.md:114-120]()

## Performance Comparison

The following table summarizes the performance benchmarks for TinyLlama when deployed with different frameworks:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------|----------|-------------------------|
| llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 |
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

Sources: [README.md:114-120]()

## HuggingFace Transformers Deployment

HuggingFace Transformers provides a straightforward way to deploy TinyLlama models, with support for various optimizations and device targets.

### Basic Usage

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

model_id = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"  # or any other TinyLlama model
device = "cuda" if torch.cuda.is_available() else "cpu"

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id).to(device)

# Generate text
prompt = "Hello, I am a language model"
inputs = tokenizer(prompt, return_tensors="pt").to(device)
outputs = model.generate(**inputs, max_new_tokens=50)
print(tokenizer.batch_decode(outputs, skip_special_tokens=True))
```

### Memory Optimization

For memory-constrained environments, you can use quantization techniques:

```python
# Load model with 8-bit quantization
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

model_id = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, load_in_8bit=True, device_map="auto")
```

Sources: [speculative_decoding/instruct_hf_assisted_decoding.py:1-24]()

## vLLM Deployment

vLLM is a high-performance inference framework that can significantly accelerate TinyLlama deployment for server environments.

### Deployment Architecture with vLLM

```mermaid
flowchart LR
    subgraph "Client Application"
        Client["HTTP Client"]
    end
    
    subgraph "vLLM Server"
        API["REST API"]
        Engine["vLLM Engine"]
        TinyLlama["TinyLlama Model"]
        KVCache["KV Cache Manager"]
        BatchScheduler["Batch Scheduler"]
    end
    
    Client -->|"Request"| API
    API -->|"Process Request"| Engine
    Engine -->|"Load/Access"| TinyLlama
    Engine -->|"Manage"| KVCache
    Engine -->|"Schedule Batches"| BatchScheduler
    API -->|"Response"| Client
```

### Performance Characteristics

vLLM achieves a throughput of approximately 7094.5 tokens/sec on an A40 GPU with batch_size=100, making it ideal for production deployments requiring high throughput.

Sources: [README.md:114-120]()

## llama.cpp Deployment

llama.cpp is a C/C++ implementation optimized for CPU inference and edge devices, making it particularly suitable for deploying TinyLlama in resource-constrained environments.

### Edge Deployment Architecture

```mermaid
flowchart TD
    subgraph "Edge Device"
        App["Application"]
        LlamaCPP["llama.cpp Runtime"]
        Model["Quantized TinyLlama Model"]
        InputProc["Input Processing"]
        OutputProc["Output Processing"]
    end
    
    App -->|"Text Input"| InputProc
    InputProc -->|"Tokenized Input"| LlamaCPP
    LlamaCPP -->|"Load"| Model
    LlamaCPP -->|"Generate Tokens"| OutputProc
    OutputProc -->|"Text Output"| App
```

### Quantization for Edge Devices

With 4-bit quantization, TinyLlama requires only 637 MB of memory, making it suitable for edge deployment:

```bash
# Example command for running quantized TinyLlama with llama.cpp
./main -m tinyllama-1.1b-model-q4_0.gguf -p "Hello, I am a language model" -n 50
```

Sources: [README.md:58-64](), [speculative_decoding/README.md:20-31]()

## Speculative Decoding Deployment

TinyLlama can be used as a draft model for speculative decoding, accelerating inference with larger models.

### Speculative Decoding Architecture

```mermaid
sequenceDiagram
    participant User
    participant TinyLlama as "TinyLlama (Draft Model)"
    participant LargeModel as "Large Model (Target)"
    
    User->>TinyLlama: Input prompt
    TinyLlama->>TinyLlama: Generate draft tokens
    TinyLlama->>LargeModel: Prompt + draft tokens
    LargeModel->>LargeModel: Verify draft tokens
    Note over LargeModel: Accept or reject tokens
    LargeModel->>User: Final response
```

### HuggingFace Assisted Generation

TinyLlama can be used as an assistant model with HuggingFace's implementation:

```python
# Target model with TinyLlama as assistant
outputs = target_model.generate(
    **inputs, 
    assistant_model=assistant_model,
    max_new_tokens=512
)
```

Performance improvements with assisted generation:

| Large Model | Native Decoding | Assisted with TinyLlama |
|-------------|-----------------|-------------------------|
| guanaco-7b  | 69 seconds      | 38 seconds             |
| guanaco-13b | 84 seconds      | 45 seconds             |
| guanaco-33b | 109 seconds     | 62 seconds             |

Sources: [speculative_decoding/README.md:1-14](), [speculative_decoding/instruct_hf_assisted_decoding.py:27-40]()

### llama.cpp Speculative Decoding

TinyLlama can also be used with llama.cpp for speculative decoding:

```bash
./speculative \
-m models/CodeLlama-7b-hf/ggml-model-f16.gguf \
-md models/TinyLlama-1.1B-python/ggml-model-q4_0.gguf \
-p "# Quick-sort implementation in Python:" \
-e -ngl 1 -t 4 -n 256 -s 20 --temp 0 --draft 8
```

Results show an acceptance rate of around 60-70%, significantly accelerating generation.

Sources: [speculative_decoding/README.md:20-31](), [speculative_decoding/README.md:33-60]()

## Deployment Options Comparison

| Deployment Option | Optimized For | Memory Usage | Setup Complexity | Key Use Cases |
|-------------------|---------------|--------------|------------------|--------------|
| HuggingFace Transformers | Flexibility | Medium | Low | Research, prototyping, general use |
| vLLM | Throughput | Medium-High | Medium | Production servers, high-throughput applications |
| llama.cpp | Memory efficiency | Low | Medium | Edge devices, CPU-only environments |
| Speculative Decoding | Accelerating larger models | Varies | High | Production systems using larger models |

Sources: [README.md:58-64](), [README.md:114-120](), [speculative_decoding/README.md:1-14]()

## Edge Device Deployment

TinyLlama's compact size makes it particularly suitable for edge deployment. With 4-bit quantization, the model requires only 637 MB of memory, enabling deployment on:

- Mobile phones and tablets
- Edge computing devices
- IoT gateways
- Embedded systems with sufficient RAM

Potential edge applications include:
- Offline language processing
- Real-time dialogue systems in games
- Privacy-preserving NLP applications
- Local assistants without cloud dependencies

Sources: [README.md:58-64]()

## Integration with Existing Systems

When integrating TinyLlama with existing applications, consider these deployment patterns:

```mermaid
flowchart TD
    subgraph "Server-side Integration"
        API["REST API"]
        Queue["Task Queue"]
        TinyLlamaService["TinyLlama Service"]
        Cache["Response Cache"]
    end
    
    subgraph "Client-side Integration"
        MobileApp["Mobile Application"]
        WebApp["Web Application"]
        EdgeDevice["Edge Device"]
    end
    
    MobileApp & WebApp -->|"API Requests"| API
    EdgeDevice -->|"Local Inference"| TinyLlamaLocal["Local TinyLlama"]
    
    API -->|"Enqueue Tasks"| Queue
    Queue -->|"Process Tasks"| TinyLlamaService
    TinyLlamaService -->|"Store Results"| Cache
    API -->|"Return Cached Results"| MobileApp & WebApp
```

Sources: [README.md:58-64]()

## Conclusion

TinyLlama offers versatile deployment options to suit various use cases and environments. Its compact size and efficient architecture make it particularly valuable for resource-constrained environments and as an assistant model for speculative decoding of larger models. By selecting the appropriate deployment framework based on your specific requirements, you can effectively leverage TinyLlama in your applications.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lit_gpt/rmsnorm.py](lit_gpt/rmsnorm.py)
- [lit_gpt/speed_monitor.py](lit_gpt/speed_monitor.py)

</details>



This page documents the performance optimization techniques employed in the TinyLlama project to achieve efficient training and inference. The focus is on the various optimizations that enable the model to train quickly on large amounts of data and run efficiently on different hardware configurations.

For information about the model architecture itself, see [Model Architecture](#2), and for details on the training pipeline, see [Training Pipeline](#3).

## Optimization Overview

TinyLlama incorporates several state-of-the-art optimization techniques to maximize training and inference efficiency. These optimizations allow the model to achieve high throughput and efficient resource utilization despite its relatively modest size of 1.1B parameters.

```mermaid
flowchart TD
    subgraph "TinyLlama Optimization Techniques"
        FA["Flash Attention 2"]
        FO["Fused Operations"]
        DT["Distributed Training"]
        NM["Numerical Optimizations"]
        
        subgraph "Fused Operations"
            FLN["Fused LayerNorm"]
            FRMS["Fused RMSNorm"]
            FSG["Fused SwiGLU"]
            FCEE["Fused Cross Entropy Loss"]
            FRPE["Fused Rotary PE"]
        end
        
        subgraph "Distributed Training"
            FSDP["Fully Sharded Data Parallelism"]
            MNG["Multi-Node/GPU Training"]
        end
        
        FO --> FLN
        FO --> FRMS
        FO --> FSG
        FO --> FCEE
        FO --> FRPE
    end
    
    subgraph "Performance Results"
        TPT["24k tokens/sec per A100-40G"]
        MFU["56% Model FLOPs Utilization"]
        FTR["Faster Training - 3T tokens in 90 days"]
        SML["Small Memory Footprint - 16k tokens per GPU"]
    end
    
    FA --> TPT
    FO --> TPT
    DT --> TPT
    TPT --> MFU
    TPT --> FTR
    NM --> SML
```

Sources: [README.md:89-100]()

## Flash Attention 2

Flash Attention 2 is a key optimization that significantly improves the efficiency of attention computation, which is one of the most expensive operations in transformer models.

### Benefits of Flash Attention 2

- **Memory Efficiency**: Reduced memory usage by avoiding materialization of the full attention matrix
- **Computational Efficiency**: Better tiling strategies for GPU execution
- **I/O Optimization**: Reduced memory bandwidth usage

Flash Attention 2 allows TinyLlama to process longer sequences more efficiently by optimizing both the forward and backward passes of the attention mechanism.

Sources: [README.md:92-94](), [README.md:143-156]()

## Fused Operations

TinyLlama employs several fused operations to reduce memory bandwidth requirements and improve computational efficiency. Fused operations combine multiple operations into a single kernel, reducing memory reads and writes.

### Fused Layer Normalization and RMSNorm

TinyLlama uses fused layer normalization operations, which combine multiple steps of the normalization process into a single GPU kernel:

```mermaid
flowchart LR
    subgraph "Standard Implementation"
        S1["Compute Mean"]
        S2["Compute Variance"]
        S3["Normalize"]
        S4["Scale and Shift"]
        
        S1 --> S2 --> S3 --> S4
    end
    
    subgraph "Fused Implementation"
        F1["Single Kernel: Compute Stats + Normalize + Scale"]
    end
    
    S4 -. "Optimized to" .-> F1
```

The implementation is found in [lit_gpt/rmsnorm.py](), which provides:

- `FusedRMSNorm`: A fused implementation of RMSNorm (used in the TinyLlama architecture)
- `DropoutAddLayerNormFn`: A custom autograd function that fuses dropout, residual addition, and layer normalization

Sources: [lit_gpt/rmsnorm.py:807-842](), [README.md:94]()

### Fused SwiGLU

SwiGLU is an activation function used in the feed-forward networks of transformer models. TinyLlama uses a fused implementation from the xformers library, which combines multiple operations into a single kernel:

```mermaid
flowchart LR
    subgraph "Standard SwiGLU"
        M1["Linear Projection 1"]
        M2["Linear Projection 2"]
        S1["SiLU Activation"]
        MUL["Multiplication"]
        
        M1 --> S1
        S1 --> MUL
        M2 --> MUL
    end
    
    subgraph "Fused SwiGLU"
        FM["Single Kernel: Project + Activate + Multiply"]
    end
    
    MUL -. "Optimized to" .-> FM
```

This optimization reduces memory bandwidth requirements and improves computational efficiency.

Sources: [README.md:96](), [README.md:100]()

### Fused Rotary Positional Embedding

Rotary Positional Embedding (RoPE) is used in TinyLlama to encode positional information. The fused implementation combines the rotation operations with the attention computation, reducing memory bandwidth requirements.

Sources: [README.md:97](), [README.md:99]()

### Fused Cross Entropy Loss

The cross entropy loss computation is also optimized with a fused implementation, which improves the efficiency of the backward pass during training.

Sources: [README.md:96](), [README.md:99]()

## Distributed Training

TinyLlama uses Fully Sharded Data Parallelism (FSDP) for efficient distributed training across multiple GPUs and nodes.

### Fully Sharded Data Parallelism (FSDP)

FSDP is a distributed training technique that shards model parameters, gradients, and optimizer states across data parallel workers. This approach has several advantages:

```mermaid
flowchart TD
    subgraph "Traditional Data Parallelism"
        TD1["Full Model Copy 1"]
        TD2["Full Model Copy 2"]
        TD3["Full Model Copy N"]
        
        TD1 <--> TD2
        TD2 <--> TD3
        TD1 <--> TD3
    end
    
    subgraph "Fully Sharded Data Parallelism"
        FS1["Model Shard 1"]
        FS2["Model Shard 2"]
        FS3["Model Shard N"]
        
        FS1 <-.-> FS2
        FS2 <-.-> FS3
        FS1 <-.-> FS3
    end
    
    TD3 -. "Optimized to" .-> FS3
```

- **Memory Efficiency**: Each GPU only stores a portion of the model parameters, gradients, and optimizer states
- **Communication Efficiency**: Reduced communication overhead during gradient synchronization
- **Scalability**: Better scaling to larger model sizes or more GPUs

This optimization allows TinyLlama to be trained on multiple GPUs with a larger effective batch size, improving training efficiency.

Sources: [README.md:92](), [README.md:102]()

## Performance Monitoring

TinyLlama includes tools to monitor training performance, which helps optimize hyperparameters and identify bottlenecks.

### Speed Monitor

The project includes a speed monitoring system that tracks various performance metrics during training:

```mermaid
flowchart TD
    subgraph "Speed Monitor Metrics"
        BPS["Batches per Second"]
        SPS["Samples per Second"]
        TPS["Tokens per Second"]
        FPS["FLOPs per Second"]
        MFU["Model FLOPs Utilization"]
        TT["Training Time"]
        VT["Validation Time"]
    end
    
    subgraph "Monitoring Components"
        SM["Speed Monitor Base"]
        SMF["Speed Monitor Fabric"]
        SMC["Speed Monitor Callback"]
        FE["FLOPs Estimator"]
    end
    
    SM --> BPS
    SM --> SPS
    SM --> TPS
    SM --> FPS
    SM --> MFU
    SM --> TT
    SM --> VT
    
    FE --> FPS
    FE --> MFU
```

The speed monitor calculates:

- **Throughput metrics**: Batches, samples, and tokens processed per second
- **Efficiency metrics**: FLOPs per second and Model FLOPs Utilization (MFU)
- **Time tracking**: Training, validation, and total time

The implementation includes both direct and estimated FLOPs calculation methods for performance analysis.

Sources: [lit_gpt/speed_monitor.py:119-409]()

## Achieved Performance

TinyLlama achieves impressive performance metrics due to the optimizations described above.

### Training Throughput

- **24k tokens per second** per A100-40G GPU
- **56% model FLOPs utilization** without activation checkpointing
- Can train a chinchilla-optimal 1.1B parameter model on 22B tokens in **32 hours with 8 A100 GPUs**
- Pretrained on 3 trillion tokens in 90 days using 16 A100-40G GPUs

### Memory Efficiency

The optimizations significantly reduce memory footprint, allowing:
- Training with a per-GPU batch size of 16k tokens on A100-40G GPUs
- Pretraining on consumer GPUs (3090/4090) with smaller batch sizes

### Comparison with Similar Models

| Model | A100 GPU hours taken on 300B tokens | 
|-----------------------------------|------------------------------------|
| TinyLlama-1.1B | 3456 |    
| Pythia-1.0B | 4830 |
| MPT-1.3B | 7920 |  

TinyLlama achieves approximately 28% faster training than Pythia-1.0B and 56% faster training than MPT-1.3B when measured on the same amount of training data.

Sources: [README.md:102-111]()

### Inference Performance

TinyLlama also demonstrates efficient inference performance:

| Framework | Device | Settings | Throughput (tokens/sec) |
|-----------|--------------|-----|-----------|
| Llama.cpp | Mac M2 16GB RAM | batch_size=1; 4-bit inference | 71.8 | 
| vLLM | A40 GPU | batch_size=100, n=10 | 7094.5 |

This shows that TinyLlama can run efficiently on edge devices and can be accelerated with optimized inference frameworks like vLLM.

Sources: [README.md:114-120]()

## Hardware Considerations

### GPU Memory Requirements

The optimizations allow TinyLlama to fit within modest GPU memory constraints:
- Can train with 40GB GPU memory (A100-40G)
- 4-bit quantized model weights require only 637MB of memory

### Multi-GPU Training

The FSDP implementation supports:
- Multi-GPU training on a single node
- Multi-node distributed training for larger scale deployments

### Consumer GPU Support

TinyLlama can be pretrained on consumer GPUs like RTX 3090/4090 with smaller per-GPU batch sizes, making it accessible to a wider range of researchers and enthusiasts.

Sources: [README.md:102](), [README.md:135]()

## Conclusion

The performance optimizations implemented in TinyLlama enable efficient training and inference of a 1.1B parameter language model on massive amounts of data. Through a combination of algorithmic improvements (Flash Attention 2), memory optimizations (fused operations), and distributed training techniques (FSDP), TinyLlama achieves impressive throughput and resource utilization.

These optimizations not only allowed the model to be pretrained on 3 trillion tokens in a feasible timeframe (90 days) but also enable deployment on a wide range of hardware, from high-end GPU clusters to edge devices and consumer hardware.