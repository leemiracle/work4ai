<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/CogVideo · page 4 Training and Fine-tuning · fetched 2026-11-19 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/README.md](finetune/README.md)
- [finetune/README_ja.md](finetune/README_ja.md)
- [finetune/README_zh.md](finetune/README_zh.md)

</details>



This document provides an overview of the training and fine-tuning capabilities available in CogVideoX, covering the two primary training approaches (LoRA and SFT), hardware requirements, and system architecture. It serves as the entry point for understanding how to adapt CogVideoX models to custom datasets and use cases.

For detailed information about the training system architecture and trainer classes, see [Training System Architecture](#4.1). For dataset preparation and preprocessing details, see [Dataset Preparation](#4.2). For configuration schemas and distributed training setup, see [Training Configuration](#4.3). For framework-specific training implementations, see [Diffusers Framework](#5.1) and [SAT Framework](#5.2).

## Training Approaches

CogVideoX supports two primary fine-tuning methodologies: **LoRA (Low-Rank Adaptation)** and **SFT (Supervised Fine-tuning)**. Each approach offers different trade-offs between computational requirements, training flexibility, and model adaptation capabilities.

### Training Methods Comparison

```mermaid
graph TD
    subgraph "LoRA Training"
        LORA_METHOD["LoRA (Low-Rank Adaptation)"]
        LORA_MEMORY["Memory Efficient<br/>Parameter Efficient"]
        LORA_SCRIPTS["train_ddp_t2v.sh<br/>train_ddp_i2v.sh"]
        LORA_HARDWARE["16GB-35GB VRAM"]
    end
    
    subgraph "SFT Training"
        SFT_METHOD["SFT (Supervised Fine-tuning)"]
        SFT_MEMORY["Full Model Update<br/>Higher Memory Requirements"]
        SFT_SCRIPTS["train_zero_t2v.sh<br/>train_zero_i2v.sh"]
        SFT_HARDWARE["17GB-56GB VRAM"]
    end
    
    subgraph "Training Infrastructure"
        DDP_STRATEGY["DDP (Distributed Data Parallel)"]
        DEEPSPEED_STRATEGY["DeepSpeed ZeRO<br/>Zero-2, Zero-3"]
        OFFLOAD_STRATEGY["Parameter/Optimizer Offload"]
    end
    
    subgraph "Model Support"
        T2V_MODELS["CogVideoX-2B/5B T2V<br/>CogVideoX1.5-5B T2V"]
        I2V_MODELS["CogVideoX-5B I2V<br/>CogVideoX1.5-5B I2V"]
    end
    
    LORA_METHOD --> LORA_MEMORY
    LORA_METHOD --> LORA_SCRIPTS
    LORA_METHOD --> LORA_HARDWARE
    
    SFT_METHOD --> SFT_MEMORY
    SFT_METHOD --> SFT_SCRIPTS
    SFT_METHOD --> SFT_HARDWARE
    
    LORA_SCRIPTS --> DDP_STRATEGY
    SFT_SCRIPTS --> DEEPSPEED_STRATEGY
    SFT_SCRIPTS --> OFFLOAD_STRATEGY
    
    LORA_METHOD --> T2V_MODELS
    LORA_METHOD --> I2V_MODELS
    SFT_METHOD --> T2V_MODELS
    SFT_METHOD --> I2V_MODELS
```

**LoRA Training** implements parameter-efficient fine-tuning by learning low-rank decomposition matrices that adapt the pre-trained model weights. This approach requires significantly less memory and computational resources while maintaining effective adaptation capabilities.

**SFT Training** performs full supervised fine-tuning by updating all model parameters. This approach provides maximum flexibility for model adaptation but requires substantially more computational resources and advanced memory management strategies.

Sources: [finetune/README.md:1-149](), [finetune/README_zh.md:1-131]()

## Hardware Requirements

The training system supports a range of hardware configurations depending on the model variant, training method, and distributed training strategy. The requirements scale from consumer GPUs to enterprise-grade accelerators.

| Model | Training Type | Distribution Strategy | Mixed Precision | Resolution (F×H×W) | Hardware Requirements |
|-------|---------------|----------------------|-----------------|-------------------|---------------------|
| `cogvideox-t2v-2b` | LoRA (rank128) | DDP | fp16 | 49×480×720 | 16GB VRAM (RTX 4080) |
| `cogvideox-{t2v,i2v}-5b` | LoRA (rank128) | DDP | bf16 | 49×480×720 | 24GB VRAM (RTX 4090) |
| `cogvideox1.5-{t2v,i2v}-5b` | LoRA (rank128) | DDP | bf16 | 81×768×1360 | 35GB VRAM (A100) |
| `cogvideox-t2v-2b` | SFT | 8-GPU zero-3 + offload | bf16 | 49×480×720 | 14GB VRAM (RTX 4080) |
| `cogvideox-{t2v,i2v}-5b` | SFT | 8-GPU zero-3 + offload | bf16 | 49×480×720 | 28GB VRAM (RTX 5090) |
| `cogvideox1.5-{t2v,i2v}-5b` | SFT | 8-GPU zero-3 + offload | bf16 | 81×768×1360 | 40GB VRAM (A100) |

### Hardware Scaling Architecture

```mermaid
graph TD
    subgraph "Consumer Hardware"
        RTX4080["RTX 4080<br/>16GB VRAM"]
        RTX4090["RTX 4090<br/>24GB VRAM"]
        RTX5090["RTX 5090<br/>28GB VRAM"]
    end
    
    subgraph "Enterprise Hardware"
        A100_35["A100<br/>35GB VRAM"]
        A100_42["A100<br/>42GB VRAM"]
        A100_56["A100<br/>56GB VRAM"]
    end
    
    subgraph "Training Capabilities"
        LORA_2B["LoRA CogVideoX-2B<br/>train_ddp_t2v.sh"]
        LORA_5B["LoRA CogVideoX-5B<br/>train_ddp_i2v.sh"]
        SFT_2B["SFT CogVideoX-2B<br/>train_zero_t2v.sh"]
        SFT_5B["SFT CogVideoX-5B<br/>train_zero_i2v.sh"]
    end
    
    RTX4080 --> LORA_2B
    RTX4080 --> SFT_2B
    RTX4090 --> LORA_2B
    RTX4090 --> LORA_5B
    RTX4090 --> SFT_2B
    RTX5090 --> SFT_5B
    A100_35 --> LORA_5B
    A100_42 --> SFT_5B
    A100_56 --> SFT_5B
```

The hardware requirements are optimized through various memory management strategies including DeepSpeed ZeRO stages, parameter offloading, and mixed precision training.

Sources: [finetune/README.md:12-31](), [finetune/README_zh.md:11-30]()

## Training Pipeline Architecture

The training system implements a modular architecture that supports both single-GPU and distributed training configurations. The pipeline integrates data loading, model training, and checkpoint management through specialized trainer classes and configuration systems.

### Core Training Pipeline

```mermaid
graph TD
    subgraph "Data Layer"
        DATASET_ROOT["data_root"]
        PROMPTS_TXT["prompts.txt"]
        VIDEOS_DIR["videos/"]
        VIDEOS_TXT["videos.txt"]
        IMAGES_DIR["images/"]
        IMAGES_TXT["images.txt"]
    end
    
    subgraph "Training Scripts"
        TRAIN_DDP_T2V["train_ddp_t2v.sh"]
        TRAIN_DDP_I2V["train_ddp_i2v.sh"]
        TRAIN_ZERO_T2V["train_zero_t2v.sh"]
        TRAIN_ZERO_I2V["train_zero_i2v.sh"]
    end
    
    subgraph "Configuration Layer"
        ACCELERATE_CONFIG["accelerate_config.yaml"]
        DEEPSPEED_CONFIG["deepspeed_config_file"]
        ZERO_CONFIGS["configs/zero2.json<br/>configs/zero3.json"]
    end
    
    subgraph "Training Outputs"
        OUTPUT_DIR["output_dir"]
        CHECKPOINTS["checkpoint-*/"]
        ZERO_TO_FP32["zero_to_fp32.py"]
        LORA_WEIGHTS["LoRA adapters"]
    end
    
    DATASET_ROOT --> PROMPTS_TXT
    DATASET_ROOT --> VIDEOS_DIR
    DATASET_ROOT --> VIDEOS_TXT
    DATASET_ROOT --> IMAGES_DIR
    DATASET_ROOT --> IMAGES_TXT
    
    PROMPTS_TXT --> TRAIN_DDP_T2V
    VIDEOS_TXT --> TRAIN_DDP_T2V
    PROMPTS_TXT --> TRAIN_DDP_I2V
    VIDEOS_TXT --> TRAIN_DDP_I2V
    IMAGES_TXT --> TRAIN_DDP_I2V
    
    TRAIN_ZERO_T2V --> ACCELERATE_CONFIG
    TRAIN_ZERO_I2V --> ACCELERATE_CONFIG
    ACCELERATE_CONFIG --> DEEPSPEED_CONFIG
    DEEPSPEED_CONFIG --> ZERO_CONFIGS
    
    TRAIN_DDP_T2V --> OUTPUT_DIR
    TRAIN_DDP_I2V --> OUTPUT_DIR
    TRAIN_ZERO_T2V --> OUTPUT_DIR
    TRAIN_ZERO_I2V --> OUTPUT_DIR
    
    OUTPUT_DIR --> CHECKPOINTS
    CHECKPOINTS --> ZERO_TO_FP32
    OUTPUT_DIR --> LORA_WEIGHTS
```

The training pipeline supports automatic video encoding and caching for efficiency. Video latents are pre-computed and cached in a `latent/` directory under the video directory to accelerate training iterations.

Sources: [finetune/README.md:44-134](), [finetune/README_zh.md:44-121]()

## Model Variants and Task Support

CogVideoX training supports multiple model variants across different task types. Each variant has specific capabilities, resolution requirements, and computational demands.

### Supported Model Configurations

```mermaid
graph TD
    subgraph "CogVideoX Models"
        CX2B["CogVideoX-2B"]
        CX5B["CogVideoX-5B"]
        CX15["CogVideoX1.5-5B"]
    end
    
    subgraph "Task Types"
        T2V_TASK["Text-to-Video (T2V)<br/>train_ddp_t2v.sh<br/>train_zero_t2v.sh"]
        I2V_TASK["Image-to-Video (I2V)<br/>train_ddp_i2v.sh<br/>train_zero_i2v.sh"]
    end
    
    subgraph "Resolution Requirements"
        RES_720["49×480×720<br/>(Frames×Height×Width)"]
        RES_1360["81×768×1360<br/>(Frames×Height×Width)"]
        FRAME_RULE["Frame count = 8N+1"]
    end
    
    subgraph "Training Parameters"
        TRAIN_RESOLUTION["train_resolution"]
        CAPTION_COLUMN["caption_column"]
        VIDEO_COLUMN["video_column"]
        IMAGE_COLUMN["image_column"]
    end
    
    CX2B --> T2V_TASK
    CX5B --> T2V_TASK
    CX5B --> I2V_TASK
    CX15 --> T2V_TASK
    CX15 --> I2V_TASK
    
    CX2B --> RES_720
    CX5B --> RES_720
    CX15 --> RES_1360
    
    RES_720 --> FRAME_RULE
    RES_1360 --> FRAME_RULE
    
    T2V_TASK --> TRAIN_RESOLUTION
    T2V_TASK --> CAPTION_COLUMN
    T2V_TASK --> VIDEO_COLUMN
    I2V_TASK --> TRAIN_RESOLUTION
    I2V_TASK --> CAPTION_COLUMN
    I2V_TASK --> VIDEO_COLUMN
    I2V_TASK --> IMAGE_COLUMN
```

**Resolution Requirements**: Frame counts must follow the `8N+1` pattern (e.g., 49, 81 frames). CogVideoX models use 480×720 resolution while CogVideoX1.5 models support 768×1360 resolution. Non-conforming samples are automatically resized, which may cause aspect ratio distortion.

**Task Configuration**: T2V training requires `caption_column` and `video_column` parameters, while I2V training additionally supports `image_column` for reference images. If `image_column` is not provided for I2V tasks, the first frame of each video is automatically extracted as the reference image.

Sources: [finetune/README.md:74-82](), [finetune/README_zh.md:69-76]()

## Training Framework Integration

The training system is built on the Diffusers framework and requires installation from the development branch. The integration provides seamless compatibility with HuggingFace ecosystem while maintaining high performance for video generation tasks.

### Framework Dependencies

The training implementation requires the latest Diffusers development branch due to ongoing integration work:

```bash
git clone https://github.com/huggingface/diffusers.git
cd diffusers
pip install -e .
```

**Migration Notice**: The project is transitioning to [CogKit](https://github.com/THUDM/CogKit), a specialized fine-tuning and inference framework for CogView4 and CogVideoX series. Future fine-tuning development will primarily occur in CogKit.

Sources: [finetune/README.md:33-42](), [finetune/README_zh.md:33-41](), [finetune/README.md:10]()

## Best Practices

Effective training requires careful attention to dataset composition, hyperparameter selection, and resource management. The following practices have been validated through extensive experimentation:

### Training Recommendations

- **Dataset Size**: Use 25 or more videos for optimal concept and style learning
- **LoRA Configuration**: Set `lora_alpha` equal to rank or `rank // 2` for stable training  
- **Rank Selection**: Use rank 64 or higher for better adaptation quality
- **Identifier Tokens**: Employ `id_token` parameter for Dreambooth-style training when learning specific concepts
- **Data Preprocessing**: Maintain aspect ratios through crop+resize operations before training to avoid distortion

### Memory Management

- **Validation Settings**: Disable validation for GPUs with less than 24GB VRAM during SFT training
- **ZeRO-3 Optimization**: Disable validation when using ZeRO-3 due to performance impacts
- **Cache Management**: Delete `latent/` directories after data modifications to ensure cache consistency

Sources: [finetune/README.md:136-149](), [finetune/README_zh.md:122-131]()

---

