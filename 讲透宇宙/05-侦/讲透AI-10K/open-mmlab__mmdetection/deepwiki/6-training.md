<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 6 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/large_image.jpg](demo/large_image.jpg)
- [demo/large_image_demo.py](demo/large_image_demo.py)
- [mmdet/models/detectors/faster_rcnn.py](mmdet/models/detectors/faster_rcnn.py)
- [mmdet/models/detectors/mask_rcnn.py](mmdet/models/detectors/mask_rcnn.py)
- [mmdet/utils/__init__.py](mmdet/utils/__init__.py)
- [mmdet/utils/large_image.py](mmdet/utils/large_image.py)
- [mmdet/utils/misc.py](mmdet/utils/misc.py)
- [mmdet/utils/setup_env.py](mmdet/utils/setup_env.py)
- [tests/test_utils/test_setup_env.py](tests/test_utils/test_setup_env.py)
- [tools/test.py](tools/test.py)
- [tools/train.py](tools/train.py)

</details>



This page documents the training system in MMDetection, explaining how to train object detection models using the framework's tools and APIs. For information about inference and testing models, see [Inference](#7).

## Overview

MMDetection provides a comprehensive training system built on top of MMEngine's Runner framework. The training system handles model construction, dataset loading, optimization, and logging, allowing users to train various object detection models with minimal configuration.

```mermaid
flowchart TB
    subgraph "Training System"
        direction TB
        Config["Configuration File"] --> Runner["Runner"]
        Runner --> |"build"| Model["Detection Model"]
        Runner --> |"build"| Dataset["Dataset"]
        Runner --> |"build"| Optimizer["Optimizer"]
        Runner --> |"build"| Hooks["Hooks"]
        
        Dataset --> |"data batch"| Model
        Model --> |"forward"| Loss["Loss Calculation"]
        Loss --> |"backward"| Optimizer
        Optimizer --> |"update"| Model
        Hooks --> |"monitor"| Runner
    end
```

Sources: [tools/train.py:107-117]()

## Training Script

MMDetection provides a command-line script `tools/train.py` for training models. The script takes a configuration file as input, builds the model, datasets, and optimizer, then starts the training process.

### Basic Usage

```bash
python tools/train.py ${CONFIG_FILE} [optional arguments]
```

### Command-line Arguments

| Argument | Description |
|----------|-------------|
| `config` | Path to the configuration file (required) |
| `--work-dir` | Directory to save logs and models |
| `--amp` | Enable automatic mixed precision training |
| `--auto-scale-lr` | Automatically scale learning rate based on batch size |
| `--resume` | Resume training from a specific checkpoint or the latest one |
| `--cfg-options` | Override config options in format `key="value"` |
| `--launcher` | Job launcher type (`none`, `pytorch`, `slurm`, `mpi`) |
| `--local-rank` | Local rank for distributed training |

Sources: [tools/train.py:13-57]()

## Training Workflow

The training workflow in MMDetection follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "tools/train.py"
    participant Config as "Configuration"
    participant Runner as "MMEngine Runner"
    participant Model as "Detection Model"
    participant Dataset as "Dataset"
    
    User->>TrainScript: Call with config file
    TrainScript->>Config: Load config from file
    TrainScript->>Config: Apply overrides
    TrainScript->>Runner: Build Runner
    Runner->>Model: Build model
    Runner->>Dataset: Build datasets
    Runner->>Runner: Setup optimizer, hooks
    TrainScript->>Runner: runner.train()
    loop For each epoch
        Runner->>Dataset: Get batch
        Runner->>Model: Forward pass
        Model->>Model: Calculate loss
        Runner->>Model: Backward pass
        Runner->>Model: Update parameters
        Runner->>Runner: Execute hooks
    end
```

Sources: [tools/train.py:60-121]()

## Configuration System

Training in MMDetection is controlled by configuration files. These files define the model architecture, dataset settings, optimization parameters, and training schedules.

### Key Configuration Components for Training

| Component | Description |
|-----------|-------------|
| `model` | Model architecture definition (backbone, neck, head) |
| `train_dataloader` | Configuration for the training data loader |
| `val_dataloader` | Configuration for the validation data loader (optional) |
| `test_dataloader` | Configuration for the test data loader (optional) |
| `train_cfg` | Training-specific configuration (e.g., proposal settings) |
| `optim_wrapper` | Optimizer configuration (type, learning rate, weight decay) |
| `param_scheduler` | Learning rate scheduler configuration |
| `train_cfg` | Model-specific training configuration |
| `default_hooks` | Default hooks for training (checkpoint, logger, etc.) |
| `custom_hooks` | User-defined hooks for training |
| `work_dir` | Directory to save logs and models |

Example configuration structure:

```python
# Model configuration
model = dict(
    type='FasterRCNN',
    backbone=dict(type='ResNet', ...),
    neck=dict(type='FPN', ...),
    rpn_head=dict(...),
    roi_head=dict(...),
    train_cfg=dict(...),
    test_cfg=dict(...)
)

