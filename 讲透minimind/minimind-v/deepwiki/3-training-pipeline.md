<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 3 Training Pipeline · fetched 2026-11-26 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_pretrain_vlm.py](trainer/train_pretrain_vlm.py)
- [trainer/train_sft_vlm.py](trainer/train_sft_vlm.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document describes the two-stage training process of MiniMind-V, a lightweight visual language model. The training pipeline consists of pretraining and supervised fine-tuning (SFT) phases, each with different objectives and training strategies.

## Overview of the Training Process

MiniMind-V uses a two-stage training approach that maximizes efficiency by interweaving a frozen visual encoder with a trainable projection layer and a small-scale LLM.

```mermaid
flowchart TD
    subgraph "Pretraining Phase"
        PTD["Pretrain Dataset<br>pretrain_i2t.parquet"] --> PT["Pretraining<br>train_pretrain_vlm.py"]
        PT -->|"Freeze vision_encoder<br>Train vision_proj<br>and LLM last layer"| PTM["Pretrained Model<br>pretrain_vlm_*.pth"]
    end
    
    subgraph "Supervised Fine-tuning Phase"
        SFTD["SFT Dataset<br>sft_i2t.parquet"] --> SFT["Supervised Fine-Tuning<br>train_sft_vlm.py"]
        PTM --> SFT
        SFT -->|"Freeze vision_encoder<br>Train vision_proj<br>and all LLM layers"| SFTM["Fine-tuned Model<br>sft_vlm_*.pth"]
    end
    
    subgraph "Multi-image Fine-tuning (Optional)"
        MID["Multi-image Dataset"] --> MSFT["Multi-image SFT<br>train_sft_vlm.py"]
        SFTM --> MSFT
        MSFT --> FM["Final Model"]
    end
    
    subgraph "Evaluation & Usage"
        SFTM --> EVAL["Evaluation<br>eval_vlm.py"]
        FM --> EVAL
        EVAL --> WEB["Web Interface<br>web_demo_vlm.py"]
    end
```

Sources: [trainer/train_pretrain_vlm.py:108-111](), [trainer/train_sft_vlm.py:108-111](), [trainer/trainer_utils.py:76-92]()

## Training Stages and Parameters

The training process focuses on learning the interconnection between the `vision_encoder` and the `MiniMindVLM` through the `vision_proj` layer.

| Stage | Primary Goal | Trainable Components | Learning Rate | Default Batch Size |
|-------|-------------|----------------------|---------------|-------------------|
| Pretraining | Learn visual-text alignment | `vision_proj` + Last LLM layer | 4e-4 | 16 |
| SFT | Learn instruction following | `vision_proj` + All LLM layers | 5e-6 | 4 |
| Multi-image SFT | Handle multiple images | Same as SFT | 5e-6 | 4 |

Sources: [trainer/train_pretrain_vlm.py:95-96](), [trainer/train_sft_vlm.py:95-96](), [trainer/trainer_utils.py:82-91]()

## Dataset Structure and Preparation

MiniMind-V utilizes `VLMDataset` to process image-text pairs. The datasets are typically stored in `.parquet` or `.jsonl` formats. For details on data formatting and the image tokenization process, see [Dataset Structure & Preparation](#3.1).

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RAW["Raw Image + Text"] --> PAR["Parquet/JSONL File"]
    end

    subgraph "trainer/trainer_utils.py"
        COL["vlm_collate_fn"]
    end

    subgraph "dataset/lm_dataset.py"
        DS["VLMDataset"]
        PROC["Processor / Tokenizer"]
    end
    
    PAR --> DS
    DS --> PROC
    PROC --> COL
    COL -->|"input_ids, labels, pixel_values"| TRAIN["Training Loop"]
```

Sources: [trainer/train_pretrain_vlm.py:19-20](), [trainer/trainer_utils.py:158-166](), [dataset/lm_dataset.py:1-50]()

## Pretraining Process

The pretraining phase focuses on teaching the model basic visual-language connections. This phase uses a strategic parameter freezing approach defined in `init_vlm_model`. For deep technical details, see [Pretraining Process](#3.2).

Key aspects:
1. **Model Initialization**: Loads a base LLM and initializes the `vision_proj` layer.
2. **Parameter Freezing**: The `vision_encoder` is always frozen [trainer/trainer_utils.py:71-72](). In pretraining, `freeze_llm=2` is typically used, meaning only `vision_proj` is trained [trainer/train_pretrain_vlm.py:111]().
3. **Checkpointing**: Saves model state using `vlm_checkpoint`, specifically excluding `vision_encoder` parameters to save space [trainer/trainer_utils.py:111]().

Sources: [trainer/train_pretrain_vlm.py:25-88](), [trainer/trainer_utils.py:66-97]()

## Supervised Fine-Tuning Process

The SFT phase builds upon the pretrained model to teach the model to follow instructions. For differences from pretraining and handling of instruction data, see [Supervised Fine-Tuning](#3.3).

Key aspects:
1. **Initialization**: Loads weights from the pretraining stage [trainer/train_sft_vlm.py:109]().
2. **Parameter Strategy**: Typically uses `freeze_llm=1` (trains first/last layers) or `freeze_llm=0` (trains entire LLM) [trainer/train_sft_vlm.py:111]().
3. **Loss Calculation**: Uses `res.loss` (cross-entropy) plus `res.aux_loss` for MoE architectures [trainer/train_sft_vlm.py:38-39]().

Sources: [trainer/train_sft_vlm.py:25-88](), [trainer/trainer_utils.py:82-90]()

## Training Implementation Details

Both stages share a common training infrastructure in `trainer_utils.py`.

### Loss Function and Optimization
The training loop uses a `torch.cuda.amp.autocast` context for mixed-precision training and a `GradScaler` to manage stability [trainer/train_sft_vlm.py:37-49](). The learning rate follows a cosine decay schedule implemented in `get_lr` [trainer/trainer_utils.py:42-43]().

### Distributed Training
Scripts support Distributed Data Parallel (DDP) via `init_distributed_mode` [trainer/trainer_utils.py:46-53](). Data is partitioned using `DistributedSampler` to ensure unique batches across GPUs [trainer/train_sft_vlm.py:198-200]().

### Checkpointing
The `vlm_checkpoint` function manages saving both the inference-ready weights and the `resume.pth` file containing the `optimizer.state_dict()` and current `step` [trainer/trainer_utils.py:100-144]().

## Multi-Image Training Extension

MiniMind-V supports fine-tuning on datasets with multiple images. This process handles sequences of images by mapping multiple visual tokens into the LLM's sequence. For details on how multiple images are interleaved with text, see [Multi-Image Training](#3.4).

Sources: [trainer/train_sft_vlm.py:28-31](), [trainer/trainer_utils.py:158-166]()

---

