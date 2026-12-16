<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 4 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/engine/results.md](docs/en/reference/engine/results.md)
- [pyproject.toml](pyproject.toml)
- [tests/cache_test_assets.py](tests/cache_test_assets.py)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/models/rtdetr/model.py](ultralytics/models/rtdetr/model.py)
- [ultralytics/models/rtdetr/train.py](ultralytics/models/rtdetr/train.py)
- [ultralytics/models/yolo/classify/train.py](ultralytics/models/yolo/classify/train.py)
- [ultralytics/models/yolo/detect/train.py](ultralytics/models/yolo/detect/train.py)
- [ultralytics/models/yolo/obb/train.py](ultralytics/models/yolo/obb/train.py)
- [ultralytics/models/yolo/pose/train.py](ultralytics/models/yolo/pose/train.py)
- [ultralytics/models/yolo/segment/train.py](ultralytics/models/yolo/segment/train.py)
- [ultralytics/models/yolo/world/train.py](ultralytics/models/yolo/world/train.py)
- [ultralytics/models/yolo/world/train_world.py](ultralytics/models/yolo/world/train_world.py)
- [ultralytics/models/yolo/yoloe/train.py](ultralytics/models/yolo/yoloe/train.py)
- [ultralytics/models/yolo/yoloe/train_seg.py](ultralytics/models/yolo/yoloe/train_seg.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/nn/text_model.py](ultralytics/nn/text_model.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

The Training System provides the complete infrastructure for training YOLO models. It orchestrates all aspects of the training process through the `BaseTrainer` class, which coordinates configuration management, model setup, optimization, data loading, the training loop, validation, checkpointing, and monitoring. [ultralytics/engine/trainer.py:72-121]()

This overview introduces the training system architecture and key components. For detailed information, see:
- **[Training Pipeline and Configuration](#4.1)**: `BaseTrainer` implementation, task-specific subclasses (e.g., `DetectionTrainer`, `SegmentationTrainer`, `ClassificationTrainer`), training loop mechanics, DDP setup, and the `cfg/default.yaml` configuration system. [ultralytics/engine/trainer.py:72-176](), [ultralytics/models/yolo/detect/train.py:24-52]()
- **[Validation System and Metrics](#4.2)**: Validation engine (`BaseValidator`), task-specific metrics (mAP, IoU, precision, recall), and evaluation workflows. [ultralytics/engine/trainer.py:111-111](), [ultralytics/utils/metrics.py:1-128]()
- **[Callbacks and Extensibility](#4.3)**: Callback system architecture allowing custom functions to be registered at training lifecycle events, including HUB and platform integrations. [ultralytics/engine/trainer.py:167-168](), [ultralytics/engine/model.py:109-109]()
- **[Hyperparameter Tuning](#4.4)**: The `Tuner` class and `run_ray_tune` function for automated hyperparameter optimization using genetic algorithms or Ray Tune. [ultralytics/engine/model.py:68-68]()

## System Architecture

The training system is centered around `BaseTrainer`, which orchestrates all training operations. The diagram below shows the main components and their relationships:

**High-Level Training System Architecture**

```mermaid
graph TB
    subgraph "User_Interface"
        CLI["CLI: yolo mode=train<br/>cfg/_YOLO_CLI_COMMAND"]
        Python_API["Python API: YOLO.train()<br/>engine/model.py:Model.train"]
    end
    
    subgraph "Configuration"
        get_cfg["get_cfg()<br/>cfg/__init__.py"]
        DEFAULT_CFG["DEFAULT_CFG<br/>cfg/default.yaml"]
        overrides["User overrides<br/>dict/args"]
    end
    
    subgraph "BaseTrainer_Core"
        BaseTrainer["BaseTrainer<br/>engine/trainer.py"]
        DetectionTrainer["DetectionTrainer<br/>models/yolo/detect/train.py"]
        ClassificationTrainer["ClassificationTrainer<br/>models/yolo/classify/train.py"]
        init_trainer["__init__():<br/>Initialize trainer"]
        train_method["train():<br/>Entry point"]
    end
    
    subgraph "Training_Components"
        model["self.model<br/>DetectionModel/ClassificationModel"]
        optimizer["self.optimizer<br/>SGD/MuSGD/AdamW"]
        train_loader["self.train_loader<br/>InfiniteDataLoader"]
        val_loader["self.validator.dataloader<br/>DataLoader"]
    end
    
    subgraph "Support_Systems"
        validator["self.validator<br/>BaseValidator"]
        ema["self.ema<br/>ModelEMA"]
        callbacks["self.callbacks<br/>dict of callback lists"]
    end
    
    CLI --> get_cfg
    Python_API --> get_cfg
    DEFAULT_CFG --> get_cfg
    overrides --> get_cfg
    
    get_cfg --> init_trainer
    init_trainer --> BaseTrainer
    BaseTrainer --> DetectionTrainer
    BaseTrainer --> ClassificationTrainer
    DetectionTrainer --> train_method
    
    train_method --> model
    train_method --> optimizer
    train_method --> train_loader
    train_method --> val_loader
    train_method --> validator
    train_method --> ema
    
    init_trainer --> callbacks
```

**Sources:** [ultralytics/engine/trainer.py:72-176](), [ultralytics/engine/model.py:31-81](), [ultralytics/models/yolo/detect/train.py:24-52](), [ultralytics/cfg/__init__.py:28-28]()

## Core Components

### Task-Specific Trainers

While `BaseTrainer` provides the core logic, task-specific subclasses handle unique requirements for different computer vision tasks, such as dataset building and model attribute initialization. [ultralytics/models/yolo/detect/train.py:24-52]()

| Trainer Class | Task | Key Specialized Methods |
|---------------|------|-------------------------|
| `DetectionTrainer` | Object Detection | `build_dataset`, `get_model`, `get_validator`. [ultralytics/models/yolo/detect/train.py:36-42]() |
| `SegmentationTrainer` | Instance Segmentation | Extends `DetectionTrainer` with mask-specific logic. [ultralytics/models/yolo/segment/train.py:1-20]() |
| `ClassificationTrainer` | Image Classification | Specialized dataset and model handling. [ultralytics/models/yolo/classify/train.py:31-41]() |
| `PoseTrainer` | Pose Estimation | Handles keypoint shape and specialized metrics. [ultralytics/models/yolo/pose/train.py:1-20]() |
| `OBBTrainer` | Oriented Detection | Specialized dataset and model handling for rotated boxes. [ultralytics/models/yolo/obb/train.py:1-20]() |

**Sources:** [ultralytics/models/yolo/detect/train.py:24-150](), [ultralytics/engine/trainer.py:72-121](), [ultralytics/models/yolo/classify/train.py:19-49]()

### Configuration System

The configuration system merges settings from multiple sources with validation. The `get_cfg()` function processes defaults from `cfg/default.yaml` and user overrides. [ultralytics/cfg/__init__.py:28-28]()

**Key Training Hyperparameters**

| Category | Parameter | Default | Description |
|----------|-----------|---------|-------------|
| **Optimization** | `optimizer` | `auto` | Choice of SGD, MuSGD, Adam, etc. [ultralytics/engine/trainer.py:115-115]() |
| **Precision** | `amp` | `True` | Automatic Mixed Precision flag. [ultralytics/engine/trainer.py:92-93]() |
| **Hardware** | `device` | `None` | CUDA device(s), 'cpu', or 'mps'. [ultralytics/utils/torch_utils.py:146-180]() |
| **Batching** | `batch` | `16` | Batch size for training. [ultralytics/engine/trainer.py:156-156]() |

**Sources:** [ultralytics/engine/trainer.py:72-176](), [ultralytics/utils/torch_utils.py:146-180]()

## Training Workflow

The training process follows a structured workflow from initialization to completion.

**Training Execution Flow**

```mermaid
graph TD
    subgraph "Initialization"
        Init["BaseTrainer.__init__()<br/>engine/trainer.py"]
        GetCfg["get_cfg()<br/>cfg/__init__.py"]
        CheckResume["check_resume()<br/>engine/trainer.py"]
    end
    
    subgraph "Setup_Phase"
        TrainEntry["train(): Main entry point"]
        SetupModel["setup_model(): Load/Create model"]
        BuildOpt["build_optimizer(): Init optimizer"]
        GetLoader["get_dataloader(): Init data"]
    end
    
    subgraph "Training_Loop"
        DoTrain["_do_train(): Orchestration"]
        EpochLoop["for epoch in epochs"]
        BatchLoop["for batch in loader"]
        Forward["model(img): Forward pass"]
        Loss["criterion(preds, targets): Loss"]
        Step["optimizer.step(): Update weights"]
    end
    
    Init --> GetCfg
    GetCfg --> CheckResume
    CheckResume --> TrainEntry
    TrainEntry --> SetupModel
    SetupModel --> BuildOpt
    BuildOpt --> GetLoader
    GetLoader --> DoTrain
    DoTrain --> EpochLoop
    EpochLoop --> BatchLoop
    BatchLoop --> Forward
    Forward --> Loss
    Loss --> Step
    Step --> BatchLoop
```

**Key Workflow Stages**

1. **Initialization**: Load configuration and select device via `select_device()`. [ultralytics/engine/trainer.py:137-138]()
2. **Setup**: Build model, optimizer (including specialized `MuSGD`), and dataloaders. [ultralytics/engine/trainer.py:32-32](), [ultralytics/engine/trainer.py:114-115]()
3. **Training Loop**: Iterate through epochs, compute loss, and update weights using `autocast` for AMP. [ultralytics/utils/torch_utils.py:99-130](), [ultralytics/engine/trainer.py:72-121]()
4. **Checkpointing**: Automatic saving of `last.pt` and `best.pt` weights in the `weights` directory. [ultralytics/engine/trainer.py:150-153]()

**Sources:** [ultralytics/engine/trainer.py:72-176](), [ultralytics/utils/torch_utils.py:146-180]()

## Key Training Features

### Multi-GPU and Distributed Training (DDP)

The training system supports Distributed Data Parallel (DDP) for multi-GPU scaling. When multiple GPUs are specified, the system handles process synchronization using `torch.distributed`. [ultralytics/engine/trainer.py:24-24](), [ultralytics/utils/torch_utils.py:72-82]()

### Automatic Mixed Precision (AMP)

AMP reduces memory footprint and increases speed by using FP16/BF16 precision. The system uses the `autocast` utility to handle precision scaling automatically across different PyTorch versions and backends (CUDA, NPU, MPS). [ultralytics/utils/torch_utils.py:99-130](), [ultralytics/engine/trainer.py:92-93]()

### Checkpointing and Resume

Training can be resumed from a checkpoint, restoring the model weights and training state. The `check_resume` method handles logic for identifying the latest checkpoint and reloading parameters. [ultralytics/engine/trainer.py:136-136](), [ultralytics/utils/files.py:49-49]()

**Sources:** [ultralytics/engine/trainer.py:123-176](), [ultralytics/utils/torch_utils.py:72-130]()

## Integration with Other Systems

### Callback System

The callback system provides event hooks throughout the training lifecycle (e.g., `on_train_start`, `on_train_batch_end`). These are used for logging to platforms like TensorBoard, Weights & Biases, and the Ultralytics HUB. [ultralytics/engine/trainer.py:167-168](), [ultralytics/engine/model.py:109-109]()

### Validation and Metrics

The trainer integrates with task-specific validators to compute metrics like mAP50-95. Validation typically occurs at the end of each epoch to track model performance and determine "best" weights. [ultralytics/engine/trainer.py:111-111](), [ultralytics/engine/trainer.py:140-141]()

**Sources:** [ultralytics/engine/trainer.py:72-176](), [ultralytics/engine/model.py:31-81]()

---