# Dataset configuration
train_dataloader = dict(
    batch_size=2,
    dataset=dict(
        type='CocoDataset',
        ...
    ),
    ...
)

# Optimizer configuration
optim_wrapper = dict(
    type='OptimWrapper',
    optimizer=dict(type='SGD', lr=0.02, momentum=0.9, weight_decay=0.0001)
)

# Learning rate scheduler
param_scheduler = [
    dict(type='LinearLR', ...),
    dict(type='MultiStepLR', ...)
]

# Training settings
train_cfg = dict(
    type='EpochBasedTrainLoop',
    max_epochs=12,
    val_interval=1
)

# Logging and checkpoints
default_hooks = dict(
    timer=dict(type='IterTimerHook'),
    logger=dict(type='LoggerHook', interval=50),
    checkpoint=dict(type='CheckpointHook', interval=1)
)
```

Sources: [tools/train.py:67-71]()

## Advanced Training Options

### Automatic Mixed Precision Training

MMDetection supports automatic mixed precision (AMP) training to reduce memory usage and accelerate training. Enable it using the `--amp` flag:

```bash
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --amp
```

This modifies the optimizer wrapper in the config:

```python
# Original
optim_wrapper = dict(type='OptimWrapper', ...)

# With AMP
optim_wrapper = dict(type='AmpOptimWrapper', loss_scale='dynamic', ...)
```

Sources: [tools/train.py:82-85]()

### Resuming Training

MMDetection allows resuming training from a checkpoint:

```bash
# Resume from the latest checkpoint in the work directory
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --resume

# Resume from a specific checkpoint
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --resume checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth
```

Sources: [tools/train.py:99-105]()

### Automatic Learning Rate Scaling

Learning rates can be automatically scaled according to the batch size:

```bash
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --auto-scale-lr
```

For this to work, the configuration must include:

```python
auto_scale_lr = dict(
    enable=True,
    base_batch_size=16
)
```

Sources: [tools/train.py:87-97]()

## Multi-GPU and Distributed Training

MMDetection supports distributed training on multiple GPUs and machines. This is achieved by specifying the `--launcher` argument and setting the appropriate environment variables.

### Training with Multiple GPUs

```bash
# Using PyTorch's distributed launcher
python -m torch.distributed.launch --nproc_per_node=8 tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --launcher pytorch
```

### Training with Slurm

```bash
# Using Slurm for cluster distribution
srun -p your_partition --gres=gpu:8 --ntasks=8 python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --launcher slurm
```

Sources: [tools/train.py:44-55]()

## Environment Setup for Training

Before training, MMDetection automatically sets up the environment for optimal performance:

1. Sets up cache size limits for PyTorch compiler (dynamo) when using PyTorch 2.0+
2. Configures multi-processing settings (start method, OpenCV threads, OMP/MKL threads)
3. Registers all modules to ensure they are available during training

```mermaid
flowchart TD
    subgraph "Environment Setup"
        direction TB
        SetupCache["setup_cache_size_limit_of_dynamo()"] --> SetupMP["setup_multi_processes()"]
        SetupMP --> RegisterModules["register_all_modules()"]
        
        SetupMP --> MP["MP Start Method"] 
        SetupMP --> OpenCV["OpenCV Threads"]
        SetupMP --> OMP["OMP Threads"]
        SetupMP --> MKL["MKL Threads"]
        
        RegisterModules --> Datasets["mmdet.datasets"]
        RegisterModules --> Models["mmdet.models"]
        RegisterModules --> Evaluation["mmdet.evaluation"]
    end
```

Sources: [mmdet/utils/setup_env.py:15-118](), [tools/train.py:65]()

## Hooks in Training

Hooks are essential components in the MMDetection training system. They are executed at specific points during training to perform operations like logging, checkpointing, and evaluation.

### Default Hooks

| Hook | Purpose |
|------|---------|
| `CheckpointHook` | Save model checkpoints periodically |
| `LoggerHook` | Log training information (losses, metrics) |
| `IterTimerHook` | Track time spent on each iteration |
| `DistSamplerSeedHook` | Set random seed for distributed samplers |
| `ParamSchedulerHook` | Update parameters like learning rate according to schedule |
| `EvalHook` | Evaluate model performance periodically |

Sources: [tools/train.py:114-116]()

## Customizing the Training Process

Users can customize the training process by:

1. Creating a custom configuration file
2. Overriding config options with command-line arguments
3. Implementing custom hooks for specific behaviors
4. Defining custom optimization strategies
5. Creating custom data pipelines

For example, to override configuration options on the command line:

```bash
python tools/train.py configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py --cfg-options model.backbone.depth=101 optim_wrapper.optimizer.lr=0.01
```

Sources: [tools/train.py:34-43](), [tools/train.py:70-71]()

---

