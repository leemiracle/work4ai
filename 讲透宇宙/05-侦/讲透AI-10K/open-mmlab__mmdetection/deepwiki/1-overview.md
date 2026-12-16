<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/error-report.md](.github/ISSUE_TEMPLATE/error-report.md)
- [.github/ISSUE_TEMPLATE/reimplementation_questions.md](.github/ISSUE_TEMPLATE/reimplementation_questions.md)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/serve/Dockerfile](docker/serve/Dockerfile)
- [docker/serve_cn/Dockerfile](docker/serve_cn/Dockerfile)
- [docs/en/get_started.md](docs/en/get_started.md)
- [docs/en/notes/changelog.md](docs/en/notes/changelog.md)
- [docs/en/notes/faq.md](docs/en/notes/faq.md)
- [docs/zh_cn/get_started.md](docs/zh_cn/get_started.md)
- [docs/zh_cn/notes/faq.md](docs/zh_cn/notes/faq.md)
- [mmdet/__init__.py](mmdet/__init__.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [mmdet/version.py](mmdet/version.py)
- [requirements/mminstall.txt](requirements/mminstall.txt)
- [requirements/readthedocs.txt](requirements/readthedocs.txt)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



MMDetection is an open-source object detection toolbox based on PyTorch, developed as part of the OpenMMLab project. This document provides a comprehensive overview of the MMDetection framework, its architecture, and its key components.

## Purpose and Scope

MMDetection serves as a unified platform for developing and deploying various object perception tasks, including:
- Object detection
- Instance segmentation
- Panoptic segmentation
- Semi-supervised object detection

The framework is designed with modularity, extensibility, and high performance in mind, allowing researchers and practitioners to easily implement and experiment with state-of-the-art detection algorithms.

Sources: [README.md:69-96](). [README.md:44-47]().

## Architecture Overview

MMDetection follows a modular design where the detection framework is decomposed into different components. This architecture enables users to easily construct customized object detection frameworks by combining various modules.

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Tools"]
        API["Python API"]
        Demo["Demo Scripts"]
    end
    
    subgraph "Core Systems"
        Models["Detection Models"]
        Datasets["Dataset System"]
        Training["Training System"]
        Inference["Inference Engine"]
        Registry["Component Registry"]
        Transforms["Data Transforms"]
    end
    
    subgraph "Infrastructure"
        Config["Configuration System"]
        Evaluation["Evaluation Metrics"]
        Utils["Utilities"]
        MMLibs["MMEngine & MMCV"]
    end
    
    CLI --> |"tools/train.py\ntools/test.py"| Training
    API --> |"mmdet/apis"| Inference
    Demo --> |"demo/image_demo.py"| Inference
    
    Training --> Models
    Training --> Datasets
    Inference --> Models
    Inference --> Transforms
    
    Models --> Registry
    Datasets --> Registry
    Transforms --> Registry
    
    Models --> MMLibs
    Evaluation --> MMLibs
    Config --> MMLibs
```

Sources: [README.md:71-96](). [mmdet/__init__.py:1-27](). [mmdet/version.py:1-27]().

## Core Components

### Models

MMDetection implements a rich collection of object detection models categorized into different types:

```mermaid
graph TD
    subgraph "Detector Types"
        Base["BaseDetector"]
        SingleStage["SingleStageDetector"]
        TwoStage["TwoStageDetector"]
        Transformer["TransformerDetector"]
    end
    
    subgraph "Example Models"
        YOLO["YOLO"]
        RetinaNet["RetinaNet"]
        FasterRCNN["Faster R-CNN"]
        MaskRCNN["Mask R-CNN"]
        DETR["DETR"]
        DINO["DINO"]
        RTMDet["RTMDet"]
    end
    
    Base --> SingleStage
    Base --> TwoStage
    Base --> Transformer
    
    SingleStage --> YOLO
    SingleStage --> RetinaNet
    SingleStage --> RTMDet
    TwoStage --> FasterRCNN
    TwoStage --> MaskRCNN
    Transformer --> DETR
    Transformer --> DINO
```

Sources: [mmdet/models/detectors/__init__.py:1-75](). [mmdet/models/detectors/dino.py:1-124]().

### Model Components

Models in MMDetection are constructed from several key components:

| Component | Description | Examples |
|-----------|-------------|----------|
| Backbone | Network for feature extraction | ResNet, ResNeXt, Swin Transformer |
| Neck | Feature processing modules | FPN, PAFPN, BFP |
| Head | Task-specific prediction modules | Detection head, mask head, ROI head |
| Loss | Loss functions for training | Focal Loss, IoU Loss, L1 Loss |

Sources: [README.md:320-387](). [mmdet/models/utils/__init__.py:1-37](). [mmdet/models/layers/__init__.py:1-65]().

### Data Processing Pipeline

MMDetection uses a structured data pipeline to process images and annotations:

```mermaid
flowchart LR
    Data["Raw Data"] --> Dataset["Dataset Classes"]
    Dataset --> Transforms["Transforms Pipeline"]
    Transforms --> Model["Detection Model"]
    
    subgraph "Dataset System"
        CocoDataset["CocoDataset"]
        VOCDataset["VOCDataset"]
        CustomDataset["CustomDataset"]
    end
    
    subgraph "Transform Pipeline"
        Loading["Loading Transforms"]
        Augmentation["Augmentation Transforms"]
        Formatting["Formatting Transforms"]
    end
    
    Dataset --- CocoDataset
    Dataset --- VOCDataset
    Dataset --- CustomDataset
    
    Transforms --- Loading
    Transforms --- Augmentation
    Transforms --- Formatting
```

Sources: [mmdet/models/utils/misc.py:1-234](). [mmdet/models/utils/__init__.py:1-37]().

### Registry System

MMDetection uses a registry pattern to enable modularity and extensibility:

```mermaid
graph LR
    subgraph "Registry System"
        MODELS["MODELS Registry"]
        DATASETS["DATASETS Registry"]
        TRANSFORMS["TRANSFORMS Registry"]
        HOOKS["HOOKS Registry"]
    end
    
    subgraph "Configuration"
        Config["Config Files"]
        Builder["build_from_cfg"]
    end
    
    Config --> Builder
    MODELS --> Builder
    DATASETS --> Builder
    TRANSFORMS --> Builder
    HOOKS --> Builder
    
    Builder --> Components["Model Components"]
```

Sources: [mmdet/models/dense_heads/__init__.py:1-72](). [mmdet/models/layers/brick_wrappers.py:1-138]().

## Training and Inference Workflow

### Training Workflow

The training process in MMDetection follows this flow:

```mermaid
flowchart TD
    Config["Config File"] --> Runner["MMEngine Runner"]
    Runner --> |"build"| Model["Detection Model"]
    Runner --> |"build"| Dataset["Dataset"]
    Runner --> |"build"| Optimizer["Optimizer"]
    
    Dataset --> |"data batch"| Model
    Model --> |"forward"| Loss["Loss Calculation"]
    Loss --> |"backward"| Optimizer
    Optimizer --> |"update"| Model
    
    Hooks["Training Hooks"] --> Runner
```

Sources: [docs/en/get_started.md:30-230](). [mmdet/models/utils/misc.py:200-219]().

### Inference Workflow

The inference process follows this pattern:

```mermaid
flowchart LR
    Config["Config File"] --> InitModel["init_detector"]
    InitModel --> Model["Detection Model"]
    Image["Input Image"] --> Inference["inference_detector"]
    Model --> Inference
    Inference --> Results["Detection Results"]
```

Sources: [docs/en/get_started.md:70-105](). [mmdet/models/utils/misc.py:123-197]().

## Version Compatibility

MMDetection depends on two foundational libraries from OpenMMLab: MMEngine and MMCV. Version compatibility is important to ensure proper functionality:

| MMDetection version | MMCV version | MMEngine version |
|---------------------|--------------|------------------|
| 3.3.0 (current)     | >=2.0.0, <2.2.0 | >=0.7.1, <1.0.0 |
| 3.2.0               | >=2.0.0, <2.2.0 | >=0.7.1, <1.0.0 |
| 3.1.0               | >=2.0.0, <2.1.0 | >=0.7.1, <1.0.0 |
| 3.0.0               | >=2.0.0, <2.1.0 | >=0.7.1, <1.0.0 |

Sources: [mmdet/__init__.py:1-27](). [requirements/mminstall.txt:1-3](). [docs/en/notes/faq.md:42-60]().

## Supported Algorithms

MMDetection provides implementations for a wide range of object detection, instance segmentation, and panoptic segmentation algorithms:

### Object Detection
- Single-stage detectors: RetinaNet, YOLO, SSD, FCOS
- Two-stage detectors: Faster R-CNN, Cascade R-CNN
- Transformer-based: DETR, Deformable DETR, DINO
- Real-time models: RTMDet

### Instance Segmentation
- Mask R-CNN, Cascade Mask R-CNN
- SOLOv2, CondInst, RTMDet-Ins

### Panoptic Segmentation
- Mask2Former, MaskFormer, Panoptic FPN

Sources: [README.md:185-318](). [README.md:125-134]().

## Utilities and Tools

MMDetection provides various utilities for model analysis, visualization, and deployment:

- Visualization tools for detection results
- Model complexity calculation (FLOPs, parameters)
- Test time augmentation
- ONNX and TorchServe deployment support

Sources: [docker/serve/Dockerfile:1-62](). [docker/serve_cn/Dockerfile:1-66](). [docker/Dockerfile:1-41]().

---

