<!-- source: DeepWiki mcp.deepwiki.com · repo jzhang38/TinyLlama · page 3 Training Pipeline · fetched 2026-11-26 -->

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

