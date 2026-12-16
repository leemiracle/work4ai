<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 5 Training & Fine-tuning · fetched 2026-11-22 -->

# Training & Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/README.md](FastChat/README.md)
- [FastChat/docs/commands/data_cleaning.md](FastChat/docs/commands/data_cleaning.md)
- [FastChat/docs/training.md](FastChat/docs/training.md)

</details>



This document covers the complete training and fine-tuning pipeline for creating models like Vicuna and FastChat-T5 using FastChat's training infrastructure. It includes data preparation, training methods (FSDP, LoRA, QLoRA), and configuration details.

For information about data preparation details, see [Data Preparation](#5.1). For FSDP training specifics, see [FSDP Training](#5.2). For parameter-efficient methods, see [LoRA and QLoRA Training](#5.3).

**Sources:** [FastChat/README.md:244-305](), [FastChat/docs/training.md:1-92]()

## Overview

FastChat's training system supports multiple fine-tuning approaches for different model families and hardware configurations. The training pipeline consists of three main phases:

1. **Data Preparation**: Converting raw conversation data (ShareGPT format) into clean, model-ready training samples
2. **Model Training**: Fine-tuning base models using FSDP, LoRA, or QLoRA
3. **Model Deployment**: Exporting trained models for serving via FastChat workers

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        ShareGPT["ShareGPT Dataset<br/>~125K conversations<br/>HTML format"]
        CustomData["Custom Data<br/>data/dummy_conversation.json"]
    end
    
    subgraph "Data Preparation Pipeline"
        CleanScript["fastchat.data.clean_sharegpt<br/>HTML → Markdown"]
        OptionalClean["fastchat.data.optional_clean<br/>Language filtering"]
        SplitScript["fastchat.data.split_long_conversation<br/>Segment long dialogs"]
        ProcessedData["Processed JSON<br/>Clean conversation data"]
        
        ShareGPT --> CleanScript
        CustomData --> CleanScript
        CleanScript --> OptionalClean
        OptionalClean --> SplitScript
        SplitScript --> ProcessedData
    end
    
    subgraph "Training Scripts"
        TrainMem["fastchat/train/train_mem.py<br/>FSDP + FlashAttention"]
        TrainXformers["fastchat/train/train_xformers.py<br/>FSDP + xFormers"]
        TrainFlant5["fastchat/train/train_flant5.py<br/>FSDP for T5"]
        TrainLoRA["fastchat/train/train_lora.py<br/>LoRA/QLoRA for LLaMA"]
        TrainLoRAT5["fastchat/train/train_lora_t5.py<br/>LoRA/QLoRA for T5"]
    end
    
    subgraph "Base Models"
        LLaMA["LLaMA Weights<br/>7B/13B/33B"]
        FlanT5["FLAN-T5<br/>XL/XXL"]
        Llama2["Llama 2<br/>7B/13B/70B"]
    end
    
    subgraph "Training Outputs"
        FullWeights["Full Model Weights<br/>output_vicuna/"]
        PEFTAdapters["LoRA Adapters<br/>checkpoints/"]
    end
    
    ProcessedData --> TrainMem
    ProcessedData --> TrainXformers
    ProcessedData --> TrainFlant5
    ProcessedData --> TrainLoRA
    ProcessedData --> TrainLoRAT5
    
    LLaMA --> TrainMem
    LLaMA --> TrainXformers
    LLaMA --> TrainLoRA
    FlanT5 --> TrainFlant5
    FlanT5 --> TrainLoRAT5
    Llama2 --> TrainLoRA
    
    TrainMem --> FullWeights
    TrainXformers --> FullWeights
    TrainFlant5 --> FullWeights
    TrainLoRA --> PEFTAdapters
    TrainLoRAT5 --> PEFTAdapters
```

**Sources:** [FastChat/README.md:244-305](), [FastChat/docs/training.md:1-92](), [FastChat/docs/commands/data_cleaning.md:1-20]()

### Training Methods Comparison

| Method | Memory Usage | Training Speed | Hardware Requirement | Use Case |
|--------|-------------|----------------|---------------------|----------|
| **FSDP** | Full parameter | Slower | 4x A100 (40GB) | Full fine-tuning, best quality |
| **LoRA** | 4-8x lower | Faster | 1x A100 (40GB) | Parameter-efficient, good quality |
| **QLoRA** | 10-16x lower | Faster | 1x RTX 3090 (24GB) | Consumer hardware, acceptable quality |

**Sources:** [FastChat/README.md:252-258](), [FastChat/docs/training.md:32-60]()

## Installation

Before training, install the training dependencies:

```bash
pip3 install -e ".[train]"
```

For QLoRA support, ensure you have compatible versions:
- `bitsandbytes>=0.39.0`
- `transformers>=4.30.0`

**Sources:** [FastChat/README.md:261-263](), [FastChat/docs/training.md:33]()

## Data Format

Training data must follow the conversation format with proper structure for multi-turn dialogues:

```json
[
  {
    "id": "identity_0",
    "conversations": [
      {
        "from": "human",
        "value": "User message here"
      },
      {
        "from": "gpt",
        "value": "Assistant response here"
      }
    ]
  }
]
```

Example data is provided in [data/dummy_conversation.json]() for testing training scripts.

**Sources:** [FastChat/README.md:249-250]()

## Core Training Scripts

### Training Script Architecture

```mermaid
graph LR
    subgraph "Full Fine-tuning Scripts"
        TrainMem["train_mem.py<br/>FlashAttention<br/>A100/H100"]
        TrainXform["train_xformers.py<br/>Memory-efficient<br/>V100"]
        TrainT5["train_flant5.py<br/>T5 models<br/>FSDP"]
    end
    
    subgraph "PEFT Scripts"
        TrainLora["train_lora.py<br/>LLaMA/Llama2<br/>LoRA/QLoRA"]
        TrainLoraT5["train_lora_t5.py<br/>T5 models<br/>LoRA/QLoRA"]
    end
    
    subgraph "Infrastructure"
        FSDP["PyTorch FSDP<br/>ZeRO-3 equivalent"]
        DeepSpeed["DeepSpeed<br/>ZeRO-2/ZeRO-3"]
        BitsBytes["bitsandbytes<br/>Quantization"]
    end
    
    TrainMem --> FSDP
    TrainXform --> FSDP
    TrainT5 --> FSDP
    TrainLora --> DeepSpeed
    TrainLora --> BitsBytes
    TrainLoraT5 --> DeepSpeed
    TrainLoraT5 --> BitsBytes
```

**Sources:** [FastChat/README.md:268-301](), [FastChat/docs/training.md:1-92]()

### Script Selection Guide

| GPU Type | Memory | Recommended Script | Notes |
|----------|--------|-------------------|-------|
| A100/H100 | 40GB+ | `train_mem.py` | Best performance with FlashAttention |
| V100 | 32GB | `train_xformers.py` | xFormers for memory efficiency |
| RTX 3090 | 24GB | `train_lora.py` with QLoRA | Requires quantization |
| RTX 4090 | 24GB | `train_lora.py` with QLoRA | Requires quantization |

**Sources:** [FastChat/README.md:295]()

## Vicuna Training Hyperparameters

The Vicuna models were trained with the following configuration:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| **Global Batch Size** | 128 | Total samples per update across all devices |
| **Learning Rate** | 2e-5 | Initial learning rate |
| **Epochs** | 3 | Number of training passes |
| **Max Length** | 2048 | Maximum sequence length in tokens |
| **Weight Decay** | 0 | L2 regularization coefficient |
| **LR Scheduler** | cosine | Learning rate decay schedule |
| **Warmup Ratio** | 0.03 | Percentage of steps for warmup |
| **Per-device Batch Size** | 2 | Batch size per GPU |
| **Gradient Accumulation** | 16 | Steps to accumulate gradients |

**Sources:** [FastChat/README.md:255-257](), [FastChat/README.md:268-291]()

### Effective Batch Size Calculation

```
Effective Batch Size = per_device_batch_size × num_gpus × gradient_accumulation_steps
                     = 2 × 4 × 16 = 128
```

This configuration was used for training Vicuna-13B on 4x A100 (40GB) GPUs.

**Sources:** [FastChat/README.md:268-291]()

## FSDP Training Commands

### Training Vicuna-7B (Full Parameter)

The primary training script using FlashAttention:

```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_mem.py \
    --model_name_or_path ~/model_weights/llama-7b  \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 16 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 10 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --model_max_length 2048 \
    --gradient_checkpointing True \
    --lazy_preprocess True
```

**Key Parameters:**
- `--fsdp "full_shard auto_wrap"`: Enables FSDP with full parameter sharding
- `--fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer'`: Specifies which layers to wrap
- `--gradient_checkpointing True`: Trades compute for memory
- `--lazy_preprocess True`: Defers data preprocessing to reduce memory overhead
- `--tf32 True`: Uses TensorFloat-32 for faster training on Ampere GPUs

**Sources:** [FastChat/README.md:268-291]()

### Training with xFormers (V100 GPUs)

For GPUs without FlashAttention support:

```bash
torchrun --nproc_per_node=4 --master_port=20001 fastchat/train/train_xformers.py \
    --model_name_or_path ~/model_weights/llama-7b  \
    --data_path data/dummy_conversation.json \
    --bf16 True \
    --output_dir output_vicuna \
    --num_train_epochs 3 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 16 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 10 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --model_max_length 2048 \
    --gradient_checkpointing True \
    --lazy_preprocess True
```

The script uses memory-efficient attention from xFormers instead of FlashAttention.

**Sources:** [FastChat/README.md:295]()

### Training FastChat-T5

For T5-based models using FSDP:

```bash
torchrun --nproc_per_node=4 --master_port=9778 fastchat/train/train_flant5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap T5Block \
    --tf32 True \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True
```

**Key Differences for T5:**
- `--fsdp_transformer_layer_cls_to_wrap T5Block`: T5-specific layer wrapping
- `--preprocessed_path`: Optional path for preprocessed data cache

**Post-processing Required:** After training T5 models, apply the post-processing function at [fastchat/utils.py:166-185]() to update the saved weights.

**Sources:** [FastChat/docs/training.md:1-30]()

## LoRA and QLoRA Training

### LoRA/QLoRA Training Flow

```mermaid
graph TB
    subgraph "Quantization Options"
        FP16["Full Precision<br/>FP16/BF16<br/>LoRA only"]
        INT4["4-bit Quantization<br/>NF4/INT4<br/>QLoRA"]
        INT8["8-bit Quantization<br/>INT8<br/>QLoRA"]
    end
    
    subgraph "Training Configuration"
        LoRAParams["LoRA Parameters<br/>--lora_r 8<br/>--lora_alpha 16<br/>--lora_dropout 0.05"]
        QLoRAFlag["QLoRA Flag<br/>--q_lora True"]
        DSConfig["DeepSpeed Config<br/>playground/deepspeed_config_s2.json<br/>ZeRO-2"]
    end
    
    subgraph "Training Scripts"
        TrainLoRA["train_lora.py<br/>LLaMA models"]
        TrainLoRAT5["train_lora_t5.py<br/>T5 models"]
    end
    
    subgraph "Outputs"
        Adapters["LoRA Adapters<br/>adapter_config.json<br/>adapter_model.bin"]
        BaseModel["Base Model<br/>Unchanged<br/>Shared across adapters"]
    end
    
    FP16 --> LoRAParams
    INT4 --> LoRAParams
    INT4 --> QLoRAFlag
    INT8 --> QLoRAFlag
    
    LoRAParams --> TrainLoRA
    LoRAParams --> TrainLoRAT5
    QLoRAFlag --> TrainLoRA
    QLoRAFlag --> TrainLoRAT5
    DSConfig --> TrainLoRA
    DSConfig --> TrainLoRAT5
    
    TrainLoRA --> Adapters
    TrainLoRAT5 --> Adapters
    Adapters --> BaseModel
```

**Sources:** [FastChat/docs/training.md:32-92]()

### QLoRA Training for LLaMA Models

QLoRA enables training on consumer GPUs by quantizing the base model to 4-bit:

```bash
deepspeed fastchat/train/train_lora.py \
    --model_name_or_path ~/model_weights/llama-7b \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 1 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 1200 \
    --save_total_limit 100 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --tf32 True \
    --model_max_length 2048 \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**LoRA Hyperparameters:**
- `--lora_r 8`: LoRA rank (dimensionality of low-rank matrices)
- `--lora_alpha 16`: LoRA scaling factor (typically 2x the rank)
- `--lora_dropout 0.05`: Dropout probability for LoRA layers
- `--q_lora True`: Enables 4-bit quantization with QLoRA

**DeepSpeed Integration:**
- Uses ZeRO-2 optimization ([playground/deepspeed_config_s2.json]())
- ZeRO-3 is not currently compatible with QLoRA
- ZeRO-3 does work with regular LoRA ([playground/deepspeed_config_s3.json]())

**Sources:** [FastChat/docs/training.md:32-60]()

### QLoRA Training for T5 Models

```bash
deepspeed fastchat/train/train_lora_t5.py \
    --model_name_or_path google/flan-t5-xl \
    --data_path ./data/dummy_conversation.json \
    --bf16 True \
    --output_dir ./checkpoints_flant5_3b \
    --num_train_epochs 3 \
    --per_device_train_batch_size 1 \
    --per_device_eval_batch_size 1 \
    --gradient_accumulation_steps 4 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 300 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --model_max_length 2048 \
    --preprocessed_path ./preprocessed_data/processed.json \
    --gradient_checkpointing True \
    --q_lora True \
    --deepspeed playground/deepspeed_config_s2.json
```

**Sources:** [FastChat/docs/training.md:62-89]()

## Memory Optimization Techniques

### Memory Usage Comparison

| Configuration | Vicuna-7B | Vicuna-13B | Notes |
|---------------|-----------|------------|-------|
| **Full FSDP** | ~14GB | ~28GB | 4x A100 recommended |
| **FSDP + Gradient Checkpointing** | ~10GB | ~20GB | Slower training |
| **LoRA (FP16)** | ~8GB | ~16GB | Adapter training only |
| **QLoRA (4-bit)** | ~4GB | ~8GB | Consumer GPU friendly |

**Sources:** [FastChat/README.md:107-108]()

### Optimization Strategy Decision Tree

```mermaid
graph TD
    Start["Training Requirements"] --> Memory{"Available<br/>GPU Memory?"}
    
    Memory -->|"40GB+"| FullFSDP["FSDP Full Fine-tuning<br/>train_mem.py<br/>Best Quality"]
    Memory -->|"24-40GB"| LoRA["LoRA Training<br/>train_lora.py<br/>Good Quality"]
    Memory -->|"<24GB"| QLoRA["QLoRA Training<br/>train_lora.py --q_lora<br/>Acceptable Quality"]
    
    FullFSDP --> FlashAttn{"FlashAttention<br/>Support?"}
    FlashAttn -->|Yes| UseMem["Use train_mem.py"]
    FlashAttn -->|No| UseXform["Use train_xformers.py"]
    
    LoRA --> MultiGPU{"Multiple<br/>GPUs?"}
    QLoRA --> MultiGPU
    
    MultiGPU -->|Yes| DeepSpeed["Use DeepSpeed<br/>ZeRO-2/ZeRO-3"]
    MultiGPU -->|No| SingleGPU["Single GPU Training"]
    
    UseMem --> GradCheck["--gradient_checkpointing<br/>if needed"]
    UseXform --> GradCheck
    DeepSpeed --> Output["Training Output"]
    SingleGPU --> Output
    GradCheck --> Output
```

**Sources:** [FastChat/README.md:295-297](), [FastChat/docs/training.md:33]()

### Gradient Checkpointing

Enabled via `--gradient_checkpointing True`, this technique:
- Reduces memory by ~30-40% for activations
- Increases training time by ~20-30%
- Allows larger batch sizes or longer sequences
- Recommended when facing OOM errors

**Sources:** [FastChat/README.md:290]()

### FSDP Configuration

FSDP (Fully Sharded Data Parallel) provides memory efficiency through parameter sharding:

```
--fsdp "full_shard auto_wrap"
--fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer'
```

**Sharding Strategy:**
- `full_shard`: Parameters, gradients, and optimizer states are sharded
- `auto_wrap`: Automatically wraps specified transformer layers
- Equivalent to DeepSpeed ZeRO-3

**Sources:** [FastChat/README.md:286-287]()

## Troubleshooting

### Common Out-of-Memory Issues

#### FSDP Warning During Saving

**Error:** "FSDP Warning: When using FSDP, it is efficient and recommended..."

**Solution:** See solutions at [transformers issue #24724](https://github.com/huggingface/transformers/issues/24724#issuecomment-1645189539)

**Sources:** [FastChat/README.md:296]()

#### OOM During Model Saving

**Error:** Out-of-memory when saving model checkpoints

**Solution:** See solutions at [PyTorch issue #98823](https://github.com/pytorch/pytorch/issues/98823)

**Sources:** [FastChat/README.md:297]()

### Hardware-Specific Issues

| Issue | Solution |
|-------|----------|
| V100 no FlashAttention | Use `train_xformers.py` with xFormers |
| Consumer GPU OOM | Use QLoRA with `--q_lora True` |
| Multi-GPU memory imbalance | Set `--max-gpu-memory` per GPU |
| CPU memory issues | Reduce `--per_device_train_batch_size` |

**Sources:** [FastChat/README.md:295]()

## Cloud Training with SkyPilot

FastChat supports training on any cloud provider using SkyPilot:

- **Supported Clouds:** AWS, GCP, Azure, Lambda Labs
- **Features:** Automatic spot instance management, cost optimization
- **Documentation:** See [SkyPilot Vicuna training guide](https://github.com/skypilot-org/skypilot/tree/master/llm/vicuna)

SkyPilot handles:
- Cluster provisioning
- Spot instance interruption recovery
- Multi-cloud cost comparison
- Automatic data transfer

**Sources:** [FastChat/README.md:302-304]()

## Training Output Structure

### FSDP Training Output

```
output_vicuna/
├── pytorch_model.bin           # Full model weights
├── config.json                 # Model configuration
├── tokenizer_config.json       # Tokenizer settings
├── special_tokens_map.json     # Special token mappings
├── tokenizer.model             # Tokenizer model file
└── training_args.bin           # Training hyperparameters
```

### LoRA Training Output

```
checkpoints/
├── adapter_config.json         # LoRA configuration
├── adapter_model.bin           # LoRA adapter weights
└── README.md                   # Model card
```

**Note:** LoRA adapters require the base model for inference. Use the multi-model worker for serving multiple adapters efficiently (see [Model Workers](#3.2)).

**Sources:** [FastChat/docs/training.md:32-60]()

## Integration with Serving

After training, models can be deployed using FastChat's serving infrastructure:

1. **Full FSDP Models:** Load directly with `--model-path output_vicuna`
2. **LoRA Adapters:** Use multi-model worker for efficient serving
3. **Quantized Models:** Apply GPTQ or AWQ quantization for deployment (see [Model Quantization](#4.4))

For deployment details, see [Deployment](#7).

**Sources:** [FastChat/README.md:1-319]()

---

