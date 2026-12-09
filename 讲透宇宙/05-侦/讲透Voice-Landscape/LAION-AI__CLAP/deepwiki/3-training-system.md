<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 3 Training System · fetched 2026-12-09 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/laion_clap/training/__init__.py](src/laion_clap/training/__init__.py)
- [src/laion_clap/training/audioset_textmap.npy](src/laion_clap/training/audioset_textmap.npy)
- [src/laion_clap/training/data.py](src/laion_clap/training/data.py)
- [src/laion_clap/training/distributed.py](src/laion_clap/training/distributed.py)
- [src/laion_clap/training/logger.py](src/laion_clap/training/logger.py)
- [src/laion_clap/training/lp_train.py](src/laion_clap/training/lp_train.py)
- [src/laion_clap/training/params.py](src/laion_clap/training/params.py)
- [src/laion_clap/training/scheduler.py](src/laion_clap/training/scheduler.py)
- [src/laion_clap/training/train.py](src/laion_clap/training/train.py)

</details>



This document details the training system for CLAP (Contrastive Language-Audio Pretraining), covering the data loading pipeline, training loop, optimization strategies, and evaluation components. The training system is responsible for efficiently training models that learn joint representations of audio and text through contrastive learning.

For information about the core CLAP module architecture, see [CLAP Core Module](#2).

## Overview

The CLAP training system enables efficient pretraining on large-scale audio-text paired data. The system is built around the following key components:

1. Data processing pipeline for handling audio-text pairs
2. Contrastive training loop with specialized loss functions
3. Distributed training support across multiple GPUs/nodes
4. Evaluation metrics calculation during training
5. Learning rate scheduling and optimization strategies

```mermaid
flowchart TD
    subgraph "CLAP Training System"
        Data["Data Processing"] --> Training["Training Loop"]
        Training --> Evaluation["Evaluation"]
        
        subgraph "Data Processing"
            WebData["WebDataset Loading"] --> AudioProc["Audio Processing"]
            WebData --> TextProc["Text Processing"]
            AudioProc --> BatchCollate["Batch Collation"]
            TextProc --> BatchCollate
        end
        
        subgraph "Training Loop"
            Forward["Forward Pass"] --> Loss["Contrastive Loss"]
            Loss --> Backward["Backward Pass"]
            Backward --> Optim["Optimizer Step"]
            Optim --> Scheduler["LR Scheduler"]
        end
        
        subgraph "Evaluation"
            Metrics["Retrieval Metrics"] 
            ZeroShot["Zero-Shot Classification"]
        end
    end
```

Sources: [src/laion_clap/training/train.py:47-263](), [src/laion_clap/training/data.py:629-787]()

## Data Processing Pipeline

The data pipeline handles loading, preprocessing and batching of audio-text pairs for training.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        get_data["get_data()"] --> get_wds["get_wds_dataset()"]
        get_wds --> WDS["WebDataset Pipeline"]
        
        WDS --> ShardList["wds.SimpleShardList(shards)"]
        ShardList --> ShardShuffle["wds.detshuffle(bufsize)"]
        ShardShuffle --> SplitNode["wds.split_by_node/worker"]
        SplitNode --> Decode["wds.decode"]
        Decode --> Batch["wds.batched(batch_size)"]
        
        Batch --> WebLoader["WebLoader (DataLoader)"]
        WebLoader --> preprocess["collate_fn_with_preprocess"]
        
        preprocess --> AudioFeatures["get_audio_features()"]
        preprocess --> TextTokenize["tokenizer()"]
    end
```

### Data Loading

The system primarily uses WebDataset to efficiently load large-scale data from tar files. Key components include:

- `get_data()`: Entry point for creating training and validation dataloaders
- `get_wds_dataset()`: Creates WebDataset loaders with appropriate pipeline stages
- `WebLoader`: Final dataloader that provides batches to the training loop

Source: [src/laion_clap/training/data.py:849-895]()

### Audio Processing

Audio data goes through several processing steps:

```mermaid
flowchart LR
    audio["Raw Audio"] --> check["Check Length"]
    check -->|too long| trunc["Data Truncation"]
    check -->|too short| fill["Data Filling"]
    trunc --> mel["get_mel()"]
    fill --> mel
    mel --> features["Audio Features"]
```

- `get_audio_features()`: Processes raw audio data, handles variable length audio
- Data truncation strategies: `rand_trunc` (random truncation) or `fusion` (feature fusion)
- Data filling strategies: `repeatpad`, `pad`, or `repeat`
- `get_mel()`: Creates mel-spectrograms from audio waveforms

Source: [src/laion_clap/training/data.py:402-506]()

### Text Processing

Text data is processed through:

- `tokenizer()`: Handles tokenization for different text models (BERT, RoBERTa, BART)
- Text augmentation selection via `text_augment_selection` parameter
- Support for different tokenizer models based on the `tmodel` parameter

Source: [src/laion_clap/training/data.py:48-85](), [src/laion_clap/training/data.py:509-530]()

## Training Loop

The core training loop is implemented in `train_one_epoch()` function, which manages the forward pass, loss calculation, and optimization steps.

```mermaid
flowchart TD
    subgraph "Training Loop"
        train_loop["train_one_epoch()"]
        train_loop --> setup["Setup loss, meters, device"]
        setup --> batch["Iterate batches"]
        
        batch --> scheduler["Update LR scheduler"]
        scheduler --> forward["Model forward pass"]
        forward --> loss["Calculate contrastive loss"]
        loss --> backward["Backward pass"]
        backward --> optim["Optimizer step"]
        optim --> clamp["Clamp logit scales"]
        clamp --> log["Log metrics"]
        
        forward --> audio_feat["audio_features"]
        forward --> text_feat["text_features"]
        forward --> mlp_feats["MLP features (optional)"]
        
        audio_feat --> loss
        text_feat --> loss
        mlp_feats --> loss
    end
```

### Contrastive Loss Calculation

The training uses a contrastive loss function (`ClipLoss`) that aligns audio and text embeddings:

- Maps audio and text into a shared embedding space
- Maximizes similarity between paired audio-text examples
- Minimizes similarity between unpaired examples
- Supports local loss or global loss across distributed training
- Optional MLP-based contrastive loss (`clap_mlploss` option)

```python
# Cross-entropy loss calculation (simplified)
loss = (F.cross_entropy(logits_per_audio, labels) + 
        F.cross_entropy(logits_per_text, labels)) / 2
```

Source: [src/laion_clap/training/train.py:99-123]()

### Optimization and Scheduling

The system supports:

- Various optimizers (default: AdamW)
- Cosine learning rate scheduling with warmup
- Mixed precision training with automatic mixed precision (AMP)
- Gradient clipping and logit scale clamping for stability

Source: [src/laion_clap/training/scheduler.py:13-23](), [src/laion_clap/training/train.py:141-153]()

## Distributed Training

The training system supports distributed training across multiple GPUs and nodes:

```mermaid
flowchart TD
    subgraph "Distributed Training"
        init["init_distributed_device()"]
        init --> check_horovod{"Using Horovod?"}
        
        check_horovod -->|Yes| hvd["Initialize Horovod"]
        check_horovod -->|No| check_dist{"Using Distributed?"}
        
        check_dist -->|Yes| check_slurm{"SLURM environment?"}
        check_dist -->|No| single["Single Device"]
        
        check_slurm -->|Yes| slurm["Init from SLURM vars"]
        check_slurm -->|No| torch_dist["Init PyTorch Distributed"]
        
        hvd --> device["Set Device"]
        slurm --> device
        torch_dist --> device
        single --> device
    end
```

Key components:

- `init_distributed_device()`: Sets up the distributed environment
- Support for PyTorch Distributed Data Parallel (DDP)
- Support for Horovod backend
- SLURM-based distributed training
- Functions to determine master process for logging (`is_master()`)

Source: [src/laion_clap/training/distributed.py:63-139]()

## Evaluation During Training

The evaluation system is implemented in the `evaluate()` function, which computes metrics on validation data:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        evaluate["evaluate()"]
        evaluate --> model_eval["Model to eval mode"]
        model_eval --> val_data["Process validation data"]
        
        val_data --> forward["Forward pass"]
        forward --> gather["Gather features"]
        gather --> compute["compute metrics"]
        
        compute --> retrieval["Retrieval Metrics"]
        retrieval --> r_at_k["Recall@k (k=1,5,10)"]
        retrieval --> map["mAP@10"]
        retrieval --> mean_rank["Mean/median rank"]
        
        compute --> log["Log metrics"]
    end
```

Key metrics include:

- Recall@k (k=1,5,10) for audio-to-text and text-to-audio retrieval
- Mean and median rank for retrieval quality
- mAP@10 (mean Average Precision at 10) for ranking quality

Special handling is provided for datasets with multiple text captions per audio (e.g., Clotho, AudioCaps).

Source: [src/laion_clap/training/train.py:266-501](), [src/laion_clap/training/train.py:504-573]()

## Training Parameters

The system supports numerous parameters to control training behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Batch size per GPU | 64 |
| `lr` | Learning rate | 5.0e-4 |
| `epochs` | Number of training epochs | 32 |
| `warmup` | Warmup steps | 10000 |
| `precision` | Floating point precision | amp |
| `clap_mlploss` | Use MLP-based contrastive loss | False |
| `data_filling` | Strategy for short audio | pad |
| `data_truncating` | Strategy for long audio | rand_trunc |
| `local_loss` | Calculate loss with local features | False |
| `gather_with_grad` | Enable gradient for feature gather | False |
| `freeze_text` | Freeze text encoder parameters | False |
| `val_frequency` | How often to run validation | 1 |

Source: [src/laion_clap/training/params.py:13-567]()

## Linear Probing

The training system also includes linear probing functionality to evaluate learned representations:

```mermaid
flowchart TD
    subgraph "Linear Probe Training"
        lp_train["lp_train_one_epoch()"]
        lp_train --> setup["Setup loss, metrics"]
        setup --> batch["Iterate batches"]
        
        batch --> forward["Model forward pass (frozen)"]
        forward --> probe["Linear classifier"]
        probe --> loss["Classification loss"]
        loss --> backward["Backward pass"]
        backward --> optim["Optimizer step"]
        
        forward --> audio_feat["Audio features (frozen)"]
        audio_feat --> probe
    end
```

Key features:
- Training a linear classifier on top of frozen audio embeddings
- Computing classification metrics (mAP, accuracy)
- Support for mixup augmentation during linear probe training

Source: [src/laion_clap/training/lp_train.py:49-196]()

## Audio-Text Contrastive Learning

The core principle of the CLAP training system is contrastive learning between audio and text modalities:

```mermaid
flowchart LR
    subgraph "Contrastive Learning"
        audio["Audio Input"] --> audio_encoder["Audio Encoder"]
        text["Text Input"] --> text_encoder["Text Encoder"]
        
        audio_encoder --> audio_embedding["Audio Embedding"]
        text_encoder --> text_embedding["Text Embedding"]
        
        audio_embedding --> similarity["Similarity Matrix"]
        text_embedding --> similarity
        
        similarity --> contrastive_loss["Contrastive Loss"]
        
        audio_embedding -.-> |"Pull matched pairs closer"| text_embedding
        audio_embedding -.-> |"Push unmatched pairs apart"| text_embedding_neg["Negative Text Embeddings"]
    end
```

The training process aligns audio and text representations in a shared embedding space, enabling cross-modal retrieval and zero-shot classification capabilities.

Source: [src/laion_clap/training/train.py:99-123]()

---

