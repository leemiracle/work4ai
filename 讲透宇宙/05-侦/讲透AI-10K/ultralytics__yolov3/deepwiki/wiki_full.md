# Page: YOLOv3 Overview

# YOLOv3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [classify/tutorial.ipynb](classify/tutorial.ipynb)
- [segment/tutorial.ipynb](segment/tutorial.ipynb)
- [tutorial.ipynb](tutorial.ipynb)

</details>



This document provides a technical overview of the YOLOv3 implementation in the Ultralytics repository. It covers the fundamental architecture, key components, workflows, and basic usage of the YOLOv3 object detection system. For more specific information about training configurations, see [Training System](#2), inference details, see [Inference and Detection](#3), or model architecture specifics, see [Model Architecture](#4).

## 1. Introduction to YOLOv3

YOLOv3 (You Only Look Once, version 3) is a real-time object detection system implemented in PyTorch by Ultralytics. This implementation builds on the original YOLOv3 architecture with enhancements for improved performance and usability. The core principle of YOLO models is single-stage detection, where object localization and classification are performed simultaneously in a single forward pass of the network.

Key improvements in YOLOv3 compared to previous YOLO versions:
- Enhanced small object detection
- Multi-scale predictions for better scale invariance
- Logistic classifiers for multi-label classification
- Deeper feature extraction network (Darknet-53)

Sources: [README.md:229-237]()

## 2. Repository Structure and Components

The YOLOv3 repository is organized into several key components that work together to enable training, validation, and inference workflows.

```mermaid
graph TD
    subgraph "Core Components"
        train["train.py<br>Training System"]
        detect["detect.py<br>Inference System"]
        val["val.py<br>Validation System"]
        models["models/yolo.py<br>Model Definitions"]
        export["export.py<br>Model Export"]
    end

    subgraph "Utilities"
        datasets["utils/datasets.py<br>Data Loading"]
        general["utils/general.py<br>General Utilities"]
        torch_utils["utils/torch_utils.py<br>PyTorch Helpers"]
        metrics["utils/metrics.py<br>Evaluation Metrics"]
        augment["utils/augmentations.py<br>Data Augmentation"]
    end

    subgraph "Extensions"
        segment["segment/*<br>Segmentation"]
        classify["classify/*<br>Classification"]
        hub["hubconf.py<br>PyTorch Hub"]
    end

    train --> datasets
    train --> models
    train --> general
    train --> torch_utils
    train --> augment
    train --> metrics
    
    detect --> datasets
    detect --> models
    detect --> general
    detect --> torch_utils
    
    val --> datasets
    val --> models
    val --> metrics
    val --> general
    
    export --> models
    export --> general
    
    segment --> models
    classify --> models
    hub --> models
```

Sources: [README.md:47-83]()

## 3. Model Architecture

YOLOv3's architecture is divided into three main components: backbone, neck, and head.

```mermaid
graph TD
    input["Input Image<br>3 channels"]
    
    subgraph "Backbone (Darknet-53)"
        conv1["Conv<br>3×3, 32 filters"]
        conv2["Conv<br>3×3, 64 filters/2"]
        res1["Residual Blocks<br>1× Bottleneck"]
        conv3["Conv<br>3×3, 128 filters/2"]
        res2["Residual Blocks<br>2× Bottleneck"]
        conv4["Conv<br>3×3, 256 filters/2"]
        res3["Residual Blocks<br>8× Bottleneck"]
        conv5["Conv<br>3×3, 512 filters/2"]
        res4["Residual Blocks<br>8× Bottleneck"]
        conv6["Conv<br>3×3, 1024 filters/2"]
        res5["Residual Blocks<br>4× Bottleneck"]
        spp["SPP Module<br>(YOLOv3-SPP only)"]
    end
    
    subgraph "Neck (FPN)"
        route1["Feature Map<br>Scale 1 (Large)"]
        route2["Feature Map<br>Scale 2 (Medium)"]
        route3["Feature Map<br>Scale 3 (Small)"]
        upsample1["Upsample"]
        upsample2["Upsample"]
        fpn_conv1["FPN Convolutions"]
        fpn_conv2["FPN Convolutions"]
    end
    
    subgraph "Head (Detection)"
        detect["Detect Layer<br>models.yolo.Detect"]
        anchor1["Anchors Scale 1<br>3 anchor boxes"]
        anchor2["Anchors Scale 2<br>3 anchor boxes"]
        anchor3["Anchors Scale 3<br>3 anchor boxes"]
        output["Detection Output<br>(x, y, w, h, conf, cls)"]
    end
    
    input --> conv1
    conv1 --> conv2
    conv2 --> res1
    res1 --> conv3
    conv3 --> res2
    res2 --> conv4
    conv4 --> res3
    res3 --> conv5
    conv5 --> res4
    res4 --> conv6
    conv6 --> res5
    res5 --> route3
    
    route3 --> fpn_conv1
    fpn_conv1 --> upsample1
    upsample1 --> |"Concatenate"| route2
    route2 --> fpn_conv2
    fpn_conv2 --> upsample2
    upsample2 --> |"Concatenate"| route1
    
    route1 --> anchor1
    route2 --> anchor2
    route3 --> anchor3
    
    anchor1 --> detect
    anchor2 --> detect
    anchor3 --> detect
    
    detect --> output
    
    %% Optional SPP module in YOLOv3-SPP
    res5 -.-> spp
    spp -.-> route3
```

YOLOv3 variants available in this implementation:
- **YOLOv3**: Standard implementation with Darknet-53 backbone
- **YOLOv3-SPP**: Enhanced with Spatial Pyramid Pooling module
- **YOLOv3-tiny**: Lightweight version with fewer layers

Each variant is defined by configuration files in the repository:
- Standard: `models/yolov3.yaml`
- SPP: `models/yolov3-spp.yaml`
- Tiny: `models/yolov3-tiny.yaml`

The key advantages of YOLOv3 architecture:
1. **Multi-scale detection**: Three detection scales for objects of different sizes
2. **Feature pyramid**: Feature maps at different resolutions are combined
3. **Residual connections**: Deeper network with skip connections for better gradient flow
4. **Anchor-based detection**: Predefined anchor boxes optimize detection of common object shapes

Sources: [README.md:229-237]()

## 4. Training and Inference Workflows

### 4.1 Training Workflow

```mermaid
flowchart TD
    subgraph "Data Preparation"
        config["Dataset Config<br>*.yaml"]
        data_load["utils.datasets.create_dataloader"]
        mosaic["Mosaic Augmentation<br>utils.augmentations"]
        cache["Image Caching<br>*.cache"]
    end

    subgraph "Model Setup"
        model_cfg["Model Config<br>models/yolov3*.yaml"]
        weights["Pre-trained Weights<br>*.pt file"]
        create["Create Model<br>models.yolo.Model"]
        initialize["Initialize Weights<br>models.common.initialize_weights"]
    end

    subgraph "Training Loop"
        forward["Forward Pass<br>model.forward()"]
        loss["Loss Calculation<br>models.yolo.ComputeLoss"]
        backward["Backward Pass<br>loss.backward()"]
        optimize["Optimizer Step<br>optimizer.step()"]
        ema["EMA Update<br>ema.update()"]
    end

    subgraph "Validation"
        val["Validation<br>val.py"]
        metrics["Calculate Metrics<br>utils.metrics"]
        save["Save Best Model<br>ckpt.pt"]
    end

    config --> data_load
    data_load --> mosaic
    data_load --> cache
    
    model_cfg --> create
    weights --> create
    create --> initialize
    
    data_load --> forward
    initialize --> forward
    forward --> loss
    loss --> backward
    backward --> optimize
    optimize --> ema
    ema --> forward
    
    ema -.-> val
    val --> metrics
    metrics --> save
```

### 4.2 Inference Workflow

```mermaid
flowchart LR
    subgraph "Model Loading"
        weights["Model Weights<br>*.pt file"]
        loading["Model Loading<br>torch.load()"]
        model["Initialized Model<br>models.yolo.Model"]
    end

    subgraph "Preprocessing"
        source["Input Source<br>(image, video, stream)"]
        resize["Resize<br>letterbox()"]
        transform["Normalize<br>img/255"]
    end

    subgraph "Inference"
        forward["Forward Pass<br>model(img)"]
        nms["Non-Maximum Suppression<br>utils.general.non_max_suppression"]
        scale["Rescale Coordinates<br>scale_coords()"]
    end

    subgraph "Output"
        visualize["Visualize Results<br>utils.plots"]
        save["Save Results<br>*.jpg, *.txt"]
        stream["Stream Results<br>(if video)"]
    end

    weights --> loading
    loading --> model
    
    source --> resize
    resize --> transform
    transform --> forward
    
    model --> forward
    forward --> nms
    nms --> scale
    
    scale --> visualize
    scale --> save
    scale --> stream
```

Sources: [README.md:91-147](), [tutorial.ipynb:102-128]()

## 5. Basic Usage

### 5.1 Installation

```bash
# Clone repository
git clone https://github.com/ultralytics/yolov3

# Install dependencies
cd yolov3
pip install -r requirements.txt
```

Sources: [README.md:71-84]()

### 5.2 Inference with Pre-trained Models

```python
# Using PyTorch Hub
import torch
model = torch.hub.load('ultralytics/yolov3', 'yolov3')  # or 'yolov3-spp', 'yolov3-tiny'
results = model('https://ultralytics.com/images/zidane.jpg')
results.print()  # Print results
results.show()   # Display results
results.save()   # Save results to runs/detect/exp
```

Command-line inference:

```bash
# Image inference
python detect.py --weights yolov3.pt --source img.jpg

# Video inference
python detect.py --weights yolov3-spp.pt --source video.mp4

# Webcam inference
python detect.py --weights yolov3-tiny.pt --source 0
```

Sources: [README.md:89-147](), [tutorial.ipynb:102-146]()

### 5.3 Training

```bash
# Train YOLOv3 on COCO dataset
python train.py --data coco.yaml --weights '' --cfg yolov3.yaml --epochs 300

# Train YOLOv3-tiny on custom dataset
python train.py --data custom.yaml --weights yolov3-tiny.pt --cfg yolov3-tiny.yaml
```

Sources: [README.md:154-166](), [tutorial.ipynb:271-340]()

### 5.4 Validation

```bash
# Validate YOLOv3 on COCO
python val.py --weights yolov3.pt --data coco.yaml
```

Sources: [README.md:152-169](), [tutorial.ipynb:181-208]()

## 6. Model Variants

YOLOv3 comes in several variants, each optimized for different use cases:

| Variant | Description | Config File | Size | Speed | Accuracy |
|---------|-------------|-------------|------|-------|----------|
| YOLOv3  | Standard implementation | yolov3.yaml | 236MB | Medium | Higher |
| YOLOv3-SPP | With Spatial Pyramid Pooling | yolov3-spp.yaml | 240MB | Medium | Highest |
| YOLOv3-tiny | Lightweight version | yolov3-tiny.yaml | 34MB | Fastest | Lower |

Sources: [README.md:229-237]()

## 7. Extensions

The codebase includes extensions beyond basic object detection:

1. **Segmentation**: Instance segmentation capabilities in the `segment/` directory
2. **Classification**: Image classification in the `classify/` directory
3. **Export**: Model export to various formats (ONNX, TensorRT, etc.) via `export.py`

For more details on these extensions, see [Extensions](#5) in the wiki.

Sources: [README.md:66-67](), [segment/tutorial.ipynb:102-152](), [classify/tutorial.ipynb:102-152]()

## 8. Summary

The Ultralytics YOLOv3 implementation provides a complete framework for object detection with multiple model variants, comprehensive utilities, and optimized workflows. The system balances speed and accuracy while maintaining compatibility with the broader PyTorch ecosystem.

For detailed information on specific aspects of YOLOv3, refer to the other wiki pages covering training, inference, architecture, and extensions.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)
- [utils/autoanchor.py](utils/autoanchor.py)
- [utils/loggers/wandb/wandb_utils.py](utils/loggers/wandb/wandb_utils.py)
- [utils/metrics.py](utils/metrics.py)
- [utils/plots.py](utils/plots.py)
- [utils/segment/general.py](utils/segment/general.py)
- [utils/torch_utils.py](utils/torch_utils.py)
- [utils/triton.py](utils/triton.py)

</details>



The YOLOv3 Training System is responsible for training object detection models using the YOLOv3 architecture. It handles the entire training lifecycle from data loading and preparation to model initialization, training loop execution, validation, and checkpoint saving. This document explains the training pipeline architecture, key components, and workflow of the YOLOv3 training system.

For information about configuring training parameters, see [Training Configuration](#2.1). For details on data loading and augmentation, see [Data Loading and Augmentation](#2.2).

## Training System Architecture

The YOLOv3 training system consists of several interconnected components that work together to train object detection models effectively.

```mermaid
flowchart TD
    subgraph "Training System"
        train_fn["train() Function"]
        args["Command Line Arguments"]
        train_loop["Training Loop"]
        val["Validation Process"]
        logging["Metrics & Logging"]
        ckpt["Checkpoint Management"]
    end

    subgraph "Core Dependencies"
        model["YOLOv3 Model"]
        loss["Loss Computation"]
        optimizer["Optimizer"]
        scheduler["LR Scheduler"]
        ema["EMA Model"]
        early_stop["Early Stopping"]
    end

    subgraph "Data Pipeline"
        dataloader["DataLoader"]
        augmentation["Augmentations"]
        cache["Caching System"]
    end

    args --> train_fn
    train_fn --> dataloader
    train_fn --> model
    train_fn --> optimizer
    train_fn --> scheduler
    train_fn --> ema
    train_fn --> early_stop
    train_fn --> train_loop
    
    dataloader --> augmentation
    dataloader --> cache
    
    train_loop --> loss
    train_loop --> val
    train_loop --> logging
    train_loop --> ckpt
    
    val --> logging
    
    model --> loss
```

Sources:
- [train.py:102-543]()
- [utils/torch_utils.py:351-381]()
- [utils/torch_utils.py:424-451]()
- [utils/torch_utils.py:454-484]()

## Training Pipeline Flow

The training pipeline follows a sequence of operations from initialization to completion:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant Train as "train() Function"
    participant Data as "DataLoader"
    participant Model as "YOLOv3 Model"
    participant Loop as "Training Loop"
    participant Valid as "Validation"
    participant Save as "Checkpoints"
    
    CLI->>Train: Parse arguments
    Train->>Train: Setup hyperparameters
    Train->>Train: Configure directories
    
    Train->>Data: Create train dataloader
    Data->>Train: Return loader & dataset
    
    alt Pretrained
        Train->>Model: Load pretrained weights
    else From Scratch
        Train->>Model: Initialize new model
    end
    
    Train->>Model: Configure model (freeze/unfreeze)
    Train->>Train: Setup optimizer & scheduler
    Train->>Train: Initialize EMA model
    
    loop For each epoch
        Train->>Loop: Begin epoch
        loop For each batch
            Loop->>Loop: Load batch
            Loop->>Loop: Forward pass
            Loop->>Loop: Calculate loss
            Loop->>Loop: Backward pass
            Loop->>Loop: Optimizer step
            Loop->>Loop: Update EMA
        end
        
        alt Validation epoch
            Loop->>Valid: Run validation
            Valid->>Loop: Return metrics
        end
        
        Loop->>Save: Save checkpoint if best
    end
    
    Train->>Save: Final model saving
    Train->>Train: Return results
```

Sources:
- [train.py:102-543]()
- [train.py:367-513]()

## Key Components

### 1. Training Function

The `train()` function in [train.py:102-543]() serves as the core entry point to the training system. It performs the following tasks:

- Sets up training environment and directories
- Initializes hyperparameters
- Loads dataset and creates dataloaders
- Initializes or loads model
- Configures optimizers and learning rate schedulers
- Manages the training loop
- Handles validation and checkpoint saving

### 2. Model Initialization

Models can be initialized in two ways:

1. **From pretrained weights**:
   ```
   model = Model(cfg or ckpt["model"].yaml, ch=3, nc=nc, anchors=hyp.get("anchors")).to(device)
   csd = ckpt["model"].float().state_dict()
   model.load_state_dict(csd, strict=False)
   ```

2. **From scratch**:
   ```
   model = Model(cfg, ch=3, nc=nc, anchors=hyp.get("anchors")).to(device)
   ```

Sources:
- [train.py:211-225]()

### 3. Optimizer and Learning Rate Scheduler

The training system uses the `smart_optimizer` function to create optimizers with different parameter groups for weight decay and no-decay parameters:

1. **Optimizer Creation**:
   ```python
   optimizer = smart_optimizer(model, opt.optimizer, hyp["lr0"], hyp["momentum"], hyp["weight_decay"])
   ```

2. **Learning Rate Scheduler**:
   - One-cycle scheduler if `cos_lr` is enabled
   - Default: linear decay from initial LR to final LR

Sources:
- [train.py:246-261]()
- [utils/torch_utils.py:351-381]()

### 4. Exponential Moving Average (EMA)

The `ModelEMA` class maintains a shadow copy of the model with exponentially moving averaged weights, which often produces better validation results:

```mermaid
flowchart LR
    subgraph "Training"
        model["Model"]
        update["Training Update"]
    end
    
    subgraph "EMA Process"
        ema["EMA Model"]
        decay["Decay Factor"]
    end
    
    model -->|"Weights"|update
    update -->|"Updated Weights"|model
    model -->|"Copy weights with\ndecay factor"|ema
```

Sources:
- [train.py:264]()
- [utils/torch_utils.py:454-484]()

### 5. Training Loop

The training loop iterates through epochs and batches, executing the following steps:

1. **Batch Processing**:
   - Load batch of images and targets
   - Transfer to device
   - Normalize images

2. **Forward & Backward Pass**:
   - Model prediction
   - Loss computation
   - Backward pass to calculate gradients

3. **Optimization**:
   - Apply gradient scaling for mixed precision training
   - Clip gradients to prevent explosion
   - Optimizer step
   - EMA update

4. **Logging**:
   - Update mean losses
   - Display progress metrics
   - Call callbacks for monitoring

Sources:
- [train.py:367-447]()

### 6. Validation Process

At specific intervals (typically end of epochs), the model is validated against a validation dataset:

1. **Validation Function Call**:
   ```python
   results, maps, _ = validate.run(
       data_dict,
       batch_size=batch_size // WORLD_SIZE * 2,
       imgsz=imgsz,
       half=amp,
       model=ema.ema,  # Use EMA model for validation
       single_cls=single_cls,
       dataloader=val_loader,
       save_dir=save_dir,
       plots=False,
       callbacks=callbacks,
       compute_loss=compute_loss,
   )
   ```

2. **Model Fitness Calculation**:
   ```python
   fi = fitness(np.array(results).reshape(1, -1))  # weighted combination of [P, R, mAP@.5, mAP@.5:.95]
   ```

Sources:
- [train.py:458-475]()
- [utils/metrics.py:15-18]()

### 7. Checkpoint Management

The training system saves checkpoints at different points:

- **Last checkpoint**: Saved at every epoch
- **Best checkpoint**: Saved when fitness improves
- **Periodic checkpoints**: Saved at specified intervals

Each checkpoint contains:
- Model state
- EMA model state
- Optimizer state
- Training configuration
- Epoch information
- Best fitness value

Sources:
- [train.py:481-502]()

## Distributed Training Support

The YOLOv3 training system supports both single-GPU and multi-GPU training:

```mermaid
flowchart TD
    start["Start Training"]
    check_rank{"Check RANK"}
    
    subgraph "Single-GPU (RANK=-1)"
        single["Standard Training Loop"]
        dp["Optional DataParallel"]
    end
    
    subgraph "Multi-GPU (RANK>=0)"
        ddp["DistributedDataParallel"]
        sync["SyncBatchNorm"]
        dist_sampler["DistributedSampler"]
    end
    
    start --> check_rank
    check_rank -->|"RANK=-1"| single
    check_rank -->|"RANK>=0"| ddp
    
    single -->|"Multiple GPUs\navailable"| dp
    
    ddp --> sync
    ddp --> dist_sampler
```

Key components for distributed training:

1. **DDP Initialization**:
   ```python
   if cuda and RANK != -1:
       model = smart_DDP(model)
   ```

2. **DP Fallback**:
   ```python
   if cuda and RANK == -1 and torch.cuda.device_count() > 1:
       model = torch.nn.DataParallel(model)
   ```

3. **Synchronization**:
   ```python
   if opt.sync_bn and cuda and RANK != -1:
       model = torch.nn.SyncBatchNorm.convert_sync_batchnorm(model).to(device)
   ```

Sources:
- [train.py:274-336]()
- [utils/torch_utils.py:57-70]()

## Early Stopping Mechanism

To prevent overfitting and wasted computational resources, the training system uses early stopping:

```mermaid
flowchart TD
    epoch["New Epoch"]
    eval["Evaluate Fitness"]
    check_best{"Improved\nBest Fitness?"}
    update["Update Best\nFitness & Epoch"]
    check_patience{"No Improvement for\npatience epochs?"}
    continue["Continue Training"]
    stop["Stop Training"]
    
    epoch --> eval
    eval --> check_best
    check_best -->|"Yes"| update
    check_best -->|"No"| check_patience
    update --> continue
    check_patience -->|"No"| continue
    check_patience -->|"Yes"| stop
```

The `EarlyStopping` class tracks:
- Best fitness value and corresponding epoch
- Patience threshold (number of epochs without improvement)
- Whether to stop training

Sources:
- [train.py:358]()
- [train.py:474-511]()
- [utils/torch_utils.py:424-451]()

## Logging and Monitoring

The training system integrates with various logging frameworks to track metrics and visualize progress:

1. **Terminal Output**:
   - Per-batch progress with loss values and metrics
   - End-of-epoch summaries

2. **TensorBoard**:
   - Loss graphs
   - Learning rate curves
   - Metric trends

3. **Weights & Biases**:
   - Experiment tracking
   - Model artifacts
   - Media logging

4. **Other integrations**:
   - ClearML
   - Comet ML

Sources:
- [train.py:189]()
- [train.py:437-444]()
- [utils/loggers/wandb/wandb_utils.py:33-196]()

## Training Hyperparameters

Key hyperparameters in the training system include:

| Category | Parameter | Description |
|----------|-----------|-------------|
| **Learning Rate** | `lr0` | Initial learning rate |
| | `lrf` | Final learning rate factor |
| | `warmup_epochs` | Epochs with learning rate warmup |
| | `warmup_momentum` | Initial momentum during warmup |
| **Regularization** | `weight_decay` | Weight decay factor |
| | `label_smoothing` | Label smoothing epsilon |
| **Loss Weights** | `box` | Box loss gain |
| | `cls` | Class loss gain |
| | `obj` | Object loss gain |
| **Augmentation** | `hsv_h` | HSV-Hue augmentation |
| | `hsv_s` | HSV-Saturation augmentation |
| | `hsv_v` | HSV-Value augmentation |
| | `degrees` | Image rotation |
| | `translate` | Image translation |
| | `scale` | Image scale augmentation |
| | `mosaic` | Mosaic augmentation probability |
| | `mixup` | Mixup augmentation probability |

Sources:
- [train.py:174-178]()
- [train.py:706-736]()

## Conclusion

The YOLOv3 Training System provides a comprehensive framework for training object detection models with features like:

1. Flexible model initialization (from scratch or pretrained)
2. Optimized training loop with mixed precision support
3. Distributed training across multiple GPUs
4. Extensive augmentation and regularization options
5. Robust checkpoint management
6. Early stopping to prevent overfitting
7. Integration with popular monitoring tools

This architecture enables efficient training of YOLOv3 models for a wide range of object detection tasks.

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [models/yolov3-spp.yaml](models/yolov3-spp.yaml)
- [models/yolov3-tiny.yaml](models/yolov3-tiny.yaml)
- [models/yolov3.yaml](models/yolov3.yaml)
- [requirements.txt](requirements.txt)
- [train.py](train.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/general.py](utils/general.py)

</details>



## Purpose and Overview

This document details the configuration options, hyperparameters, and command-line arguments used for training YOLOv3 models. It explains how to customize the training process to achieve optimal performance for specific datasets and use cases.

For information about the data loading and augmentation pipeline, see [Data Loading and Augmentation](#2.2).

## Command-Line Arguments

YOLOv3 training is primarily configured through command-line arguments passed to `train.py`. These arguments control model selection, dataset configuration, training schedule, hardware utilization, and output handling.

```mermaid
flowchart LR
    subgraph "Configuration Sources"
        cmd["Command Line\nArguments"]
        hyp["Hyperparameter\nYAML"]
        data["Dataset\nYAML"]
        model["Model\nYAML"]
    end

    subgraph "Argument Parser"
        parser["parse_opt()\nFunction"]
        opt["Options\nNamespace"]
    end

    subgraph "Training Function"
        train_fn["train()\nFunction"]
        resources["Hardware\nResources"]
        callbacks["Callbacks\nSystem"]
    end

    cmd --> parser
    parser --> opt
    opt --> train_fn
    hyp --> train_fn
    data --> train_fn
    model --> train_fn
    resources --> train_fn
    callbacks --> train_fn
```

Sources: [train.py:546-613](), [train.py:571-605]()

### Key Command-Line Arguments

The following table lists the most important command-line arguments for training YOLOv3 models:

| Argument | Default | Description |
|----------|---------|-------------|
| `--weights` | `yolov3-tiny.pt` | Path to initial weights (empty string for training from scratch) |
| `--cfg` | `""` | Model configuration file path (e.g., `models/yolov3.yaml`) |
| `--data` | `data/coco128.yaml` | Dataset configuration file path |
| `--hyp` | `data/hyps/hyp.scratch-low.yaml` | Hyperparameters file path |
| `--epochs` | `100` | Number of training epochs |
| `--batch-size` | `16` | Training batch size (total across all GPUs) |
| `--imgsz` | `640` | Input image size for training and validation |
| `--rect` | `False` | Use rectangular training (preserves aspect ratio) |
| `--resume` | `False` | Resume training from last checkpoint |
| `--nosave` | `False` | Only save final checkpoint |
| `--noval` | `False` | Only validate on final epoch |
| `--device` | `""` | Device selection (e.g., `0` or `0,1,2,3` for GPUs) |
| `--multi-scale` | `False` | Vary image size ±50% during training |
| `--single-cls` | `False` | Train as single-class dataset |
| `--optimizer` | `SGD` | Optimizer selection (`SGD`, `Adam`, or `AdamW`) |
| `--sync-bn` | `False` | Use SyncBatchNorm for multi-GPU training |
| `--workers` | `8` | Maximum dataloader workers per GPU |
| `--project` | `runs/train` | Save to project/name directory |
| `--name` | `exp` | Experiment name |
| `--exist-ok` | `False` | Allow existing project/name directory |
| `--quad` | `False` | Use quad dataloader (multiples loss by 4) |
| `--cos-lr` | `False` | Use cosine learning rate scheduler |
| `--label-smoothing` | `0.0` | Label smoothing epsilon value |
| `--patience` | `100` | EarlyStopping patience (epochs without improvement) |
| `--freeze` | `[0]` | Freeze layers (backbone=10, first3=0 1 2) |
| `--save-period` | `-1` | Save checkpoint every x epochs (disabled if < 1) |
| `--seed` | `0` | Global training seed for reproducibility |

Sources: [train.py:571-605]()

### Basic Usage Examples

Single-GPU training with pre-trained weights (recommended):
```bash
python train.py --data coco128.yaml --weights yolov3.pt --img 640
```

Training from scratch with a specific model configuration:
```bash
python train.py --data coco128.yaml --weights '' --cfg yolov3.yaml --img 640
```

Multi-GPU distributed training:
```bash
python -m torch.distributed.run --nproc_per_node 4 --master_port 1 train.py --data coco128.yaml --weights yolov3.pt --img 640 --device 0,1,2,3
```

Sources: [train.py:5-14](), [train.py:616-649]()

## Hyperparameter Configuration

Hyperparameters control the behavior of the training process and significantly impact model performance. YOLOv3 uses YAML files to define hyperparameters, which are loaded at the beginning of training.

```mermaid
flowchart TD
    subgraph "Hyperparameter File"
        hyp_file["YAML\nHyperparameter File"]
    end

    subgraph "Parameter Categories"
        optimizer_params["Optimizer Parameters
        - lr0
        - momentum
        - weight_decay"]
        lr_params["Learning Rate Parameters
        - lrf
        - warmup_epochs
        - warmup_momentum
        - warmup_bias_lr"]
        loss_params["Loss Function Parameters
        - box
        - cls
        - cls_pw
        - obj
        - obj_pw
        - iou_t
        - anchor_t"]
        aug_params["Augmentation Parameters
        - hsv_h
        - hsv_s
        - hsv_v
        - degrees
        - translate
        - scale
        - shear
        - perspective
        - flipud
        - fliplr
        - mosaic
        - mixup"]
    end

    subgraph "Training Process"
        train_fn["train() Function"]
        loss_compute["ComputeLoss Class"]
        scheduler["Learning Rate\nScheduler"]
        dataloader["DataLoader\n(Augmentations)"]
        optimizer["Optimizer"]
    end

    hyp_file --> optimizer_params & lr_params & loss_params & aug_params
    optimizer_params --> optimizer
    lr_params --> scheduler
    loss_params --> loss_compute
    aug_params --> dataloader
    optimizer & scheduler & loss_compute & dataloader --> train_fn
```

Sources: [train.py:173-179](), [train.py:704-736]()

### Key Hyperparameters

The hyperparameters are categorized into several groups:

#### Optimizer Hyperparameters

| Parameter | Default Range | Description |
|-----------|---------------|-------------|
| `lr0` | 0.00001-0.1 | Initial learning rate |
| `momentum` | 0.6-0.98 | Optimizer momentum |
| `weight_decay` | 0.0-0.001 | Weight decay for regularization |

#### Learning Rate Schedule

| Parameter | Default Range | Description |
|-----------|---------------|-------------|
| `lrf` | 0.01-1.0 | Final OneCycleLR learning rate (lr0 * lrf) |
| `warmup_epochs` | 0.0-5.0 | Warmup epochs (can be fractional) |
| `warmup_momentum` | 0.0-0.95 | Initial momentum during warmup |
| `warmup_bias_lr` | 0.0-0.2 | Initial bias learning rate during warmup |

#### Loss Function Parameters

| Parameter | Default Range | Description |
|-----------|---------------|-------------|
| `box` | 0.02-0.2 | Box loss gain |
| `cls` | 0.2-4.0 | Class loss gain |
| `cls_pw` | 0.5-2.0 | Class BCELoss positive weight |
| `obj` | 0.2-4.0 | Object loss gain (scaled with pixels) |
| `obj_pw` | 0.5-2.0 | Object BCELoss positive weight |
| `iou_t` | 0.1-0.7 | IoU training threshold |
| `anchor_t` | 2.0-8.0 | Anchor-multiple threshold |
| `anchors` | 2.0-10.0 | Anchors per output grid (0 to ignore) |
| `fl_gamma` | 0.0-2.0 | Focal loss gamma |

#### Data Augmentation Parameters

| Parameter | Default Range | Description |
|-----------|---------------|-------------|
| `hsv_h` | 0.0-0.1 | Image HSV-Hue augmentation |
| `hsv_s` | 0.0-0.9 | Image HSV-Saturation augmentation |
| `hsv_v` | 0.0-0.9 | Image HSV-Value augmentation |
| `degrees` | 0.0-45.0 | Image rotation (±degrees) |
| `translate` | 0.0-0.9 | Image translation (±fraction) |
| `scale` | 0.0-0.9 | Image scale (±gain) |
| `shear` | 0.0-10.0 | Image shear (±degrees) |
| `perspective` | 0.0-0.001 | Image perspective (±fraction) |
| `flipud` | 0.0-1.0 | Image flip up-down probability |
| `fliplr` | 0.0-1.0 | Image flip left-right probability |
| `mosaic` | 0.0-1.0 | Mosaic augmentation probability |
| `mixup` | 0.0-1.0 | Image mixup probability |
| `copy_paste` | 0.0-1.0 | Segment copy-paste probability |

Sources: [train.py:704-736]()

### Hyperparameter Loading

Hyperparameters are loaded from a YAML file and can be specified using the `--hyp` command-line argument. The system includes several predefined hyperparameter configurations, such as:

- `hyp.scratch-low.yaml`: Conservative hyperparameters for basic training
- `hyp.scratch-high.yaml`: Aggressive hyperparameters for advanced training

The hyperparameters are loaded and logged at the beginning of the training process:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Parser as "ArgumentParser"
    participant Main as "main()"
    participant Train as "train()"
    
    CLI->>Parser: pass arguments
    Parser->>Main: return opt
    Main->>Train: pass opt, hyp
    
    Train->>Train: if isinstance(hyp, str):
    Train->>Train: yaml.safe_load(hyp)
    Train->>Train: LOGGER.info(hyperparameters)
    Train->>Train: yaml_save(save_dir / "hyp.yaml", hyp)
    Train->>Train: apply hyperparameters
```

Sources: [train.py:173-179](), [train.py:103-151]()

## Model Configuration

YOLOv3 model architecture is defined using YAML configuration files. The repository includes several pre-defined model configurations:

### YOLOv3 Model Variants

1. **YOLOv3 Standard** (`models/yolov3.yaml`): The full-sized YOLOv3 model with Darknet53 backbone
2. **YOLOv3-SPP** (`models/yolov3-spp.yaml`): YOLOv3 with Spatial Pyramid Pooling for improved feature extraction
3. **YOLOv3-Tiny** (`models/yolov3-tiny.yaml`): A smaller, faster version with fewer parameters

```mermaid
flowchart LR
    subgraph "Model Selection"
        cfg["--cfg Argument"]
        weights["--weights Argument"]
    end
    
    subgraph "Model Creation"
        yaml["Model YAML Config"]
        ckpt["Pre-trained Weights"]
        model["Model Class"]
    end
    
    subgraph "Configuration Parameters"
        nc["nc: Number of Classes"]
        depth["depth_multiple: Model Depth"]
        width["width_multiple: Layer Width"]
        anchors["anchors: Anchor Boxes"]
        backbone["backbone: Feature Extraction"]
        head["head: Detection Layers"]
    end
    
    cfg --> yaml
    weights --> ckpt
    yaml --> model
    ckpt --> model
    
    yaml --> nc & depth & width & anchors & backbone & head
```

Sources: [train.py:211-225](), [models/yolov3.yaml:1-52](), [models/yolov3-tiny.yaml:1-42](), [models/yolov3-spp.yaml:1-52]()

### Model Configuration Parameters

Each model configuration contains the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `nc` | Number of classes to detect |
| `depth_multiple` | Model depth scale factor |
| `width_multiple` | Layer channel width scale factor |
| `anchors` | Anchor box dimensions for each detection scale |
| `backbone` | Feature extraction layers |
| `head` | Detection head layers |

Sources: [models/yolov3.yaml:3-10](), [models/yolov3-tiny.yaml:3-9](), [models/yolov3-spp.yaml:3-10]()

## Training Environment Configuration

The training environment can be configured in various ways, including device selection, distributed training setup, and optimization techniques.

```mermaid
flowchart TD
    subgraph "Hardware Configuration"
        device["Device Selection\n--device"]
        workers["Dataloader Workers\n--workers"]
        batch["Batch Size\n--batch-size"]
        amp["Automatic Mixed Precision"]
    end
    
    subgraph "Multi-GPU Setup"
        rank["Process Rank\nLOCAL_RANK"]
        world["World Size\nWORLD_SIZE"]
        ddp["Distributed Data Parallel"]
        syncbn["Sync BatchNorm\n--sync-bn"]
    end
    
    subgraph "Resource Optimization"
        autobatch["Auto Batch Size"]
        cache["Dataset Caching\n--cache"]
        seed["Random Seed\n--seed"]
    end
    
    device --> ddp
    rank & world --> ddp
    syncbn --> ddp
    workers --> cache
    batch --> autobatch
    seed --> train_process
    amp & autobatch & cache --> train_process
    ddp --> train_process
    
    train_process["Training Process"]
```

Sources: [train.py:226-244](), [train.py:616-649](), [train.py:687-697]()

### Device Configuration

YOLOv3 supports training on CPU, single GPU, or multiple GPUs:

- **CPU Training**: Use `--device cpu`
- **Single GPU**: Use `--device 0` (or another GPU index)
- **Multi-GPU**: Use `--device 0,1,2,3` (comma-separated GPU indices)

For multi-GPU training, the system supports Distributed Data Parallel (DDP) mode, which offers better performance than DataParallel:

```bash
python -m torch.distributed.run --nproc_per_node 4 --master_port 1 train.py --data coco128.yaml --weights yolov3.pt --device 0,1,2,3
```

Sources: [train.py:333-335](), [train.py:687-697]()

### Optimization Techniques

Several optimization techniques can be enabled to improve training speed and efficiency:

- **Automatic Mixed Precision**: Automatically activated when supported by hardware
- **Auto-batch Size**: When `--batch-size -1` is specified, the system calculates the optimal batch size
- **Dataset Caching**: Use `--cache ram` or `--cache disk` to cache dataset in memory or on disk
- **Sync BatchNorm**: Enable with `--sync-bn` for consistent batch normalization across GPUs
- **Multi-scale Training**: Enable with `--multi-scale` to vary image size during training

Sources: [train.py:226-244](), [train.py:242-244](), [train.py:405-411]()

## Advanced Configuration: Hyperparameter Evolution

YOLOv3 supports hyperparameter evolution to automatically find optimal hyperparameters. This is enabled with the `--evolve` flag, which runs multiple training iterations while mutating hyperparameters based on performance.

```mermaid
flowchart TD
    subgraph "Evolution Setup"
        evolve["--evolve Argument"]
        meta["Hyperparameter Metadata"]
        generations["Evolution Generations"]
    end
    
    subgraph "Evolution Process"
        init["Initialize Base Hyperparameters"]
        mutate["Mutate Hyperparameters"]
        train["Train Model"]
        evaluate["Evaluate Performance"]
        select["Select Best Performers"]
    end
    
    subgraph "Result Management"
        save_csv["Save to evolve.csv"]
        plot["Plot Evolution Results"]
        best_hyp["Best Hyperparameter Set"]
    end
    
    evolve --> init
    meta --> mutate
    init --> mutate
    mutate --> train
    train --> evaluate
    evaluate --> select
    select --> mutate
    
    select --> save_csv
    save_csv --> plot
    select --> best_hyp
    
    generations --> evolution_loop
    evolution_loop["Evolution Loop"]
    evolution_loop --> mutate
```

Sources: [train.py:703-812](), [train.py:774-782]()

### Evolution Parameters

Hyperparameter evolution modifies the following parameters within specified ranges:

| Category | Parameters |
|----------|------------|
| Optimizer | `lr0`, `lrf`, `momentum`, `weight_decay` |
| Learning Rate Schedule | `warmup_epochs`, `warmup_momentum`, `warmup_bias_lr` |
| Loss Function | `box`, `cls`, `cls_pw`, `obj`, `obj_pw`, `iou_t`, `anchor_t`, `fl_gamma` |
| Data Augmentation | `hsv_h`, `hsv_s`, `hsv_v`, `degrees`, `translate`, `scale`, `shear`, `perspective`, `flipud`, `fliplr`, `mosaic`, `mixup`, `copy_paste` |

During evolution, hyperparameters are mutated according to a probability distribution, and the best-performing parameter sets are selected for further mutation in subsequent generations.

Sources: [train.py:706-736](), [train.py:773-782]()

## Training Output and Monitoring

Training progress and results are saved to the directory specified by `--project` and `--name` arguments. The following outputs are generated:

- **Checkpoints**: `last.pt` (most recent), `best.pt` (best performance)
- **Hyperparameters**: `hyp.yaml` (used hyperparameters)
- **Options**: `opt.yaml` (command-line options)
- **Results**: Training and validation metrics
- **Logs**: Detailed training logs, including loss values and metrics

When loggers are configured, results can also be visualized in real-time through integration with:

- TensorBoard
- Weights & Biases
- ClearML
- Comet

Sources: [train.py:480-502](), [train.py:186-196]()

---

# Page: Data Loading and Augmentation

# Data Loading and Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detect.py](detect.py)
- [models/common.py](models/common.py)
- [models/experimental.py](models/experimental.py)
- [utils/activations.py](utils/activations.py)
- [utils/augmentations.py](utils/augmentations.py)
- [utils/callbacks.py](utils/callbacks.py)
- [utils/dataloaders.py](utils/dataloaders.py)
- [utils/loggers/__init__.py](utils/loggers/__init__.py)
- [utils/segment/augmentations.py](utils/segment/augmentations.py)

</details>



This document explains the data loading pipeline and augmentation techniques used in YOLOv3. These components are critical for efficiently loading training data and applying transformations that improve model generalization and performance. The page covers how data is loaded from various sources, cached for efficient training, and augmented through various image transformation techniques.

For information about inference and detection using trained models, see [Inference and Detection](#3).

## Data Loading Pipeline Overview

The YOLOv3 data loading system is designed to efficiently handle multiple data sources and prepare them for both training and inference. It uses PyTorch's `DataLoader` with custom dataset classes and comprehensive augmentation techniques.

```mermaid
flowchart TD
    subgraph "Data Sources"
        imgs["Image Files"] 
        vid["Video Files"]
        stream["Streams/Webcam"]
        screen["Screenshots"]
        txt["Path Lists (.txt)"]
    end

    subgraph "Dataset Classes"
        loadimg["LoadImages<br>For images/videos"]
        loadstream["LoadStreams<br>For streams/webcam"]
        loadscreen["LoadScreenshots<br>For screen capture"]
        loadimglbl["LoadImagesAndLabels<br>For training"]
    end

    subgraph "Data Loading"
        createloader["create_dataloader()<br>Main entry point"]
        cache["Label Caching<br>For faster training"]
        rect["Rectangular Batching<br>For efficiency"]
    end

    subgraph "DataLoader"
        batch["Batch Processing"]
        workers["Multi-processing"]
        collate["Custom Collate Functions"]
    end

    imgs --> loadimg
    imgs --> loadimglbl
    vid --> loadimg
    stream --> loadstream
    screen --> loadscreen
    txt --> loadimglbl

    loadimg --> createloader
    loadstream --> createloader
    loadscreen --> createloader
    loadimglbl --> createloader
    
    createloader --> cache
    createloader --> rect
    createloader --> batch
    createloader --> workers
    createloader --> collate
```

Sources: [utils/dataloaders.py:126-182](), [utils/dataloaders.py:281-390](), [utils/dataloaders.py:392-486](), [utils/dataloaders.py:228-279](), [utils/dataloaders.py:496-1168]()

## Dataset Classes and Initialization

YOLOv3 provides specialized dataset classes to handle different input types:

| Dataset Class | Purpose | Key Features |
|---------------|---------|--------------|
| `LoadImagesAndLabels` | Training/validation data | Label handling, caching, augmentations |
| `LoadImages` | Inference on images/videos | Supports multiple file formats |
| `LoadStreams` | Inference on video streams | Multi-threaded stream loading |
| `LoadScreenshots` | Screen capture | Direct screen reading |

The main entry point for creating a dataloader is the `create_dataloader()` function, which configures and returns a PyTorch `DataLoader` with the appropriate dataset:

```mermaid
classDiagram
    class LoadImagesAndLabels {
        +__init__(path, img_size, batch_size, augment, hyp, rect, image_weights, cache_images, single_cls, stride, pad)
        +__getitem__(index)
        +cache_labels()
        +load_mosaic(index)
        +load_image(index)
        +collate_fn()
        +collate_fn4()
    }
    
    class LoadImages {
        +__init__(path, img_size, stride, auto)
        +__iter__()
        +__next__()
        +_new_video(path)
    }
    
    class LoadStreams {
        +__init__(sources, img_size, stride, auto)
        +__iter__()
        +__next__()
        +update(i, cap, stream)
    }
    
    class LoadScreenshots {
        +__init__(source, img_size, stride, auto)
        +__iter__()
        +__next__()
    }
    
    LoadImagesAndLabels --|> torch.utils.data.Dataset : "Inherits from"
    CreateDataLoader ..> LoadImagesAndLabels : "Creates"
    CreateDataLoader ..> LoadImages : "Used for inference"
    CreateDataLoader ..> LoadStreams : "Used for streams"
    CreateDataLoader ..> LoadScreenshots : "Used for screenshots"
```

Sources: [utils/dataloaders.py:496-1168](), [utils/dataloaders.py:281-390](), [utils/dataloaders.py:392-486](), [utils/dataloaders.py:228-279](), [utils/dataloaders.py:126-182]()

## Data Caching System

To optimize training speed, YOLOv3 implements a sophisticated caching mechanism that avoids redundant disk I/O operations:

1. **Label Caching**:
   - Labels are parsed and cached during the first iteration
   - The cache is stored as a `.cache` file in the dataset directory
   - Subsequent runs can reuse the cached labels if the dataset hasn't changed

2. **Image Caching** (optional):
   - When enabled with `cache_images=True`, images are preloaded into memory
   - Useful for smaller datasets but requires sufficient RAM

```mermaid
flowchart TD
    start["Dataset Initialization"] --> check{".cache file<br>exists?"}
    check -->|"Yes"| validate{"Valid hash<br>& version?"}
    check -->|"No"| create["Create cache file"]
    validate -->|"Yes"| load["Load cached labels"]
    validate -->|"No"| create
    create --> scan["Scan all labels"]
    scan --> verify["Verify image-label pairs"]
    verify --> savecache["Save .cache file"]
    savecache --> load
    load --> imgcache{"Cache<br>images?"}
    imgcache -->|"Yes"| loadimg["Load images to RAM"]
    imgcache -->|"No"| finish["Complete setup"]
    loadimg --> finish
```

Sources: [utils/dataloaders.py:551-573](), [utils/dataloaders.py:74-79]()

## Image Augmentation Techniques

YOLOv3 employs a variety of image augmentation techniques to improve model generalization and performance. These augmentations are primarily handled in the `LoadImagesAndLabels` class and various augmentation functions:

### Mosaic Augmentation

Mosaic augmentation combines four training images into one, allowing the model to learn to detect smaller objects:

```mermaid
flowchart LR
    subgraph "Mosaic Augmentation Process"
        direction TB
        img1["Input Image 1"] --> mosaic
        img2["Input Image 2"] --> mosaic
        img3["Input Image 3"] --> mosaic
        img4["Input Image 4"] --> mosaic
        mosaic["Mosaic Function"] --> output["Augmented Image<br>4 images combined"]
    end
    
    subgraph "Parameters"
        direction TB
        border["Mosaic Border"]
        scale["Random Scale"]
        translation["Random Translation"]
    end
    
    border --> mosaic
    scale --> mosaic
    translation --> mosaic
```

Sources: [utils/dataloaders.py:524-525](), [utils/dataloaders.py:1218-1380]()

### HSV and Other Color Augmentations

Color-space adjustments enhance model robustness to lighting and color variations:

```mermaid
flowchart TD
    subgraph "Color Augmentations"
        direction LR
        img["Input Image"] --> hsv["augment_hsv()<br>HSV Augmentation"]
        hsv --> out["Augmented Image"]
        
        img --> hist["hist_equalize()<br>Histogram Equalization"]
        hist --> out
        
        params["Parameters<br>hgain, sgain, vgain"]
        params --> hsv
    end
```

Sources: [utils/augmentations.py:74-91](), [utils/augmentations.py:94-102]()

### Geometric Transformations

Geometric transformations help the model generalize to objects in different orientations and positions:

```mermaid
flowchart TD
    subgraph "Geometric Transformations"
        img["Input Image"] --> perspective["random_perspective()<br>Affine & Perspective Transform"]
        perspective --> out["Transformed Image"]
        
        params["Parameters<br>degrees, translate, scale, shear, perspective"]
        params --> perspective
        
        img --> letter["letterbox()<br>Resize + Padding"]
        letter --> out
    end
```

Sources: [utils/augmentations.py:155-234](), [utils/augmentations.py:122-152]()

### Advanced Augmentations

YOLOv3 also implements more complex augmentation techniques:

| Technique | Description | Parameters |
|-----------|-------------|------------|
| **Mixup** | Blends two images with alpha blending | Beta distribution (α=32.0) |
| **Copy-Paste** | Copies objects between images | Probability (p=0.5) |
| **Cutout** | Applies random masks to image areas | Multiple scales |
| **Albumentations** | Integration with Albumentations library | Various transformations |

Sources: [utils/augmentations.py:288-295](), [utils/augmentations.py:237-257](), [utils/augmentations.py:261-285](), [utils/augmentations.py:20-55]()

## Dataloader Implementation Details

The data loading process is orchestrated by the `create_dataloader()` function, which configures and returns a PyTorch `DataLoader` with appropriate settings:

```mermaid
flowchart TD
    subgraph "create_dataloader() Function"
        input["Input: path, img_size, batch_size,<br>stride, augment, hyp, etc."]
        
        input --> init["Initialize LoadImagesAndLabels dataset"]
        init --> rect{"Rectangular<br>batching?"}
        
        rect -->|"Yes"| rectbatch["Group images by aspect ratio"]
        rect -->|"No"| standard["Standard batching"]
        
        rectbatch --> sampler["Set up sampler<br>(DDP or regular)"]
        standard --> sampler
        
        sampler --> worker["Set up workers<br>min(CPU count, batch_size, specified workers)"]
        worker --> seed["Initialize random seed<br>for reproducibility"]
        
        seed --> loader["Create DataLoader with<br>custom collate function"]
        loader --> output["Return loader and dataset"]
    end
```

Sources: [utils/dataloaders.py:126-182]()

### Custom DataLoader Classes

YOLOv3 uses specialized DataLoader classes to optimize training:

1. **InfiniteDataLoader**: Reuses workers to reduce overhead in multi-epoch training
2. **_RepeatSampler**: Enables infinite iteration over a dataset

### Collate Functions

The dataset provides custom collate functions to efficiently batch data:

1. **collate_fn**: Standard collate function for batching images and targets
2. **collate_fn4**: Specialized collate function for Mosaic augmentation with 4 images

Sources: [utils/dataloaders.py:185-226](), [utils/dataloaders.py:1174-1190](), [utils/dataloaders.py:1192-1216]()

## Integrating Data Augmentation in Training

During training, augmentations are applied in a specific order:

```mermaid
flowchart TD
    start["Dataset __getitem__()"] --> mosaic{"Apply<br>Mosaic?"}
    
    mosaic -->|"Yes (augment=True)"| mosaicfn["load_mosaic()<br>or load_mosaic9()"]
    mosaic -->|"No"| regular["load_image()<br>Regular loading"]
    
    mosaicfn --> copy{"Apply<br>Copy-Paste?"}
    regular --> resize["Resize (letterbox)"]
    resize --> hsv
    
    copy -->|"Yes"| copypaste["copy_paste()"]
    copy -->|"No"| hsv["HSV Augmentation<br>augment_hsv()"]
    
    copypaste --> hsv
    
    hsv --> persp["Random Perspective<br>random_perspective()"]
    persp --> album{"Apply<br>Albumentations?"}
    
    album -->|"Yes"| albu["albumentations()"]
    album -->|"No"| cutout{"Apply<br>Cutout?"}
    albu --> cutout
    
    cutout -->|"Yes"| cut["cutout()"]
    cutout -->|"No"| flip["Random Flip"]
    cut --> flip
    
    flip --> normalize["Normalize<br>to 0-1 range"]
    normalize --> end["Return image<br>and targets"]
```

Sources: [utils/dataloaders.py:1030-1126](), [utils/dataloaders.py:1218-1380](), [utils/augmentations.py:74-91](), [utils/augmentations.py:155-234](), [utils/augmentations.py:237-257](), [utils/augmentations.py:261-285]()

## Configuring Data Loading and Augmentation

Augmentation parameters are specified in the hyperparameters dictionary (`hyp`) or directly through the API. Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `mosaic` | Enable mosaic augmentation | `True` |
| `mixup` | Enable mixup augmentation | `0.0` (Probability) |
| `copy_paste` | Enable copy-paste augmentation | `0.0` (Probability) |
| `hsv_h` | HSV-Hue augmentation | `0.015` |
| `hsv_s` | HSV-Saturation augmentation | `0.7` |
| `hsv_v` | HSV-Value augmentation | `0.4` |
| `degrees` | Image rotation (+/- deg) | `0.0` |
| `translate` | Image translation (+/- fraction) | `0.1` |
| `scale` | Image scale (+/- gain) | `0.5` |
| `shear` | Image shear (+/- deg) | `0.0` |
| `perspective` | Perspective transform | `0.0` |
| `flipud` | Image flip up-down | `0.0` (Probability) |
| `fliplr` | Image flip left-right | `0.5` (Probability) |

Sources: [utils/dataloaders.py:527-528](), [utils/dataloaders.py:1061-1080]()

## Supported Data Sources and Formats

YOLOv3 supports multiple input formats:

### Image Formats
- Common formats: JPG, PNG, BMP, etc. (defined in `IMG_FORMATS`)
- Full list: `"bmp", "dng", "jpeg", "jpg", "mpo", "png", "tif", "tiff", "webp", "pfm"`

### Video Formats
- Common formats: MP4, AVI, MOV, etc. (defined in `VID_FORMATS`)
- Full list: `"asf", "avi", "gif", "m4v", "mkv", "mov", "mp4", "mpeg", "mpg", "ts", "wmv"`

### Other Sources
- Webcams
- RTSP/RTMP streams
- YouTube URLs
- Local screen capture

Sources: [utils/dataloaders.py:62-63](), [detect.py:3-29]()

## Conclusion

The data loading and augmentation pipeline in YOLOv3 is designed to efficiently handle diverse data sources while applying powerful augmentation techniques that improve model performance. Key components include:

1. **Flexible Dataset Classes**: Support for images, videos, streams, and screen captures
2. **Efficient Caching**: Label and optional image caching for faster training
3. **Advanced Augmentations**: Mosaic, HSV, random perspective, mixup, and more
4. **Optimized DataLoaders**: Custom implementations to maximize throughput

These components work together to create a robust data pipeline that enables effective training of YOLOv3 models across a wide range of computer vision tasks.

---

# Page: Inference and Detection

# Inference and Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [classify/predict.py](classify/predict.py)
- [classify/val.py](classify/val.py)
- [detect.py](detect.py)
- [hubconf.py](hubconf.py)
- [segment/predict.py](segment/predict.py)
- [utils/segment/dataloaders.py](utils/segment/dataloaders.py)
- [val.py](val.py)

</details>



## Purpose and Scope

This document describes the inference and detection capabilities of the YOLOv3 framework, focusing on how to use trained models for object detection across various input sources. It covers the detection pipeline, configuration options, and integration with different model formats. For information about training YOLOv3 models, see [Training System](#2), and for model architecture details, see [Model Architecture](#4).

## Inference Pipeline Overview

The YOLOv3 inference pipeline transforms input data (images, videos, streams) into predictions through a series of stages:

```mermaid
flowchart LR
    subgraph "Input Sources"
        image["Images"]
        video["Videos"]
        webcam["Webcams"]
        stream["Streams"]
        screen["Screenshots"]
    end

    subgraph "Preprocessing"
        load["Load Data<br>LoadImages/LoadStreams"]
        resize["Resize & Normalize<br>letterbox()"]
    end

    subgraph "Inference"
        model["Model Forward Pass<br>DetectMultiBackend"]
        nms["Non-Max Suppression<br>non_max_suppression()"]
    end

    subgraph "Postprocessing"
        scale["Scale Boxes<br>scale_boxes()"]
        annotate["Annotate Results<br>Annotator"]
    end

    subgraph "Output"
        visual["Visualizations"]
        textout["Text Results"]
        save["Saved Media"]
    end

    image --> load
    video --> load
    webcam --> load
    stream --> load
    screen --> load
    
    load --> resize
    resize --> model
    model --> nms
    nms --> scale
    scale --> annotate
    annotate --> visual
    annotate --> textout
    annotate --> save
```

Sources: [detect.py:67-286]()

## Running Inference with `detect.py`

The primary entry point for running inference with YOLOv3 is the `detect.py` script, which provides a flexible command-line interface for detection tasks.

### Basic Usage

```
python detect.py --weights yolov3.pt --source path/to/image.jpg
```

The script supports various input sources and model formats, allowing for versatile deployment.

### Supported Input Sources

YOLOv3 can process various input types:

| Source Type | Description | Example Usage |
|-------------|-------------|---------------|
| Images | Single image files | `--source img.jpg` |
| Videos | Video files | `--source vid.mp4` |
| Directories | Folder of images | `--source path/` |
| Webcams | Connected cameras | `--source 0` |
| Screenshots | Screen capture | `--source screen` |
| Streams | RTSP, RTMP, HTTP | `--source rtsp://example.com/stream` |
| YouTube | YouTube links | `--source https://youtu.be/example` |
| Text Files | List of image paths | `--source list.txt` |
| Glob Patterns | Pattern matching | `--source 'path/*.jpg'` |

Sources: [detect.py:3-15]()

### Supported Model Formats

YOLOv3 supports multiple model formats for inference:

| Format | File Extension | Command |
|--------|----------------|---------|
| PyTorch | `.pt` | `--weights yolov3.pt` |
| TorchScript | `.torchscript` | `--weights yolov3.torchscript` |
| ONNX | `.onnx` | `--weights yolov3.onnx` |
| OpenVINO | `_openvino_model` | `--weights yolov3_openvino_model` |
| TensorRT | `.engine` | `--weights yolov3.engine` |
| CoreML | `.mlmodel` | `--weights yolov3.mlmodel` |
| TensorFlow SavedModel | `_saved_model` | `--weights yolov3_saved_model` |
| TensorFlow GraphDef | `.pb` | `--weights yolov3.pb` |
| TensorFlow Lite | `.tflite` | `--weights yolov3.tflite` |
| TensorFlow Edge TPU | `_edgetpu.tflite` | `--weights yolov3_edgetpu.tflite` |
| PaddlePaddle | `_paddle_model` | `--weights yolov3_paddle_model` |

Sources: [detect.py:17-28]()

### Key Configuration Options

The detection script provides numerous configuration options:

```mermaid
graph TD
    subgraph "Detection Options"
        conf["Confidence Threshold<br>--conf-thres"]
        iou["IOU Threshold<br>--iou-thres"]
        classes["Class Filtering<br>--classes"]
        agn["Class-Agnostic NMS<br>--agnostic-nms"]
        max["Maximum Detections<br>--max-det"]
    end

    subgraph "Input Configuration"
        weights["Model Path<br>--weights"]
        source["Input Source<br>--source"]
        img["Inference Size<br>--imgsz"]
        vid["Video Stride<br>--vid-stride"]
    end

    subgraph "Output Configuration"
        project["Save Directory<br>--project"]
        name["Run Name<br>--name"]
        view["Show Results<br>--view-img"]
        save_txt["Save Text<br>--save-txt"]
        save_conf["Save Confidence<br>--save-conf"]
        save_crop["Save Crops<br>--save-crop"]
        hide_labels["Hide Labels<br>--hide-labels"]
        hide_conf["Hide Confidence<br>--hide-conf"]
        line["Line Thickness<br>--line-thickness"]
    end

    subgraph "Hardware Options"
        device["Device Selection<br>--device"]
        half["Half Precision<br>--half"]
        dnn["OpenCV DNN<br>--dnn"]
    end
```

Sources: [detect.py:330-362](), [detect.py:68-96]()

## Detection Process Flow

The following diagram illustrates the internal flow of the detection process:

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Parser as parse_opt()
    participant Runner as run()
    participant DataLoader as LoadImages/LoadStreams
    participant Model as DetectMultiBackend
    participant NMS as non_max_suppression()
    participant Output as Annotator/save_results

    User->>Main: python detect.py [options]
    Main->>Parser: Parse command-line args
    Parser->>Main: Return options
    Main->>Runner: Execute run(**vars(opt))
    Runner->>+DataLoader: Create dataloader
    DataLoader->>Runner: Return dataset
    Runner->>+Model: Load model & warmup
    
    loop For each batch of images
        Runner->>DataLoader: Get next batch
        DataLoader->>Runner: Return images, paths
        Runner->>Model: Forward pass (inference)
        Model->>Runner: Return predictions
        Runner->>NMS: Apply non_max_suppression
        NMS->>Runner: Return filtered detections
        
        loop For each detection
            Runner->>Runner: Scale bounding boxes
            Runner->>Output: Annotate results
            alt save_txt=True
                Runner->>Output: Save to text file
            end
            alt save_img=True
                Runner->>Output: Save annotated image/video
            end
            alt view_img=True
                Output->>User: Display results
            end
        end
    end
    
    Runner->>User: Print summary statistics
```

Sources: [detect.py:67-286](), [detect.py:366-416]()

## Key Components of the Detection System

### Model Loading with `DetectMultiBackend`

The `DetectMultiBackend` class provides a unified interface for loading models in different formats:

```mermaid
graph TD
    subgraph "DetectMultiBackend"
        load["Initialize Model"]
        pt["PyTorch Models"]
        jit["TorchScript Models"]
        onnx["ONNX Models"]
        xml["OpenVINO Models"]
        engine["TensorRT Engines"]
        coreml["CoreML Models"]
        pb["TensorFlow Models"]
        tflite["TF Lite Models"]
        paddle["PaddlePaddle Models"]
    end

    load --> pt
    load --> jit
    load --> onnx
    load --> xml
    load --> engine
    load --> coreml
    load --> pb
    load --> tflite
    load --> paddle

    pt --> warmup["Model Warmup"]
    jit --> warmup
    onnx --> warmup
    xml --> warmup
    engine --> warmup
    coreml --> warmup
    pb --> warmup
    tflite --> warmup
    paddle --> warmup
    
    warmup --> inference["Unified Inference Interface"]
```

Sources: [detect.py:166-167](), [hubconf.py:62-75]()

### Dataloaders for Different Input Types

YOLOv3 provides specialized dataloader classes to handle different input sources:

| Dataloader | Purpose | Usage |
|------------|---------|-------|
| `LoadImages` | Loads images and videos from files | Used for files, directories, glob patterns |
| `LoadStreams` | Loads from webcams and network streams | Used for webcams, RTSP/HTTP streams |
| `LoadScreenshots` | Captures and loads screenshots | Used for screen capture |

Sources: [detect.py:171-181]()

### Non-Maximum Suppression

The Non-Maximum Suppression (NMS) process filters overlapping detections, keeping only the strongest predictions:

```mermaid
flowchart LR
    subgraph "NMS Process"
        input["Raw Model Predictions"]
        filter1["Filter by Confidence<br>conf_thres"]
        filter2["Filter by Class<br>classes"]
        iou["Apply IoU Threshold<br>iou_thres"]
        agnostic["Optional: Class-Agnostic NMS"]
        max["Limit Detections<br>max_det"]
        output["Filtered Predictions"]
    end

    input --> filter1 --> filter2 --> iou
    iou --> agnostic --> max --> output
```

Sources: [detect.py:199-201]()

### Result Visualization and Output

YOLOv3 provides various output options:

- **Visualization**: Real-time display of detection results
- **Text Output**: Saving detection coordinates and classes to text files 
- **Media Saving**: Saving annotated images and videos
- **Crop Saving**: Saving cropped images of detected objects

Sources: [detect.py:232-245](), [detect.py:256-273]()

## Running Inference with PyTorch Hub

YOLOv3 models can also be accessed through PyTorch Hub for easy integration into other Python applications:

```python
import torch

# Load a pretrained model
model = torch.hub.load('ultralytics/yolov3', 'yolov3s')

# Run inference
results = model('https://ultralytics.com/images/zidane.jpg')

# Display results
results.print()
results.save()
```

Sources: [hubconf.py:3-11](), [hubconf.py:98-124]()

## Specialized Inference Modes

### Segmentation Inference

For instance segmentation, use `segment/predict.py` which provides pixel-level segmentation masks in addition to bounding boxes:

```
python segment/predict.py --weights yolov3s-seg.pt --source path/to/image.jpg
```

Segmentation adds the following capabilities:
- Generation of instance masks for detected objects
- Visualization of masks with different colors
- Export of mask polygons in text format

Sources: [segment/predict.py:1-29](), [segment/predict.py:69-99]()

### Classification Inference

For image classification, use `classify/predict.py`:

```
python classify/predict.py --weights yolov3s-cls.pt --source path/to/image.jpg
```

Classification output provides:
- Top-N class probabilities
- Class labels and confidence scores
- Visualization of results on input images

Sources: [classify/predict.py:1-29](), [classify/predict.py:67-96]()

## Performance Optimization

The detection system provides several options to optimize inference speed and resource usage:

| Option | Description | Command Flag |
|--------|-------------|-------------|
| Device Selection | Run on specific GPU(s) or CPU | `--device 0` or `--device cpu` |
| Half Precision | Use FP16 for faster inference (GPU only) | `--half` |
| Batch Processing | Process multiple images at once | (handled automatically) |
| OpenCV DNN | Use OpenCV's DNN module for ONNX inference | `--dnn` |
| Image Size | Adjust inference size for speed/accuracy tradeoff | `--imgsz 640` |
| Video Stride | Skip frames in video processing | `--vid-stride 2` |

Sources: [detect.py:77-96](), [detect.py:184-185]()

## Benchmarking Inference Performance

YOLOv3 provides a benchmarking script to compare inference speed and accuracy across different model formats:

```
python benchmarks.py --weights yolov3s.pt --img 640
```

The benchmarking system evaluates:
- Model loading time
- Preprocessing speed
- Inference speed
- Postprocessing speed
- Mean Average Precision (mAP)
- Memory usage

Sources: [benchmarks.py:1-28](), [benchmarks.py:52-147]()

## Integration with Validation System

The detection system integrates with the validation system (`val.py`) to evaluate model performance:

```mermaid
flowchart LR
    subgraph "Detection System"
        detect["detect.py"]
        model["DetectMultiBackend"]
        nms["non_max_suppression()"]
    end

    subgraph "Validation System"
        val["val.py"]
        metrics["Metrics Calculation"]
        mAP["mAP Evaluation"]
    end

    detect <--> model
    model <--> nms
    
    detect -.-> val
    model <--> val
    nms <--> val
    val --> metrics
    metrics --> mAP
```

Sources: [val.py:192-487](), [detect.py:166-201]()

## Common Use Cases

Here are some common detection use cases with YOLOv3:

1. **Single image inference**:
   ```
   python detect.py --weights yolov3.pt --source data/images/bus.jpg
   ```

2. **Video processing**:
   ```
   python detect.py --weights yolov3.pt --source data/videos/road.mp4
   ```

3. **Webcam detection**:
   ```
   python detect.py --weights yolov3.pt --source 0 --view-img
   ```

4. **Custom confidence threshold**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --conf-thres 0.5
   ```

5. **Specific class detection**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --classes 0 2 3
   ```

6. **Saving detection results**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --save-txt --save-conf
   ```

Sources: [detect.py:3-28](), [detect.py:140-150]()

## Summary

YOLOv3's inference and detection system provides a versatile platform for running object detection across various input sources and model formats. The system balances flexibility, performance, and ease of use, enabling applications ranging from real-time detection to batch processing of media files. The modular architecture allows for extensions like segmentation and classification while maintaining a consistent user interface.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [classify/train.py](classify/train.py)
- [models/common.py](models/common.py)
- [models/experimental.py](models/experimental.py)
- [models/yolo.py](models/yolo.py)
- [models/yolov3-spp.yaml](models/yolov3-spp.yaml)
- [models/yolov3-tiny.yaml](models/yolov3-tiny.yaml)
- [models/yolov3.yaml](models/yolov3.yaml)
- [segment/train.py](segment/train.py)
- [utils/activations.py](utils/activations.py)
- [utils/augmentations.py](utils/augmentations.py)
- [utils/callbacks.py](utils/callbacks.py)
- [utils/segment/augmentations.py](utils/segment/augmentations.py)

</details>



This page provides a comprehensive explanation of the YOLOv3 model architecture as implemented in the Ultralytics YOLOv3 repository. It covers the core architectural components, model variants, and the flow of data through the network. For information about model training, see [Training System](#2), and for model export options, see [Model Export](#4.2).

## Overview of YOLOv3 Architecture

YOLOv3 is a one-stage object detection system that divides an image into a grid and predicts bounding boxes and class probabilities directly from full images in a single evaluation. The architecture consists of three main components:

1. **Backbone**: Feature extractor (typically Darknet53) that processes the input image and extracts hierarchical features
2. **Neck**: Feature pyramid network that combines features at different resolutions
3. **Head**: Detection layer that predicts bounding boxes, objectness scores, and class probabilities

```mermaid
flowchart TB
    subgraph "YOLOv3 Architecture"
        input["Input Image"]
        
        subgraph "Backbone (Feature Extraction)"
            darknet["Darknet53"]
        end
        
        subgraph "Neck (Feature Pyramid)"
            fpn["Feature Pyramid Network"]
            route["Route Layers"]
            upsample["Upsampling"]
        end
        
        subgraph "Head (Detection)"
            detect["Detect Layer"]
        end
        
        output["Predictions
        (bounding boxes, objectness scores, class probabilities)"]
    end
    
    input --> darknet
    darknet --> fpn
    fpn --> route
    fpn --> upsample
    route --> detect
    upsample --> detect
    detect --> output
```

Sources:
- [models/yolo.py:44-105]()
- [models/yolov3.yaml:1-52]()

## Backbone: Darknet53

The backbone of YOLOv3 is Darknet53, a 53-layer convolutional neural network designed for feature extraction. It consists of 3×3 and 1×1 convolutional layers with shortcut connections (similar to ResNet).

```mermaid
flowchart TD
    input["Input [N, 3, H, W]"]
    conv1["Conv 3×3/1 - 32 filters"]
    conv2["Conv 3×3/2 - 64 filters"]
    res1["1× Bottleneck Block - 64 filters"]
    conv3["Conv 3×3/2 - 128 filters"]
    res2["2× Bottleneck Block - 128 filters"]
    conv4["Conv 3×3/2 - 256 filters"]
    res3["8× Bottleneck Block - 256 filters"]
    conv5["Conv 3×3/2 - 512 filters"]
    res4["8× Bottleneck Block - 512 filters"]
    conv6["Conv 3×3/2 - 1024 filters"]
    res5["4× Bottleneck Block - 1024 filters"]
    
    p3["Feature Map P3 (stride 8)"]
    p4["Feature Map P4 (stride 16)"]
    p5["Feature Map P5 (stride 32)"]
    
    input --> conv1
    conv1 --> conv2
    conv2 --> res1
    res1 --> conv3
    conv3 --> res2
    res2 --> conv4
    conv4 --> res3 --> p3
    res3 --> conv5
    conv5 --> res4 --> p4
    res4 --> conv6
    conv6 --> res5 --> p5
```

The Darknet53 backbone produces feature maps at three different scales:
- P3: Stride 8 (1/8 of input resolution)
- P4: Stride 16 (1/16 of input resolution)
- P5: Stride 32 (1/32 of input resolution)

These multi-scale features are essential for detecting objects of different sizes.

Sources:
- [models/yolov3.yaml:13-27]()
- [models/common.py:150-167]() (Bottleneck implementation)

### Bottleneck Block

The Bottleneck block is a core component in Darknet53, consisting of:
1. A 1×1 convolutional layer that reduces the number of channels
2. A 3×3 convolutional layer
3. A residual connection (shortcut) when input/output channels match

```mermaid
flowchart LR
    input["Input"]
    conv1["Conv 1×1"]
    conv2["Conv 3×3"]
    add["Add"]
    output["Output"]
    
    input --> conv1
    conv1 --> conv2
    input --"if channels match"--> add
    conv2 --> add
    add --> output
```

Sources:
- [models/common.py:150-167]()

## Neck: Feature Pyramid Network

The neck component of YOLOv3 is a Feature Pyramid Network (FPN) that enriches the feature hierarchy from the backbone. It combines low-resolution, semantically strong features with high-resolution, semantically weak features through lateral connections and upsampling.

```mermaid
flowchart TD
    p3["P3 (stride 8)"]
    p4["P4 (stride 16)"]
    p5["P5 (stride 32)"]
    
    conv1["Conv 1×1"]
    upsample["Upsample"]
    concat1["Concat"]
    
    conv2["Conv 1×1"]
    upsample2["Upsample"]
    concat2["Concat"]
    
    p5_out["P5 (Large Objects)"]
    p4_out["P4 (Medium Objects)"]
    p3_out["P3 (Small Objects)"]
    
    p5 --> p5_out
    p5 --> conv1
    conv1 --> upsample
    upsample --> concat1
    p4 --> concat1
    concat1 --> p4_out
    
    concat1 --> conv2
    conv2 --> upsample2
    upsample2 --> concat2
    p3 --> concat2
    concat2 --> p3_out
```

Key operations in the neck:
1. Processing P5 (stride 32) features for large object detection
2. Upsampling P5 features and concatenating with P4 (stride 16) features for medium object detection
3. Upsampling the concatenated features and concatenating with P3 (stride 8) features for small object detection

Sources:
- [models/yolov3.yaml:30-51]()
- [models/common.py:423-435]() (Concat implementation)

## Head: Detection Layer

The detection head is implemented by the `Detect` class, which converts processed features into predictions. It consists of convolutional layers that predict bounding box coordinates, objectness scores, and class probabilities for each grid cell and anchor.

```mermaid
flowchart LR
    subgraph "Input Feature Maps"
        p3["P3 (Small Objects)"]
        p4["P4 (Medium Objects)"]
        p5["P5 (Large Objects)"]
    end
    
    subgraph "Detection Layer"
        conv1["Conv2d
        (C_in, anchors×(5+classes), 1×1)"]
        reshape["Reshape & Transform"]
        grid["Grid & Anchor Grid"]
    end
    
    subgraph "Output"
        boxes["Bounding Boxes
        (x, y, w, h)"]
        conf["Confidence Scores"]
        cls["Class Probabilities"]
    end
    
    p3 --> conv1
    p4 --> conv1
    p5 --> conv1
    conv1 --> reshape
    reshape --> grid
    grid --> boxes
    grid --> conf
    grid --> cls
```

The detection layer:
1. Uses 1×1 convolutions to predict values for each anchor
2. For each feature map scale, predicts:
   - 2 values for box center coordinates (x, y)
   - 2 values for box dimensions (width, height)
   - 1 objectness score
   - N class probabilities (where N is the number of classes)
3. Transforms predictions from grid-relative to image-relative coordinates during inference

Sources:
- [models/yolo.py:44-105]()

### Anchors and Prediction

YOLOv3 uses anchor boxes (predefined box templates) to predict bounding boxes. For each grid cell at each scale, the model predicts bounding boxes relative to the anchors.

The output processing involves:

```mermaid
flowchart LR
    pred["Raw Predictions"]
    xy["Grid-relative xy"]
    wh["Anchor-relative wh"]
    conf["Confidence Score"]
    cls["Class Probabilities"]
    
    trans_xy["Convert xy to
    image coordinates"]
    trans_wh["Scale wh by
    anchor dimensions"]
    sigmoid["Apply sigmoid"]
    
    boxes["Final Bounding Boxes"]
    
    pred --> xy
    pred --> wh
    pred --> conf
    pred --> cls
    
    xy --> sigmoid --> trans_xy
    wh --> sigmoid --> trans_wh
    conf --> sigmoid
    
    trans_xy --> boxes
    trans_wh --> boxes
```

During inference:
1. Grid-relative xy coordinates are transformed to image coordinates
2. Anchor-relative wh values are scaled by anchor dimensions
3. Sigmoid activation is applied to objectness and class predictions
4. Non-maximum suppression is applied to remove overlapping detections

Sources:
- [models/yolo.py:64-92]()
- [models/yolov3.yaml:7-10]() (Anchor definitions)

## Model Code Structure

The model is constructed using the `parse_model` function, which reads a YAML configuration and builds the network layer by layer.

```mermaid
flowchart TD
    yaml["YAML Configuration"]
    parse["parse_model Function"]
    backbone["Backbone Layers"]
    head["Head Layers"]
    model["Sequential Model"]
    
    yaml --> parse
    parse --> backbone
    parse --> head
    backbone --> model
    head --> model
```

The key classes in the model implementation:

1. **DetectionModel**: Main model class that represents the full YOLOv3 architecture
2. **Detect**: Detection head that processes feature maps and outputs predictions
3. **BaseModel**: Base class with common functionality for all models
4. **Bottleneck**: Implementation of the bottleneck block used in Darknet53

Sources:
- [models/yolo.py:196-304]() (DetectionModel)
- [models/yolo.py:44-105]() (Detect)
- [models/yolo.py:132-193]() (BaseModel)
- [models/yolo.py:345-419]() (parse_model)

## Model Variants

YOLOv3 has three primary variants implemented in the repository:

| Model | Description | Configuration |
| ----- | ----------- | ------------ |
| YOLOv3 | Standard model with Darknet53 backbone | yolov3.yaml |
| YOLOv3-SPP | Adds Spatial Pyramid Pooling for improved feature extraction | yolov3-spp.yaml |
| YOLOv3-Tiny | Lightweight model with fewer layers for faster inference | yolov3-tiny.yaml |

### YOLOv3-SPP

YOLOv3-SPP adds a Spatial Pyramid Pooling (SPP) layer to enhance feature extraction. The SPP layer performs max pooling at different kernel sizes and concatenates the results, capturing context at multiple scales.

```mermaid
flowchart LR
    input["Input Feature Map"]
    
    pool1["MaxPool 5×5"]
    pool2["MaxPool 9×9"]
    pool3["MaxPool 13×13"]
    
    concat["Concatenate"]
    output["Enhanced Features"]
    
    input --> pool1
    input --> pool2
    input --> pool3
    input --> concat
    pool1 --> concat
    pool2 --> concat
    pool3 --> concat
    concat --> output
```

Sources:
- [models/yolov3-spp.yaml:30-52]()
- [models/common.py:273-297]() (SPP implementation)

### YOLOv3-Tiny

YOLOv3-Tiny is a lightweight variant with fewer layers and only two detection scales instead of three:

```mermaid
flowchart TD
    input["Input Image"]
    
    subgraph "Simplified Backbone"
        conv["6× Conv + MaxPool Layers"]
    end
    
    subgraph "Simplified Neck"
        fpn["2-Scale Feature Pyramid"]
    end
    
    subgraph "Detection"
        detect["2-Scale Detection
        (P4, P5 only)"]
    end
    
    output["Predictions"]
    
    input --> conv
    conv --> fpn
    fpn --> detect
    detect --> output
```

YOLOv3-Tiny:
- Uses MaxPool layers instead of strided convolutions
- Has fewer bottleneck blocks
- Uses only 2 detection scales (P4/16 and P5/32)
- Has fewer parameters and faster inference

Sources:
- [models/yolov3-tiny.yaml:1-42]()

## Forward Pass Flow

During a forward pass, data flows through the model components as follows:

1. **Input**: An image of shape `[N, 3, H, W]` is fed to the network
2. **Backbone**: The image is processed by Darknet53 to extract multi-scale features
3. **Neck**: Features are enhanced and combined through the FPN
4. **Head**: The Detect module processes features to produce predictions
5. **Output**: For inference, predictions are transformed from grid-relative to image-relative coordinates

The `forward` method in the `Detect` class performs the final processing:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Input Features"]
        conv["Apply Conv Layers"]
        reshape["Reshape Output"]
        
        subgraph "Training Mode"
            train_out["Return Reshaped Features"]
        end
        
        subgraph "Inference Mode"
            make_grid["Make Grid"]
            transform["Transform Predictions"]
            concat["Concatenate Outputs"]
        end
    end
    
    input --> conv
    conv --> reshape
    
    reshape --> train_out
    reshape --> make_grid
    make_grid --> transform
    transform --> concat
```

Sources:
- [models/yolo.py:64-92]() (Detect.forward)
- [models/yolo.py:244-249]() (DetectionModel.forward)
- [models/yolo.py:135-153]() (BaseModel._forward_once)

## Model Initialization and Configuration

The YOLOv3 model is initialized by parsing a YAML configuration file that defines the network structure. The `DetectionModel` class handles the initialization process:

```mermaid
flowchart TD
    cfg["YAML Configuration"]
    parse["Parse Configuration"]
    model["Create Model"]
    
    strides["Compute Strides"]
    anchors["Setup Anchors"]
    bias["Initialize Biases"]
    
    weights["Initialize Weights"]
    
    ready["Ready for Training/Inference"]
    
    cfg --> parse
    parse --> model
    model --> strides
    strides --> anchors
    anchors --> bias
    bias --> weights
    weights --> ready
```

Key initialization steps:
1. Parse the YAML configuration
2. Create the model layers based on the configuration
3. Compute strides for different feature levels
4. Set up anchors and scale them by stride
5. Initialize biases for optimal detection
6. Initialize weights for all layers

Sources:
- [models/yolo.py:199-242]() (DetectionModel.__init__)
- [models/yolo.py:345-419]() (parse_model)
- [models/yolo.py:293-303]() (_initialize_biases)

## YOLO Detection Principles

YOLOv3 divides an input image into a grid and predicts bounding boxes and class probabilities for each grid cell, using a set of anchor boxes as templates:

```mermaid
flowchart LR
    subgraph "Grid System"
        direction TB
        grid["Image Grid
        (S×S cells)"]
        anchor["Anchors per Cell
        (3 per scale)"]
        pred["Predictions per Cell
        (3 scales × 3 anchors)"]
    end
    
    subgraph "Per-Anchor Predictions"
        direction TB
        box["Bounding Box
        (x, y, w, h)"]
        obj["Objectness Score"]
        cls["Class Probabilities
        (NC classes)"]
    end
    
    grid --> anchor
    anchor --> pred
    pred --> box
    pred --> obj
    pred --> cls
```

For each grid cell at each scale, the model predicts:
- Bounding box coordinates (center x, center y, width, height)
- Objectness score (confidence that a box contains an object)
- Class probabilities (likelihood of each class)

Sources:
- [models/yolo.py:44-63]() (Detect class initialization)
- [models/yolov3.yaml:7-10]() (Anchor definitions)

## Conclusion

YOLOv3 is a versatile object detection architecture that balances speed and accuracy. Its multi-scale prediction approach enables it to detect objects of various sizes efficiently. The modular implementation in the Ultralytics repository allows for easy modifications and extensions to suit different use cases.

The key strengths of the YOLOv3 architecture are:
1. Multi-scale feature extraction through Darknet53
2. Feature pyramid network for enhanced detection at different scales
3. Anchor-based detection system with three scales (P3, P4, P5)
4. Variants to accommodate different speed/accuracy requirements (Standard, SPP, Tiny)

For more details on model variants, refer to [Model Variants](#4.1), and for information on exporting the model, see [Model Export](#4.2).

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [benchmarks.py](benchmarks.py)
- [classify/train.py](classify/train.py)
- [hubconf.py](hubconf.py)
- [models/yolo.py](models/yolo.py)
- [models/yolov3-spp.yaml](models/yolov3-spp.yaml)
- [models/yolov3-tiny.yaml](models/yolov3-tiny.yaml)
- [models/yolov3.yaml](models/yolov3.yaml)
- [segment/train.py](segment/train.py)
- [val.py](val.py)

</details>



## Purpose

This document details the different YOLOv3 model variants available in the repository, their architectural differences, performance characteristics, and usage patterns. For information about the general model architecture, see [Model Architecture](#4), and for exporting models to different formats, see [Model Export](#4.2).

## Overview of YOLOv3 Variants

YOLOv3 comes in several variants, each designed to balance performance, speed, and model size for different deployment scenarios. The repository implements three main variants:

| Variant | Description | Use Case | Configuration File |
|---------|-------------|----------|-------------------|
| YOLOv3 | Standard implementation with DarkNet53 backbone | General purpose object detection with balanced speed and accuracy | `models/yolov3.yaml` |
| YOLOv3-SPP | Adds Spatial Pyramid Pooling to capture multi-scale features | Improved accuracy for varied object sizes with minimal speed impact | `models/yolov3-spp.yaml` |
| YOLOv3-Tiny | Lightweight version with simplified architecture | Resource-constrained environments (mobile, edge) | `models/yolov3-tiny.yaml` |

```mermaid
graph TD
    subgraph "YOLOv3 Model Variants"
        yolov3["YOLOv3 Standard"]
        yolov3spp["YOLOv3-SPP"]
        yolov3tiny["YOLOv3-Tiny"]
    end

    subgraph "Architecture Components"
        darknet53["DarkNet53 Backbone"]
        simplified["Simplified Backbone"]
        detectionHead["Detection Head<br>3 scales (P3, P4, P5)"]
        detectionHeadTiny["Detection Head<br>2 scales (P4, P5)"]
        sppModule["SPP Module"]
    end

    yolov3 --> darknet53
    yolov3 --> detectionHead
    
    yolov3spp --> darknet53
    yolov3spp --> sppModule
    yolov3spp --> detectionHead
    
    yolov3tiny --> simplified
    yolov3tiny --> detectionHeadTiny
```

Sources: [models/yolov3.yaml](), [models/yolov3-spp.yaml](), [models/yolov3-tiny.yaml]()

## Model Loading and Usage

Models can be loaded using the PyTorch Hub interface or directly through the repository's model classes. The `hubconf.py` file provides functions to load each variant.

```mermaid
flowchart LR
    subgraph "Model Loading Methods"
        hub["PyTorch Hub<br>torch.hub.load()"]
        direct["Direct Loading<br>DetectionModel()"]
        multibackend["Multi-Backend<br>DetectMultiBackend()"]
    end
    
    hub --> custom["custom() function"]
    hub --> variants["Variant Functions<br>yolov5s(), yolov5m(), etc."]
    
    direct --> yaml["YAML Configuration"]
    direct --> model["YOLOv3 Model Instance"]
    
    multibackend --> pt["PyTorch (.pt)"]
    multibackend --> other["Other Formats<br>ONNX, TorchScript, etc."]
    
    custom --> create["_create() function"]
    variants --> create
    create --> model
```

Sources: [hubconf.py:16-95](), [models/yolo.py:196-242]()

### Loading via PyTorch Hub

```python
# Load standard YOLOv3 model
model = torch.hub.load('ultralytics/yolov3', 'yolov3')

# Load YOLOv3-SPP model
model = torch.hub.load('ultralytics/yolov3', 'yolov3-spp')

# Load YOLOv3-Tiny model
model = torch.hub.load('ultralytics/yolov3', 'yolov3-tiny')

# Load a custom trained model
model = torch.hub.load('ultralytics/yolov3', 'custom', 'path/to/model.pt')
```

Sources: [hubconf.py:98-124](), [hubconf.py:433-468]()

### Direct Model Loading

```python
from models.yolo import DetectionModel

# Load standard YOLOv3
model = DetectionModel(cfg='models/yolov3.yaml')

# Load YOLOv3-SPP
model = DetectionModel(cfg='models/yolov3-spp.yaml')

# Load YOLOv3-Tiny
model = DetectionModel(cfg='models/yolov3-tiny.yaml')
```

Sources: [models/yolo.py:199-242]()

## Architectural Details

### YOLOv3 Standard

The standard YOLOv3 consists of two main components:

1. **Backbone**: DarkNet53 - A deep convolutional neural network with 53 layers using residual connections (Bottleneck blocks)
2. **Head**: Detection layers operating at three scales (P3/8, P4/16, P5/32)

```mermaid
graph TD
    subgraph "YOLOv3 Standard Architecture"
        input["Input Image"] --> backbone
        
        subgraph "backbone"
            backbone["DarkNet53"] --> conv1["Conv 32"]
            conv1 --> conv2["Conv 64<br>Stride 2"]
            conv2 --> bottleneck1["Bottleneck Block"]
            bottleneck1 --> conv3["Conv 128<br>Stride 2"]
            conv3 --> bottleneck2["2x Bottleneck Blocks"]
            bottleneck2 --> conv4["Conv 256<br>Stride 2"]
            conv4 --> bottleneck3["8x Bottleneck Blocks"] --> p3["P3/8 Feature Map"]
            bottleneck3 --> conv5["Conv 512<br>Stride 2"]
            conv5 --> bottleneck4["8x Bottleneck Blocks"] --> p4["P4/16 Feature Map"]
            bottleneck4 --> conv6["Conv 1024<br>Stride 2"]
            conv6 --> bottleneck5["4x Bottleneck Blocks"] --> p5["P5/32 Feature Map"]
        end
        
        subgraph "head"
            p5 --> bottleneck6["Bottleneck Block"]
            bottleneck6 --> conv7["Conv(512, 1x1)"]
            conv7 --> conv8["Conv(1024, 3x3)"]
            conv8 --> conv9["Conv(512, 1x1)"]
            conv9 --> conv10["Conv(1024, 3x3)"] --> detect1["P5 Detection<br>(Large Objects)"]
            
            conv9 --> conv11["Conv(256, 1x1)"]
            conv11 --> up1["Upsample 2x"]
            up1 -- "Concat" --> p4
            p4 --> bottleneck7["2x Bottleneck Blocks"]
            bottleneck7 --> conv12["Conv(256, 1x1)"]
            conv12 --> conv13["Conv(512, 3x3)"] --> detect2["P4 Detection<br>(Medium Objects)"]
            
            conv12 --> conv14["Conv(128, 1x1)"]
            conv14 --> up2["Upsample 2x"]
            up2 -- "Concat" --> p3
            p3 --> bottleneck8["3x Bottleneck Blocks"] --> detect3["P3 Detection<br>(Small Objects)"]
        end
        
        detect1 --> output["Detection Output"]
        detect2 --> output
        detect3 --> output
    end
```

Sources: [models/yolov3.yaml:12-52](), [models/yolo.py:44-105]()

Key configuration parameters:
- 3 detection scales for handling objects of different sizes
- Anchors for different scales defined in the YAML configuration
- 80 classes by default, configurable through `nc` parameter

### YOLOv3-SPP (Spatial Pyramid Pooling)

YOLOv3-SPP adds a Spatial Pyramid Pooling module to the standard YOLOv3 architecture to capture features at multiple scales. The SPP module uses pooling windows of different sizes (5×5, 9×9, and 13×13) to generate features with varying receptive fields.

```mermaid
graph TD
    subgraph "YOLOv3-SPP Architecture Differences"
        p5["P5/32 Feature Map"] --> bottleneck["Bottleneck Block"]
        
        bottleneck --> spp["SPP Module"]
        
        subgraph "SPP Module"
            spp1["MaxPool 5×5"]
            spp2["MaxPool 9×9"]
            spp3["MaxPool 13×13"]
            concat["Concatenate Features"]
            
            spp --> spp1 & spp2 & spp3
            spp1 & spp2 & spp3 --> concat
        end
        
        concat --> conv["Conv(1024, 3×3)"]
        conv --> rest["Rest of Detection Head<br>(Same as Standard YOLOv3)"]
    end
```

Sources: [models/yolov3-spp.yaml:29-33]()

The SPP module enhances the model's ability to handle objects of various sizes by capturing context at multiple scales with minimal additional computational cost.

### YOLOv3-Tiny

YOLOv3-Tiny is a lightweight variant designed for resource-constrained environments. It features a simplified backbone and reduced detection heads.

```mermaid
graph TD
    subgraph "YOLOv3-Tiny Architecture"
        input["Input Image"] --> backbone
        
        subgraph "backbone"
            backbone["Simplified Backbone"] --> conv1["Conv 16"]
            conv1 --> pool1["MaxPool 2×2"]
            pool1 --> conv2["Conv 32"]
            conv2 --> pool2["MaxPool 2×2"]
            pool2 --> conv3["Conv 64"]
            conv3 --> pool3["MaxPool 2×2"]
            pool3 --> conv4["Conv 128"]
            conv4 --> pool4["MaxPool 2×2"] --> p4["P4/16 Feature Map"]
            pool4 --> conv5["Conv 256"]
            conv5 --> pool5["MaxPool 2×2"]
            pool5 --> conv6["Conv 512"]
            conv6 --> padding["ZeroPad2d"]
            padding --> pool6["MaxPool 2×1"]
            pool6 --> conv7["Conv 1024"] --> p5["P5/32 Feature Map"]
        end
        
        subgraph "head"
            p5 --> conv8["Conv(256, 1×1)"]
            conv8 --> conv9["Conv(512, 3×3)"] --> detect1["P5 Detection<br>(Large Objects)"]
            
            conv8 --> conv10["Conv(128, 1×1)"]
            conv10 --> up["Upsample 2×"]
            up -- "Concat" --> p4
            p4 --> conv11["Conv(256, 3×3)"] --> detect2["P4 Detection<br>(Medium Objects)"]
        end
        
        detect1 --> output["Detection Output"]
        detect2 --> output
    end
```

Sources: [models/yolov3-tiny.yaml:12-42]()

Key differences from standard YOLOv3:
- Simpler backbone with fewer layers (MaxPool2d for downsampling)
- Only 2 detection scales (P4/16 and P5/32) instead of 3
- Fewer convolutional layers and channels throughout
- No bottleneck blocks
- Different anchor configurations

## Implementation Details

### Model Configuration

All YOLOv3 variants are defined using YAML configuration files in the `models/` directory. These files specify:

1. **Parameters**: Number of classes, depth and width multipliers, and anchor configurations
2. **Backbone**: The feature extraction network architecture
3. **Head**: The detection layers that process features from the backbone

The `parse_model` function in `models/yolo.py` converts these YAML configurations into neural network modules:

```mermaid
graph TD
    yaml["YAML Configuration File"] --> parser["parse_model()"]
    parser --> modelComponents["Model Components List"]
    modelComponents --> sequentialModel["nn.Sequential Model"]
```

Sources: [models/yolo.py:345-419]()

### Detection Process

The detection process across all variants follows a similar pattern but with architectural differences:

```mermaid
flowchart TD
    input["Input Image"] --> featureExtraction["Feature Extraction<br>(Backbone)"]
    featureExtraction --> featurePyramid["Feature Pyramid<br>(Multi-scale features)"]
    featurePyramid --> detectHead["Detect Head"]
    
    subgraph "Detection Head"
        detectHead --> gridGen["Generate Grid & Anchors"]
        gridGen --> boxPred["Box Prediction (x,y,w,h)"]
        gridGen --> confPred["Confidence Prediction"]
        gridGen --> classPred["Class Prediction"]
        boxPred & confPred & classPred --> output["Detection Output<br>format: [x,y,w,h,conf,class]"]
    end
```

Sources: [models/yolo.py:44-105]()

## Performance Characteristics

The three YOLOv3 variants offer different tradeoffs between speed, accuracy, and model size:

| Variant | Parameters | Inference Speed | mAP (COCO) | Primary Use Case |
|---------|------------|----------------|------------|------------------|
| YOLOv3 | ~62M | Base | Highest | General object detection with good accuracy |
| YOLOv3-SPP | ~63M | Slightly slower than base | Higher than base | Improved detection of objects at various scales |
| YOLOv3-Tiny | ~8.7M | 3-4x faster than base | Lower than base | Edge devices, real-time applications with resource constraints |

Sources: [benchmarks.py:52-147]()

## Selecting a Model Variant

When choosing a YOLOv3 variant, consider these factors:

1. **Hardware constraints**: For resource-limited environments (mobile, edge devices), YOLOv3-Tiny provides the best performance trade-off.

2. **Detection requirements**:
   - For general object detection: Standard YOLOv3
   - For improved detection of objects at multiple scales: YOLOv3-SPP
   - For real-time applications with speed priority: YOLOv3-Tiny

3. **Input resolution**: All models support variable input resolutions, but higher resolutions generally improve detection of small objects at the cost of speed.

## Usage Examples

### Training Different Variants

```bash
# Train standard YOLOv3
python train.py --cfg models/yolov3.yaml --data coco.yaml --epochs 300 --img 640

# Train YOLOv3-SPP
python train.py --cfg models/yolov3-spp.yaml --data coco.yaml --epochs 300 --img 640

# Train YOLOv3-Tiny
python train.py --cfg models/yolov3-tiny.yaml --data coco.yaml --epochs 300 --img 640
```

Sources: [segment/train.py:98-538]()

### Detection with Different Variants

```python
# Load and use standard YOLOv3
model = torch.hub.load('ultralytics/yolov3', 'yolov3')
results = model('path/to/image.jpg')

# Load and use YOLOv3-SPP
model = torch.hub.load('ultralytics/yolov3', 'yolov3-spp')
results = model('path/to/image.jpg')

# Load and use YOLOv3-Tiny
model = torch.hub.load('ultralytics/yolov3', 'yolov3-tiny')
results = model('path/to/image.jpg')
```

Sources: [hubconf.py:98-124](), [val.py:192-483]()

## Model Extension and Customization

The YOLOv3 architecture can be extended for tasks beyond object detection:

- **Segmentation**: Using the `SegmentationModel` class
- **Classification**: Using the `ClassificationModel` class

```mermaid
graph TD
    baseModel["BaseModel"] --> detModel["DetectionModel"]
    baseModel --> classModel["ClassificationModel"]
    detModel --> segModel["SegmentationModel"]
    
    subgraph "Model Extensions"
        detModel -- "Object Detection" --> boxes["Bounding Boxes"]
        segModel -- "Instance Segmentation" --> masks["Pixel Masks"]
        classModel -- "Image Classification" --> classes["Class Labels"]
    end
```

Sources: [models/yolo.py:132-193](), [models/yolo.py:196-305](), [models/yolo.py:309-315](), [models/yolo.py:317-342]()

### Customizing Models

Models can be customized by modifying the YAML configuration files:

- Change the number of classes (`nc` parameter)
- Adjust the anchors for specific datasets
- Modify depth and width multipliers to scale the model size

Sources: [models/yolov3.yaml:3-10](), [models/yolov3-spp.yaml:3-10](), [models/yolov3-tiny.yaml:3-9]()

## Conclusion

YOLOv3 offers three main model variants—standard YOLOv3, YOLOv3-SPP, and YOLOv3-Tiny—each serving different application needs. The choice between variants depends on your specific requirements for accuracy, speed, and resource constraints. The modular architecture allows for flexible deployment across a range of platforms and use cases.

---

# Page: Model Export

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [export.py](export.py)
- [hubconf.py](hubconf.py)
- [models/tf.py](models/tf.py)
- [segment/val.py](segment/val.py)
- [utils/loggers/clearml/clearml_utils.py](utils/loggers/clearml/clearml_utils.py)
- [val.py](val.py)

</details>



## Overview

This document details the model export system in the YOLOv3 repository, which converts trained YOLOv3 models from their native PyTorch format into various deployment-ready formats for inference across different platforms and hardware. The export system is designed to preserve model performance while optimizing for specific deployment targets.

For information about model architecture and variants, see [Model Architecture](#4) and [Model Variants](#4.1). For inference and deployment solutions, see [REST API and Deployment](#7.2).

## Supported Export Formats

The YOLOv3 export system supports conversion to multiple formats, each optimized for different deployment environments:

```mermaid
flowchart TD
    subgraph "YOLOv3 Export System"
        pt["PyTorch (.pt)"]
        
        pt --> ts["TorchScript (.torchscript)"]
        pt --> onnx["ONNX (.onnx)"]
        pt --> openvino["OpenVINO (_openvino_model/)"]
        pt --> engine["TensorRT (.engine)"]
        pt --> coreml["CoreML (.mlmodel)"]
        pt --> savedmodel["TensorFlow SavedModel (_saved_model/)"]
        pt --> pb["TensorFlow GraphDef (.pb)"]
        pt --> tflite["TensorFlow Lite (.tflite)"]
        pt --> edgetpu["TensorFlow Edge TPU (_edgetpu.tflite)"]
        pt --> tfjs["TensorFlow.js (_web_model/)"]
        pt --> paddle["PaddlePaddle (_paddle_model/)"]
    end
```

Sources: [export.py:3-17](). [export.py:166-200]().

The following table summarizes the supported formats, their compatibility with different hardware, and the command-line arguments needed to export to each format:

| Format | Export Argument | File Suffix | CPU Support | GPU Support |
|--------|----------------|-------------|-------------|-------------|
| PyTorch | - | .pt | ✅ | ✅ |
| TorchScript | torchscript | .torchscript | ✅ | ✅ |
| ONNX | onnx | .onnx | ✅ | ✅ |
| OpenVINO | openvino | _openvino_model | ✅ | ❌ |
| TensorRT | engine | .engine | ❌ | ✅ |
| CoreML | coreml | .mlmodel | ✅ | ❌ |
| TensorFlow SavedModel | saved_model | _saved_model | ✅ | ✅ |
| TensorFlow GraphDef | pb | .pb | ✅ | ✅ |
| TensorFlow Lite | tflite | .tflite | ✅ | ❌ |
| TensorFlow Edge TPU | edgetpu | _edgetpu.tflite | ❌ | ❌ |
| TensorFlow.js | tfjs | _web_model | ❌ | ❌ |
| PaddlePaddle | paddle | _paddle_model | ✅ | ✅ |

Sources: [export.py:166-200]().

## Export System Architecture

The YOLOv3 export system is built around a modular architecture that handles different export formats through specialized export functions:

```mermaid
classDiagram
    class ExportSystem {
        +export_formats()
        +try_export()
        +run()
    }
    
    class FormatExporters {
        +export_torchscript()
        +export_onnx()
        +export_openvino()
        +export_engine()
        +export_coreml()
        +export_saved_model()
        +export_pb()
        +export_tflite()
        +export_paddle()
    }
    
    class SpecializedModels {
        +iOSModel
        +TFModel
    }
    
    ExportSystem --> FormatExporters : uses
    ExportSystem --> SpecializedModels : creates
```

Sources: [export.py:93-163](). [export.py:243-830](). [models/tf.py:556-626]().

### Core Components

1. **Export Function**: The main entry point is the `run()` function in `export.py`, which orchestrates the export process.

2. **Format Listing**: The `export_formats()` function returns a list of supported export formats with metadata about each format.

3. **Error Handling Decorator**: The `try_export()` decorator wraps individual export functions, providing consistent error handling and profiling.

4. **Format-Specific Exporters**: Specialized functions like `export_onnx()`, `export_torchscript()`, etc., handle the details of each format conversion.

5. **Specialized Model Classes**: Some formats require custom model classes, such as `iOSModel` for CoreML exports and `TFModel` for TensorFlow exports.

Sources: [export.py:166-200](). [export.py:203-242](). [export.py:243-830](). [models/tf.py:556-626]().

## Export Process Flow

The export process follows a consistent flow regardless of the target format:

```mermaid
flowchart TD
    A["Load Model"] --> B["Prepare Model"]
    B --> C["Create Sample Input"]
    C --> D["Select Export Format"]
    D --> E["Apply Format-Specific Transformations"]
    E --> F["Export Model to File"]
    F --> G["Include Metadata"]
    G --> H["Validate Export"]
```

Sources: [export.py:47-90](). [export.py:243-830]().

## Format-Specific Export Details

### TorchScript Export

TorchScript exports convert PyTorch models to a serialized, optimized format that can run without the Python interpreter. This is useful for production environments that need Python-free deployment.

```mermaid
flowchart LR
    A["PyTorch Model"] --> B["torch.jit.trace()"]
    B --> C["Add Metadata"]
    C --> D1["Standard Export"]
    C --> D2["Mobile-Optimized Export"]
    D1 --> E1[".torchscript File"]
    D2 --> E2[".torchscript File for Mobile"]
```

Key Features:
- Optional optimization for mobile deployment
- Preservation of model metadata (shape, stride, class names)
- Python-free inference capability

Sources: [export.py:243-291]().

### ONNX Export

ONNX (Open Neural Network Exchange) provides an open format for representing deep learning models that can be transferred between frameworks.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["torch.onnx.export()"]
    B --> C["Add Metadata"]
    C --> D["Optional: Simplify Model"]
    D --> E[".onnx File"]
```

Key Features:
- Support for dynamic batch sizes
- Model simplification using `onnx-simplifier` (optional)
- Metadata preservation (stride, class names)
- Compatibility with many inference frameworks

Sources: [export.py:294-387]().

### TensorRT Export

TensorRT exports create highly optimized models for NVIDIA GPUs, offering significant performance improvements for inference.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Export to ONNX"]
    B --> C["Create TensorRT Builder"]
    C --> D["Configure Builder"]
    D --> E["Build TensorRT Engine"]
    E --> F[".engine File"]
```

Key Features:
- GPU-only execution
- Support for FP16 precision
- Optional dynamic shapes
- Workspace size configuration

Sources: [export.py:592-687]().

### TensorFlow Exports

TensorFlow exports include SavedModel, GraphDef, TFLite, and specialized formats for edge devices.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Convert to TFModel"]
    B --> C["Create Keras Model"]
    C --> D["Export Options"]
    D --> E1["SavedModel Format"]
    D --> E2["GraphDef Format"]
    D --> E3["TFLite Format"]
    E3 --> F["Optional: INT8 Quantization"]
    E3 --> G["Optional: Edge TPU Optimization"]
```

Key Features:
- Multiple TensorFlow format options
- Optional Non-Maximum Suppression (NMS) in the model
- Quantization support for TFLite
- Edge device optimization

Sources: [export.py:690-830](). [models/tf.py:556-626]().

## Usage Instructions

### Basic Export Command

To export a YOLOv3 model to one or more formats:

```bash
python export.py --weights yolov5s.pt --include torchscript onnx openvino
```

### Required Dependencies

Different export formats require specific dependencies:

```bash
# CPU-only dependencies
pip install -r requirements.txt coremltools onnx onnx-simplifier onnxruntime openvino-dev tensorflow-cpu

# GPU dependencies
pip install -r requirements.txt coremltools onnx onnx-simplifier onnxruntime-gpu openvino-dev tensorflow
```

Sources: [export.py:20-22]().

### Export Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--weights` | Path to PyTorch model file | yolov5s.pt |
| `--include` | Export formats to include | All formats |
| `--half` | Use FP16 half-precision | False |
| `--inplace` | Set YOLOv3 Detect() inplace | True |
| `--dynamic` | Dynamic batch size for ONNX/TensorRT | False |
| `--simplify` | Simplify ONNX model | False |
| `--opset` | ONNX opset version | 12 |
| `--workspace` | TensorRT workspace size (GB) | 4 |
| `--nms` | Include NMS in CoreML/TF models | False |
| `--int8` | INT8 quantization | False |
| `--data` | Dataset.yaml file for INT8 calibration | coco128.yaml |

Sources: [export.py:24-45]().

## Benchmarking Exported Models

The YOLOv3 repository includes a benchmarking utility to compare performance across different export formats:

```bash
python benchmarks.py --weights yolov5s.pt --img 640
```

This evaluates:
- File size of each exported model
- Mean Average Precision (mAP)
- Inference time

Sources: [benchmarks.py:52-147]().

## Format-Specific Considerations

### iOS Deployment with CoreML

For iOS deployment, the export system includes a specialized `iOSModel` class that handles normalization and tensor reshaping to comply with iOS requirements:

```mermaid
flowchart LR
    A["YOLOv3 Model"] --> B["iOSModel Wrapper"]
    B --> C["CoreML Conversion"]
    C --> D["Optional: Quantization"]
    D --> E[".mlmodel File"]
```

Sources: [export.py:93-163](). [export.py:533-589]().

### TensorFlow Deployment

TensorFlow exports use the `TFModel` class as an intermediary to ensure compatibility:

```mermaid
flowchart LR
    A["YOLOv3 PyTorch Model"] --> B["TFModel"]
    B --> C["Keras Model"]
    C --> D["TF Export Options"]
```

Sources: [models/tf.py:556-626](). [export.py:690-787]().

## Validation and Inference

After exporting a model, you can run inference with the exported format:

```bash
python detect.py --weights yolov5s.onnx  # ONNX Runtime or OpenCV DNN with --dnn
```

For validating the exported model's performance:

```bash
python val.py --weights yolov5s.tflite  # TensorFlow Lite
```

Sources: [export.py:27-38](). [val.py:193-487](). [segment/val.py:148-438]().

## Troubleshooting

Common issues when exporting YOLOv3 models:

1. **Missing Dependencies**: Ensure all required packages for your target format are installed.
2. **CUDA vs CPU Compatibility**: Some formats only work on specific hardware (see compatibility table).
3. **Memory Issues**: Larger models may require adjusting batch size or workspace parameters.
4. **Version Compatibility**: Ensure your dependencies match the versions listed in requirements.txt.

Sources: [export.py:20-22](). [export.py:166-200]().

## Advanced: Custom Export Integration

For advanced users who need to integrate YOLOv3 export into their own pipelines, the export system can be used programmatically:

```python
from export import run as export_run

# Export to ONNX format
exported_model_path = export_run(
    weights='yolov5s.pt',
    include=['onnx'],
    imgsz=[640, 640],
    dynamic=True,
    simplify=True
)
```

Sources: [export.py:47-90]().

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [classify/predict.py](classify/predict.py)
- [classify/val.py](classify/val.py)
- [hubconf.py](hubconf.py)
- [models/tf.py](models/tf.py)
- [segment/predict.py](segment/predict.py)
- [segment/val.py](segment/val.py)
- [utils/segment/dataloaders.py](utils/segment/dataloaders.py)
- [val.py](val.py)

</details>



This page documents the extension mechanisms available in the YOLOv3 codebase that enhance its core object detection capabilities. YOLOv3 extensions provide additional functionalities such as instance segmentation, image classification, TensorFlow compatibility, and PyTorch Hub integration. For information about the core detection functionality, see [YOLOv3 Overview](#1) and [Model Architecture](#4).

## Overview of YOLOv3 Extensions

YOLOv3 extends beyond basic object detection with several key extensions that enhance its functionality and interoperability with other frameworks.

```mermaid
flowchart TD
    subgraph "Core YOLOv3"
        core["YOLOv3 Core Detection"]
    end

    subgraph "Model Extensions"
        segment["Segmentation Extension"]
        classify["Classification Extension"]
        tf["TensorFlow Implementation"]
    end

    subgraph "Integration Extensions"
        hub["PyTorch Hub Integration"]
        benchmarks["Benchmarking Extension"]
    end

    core --> segment
    core --> classify
    core --> tf
    
    segment --> benchmarks
    classify --> benchmarks
    tf --> benchmarks
    
    core --> hub
    segment --> hub
    classify --> hub
```

YOLOv3 extensions build upon the core detection capabilities, providing specialized functionalities while maintaining the architecture's efficiency and accuracy. Each extension is designed to be modular and can be used independently.

Sources: [hubconf.py:1-468](), [segment/predict.py:1-306](), [classify/predict.py:1-242](), [models/tf.py:1-750]()

## PyTorch Hub Integration

The PyTorch Hub integration enables seamless loading and usage of YOLOv3 models through PyTorch's model repository system, simplifying model deployment.

```mermaid
sequenceDiagram
    participant User
    participant PyTorch as "torch.hub"
    participant HubConf as "hubconf.py"
    participant Model as "YOLOv3 Model"
    
    User->>PyTorch: load('ultralytics/yolov5', 'yolov5s')
    PyTorch->>HubConf: _create('yolov5s', pretrained=True)
    
    alt Pretrained model
        HubConf->>Model: DetectMultiBackend(path)
        Model-->>HubConf: Return loaded model
    else Custom model
        HubConf->>Model: DetectionModel(cfg)
        HubConf->>Model: load_state_dict(weights)
        Model-->>HubConf: Return initialized model
    end
    
    HubConf->>HubConf: Apply AutoShape wrapper if requested
    HubConf-->>PyTorch: Return model
    PyTorch-->>User: Return ready-to-use model
```

### Available Models

The following pre-trained YOLOv3 models are accessible through PyTorch Hub:

| Function | Description | Use Case |
|----------|-------------|----------|
| `custom()` | Loads custom models from specified paths | Custom-trained models |
| `yolov5n()` | Smallest YOLOv5 model | Resource-constrained environments |
| `yolov5s()` | Small YOLOv5 model | Balanced performance |
| `yolov5m()` | Medium YOLOv5 model | Improved accuracy |
| `yolov5l()` | Large YOLOv5 model | High accuracy |
| `yolov5x()` | Extra large YOLOv5 model | Maximum accuracy |
| `-6` variants | Larger input resolution variants | Enhanced accuracy for small objects |

### Usage Example

```python
import torch

# Load a pretrained model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')

# Load a custom model
custom_model = torch.hub.load('ultralytics/yolov5', 'custom', 'path/to/model.pt')
```

The Hub integration automatically handles model initialization, weight loading, and optional `AutoShape` wrapper application to simplify inference with various input formats.

Sources: [hubconf.py:15-156](), [hubconf.py:97-124]()

## Segmentation Extension

The segmentation extension enhances YOLOv3 with instance segmentation capabilities, allowing the model to predict pixel-level masks for detected objects.

```mermaid
flowchart TD
    subgraph "Segmentation Pipeline"
        input["Input Image"]
        model["SegmentationModel"]
        proto["Proto Layer"]
        preds["Detections\n(x,y,w,h,conf,cls)"]
        masks["Segmentation Masks"]
        process["process_mask/\nprocess_mask_native"]
        output["Visualized Results"]
    end

    input --> model
    model --> preds
    model --> proto
    preds --> process
    proto --> process
    process --> masks
    masks --> output
    preds --> output
```

### Key Components

1. **Segmentation Model**: Extends the base detection model with a segmentation head
   - The model outputs both bounding box predictions and prototype masks
   - Located in the `models/yolo.py` file as `SegmentationModel` class

2. **Mask Processing**:
   - `process_mask()`: Processes prototype masks with coefficients to generate instance masks
   - `process_mask_native()`: Higher accuracy version that processes masks in native resolution
   - Functions are located in `utils/segment/general.py`

3. **Inference Pipeline**:
   - Implements the full inference process including detection, mask generation, and visualization
   - Includes options for saving masks in various formats including JSON for COCO evaluation

### Usage Example

```bash
# Run YOLOv3 segmentation on images
python segment/predict.py --weights yolov5s-seg.pt --source data/images

# Run on video with specific confidence threshold
python segment/predict.py --weights yolov5s-seg.pt --source path/to/video.mp4 --conf-thres 0.3
```

The segmentation extension maintains backward compatibility with the detection API while adding mask prediction capabilities.

Sources: [segment/predict.py:68-258](), [segment/val.py:73-438](), [utils/segment/dataloaders.py:21-362]()

## Classification Extension

The classification extension adapts YOLOv3 for image classification tasks, repurposing the backbone network for multi-class image classification.

```mermaid
flowchart TD
    subgraph "Classification Pipeline"
        input["Input Image"]
        dataloader["ClassificationDataLoader"]
        model["ClassificationModel"]
        probs["Class Probabilities"]
        topk["Top-K Predictions"]
        output["Results"]
    end

    input --> dataloader
    dataloader --> model
    model --> probs
    probs --> |softmax| topk
    topk --> output
```

### Key Components

1. **Classification Model**:
   - Adapts the YOLOv3 backbone for image classification
   - Replaces the detection head with a classification head
   - Located in the `models/yolo.py` file as `ClassificationModel` class

2. **Transforms and DataLoader**:
   - Employs classification-specific transforms different from detection
   - `classify_transforms()` in `utils/augmentations.py` prepares images for classification
   - Custom dataloader in `utils/dataloaders.py` for classification datasets

3. **Inference Pipeline**:
   - Takes standard image classification inputs (images in class folders)
   - Returns probability distributions across classes
   - Returns top-k predictions (default top-5)

### Usage Example

```bash
# Run classification on images
python classify/predict.py --weights yolov5s-cls.pt --source path/to/images

# Validate classification model on a dataset
python classify/val.py --weights yolov5s-cls.pt --data path/to/dataset
```

The classification extension achieves competitive accuracy while retaining the efficiency of YOLOv3's backbone architecture.

Sources: [classify/predict.py:67-204](), [classify/val.py:52-147]()

## TensorFlow Implementation

YOLOv3 includes a complete TensorFlow/Keras implementation that parallels the PyTorch implementation, enabling deployment on TensorFlow-based platforms.

```mermaid
flowchart TD
    subgraph "PyTorch Implementation"
        pt_model["YOLOv3 PyTorch Model"]
        pt_modules["PyTorch Modules\n- Conv\n- Bottleneck\n- SPP\n- Detect"]
    end

    subgraph "TensorFlow Implementation"
        tf_model["YOLOv3 TensorFlow Model"]
        tf_modules["TF/Keras Modules\n- TFConv\n- TFBottleneck\n- TFSPP\n- TFDetect"]
        tf_utils["TF Utilities\n- activations\n- representative_dataset_gen"]
        formats["Export Formats\n- SavedModel\n- TFLite\n- TF.js"]
    end

    pt_model --> |"parse_model()"| tf_model
    pt_modules --> |"1:1 mapping"| tf_modules
    tf_model --> formats
    tf_utils --> tf_model
```

### Key Components

1. **TensorFlow Layer Equivalents**:
   - Every PyTorch layer has a TensorFlow equivalent (e.g., `Conv` → `TFConv`)
   - Custom implementation of operations to match PyTorch's behavior
   - Located in `models/tf.py`

2. **Model Conversion**:
   - `parse_model()` function converts PyTorch model definitions to TensorFlow
   - Automatically handles weight transfer between frameworks
   - Maintains architectural equivalence

3. **Export Formats**:
   - Supports various TensorFlow deployment formats:
     - TensorFlow SavedModel
     - TensorFlow GraphDef (.pb)
     - TensorFlow Lite (.tflite)
     - TensorFlow.js
     - TensorFlow Edge TPU

### Usage Example

```bash
# Export a PyTorch model to TensorFlow formats
python export.py --weights yolov5s.pt --include saved_model pb tflite tfjs

# Run TensorFlow model directly
python models/tf.py --weights yolov5s.pt
```

The TensorFlow implementation enables deployment on platforms that specifically support TensorFlow, including mobile devices (TFLite), browsers (TF.js), and edge devices (Edge TPU).

Sources: [models/tf.py:51-468](), [models/tf.py:482-750]()

## Benchmarking Extension

YOLOv3 includes comprehensive benchmarking tools to evaluate model performance across different export formats and runtime environments.

```mermaid
flowchart TD
    subgraph "Benchmarking Pipeline"
        model["YOLOv3 Model"]
        export["Export Process"]
        formats["Export Formats\n- PyTorch\n- ONNX\n- TensorRT\n- CoreML\n- TFLite\n- etc."]
        validate["Validation Process"]
        metrics["Performance Metrics\n- mAP\n- Speed\n- Size"]
        report["Benchmark Report"]
    end

    model --> export
    export --> formats
    formats --> validate
    validate --> metrics
    metrics --> report
```

### Supported Export Formats

The benchmarking extension evaluates performance across multiple formats:

| Format | Description | Platform Support |
|--------|-------------|-----------------|
| PyTorch | Native PyTorch format (.pt) | CPU, CUDA |
| TorchScript | Serialized PyTorch model | CPU, CUDA |
| ONNX | Open Neural Network Exchange | CPU, CUDA (via ONNX Runtime) |
| OpenVINO | Intel Inference Engine | CPU (Intel) |
| TensorRT | NVIDIA high-performance inference | CUDA |
| CoreML | Apple machine learning format | macOS, iOS |
| TensorFlow | TF SavedModel, GraphDef | CPU, CUDA, TPU |
| TensorFlow Lite | Mobile TF format | Mobile, Edge devices |
| TensorFlow.js | Browser-based TF | Web browsers |

### Benchmarking Process

The benchmarking extension includes:

1. **Automated Export**: Converts models to all supported formats
2. **Validation**: Runs inference on test datasets for each format
3. **Metric Calculation**: Measures accuracy (mAP), inference speed, and model size
4. **Reporting**: Generates comparison tables across formats

### Usage Example

```bash
# Run comprehensive benchmarks
python benchmarks.py --weights yolov5s.pt --img 640

# Test exports only (no inference)
python benchmarks.py --weights yolov5s.pt --test

# Benchmark only PyTorch format
python benchmarks.py --weights yolov5s.pt --pt-only
```

The benchmarking extension helps users select the optimal deployment format based on their specific requirements for accuracy, speed, and model size.

Sources: [benchmarks.py:52-147](), [benchmarks.py:150-221]()

## Integration and Interoperability

All YOLOv3 extensions maintain interoperability and can be used together in integrated workflows.

| Extension | Integration Points | Interoperability |
|-----------|-------------------|-----------------|
| PyTorch Hub | All model types | Works with detection, segmentation, and classification models |
| Segmentation | Detection | Builds on detection models by adding mask prediction |
| Classification | - | Standalone adaptation of YOLOv3 architecture |
| TensorFlow | All model types | Parallel implementation of all PyTorch models |
| Benchmarking | All export formats | Works with all model types and deployment formats |

This modular architecture allows users to select the combination of extensions that best suits their particular application requirements.

Sources: [hubconf.py:15-156](), [segment/predict.py:68-258](), [classify/predict.py:67-204](), [models/tf.py:51-468](), [benchmarks.py:52-147]()

---

# Page: Segmentation

# Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classify/predict.py](classify/predict.py)
- [classify/val.py](classify/val.py)
- [models/tf.py](models/tf.py)
- [segment/predict.py](segment/predict.py)
- [segment/val.py](segment/val.py)
- [utils/segment/dataloaders.py](utils/segment/dataloaders.py)

</details>



This document details the segmentation capabilities of YOLOv3, which extends its object detection functionality to perform instance segmentation. Unlike standard YOLOv3 object detection which outputs bounding boxes, the segmentation extension provides per-pixel masks for detected objects. For information about standard object detection, see [Inference and Detection](#3).

## 1. Segmentation Architecture

The segmentation implementation in YOLOv3 builds upon the base detection architecture by adding specialized components for mask generation.

```mermaid
flowchart TD
    subgraph "YOLOv3 Segmentation Architecture"
        input["Input Image"]
        
        subgraph "Base Detection Model"
            backbone["Backbone\nDarknet53"]
            neck["Neck\nFPN"]
            detect["Detection Head\nDetect"]
        end
        
        subgraph "Segmentation Extension"
            proto["Proto Module\nFeature Processing"]
            segment["Segment Head"]
            masks["Segmentation Masks"]
        end
        
        input --> backbone
        backbone --> neck
        neck --> detect
        neck --> proto
        
        detect --> segment
        proto --> segment
        segment --> masks
        
        subgraph "Outputs"
            boxes["Bounding Boxes"]
            classes["Class Predictions"]
            confs["Confidence Scores"]
            inst_masks["Instance Masks"]
        end
        
        segment --> boxes
        segment --> classes
        segment --> confs
        segment --> inst_masks
    end
```

Diagram: YOLOv3 Segmentation Model Architecture

Sources: [models/tf.py:410-429](), [models/yolo.py]()

The key components of the segmentation architecture include:

1. **Base Detection Model**: Standard YOLOv3 detection components including the backbone (typically Darknet53), neck (Feature Pyramid Network), and detection head.

2. **Proto Module**: Processes features from the backbone to generate prototype masks that will be combined with detection outputs.

3. **Segment Head**: Extends the detection head to output both bounding box predictions and mask coefficients.

4. **Mask Generation**: The final step that combines prototype masks with mask coefficients to create instance-level segmentation masks.

### 1.1 Segmentation Classes

```mermaid
classDiagram
    class Detect {
        +nl: int
        +no: int
        +na: int
        +grid: list
        +anchors: tensor
        +anchor_grid: tensor
        +forward()
    }
    
    class Segment {
        +nm: int
        +npr: int
        +forward()
    }
    
    class Proto {
        +cv1: Conv
        +upsample: Upsample
        +cv2: Conv
        +cv3: Conv
        +forward()
    }
    
    Detect <|-- Segment
    Segment --> Proto
```

Diagram: Segmentation Class Hierarchy

Sources: [models/tf.py:410-429](), [models/tf.py:432-445]()

The main segmentation-specific classes include:

- **Segment**: Extends the `Detect` class to add segmentation capabilities. It has additional parameters:
  - `nm`: Number of masks
  - `npr`: Number of prototypes

- **Proto**: Processes feature maps to create prototype masks, consisting of convolutional layers and upsampling.

## 2. Inference Process

```mermaid
flowchart LR
    subgraph "Segmentation Inference Pipeline"
        input["Input\n(Image/Video)"]
        preproc["Preprocessing\nResize & Normalize"]
        model["YOLOv3-Segment Model"]
        nms["Non-Maximum Suppression"]
        
        subgraph "Mask Processing"
            proto_proc["Proto Processing"]
            mask_proc["Mask Generation"]
        end
        
        post["Postprocessing\nResize Masks to Original"]
        vis["Visualization"]
        
        input --> preproc
        preproc --> model
        model --> |"Predictions\n& Proto"| nms
        model --> |"Proto"| proto_proc
        nms --> |"Filtered\nPredictions"| mask_proc
        proto_proc --> mask_proc
        mask_proc --> post
        post --> vis
    end
```

Diagram: Segmentation Inference Workflow

Sources: [segment/predict.py:70-169]()

The inference process for segmentation involves:

1. **Data Loading**: Loading images, videos, or streams for processing.
2. **Preprocessing**: Resizing and normalizing input data.
3. **Model Inference**: Forward pass through the YOLOv3-Segment model that outputs:
   - Detection predictions (boxes, confidence, class)
   - Proto tensors for mask generation
4. **Non-Maximum Suppression**: Filtering overlapping detections.
5. **Mask Processing**: Converting proto and mask coefficients to instance masks using either:
   - `process_mask`: Standard processing at lower resolution (faster)
   - `process_mask_native`: High-resolution processing (more accurate)
6. **Visualization**: Rendering the masks onto the original image.

### 2.1 Mask Processing

The mask processing depends on whether you need high-resolution (retina) masks or standard resolution:

```
# Standard mask processing
masks = process_mask(proto[i], pred[:, 6:], pred[:, :4], im.shape[2:], upsample=True)

# High-resolution (retina) mask processing
masks = process_mask_native(proto[i], det[:, 6:], det[:, :4], im0.shape[:2])
```

Sources: [segment/predict.py:174-177]()

## 3. Running Inference

YOLOv3 segmentation inference can be run using the `segment/predict.py` script with various input sources:

```bash
# Webcam
python segment/predict.py --weights yolov5s-seg.pt --source 0

# Image
python segment/predict.py --weights yolov5s-seg.pt --source img.jpg

# Video
python segment/predict.py --weights yolov5s-seg.pt --source vid.mp4

# Directory
python segment/predict.py --weights yolov5s-seg.pt --source path/
```

The main parameters for segmentation inference include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--weights` | Model weights path | yolov5s-seg.pt |
| `--source` | Input source (img, video, dir, etc.) | data/images |
| `--conf-thres` | Confidence threshold | 0.25 |
| `--iou-thres` | NMS IoU threshold | 0.45 |
| `--max-det` | Maximum detections per image | 1000 |
| `--retina-masks` | Use high-resolution mask processing | False |

Sources: [segment/predict.py:260-291]()

## 4. Data Loading for Segmentation

The segmentation system uses specialized data loaders to handle mask annotations during training and validation.

```mermaid
flowchart TD
    subgraph "Segmentation Data Processing"
        data["Dataset Files"]
        
        subgraph "Data Loading"
            load["LoadImagesAndLabelsAndMasks"]
            polygon["Polygon Annotations"]
            mask_gen["Mask Generation"]
        end
        
        subgraph "Augmentations"
            mosaic["Mosaic"]
            mixup["MixUp"]
            hsv["HSV Augmentation"]
            flip["Flips"]
        end
        
        batch["Batching & Collation"]
        
        data --> load
        load --> polygon
        polygon --> mask_gen
        
        mask_gen --> mosaic
        mosaic --> mixup
        mixup --> hsv
        hsv --> flip
        
        flip --> batch
    end
```

Diagram: Segmentation Data Processing Pipeline

Sources: [utils/segment/dataloaders.py:21-81](), [utils/segment/dataloaders.py:84-229]()

### 4.1 Mask Generation

The segmentation system converts polygon annotations to binary masks in multiple ways:

1. **Standard Masks**: Each instance gets a separate binary mask.
   ```python
   masks = polygons2masks(img.shape[:2], segments, color=1, downsample_ratio=self.downsample_ratio)
   ```

2. **Overlap Masks**: All instances are combined into a single mask with different pixel values.
   ```python
   masks, sorted_idx = polygons2masks_overlap(img.shape[:2], segments, downsample_ratio=self.downsample_ratio)
   ```

Sources: [utils/segment/dataloaders.py:179-186](), [utils/segment/dataloaders.py:303-362]()

The polygon-to-mask conversion process:

```mermaid
flowchart LR
    subgraph "Polygon to Mask Conversion"
        poly["Polygon Vertices\n[x1,y1,x2,y2,...]"]
        reshape["Reshape to\n[num_points, 2]"]
        convert["Fill Polygon\nCV2.fillPoly()"]
        resize["Downsample\nCV2.resize()"]
        mask["Binary Mask"]
        
        poly --> reshape
        reshape --> convert
        convert --> resize
        resize --> mask
    end
```

Diagram: Polygon to Mask Conversion Process

Sources: [utils/segment/dataloaders.py:303-320]()

## 5. Model Validation

The segmentation validation process evaluates both bounding box accuracy and mask quality using metrics like mAP (mean Average Precision).

```mermaid
flowchart TD
    subgraph "Segmentation Validation Process"
        data["Validation Dataset"]
        model["YOLOv3-Segment Model"]
        
        subgraph "Prediction"
            forward["Model Forward Pass"]
            nms["Non-Maximum Suppression"]
            mask_proc["Mask Processing"]
        end
        
        subgraph "Metrics Calculation"
            bbox_eval["Bounding Box Evaluation"]
            mask_eval["Mask Evaluation"]
            map_calc["mAP Calculation"]
        end
        
        results["Results\nmAP50, mAP50-95\nfor both box and mask"]
        
        data --> forward
        forward --> |"preds, protos"| nms
        nms --> mask_proc
        
        mask_proc --> bbox_eval
        mask_proc --> mask_eval
        
        bbox_eval --> map_calc
        mask_eval --> map_calc
        
        map_calc --> results
    end
```

Diagram: Segmentation Validation Workflow

Sources: [segment/val.py:148-438]()

The validation process outputs metrics for both bounding box and mask performance:

| Metric | Description |
|--------|-------------|
| Box mAP50 | Mean Average Precision at IoU 0.5 for bounding boxes |
| Box mAP50-95 | Mean Average Precision across IoU 0.5-0.95 for bounding boxes |
| Mask mAP50 | Mean Average Precision at IoU 0.5 for masks |
| Mask mAP50-95 | Mean Average Precision across IoU 0.5-0.95 for masks |

Sources: [segment/val.py:403-404]()

To run validation:

```bash
python segment/val.py --weights yolov5s-seg.pt --data coco.yaml --img 640
```

## 6. TensorFlow Implementation

The YOLOv3 segmentation system also provides a TensorFlow implementation for deployment on TensorFlow-based platforms.

```mermaid
classDiagram
    class TFDetect {
        +stride: tensor
        +nc: int
        +no: int
        +nl: int
        +na: int
        +grid: list
        +anchors: tensor
        +anchor_grid: tensor
        +call()
    }
    
    class TFSegment {
        +nm: int
        +npr: int
        +call()
    }
    
    class TFProto {
        +cv1: TFConv
        +upsample: TFUpsample
        +cv2: TFConv
        +cv3: TFConv
        +call()
    }
    
    TFDetect <|-- TFSegment
    TFSegment --> TFProto
```

Diagram: TensorFlow Segmentation Class Hierarchy

Sources: [models/tf.py:355-401](), [models/tf.py:410-429](), [models/tf.py:432-445]()

The TensorFlow implementation provides the same functionality as the PyTorch version but optimized for TensorFlow deployment platforms like TF Serving, TFLite, etc.

## 7. Summary

YOLOv3 segmentation extends the base object detection capabilities to include instance segmentation. The key enhancements include:

1. The addition of the Proto module for prototype mask generation
2. The Segment head that extends Detect to output mask coefficients
3. Specialized data loading and augmentation for mask data
4. Metrics and validation for both bounding box and mask performance

These components work together to provide accurate, real-time instance segmentation capabilities while maintaining the speed and efficiency that YOLO models are known for.

---

# Page: Classification

# Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [classify/predict.py](classify/predict.py)
- [classify/train.py](classify/train.py)
- [classify/val.py](classify/val.py)
- [hubconf.py](hubconf.py)
- [models/yolo.py](models/yolo.py)
- [segment/predict.py](segment/predict.py)
- [segment/train.py](segment/train.py)
- [utils/segment/dataloaders.py](utils/segment/dataloaders.py)
- [val.py](val.py)

</details>



## Purpose and Scope

This document covers the YOLOv3 classification system, which allows users to leverage YOLOv3 architectures for image classification tasks rather than object detection. It explains the model architecture, training process, inference pipeline, and validation methods for classification models in the YOLOv3 codebase.

The classification system enables repurposing YOLOv3 detection models by removing the detection-specific layers and adding classification-specific components, making them suitable for standard image classification tasks.

## Classification Model Architecture

The YOLOv3 classification model adapts the standard YOLOv3 detection architecture for image classification tasks by using the backbone feature extractor and replacing the detection head with a classification head.

```mermaid
flowchart TB
    subgraph "ClassificationModel Architecture"
        Input["Input Image"] --> Backbone["YOLOv3 Backbone\n(up to cutoff point)"]
        Backbone --> ClassifyHead["Classification Head\n(Classify module)"]
        ClassifyHead --> Output["Output\n(Class Probabilities)"]
    end

    subgraph "Conversion Process"
        DetModel["DetectionModel"] --> |"_from_detection_model()"| TruncateModel["Truncate model\nto backbone"]
        TruncateModel --> AddClassify["Add Classify layer"]
    end

    subgraph "Key Components"
        BaseModel["BaseModel"] --> ClassificationModel
        ClassificationModel --> FromDetection["from_detection_model()\nCreate from detection model"]
        ClassificationModel --> FromYaml["from_yaml()\nCreate from YAML config"]
    end
```

The `ClassificationModel` is defined in the codebase and can be created in two ways:
1. From an existing detection model using the backbone up to a specified cutoff point
2. From a YAML configuration file (though this is not fully implemented in the current version)

### Model Creation from Detection Model

```mermaid
sequenceDiagram
    participant Client
    participant ClassificationModel as "ClassificationModel"
    participant DetectionModel as "DetectionModel"
    participant Classify as "Classify Module"
    
    Client->>ClassificationModel: Create(model=detection_model, nc=1000, cutoff=10)
    ClassificationModel->>ClassificationModel: _from_detection_model(model, nc, cutoff)
    ClassificationModel->>DetectionModel: model.model = model.model[:cutoff]
    Note right of ClassificationModel: Truncate model to backbone only
    ClassificationModel->>Classify: Create classification head
    ClassificationModel->>ClassificationModel: Replace last layer with classification head
    ClassificationModel-->>Client: Return ClassificationModel
```

The `ClassificationModel` class extends `BaseModel` and processes images to produce class probabilities rather than bounding boxes and object detections.

Sources: [models/yolo.py:317-343]()</a>

## Training Pipeline

The classification training pipeline allows users to train models on classification datasets using the YOLOv3 backbone architecture.

```mermaid
flowchart TD
    subgraph "Classification Training Pipeline"
        Data["Dataset\n(e.g., ImageNet, CIFAR)"] --> DataLoading["create_classification_dataloader()\nLoads and augments images"]
        ModelInit["Model Initialization\nFrom weights or architecture"] --> ModelSetup["Model Setup\nClasses, parameters"]
        
        DataLoading --> TrainingLoop["Training Loop"]
        ModelSetup --> TrainingLoop
        
        TrainingLoop --> Forward["Forward Pass\nGenerate predictions"]
        Forward --> Loss["smartCrossEntropyLoss\nCompute classification loss"]
        Loss --> Backward["Backward Pass\nCompute gradients"]
        Backward --> Optimize["Optimizer Step\nUpdate model parameters"]
        Optimize --> |"Next batch"| TrainingLoop
        
        TrainingLoop --> |"End of epoch"| Validate["Validation\nCompute accuracy metrics"]
        Validate --> ModelSave["Save Model\nCheckpoint best model"]
        
        ModelSave --> |"Continue training"| TrainingLoop
        ModelSave --> |"Training complete"| FinalModel["Final Model"]
    end
```

### Key Components in Training

1. **Dataset Loading**: Uses `create_classification_dataloader()` to load and preprocess images
2. **Model Initialization**: Loads a model from weights or initializes a new one
3. **Training Loop**: Iterates through batches, computing loss and updating weights
4. **Validation**: Evaluates model performance using Top-1 and Top-5 accuracy
5. **Model Saving**: Saves best-performing models based on validation metrics

### Training Configuration Options

The training process can be customized with several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--model` | Initial weights path | `yolov5s-cls.pt` |
| `--data` | Dataset name or path | `imagenette160` |
| `--epochs` | Number of training epochs | `10` |
| `--batch-size` | Batch size | `64` |
| `--imgsz` | Input image size | `224` |
| `--optimizer` | Optimizer (SGD, Adam, AdamW, RMSProp) | `Adam` |
| `--lr0` | Initial learning rate | `0.001` |
| `--dropout` | Dropout probability | `None` |
| `--cutoff` | Model layer cutoff index for backbone | `None` |

Sources: [classify/train.py:78-313]()</a>, [classify/train.py:315-341]()</a>

## Inference Pipeline

The inference pipeline allows using trained classification models to predict class labels for new images.

```mermaid
flowchart LR
    subgraph "Classification Inference Pipeline"
        Input["Input Source\n(image, video, stream)"] --> DataLoading["Data Loading\nLoadImages, LoadStreams"]
        DataLoading --> Preprocess["Preprocess\nResize, normalize"]
        Preprocess --> Model["Model Inference\nCompute class probabilities"]
        Model --> Postprocess["Postprocess\nSort by confidence"]
        Postprocess --> Output["Output\nDisplay/save results"]
    end

    subgraph "Model Components"
        DMB["DetectMultiBackend\nLoads model appropriately"] --> ModelForward["Model Forward Pass"]
        ModelForward --> Softmax["Softmax\nConvert logits to probabilities"]
        Softmax --> Top5["Extract Top-5 predictions"]
    end
```

### Supported Input Sources

The inference system supports multiple input sources:
- Single images
- Video files
- Directories of images
- Webcams and streams
- URL links

### Inference Process

1. **Model Loading**: Uses `DetectMultiBackend` to load models in various formats
2. **Data Loading**: Handles different input sources through appropriate loaders
3. **Preprocessing**: Resizes and normalizes images before inference
4. **Prediction**: Runs model forward pass to get class probabilities
5. **Visualization**: Displays or saves results with confidence scores

Sources: [classify/predict.py:67-204]()</a>, [classify/predict.py:207-227]()</a>

## Validation and Metrics

The validation system evaluates classification model performance using standard metrics.

```mermaid
flowchart TD
    subgraph "Classification Validation Pipeline"
        Data["Validation Data"] --> DataLoading["Data Loading\nProcess validation images"]
        Model["Classification Model"] --> ModelSetup["Model Setup\nEval mode, device"]
        
        DataLoading --> ValidationLoop["Validation Loop"]
        ModelSetup --> ValidationLoop
        
        ValidationLoop --> Inference["Inference\nGenerate predictions"]
        Inference --> Metrics["Compute Metrics\nTop-1, Top-5 accuracy"]
        
        Metrics --> Results["Validation Results\nAccuracy per class"]
    end
```

### Key Metrics

| Metric | Description |
|--------|-------------|
| **Top-1 Accuracy** | Percentage of images where the highest probability class matches the ground truth |
| **Top-5 Accuracy** | Percentage of images where the ground truth is among the top 5 predicted classes |
| **Loss** | Cross-entropy loss value on the validation set |

### Per-Class Evaluation

The validation system can also provide detailed per-class metrics, showing how well the model performs on each individual class in the dataset.

Sources: [classify/val.py:53-147]()</a>

## Converting Detection Models to Classification Models

One of the key features of the YOLOv3 classification system is the ability to convert detection models to classification models by using the backbone for feature extraction and adding a classification head.

```mermaid
flowchart TB
    subgraph "Detection to Classification Conversion"
        Detection["YOLOv3 Detection Model"] --> |"Extract Backbone"| Backbone["Backbone Feature Extractor"]
        Backbone --> |"Add Classification Head"| Classification["Classification Model"]
    end

    subgraph "Implementation Details"
        FromDetection["_from_detection_model()"] --> TruncateModel["model.model = model.model[:cutoff]"]
        TruncateModel --> GetChannels["Get channel dimensions"]
        GetChannels --> ClassifyLayer["Create Classify layer\nc = Classify(ch, nc)"]
        ClassifyLayer --> ReplaceLastLayer["Replace last layer\nmodel.model[-1] = c"]
    end
```

The conversion process:
1. Takes a detection model and extracts the backbone up to a specified cutoff point
2. Determines the number of input channels for the classification head
3. Creates a new classification head (`Classify` module)
4. Replaces the last layer of the truncated model with the classification head

Sources: [models/yolo.py:317-343]()</a>, [hubconf.py:15-95]()</a>

## Usage Examples

### Training a Classification Model

```bash
# Train from a detection model, converting it to classification
python classify/train.py --model yolov5s.pt --data imagenet --epochs 5 --img 224

# Train a pre-trained classification model
python classify/train.py --model yolov5s-cls.pt --data cifar10 --epochs 10 --img 224

# Multi-GPU training
python -m torch.distributed.run --nproc_per_node 4 --master_port 2022 classify/train.py --model yolov5s-cls.pt --data imagenet --epochs 5 --img 224 --device 0,1,2,3
```

### Making Predictions

```bash
# Predict on a single image
python classify/predict.py --weights yolov5s-cls.pt --source path/to/image.jpg

# Predict on a video
python classify/predict.py --weights yolov5s-cls.pt --source path/to/video.mp4

# Predict on a directory of images
python classify/predict.py --weights yolov5s-cls.pt --source path/to/dir/
```

### Validating a Model

```bash
# Validate a model on a dataset
python classify/val.py --weights yolov5s-cls.pt --data path/to/dataset

# Validate with half-precision
python classify/val.py --weights yolov5s-cls.pt --data imagenet --half
```

Sources: [classify/train.py:1-14]()</a>, [classify/predict.py:1-29]()</a>, [classify/val.py:1-21]()</a>

## Integration with PyTorch Hub

The classification models can be loaded and used through PyTorch Hub for easy integration with other projects.

```mermaid
sequenceDiagram
    participant User
    participant Hub as "torch.hub"
    participant Model as "ClassificationModel"
    
    User->>Hub: load('ultralytics/yolov5', 'custom', 'model.pt')
    Hub->>Hub: _create()
    Hub->>Model: Attempt to load model
    alt is ClassificationModel
        Model-->>Hub: Return model with warning about AutoShape
    else is DetectionModel
        Model-->>Hub: Return model with AutoShape
    end
    Hub-->>User: Return ready-to-use model
```

### Using PyTorch Hub

```python
import torch

# Load a classification model
model = torch.hub.load('ultralytics/yolov5', 'custom', 'yolov5s-cls.pt')

# Perform inference
results = model(images)  # images should be in BCHW format
```

The system includes a warning about ClassificationModel not being fully AutoShape compatible, requiring input tensors in BCHW format (batch, channels, height, width).

Sources: [hubconf.py:15-95]()</a>, [hubconf.py:98-124]()</a>

## Limitations and Considerations

1. **AutoShape Compatibility**: ClassificationModel is not yet fully compatible with AutoShape, requiring specific tensor input format.
   
2. **YAML Configuration**: While the code structure allows for creating models from YAML configurations, this functionality is not fully implemented in the current version.

3. **Input Requirements**: Classification models expect specific input sizes and formats (e.g., 224×224 images for many pre-trained models).

4. **Resource Requirements**: Training classification models, especially on large datasets like ImageNet, requires significant computational resources.

## Common Workflows

### Converting and Fine-tuning

A common workflow is converting a pre-trained detection model to a classification model and fine-tuning it on a specific dataset:

1. Start with a pre-trained YOLOv3 detection model
2. Convert it to a classification model using `ClassificationModel`
3. Fine-tune on a target classification dataset
4. Validate performance and save the best model
5. Deploy for inference on new images

### Transfer Learning

The system supports transfer learning by allowing you to:

1. Load a pre-trained classification model
2. Reshape the final layer to match your number of classes
3. Optionally freeze early layers to preserve learned features
4. Train on your custom dataset
5. Export to various formats for deployment

Sources: [classify/train.py:143-176]()</a>

---

# Page: Utilities and Evaluation

# Utilities and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [utils/__init__.py](utils/__init__.py)
- [utils/autoanchor.py](utils/autoanchor.py)
- [utils/general.py](utils/general.py)
- [utils/loggers/wandb/wandb_utils.py](utils/loggers/wandb/wandb_utils.py)
- [utils/metrics.py](utils/metrics.py)
- [utils/plots.py](utils/plots.py)
- [utils/segment/general.py](utils/segment/general.py)
- [utils/torch_utils.py](utils/torch_utils.py)
- [utils/triton.py](utils/triton.py)

</details>



The YOLOv3 repository includes a comprehensive set of utility functions and evaluation metrics that support the entire object detection pipeline. This page documents these utilities, focusing on how they enable model training, evaluation, optimization, and visualization. For information about the training system, see [Training System](#2), and for detection capabilities, see [Inference and Detection](#3).

## Overview of Utilities and Evaluation Components

The utilities and evaluation subsystem provides essential functionality across the YOLOv3 framework, including performance metrics calculation, visualization tools, PyTorch-specific utilities, and helper functions for various tasks.

```mermaid
graph TD
    subgraph "Utilities and Evaluation Components"
        metrics["Metrics<br>metrics.py"] --> eval["Evaluation<br>mAP, Precision, Recall"]
        torch_utils["PyTorch Utilities<br>torch_utils.py"] --> device["Device Management"]
        torch_utils --> optim["Optimization"]
        torch_utils --> model_tools["Model Tools"]
        
        general["General Utilities<br>general.py"] --> file_ops["File Operations"]
        general --> env_check["Environment Checks"]
        general --> data_proc["Data Processing"]
        
        plots["Plotting<br>plots.py"] --> vis_results["Results Visualization"]
        plots --> vis_data["Data Visualization"]
        
        autoanchor["Auto Anchor<br>autoanchor.py"] --> anchor_opt["Anchor Optimization"]
        
        loggers["Loggers<br>wandb_utils.py"] --> exp_track["Experiment Tracking"]
    end
    
    subgraph "Related Components"
        eval --> training["Training System"]
        eval --> inference["Inference System"]
        
        device --> training
        device --> inference
        
        vis_results --> training
        vis_results --> inference
        
        anchor_opt --> training
        
        exp_track --> training
    end
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    classDef secondary fill:#eee,stroke:#333,stroke-width:1px;
    class metrics,torch_utils,general,plots primary;
    class eval,device,optim,model_tools,file_ops,vis_results,anchor_opt secondary;
```

Sources: [utils/metrics.py](), [utils/torch_utils.py](), [utils/general.py](), [utils/plots.py](), [utils/autoanchor.py](), [utils/loggers/wandb/wandb_utils.py]()

## Evaluation Metrics

YOLOv3 includes a comprehensive set of evaluation metrics for assessing object detection performance. These metrics are primarily defined in the `utils/metrics.py` file.

### Detection Metrics Implementation

The following diagram illustrates the relationship between key evaluation metrics and their implementation:

```mermaid
flowchart TD
    subgraph "Detection Metrics"
        iou["IoU Calculations<br>box_iou, bbox_iou"]
        ap["Average Precision<br>ap_per_class, compute_ap"]
        conf_mat["Confusion Matrix<br>ConfusionMatrix class"]
        fitness["Fitness Function<br>fitness"]
        
        iou --> ap
        ap --> fitness
        conf_mat --> eval["Evaluation Results"]
        ap --> eval
    end
    
    subgraph "Input Data"
        det["Detections<br>coordinates, confidence, class"]
        gt["Ground Truth<br>coordinates, class"]
    end
    
    subgraph "Output Metrics"
        map["mAP@0.5"]
        map95["mAP@0.5:0.95"]
        precision["Precision"]
        recall["Recall"]
        f1["F1 Score"]
    end
    
    det --> iou
    gt --> iou
    eval --> map
    eval --> map95
    eval --> precision
    eval --> recall
    eval --> f1
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class iou,ap,conf_mat,fitness primary;
```

Sources: [utils/metrics.py:28-122](), [utils/metrics.py:227-323]()

### Key Metric Functions

The metrics module provides several key functions for evaluating object detection performance:

| Function/Class | Purpose | Description |
|----------------|---------|-------------|
| `ap_per_class()` | AP calculation | Computes average precision for each class based on precision-recall curves |
| `compute_ap()` | AP computation | Core function to calculate average precision from recall and precision values |
| `box_iou()` | IoU calculation | Calculates Intersection over Union between detection and ground truth boxes |
| `bbox_iou()` | IoU variants | Supports multiple IoU variants including GIoU, DIoU, and CIoU |
| `ConfusionMatrix` | Error analysis | Class for creating and visualizing confusion matrices for detection results |
| `fitness()` | Model selection | Calculates a weighted fitness score from mAP and other metrics for model comparison |

The fitness function is particularly important as it's used for model selection during training:

```python
def fitness(x):
    # Calculates model fitness as weighted sum of metrics
    w = [0.0, 0.0, 0.1, 0.9]  # weights for [P, R, mAP@0.5, mAP@0.5:0.95]
    return (x[:, :4] * w).sum(1)
```

Sources: [utils/metrics.py:15-18](), [utils/metrics.py:29-94](), [utils/metrics.py:124-226](), [utils/metrics.py:268-290]()

### Evaluation Visualizations

The metrics module also includes functions to create visualization plots that help with model evaluation:

| Function | Purpose | Output |
|----------|---------|--------|
| `plot_pr_curve()` | Precision-Recall curve | Shows trade-off between precision and recall |
| `plot_mc_curve()` | Metric-Confidence curve | Displays how metrics vary with confidence threshold |
| `confusion_matrix.plot()` | Confusion matrix | Visualizes true vs predicted classes as a heatmap |

Sources: [utils/metrics.py:325-375](), [utils/plots.py:325-375]()

## PyTorch Utilities

The `torch_utils.py` module provides essential functionality for working with PyTorch models, including device management, model optimization, and various helper functions.

### Device and Hardware Management

```mermaid
flowchart TD
    subgraph "Device Selection and Management"
        select_device["select_device()"]
        device_count["device_count()"]
        time_sync["time_sync()"]
        
        select_device --> gpu["CUDA GPU"]
        select_device --> cpu["CPU"]
        select_device --> mps["Apple MPS"]
        
        device_count --> select_device
    end
    
    subgraph "Model Management"
        smart_DDP["smart_DDP()"]
        de_parallel["de_parallel()"]
        is_parallel["is_parallel()"]
        
        select_device --> smart_DDP
        smart_DDP --> is_parallel
        is_parallel --> de_parallel
    end
    
    subgraph "User Code"
        train["train.py"]
        detect["detect.py"]
        val["val.py"]
    end
    
    train --> select_device
    detect --> select_device
    val --> select_device
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class select_device,smart_DDP,de_parallel primary;
```

Sources: [utils/torch_utils.py:108-152](), [utils/torch_utils.py:57-70](), [utils/torch_utils.py:215-222]()

The `select_device()` function [utils/torch_utils.py:118-152]() is a core utility that:
- Intelligently selects the appropriate device (CPU, CUDA GPU, or MPS) based on availability
- Handles multi-GPU setups and device allocation
- Provides detailed information about the selected device(s)

### Model Optimization and Tools

PyTorch utilities include several functions for model initialization, optimization, and manipulation:

| Function | Purpose | Description |
|----------|---------|-------------|
| `initialize_weights()` | Model initialization | Properly initializes Conv2D, BatchNorm2d, and activation layers |
| `model_info()` | Model statistics | Prints layer information, parameter counts, and FLOP estimates |
| `fuse_conv_and_bn()` | Model optimization | Fuses Conv2D and BatchNorm2d layers for inference efficiency |
| `scale_img()` | Image preprocessing | Scales images maintaining aspect ratio for model input |
| `profile()` | Performance profiling | Measures forward/backward pass speed and memory usage |
| `smart_optimizer()` | Training optimization | Creates an optimizer with appropriate parameter groups |
| `EarlyStopping` | Training control | Monitors training to stop when no improvement is observed |
| `ModelEMA` | Model averaging | Implements Exponential Moving Average for model weights |

Sources: [utils/torch_utils.py:162-212](), [utils/torch_utils.py:224-349](), [utils/torch_utils.py:351-384](), [utils/torch_utils.py:424-484]()

The Exponential Moving Average (EMA) is particularly important for improving model stability and performance:

```mermaid
flowchart LR
    subgraph "ModelEMA Implementation"
        init["Initialize EMA<br>Copy model"]
        update["Update EMA<br>With decay factor"]
        model["Training Model<br>Updated weights"]
        
        model --> update
        init --> update
        update --> ema_model["EMA Model<br>Smoothed weights"]
    end
    
    subgraph "Training Loop"
        train_step["Training Step"]
        validation["Validation"]
        
        train_step --> model
        ema_model --> validation
    end
    
    subgraph "Final Model"
        ema_model --> deploy["Deployment Model"]
    end
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class update,ema_model primary;
```

Sources: [utils/torch_utils.py:454-484]()

## General Utilities

The `general.py` module provides a wide range of utility functions that support the entire YOLOv3 framework. These utilities can be grouped into several categories:

### File and Path Management

Functions for handling files, paths, and downloads:

| Function | Purpose |
|----------|---------|
| `check_file()` | Verifies file existence and downloads if it's a URL |
| `check_yaml()` | Searches/downloads YAML files |
| `check_dataset()` | Verifies and downloads datasets |
| `download()` | Downloads files with support for multithreading |
| `make_divisible()` | Ensures values are divisible by a specified divisor |
| `increment_path()` | Creates unique numbered paths for saving results |
| `file_size()` | Gets size of files or directories |

Sources: [utils/general.py:476-505](), [utils/general.py:611-692](), [utils/general.py:517-580]()

### Environment and System Utilities

Functions for checking and configuring the runtime environment:

| Function | Purpose |
|----------|---------|
| `set_logging()` | Configures logging with appropriate verbosity |
| `check_python()` | Verifies Python version meets requirements |
| `check_version()` | Compares version strings for compatibility checks |
| `check_online()` | Tests internet connectivity |
| `check_git_status()` | Checks if local YOLOv3 code is up to date |
| `check_requirements()` | Ensures required packages are installed |
| `check_imshow()` | Verifies environment supports image display |
| `is_jupyter()`, `is_colab()`, `is_docker()` | Environment detection functions |

Sources: [utils/general.py:123-154](), [utils/general.py:413-457](), [utils/general.py:334-388](), [utils/general.py:73-107]()

### Data Processing Utilities

Utilities for manipulating data used in detection tasks:

| Function | Purpose |
|----------|---------|
| `xyxy2xywh()`, `xywh2xyxy()` | Coordinate format conversion |
| `clip_boxes()` | Constrains boxes to image boundaries |
| `scale_boxes()` | Rescales boxes to match different image dimensions |
| `coco80_to_coco91_class()` | Converts COCO class indices |
| `labels_to_class_weights()` | Calculates class weights from labels |
| `labels_to_image_weights()` | Calculates image weights for balanced sampling |

Sources: [utils/general.py:744-770]()

### Context Managers and Decorators

Special utilities for code pattern implementation:

| Class/Function | Purpose |
|----------------|---------|
| `Profile` | Context manager for profiling code execution time |
| `Timeout` | Context manager to enforce a timeout |
| `WorkingDirectory` | Context manager to temporarily change working directory |
| `TryExcept` | Context manager for exception handling |
| `threaded` | Decorator to run a function in a separate thread |

Sources: [utils/general.py:177-203](), [utils/general.py:206-233](), [utils/general.py:235-249](), [utils/__init__.py:14-35](), [utils/__init__.py:38-55]()

## Visualization Utilities

YOLOv3 includes comprehensive visualization tools in `plots.py` for displaying detection results, training progress, and dataset characteristics.

### Detection Visualization

```mermaid
flowchart TD
    subgraph "Detection Visualization"
        plot_images["plot_images()"]
        save_one_box["save_one_box()"]
        colors["Colors class"]
        
        colors --> plot_images
        plot_images --> vis_detect["Visualized Detections"]
        save_one_box --> crop["Cropped Objects"]
    end
    
    subgraph "Input"
        img["Images"]
        targets["Detection Targets"]
        boxes["Bounding Boxes"]
    end
    
    subgraph "Training Visualization"
        plot_results["plot_results()"]
        plot_labels["plot_labels()"]
        plot_evolve["plot_evolve()"]
        plot_lr_scheduler["plot_lr_scheduler()"]
        
        plot_results --> train_plots["Training Curves"]
        plot_labels --> label_plots["Label Distributions"]
        plot_evolve --> hyp_plots["Hyperparameter Evolution"]
        plot_lr_scheduler --> lr_plot["Learning Rate Schedule"]
    end
    
    img --> plot_images
    targets --> plot_images
    boxes --> save_one_box
    img --> save_one_box
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class plot_images,plot_results,plot_labels,save_one_box primary;
```

Sources: [utils/plots.py:143-206](), [utils/plots.py:468-485](), [utils/plots.py:31-72](), [utils/plots.py:306-349]()

Key visualization functions include:

| Function | Purpose | Output |
|----------|---------|--------|
| `plot_images()` | Visualizes images with bounding boxes | Grid of annotated images |
| `plot_results()` | Plots training metrics | Training/validation curves |
| `plot_labels()` | Visualizes dataset label distributions | Label correlation plots |
| `plot_pr_curve()` | Creates precision-recall curves | PR curve for model evaluation |
| `plot_mc_curve()` | Creates metric-confidence curves | Shows metrics vs. confidence |
| `plot_evolve()` | Visualizes hyperparameter evolution | Hyperparameter importance plots |
| `save_one_box()` | Extracts detected objects | Cropped image of detected object |

Sources: [utils/plots.py:143-206](), [utils/plots.py:381-406](), [utils/plots.py:306-349](), [utils/metrics.py:329-374](), [utils/plots.py:468-485]()

### Feature Visualization

The `feature_visualization()` function [utils/plots.py:75-101]() enables visualization of intermediate feature maps from the model, which is useful for understanding what the network is learning.

## Auto-Anchor Optimization

YOLOv3 includes utilities in `autoanchor.py` for optimizing anchor boxes, a critical component for object detection performance.

```mermaid
flowchart TD
    subgraph "Anchor Optimization"
        check_anchors["check_anchors()"]
        kmean_anchors["kmean_anchors()"]
        check_anchor_order["check_anchor_order()"]
        
        check_anchors --> eval_anchors["Evaluate Existing Anchors"]
        eval_anchors --> decision{"Anchors Good?"}
        decision -->|"No"| kmean_anchors
        decision -->|"Yes"| keep["Keep Current Anchors"]
        
        kmean_anchors --> evolve["Genetic Algorithm Evolution"]
        evolve --> optimized["Optimized Anchors"]
        optimized --> check_anchor_order
        check_anchor_order --> final["Final Anchors"]
    end
    
    subgraph "Input"
        dataset["Training Dataset"]
        shapes["Object Shapes"]
    end
    
    dataset --> check_anchors
    shapes --> kmean_anchors
    
    subgraph "Model"
        model["YOLOv3 Model"]
        detect["Detect() Module"]
    end
    
    model --> check_anchors
    final --> detect
    
    classDef primary fill:#ddd,stroke:#333,stroke-width:1px;
    class check_anchors,kmean_anchors primary;
```

Sources: [utils/autoanchor.py:17-65](), [utils/autoanchor.py:68-177]()

The anchor optimization process:

1. **Anchor Evaluation** - `check_anchors()` [utils/autoanchor.py:28-65]() evaluates how well the current anchors fit the training dataset
2. **Anchor Generation** - `kmean_anchors()` [utils/autoanchor.py:68-177]() uses k-means clustering to generate better anchors
3. **Anchor Evolution** - The function further optimizes anchors using a genetic algorithm
4. **Anchor Integration** - Optimized anchors are integrated into the model for improved performance

## Integration Utilities

YOLOv3 includes utilities for integrating with external services and platforms.

### Weights & Biases Integration

The `wandb_utils.py` module provides integration with Weights & Biases for experiment tracking:

| Class/Function | Purpose |
|----------------|---------|
| `WandbLogger` | Manages logging of training runs and results to W&B |
| `log_model()` | Logs model checkpoints as W&B artifacts |
| `end_epoch()` | Commits metrics and artifacts at the end of each epoch |

Note: As indicated in the code comments, this integration is deprecated and will be removed in future releases. For current integrations, refer to [Experiment Tracking](#7.1).

Sources: [utils/loggers/wandb/wandb_utils.py:33-195]()

### Triton Inference Server Integration

The `triton.py` module enables deployment of YOLOv3 models on NVIDIA's Triton Inference Server:

| Class | Purpose |
|-------|---------|
| `TritonRemoteModel` | Wrapper for models served by Triton Inference Server |

This class supports communication over both GRPC and HTTP protocols for model inference.

Sources: [utils/triton.py:10-92]()

### Segmentation Utilities

For segmentation tasks, `utils/segment/general.py` provides specialized utilities:

| Function | Purpose |
|----------|---------|
| `crop_mask()` | Crops mask predictions to be within detected bounding boxes |
| `process_mask()` | Processes mask predictions for visualization and evaluation |
| `mask_iou()` | Computes IoU between predicted and ground truth masks |
| `masks2segments()` | Converts binary masks to polygon segments |

Sources: [utils/segment/general.py:9-159]()

## Common Usage Patterns

This section demonstrates how various utility functions are commonly used together in the YOLOv3 workflow.

### Model Evaluation Workflow

```mermaid
sequenceDiagram
    participant Model as YOLOv3 Model
    participant Val as Validation Script
    participant Metrics as metrics.py
    participant Plots as plots.py
    
    Val->>Model: Run inference on validation set
    Model-->>Val: Return predictions
    Val->>Metrics: Calculate IoU (box_iou)
    Val->>Metrics: Process matches
    Metrics->>Metrics: Calculate AP (ap_per_class)
    Metrics-->>Val: Return precision, recall, mAP
    Val->>Plots: Plot results (plot_results)
    Val->>Plots: Plot PR curve (plot_pr_curve)
    Val->>Plots: Create confusion matrix
    Val->>+Metrics: Calculate final fitness score
    Metrics-->>-Val: Return fitness value
```

Sources: [utils/metrics.py:29-94](), [utils/metrics.py:268-290](), [utils/plots.py:408-432](), [utils/metrics.py:329-350]()

### Device Selection and Model Loading

```python
# Common pattern for device selection and model loading
from utils.torch_utils import select_device, smart_inference_mode

# Select appropriate device
device = select_device('0' if torch.cuda.is_available() else 'cpu')

# Load model
model = YourModel().to(device)

# Use inference mode for better performance
@smart_inference_mode()
def detect(img):
    return model(img)
```

Sources: [utils/torch_utils.py:118-152](), [utils/torch_utils.py:36-43]()

### Optimizing Model Performance

```python
# Pattern for optimizing model performance
from utils.torch_utils import fuse_conv_and_bn, model_info, profile

# Display model info
model_info(model)

# Profile model performance
imgs = torch.zeros((1, 3, 640, 640), device=device)
profile(imgs, [model], n=100)  

# Fuse Conv+BN for inference
for m in model.modules():
    if type(m) is Conv and hasattr(m, 'bn'):
        m.conv = fuse_conv_and_bn(m.conv, m.bn)
        m.forward = m.forward_fuse
```

Sources: [utils/torch_utils.py:267-294](), [utils/torch_utils.py:162-212](), [utils/torch_utils.py:297-326]()

## Summary

The Utilities and Evaluation components of YOLOv3 provide essential functionality that supports the entire object detection pipeline. These utilities handle tasks ranging from device management and performance optimization to visualization and metrics calculation, enabling efficient training, evaluation, and deployment of models.

Key components include:
- Comprehensive evaluation metrics for object detection
- PyTorch-specific utilities for model handling and optimization
- General utilities for file operations and environment checks
- Visualization tools for results and training progress
- Auto-anchor optimization for improved model performance
- Integration utilities for external platforms and services

These utilities work together to form a cohesive framework that enhances the capabilities of the core YOLOv3 detection system.

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [utils/dataloaders.py](utils/dataloaders.py)
- [utils/downloads.py](utils/downloads.py)
- [utils/flask_rest_api/README.md](utils/flask_rest_api/README.md)
- [utils/loggers/__init__.py](utils/loggers/__init__.py)
- [utils/loggers/clearml/README.md](utils/loggers/clearml/README.md)
- [utils/loggers/comet/README.md](utils/loggers/comet/README.md)
- [utils/loggers/comet/__init__.py](utils/loggers/comet/__init__.py)
- [utils/segment/metrics.py](utils/segment/metrics.py)

</details>



This page documents how YOLOv3 integrates with external systems and platforms to enhance experiment tracking, dataset management, remote execution, hyperparameter optimization, and deployment. These integrations enable more efficient workflow management, collaboration, and model deployment in real-world applications.

For information about the training system, see [Training System](#2). For model export options, see [Model Export](#4.2).

## Overview of YOLOv3 Integration Systems

YOLOv3 offers several key integration points with external tools and platforms, allowing you to extend its capabilities beyond basic training and inference.

```mermaid
flowchart TB
    subgraph "YOLOv3 Core"
        train["Training System"]
        detect["Detection System"]
        val["Validation System"]
    end

    subgraph "Integration Layers"
        loggers["Experiment Tracking\n(utils/loggers)"]
        datasets["Dataset Integration"]
        deployment["Deployment Tools"]
        remote["Remote Execution"]
        hpo["Hyperparameter\nOptimization"]
    end

    subgraph "External Systems"
        direction LR
        tensorboard["TensorBoard"]
        wandb["Weights & Biases"]
        clearml["ClearML"]
        comet["Comet ML"]
        flask["Flask REST API"]
    end

    train --> loggers
    loggers --> tensorboard & wandb & clearml & comet
    
    datasets --> clearml & comet
    
    hpo --> clearml & comet
    
    remote --> clearml
    
    deployment --> flask
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef integration fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef external fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class train,detect,val core;
    class loggers,datasets,deployment,remote,hpo integration;
    class tensorboard,wandb,clearml,comet,flask external;
```

Sources: [utils/loggers/__init__.py:17-22](), [utils/loggers/clearml/README.md:3-19](), [utils/loggers/comet/README.md:5-18](), [utils/flask_rest_api/README.md:3-7]()

## Experiment Tracking Integrations

YOLOv3 supports multiple experiment tracking platforms that help you monitor training progress, visualize results, and compare experiments.

### Logger Architecture

The following diagram illustrates how various logging systems are initialized and integrated into the YOLOv3 training pipeline:

```mermaid
graph TD
    subgraph "Logger Initialization"
        loggers_init["Loggers.__init__()"]
        check_wandb["Check wandb availability"]
        check_clearml["Check clearml availability"]
        check_comet["Check comet_ml availability"]
        init_csv["Initialize CSV logging"]
        init_tb["Initialize TensorBoard"]
        init_wandb["Initialize WandbLogger"]
        init_clearml["Initialize ClearmlLogger"]
        init_comet["Initialize CometLogger"]
    end

    subgraph "Training Loop"
        on_train_batch_end["on_train_batch_end()"]
        on_val_end["on_val_end()"]
        on_fit_epoch_end["on_fit_epoch_end()"]
        on_train_end["on_train_end()"]
    end

    loggers_init --> check_wandb
    loggers_init --> check_clearml
    loggers_init --> check_comet
    loggers_init --> init_csv
    
    check_wandb --> |"if wandb available\nand 'wandb' in include"| init_wandb
    check_clearml --> |"if clearml available\nand 'clearml' in include"| init_clearml
    check_comet --> |"if comet_ml available\nand 'comet' in include"| init_comet
    loggers_init --> |"if 'tb' in include\nand not opt.evolve"| init_tb
    
    on_train_batch_end --> |"Log batch metrics"| log_batch["Log to active loggers"]
    on_val_end --> |"Log validation results"| log_val["Log to active loggers"]
    on_fit_epoch_end --> |"Log epoch results"| log_epoch["Log to active loggers"]
    on_train_end --> |"Log final model\nand results"| log_end["Log to active loggers"]
```

Sources: [utils/loggers/__init__.py:65-144](), [utils/loggers/__init__.py:158-331]()

### Supported Platforms

YOLOv3 integrates with the following experiment tracking platforms:

| Platform | Purpose | Key Features | Environment Variables |
|----------|---------|--------------|----------------------|
| **CSV** (default) | Basic metric logging | Stores metrics in results.csv | Always enabled |
| **TensorBoard** | Local visualization | Real-time metric graphs, model architecture visualization | N/A |
| **Weights & Biases** | Cloud-based experiment tracking | Project management, experiment comparison, artifact storage | `WANDB_API_KEY`, `WANDB_PROJECT` |
| **ClearML** | MLOps platform | Experiment tracking, dataset versioning, remote execution | N/A |
| **Comet ML** | Experiment management | Hyperparameter tracking, model comparison, dataset versioning | `COMET_API_KEY`, `COMET_PROJECT_NAME` |

Sources: [utils/loggers/__init__.py:17-18](), [utils/loggers/__init__.py:96-143]()

### Setting Up Experiment Tracking

The logger system in YOLOv3 is designed to be modular, allowing you to use multiple logging platforms simultaneously. Loggers are initialized in the `Loggers` class in [utils/loggers/__init__.py:65-143]().

To enable or disable specific loggers, use the `--include` command-line argument, which accepts a comma-separated list of logger names:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include tb,wandb
```

#### Tracked Information

YOLOv3 automatically logs the following information to enabled platforms:

- **Hyperparameters**: Model configuration, batch size, image size, learning rates, etc.
- **Training Metrics**: Box loss, object loss, classification loss
- **Validation Metrics**: Precision, recall, mAP@0.5, mAP@0.5:0.95
- **Performance Visualizations**: Confusion matrix, PR curves, F1 curves
- **Sample Predictions**: Example detections on validation images
- **Model Checkpoints**: Saved model weights (configurable)

Sources: [utils/loggers/__init__.py:79-93](), [utils/loggers/__init__.py:184-246](), [utils/loggers/clearml/README.md:74-85](), [utils/loggers/comet/README.md:74-81]()

## ClearML Integration

ClearML is an open-source MLOps platform that provides experiment tracking, dataset management, and remote execution capabilities.

### Setup and Configuration

1. Install the ClearML package:
   ```bash
   pip install clearml>=1.2.0
   ```

2. Connect to ClearML server (hosted service or self-hosted):
   ```bash
   clearml-init
   ```

3. ClearML integration is automatically enabled when the package is installed. If needed, you can explicitly include it:
   ```bash
   python train.py --img 640 --batch 16 --epochs 3 --data coco128.yaml --weights yolov3.pt --include clearml
   ```

Sources: [utils/loggers/clearml/README.md:22-46](), [utils/loggers/clearml/README.md:48-57]()

### Dataset Management with ClearML

ClearML allows versioning and sharing datasets between team members and across environments.

To upload a dataset to ClearML:

1. Ensure your dataset follows the standard YOLO structure with a YAML configuration file
2. Use the `clearml-data` command:
   ```bash
   cd ../datasets/coco128
   clearml-data sync --project "YOLO Datasets" --name coco128 --folder .
   ```

To use a ClearML dataset in training:

```bash
python train.py --img 640 --batch 16 --epochs 3 --data clearml://<your_dataset_id> --weights yolov3.pt
```

Sources: [utils/loggers/clearml/README.md:90-150]()

### Remote Execution with ClearML

ClearML Agent allows executing YOLOv3 training jobs on remote machines:

1. Set up ClearML Agent on a remote machine:
   ```bash
   clearml-agent daemon --queue <queue_name>
   ```

2. Modify your script to enqueue tasks for remote execution:
   ```python
   # Add to train.py after logger initialization
   if loggers.clearml:
       loggers.clearml.task.execute_remotely(queue_name="my_queue")
   ```

Sources: [utils/loggers/clearml/README.md:171-224]()

## Comet ML Integration

Comet ML is an experiment tracking platform that helps track, compare, explain, and optimize experiments and models.

### Setup and Configuration

1. Install Comet ML:
   ```bash
   pip install comet_ml
   ```

2. Configure Comet ML credentials using either:
   - Environment variables:
     ```bash
     export COMET_API_KEY=YOUR_API_KEY
     export COMET_PROJECT_NAME=YOUR_PROJECT_NAME
     ```
   - `.comet.config` file:
     ```
     [comet]
     api_key=YOUR_API_KEY
     project_name=YOUR_PROJECT_NAME
     ```

3. Run training normally - Comet ML logging will be active if properly configured:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt
   ```

Sources: [utils/loggers/comet/README.md:20-58](), [utils/loggers/comet/__init__.py:18-26](), [utils/loggers/comet/__init__.py:36-58]()

### Customizing Comet ML Logging

Comet ML logging can be customized using environment variables:

```bash
# Set offline mode (no internet connection required)
export COMET_MODE=offline

# Log model predictions with bounding boxes (enabled by default)
export COMET_LOG_PREDICTIONS=true

# Set the maximum number of prediction images to log
export COMET_MAX_IMAGE_UPLOADS=100

# Log per-class metrics
export COMET_LOG_PER_CLASS_METRICS=true
```

To log model predictions during validation, use the `--bbox_interval` argument:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --bbox_interval 2
```

Sources: [utils/loggers/comet/README.md:93-153](), [utils/loggers/comet/__init__.py:38-58]()

### Dataset Management with Comet ML

Upload your dataset to Comet ML as an artifact:

```bash
python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --upload_dataset
```

To use a dataset stored in Comet ML:

```yaml
# In your dataset YAML file
path: "comet://<workspace name>/<artifact name>:<version>"
train: images/train
val: images/val
```

Sources: [utils/loggers/comet/README.md:168-215](), [utils/loggers/comet/__init__.py:249-261](), [utils/loggers/comet/__init__.py:351-406]()

## Weights & Biases (W&B) Integration

Weights & Biases is a machine learning experiment tracking platform that helps track experiments, visualize results, and collaborate with team members.

### Setup and Configuration

1. W&B integration is automatically initialized if the package is installed and credentials are set up:
   ```bash
   pip install wandb
   wandb login
   ```

2. Run training with W&B enabled:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include wandb
   ```

Sources: [utils/loggers/__init__.py:30-43](), [utils/loggers/__init__.py:111-116]()

## TensorBoard Integration

TensorBoard provides local visualization of training metrics and model architecture.

### Setup and Configuration

1. TensorBoard integration is automatically initialized if the package is installed:
   ```bash
   pip install tensorboard
   ```

2. Run training with TensorBoard enabled (enabled by default):
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --include tb
   ```

3. Start TensorBoard to view the results:
   ```bash
   tensorboard --logdir runs/train
   ```

Sources: [utils/loggers/__init__.py:20-29](), [utils/loggers/__init__.py:104-109]()

## Flask REST API Integration

YOLOv3 includes a Flask-based REST API for serving predictions over HTTP.

```mermaid
sequenceDiagram
    participant Client
    participant FlaskAPI as "Flask REST API"
    participant YOLOv3 as "YOLOv3 Model"
    
    Client->>FlaskAPI: POST /v1/object-detection/yolov3<br>(with image)
    FlaskAPI->>YOLOv3: Load model (if first request)
    FlaskAPI->>YOLOv3: Preprocess image
    YOLOv3->>FlaskAPI: Prediction results
    FlaskAPI->>FlaskAPI: Format JSON response
    FlaskAPI->>Client: JSON response with detections
```

### Setup and Configuration

1. Install required packages:
   ```bash
   pip install Flask torch torchvision
   ```

2. Start the API server:
   ```bash
   python utils/flask_rest_api/restapi.py --port 5000
   ```

3. Send prediction requests:
   ```bash
   curl -X POST -F image=@path/to/image.jpg 'http://localhost:5000/v1/object-detection/yolov3'
   ```

4. The API returns detection results in JSON format:
   ```json
   [
     {
       "class": 0,
       "confidence": 0.8900438547,
       "height": 0.9318675399,
       "name": "person",
       "width": 0.3264600933,
       "xcenter": 0.7438579798,
       "ycenter": 0.5207948685
     }
   ]
   ```

Sources: [utils/flask_rest_api/README.md:3-96]()

## Integration Architecture

The following diagram shows how the integration systems are initialized and used within the YOLOv3 codebase:

```mermaid
graph TD
    subgraph "Training Entry Point"
        train_main["train.py:main()"]
        train_init["Initialize training"]
        loggers_init["Loggers.__init__()\nutils/loggers/__init__.py"]
    end
    
    subgraph "Logger Components"
        csv_log["CSV Logger"]
        tb_log["TensorBoard\nSummaryWriter"]
        wandb_log["WandbLogger\nwandb_utils.py"]
        clearml_log["ClearmlLogger\nclearml_utils.py"]
        comet_log["CometLogger\ncomet/__init__.py"]
    end
    
    subgraph "Callback Methods"
        on_pretrain["on_pretrain_routine_end()"]
        on_batch["on_train_batch_end()"]
        on_val["on_val_end()"]
        on_epoch["on_fit_epoch_end()"]
        on_train_end["on_train_end()"]
    end
    
    train_main --> train_init
    train_init --> loggers_init
    
    loggers_init --> csv_log
    loggers_init --> |"if 'tb' in include"| tb_log
    loggers_init --> |"if wandb and 'wandb' in include"| wandb_log
    loggers_init --> |"if clearml and 'clearml' in include"| clearml_log
    loggers_init --> |"if comet_ml and 'comet' in include"| comet_log
    
    train_init --> on_pretrain
    train_init --> on_batch
    train_init --> on_val
    train_init --> on_epoch
    train_init --> on_train_end
    
    on_pretrain --> dataset_upload["Upload dataset artifacts\n(if enabled)"]
    on_batch --> log_metrics["Log batch metrics\n(if enabled)"]
    on_val --> log_val["Log validation metrics\nConfusion matrix\nPrediction examples"]
    on_epoch --> log_epoch["Log epoch metrics\nUpdate best results"]
    on_train_end --> log_final["Log final model\nand results"]
    
    dataset_upload --> |"ClearML/Comet"| remote_datasets["Remote dataset storage"]
    log_metrics --> |"All enabled loggers"| metrics_db["Metrics storage"]
    log_val --> |"All enabled loggers"| val_viz["Validation visualizations"]
    log_epoch --> |"All enabled loggers"| epoch_metrics["Epoch metrics storage"]
    log_final --> |"All enabled loggers"| model_registry["Model registry"]
```

Sources: [utils/loggers/__init__.py:65-143](), [utils/loggers/__init__.py:158-331](), [utils/loggers/comet/__init__.py:66-556]()

## Hyperparameter Optimization

Both ClearML and Comet ML provide hyperparameter optimization (HPO) capabilities that integrate with YOLOv3.

### ClearML Hyperparameter Optimization

1. Edit the HPO script at `utils/loggers/clearml/hpo.py` with your template task ID
2. Run the script:
   ```bash
   python utils/loggers/clearml/hpo.py
   ```

Sources: [utils/loggers/clearml/README.md:152-170]()

### Comet ML Hyperparameter Optimization

1. Create a JSON configuration file for your sweep:
   ```json
   {
     "spec": {
       "maxCombo": 10,
       "objective": "minimize",
       "metric": "metrics/mAP_0.5",
       "algorithm": "bayes",
       "parameters": {
         "lr0": { "type": "float", "min": 0.001, "max": 0.01 },
         "momentum": { "type": "float", "min": 0.85, "max": 0.95 }
       }
     },
     "name": "YOLOv3 Hyperparameter Sweep",
     "trials": 1
   }
   ```

2. Run the sweep:
   ```bash
   python utils/loggers/comet/hpo.py --comet_optimizer_config config.json
   ```

Sources: [utils/loggers/comet/README.md:226-267]()

## Summary of Integration Capabilities

The following table summarizes the key capabilities of each integration platform:

| Feature | TensorBoard | W&B | ClearML | Comet ML | Flask API |
|---------|------------|------|---------|----------|-----------|
| Experiment Tracking | ✓ | ✓ | ✓ | ✓ | - |
| Metric Visualization | ✓ | ✓ | ✓ | ✓ | - |
| Model Registry | - | ✓ | ✓ | ✓ | - |
| Dataset Versioning | - | ✓ | ✓ | ✓ | - |
| Remote Execution | - | - | ✓ | - | - |
| Hyperparameter Optimization | - | - | ✓ | ✓ | - |
| Collaboration | - | ✓ | ✓ | ✓ | - |
| Model Deployment | - | - | - | - | ✓ |

Sources: [utils/loggers/__init__.py:17-22](), [utils/loggers/clearml/README.md:11-19](), [utils/loggers/comet/README.md:11-18](), [utils/flask_rest_api/README.md:3-7]()

---

# Page: Experiment Tracking

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [export.py](export.py)
- [utils/downloads.py](utils/downloads.py)
- [utils/flask_rest_api/README.md](utils/flask_rest_api/README.md)
- [utils/loggers/clearml/README.md](utils/loggers/clearml/README.md)
- [utils/loggers/clearml/clearml_utils.py](utils/loggers/clearml/clearml_utils.py)
- [utils/loggers/comet/README.md](utils/loggers/comet/README.md)
- [utils/loggers/comet/__init__.py](utils/loggers/comet/__init__.py)
- [utils/segment/metrics.py](utils/segment/metrics.py)

</details>



This document covers the experiment tracking systems available in the YOLOv3 codebase. Experiment tracking allows developers to monitor, log, and compare training runs while keeping a record of hyperparameters, metrics, models, and other artifacts. YOLOv3 integrates with popular experiment tracking platforms including ClearML and Comet ML to streamline the development workflow and enable reproducible research.

For model deployment using the Flask REST API, see [REST API and Deployment](#7.2).

## Table of Contents

## 1. Overview of Experiment Tracking in YOLOv3

Experiment tracking in YOLOv3 provides several key capabilities:

- Automatic logging of training and validation metrics
- Hyperparameter tracking
- Model checkpoint saving and versioning
- Visual artifacts like confusion matrices and predictions
- Dataset versioning and lineage tracking
- Remote experiment execution

The YOLOv3 codebase integrates with third-party experiment tracking platforms through a modular logging system.

```mermaid
flowchart TD
    subgraph "YOLOv3 Training"
        train["train.py"]
        metrics["Metrics Collection"]
        hyperparams["Hyperparameters"]
        checkpoints["Model Checkpoints"]
        images["Debug Images"]
    end

    subgraph "Experiment Tracking"
        loggers["Loggers"]
        clearml["ClearML Logger"]
        comet["Comet Logger"]
    end

    subgraph "Platforms"
        clearml_platform["ClearML Platform"]
        comet_platform["Comet Platform"] 
    end

    train --> metrics
    train --> hyperparams
    train --> checkpoints
    train --> images
    
    metrics --> loggers
    hyperparams --> loggers
    checkpoints --> loggers
    images --> loggers
    
    loggers --> clearml
    loggers --> comet
    
    clearml --> clearml_platform
    comet --> comet_platform

    class train,metrics,loggers primary;
```

Sources: [utils/loggers/clearml/clearml_utils.py:62-175](), [utils/loggers/comet/__init__.py:66-555]()

## 2. Supported Platforms

YOLOv3 currently supports integration with the following experiment tracking platforms:

| Platform | Key Features | Configuration Method |
|----------|--------------|---------------------|
| ClearML  | Experiment management, dataset versioning, remote execution, hyperparameter optimization | Environment variables and command line arguments |
| Comet ML | Experiment tracking, model registry, custom panels for visualizations, hyperparameter optimization | Environment variables, configuration file, command line arguments |

### 2.1 Integration Architecture

The experiment tracking integration follows a callback-based architecture where logger instances are initialized at the start of training and various events during training trigger logging actions.

```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Loggers as "Loggers Class"
    participant TrackerInstance as "Logger Instance"
    participant Platform as "Tracking Platform"

    Train->>Loggers: Initialize loggers
    Loggers->>TrackerInstance: Create platform instance
    TrackerInstance->>Platform: Connect and authenticate
    
    rect rgb(240, 240, 240)
        note right of Train: Training Loop
        Train->>Train: Execute training epoch
        Train->>TrackerInstance: on_train_epoch_start()
        Train->>Train: Process batches
        Train->>TrackerInstance: on_train_batch_end(metrics)
        Train->>TrackerInstance: on_train_epoch_end()
    end
    
    rect rgb(240, 240, 240)
        note right of Train: Validation Loop
        Train->>Train: Execute validation
        Train->>TrackerInstance: on_val_start()
        Train->>Train: Process validation batches
        Train->>TrackerInstance: on_val_batch_end(images, targets, predictions)
        Train->>TrackerInstance: on_val_end(metrics)
    end
    
    Train->>TrackerInstance: on_fit_epoch_end(results)
    Train->>TrackerInstance: on_model_save(checkpoint)
    
    TrackerInstance->>Platform: Log metrics
    TrackerInstance->>Platform: Log images
    TrackerInstance->>Platform: Log models
    TrackerInstance->>Platform: Log hyperparameters

    Train->>TrackerInstance: finish_run()
```

Sources: [utils/loggers/clearml/clearml_utils.py:74-174](), [utils/loggers/comet/__init__.py:69-555]()

## 3. ClearML Integration

ClearML is an open-source MLOps platform that provides experiment tracking, dataset versioning, and remote execution capabilities.

### 3.1 Setup and Configuration

To use ClearML with YOLOv3:

1. Install the ClearML package:
   ```bash
   pip install clearml>=1.2.0
   ```

2. Configure ClearML credentials using:
   ```bash
   clearml-init
   ```

3. You can now run YOLOv3 training with automatic ClearML logging:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt
   ```

By default, experiments are logged to the "YOLOv3" project. You can customize the project and experiment name using `--project` and `--name` arguments.

Sources: [utils/loggers/clearml/README.md:25-46](), [utils/loggers/clearml/README.md:47-72]()

### 3.2 ClearML Logger Implementation

The `ClearmlLogger` class handles the integration with ClearML:

```mermaid
classDiagram
    class ClearmlLogger {
        +clearml: module
        +task: Task
        +data_dict: dict
        +current_epoch: int
        +current_epoch_logged_images: set
        +max_imgs_to_log_per_epoch: int
        +bbox_interval: int
        +__init__(opt, hyp)
        +log_debug_samples(files, title)
        +log_image_with_boxes(image_path, boxes, class_names, image, conf_threshold)
        +construct_dataset(clearml_info_string)
    }
```

Key functionality:

1. **Task Initialization**: Creates a ClearML Task to track the experiment
2. **Hyperparameter Logging**: Logs model hyperparameters
3. **Image Logging**: Logs debug samples and images with bounding boxes
4. **Dataset Integration**: Supports using datasets from ClearML Data

Sources: [utils/loggers/clearml/clearml_utils.py:62-174]()

### 3.3 Dataset Management with ClearML

ClearML provides dataset versioning capabilities that integrate with YOLOv3:

1. **Uploading a Dataset**:
   ```bash
   cd ../datasets/your_dataset
   clearml-data sync --project "YOLO Datasets" --name your_dataset --folder .
   ```

2. **Using a ClearML Dataset**:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data clearml://your_dataset_id --weights yolov3.pt
   ```

The dataset ID is automatically tracked as part of your experiment.

Sources: [utils/loggers/clearml/README.md:88-152]()

### 3.4 Hyperparameter Optimization

ClearML supports hyperparameter optimization through:

1. A sample script at `utils/loggers/clearml/hpo.py`
2. Integration with various optimization strategies (e.g., RandomSearch, Optuna)

To run hyperparameter optimization:
```bash
python utils/loggers/clearml/hpo.py
```

Sources: [utils/loggers/clearml/README.md:153-170]()

### 3.5 Remote Execution

ClearML Agent enables running experiments on remote machines:

1. **Setup**: Run `clearml-agent daemon --queue your_queue_name` on a remote machine
2. **Execution**: You can enqueue tasks from the UI or programmatically

To execute a task remotely via code, add:
```python
loggers.clearml.task.execute_remotely(queue_name="my_default_queue")
```

ClearML also provides autoscalers for cloud-based resource management.

Sources: [utils/loggers/clearml/README.md:171-225]()

## 4. Comet ML Integration

Comet ML is a platform for tracking, comparing, explaining, and optimizing experiments and models.

### 4.1 Setup and Configuration

To use Comet ML with YOLOv3:

1. Install the Comet ML package:
   ```bash
   pip install comet_ml
   ```

2. Configure Comet ML credentials using either:
   - Environment variables:
     ```bash
     export COMET_API_KEY=YOUR_COMET_API_KEY
     export COMET_PROJECT_NAME=YOUR_COMET_PROJECT_NAME
     ```
   - Comet configuration file:
     ```
     [comet]
     api_key=YOUR_API_KEY
     project_name=YOUR_PROJECT_NAME
     ```

3. Run YOLOv3 training with automatic Comet ML logging:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt
   ```

Sources: [utils/loggers/comet/README.md:21-50]()

### 4.2 Comet Logger Implementation

The `CometLogger` class handles the integration with Comet ML:

```mermaid
classDiagram
    class CometLogger {
        +experiment: Experiment
        +data_dict: dict
        +job_type: str
        +opt: object
        +hyp: dict
        +save_model: bool
        +log_batch_metrics: bool
        +upload_dataset: bool
        +comet_log_predictions: bool
        +__init__(opt, hyp, run_id, job_type)
        +_get_experiment(mode, experiment_id)
        +log_metrics(log_dict)
        +log_parameters(log_dict)
        +log_asset(asset_path)
        +log_model(path, opt, epoch, fitness_score)
        +log_predictions(image, labels, path, shape, pred)
        +upload_dataset_artifact()
        +download_dataset_artifact(artifact_path)
        +on_train_batch_end(log_dict, step)
        +on_val_end(nt, tp, fp, p, r, f1, ap, ap50, ap_class, confusion_matrix)
        +finish_run()
    }
```

Key functionality:

1. **Experiment Creation**: Creates a Comet Experiment for tracking
2. **Metric Logging**: Logs training and validation metrics
3. **Asset Management**: Logs model checkpoints, images, and other assets
4. **Dataset Integration**: Supports dataset artifacts
5. **Callback Methods**: Implements methods for various training and validation events

Sources: [utils/loggers/comet/__init__.py:66-555]()

### 4.3 Automatic Logging Features

Comet ML automatically logs the following during YOLOv3 training:

1. **Metrics**:
   - Box Loss, Object Loss, Classification Loss (training and validation)
   - mAP₀.₅, mAP₀.₅:₀.₉₅ (validation)
   - Precision and Recall (validation)

2. **Parameters**:
   - All model hyperparameters
   - All command-line options

3. **Visualizations**:
   - Confusion matrix
   - PR and F1 curves
   - Class correlograms

Sources: [utils/loggers/comet/README.md:72-92]()

### 4.4 Configuring Comet Logging

You can customize Comet logging using environment variables:

```bash
# Comet Logging Configuration
export COMET_MODE=online                       # 'online' or 'offline'
export COMET_MODEL_NAME=YOUR_MODEL_NAME        # Name for the saved model
export COMET_LOG_CONFUSION_MATRIX=false        # Disable confusion matrix logging
export COMET_MAX_IMAGE_UPLOADS=NUMBER          # Max prediction images to log
export COMET_LOG_PER_CLASS_METRICS=true        # Log per-class metrics
export COMET_LOG_BATCH_LEVEL_METRICS=true      # Log batch-level metrics
export COMET_LOG_PREDICTIONS=true              # Enable prediction logging
```

Sources: [utils/loggers/comet/README.md:93-107]()

### 4.5 Dataset Management with Comet

Comet provides dataset artifact management:

1. **Uploading a Dataset**:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt --upload_dataset
   ```

2. **Using a Comet Dataset**:
   ```yaml
   # contents of artifact.yaml
   path: "comet://<workspace name>/<artifact name>:<artifact version or alias>"
   train: images/train
   val: images/val
   # ... other dataset configurations
   ```

   Then use this config file:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data artifact.yaml --weights yolov3.pt
   ```

Sources: [utils/loggers/comet/README.md:168-216]()

### 4.6 Resuming Training

You can resume a training run using the Comet Run Path:

```bash
python train.py --resume "comet://YOUR_WORKSPACE/YOUR_PROJECT/EXPERIMENT_ID"
```

This restores the model state, hyperparameters, and downloads necessary artifacts.

Sources: [utils/loggers/comet/README.md:217-225]()

### 4.7 Hyperparameter Optimization

Comet's Optimizer can be used for hyperparameter tuning:

1. Create a JSON config file for the sweep (e.g., `optimizer_config.json`)
2. Run the sweep with the `hpo.py` script:
   ```bash
   python utils/loggers/comet/hpo.py --comet_optimizer_config utils/loggers/comet/optimizer_config.json
   ```

For parallel execution:
```bash
comet optimizer -j utils/loggers/comet/hpo.py NUMBER_OF_WORKERS utils/loggers/comet/optimizer_config.json
```

Sources: [utils/loggers/comet/README.md:226-282]()

## 5. Integration Points in YOLOv3 Codebase

The experiment tracking systems are integrated at several key points in the YOLOv3 codebase:

```mermaid
flowchart TD
    train["train.py\n(Main Training Loop)"]
    val["val.py\n(Validation Loop)"]
    detect["detect.py\n(Inference)"]
    
    subgraph "Logger Integration"
        init["Logger Initialization"]
        train_callbacks["Training Callbacks"]
        val_callbacks["Validation Callbacks"]
        artifact_callbacks["Artifact Callbacks"]
    end
    
    train --> init
    init --> train_callbacks
    train --> val
    val --> val_callbacks
    train --> artifact_callbacks
    
    subgraph "Tracked Information"
        metrics["Metrics\n- Loss values\n- mAP\n- Precision/Recall"]
        hp["Hyperparameters\n- Learning rate\n- Batch size\n- Augmentation params"]
        artifacts["Artifacts\n- Model checkpoints\n- Predictions\n- Confusion matrices"]
        datasets["Datasets\n- Version information\n- Metadata"]
    end
    
    train_callbacks --> metrics
    train_callbacks --> hp
    val_callbacks --> metrics
    artifact_callbacks --> artifacts
    init --> datasets

    class train,val,init primary;
```

Sources: [utils/loggers/clearml/clearml_utils.py:74-174](), [utils/loggers/comet/__init__.py:69-555]()

### 5.1 Callback Lifecycle

The experiment trackers implement a callback-based system with the following lifecycle events:

| Event | Description | Triggers |
|-------|-------------|----------|
| `__init__` | Initialize logger | Start of training |
| `on_pretrain_routine_end` | End of pre-training setup | After dataset preparation |
| `on_train_start` | Start of training | Before first epoch |
| `on_train_epoch_start` | Start of a training epoch | Before each epoch |
| `on_train_batch_end` | End of a training batch | After each batch |
| `on_train_epoch_end` | End of a training epoch | After each epoch |
| `on_val_start` | Start of validation | Before validation |
| `on_val_batch_end` | End of a validation batch | After each validation batch |
| `on_val_end` | End of validation | After validation |
| `on_fit_epoch_end` | End of a training+validation cycle | After each epoch's validation |
| `on_model_save` | Model saving | When model is saved |
| `on_train_end` | End of training | After all epochs |
| `finish_run` | Clean up and finalize | End of script |

Sources: [utils/loggers/clearml/clearml_utils.py:74-174](), [utils/loggers/comet/__init__.py:422-555]()

## 6. Best Practices

### 6.1 Choosing an Experiment Tracking Platform

Consider these factors when choosing between ClearML and Comet ML:

- **ClearML** is well-suited for teams requiring extensive MLOps capabilities including remote execution
- **Comet ML** offers rich visualization features and an intuitive UI for experiment comparison

### 6.2 Recommended Workflow

For effective experiment tracking with YOLOv3:

1. **Set up your platform** of choice with proper authentication
2. **Structure your experiments** using meaningful project and experiment names
3. **Version your datasets** using platform-specific features
4. **Utilize hyperparameter optimization** for model tuning
5. **Compare experiments** using the platform's visualization tools
6. **Save and tag models** for future reference

### 6.3 Performance Considerations

To minimize the impact of experiment tracking on training performance:

- Adjust image upload frequency with `--bbox_interval` or environment variables
- For large-scale training, consider using offline mode with periodic uploads
- Be mindful of network bandwidth when running in environments with limited connectivity

## 7. Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Authentication failures | Verify API keys are correctly set up |
| Missing metrics | Check logger initialization and callback connections |
| High network usage | Reduce image logging frequency |
| Failed dataset uploads | Ensure correct dataset structure and permissions |
| Missing model checkpoints | Enable model saving with appropriate save intervals |

## 8. Summary

YOLOv3's experiment tracking integrations provide comprehensive capabilities for monitoring, comparing, and optimizing training runs. By leveraging either ClearML or Comet ML, users can:

- Track metrics and hyperparameters
- Visualize training progress and results
- Manage datasets and model versions
- Optimize hyperparameters
- Run experiments remotely

These capabilities enable more efficient model development and facilitate collaboration among team members.

---

# Page: REST API and Deployment

# REST API and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [detect.py](detect.py)
- [utils/docker/Dockerfile](utils/docker/Dockerfile)
- [utils/docker/Dockerfile-arm64](utils/docker/Dockerfile-arm64)
- [utils/docker/Dockerfile-cpu](utils/docker/Dockerfile-cpu)
- [utils/flask_rest_api/README.md](utils/flask_rest_api/README.md)
- [utils/loggers/clearml/README.md](utils/loggers/clearml/README.md)
- [utils/loggers/comet/README.md](utils/loggers/comet/README.md)

</details>



This document explains how to deploy YOLOv3 models as a service using Flask REST API and Docker containerization. For information about model export formats for deployment, see [Model Export](#4.2).

## 1. Overview of Deployment Options

YOLOv3 offers several deployment methods to integrate the object detection capabilities into production systems. This page focuses on REST API deployment using Flask and containerization using Docker.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        rest["REST API (Flask)"]
        docker["Docker Containers"]
        dockerCPU["CPU-optimized Docker"]
        dockerARM["ARM64 Docker<br>(Raspberry Pi, Jetson, M1)"]
    end

    subgraph "Inference"
        detect["Detection System<br>detect.py"]
    end

    subgraph "Model"
        ptModel["PyTorch Model (.pt)"]
        exportedModels["Exported Models<br>(.onnx, .tflite, etc.)"]
    end

    ptModel --> detect
    exportedModels --> detect
    detect --> rest
    detect --> docker
    docker --> dockerCPU
    docker --> dockerARM

    classDef primary stroke-width:2px;
    class rest,docker,detect primary;
```

Sources: [detect.py](), [utils/flask_rest_api/README.md](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()

## 2. Flask REST API

The Flask REST API provides a simple way to expose YOLOv3 models over HTTP, allowing other applications to send images for processing and receive detection results in JSON format.

### 2.1 API Architecture

```mermaid
sequenceDiagram
    participant Client
    participant "Flask Server" as Flask
    participant "YOLO Model" as Model
    
    Client->>Flask: POST /v1/object-detection/yolov3 with image
    Flask->>Model: Process image with YOLOv3
    Model->>Flask: Return detections
    Flask->>Client: JSON response with detections
    
    Note over Flask,Model: Detection includes class, confidence, and bounding box coordinates
```

Sources: [utils/flask_rest_api/README.md]()

### 2.2 API Implementation

The REST API is implemented using Flask and exposes an endpoint for object detection. The core functionality leverages the `detect.py` script's object detection capabilities.

```mermaid
classDiagram
    class FlaskAPI {
        +run(host, port)
        +predict_endpoint()
    }
    
    class DetectMultiBackend {
        +warmup()
        +forward()
    }
    
    class NonMaxSuppression {
        +non_max_suppression()
    }
    
    FlaskAPI --> DetectMultiBackend: loads model
    FlaskAPI --> NonMaxSuppression: filters detections
```

Sources: [detect.py:166-167](), [utils/flask_rest_api/README.md]()

### 2.3 API Setup and Usage

To run the API server:

1. Install the required dependencies:
   ```bash
   pip install Flask torch torchvision
   ```

2. Start the API server:
   ```bash
   python restapi.py --port 5000
   ```

3. Send a prediction request:
   ```bash
   curl -X POST -F image=@zidane.jpg 'http://localhost:5000/v1/object-detection/yolov3'
   ```

The API returns a JSON response with detection results:

```json
[
  {
    "class": 0,
    "confidence": 0.8900438547,
    "height": 0.9318675399,
    "name": "person",
    "width": 0.3264600933,
    "xcenter": 0.7438579798,
    "ycenter": 0.5207948685
  },
  // Additional detections...
]
```

Sources: [utils/flask_rest_api/README.md]()

## 3. Docker Deployment

Docker provides a consistent environment for deploying YOLOv3, ensuring that all dependencies are properly installed and configured regardless of the host system.

### 3.1 Docker Image Architecture

```mermaid
graph TD
    subgraph "YOLOv3 Docker Images"
        standard["ultralytics/yolov3:latest<br>CUDA-enabled"]
        cpu["ultralytics/yolov3:latest-cpu<br>CPU-optimized"]
        arm64["ultralytics/yolov3:latest-arm64<br>ARM architecture"]
    end
    
    subgraph "Base Images"
        pytorch["pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime"]
        ubuntu["ubuntu:23.10"]
        arm["arm64v8/ubuntu:22.10"]
    end
    
    pytorch --> standard
    ubuntu --> cpu
    arm --> arm64
    
    subgraph "Components"
        deps["Dependencies<br>- PyTorch<br>- OpenCV<br>- Flask<br>- etc."]
        code["YOLOv3 Code<br>from GitHub"]
    end
    
    deps --> standard
    deps --> cpu
    deps --> arm64
    
    code --> standard
    code --> cpu
    code --> arm64
```

Sources: [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()

### 3.2 Standard Docker Image (GPU-enabled)

The standard Docker image is optimized for CUDA-enabled GPUs and provides the best performance for training and inference.

**Key Features:**
- Based on PyTorch CUDA image
- Optimized for GPU acceleration
- Includes all dependencies for training and inference

**Building and Running:**

```bash
# Build the image
t=ultralytics/yolov3:latest
docker build -f utils/docker/Dockerfile -t $t .

# Run with GPU support
docker run -it --ipc=host --gpus all $t

# Run with local directory access
docker run -it --ipc=host --gpus all -v "$(pwd)"/datasets:/usr/src/datasets $t
```

Sources: [utils/docker/Dockerfile]()

### 3.3 CPU-only Docker Image

The CPU-only Docker image is optimized for environments without GPUs.

**Key Features:**
- Based on Ubuntu image
- Optimized for CPU-only inference
- Smaller footprint than the GPU image

**Building and Running:**

```bash
# Build the image
t=ultralytics/yolov3:latest-cpu
docker build -f utils/docker/Dockerfile-cpu -t $t .

# Run
docker run -it --ipc=host -v "$(pwd)"/datasets:/usr/src/datasets $t
```

Sources: [utils/docker/Dockerfile-cpu]()

### 3.4 ARM64 Docker Image

The ARM64 Docker image is designed for ARM-based platforms like Raspberry Pi, NVIDIA Jetson, or Apple M1/M2 devices.

**Key Features:**
- Based on ARM64 Ubuntu image
- Compatible with ARM architecture
- Optimized for deployment on edge devices

**Building and Running:**

```bash
# Build the image
t=ultralytics/yolov3:latest-arm64
docker build --platform linux/arm64 -f utils/docker/Dockerfile-arm64 -t $t .

# Run
docker run -it --ipc=host -v "$(pwd)"/datasets:/usr/src/datasets $t
```

Sources: [utils/docker/Dockerfile-arm64]()

## 4. Deploying with MLOps Platforms

YOLOv3 integrates with popular MLOps platforms for streamlined experiment tracking, model management, and deployment.

### 4.1 Architecture Overview

```mermaid
graph TD
    subgraph "YOLOv3 Deployment"
        model["YOLOv3 Model"]
        api["Flask REST API"]
    end
    
    subgraph "MLOps Platforms"
        clearml["ClearML"]
        comet["Comet"]
    end
    
    subgraph "Deployment Infrastructure"
        docker["Docker Containers"]
        clearmlAgent["ClearML Agent"]
    end
    
    model --> api
    model --> clearml
    model --> comet
    
    clearml --> clearmlAgent
    clearmlAgent --> docker
    
    api --> docker
```

Sources: [utils/loggers/clearml/README.md](), [utils/loggers/comet/README.md]()

### 4.2 ClearML Integration

ClearML provides a comprehensive MLOps platform for experiment tracking, dataset management, model registry, and deployment.

**Key Features:**
- Automatic experiment tracking of YOLO training runs
- Dataset versioning and management
- Remote execution via ClearML Agent
- Model deployment as scalable APIs

**Setting Up:**

1. Install ClearML:
   ```bash
   pip install clearml
   ```

2. Initialize ClearML:
   ```bash
   clearml-init
   ```

3. Training with ClearML tracking:
   ```bash
   python train.py --img 640 --batch 16 --epochs 3 --data coco128.yaml --weights yolov3.pt
   ```

**Remote Execution:**

Add to your training script to send tasks to a remote agent:

```python
# Inside train.py
if loggers.clearml:
    loggers.clearml.task.execute_remotely(queue_name="my_default_queue")
```

Sources: [utils/loggers/clearml/README.md]()

### 4.3 Comet Integration

Comet helps track experiments, manage datasets, and visualize model performance.

**Key Features:**
- Real-time metrics monitoring
- Parameter and model checkpoint tracking
- Prediction visualization
- Hyperparameter optimization

**Setting Up:**

1. Install Comet:
   ```bash
   pip install comet_ml
   ```

2. Configure Comet credentials:
   ```bash
   export COMET_API_KEY=YOUR_API_KEY
   export COMET_PROJECT_NAME=YOUR_PROJECT_NAME
   ```

3. Run training with Comet tracking:
   ```bash
   python train.py --img 640 --batch 16 --epochs 5 --data coco128.yaml --weights yolov3.pt
   ```

Sources: [utils/loggers/comet/README.md]()

## 5. Deployment Workflow and Best Practices

The following table outlines a typical workflow for deploying YOLOv3 models:

| Stage | Description | Tools | Considerations |
|-------|-------------|-------|----------------|
| 1. Training | Train or fine-tune YOLOv3 model | `train.py` | Use MLOps platforms for experiment tracking |
| 2. Validation | Evaluate model performance | `val.py` | Ensure model meets performance requirements |
| 3. Export | Convert model to deployment format | `export.py` | Choose format based on deployment target |
| 4. Containerization | Package model and dependencies | Docker | Select appropriate base image |
| 5. API Development | Create REST API endpoints | Flask | Design robust error handling |
| 6. Testing | Verify API functionality | `curl`, test scripts | Test with various input types |
| 7. Deployment | Deploy to production environment | Docker, cloud platforms | Consider scaling requirements |
| 8. Monitoring | Track performance and usage | Logging, metrics | Set up alerts for issues |

Sources: [detect.py](), [utils/flask_rest_api/README.md](), [utils/docker/Dockerfile]()

### 5.1 Best Practices

1. **Performance Optimization**
   - Use batch processing for multiple images
   - Consider quantization for faster inference
   - Cache model in memory to avoid reloading

2. **Security Considerations**
   - Implement authentication for API endpoints
   - Validate input data to prevent attacks
   - Secure Docker containers following best practices

3. **Scalability**
   - Use load balancing for high-traffic deployments
   - Implement auto-scaling based on request volume
   - Monitor resource usage to optimize infrastructure

4. **Monitoring and Maintenance**
   - Log inference times and results
   - Set up alerts for performance degradation
   - Implement A/B testing for model updates

Sources: [utils/flask_rest_api/README.md](), [CONTRIBUTING.md]()

### 5.2 Common Deployment Patterns

```mermaid
graph TD
    subgraph "Deployment Patterns"
        single["Single Instance<br>Flask + Model"]
        distributed["Distributed<br>Load Balanced API"]
        serverless["Serverless<br>Function as a Service"]
        edge["Edge Deployment<br>On-device Inference"]
    end
    
    subgraph "Infrastructure"
        vm["Virtual Machine"]
        container["Container Orchestration<br>(Kubernetes, ECS)"]
        faas["FaaS<br>(AWS Lambda, Cloud Functions)"]
        device["Edge Device<br>(Jetson, RPi)"]
    end
    
    single --> vm
    distributed --> container
    serverless --> faas
    edge --> device
    
    subgraph "Model Format"
        pt["PyTorch (.pt)"]
        onnx["ONNX"]
        tflite["TensorFlow Lite"]
        tensorrt["TensorRT"]
    end
    
    pt --> single
    pt --> distributed
    onnx --> distributed
    onnx --> serverless
    tflite --> edge
    tensorrt --> edge
```

Sources: [detect.py](), [utils/flask_rest_api/README.md](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-arm64]()

## 6. Conclusion

This document covered how to deploy YOLOv3 models as a service using Flask REST API and Docker containerization. The deployment options discussed provide flexibility for various environments, from high-performance GPU servers to resource-constrained edge devices.

For specific deployment needs or custom integrations, you can adapt the provided examples and follow the best practices outlined in this document.

Sources: [detect.py](), [utils/flask_rest_api/README.md](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64](), [utils/loggers/clearml/README.md](), [utils/loggers/comet/README.md]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/workflows/ci-testing.yml](.github/workflows/ci-testing.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [data/ImageNet.yaml](data/ImageNet.yaml)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the YOLOv3 project. It covers the development workflow, testing procedures, continuous integration, and Docker usage. For specific information about CI/CD and testing, see [CI/CD and Testing](#8.1). For Docker and containerization details, see [Docker and Containerization](#8.2).

## Contribution Workflow

The YOLOv3 repository follows a standard GitHub workflow for contributions with some specific requirements for the Ultralytics project.

```mermaid
flowchart TD
    subgraph "Preparation"
        fork["Fork Repository"] --> clone["Clone Repository"]
        clone --> branch["Create Feature Branch"]
    end
    
    subgraph "Development"
        branch --> develop["Implement Changes"]
        develop --> test["Run Local Tests"]
        test --> format["Ensure Code Formatting"]
    end
    
    subgraph "Submission"
        format --> push["Push to Fork"]
        push --> pr["Create Pull Request"]
        pr --> cla["Sign CLA"]
        cla --> review["Code Review"]
    end
    
    subgraph "Validation"
        review --> ci["CI Tests Run"]
        ci --> pass{Tests Pass?}
        pass -->|Yes| merge["Merge PR"]
        pass -->|No| fix["Fix Issues"]
        fix --> push
    end
    
    classDef primary stroke-width:2px;
    class develop,test,cla,ci,merge primary;
```

Sources: [.github/workflows/cla.yml](), [.github/workflows/ci-testing.yml](), [.github/workflows/format.yml]()

### Setting Up Your Development Environment

1. **Fork the Repository**: Create your own fork of the YOLOv3 repository
2. **Clone the Repository**: Clone your fork to your local machine
3. **Install Requirements**: Install the necessary dependencies

```bash
# Clone repository
git clone https://github.com/YOUR-USERNAME/yolov3.git
cd yolov3

# Install dependencies
pip install -r requirements.txt
```

### Making Changes

1. Create a feature branch for your changes
2. Implement your changes according to the code standards
3. Test your changes locally before submitting a PR

### Pull Request Process

1. Push your changes to your fork
2. Submit a pull request to the main repository
3. Sign the Contributor License Agreement (CLA)
4. Address any feedback from reviewers
5. Once approved and tests pass, your contribution will be merged

Sources: [.github/workflows/cla.yml](), [.github/ISSUE_TEMPLATE/feature-request.yml]()

## Code Standards and Formatting

Ultralytics maintains strict code formatting standards that are automatically enforced via GitHub Actions.

```mermaid
flowchart LR
    subgraph "Code Formatting"
        pr["PR Submitted"] --> format["Ultralytics Actions"]
        format --> python["Python Code<br>Formatting"]
        format --> docs["Docstring<br>Formatting"]
        format --> yml["YAML/JSON/MD<br>Formatting"]
        format --> spell["Spelling Check"]
        
        python & docs & yml & spell --> summary["PR Summary<br>with GPT4o"]
        summary --> updated["Formatted PR"]
    end
    
    classDef primary stroke-width:2px;
    class format,python,updated primary;
```

Sources: [.github/workflows/format.yml]()

The formatting workflow includes:

1. **Python Code Formatting**: Ensures consistent Python code style
2. **Documentation**: Standardizes docstrings and comments
3. **YAML/JSON/Markdown**: Formats configuration files and documentation
4. **Spelling Checks**: Ensures correct spelling throughout the codebase

When you submit a PR, GitHub Actions will automatically apply these formatting rules to your code. If changes are needed, the action will commit the formatted code to your PR.

## Continuous Integration

YOLOv3 uses a comprehensive CI system to ensure code quality and functionality across different environments.

```mermaid
flowchart TD
    subgraph "CI Process"
        pr["Pull Request/Push"] --> matrix["Build Matrix"]
        
        subgraph "Test Environments"
            matrix --> os["Operating Systems<br>Ubuntu, Windows"]
            matrix --> python["Python Versions<br>3.8, 3.9, 3.11"]
            matrix --> torch["Torch Versions<br>Latest, 1.8.0"]
        end
        
        os & python & torch --> tests
        
        subgraph "Tests"
            tests --> detect["Detection Tests"]
            tests --> segment["Segmentation Tests"]
            tests --> classify["Classification Tests"]
            tests --> export["Export Tests"]
            tests --> hub["Hub Tests"]
        end
        
        detect & segment & classify & export & hub --> results["Test Results"]
        results --> notify{Notify on Failure}
    end
    
    classDef primary stroke-width:2px;
    class tests,detect,segment,classify primary;
```

Sources: [.github/workflows/ci-testing.yml]()

The CI workflow tests:

1. **Multiple Environments**:
   - Operating Systems: Ubuntu and Windows
   - Python Versions: 3.8, 3.9, and 3.11
   - Torch Versions: Latest and legacy (1.8.0)

2. **Functionality Testing**:
   - Detection: Training, validation, and inference
   - Segmentation: Training, validation, and prediction
   - Classification: Training, validation, and prediction
   - Export: Model export to various formats
   - Hub: PyTorch Hub functionality

All PRs must pass these tests before they can be merged into the main branch.

## Docker Development

YOLOv3 provides Docker support for development and deployment. The project maintains multiple Docker images for different use cases.

```mermaid
flowchart TD
    subgraph "Docker Images"
        build["Docker Build"] --> gpu["GPU Image<br>ultralytics/yolov3:latest"]
        build --> cpu["CPU Image<br>ultralytics/yolov3:latest-cpu"]
        build --> arm["ARM64 Image<br>ultralytics/yolov3:latest-arm64"]
    end
    
    subgraph "Usage"
        gpu --> training["Model Training"]
        cpu --> inference["CPU Inference"]
        arm --> edge["Edge Devices"]
    end
    
    subgraph "CI/CD"
        push["Push to master"] --> workflow["Docker Workflow"]
        workflow --> build
        gpu & cpu & arm --> dockerhub["DockerHub<br>ultralytics/yolov3"]
    end
    
    classDef primary stroke-width:2px;
    class build,gpu,cpu,arm primary;
```

Sources: [.github/workflows/docker.yml](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()

### Using Docker for Development

You can use Docker to create a consistent development environment:

```bash
# Run GPU container
docker run --ipc=host -it --gpus all ultralytics/yolov3:latest

# Run CPU container
docker run -it ultralytics/yolov3:latest-cpu
```

### Building Docker Images Locally

```bash
# Build GPU image
docker build -t ultralytics/yolov3:local -f utils/docker/Dockerfile .

# Build CPU image
docker build -t ultralytics/yolov3:local-cpu -f utils/docker/Dockerfile-cpu .
```

## Issue Guidelines

When reporting issues or requesting features, please use the provided templates:

### Types of Issues

1. **Bug Reports**: Use the bug report template for reporting issues
2. **Feature Requests**: Use the feature request template for suggesting enhancements
3. **Questions**: Use the question template for general inquiries

### Best Practices for Issue Reporting

1. **Search First**: Check existing issues to avoid duplicates
2. **Be Specific**: Provide clear descriptions and steps to reproduce
3. **Include Information**: Add system details, logs, and screenshots
4. **Minimal Example**: Provide a minimal reproducible example

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml](), [.github/ISSUE_TEMPLATE/feature-request.yml](), [.github/ISSUE_TEMPLATE/question.yml]()

## Maintenance and PR Management

The repository includes automated tools to help maintain PRs and ensure they stay up-to-date with the main branch.

```mermaid
flowchart LR
    subgraph "PR Maintenance"
        merge["Main Branch Updated"] --> workflow["PR Update Workflow"]
        workflow --> check["Check PR Status"]
        check --> behind{PR Behind Main?}
        behind -->|Yes| update["Update PR Branch"]
        behind -->|No| skip["Skip Update"]
    end
    
    classDef primary stroke-width:2px;
    class workflow,update primary;
```

Sources: [.github/workflows/merge-main-into-prs.yml]()

This automated system helps:

1. Keep PRs up-to-date with the latest changes in the main branch
2. Reduce merge conflicts
3. Ensure changes are tested against the latest codebase

## License Compliance

All contributions to YOLOv3 must comply with the Ultralytics AGPL-3.0 License. Contributors are required to sign the Contributor License Agreement (CLA) before their PRs can be merged.

The CLA signing process is automated through GitHub Actions and will be triggered when you submit a PR. You'll receive a comment on your PR with instructions for signing the CLA.

Sources: [.github/workflows/cla.yml]()

## Additional Resources

- **Documentation**: Comprehensive docs are available at https://docs.ultralytics.com/
- **Community Forum**: Ask questions on the Ultralytics Community Forum
- **Discord**: Join the Ultralytics Discord for real-time assistance

Sources: [.github/ISSUE_TEMPLATE/config.yml]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci-testing.yml](.github/workflows/ci-testing.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [.gitignore](.gitignore)
- [data/ImageNet.yaml](data/ImageNet.yaml)

</details>



This page documents the Continuous Integration/Continuous Deployment (CI/CD) pipeline and testing processes implemented in the YOLOv3 repository. It covers the GitHub Actions workflows, testing strategies, and best practices for ensuring code quality. For information about using Docker for development and deployment, see [Docker and Containerization](#8.2).

## Overview of YOLOv3 CI/CD Pipeline

The YOLOv3 repository employs a comprehensive CI/CD pipeline built on GitHub Actions to automate testing, code quality checks, and deployment processes. This ensures that all contributions maintain high quality and compatibility with the codebase.

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    PR["Pull Request or Push"] --> |"Triggers"| CI
    
    subgraph "YOLOv3 CI/CD Pipeline"
        CI["YOLOv3 CI<br/>ci-testing.yml"] --> |"Runs tests on multiple platforms<br/>and Python versions"| TestResults["Test Results"]
        TestResults --> |"Report failures"| SlackNotification["Slack Notification"]
        
        PR --> |"Triggers"| Format["Code Formatting<br/>format.yml"]
        Format --> |"Enforces code standards"| CodeQuality["Code Quality"]
        
        PR --> |"Triggers"| CLA["CLA Assistant<br/>cla.yml"]
        CLA --> |"Verifies contributor<br/>license agreement"| CLAStatus["CLA Status"]
        
        Push --> |"Triggers on master branch"| Docker["Docker Build<br/>docker.yml"]
        Docker --> |"Builds and publishes"| DockerHubImages["Docker Hub Images"]
        
        Schedule --> |"Daily check"| Links["Link Checker<br/>links.yml"]
        Links --> |"Verifies documentation links"| LinkStatus["Link Status"]
        
        Schedule --> |"Optional"| MergeMain["Merge Main into PRs<br/>merge-main-into-prs.yml"]
        MergeMain --> |"Updates open PRs"| UpdatedPRs["Updated PRs"]
    end
    
    TestResults --> |"All tests pass"| MergePR["Ready to Merge"]
    CodeQuality --> MergePR
    CLAStatus --> MergePR
    LinkStatus --> |"Documentation valid"| HealthyDocs["Healthy Documentation"]
```

Sources: [.github/workflows/ci-testing.yml](), [.github/workflows/links.yml](), [.github/workflows/format.yml](), [.github/workflows/docker.yml](), [.github/workflows/cla.yml](), [.github/workflows/merge-main-into-prs.yml]()

## Main CI Testing Workflow

The core of the testing strategy is implemented in the `ci-testing.yml` workflow, which tests YOLOv3 functionality across multiple operating systems, Python versions, and model variants.

### Testing Matrix Configuration

The testing workflow uses a matrix strategy to run tests across different environments:

| OS | Python Versions | Model | Special Configuration |
|----|-----------------|-------|------------------------|
| Ubuntu | 3.8, 3.9, 3.11 | yolov5n | Standard tests |
| Windows | 3.11 | yolov5n | Standard tests |
| Ubuntu | 3.8 | yolov5n | Min torch version (1.8.0) |

This comprehensive testing approach ensures compatibility across commonly used platforms and Python environments.

Sources: [.github/workflows/ci-testing.yml:17-37]()

### CI Testing Workflow Process

```mermaid
flowchart TD
    Start["Workflow Triggered"] --> Setup["Setup Environment<br/>- Checkout code<br/>- Setup Python<br/>- Install dependencies"]
    Setup --> CheckEnv["Check Environment<br/>- Run YOLO checks<br/>- List installed packages"]
    
    subgraph "Component Testing"
        CheckEnv --> Detection["Detection Testing<br/>- Train: train.py<br/>- Validate: val.py<br/>- Inference: detect.py<br/>- Hub model loading<br/>- Model export"]
        
        Detection --> Segmentation["Segmentation Testing<br/>- Train: segment/train.py<br/>- Validate: segment/val.py<br/>- Inference: segment/predict.py<br/>- Model export"]
        
        Segmentation --> Classification["Classification Testing<br/>- Train: classify/train.py<br/>- Validate: classify/val.py<br/>- Inference: classify/predict.py<br/>- Model export"]
    end
    
    Classification --> Summary["Report Summary<br/>- Success/failure status<br/>- Notify on failure"]
    
    Summary --> |"Success"| Success["All Tests Passed"]
    Summary --> |"Failure"| Failure["Test Failures<br/>- Send Slack notification"]
```

Sources: [.github/workflows/ci-testing.yml:52-110](), [.github/workflows/ci-testing.yml:112-124]()

## Component Testing Details

The CI pipeline tests all major components of the YOLOv3 system to ensure comprehensive coverage. Each component undergoes specific testing procedures.

### Detection Testing

Detection tests verify the core object detection functionality:

1. **Training**: Runs a minimal training job (1 epoch) with small image size (64px) and batch size (32)
2. **Validation**: Tests model evaluation on both official weights and trained checkpoint
3. **Inference**: Tests object detection functionality
4. **Model building**: Tests model construction from YAML configuration
5. **Export**: Tests model export to TorchScript format
6. **Hub integration**: Tests loading models via Torch Hub

Sources: [.github/workflows/ci-testing.yml:56-81]()

### Segmentation Testing

Segmentation tests verify the instance segmentation functionality:

1. **Training**: Tests with both pre-trained weights and from scratch
2. **Validation**: Tests model evaluation
3. **Inference**: Tests prediction functionality
4. **Export**: Tests model export to TorchScript

Sources: [.github/workflows/ci-testing.yml:82-95]()

### Classification Testing

Classification tests verify the image classification functionality:

1. **Training**: Tests training on MNIST dataset
2. **Validation**: Tests model evaluation
3. **Inference**: Tests prediction on both MNIST test images and general images
4. **Export**: Tests model export
5. **Hub integration**: Tests loading models via Torch Hub

Sources: [.github/workflows/ci-testing.yml:96-110]()

## Additional CI Workflows

Besides the main testing workflow, several other workflows ensure code quality and automate repository management.

### Code Formatting and Quality

The `format.yml` workflow automatically enforces coding standards:

- Applies Ultralytics code formatting rules
- Labels issues and PRs automatically
- Formats Python code and docstrings
- Formats YAML, JSON, Markdown, and CSS with Prettier
- Checks spelling
- Generates PR summaries using GPT4o

Sources: [.github/workflows/format.yml]()

### Documentation Link Checking

The `links.yml` workflow ensures documentation quality:

- Runs on a daily schedule
- Checks for broken links in all Markdown and HTML files
- Provides detailed reports of found issues
- Has comprehensive exclusion rules for known false positives
- Can optionally check links in YAML, Python, and Jupyter Notebook files

Sources: [.github/workflows/links.yml]()

### Docker Image Deployment

The `docker.yml` workflow automates Docker image builds:

- Triggers on pushes to the master branch
- Builds and publishes three different Docker images:
  - ARM64 image
  - CPU-optimized image
  - GPU-enabled image (default)
- Publishes images to Docker Hub as `ultralytics/yolov3:latest`

Sources: [.github/workflows/docker.yml]()

### CLA Verification

The `cla.yml` workflow verifies that contributors have signed the Contributor License Agreement:

- Checks for CLA signature on new pull requests
- Allows comment-based CLA signing
- Records signatures in a dedicated branch
- Adds status comments to pull requests

Sources: [.github/workflows/cla.yml]()

### PR Synchronization

The optional `merge-main-into-prs.yml` workflow can keep pull requests updated:

- Can be manually triggered
- Identifies PRs that are behind the main branch
- Automatically merges main branch changes into open PRs
- Reports success or failure of update attempts

Sources: [.github/workflows/merge-main-into-prs.yml]()

## CI File Management

The repository contains several configuration files that support the CI/CD pipeline:

### .gitignore Configuration

The `.gitignore` file configures which files should be excluded from version control:

- Excludes dataset files, images, and model weights
- Ignores generated files and directories (runs/, dist/, etc.)
- Excludes environment-specific files (Python cache, virtual environments)
- Configures exceptions for important configuration files

Sources: [.gitignore]()

### .dockerignore Configuration

The `.dockerignore` file optimizes Docker builds by excluding unnecessary files:

- Excludes Git repository data
- Ignores large datasets and generated files
- Excludes model weights, checkpoint files, and exports
- Mirrors many of the `.gitignore` exclusions

Sources: [.dockerignore]()

## Best Practices for Contributors

To ensure your contributions pass the CI/CD pipeline:

1. **Run tests locally before submitting PRs**:
   ```bash
   # Check environment
   python -m pip install -r requirements.txt
   yolo checks
   
   # Run minimal training test
   python train.py --imgsz 64 --batch 32 --weights yolov5n.pt --cfg yolov5n.yaml --epochs 1 --device cpu
   
   # Run validation test
   python val.py --imgsz 64 --batch 32 --weights yolov5n.pt --device cpu
   ```

2. **Ensure code formatting compliance**:
   - Install pre-commit hooks if available
   - Format Python code according to Ultralytics standards
   - Use consistent docstring formatting

3. **Verify documentation links**:
   - Ensure all documentation links are valid
   - Use relative links for internal references

4. **Sign the CLA**:
   - Sign the Contributor License Agreement when prompted on your PR
   - Comment "I have read the CLA Document and I sign the CLA" if needed

5. **Address CI failures promptly**:
   - CI failures are reported in the PR interface
   - Fix failing tests before requesting review

## Conclusion

The robust CI/CD pipeline in the YOLOv3 repository ensures that all contributions maintain high quality, compatibility across platforms, and adherence to coding standards. By automatically testing all core functionalities, enforcing code quality, and automating deployment processes, the pipeline helps maintain a reliable and production-ready codebase.

---

# Page: Docker and Containerization

# Docker and Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci-testing.yml](.github/workflows/ci-testing.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.gitignore](.gitignore)
- [data/ImageNet.yaml](data/ImageNet.yaml)
- [utils/docker/Dockerfile](utils/docker/Dockerfile)
- [utils/docker/Dockerfile-arm64](utils/docker/Dockerfile-arm64)
- [utils/docker/Dockerfile-cpu](utils/docker/Dockerfile-cpu)

</details>



This document provides a comprehensive guide to using Docker with the YOLOv3 repository for both development and deployment purposes. It covers the available Docker images, how to use them, customization options, and best practices for containerized YOLOv3 workflows.

## 1. Docker Images Overview

The YOLOv3 repository provides several official Docker images optimized for different environments and hardware configurations. These images are automatically built and published to Docker Hub through GitHub Actions workflows.

### 1.1 Available Images

| Image Tag | Description | Base Image | Target Use Case |
|-----------|-------------|------------|----------------|
| `ultralytics/yolov3:latest` | CUDA-optimized image for GPU support | `pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime` | Training and inference with GPU acceleration |
| `ultralytics/yolov3:latest-cpu` | CPU-optimized image | `ubuntu:23.10` | Deployment in CPU-only environments |
| `ultralytics/yolov3:latest-arm64` | ARM64 architecture image | `arm64v8/ubuntu:22.10` | Apple M1/M2, Raspberry Pi, Jetson devices |

Sources: [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64](), [.github/workflows/docker.yml]()

### 1.2 Docker Image Architecture

```mermaid
graph TD
    subgraph "YOLOv3 Docker Images"
        gpu["ultralytics/yolov3:latest<br>CUDA-enabled GPU Image"]
        cpu["ultralytics/yolov3:latest-cpu<br>CPU-only Image"]
        arm["ultralytics/yolov3:latest-arm64<br>ARM64 Architecture Image"]
    end
    
    subgraph "Base Images"
        pytorch["pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime"]
        ubuntu["ubuntu:23.10"]
        arm64ubuntu["arm64v8/ubuntu:22.10"]
    end
    
    subgraph "CI/CD Pipeline"
        github["GitHub Actions"]
        dockerhub["Docker Hub"]
    end
    
    pytorch --> gpu
    ubuntu --> cpu
    arm64ubuntu --> arm
    
    github --> |"Build & Push"| dockerhub
    dockerhub --> |"Pull"| gpu
    dockerhub --> |"Pull"| cpu
    dockerhub --> |"Pull"| arm
```

Sources: [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64](), [.github/workflows/docker.yml]()

## 2. Using Docker with YOLOv3

### 2.1 Pulling Pre-built Images

To pull the pre-built YOLOv3 images from Docker Hub:

```bash
# For GPU support
docker pull ultralytics/yolov3:latest

# For CPU-only environments
docker pull ultralytics/yolov3:latest-cpu

# For ARM64 architecture (Apple M1/M2, Raspberry Pi, etc.)
docker pull ultralytics/yolov3:latest-arm64
```

### 2.2 Running Basic Containers

```bash
# Run GPU container with all GPUs accessible
docker run -it --ipc=host --gpus all ultralytics/yolov3:latest

# Run CPU-only container
docker run -it --ipc=host ultralytics/yolov3:latest-cpu

# Run with local directory access (mounting datasets)
docker run -it --ipc=host --gpus all -v "$(pwd)"/datasets:/usr/src/datasets ultralytics/yolov3:latest
```

Sources: [utils/docker/Dockerfile:46-60]()

### 2.3 Container Workflow

```mermaid
flowchart LR
    subgraph "Host Machine"
        data["Local Datasets"]
        code["YOLOv3 Repository"]
        weights["Model Weights"]
    end
    
    subgraph "Docker Container"
        docker_env["YOLOv3 Environment"]
        subgraph "Container Processes"
            train["train.py"]
            detect["detect.py"]
            val["val.py"]
            export["export.py"]
        end
    end
    
    data -->|"-v mount"| docker_env
    code -->|"-v mount"| docker_env
    weights -->|"-v mount"| docker_env
    
    docker_env --> train
    docker_env --> detect
    docker_env --> val
    docker_env --> export
    
    train --> |"Creates"| weights
    detect --> |"Uses"| weights
    val --> |"Evaluates"| weights
```

Sources: [utils/docker/Dockerfile:46-60](), [.github/workflows/ci-testing.yml:56-81]()

## 3. Docker Configuration Details

### 3.1 Base Dockerfile Components

The main YOLOv3 Dockerfile (`utils/docker/Dockerfile`) consists of the following key components:

1. **Base Image**: PyTorch with CUDA support
2. **System Dependencies**: Required Linux packages and utilities
3. **Python Dependencies**: Required Python packages from requirements.txt
4. **Codebase**: YOLOv3 repository cloned into the container

```mermaid
graph TD
    subgraph "Dockerfile Components"
        base["Base Image<br>pytorch/pytorch"]
        system["System Dependencies<br>gcc, git, libgl1, etc."]
        python["Python Dependencies<br>requirements.txt"]
        code["YOLOv3 Codebase<br>git clone"]
    end
    
    subgraph "Environment Configuration"
        omp["OMP_NUM_THREADS=1"]
        debian["DEBIAN_FRONTEND"]
    end
    
    base --> system
    system --> python
    python --> code
    code --> omp
```

Sources: [utils/docker/Dockerfile:7-42]()

### 3.2 Key Differences Between Images

| Feature | GPU Image | CPU Image | ARM64 Image |
|---------|-----------|-----------|-------------|
| Base image | `pytorch/pytorch:2.0.0-cuda11.7-cudnn8-runtime` | `ubuntu:23.10` | `arm64v8/ubuntu:22.10` |
| PyTorch installation | Default with CUDA | CPU-only from extra index | Standard pip install |
| Hardware optimization | CUDA libraries | None | ARM64 architecture |
| Additional packages | ONNX, CoreML, OpenVINO | ONNX, CoreML, OpenVINO | Limited set (no OpenVINO) |

Sources: [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()

## 4. Building Custom Images

### 4.1 Building from Source

You can build custom Docker images from the YOLOv3 repository:

```bash
# Build GPU image
docker build -f utils/docker/Dockerfile -t custom/yolov3:latest .

# Build CPU image
docker build -f utils/docker/Dockerfile-cpu -t custom/yolov3:cpu .

# Build ARM64 image (on ARM64 system)
docker build --platform linux/arm64 -f utils/docker/Dockerfile-arm64 -t custom/yolov3:arm64 .
```

Sources: [utils/docker/Dockerfile:48](), [utils/docker/Dockerfile-cpu:41](), [utils/docker/Dockerfile-arm64:39]()

### 4.2 Customization Options

To customize the Docker images:

1. Modify the Dockerfiles to include additional dependencies
2. Change the base image for different CUDA versions
3. Use `.dockerignore` to control which files are included in the build
4. Add custom entrypoints or scripts

Sources: [.dockerignore](), [utils/docker/Dockerfile]()

## 5. CI/CD Integration

The YOLOv3 repository uses GitHub Actions to automatically build and push Docker images to Docker Hub.

### 5.1 Automated Image Building

```mermaid
flowchart TB
    subgraph "GitHub Repository"
        code["YOLOv3 Code"]
        dockerfile["Dockerfiles"]
        workflow["docker.yml Workflow"]
    end
    
    subgraph "GitHub Actions"
        checkout["Checkout Repository"]
        qemu["Setup QEMU"]
        buildx["Setup Docker Buildx"]
        login["Login to Docker Hub"]
        arm["Build ARM64 Image"]
        cpu["Build CPU Image"]
        gpu["Build GPU Image"]
    end
    
    subgraph "Docker Hub"
        arm_img["ultralytics/yolov3:latest-arm64"]
        cpu_img["ultralytics/yolov3:latest-cpu"]
        gpu_img["ultralytics/yolov3:latest"]
    end
    
    code --> checkout
    dockerfile --> checkout
    workflow --> checkout
    
    checkout --> qemu
    qemu --> buildx
    buildx --> login
    
    login --> arm
    login --> cpu
    login --> gpu
    
    arm --> arm_img
    cpu --> cpu_img
    gpu --> gpu_img
```

The GitHub Actions workflow is triggered on pushes to the master branch and can also be manually triggered. It builds three Docker images (GPU, CPU, and ARM64) and pushes them to Docker Hub.

Sources: [.github/workflows/docker.yml]()

### 5.2 CI Testing with Docker

The CI testing workflow runs tests using the YOLOv3 environment to ensure functionality across different Python versions and operating systems.

Key testing operations include:
- Training for 1 epoch
- Validation
- Detection
- Model export
- HubConf testing

Sources: [.github/workflows/ci-testing.yml:56-81]()

## 6. Advanced Usage

### 6.1 GPU Access and Performance

To utilize GPU acceleration in Docker containers:

```bash
# Use all available GPUs
docker run --gpus all -it ultralytics/yolov3:latest

# Use specific GPUs (e.g., first and third)
docker run --gpus '"device=0,2"' -it ultralytics/yolov3:latest

# Set specific CUDA visible devices
docker run -e CUDA_VISIBLE_DEVICES=0,2 --gpus all -it ultralytics/yolov3:latest
```

### 6.2 Data and Model Persistence

For persistent data and model storage:

```bash
# Mount datasets directory
docker run -it --gpus all -v /path/to/datasets:/usr/src/datasets ultralytics/yolov3:latest

# Mount models directory
docker run -it --gpus all -v /path/to/models:/usr/src/app/runs ultralytics/yolov3:latest

# Mount entire repository for development
docker run -it --gpus all -v /path/to/yolov3:/usr/src/app ultralytics/yolov3:latest
```

Sources: [utils/docker/Dockerfile:54]()

### 6.3 Container Management

```bash
# List running containers
docker ps

# Stop a container
docker stop <container_id>

# Remove a container
docker rm <container_id>

# Kill all running containers
docker kill $(docker ps -q)

# Kill all containers based on a specific image
docker kill $(docker ps -qa --filter ancestor=ultralytics/yolov3:latest)

# Clean up unused resources
docker system prune -a --volumes
```

Sources: [utils/docker/Dockerfile:57-66]()

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Solution |
|-------|----------|
| CUDA version mismatch | Use a Docker image with matching CUDA version to your NVIDIA drivers |
| Out of memory errors | Use smaller batch sizes or mount swap space |
| Slow I/O performance | Mount datasets using volume mounts instead of copying into container |
| Permission issues | Run container with appropriate user ID or configure permissions |
| Missing dependencies | Extend the Dockerfile to install additional requirements |

### 7.2 Dockerfile Updates

When updating or maintaining the Dockerfiles:

1. Test the build process locally before pushing changes
2. Update the base image versions for security updates
3. Keep Python dependencies in sync with the repository's requirements.txt
4. Add comments for non-obvious configuration choices
5. Follow the established pattern for adding new dependencies

## 8. References and Resources

- Official Docker Hub repository: `ultralytics/yolov3`
- GitHub Actions workflows for automated builds
- YOLOv3 repository: https://github.com/ultralytics/yolov3
- For information about exporting models for deployment, see [Model Export](#4.2)
- For information about CI/CD pipelines, see [CI/CD and Testing](#8.1)

Sources: [.github/workflows/docker.yml](), [utils/docker/Dockerfile](), [utils/docker/Dockerfile-cpu](), [utils/docker/Dockerfile-arm64]()