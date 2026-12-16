<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/open_clip · page 4 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/open_clip/task/__init__.py](src/open_clip/task/__init__.py)
- [src/open_clip/task/checkpoint.py](src/open_clip/task/checkpoint.py)
- [src/open_clip/task/clip_task.py](src/open_clip/task/clip_task.py)
- [src/open_clip/task/coca_task.py](src/open_clip/task/coca_task.py)
- [src/open_clip/task/distill_task.py](src/open_clip/task/distill_task.py)
- [src/open_clip_train/distributed.py](src/open_clip_train/distributed.py)
- [src/open_clip_train/main.py](src/open_clip_train/main.py)
- [src/open_clip_train/params.py](src/open_clip_train/params.py)
- [src/open_clip_train/profiler.py](src/open_clip_train/profiler.py)
- [src/open_clip_train/train.py](src/open_clip_train/train.py)

</details>



This document provides a high-level overview of the OpenCLIP training system, explaining how to train CLIP models from scratch or fine-tune pretrained models. The training architecture is built around the `TrainingTask` abstraction, which encapsulates models, loss functions, and optimization logic.

## Overview of the Training System

The OpenCLIP training system is a flexible framework for training CLIP models across various hardware configurations. It is orchestrated by `main.py` [src/open_clip_train/main.py:73-535](), which handles environment initialization, model creation via `create_model_and_transforms` [src/open_clip_train/main.py:28](), and the execution of the training loop.

Key capabilities include:
- **Distributed Training**: Support for DDP and FSDP2 [src/open_clip_train/distributed.py:80-183]().
- **Task Abstraction**: Specialized tasks for different model types like `CLIPTask` [src/open_clip/task/clip_task.py:9-11](), `CoCaTask` [src/open_clip/task/coca_task.py:9-10](), and `SigLIPTask` [src/open_clip/task/siglip_task.py:9-10]().
- **Memory Optimization**: Gradient accumulation [src/open_clip_train/train.py:78-80](), mixed precision [src/open_clip_train/precision.py:25](), and local loss variants [src/open_clip/task/clip_task.py:18-19]().
- **Checkpointing**: Support for standard `.pt` files and sharded Distributed Checkpoints (DCP) [src/open_clip/task/checkpoint.py:1-5]().

## Training Architecture

The following diagram illustrates the relationship between the main training orchestration and the task-based execution logic.

### Training System Orchestration
```mermaid
flowchart TD
    subgraph Orchestration ["main.py"]
        Init["init_distributed_device()"] --> Parse["parse_args()"]
        Parse --> Model["create_model_and_transforms()"]
        Model --> Task["create_task()"]
        Task --> Data["get_data()"]
    end

    subgraph Execution ["train.py"]
        Data --> Loop["train_one_epoch()"]
        Loop --> Batch["task.prepare_batch()"]
        Batch --> Forward["task.training_forward()"]
        Forward --> Backward["backward()"]
        Backward --> Step["optimizer.step()"]
    end

    subgraph Tasks ["open_clip.task"]
        Forward -.-> CLIP["CLIPTask"]
        Forward -.-> CoCa["CoCaTask"]
        Forward -.-> SigLIP["SigLIPTask"]
    end
```
Sources: [src/open_clip_train/main.py:73-535](), [src/open_clip_train/train.py:62-188](), [src/open_clip/task/__init__.py:1-8]()

## Code Organization

The training codebase is partitioned into orchestration logic (`open_clip_train`) and core task/model logic (`open_clip.task`).

### Code Entity Mapping
```mermaid
graph LR
    subgraph CLI ["Entry Points"]
        M["main.py"]
        P["params.py"]
    end

    subgraph Core ["Training Logic"]
        T["train.py"]
        D["distributed.py"]
        PR["precision.py"]
    end

    subgraph Task ["Task Abstractions"]
        BT["base_task.py"]
        CT["clip_task.py"]
        CO["coca_task.py"]
        CP["checkpoint.py"]
    end

    M --> P
    M --> T
    M --> D
    T --> BT
    BT --> CT
    BT --> CO
    T --> PR
    BT --> CP
```
Sources: [src/open_clip_train/main.py:28-36](), [src/open_clip/task/base_task.py:1-20](), [src/open_clip/task/checkpoint.py:56-192]()

## Sub-Topic Overviews

### [Training Pipeline](#4.1)
The training pipeline is managed by `train_one_epoch` [src/open_clip_train/train.py:62](). It handles the iteration over data loaders, learning rate scheduling via `cosine_lr` or `const_lr` [src/open_clip_train/main.py:34](), and gradient accumulation logic [src/open_clip_train/train.py:104-173](). For details, see [Training Pipeline](#4.1).

### [Loss Functions](#4.2)
OpenCLIP supports various contrastive and generative losses. `CLIPTask` uses `ClipLoss` [src/open_clip/task/clip_task.py:31-32](), while `CoCaTask` integrates `CoCaLoss` for multimodal captioning [src/open_clip/task/coca_task.py:33-34](). `DistillCLIPTask` facilitates knowledge distillation from a teacher model [src/open_clip/task/distill_task.py:9-10](). For details, see [Loss Functions](#4.2).

### [Distributed Training](#4.3)
Distributed setups are initialized via `init_distributed_device` [src/open_clip_train/distributed.py:80](). The system supports standard `DistributedDataParallel` (DDP) and `FSDP2` for large-scale model sharding [src/open_clip_train/train.py:133-143](). It also includes utilities for sharded checkpointing via DCP [src/open_clip/task/checkpoint.py:123-131](). For details, see [Distributed Training](#4.3).

### [Data Handling](#4.4)
Data is ingested through `get_data` [src/open_clip_train/data.py](), supporting `webdataset`, `csv`, and `synthetic` formats [src/open_clip_train/params.py:63-67](). The `TrainingTask` interface provides `prepare_batch` to move data to the correct device and cast it to the target `input_dtype` [src/open_clip_train/train.py:92](). For details, see [Data Handling](#4.4).

## Monitoring and Profiling

Training progress is monitored through integrated loggers (WandB, TensorBoard) [src/open_clip_train/main.py:122-123](). For performance analysis, the `profiler.py` utility provides FLOP and parameter counts for various model architectures [src/open_clip_train/profiler.py:131-185]().

| Feature | Code Reference |
|---------|----------------|
| FLOP Counting | `profile_torch` [src/open_clip_train/profiler.py:113]() |
| Parameter Counting | `count_params` [src/open_clip_train/profiler.py:128]() |
| Zero-shot Eval | `zero_shot_eval` [src/open_clip_train/train.py:24]() |

Sources: [src/open_clip_train/profiler.py:113-130](), [src/open_clip_train/main.py:121-132]()

---

