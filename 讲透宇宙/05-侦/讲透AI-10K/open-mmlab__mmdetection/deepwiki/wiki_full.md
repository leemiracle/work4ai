# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/docker/Dockerfile](.circleci/docker/Dockerfile)
- [.github/ISSUE_TEMPLATE/error-report.md](.github/ISSUE_TEMPLATE/error-report.md)
- [.github/ISSUE_TEMPLATE/reimplementation_questions.md](.github/ISSUE_TEMPLATE/reimplementation_questions.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.pre-commit-config-zh-cn.yaml](.pre-commit-config-zh-cn.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [configs/glip/README.md](configs/glip/README.md)
- [configs/grounding_dino/README.md](configs/grounding_dino/README.md)
- [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)
- [configs/grounding_dino/metafile.yml](configs/grounding_dino/metafile.yml)
- [configs/hrnet/metafile.yml](configs/hrnet/metafile.yml)
- [configs/panoptic_fpn/README.md](configs/panoptic_fpn/README.md)
- [configs/panoptic_fpn/metafile.yml](configs/panoptic_fpn/metafile.yml)
- [configs/res2net/metafile.yml](configs/res2net/metafile.yml)
- [configs/resnest/metafile.yml](configs/resnest/metafile.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/serve/config.properties](docker/serve/config.properties)
- [docker/serve/entrypoint.sh](docker/serve/entrypoint.sh)
- [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)
- [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)
- [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)
- [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py)
- [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)
- [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)
- [mmdet/models/layers/transformer/grounding_dino_layers.py](mmdet/models/layers/transformer/grounding_dino_layers.py)
- [requirements/multimodal.txt](requirements/multimodal.txt)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/runtime.txt](requirements/runtime.txt)
- [requirements/tests.txt](requirements/tests.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tools/dataset_converters/images2coco.py](tools/dataset_converters/images2coco.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)

</details>



This document guides you through the process of installing and setting up MMDetection on your system. It covers various installation methods, environment setup, and verification steps. For information about the MMDetection architecture and components, see [Architecture Overview](#3).

## Overview of Installation Options

MMDetection provides multiple installation methods to accommodate different user needs, from quick experimentation to development:

```mermaid
flowchart TD
    start["Choose Installation Method"]
    pip["From PyPI\n(Simplest)"]
    source["From Source\n(Latest Features)"]
    docker["Using Docker\n(Isolated Environment)"]
    mim["Using MIM\n(OpenMMLab Integration)"]
    
    start --> pip
    start --> source
    start --> docker
    start --> mim
    
    pip --> runtime["Runtime Dependencies"]
    source --> runtime
    source --> fullDeps["Development Dependencies"]
    docker --> containerEnv["Containerized Environment"]
    mim --> runtime
    
    subgraph "Optional Components"
        multimodal["Multimodal Models\n(GLIP, GroundingDINO)"]
        tracking["Tracking Extensions"]
        testing["Testing Dependencies"]
    end
    
    runtime --> verify["Verify Installation"]
    fullDeps --> verify
    containerEnv --> verify
    
    verify --> multimodal
    verify --> tracking
    verify --> testing
```

Sources: [setup.py](), [requirements/runtime.txt](), [docker/Dockerfile]()

## System Requirements

Before installing MMDetection, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | 3.7-3.9     |
| PyTorch   | ≥1.8.0      |
| MMCV      | ≥2.0.0rc4   |
| MMEngine  | ≥0.7.1      |
| CUDA      | Recommended for GPU acceleration |
| Operating System | Linux (recommended), macOS, Windows |

Sources: [setup.py:202-210](), [docker/Dockerfile:1-4]()

## Installation Methods

### Installing from PyPI (Pip)

This is the simplest method for users who want to use MMDetection as a library.

```bash
pip install mmdet
```

To install optional dependencies, you can specify extras:

```bash
# Install all optional dependencies
pip install "mmdet[all]"

# Install only multimodal model dependencies
pip install "mmdet[multimodal]"

# Install only tracking dependencies
pip install "mmdet[tracking]"
```

Sources: [setup.py:212-220]()

### Installing from Source

For developers or users who need the latest features, installing from source is recommended:

```bash
git clone https://github.com/open-mmlab/mmdetection.git
cd mmdetection
pip install -e .
```

For full development capabilities, install additional dependencies:

```bash
pip install -r requirements/build.txt
pip install -r requirements/tests.txt
```

Sources: [setup.py:188-224](), [requirements/tests.txt]()

### Using MIM

[MIM](https://github.com/open-mmlab/mim) is OpenMMLab's package management tool that simplifies the installation process:

```bash
pip install -U openmim
mim install mmdet
```

Sources: [setup.py:134-186]()

### Using Docker

MMDetection provides a Docker image for containerized environments:

```bash
# Pull the image
docker pull pytorch/pytorch:1.9.0-cuda11.1-cudnn8-devel

# Clone the MMDetection repository
git clone https://github.com/open-mmlab/mmdetection.git
cd mmdetection

# Build the docker image
docker build -t mmdetection -f docker/Dockerfile .

# Run a container
docker run --gpus all --shm-size=8g -it -v {DATA_DIR}:/mmdetection/data mmdetection
```

The Docker environment comes pre-configured with all necessary dependencies.

Sources: [docker/Dockerfile]()

## Dependency Structure

```mermaid
graph TD
    subgraph "Core Dependencies"
        mmdet["mmdet\nMain Package"]
        mmengine["mmengine\n≥0.7.1"]
        mmcv["mmcv\n≥2.0.0rc4"]
        pytorch["PyTorch\n≥1.8.0"]
    end
    
    subgraph "Optional Dependencies"
        multimodal["Multimodal\nDependencies"]
        tracking["Tracking\nDependencies"]
        testing["Testing\nDependencies"]
    end
    
    subgraph "Runtime Dependencies"
        matplotlib["matplotlib"]
        numpy["numpy"]
        pycocotools["pycocotools"]
        scipy["scipy"]
        shapely["shapely"]
        six["six"]
        terminals["terminaltables"]
        tqdm["tqdm"]
    end
    
    mmdet --> mmengine
    mmdet --> mmcv
    mmdet --> pytorch
    mmdet --> matplotlib
    mmdet --> numpy
    mmdet --> pycocotools
    mmdet --> scipy
    mmdet --> shapely
    mmdet --> six
    mmdet --> terminals
    mmdet --> tqdm
    
    multimodal --> transformers["transformers"]
    multimodal --> nltk["nltk"]
    multimodal --> fairscale["fairscale"]
    tracking --> mmtrack["mmtrack"]
    testing --> pytest["pytest"]
    testing --> codecov["codecov"]
```

Sources: [requirements/runtime.txt](), [requirements/multimodal.txt](), [requirements/tests.txt]()

## Verifying Installation

After installing MMDetection, you can verify the installation with:

```python
import mmdet
print(mmdet.__version__)

# Try importing core components
from mmdet.apis import init_detector, inference_detector
from mmdet.structures import DetDataSample
```

You can also run a simple inference example:

```python
import mmdet
from mmdet.apis import inference_detector, init_detector

# Initialize the detector
config_file = 'configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py'
checkpoint_file = 'checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth'
model = init_detector(config_file, checkpoint_file, device='cuda:0')

# Perform inference on an image
inference_detector(model, 'demo/demo.jpg')
```

Sources: [tools/deployment/test_torchserver.py:9-13]()

## Setting Up for Development

### Pre-commit Hooks

MMDetection uses pre-commit hooks to ensure code quality. To set them up:

```bash
pip install pre-commit
pre-commit install
```

The hooks will automatically check code formatting, style, and potential issues before each commit.

Sources: [.pre-commit-config.yaml](), [.pre-commit-config-zh-cn.yaml]()

### Environment Variables

For development, consider setting these environment variables:

```bash
# For CUDA device usage
export CUDA_VISIBLE_DEVICES=0,1,2,3

# For distributed training
export PORT=29500
```

## Special Setup for Multimodal Models

### Setting Up for GLIP and GroundingDINO

These models require additional dependencies for language model support:

```bash
# Install multimodal dependencies
pip install -r requirements/multimodal.txt
# or
mim install mmdet[multimodal]
```

If you encounter issues accessing Hugging Face for BERT models, you can download and save them locally:

```python
from transformers import BertConfig, BertModel
from transformers import AutoTokenizer

config = BertConfig.from_pretrained("bert-base-uncased")
model = BertModel.from_pretrained("bert-base-uncased", add_pooling_layer=False, config=config)
tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

config.save_pretrained("your_path/bert-base-uncased")
model.save_pretrained("your_path/bert-base-uncased")
tokenizer.save_pretrained("your_path/bert-base-uncased")
```

Then update your configuration file to use the local path:

```python
language_model=dict(
    type='BertModel',
    name='your_path/bert-base-uncased',  # Changed from 'bert-base-uncased'
    # other parameters...
)
```

Sources: [configs/glip/README.md:15-57](), [configs/grounding_dino/README.md:15-42](), [mmdet/models/detectors/glip.py:26-34](), [mmdet/models/language_models/bert.py]()

## Deployment Setup

### TorchServe Setup

For model deployment using TorchServe:

```bash
# Install TorchServe
pip install torch-model-archiver
pip install torchserve

# Convert MMDetection model to TorchServe format
python tools/deployment/mmdet2torchserve.py \
    configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py \
    checkpoints/faster_rcnn_r50_fpn_1x_coco.pth \
    --output-folder ./deploy_model \
    --model-name faster_rcnn
```

Start the TorchServe service:

```bash
torchserve --start --model-store ./deploy_model \
    --models faster_rcnn=faster_rcnn.mar
```

Sources: [tools/deployment/mmdet2torchserve.py](), [tools/deployment/mmdet_handler.py](), [docker/serve/config.properties](), [docker/serve/entrypoint.sh]()

## Troubleshooting Common Issues

### CUDA and GPU Issues

If you encounter CUDA-related issues:

1. Verify your CUDA installation with `nvcc --version`
2. Ensure PyTorch is built with CUDA support: `torch.cuda.is_available()`
3. Try setting `CUDA_VISIBLE_DEVICES` environment variable

### Missing Dependencies

If you encounter missing dependency errors:

1. Install the specific extra requirements: `pip install "mmdet[multimodal]"` or `pip install "mmdet[tracking]"`
2. For development dependencies: `pip install -r requirements/tests.txt`

### Pre-commit Hook Issues

If pre-commit hooks fail:

1. Run `pre-commit run --all-files` to identify issues
2. Fix the identified style and formatting issues
3. Try committing again

Sources: [setup.py:31-55]()

## Next Steps

After successful installation, you can:

1. Proceed to [Architecture Overview](#3) to understand MMDetection components
2. Explore [Models](#4) to learn about available detection models
3. Set up [Datasets](#5) for training and evaluation

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/docker/Dockerfile](.circleci/docker/Dockerfile)
- [.github/ISSUE_TEMPLATE/error-report.md](.github/ISSUE_TEMPLATE/error-report.md)
- [.github/ISSUE_TEMPLATE/reimplementation_questions.md](.github/ISSUE_TEMPLATE/reimplementation_questions.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [requirements/tests.txt](requirements/tests.txt)
- [setup.py](setup.py)

</details>



This document explains how to set up and use a Docker environment for MMDetection. Using Docker provides a consistent, isolated environment with pre-configured dependencies, making it easier to develop and deploy detection models regardless of your host system configuration.

For information about manual installation without Docker, see [Installation and Setup](#2).

## Why Use Docker with MMDetection

Docker provides several benefits for MMDetection users:

- **Consistent environment**: Ensures the same software stack across different machines
- **Pre-configured dependencies**: Avoids compatibility issues with CUDA, PyTorch, and other libraries
- **Isolation**: Prevents conflicts with existing system packages
- **Easy deployment**: Simplifies distribution of your working environment

```mermaid
flowchart TD
    subgraph "Host System"
        OS["Operating System"]
        Docker["Docker Engine"]
        NVIDIA["NVIDIA Driver"]
    end
    
    subgraph "MMDetection Container"
        PyTorch["PyTorch/CUDA"]
        MMCV["MMCV"]
        MMEngine["MMEngine"]
        MMDet["MMDetection Code"]
    end
    
    OS --> Docker
    NVIDIA --> Docker
    Docker --> "MMDetection Container"
```

Sources: [docker/Dockerfile:1-40]()

## Available Docker Images

MMDetection provides an official Dockerfile that builds an image with:

- PyTorch (default: 1.9.0)
- CUDA (default: 11.1)
- CUDNN (default: 8)
- MMEngine, MMCV and other dependencies
- MMDetection codebase

The Docker image is based on the official PyTorch image and includes all necessary dependencies for development and inference.

```mermaid
flowchart LR
    Base["pytorch/pytorch"] --> MMDetImage["MMDetection Image"]
    MMDetImage --> |Contains| PyTorch["PyTorch + CUDA"]
    MMDetImage --> |Contains| MMLibs["MMEngine + MMCV"]
    MMDetImage --> |Contains| MMDet["MMDetection Code"]
    MMDetImage --> |Contains| Tools["Development Tools"]
```

Sources: [docker/Dockerfile:1-6](), [docker/Dockerfile:31-40]()

## Building the Docker Image

You can build the MMDetection Docker image using the provided Dockerfile:

1. Clone the MMDetection repository:
```bash
git clone https://github.com/open-mmlab/mmdetection.git
cd mmdetection
```

2. Build the Docker image:
```bash
docker build -t mmdetection docker/
```

### Customizing the Build

You can customize the PyTorch and CUDA versions by specifying build arguments:

```bash
docker build -t mmdetection \
    --build-arg PYTORCH=1.8.0 \
    --build-arg CUDA=10.2 \
    --build-arg CUDNN=7 \
    docker/
```

Available configurations are determined by the PyTorch Docker image tags. Check the [PyTorch Docker Hub](https://hub.docker.com/r/pytorch/pytorch/tags) for available options.

Sources: [docker/Dockerfile:1-4]()

## Running the MMDetection Container

### Basic Usage

To start a container with GPU support:

```bash
docker run --gpus all --shm-size=8g -it mmdetection
```

The `--shm-size=8g` option increases shared memory size, which is necessary for DataLoader with multiple workers.

### Mounting Data and Code

For development, you'll typically want to mount your local code and data directories:

```bash
docker run --gpus all --shm-size=8g \
    -v /path/to/data:/mmdetection/data \
    -v /path/to/your/code:/mmdetection/your_code \
    -it mmdetection
```

### Development Workflow

```mermaid
flowchart LR
    subgraph "Host System"
        Code["Local Code"]
        Data["Local Data"]
        Results["Results"]
    end
    
    subgraph "Docker Container"
        MountedCode["Mounted Code"]
        MountedData["Mounted Data"]
        Training["Training Process"]
        Inference["Inference"]
        OutputResults["Output Results"]
    end
    
    Code <--> MountedCode
    Data --> MountedData
    MountedCode --> Training
    MountedData --> Training
    MountedCode --> Inference
    MountedData --> Inference
    Training --> OutputResults
    Inference --> OutputResults
    OutputResults --> Results
```

Sources: [docker/Dockerfile:40]()

## Environment Configuration

The Docker image includes the following important configurations:

### CUDA Architecture

The image is configured with CUDA architecture support for multiple GPU generations:

```
TORCH_CUDA_ARCH_LIST="6.0 6.1 7.0 7.5 8.0 8.6+PTX"
```

This ensures optimized CUDA code generation for a wide range of NVIDIA GPUs.

### Installed System Dependencies

The Dockerfile installs these system dependencies:

- ffmpeg
- libsm6
- libxext6
- git
- ninja-build
- libglib2.0-0
- libxrender-dev

These libraries are required for video handling, GUI operations, and compilation tasks within MMDetection.

### Python Dependencies

The container includes:

1. Core dependencies:
   - PyTorch with CUDA support
   - OpenMIM (package manager for OpenMMLab projects)
   - MMEngine (≥0.7.1)
   - MMCV (≥2.0.0rc4)

2. MMDetection itself is installed in development mode (`pip install -e .`)

Sources: [docker/Dockerfile:7-10](), [docker/Dockerfile:25-28](), [docker/Dockerfile:31-38]()

## Common Operations

### Training a Model

To train a model in the Docker container:

```bash
# Inside the container
cd /mmdetection
python tools/train.py configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py
```

### Running Inference

To run inference with a trained model:

```bash
# Inside the container
cd /mmdetection
python demo/image_demo.py demo/demo.jpg \
    configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py \
    checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth
```

## Troubleshooting

### CUDA Issues

If you encounter CUDA errors:

1. Verify your NVIDIA drivers are properly installed on the host
2. Ensure you're using the `--gpus all` flag when running the container
3. Check GPU compatibility with the CUDA version in the container

### Memory Issues

For "CUDA out of memory" or shared memory errors:

1. Increase shared memory with `--shm-size=16g` or higher
2. Reduce batch size in your config file
3. Use a GPU with more memory

### Permission Issues

If you encounter permission issues with mounted volumes:

```bash
docker run --gpus all --shm-size=8g \
    -v /path/to/data:/mmdetection/data \
    --user $(id -u):$(id -g) \
    -it mmdetection
```

Sources: [docker/Dockerfile:1-40]()

## CI/CD Docker Configuration

MMDetection also provides a simpler Docker configuration used for Continuous Integration:

```
ARG PYTORCH="1.8.1"
ARG CUDA="10.2"
ARG CUDNN="7"
```

This minimal configuration is used in CI/CD pipelines and installs only essential dependencies needed for testing.

Sources: [.circleci/docker/Dockerfile:1-11]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This document provides a comprehensive overview of the MMDetection framework's architecture and its core components. MMDetection is a modular object detection toolbox with a flexible design that supports various detection paradigms.

For detailed information about installation, see [Installation and Setup](#2). For specific model implementations, see [Models](#4).

## 1. System Architecture

MMDetection adopts a highly modular architecture designed to support flexibility and extensibility across different object detection paradigms. The framework is organized into several interconnected components that work together during training and inference.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface\n(tools/*.py)"]
        API["Python API\n(mmdet.apis)"]
    end
    
    subgraph "Core Components Layer"
        Detectors["Detectors\n(mmdet.models.detectors)"]
        Registry["Registry System\n(MODELS, DATASETS, etc.)"]
        DataModule["Data Pipeline\n(Datasets & Transforms)"]
    end
    
    subgraph "Model Components Layer"
        Backbone["Backbones\n(ResNet, Swin, etc.)"]
        Neck["Necks\n(FPN, etc.)"]
        Head["Heads\n(Dense/ROI Heads)"]
    end
    
    subgraph "Infrastructure Layer"
        Config["Configuration System"]
        Engine["MMEngine\n(Runner, Hook, etc.)"]
        Utils["Utilities"]
    end
    
    CLI --> Detectors
    API --> Detectors
    
    Detectors --> Backbone
    Detectors --> Neck
    Detectors --> Head
    
    Detectors --> Registry
    DataModule --> Registry
    Backbone --> Registry
    Neck --> Registry
    Head --> Registry
    
    Registry --> Config
    Engine --> Config
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/models/detectors/base.py:1-156]()
- [mmdet/models/detectors/__init__.py:1-75]()

### 1.1 Key Components

The architecture consists of four main layers:

1. **User Interface Layer**: Command-line tools and Python APIs that provide entry points for users to interact with the framework.

2. **Core Components Layer**: Key abstractions including:
   - **Detectors**: Define detection model architectures
   - **Registry System**: Manages component registration
   - **Data Pipeline**: Handles dataset operations and transformations

3. **Model Components Layer**: Building blocks for detection models including:
   - **Backbones**: Feature extraction networks
   - **Necks**: Feature transformation/fusion components
   - **Heads**: Task-specific prediction components

4. **Infrastructure Layer**: Provides the foundation for the framework:
   - **Configuration System**: Configures components via Python dictionaries
   - **MMEngine**: Core training/evaluation engine
   - **Utilities**: Common tools and helper functions

## 2. Detector Hierarchy

MMDetection implements various detection algorithms through a hierarchical class structure, with specialized detector classes inheriting from base classes.

```mermaid
classDiagram
    BaseDetector <|-- SingleStageDetector
    BaseDetector <|-- TwoStageDetector
    BaseDetector <|-- DetectionTransformer
    
    SingleStageDetector <|-- FCOS
    SingleStageDetector <|-- RetinaNet
    SingleStageDetector <|-- YOLOX
    SingleStageDetector <|-- RTMDet
    
    TwoStageDetector <|-- FasterRCNN
    TwoStageDetector <|-- MaskRCNN
    TwoStageDetector <|-- CascadeRCNN
    
    DetectionTransformer <|-- DETR
    DetectionTransformer <|-- DeformableDETR
    DetectionTransformer <|-- DINO
    
    class BaseDetector {
        +extract_feat()
        +forward()
        +loss()
        +predict()
        #_forward()
    }
    
    class SingleStageDetector {
        -backbone
        -neck
        -bbox_head
        +extract_feat()
        +forward_train()
        +simple_test()
    }
    
    class TwoStageDetector {
        -backbone
        -neck
        -rpn_head
        -roi_head
        +extract_feat()
        +forward_train()
        +simple_test()
    }
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/__init__.py:1-75]()

### 2.1 BaseDetector

`BaseDetector` is the abstract base class for all detectors in MMDetection. It inherits from `BaseModel` in MMEngine and defines the common interface for all detection models:

```
- forward(): Unified entry point for training, inference, or feature extraction
- loss(): Calculate losses from inputs and data samples
- predict(): Generate predictions from inputs with post-processing
- _forward(): Network forward without post-processing (abstract method)
- extract_feat(): Extract features from images (abstract method)
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()

### 2.2 Detector Types

MMDetection supports three main detector paradigms:

1. **Single-Stage Detectors**: Directly predict object locations and categories from feature maps
   - Examples: RetinaNet, YOLO, FCOS, RTMDet
   - Key components: backbone, (optional) neck, and bbox_head

2. **Two-Stage Detectors**: First generate region proposals, then refine and classify them
   - Examples: Faster R-CNN, Mask R-CNN, Cascade R-CNN
   - Key components: backbone, (optional) neck, rpn_head, and roi_head

3. **Transformer-Based Detectors**: Use transformer architectures for detection
   - Examples: DETR, Deformable DETR, DINO
   - Typically use query-based architectures with encoder-decoder transformers

Sources:
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/rpn.py:15-81]()
- [mmdet/models/detectors/dino.py:18-229]()

## 3. Model Components

MMDetection models are composed of modular components that can be combined in various ways to create different detection architectures.

```mermaid
flowchart TD
    subgraph "Detector"
        direction TB
        Input["Input Image"] --> Backbone
        Backbone --> Neck
        Neck --> Head
        Head --> Output["Detection Results"]
        
        subgraph "Single-Stage Path"
            Neck --> DenseHead["Dense Head\n(e.g., RetinaHead)"]
            DenseHead --> Pred["Predictions\n(cls_score, bbox_pred)"]
        end
        
        subgraph "Two-Stage Path"
            Neck --> RPNHead["RPN Head"]
            RPNHead --> Proposals["Region Proposals"]
            Proposals --> ROIHead["ROI Head"]
            ROIHead --> ROIFeatures["ROI Features"]
            ROIFeatures --> BBoxHead["BBox Head"]
            ROIFeatures --> MaskHead["Mask Head (optional)"]
        end
    end
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/dense_heads/__init__.py:1-72]()

### 3.1 Backbones

Backbones are responsible for extracting features from input images. MMDetection supports numerous backbone networks:

- Classic CNN architectures: ResNet, ResNeXt, VGG
- Lightweight networks: MobileNet, ShuffleNet
- Modern architectures: Swin Transformer, HRNet

Backbones generate multi-scale feature maps that capture both low-level and high-level visual patterns.

Sources:
- [mmdet/models/detectors/base.py:126-128]()
- [mmdet/models/detectors/single_stage.py:146-149]()
- [mmdet/models/detectors/two_stage.py:100-113]()

### 3.2 Necks

Necks connect backbones to heads, enhancing features through operations like:

- Feature Pyramid Network (FPN): Creates multi-scale feature representations
- Path Aggregation Network (PAN): Improves information flow between different levels
- BiFPN: Bidirectional feature fusion

Necks help address scale variation by creating more discriminative feature representations across different scales.

Sources:
- [mmdet/models/detectors/single_stage.py:146-149]()
- [mmdet/models/detectors/two_stage.py:100-113]()

### 3.3 Heads

Heads predict object locations, classes, and (optionally) masks from features:

- **Dense Heads**: Process all feature positions for single-stage detectors
  - Examples: RetinaHead, FCOSHead, YOLOXHead

- **RPN Heads**: Generate region proposals for two-stage detectors
  - Example: RPNHead

- **ROI Heads**: Process region proposals for two-stage detectors
  - Components: bbox_head, mask_head (optional)

Sources:
- [mmdet/models/dense_heads/__init__.py:1-72]()
- [mmdet/models/detectors/two_stage.py:138-144]()
- [mmdet/models/detectors/rpn.py:15-81]()

## 4. Registry System

The registry system is a core design pattern in MMDetection that enables dynamic component building from configuration files. It maintains mappings between component names and their implementations.

```mermaid
flowchart TD
    Config["Configuration File"] --> ConfigDict["Config Dictionary"]
    ConfigDict --> Builder["build_from_cfg()"]
    Registry["Registry\n(MODELS, DATASETS, etc.)"] --> Builder
    Builder --> Component["Built Component"]
    
    subgraph "Registry Examples"
        MODELS["MODELS Registry"] --- Backbones["Backbones"]
        MODELS --- Necks["Necks"]
        MODELS --- Heads["Heads"]
        MODELS --- Detectors["Detectors"]
        DATASETS["DATASETS Registry"] --- CocoDataset["CocoDataset"]
        DATASETS --- VOCDataset["VOCDataset"]
        TRANSFORMS["TRANSFORMS Registry"] --- LoadImage["LoadImage"]
        TRANSFORMS --- Resize["Resize"]
    end
```

Sources:
- [mmdet/registry.py]()
- [mmdet/models/detectors/two_stage.py:34-61]()
- [mmdet/models/detectors/single_stage.py:30-35]()
- [mmdet/apis/inference.py:66]()

### 4.1 Registry Types

MMDetection uses several registries to manage different component types:

- `MODELS`: For model components (detectors, backbones, necks, heads)
- `DATASETS`: For dataset classes
- `TRANSFORMS`: For data transformation operations
- `HOOKS`: For training hooks
- `METRICS`: For evaluation metrics

Each registry allows components to be built dynamically from configurations.

Sources:
- [mmdet/apis/inference.py:66]()
- [mmdet/models/detectors/base.py:17]()
- [mmdet/models/detectors/two_stage.py:15]()

### 4.2 Component Registration

Components are registered using decorators:

```python
@MODELS.register_module()
class TwoStageDetector(BaseDetector):
    # Component implementation
```

This registers the class with the MODELS registry, making it accessible by name in configuration files.

Sources:
- [mmdet/models/detectors/two_stage.py:15]()
- [mmdet/models/detectors/single_stage.py:12]()
- [mmdet/models/detectors/rpn.py:14]()

## 5. Data Processing Pipeline

MMDetection uses a flexible data pipeline for loading, transforming, and preparing data for models.

```mermaid
flowchart LR
    RawData["Raw Data\n(Images & Annotations)"] --> Dataset["Dataset Class\n(CocoDataset, etc.)"]
    Dataset --> TransformPipeline["Transform Pipeline"]
    TransformPipeline --> BatchedData["Batched Data"]
    BatchedData --> Model["Detection Model"]
    
    subgraph "Transform Pipeline"
        Loading["Loading Transforms\n(LoadImageFromFile, etc.)"] --> Augmentation["Augmentation Transforms\n(Resize, RandomFlip, etc.)"]
        Augmentation --> Formatting["Formatting Transforms\n(PackDetInputs)"]
    end
```

Sources:
- [mmdet/apis/inference.py:150-186]()
- [mmdet/apis/inference.py:122-196]()

### 5.1 Datasets

Dataset classes manage data loading and annotation parsing:

- `CocoDataset`: For MS COCO format datasets
- `VOCDataset`: For Pascal VOC format datasets
- `CustomDataset`: For custom dataset formats

Datasets provide standardized access to images and annotations.

Sources:
- [mmdet/apis/inference.py:100-102]()

### 5.2 Data Transforms

Transforms process data through a sequence of operations:

1. **Loading Transforms**: Load images and annotations
   - `LoadImageFromFile`, `LoadAnnotations`

2. **Augmentation Transforms**: Apply data augmentation
   - `Resize`, `RandomFlip`, `RandomCrop`, etc.

3. **Formatting Transforms**: Prepare data for model input
   - `PackDetInputs`: Package processed data into standard format

Sources:
- [mmdet/apis/inference.py:150-186]()
- [mmdet/utils/misc.py:89-122]()

### 5.3 Data Structures

MMDetection uses standardized data structures for detections:

- `DetDataSample`: Container for detection data
- `InstanceData`: Storage for instance-level annotations/predictions
  - Contains `bboxes`, `labels`, `masks`, etc.

These structures maintain consistent data organization throughout the pipeline.

Sources:
- [mmdet/apis/inference.py:139-141]()
- [mmdet/models/utils/misc.py:125-197]()
- [mmdet/models/detectors/base.py:130-156]()

## 6. Training and Inference Workflows

MMDetection provides streamlined workflows for model training and inference.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        Config["Configuration"] --> Runner["MMEngine Runner"]
        Runner --> |build| TrainModel["Detection Model"]
        Runner --> |build| TrainDataset["Training Dataset"]
        Runner --> |build| TrainOptimizer["Optimizer"]
        
        TrainDataset --> |data batch| TrainModel
        TrainModel --> |forward| Loss["Loss Computation"]
        Loss --> |backward| TrainOptimizer
        TrainOptimizer --> |update| TrainModel
        TrainModel --> |save| Checkpoint["Model Checkpoint"]
    end
    
    subgraph "Inference Workflow"
        InitModel["init_detector()\n(Load Model)"] --> Input["Input Image"]
        Input --> InferenceDetector["inference_detector()"]
        InferenceDetector --> Predictions["Detection Results"]
    end
    
    Checkpoint --> InitModel
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [mmdet/apis/__init__.py:1-9]()

### 6.1 Training Process

MMDetection uses MMEngine's Runner for training:

1. Configuration file defines model architecture, datasets, and training settings
2. Runner builds model, datasets, and optimization components
3. Training loop processes batches and updates model parameters
4. Hooks monitor progress and save checkpoints

Sources:
- [mmdet/models/detectors/base.py:58-99]()
- [mmdet/models/detectors/single_stage.py:63-79]()
- [mmdet/models/detectors/two_stage.py:146-194]()

### 6.2 Inference Process

Inference is handled through dedicated API functions:

1. `init_detector()`: Initialize a detector from a config file and checkpoint
   - Builds model components and loads weights
   - Sets up model for inference

2. `inference_detector()`: Run inference on images
   - Preprocesses inputs
   - Runs model forward pass
   - Post-processes outputs into detection results

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/single_stage.py:81-114]()
- [mmdet/models/detectors/two_stage.py:196-243]()
- [demo/image_demo.py:174-184]()

### 6.3 The DetInferencer

MMDetection provides a high-level `DetInferencer` class for easy inference:

```python
# Initialize inferencer with model name or config
inferencer = DetInferencer(model='rtmdet-s')

# Run inference on an image
results = inferencer(inputs='demo.jpg')
```

Sources:
- [mmdet/apis/__init__.py:1-9]()
- [demo/image_demo.py:179]()

## Conclusion

MMDetection's architecture is built around modularity and extensibility. The framework:

1. Implements a diverse range of detection algorithms through a unified interface
2. Uses a component-based design that enables mixing and matching various parts
3. Provides a registry system for dynamic component building from configs
4. Supports standardized data processing and transformation
5. Offers streamlined workflows for both training and inference

This architecture allows researchers and developers to easily implement, train, and deploy state-of-the-art object detection models, while maintaining flexibility for customization.

---

# Page: Registry System

# Registry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [configs/lvis/README.md](configs/lvis/README.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/backbones/hrnet.py](mmdet/models/backbones/hrnet.py)
- [mmdet/models/backbones/resnet.py](mmdet/models/backbones/resnet.py)
- [mmdet/models/backbones/resnext.py](mmdet/models/backbones/resnext.py)
- [mmdet/models/backbones/ssd_vgg.py](mmdet/models/backbones/ssd_vgg.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



The Registry System in MMDetection is a central architectural pattern that enables dynamic registration and retrieval of components, creating a highly modular and extensible framework. This system allows developers to add new models, datasets, transformations, and other components without modifying existing code.

This page focuses on the registry mechanism itself. For specific component implementations, see related pages such as [Models](#4), [Datasets](#5), or [Training](#6).

## Registry System Overview

The registry system serves as a factory that maps string identifiers to Python classes, enabling MMDetection to:
1. Dynamically construct objects from configuration dictionaries
2. Support a plug-and-play architecture where components can be easily swapped
3. Enable automatic discovery of new components through decoration

```mermaid
flowchart TD
    subgraph "Registry System"
        Registry["Registry Classes\n(MODELS, DATASETS, etc.)"]
        register["register_module()\ndecorator"]
        build["build_from_cfg()\nfunction"]
    end
    
    subgraph "Component Definitions"
        Models["Model Classes\n(ResNet, YOLOV3, etc.)"]
        Datasets["Dataset Classes\n(CocoDataset, VOCDataset, etc.)"]
        Transforms["Transform Classes"]
    end
    
    subgraph "Configuration"
        Config["Config Files (.py)"]
    end
    
    subgraph "Runtime"
        Instantiation["Component Instantiation"]
    end
    
    register --> Models
    register --> Datasets
    register --> Transforms
    
    Models --> Registry
    Datasets --> Registry
    Transforms --> Registry
    
    Config --> build
    Registry --> build
    build --> Instantiation
```

Sources:
- `mmdet/datasets/coco.py:13`
- `mmdet/models/backbones/resnet.py:305-306`
- `mmdet/datasets/xml_style.py:13-14`

## Key Registries in MMDetection

MMDetection uses several primary registries to organize different types of components:

| Registry | Purpose | Example Components |
|----------|---------|-------------------|
| `MODELS` | All model-related components | Backbones, necks, heads, detectors |
| `DATASETS` | Dataset implementations | CocoDataset, VOCDataset, ConcatDataset |
| `TRANSFORMS` | Data transformation operations | Loading, augmentation, formatting |
| `HOOKS` | Training hooks and callbacks | Checkpointing, logging, visualization |
| `METRICS` | Evaluation metrics | mAP, Recall, Precision |

Sources:
- `mmdet/datasets/__init__.py:38-52`
- `mmdet/models/detectors/__init__.py:62-74`
- `mmdet/models/dense_heads/__init__.py:56-71`
- `mmdet/datasets/utils.py:39-40`

## Registration Mechanism

The registration process uses Python decorators to associate classes with their respective registries. This mechanism allows for easy discovery and instantiation of components.

```mermaid
sequenceDiagram
    participant Developer
    participant Class as "Component Class"
    participant Decorator as "@REGISTRY.register_module()"
    participant Registry as "Registry (e.g., MODELS)"
    participant Builder as "build_xxx function"
    participant Config as "Configuration"
    participant Runtime as "Runtime System"
    
    Developer->>Class: Define class
    Developer->>Decorator: Apply decorator to class
    Decorator->>Registry: Register class with name
    Config->>Builder: Provide component config
    Builder->>Registry: Look up class by name
    Registry-->>Builder: Return class
    Builder->>Runtime: Instantiate class with config
```

### Registration Example

Here's how components are registered in MMDetection:

```python
# Component registration using decorator
@MODELS.register_module()
class ResNet(BaseModule):
    # Class implementation
    ...

# A component can be registered with a custom name
@DATASETS.register_module(name='VOC')
class VOCDataset(XMLDataset):
    # Class implementation
    ...
```

Sources:
- `mmdet/models/backbones/resnet.py:305`
- `mmdet/datasets/voc.py:6-7`
- `mmdet/datasets/lvis.py:331`

## Component Retrieval and Building

After registration, components can be built from configuration dictionaries:

```python
# Build a model from config
model_cfg = dict(
    type='ResNet',  # The registered name
    depth=50,       # Constructor arguments
    # ...other parameters
)
model = MODELS.build(model_cfg)
```

The building process:
1. Extracts the component type from the config
2. Looks up the class in the registry by name
3. Instantiates the class with the remaining config parameters
4. May recursively build nested components

```mermaid
flowchart LR
    subgraph "Registry Mechanism"
        Config["Configuration Dictionary"]
        Config --> |"type='ResNet'"| Registry["MODELS Registry"]
        Registry --> |"Find Class"| Class["ResNet Class"]
        Config --> |"parameters"| Instantiate["Instantiation"]
        Class --> Instantiate
        Instantiate --> Object["ResNet Object"]
    end
```

Sources:
- `mmdet/models/utils/__init__.py:24-36`
- `mmdet/models/backbones/resnet.py:305-368`

## Registry Hierarchies

MMDetection organizes its components into hierarchical structures, enabling inheritance and specialization:

```mermaid
graph TD
    subgraph "Model Registry Hierarchy"
        MODELS["MODELS Registry"]
        
        MODELS --> Backbones["Backbone Components"]
        MODELS --> Necks["Neck Components"]
        MODELS --> Heads["Head Components"]
        MODELS --> Detectors["Detector Components"]
        
        Backbones --> ResNet["ResNet"]
        Backbones --> ResNeXt["ResNeXt"]
        Backbones --> HRNet["HRNet"]
        
        Detectors --> BaseDetector["BaseDetector"]
        BaseDetector --> Single["SingleStageDetector"]
        BaseDetector --> Two["TwoStageDetector"]
        
        Single --> YOLO["YOLOV3"]
        Single --> RetinaNet["RetinaNet"]
        Two --> FasterRCNN["FasterRCNN"]
    end
    
    subgraph "Dataset Registry Hierarchy"
        DATASETS["DATASETS Registry"]
        
        DATASETS --> BaseDet["BaseDetDataset"]
        
        BaseDet --> Coco["CocoDataset"]
        BaseDet --> VOC["VOCDataset"]
        BaseDet --> LVIS["LVISDataset"]
        
        Coco --> CityscapesDataset["CityscapesDataset"]
    end
```

Sources:
- `mmdet/models/detectors/__init__.py:62-74`
- `mmdet/models/backbones/resnet.py:305`
- `mmdet/models/backbones/resnext.py:109`
- `mmdet/models/backbones/hrnet.py:203`
- `mmdet/datasets/coco.py:13`
- `mmdet/datasets/voc.py:6`
- `mmdet/datasets/lvis.py:12-13`
- `mmdet/datasets/cityscapes.py:11-12`

## Registry Implementation Details

The registry system implementation involves several key components:

1. **Registry Class**: A mapping class that manages the association between names and classes
2. **Registration Decorator**: A decorator function that adds classes to the registry
3. **Builder Function**: A function that constructs instances from configuration using the registry

### Registration Decorator

The `register_module()` decorator is a method of the Registry class that adds a class to the registry:

```python
@MODELS.register_module()  # Basic registration with class name as key
class ResNet(BaseModule):
    ...

@DATASETS.register_module(name='LVIS')  # Custom name registration
class LVISDataset(CocoDataset):
    ...
```

### Building from Registry

The building process takes a configuration dictionary and instantiates the corresponding class:

```python
# Simple building example - pseudocode from the implementation
def build_from_cfg(cfg, registry):
    # Get the class type from config
    obj_type = cfg.pop('type')
    # Find the class in the registry
    obj_cls = registry.get(obj_type)
    # Instantiate the object with remaining config
    return obj_cls(**cfg)
```

Sources:
- `mmdet/models/backbones/resnet.py:305`
- `mmdet/datasets/lvis.py:331`
- `mmdet/datasets/utils.py:39-44`

## Practical Example: Model Registration and Building

Let's follow a complete example of how a model component is registered and built:

1. **Registration**: The ResNet backbone is registered to the MODELS registry:

```python
@MODELS.register_module()
class ResNet(BaseModule):
    # Class implementation with __init__, forward, etc.
    ...
```

2. **Configuration**: A config file defines a model using this backbone:

```python
# Example config - simplified
model = dict(
    type='FasterRCNN',  # Detector type
    backbone=dict(
        type='ResNet',  # Registered backbone
        depth=50,
        out_indices=(0, 1, 2, 3),
        # Other parameters...
    ),
    # Neck, head, etc.
)
```

3. **Building**: The system builds the model from the config:
   - First builds the `FasterRCNN` detector
   - Inside `FasterRCNN.__init__`, it builds the `ResNet` backbone
   - Each component is retrieved from its registry and initialized with parameters

```mermaid
flowchart TD
    Config["Configuration Dictionary"] --> BuildModel["build_model()"]
    BuildModel --> DetectorCfg["Extract detector config\ntype='FasterRCNN'"]
    DetectorCfg --> FindDetector["Find in MODELS registry"]
    FindDetector --> InstDetector["Instantiate FasterRCNN"]
    
    InstDetector --> BackboneCfg["Extract backbone config\ntype='ResNet'"]
    BackboneCfg --> FindBackbone["Find in MODELS registry"]
    FindBackbone --> InstBackbone["Instantiate ResNet"]
    
    InstBackbone --> BackboneObj["ResNet instance"]
    BackboneObj --> DetectorObj["FasterRCNN instance"]
    DetectorObj --> FinalModel["Complete Model"]
```

Sources:
- `mmdet/models/backbones/resnet.py:305-368`

## Registry Usage in Transforms Pipeline

The registry system is also extensively used in the data transformation pipeline, where each transform operation is registered and retrieved:

```mermaid
flowchart LR
    Config["Transform Pipeline Config"] --> Build["build_pipeline()"]
    
    Build --> Extract["Extract transform configs"]
    Extract --> |"For each transform"| TransformBuild["build_transform()"]
    
    TransformBuild --> FindRegistry["Find in TRANSFORMS registry"]
    FindRegistry --> InstTransform["Instantiate transform"]
    InstTransform --> Pipeline["Complete transform pipeline"]
    
    Pipeline --> |"Applied to"| Dataset["Dataset"]
```

In actual implementation, transforms are registered in a similar pattern:

```python
@TRANSFORMS.register_module()
class RandomFlip(BaseTransform):
    # Implementation
    ...
```

And the utility function in `mmdet/datasets/utils.py` shows how transforms are retrieved:

```python
def get_loading_pipeline(pipeline):
    loading_pipeline_cfg = []
    for cfg in pipeline:
        obj_cls = TRANSFORMS.get(cfg['type'])
        # Logic to filter loading transforms
        # ...
    return loading_pipeline_cfg
```

Sources:
- `mmdet/datasets/utils.py:9-48`
- `mmdet/datasets/dataset_wrappers.py:54-60`

## Benefits of the Registry System

The registry system provides several key benefits to MMDetection:

1. **Modularity**: Components can be developed and tested independently
2. **Extensibility**: New components can be added without modifying existing code
3. **Configuration-driven**: Model architectures can be defined and modified through configuration files
4. **Dynamic loading**: Components can be loaded based on runtime requirements
5. **Hierarchical organization**: Creates clear relationships between components

This architecture supports rapid development and experimentation by allowing researchers to:
- Swap components easily (e.g., different backbones in the same detector)
- Add new implementations (e.g., new datasets or model architectures)
- Create complex pipelines by combining registered components

Sources:
- `mmdet/datasets/__init__.py:38-52`
- `mmdet/models/detectors/__init__.py:62-74`
- `mmdet/models/dense_heads/__init__.py:56-71`

## Registry System Integration with Configuration

The registry system integrates closely with MMDetection's configuration system. Configuration files define which components to use and their parameters. The registry system then resolves these components at runtime:

```mermaid
flowchart TD
    subgraph "Runtime Process"
        Config["Configuration File"] --> Parser["Config Parser"]
        Parser --> ComponentCfgs["Component Configs"]
        ComponentCfgs --> |"For each component"| BuildComponent["build_component()"]
        BuildComponent --> |"type: component name"| RegistryLookup["Registry Lookup"]
        RegistryLookup --> ComponentClass["Component Class"]
        BuildComponent --> |"parameters"| Instantiation["Instantiation"]
        ComponentClass --> Instantiation
        Instantiation --> Model["Assembled Model"]
    end
```

This integration enables powerful features like:
- Constructing complex model architectures from simple config files
- Experimenting with different components via config changes
- Sharing and reproducing research setups easily

Sources:
- `mmdet/models/utils/__init__.py:24-36`
- `mmdet/datasets/dataset_wrappers.py:54-60`

## Conclusion

The Registry System is a cornerstone of MMDetection's architecture, providing the flexibility and modularity that makes the framework powerful and extensible. By decoupling component definitions from their usage, it allows researchers to focus on developing new algorithms without worrying about integration details.

Understanding the registry system is essential for both using MMDetection effectively and contributing new components to the framework.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This page documents the model architecture system in MMDetection, focusing on the detector class hierarchy, architecture types, and component organization. For information on training and inference workflows, see [Training](#6) and [Inference](#7) pages respectively.

MMDetection provides a flexible framework for implementing various object detection models by organizing them into well-defined hierarchies and standardized components. This page explains how these models are structured, related, and can be customized.

## Model Hierarchy

The MMDetection models are organized in a hierarchical inheritance structure, with three main detector types:

```mermaid
classDiagram
    BaseModel <|-- BaseDetector
    BaseDetector <|-- SingleStageDetector
    BaseDetector <|-- TwoStageDetector
    BaseDetector <|-- DetectionTransformer
    
    SingleStageDetector <|-- RetinaNet
    SingleStageDetector <|-- FCOS
    SingleStageDetector <|-- YOLOX
    
    TwoStageDetector <|-- FasterRCNN
    TwoStageDetector <|-- MaskRCNN
    TwoStageDetector <|-- CascadeRCNN
    
    DetectionTransformer <|-- DETR
    DetectionTransformer <|-- DeformableDETR
    DetectionTransformer <|-- DINO
    
    class BaseDetector {
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    
    class SingleStageDetector {
        +backbone
        +neck
        +bbox_head
    }
    
    class TwoStageDetector {
        +backbone
        +neck
        +rpn_head
        +roi_head
    }
    
    class DetectionTransformer {
        +backbone
        +neck
        +encoder
        +decoder
    }
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()</a>
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/__init__.py:1-75]()</a>

## BaseDetector Class

All detectors in MMDetection inherit from the abstract `BaseDetector` class, which defines the common interface and functionality for all detection models.

The `BaseDetector` class inherits from MMEngine's `BaseModel` and provides the following key methods:

```mermaid
flowchart TD
    subgraph "BaseDetector Main Methods"
        A["forward()"] --> B["loss()"]
        A --> C["predict()"]
        A --> D["_forward()"]
        E["extract_feat()"] --> D
    end
```

Key methods:
- `forward()`: Unified entry for both training and inference
- `loss()`: Calculate losses from inputs and data samples
- `predict()`: Predict results with post-processing
- `extract_feat()`: Extract features from images
- `_forward()`: Network forward process without post-processing

The `BaseDetector` class also includes convenience properties to check for the presence of various components:

```python
# Properties for checking components
with_neck: bool             # Whether detector has a neck
with_shared_head: bool      # Whether has shared head in ROI head
with_bbox: bool             # Whether has a bbox head
with_mask: bool             # Whether has a mask head
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()</a>

## Detector Types

### Single-Stage Detectors

Single-stage detectors directly predict object boxes and classes from feature maps without a separate region proposal step. Examples include RetinaNet, YOLO, and FCOS.

```mermaid
flowchart TD
    subgraph "SingleStageDetector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> Head["BBox Head"]
        Head --> Outputs["Detection Results\n(boxes, scores, labels)"]
    end
```

The `SingleStageDetector` class implements:
- `extract_feat`: Extracts features using backbone and neck
- `forward`: Passes inputs through the network
- `loss`: Computes loss using bbox_head
- `predict`: Generates predictions using bbox_head

Example models:
- RetinaNet
- YOLO
- FCOS
- GFL

Sources:
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/__init__.py:1-75]()</a>

### Two-Stage Detectors

Two-stage detectors first generate region proposals and then predict final boxes and classes from these proposals. Examples include Faster R-CNN, Mask R-CNN, and Cascade R-CNN.

```mermaid
flowchart TD
    subgraph "TwoStageDetector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> RPNHead["RPN Head"]
        RPNHead --> Proposals["Region Proposals"]
        Proposals --> ROIHead["ROI Head"]
        ROIHead --> BBoxBranch["BBox Branch"]
        ROIHead --> MaskBranch["Mask Branch (optional)"]
        BBoxBranch --> Boxes["Detection Boxes"]
        MaskBranch --> Masks["Instance Masks"]
    end
```

The `TwoStageDetector` class implements:
- `extract_feat`: Extracts features using backbone and neck
- `forward`: Processes features through RPN and ROI head
- `loss`: Computes both RPN and ROI head losses
- `predict`: Generates proposals through RPN and then final predictions through ROI head

Example models:
- Faster R-CNN
- Mask R-CNN
- Cascade R-CNN
- Grid R-CNN

Sources:
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/cascade_rcnn.py:7-29]()</a>
- [mmdet/models/detectors/fast_rcnn.py:7-29]()</a>
- [mmdet/models/detectors/htc.py:6-16]()</a>

### Transformer-Based Detectors

Transformer-based detectors leverage transformer architectures for object detection. Examples include DETR, Deformable DETR, and DINO.

```mermaid
flowchart TD
    subgraph "Transformer-Based Detector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> PosEmbed["Positional Encoding"]
        PosEmbed --> Encoder["Transformer Encoder"]
        Encoder --> Decoder["Transformer Decoder"]
        Queries["Object Queries"] --> Decoder
        Decoder --> Heads["Prediction Heads"]
        Heads --> Outputs["Detection Results\n(boxes, scores, labels)"]
    end
```

Transformer-based detectors typically include:
- Backbone and neck for feature extraction
- Transformer encoder to process image features
- Transformer decoder to process queries and generate predictions
- Object queries that learn to find objects
- Prediction heads for box coordinates and class labels

Example models:
- DETR
- Deformable DETR
- DINO
- ConditionalDETR

Sources:
- [mmdet/models/detectors/__init__.py:1-75]()</a>
- [mmdet/models/detectors/dino.py:16-287]()</a>
- [mmdet/models/layers/transformer/__init__.py:1-41]()</a>

## Model Components

MMDetection models are composed of several key components, each handling a specific part of the detection pipeline:

### 1. Backbone

The backbone is responsible for extracting features from the input image. Common backbones include:
- ResNet
- ResNeXt
- Swin Transformer
- CSPDarknet

### 2. Neck

The neck connects the backbone and heads, typically enhancing features. Common necks include:
- Feature Pyramid Network (FPN)
- Path Aggregation Network (PAN)
- BiFPN

### 3. Heads

Heads are responsible for predicting final outputs from features:

#### Dense Heads (for single-stage detectors)
- AnchorHead
- AnchorFreeHead
- YOLOHead
- RetinaHead

#### ROI Heads (for two-stage detectors)
- StandardRoIHead
- CascadeRoIHead
- MaskRCNNRoIHead

The following table shows common combinations of components:

| Detector Type | Backbones | Necks | Heads |
|---------------|-----------|-------|-------|
| Single-Stage | ResNet, ResNeXt, MobileNet | FPN, PAN | RetinaHead, YOLOHead, FCOSHead |
| Two-Stage | ResNet, ResNeXt, Swin | FPN | StandardRoIHead, CascadeRoIHead |
| Transformer | ResNet, Swin | FPN | DETRHead, DeformableDETRHead |

Sources:
- [mmdet/models/dense_heads/__init__.py:1-72]()</a>
- [mmdet/models/layers/__init__.py:1-65]()</a>

## Model Registration and Building

MMDetection uses a registry system to manage components. Models and components are registered using the `MODELS.register_module()` decorator:

```mermaid
flowchart LR
    subgraph "Model Registration and Building"
        def1["@MODELS.register_module()"] --> class1["class RetinaNet()"]
        def2["@MODELS.register_module()"] --> class2["class FasterRCNN()"]
        config["Model Config Dict"] --> build["MODELS.build(config)"]
        build --> instance["Model Instance"]
    end
```

This mechanism allows easy instantiation of models from configuration files:

1. Component classes are registered with `MODELS.register_module()`
2. Configuration dictionaries specify model type and parameters
3. Models are built with `MODELS.build(config)`

Example of model building in a detector's `__init__` method:

```python
# Building components in TwoStageDetector.__init__
self.backbone = MODELS.build(backbone)
if neck is not None:
    self.neck = MODELS.build(neck)
if rpn_head is not None:
    self.rpn_head = MODELS.build(rpn_head_)
if roi_head is not None:
    self.roi_head = MODELS.build(roi_head)
```

Sources:
- [mmdet/models/detectors/two_stage.py:23-61]()</a>
- [mmdet/models/detectors/single_stage.py:20-37]()</a>

## Detector Implementations

MMDetection includes implementations of numerous detection models. Here are some key implementations categorized by type:

### Single-Stage Detectors
- RetinaNet: One-stage detector with focal loss
- YOLO series: Fast one-stage detectors (v3, X)
- FCOS: Fully convolutional one-stage object detector
- GFL: Generalized focal loss detector

### Two-Stage Detectors
- Faster R-CNN: Classic two-stage detector
- Mask R-CNN: Adds instance segmentation to Faster R-CNN
- Cascade R-CNN: Multi-stage R-CNN with iterative refinement
- HTC (Hybrid Task Cascade): Enhanced cascade for instance segmentation

### Transformer-Based Detectors
- DETR: End-to-end detector with transformers
- Deformable DETR: DETR with deformable attention
- DINO: Enhanced DETR with denoising training
- GroundingDINO: Text-guided object detection

A complete list of implemented models can be found in `mmdet/models/detectors/__init__.py`.

Sources:
- [mmdet/models/detectors/__init__.py:1-75]()</a>
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/dino.py:16-287]()</a>
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py:1-16]()</a>

## Common Detector Behaviors

All detectors in MMDetection share a common workflow pattern despite their architectural differences:

```mermaid
flowchart TD
    Input["Input Images"] --> PreProc["Data Preprocessing"]
    PreProc --> FeatureExt["extract_feat()\nFeature Extraction"]
    
    subgraph "Training Mode"
        FeatureExt --> Loss["loss()\nCompute Losses"]
        Loss --> Backward["Backward Pass"]
    end
    
    subgraph "Inference Mode"
        FeatureExt --> Predict["predict()\nGenerate Predictions"]
        Predict --> PostProc["Post-processing\n(NMS, etc.)"]
    end
    
    PostProc --> Output["Detection Results"]
```

During the forward pass, each detector handles:
1. Feature extraction via backbone and neck
2. Detection head processing (single-stage) or region proposal + ROI processing (two-stage)
3. Loss computation (training) or prediction generation (inference)

Sources:
- [mmdet/models/detectors/base.py:57-97]()</a>
- [mmdet/models/utils/misc.py:130-156]()</a>

## Conclusion

MMDetection's model system provides a well-organized, modular architecture for implementing and using various object detection models. By understanding the class hierarchy and component organization, users can effectively customize existing models or develop new ones.

For implementation details of specific model components, please refer to:
- Base Components: [Base Detector](#4.1)
- Single-Stage Detectors: [Single-Stage Detectors](#4.2)
- Two-Stage Detectors: [Two-Stage Detectors](#4.3)
- Transformer-Based Detectors: [Transformer-Based Detectors](#4.4)
- Model Backbones: [Model Backbones](#4.5)
- Detection Heads: [Detection Heads](#4.6)

---

# Page: Base Detector

# Base Detector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/faster_rcnn.py](mmdet/models/detectors/faster_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_rcnn.py](mmdet/models/detectors/mask_rcnn.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)

</details>



## Introduction

The Base Detector is the foundation for all object detection models in MMDetection. It defines the common interface, core functionalities, and abstract methods that specialized detector implementations must provide. This page documents the `BaseDetector` class, its architecture, and how it serves as the blueprint for all detection models in the framework.

For information about specific detector implementations, see [Single-Stage Detectors](#4.2), [Two-Stage Detectors](#4.3), or [Transformer-Based Detectors](#4.4).

Sources: [mmdet/models/detectors/base.py:17-156]()

## Architecture

The `BaseDetector` class is an abstract base class that inherits from `BaseModel` (from MMEngine) and uses Python's `ABCMeta` metaclass. It establishes the contract that all detector implementations must follow, regardless of their specific architecture or detection approach.

```mermaid
classDiagram
    class BaseModel {
        <<mmengine>>
    }
    class BaseDetector {
        <<abstract>>
        +__init__(data_preprocessor, init_cfg)
        +with_neck: bool
        +with_shared_head: bool
        +with_bbox: bool
        +with_mask: bool
        +forward(inputs, data_samples, mode)
        +loss(batch_inputs, batch_data_samples)*
        +predict(batch_inputs, batch_data_samples)*
        +_forward(batch_inputs, batch_data_samples)*
        +extract_feat(batch_inputs)*
        +add_pred_to_datasample(data_samples, results_list)
    }
    class SingleStageDetector {
        +backbone
        +neck
        +bbox_head
        +extract_feat(batch_inputs)
        +forward(batch_inputs, batch_data_samples)
        +loss(batch_inputs, batch_data_samples)
        +predict(batch_inputs, batch_data_samples)
    }
    class TwoStageDetector {
        +backbone
        +neck
        +rpn_head
        +roi_head
        +with_rpn: bool
        +with_roi_head: bool
        +extract_feat(batch_inputs)
        +forward(batch_inputs, batch_data_samples)
        +loss(batch_inputs, batch_data_samples)
        +predict(batch_inputs, batch_data_samples)
    }
    
    BaseModel <|-- BaseDetector
    BaseDetector <|-- SingleStageDetector
    BaseDetector <|-- TwoStageDetector
    
    note for BaseDetector "Abstract methods are marked with *"
```

Sources: [mmdet/models/detectors/base.py:17-156](), [mmdet/models/detectors/single_stage.py:12-149](), [mmdet/models/detectors/two_stage.py:15-243]()

## Core Components and Properties

The `BaseDetector` provides several property methods to check for the presence of specific components in detector implementations. These properties enable generic code to handle different detector architectures uniformly.

```mermaid
graph LR
    BD["BaseDetector"]
    N["Neck"]
    SH["Shared Head"]
    BB["Bbox Head"]
    M["Mask Head"]
    RH["ROI Head"]
    BH["Bbox Head"]
    MH["Mask Head"]
    
    BD -->|"with_neck"| N
    BD -->|"with_shared_head"| SH
    BD -->|"with_bbox"| BB
    BD -->|"with_mask"| M
    BD -->|"hasattr('roi_head')"| RH
    RH -->|"with_bbox"| BH
    RH -->|"with_mask"| MH
```

Sources: [mmdet/models/detectors/base.py:34-56]()

### Key Properties

- **`with_neck`**: Checks if the detector has a neck component for feature refinement
- **`with_shared_head`**: Checks if the ROI head has a shared component across tasks
- **`with_bbox`**: Checks if the detector has a bounding box prediction component
- **`with_mask`**: Checks if the detector has a mask prediction component

Sources: [mmdet/models/detectors/base.py:34-56]()

## Forward Process Flow

The `forward` method provides a unified entry point for both training and inference. It supports three operational modes:

```mermaid
flowchart TD
    subgraph "BaseDetector.forward()"
        Input["Inputs + Data Samples"]
        Mode{"Mode?"}
        TensorMode["_forward()\nRaw tensor outputs\nNo post-processing"]
        LossMode["loss()\nCompute losses\nReturn loss dict"]
        PredictMode["predict()\nGenerate predictions\nReturn DetDataSample"]
        
        Input --> Mode
        Mode -->|"tensor"| TensorMode
        Mode -->|"loss"| LossMode
        Mode -->|"predict"| PredictMode
    end
```

Sources: [mmdet/models/detectors/base.py:58-99]()

### Mode Descriptions

- **tensor mode**: Returns raw tensor outputs without post-processing
- **loss mode**: Computes and returns losses for training
- **predict mode**: Generates predictions with post-processing for inference

## Abstract Methods

The `BaseDetector` defines several abstract methods that concrete implementations must provide:

| Method | Description | Input | Output |
|--------|-------------|-------|--------|
| `loss` | Calculate losses for training | Batch inputs and data samples | Dictionary of loss components |
| `predict` | Generate predictions with post-processing | Batch inputs and data samples | List of `DetDataSample` |
| `_forward` | Raw network forward pass | Batch inputs and data samples | Tensor outputs |
| `extract_feat` | Extract features from input images | Batch inputs | Feature tensors |

Sources: [mmdet/models/detectors/base.py:101-128]()

## Detector Inheritance Hierarchy

MMDetection implements a clear inheritance hierarchy for detectors. All specific detector implementations inherit from either `SingleStageDetector`, `TwoStageDetector`, or transformer-based detectors, which in turn inherit from `BaseDetector`.

```mermaid
graph TD
    Base["BaseDetector"]
    
    Single["SingleStageDetector"]
    Two["TwoStageDetector"]
    Transform["Transformer-Based Detectors"]
    
    YOLO["YOLO"]
    RetinaNet["RetinaNet"]
    RepPoints["RepPointsDetector"]
    RPN["RPN"]
    
    FasterRCNN["FasterRCNN"]
    MaskRCNN["MaskRCNN"]
    CascadeRCNN["CascadeRCNN"]
    FastRCNN["FastRCNN"]
    GridRCNN["GridRCNN"]
    HTC["HybridTaskCascade"]
    
    Base --> Single
    Base --> Two
    Base --> Transform
    
    Single --> YOLO
    Single --> RetinaNet
    Single --> RepPoints
    Single --> RPN
    
    Two --> FasterRCNN
    Two --> MaskRCNN
    Two --> CascadeRCNN
    Two --> FastRCNN
    Two --> GridRCNN
    
    CascadeRCNN --> HTC
```

Sources: [mmdet/models/detectors/single_stage.py:12-149](), [mmdet/models/detectors/two_stage.py:15-243](), [mmdet/models/detectors/reppoints_detector.py:8-30](), [mmdet/models/detectors/rpn.py:14-81](), [mmdet/models/detectors/faster_rcnn.py:8-29](), [mmdet/models/detectors/mask_rcnn.py:9-31](), [mmdet/models/detectors/cascade_rcnn.py:7-29](), [mmdet/models/detectors/fast_rcnn.py:8-26](), [mmdet/models/detectors/grid_rcnn.py:8-34](), [mmdet/models/detectors/htc.py:7-16]()

## Key Implementation Details

### Data Processing

The `add_pred_to_datasample` method is a utility function that converts model predictions to the standard `DetDataSample` format, which typically includes:

- Scores: Classification scores for each detected instance
- Labels: Class labels for each detected instance
- Bboxes: Bounding box coordinates (x1, y1, x2, y2)
- Masks: (Optional) Instance segmentation masks

This standardization ensures consistent output formatting across different detector implementations.

Sources: [mmdet/models/detectors/base.py:130-156]()

### SingleStageDetector vs TwoStageDetector

The two main detector categories in MMDetection have different architectures and implementation approaches:

| Characteristic | SingleStageDetector | TwoStageDetector |
|----------------|---------------------|------------------|
| Components | backbone, neck, bbox_head | backbone, neck, rpn_head, roi_head |
| Prediction approach | Directly predicts bounding boxes | First generates region proposals, then refines them |
| Example models | RetinaNet, YOLO | Faster R-CNN, Mask R-CNN |
| Implementation in | [mmdet/models/detectors/single_stage.py]() | [mmdet/models/detectors/two_stage.py]() |

Sources: [mmdet/models/detectors/single_stage.py:12-149](), [mmdet/models/detectors/two_stage.py:15-243]()

## Usage Example

All detector models in MMDetection follow the same usage pattern, defined by the `BaseDetector` interface:

```python
# For training (loss mode)
losses = model(images, data_samples, mode='loss')

# For inference (predict mode)
predictions = model(images, data_samples, mode='predict')

# For feature extraction (tensor mode)
features = model(images, data_samples, mode='tensor')
```

Note that users typically don't need to call these methods directly, as MMDetection's training and testing scripts handle this interaction.

Sources: [mmdet/models/detectors/base.py:58-99]()

## Customization

When creating a custom detector, you must inherit from `BaseDetector` (or one of its subclasses) and implement at least the following abstract methods:

- `extract_feat`: Define how features are extracted from input images
- `_forward`: Define the raw forward pass of the model
- `loss`: Define how losses are calculated during training
- `predict`: Define how predictions are generated and post-processed during inference

Sources: [mmdet/models/detectors/base.py:101-128]()

---

# Page: Single-Stage Detectors

# Single-Stage Detectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This document describes single-stage object detectors in the MMDetection framework, focusing on their architecture, implementation, and provided models. Single-stage detectors predict object bounding boxes directly from feature maps in a single forward pass, without a separate region proposal generation step as used in [Two-Stage Detectors](#4.3).

## Overview

Single-stage detectors generate dense predictions across the entire image in a single network forward pass. They apply classification and bounding box regression directly on features extracted by the backbone network (and potentially enhanced by a neck component). These detectors prioritize inference speed, making them popular choices for real-time applications.

```mermaid
flowchart TD
    subgraph "SingleStageDetector Architecture"
        direction TB
        Input["Input Image"] --> Backbone["Backbone Network"]
        Backbone --> |"Feature Maps"| Neck["Neck (optional)"]
        Neck --> |"Enhanced Features"| Head["Detection Head"]
        Head --> |"Dense Predictions"| Output["Detection Results"]
    end
```

Sources: [mmdet/models/detectors/single_stage.py:13-22](mmdet/models/detectors/single_stage.py:13-22)

## Class Hierarchy

The `SingleStageDetector` serves as a base class for all single-stage detectors in MMDetection, implementing the common architecture and behavior while allowing specific implementations to vary.

```mermaid
classDiagram
    BaseDetector <|-- SingleStageDetector
    SingleStageDetector <|-- RetinaNet
    SingleStageDetector <|-- FCOS
    SingleStageDetector <|-- YOLOV3
    SingleStageDetector <|-- SSD
    SingleStageDetector <|-- ATSS
    SingleStageDetector <|-- GFL
    SingleStageDetector <|-- VFNet
    SingleStageDetector <|-- TOOD
    SingleStageDetector <|-- RPN
    SingleStageDetector <|-- RepPointsDetector
    
    class BaseDetector {
        <<abstract>>
        +with_neck: bool
        +with_bbox: bool
        +with_mask: bool
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    
    class SingleStageDetector {
        +backbone
        +neck
        +bbox_head
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    
    class RetinaNet {
    }
    
    class FCOS {
    }
    
    class YOLOV3 {
    }
```

Sources: [mmdet/models/detectors/__init__.py:48-63](mmdet/models/detectors/__init__.py:48-63), [mmdet/models/detectors/single_stage.py:11-13](mmdet/models/detectors/single_stage.py:11-13)

## Architecture Components

The single-stage detector architecture consists of three main components:

1. **Backbone**: Extracts features from the input image
2. **Neck (optional)**: Processes and enhances features from the backbone
3. **Detection Head**: Performs classification and bounding box regression

```mermaid
flowchart LR
    subgraph "SingleStageDetector Implementation"
        direction TB
        BatchInputs["batch_inputs\n(N, C, H, W)"] --> |"extract_feat()"| ExtractFeatures["Feature Maps"]
        ExtractFeatures --> |"bbox_head.loss()"| Loss["Loss Dict"]
        ExtractFeatures --> |"bbox_head.predict()"| Predictions["Detection Results"]
    end
```

Sources: [mmdet/models/detectors/single_stage.py:63-79](mmdet/models/detectors/single_stage.py:63-79), [mmdet/models/detectors/single_stage.py:81-114](mmdet/models/detectors/single_stage.py:81-114)

### Initialization

The `SingleStageDetector` initializes by building its components from configurations:

```python
def __init__(self,
             backbone: ConfigType,
             neck: OptConfigType = None,
             bbox_head: OptConfigType = None,
             train_cfg: OptConfigType = None,
             test_cfg: OptConfigType = None,
             data_preprocessor: OptConfigType = None,
             init_cfg: OptMultiConfig = None) -> None:
    super().__init__(
        data_preprocessor=data_preprocessor, init_cfg=init_cfg)
    self.backbone = MODELS.build(backbone)
    if neck is not None:
        self.neck = MODELS.build(neck)
    bbox_head.update(train_cfg=train_cfg)
    bbox_head.update(test_cfg=test_cfg)
    self.bbox_head = MODELS.build(bbox_head)
    self.train_cfg = train_cfg
    self.test_cfg = test_cfg
```

Sources: [mmdet/models/detectors/single_stage.py:20-37](mmdet/models/detectors/single_stage.py:20-37)

### Feature Extraction

Feature extraction is implemented in the `extract_feat` method:

```python
def extract_feat(self, batch_inputs: Tensor) -> Tuple[Tensor]:
    """Extract features.

    Args:
        batch_inputs (Tensor): Image tensor with shape (N, C, H ,W).

    Returns:
        tuple[Tensor]: Multi-level features that may have
        different resolutions.
    """
    x = self.backbone(batch_inputs)
    if self.with_neck:
        x = self.neck(x)
    return x
```

Sources: [mmdet/models/detectors/single_stage.py:136-149](mmdet/models/detectors/single_stage.py:136-149)

### Forward Process

The forward processing pipeline differs for training and inference:

```mermaid
flowchart TD
    subgraph "Single-Stage Detector Pipeline"
        direction TB
        Input["Input Images"] --> Extract["extract_feat()"]
        Extract --> |"Training Mode"| Loss["bbox_head.loss()"]
        Extract --> |"Inference Mode"| Predict["bbox_head.predict()"]
        Loss --> LossOutput["Loss Dictionary"]
        Predict --> PredOutput["Detection Results"]
    end
```

Sources: [mmdet/models/detectors/single_stage.py:58-134](mmdet/models/detectors/single_stage.py:58-134)

## Popular Single-Stage Detectors

MMDetection includes implementations of numerous single-stage detectors, each with unique characteristics:

| Detector | Key Features | Use Cases |
|----------|--------------|-----------|
| RetinaNet | Focal Loss to address class imbalance | General object detection with balanced accuracy |
| YOLO | Extremely fast inference | Real-time applications |
| FCOS | Anchor-free design | Objects with irregular shapes |
| SSD | Multi-scale feature maps | Fast detection with reasonable accuracy |
| ATSS | Adaptive Training Sample Selection | Improved training sample quality |
| GFL | Quality Focal Loss, Distribution-guided bbox regression | Higher quality bounding boxes |
| VFNet | Varifocal Loss, IoU-aware classification | Improved classification-localization joint optimization |
| TOOD | Task-aligned One-stage Object Detection | Better aligned classification and regression tasks |

Sources: [mmdet/models/detectors/__init__.py:2-60](mmdet/models/detectors/__init__.py:2-60)

### Detection Head Types

Single-stage detectors can be categorized based on their detection head design:

```mermaid
flowchart TD
    subgraph "Detection Head Types"
        direction TB
        AnchorBased["Anchor-based Heads"]
        AnchorFree["Anchor-free Heads"]
        
        AnchorBased --> RetinaHead["RetinaHead"]
        AnchorBased --> SSDHead["SSDHead"]
        AnchorBased --> YOLOHead["YOLOV3Head"]
        AnchorBased --> GFLHead["GFLHead"]
        
        AnchorFree --> FCOSHead["FCOSHead"]
        AnchorFree --> RepPointsHead["RepPointsHead"]
        AnchorFree --> CenterNetHead["CenterNetHead"]
    end
```

Sources: [mmdet/models/dense_heads/__init__.py:1-72](mmdet/models/dense_heads/__init__.py:1-72)

## Loss Calculation

Single-stage detectors calculate loss in a straightforward manner by passing features to the detection head:

```python
def loss(self, batch_inputs: Tensor,
         batch_data_samples: SampleList) -> Union[dict, list]:
    """Calculate losses from a batch of inputs and data samples.

    Args:
        batch_inputs (Tensor): Input images of shape (N, C, H, W).
            These should usually be mean centered and std scaled.
        batch_data_samples (list[:obj:`DetDataSample`]): The batch
            data samples. It usually includes information such
            as `gt_instance` or `gt_panoptic_seg` or `gt_sem_seg`.

    Returns:
        dict: A dictionary of loss components.
    """
    x = self.extract_feat(batch_inputs)
    losses = self.bbox_head.loss(x, batch_data_samples)
    return losses
```

Sources: [mmdet/models/detectors/single_stage.py:63-79](mmdet/models/detectors/single_stage.py:63-79)

## Inference Process

During inference, the detector extracts features and passes them to the detection head for prediction:

```python
def predict(self,
            batch_inputs: Tensor,
            batch_data_samples: SampleList,
            rescale: bool = True) -> SampleList:
    """Predict results from a batch of inputs and data samples with post-
    processing.

    Args:
        batch_inputs (Tensor): Inputs with shape (N, C, H, W).
        batch_data_samples (List[:obj:`DetDataSample`]): The Data
            Samples. It usually includes information such as
            `gt_instance`, `gt_panoptic_seg` and `gt_sem_seg`.
        rescale (bool): Whether to rescale the results.
            Defaults to True.

    Returns:
        list[:obj:`DetDataSample`]: Detection results of the
        input images.
    """
    x = self.extract_feat(batch_inputs)
    results_list = self.bbox_head.predict(
        x, batch_data_samples, rescale=rescale)
    batch_data_samples = self.add_pred_to_datasample(
        batch_data_samples, results_list)
    return batch_data_samples
```

Sources: [mmdet/models/detectors/single_stage.py:81-114](mmdet/models/detectors/single_stage.py:81-114)

## Example Model: Region Proposal Network (RPN)

The `RPN` class is a simple example of a single-stage detector, specialized for generating region proposals:

```python
class RPN(SingleStageDetector):
    """Implementation of Region Proposal Network."""

    def __init__(self,
                 backbone: ConfigType,
                 neck: ConfigType,
                 rpn_head: ConfigType,
                 train_cfg: ConfigType,
                 test_cfg: ConfigType,
                 data_preprocessor: OptConfigType = None,
                 init_cfg: OptMultiConfig = None,
                 **kwargs) -> None:
        super(SingleStageDetector, self).__init__(
            data_preprocessor=data_preprocessor, init_cfg=init_cfg)
        self.backbone = MODELS.build(backbone)
        self.neck = MODELS.build(neck) if neck is not None else None
        rpn_train_cfg = train_cfg['rpn'] if train_cfg is not None else None
        rpn_head_num_classes = rpn_head.get('num_classes', 1)
        if rpn_head_num_classes != 1:
            warnings.warn('The `num_classes` should be 1 in RPN, but get '
                          f'{rpn_head_num_classes}, please set '
                          'rpn_head.num_classes = 1 in your config file.')
            rpn_head.update(num_classes=1)
        rpn_head.update(train_cfg=rpn_train_cfg)
        rpn_head.update(test_cfg=test_cfg['rpn'])
        self.bbox_head = MODELS.build(rpn_head)
        self.train_cfg = train_cfg
        self.test_cfg = test_cfg
```

Sources: [mmdet/models/detectors/rpn.py:14-56](mmdet/models/detectors/rpn.py:14-56)

## Integration with Model Registry

All detector models are registered in the `MODELS` registry using the `@MODELS.register_module()` decorator, allowing them to be built dynamically from configuration files:

```python
@MODELS.register_module()
class SingleStageDetector(BaseDetector):
    # Implementation...
```

```python
@MODELS.register_module()
class RPN(SingleStageDetector):
    # Implementation...
```

```python
@MODELS.register_module()
class RepPointsDetector(SingleStageDetector):
    # Implementation...
```

Sources: [mmdet/models/detectors/single_stage.py:12-13](mmdet/models/detectors/single_stage.py:12-13), [mmdet/models/detectors/rpn.py:14-15](mmdet/models/detectors/rpn.py:14-15), [mmdet/models/detectors/reppoints_detector.py:7-8](mmdet/models/detectors/reppoints_detector.py:7-8)

## Comparison with Two-Stage Detectors

Single-stage detectors differ fundamentally from two-stage detectors in their architecture and prediction approach:

```mermaid
flowchart TD
    subgraph "Detector Types Comparison"
        direction TB
        subgraph "Single-Stage Detector"
            SS_Input["Input"] --> SS_Backbone["Backbone"]
            SS_Backbone --> SS_Neck["Neck"]
            SS_Neck --> SS_Head["Detection Head"]
            SS_Head --> SS_Output["Detection Results"]
        end
        
        subgraph "Two-Stage Detector"
            TS_Input["Input"] --> TS_Backbone["Backbone"]
            TS_Backbone --> TS_Neck["Neck"]
            TS_Neck --> TS_RPN["Region Proposal Network"]
            TS_RPN --> TS_RoI["RoI Extractor"]
            TS_RoI --> TS_RoIHead["RoI Head"]
            TS_RoIHead --> TS_Output["Detection Results"]
        end
    end
```

**Key differences:**

| Feature | Single-Stage Detectors | Two-Stage Detectors |
|---------|------------------------|---------------------|
| Architecture | Directly predict from feature maps | Generate proposals then refine |
| Speed | Generally faster | Generally slower but more accurate |
| Component Structure | Backbone → Neck → Detection Head | Backbone → Neck → RPN → RoI Extractor → RoI Head |
| Prediction Type | Dense predictions across the entire image | Sparse predictions on region proposals |
| Main Advantage | Inference speed | Detection accuracy |
| Representative Models | RetinaNet, YOLO, FCOS, SSD | Faster R-CNN, Mask R-CNN, Cascade R-CNN |

Sources: [mmdet/models/detectors/single_stage.py:13-22](mmdet/models/detectors/single_stage.py:13-22), [mmdet/models/detectors/two_stage.py:15-21](mmdet/models/detectors/two_stage.py:15-21)

## Conclusion

Single-stage detectors in MMDetection offer a range of models balancing speed and accuracy for object detection tasks. The modular design of the framework makes it easy to implement, experiment with, and deploy various single-stage detectors for different applications. The `SingleStageDetector` base class provides a common structure and interface, while specific implementations add unique features to optimize for particular use cases.

---

# Page: Two-Stage Detectors

# Two-Stage Detectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/faster_rcnn.py](mmdet/models/detectors/faster_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_rcnn.py](mmdet/models/detectors/mask_rcnn.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py](mmdet/models/roi_heads/bbox_heads/bbox_head.py)
- [mmdet/models/roi_heads/cascade_roi_head.py](mmdet/models/roi_heads/cascade_roi_head.py)
- [mmdet/models/roi_heads/grid_roi_head.py](mmdet/models/roi_heads/grid_roi_head.py)
- [mmdet/models/roi_heads/htc_roi_head.py](mmdet/models/roi_heads/htc_roi_head.py)
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py](mmdet/models/roi_heads/mask_scoring_roi_head.py)
- [mmdet/models/roi_heads/scnet_roi_head.py](mmdet/models/roi_heads/scnet_roi_head.py)
- [mmdet/models/roi_heads/standard_roi_head.py](mmdet/models/roi_heads/standard_roi_head.py)
- [mmdet/models/roi_heads/test_mixins.py](mmdet/models/roi_heads/test_mixins.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



Two-stage detectors are a significant family of object detection algorithms that follow a region-based approach to detect objects in images. Unlike single-stage detectors (covered in [Single-Stage Detectors](#4.2)), which directly predict object locations and classifications in a single step, two-stage detectors separate the detection process into two distinct stages: region proposal generation followed by proposal classification and refinement.

## Architecture Overview

Two-stage detectors in MMDetection follow a common architectural pattern that consists of several key components:

```mermaid
flowchart TD
    subgraph "Two-Stage Detector Architecture"
        Input["Input Image"] --> Backbone["Backbone Network\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> RPN["Region Proposal Network\n(RPN Head)"]
        Neck --> ROIExtractor["ROI Feature Extractor"]
        RPN --> |"Region Proposals"| ROIExtractor
        ROIExtractor --> ROIHead["ROI Head"]
        ROIHead --> |"Stage 1: Classification"| BBoxHead["Bbox Head"]
        ROIHead --> |"Stage 2: Classification & Regression"| MaskHead["Mask Head (Optional)"]
        BBoxHead --> Output["Detection Results"]
        MaskHead --> |"Instance Masks"| Output
    end
```

Sources:
- [mmdet/models/detectors/two_stage.py:15-244]()
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/roi_heads/standard_roi_head.py:16-419]()

## Core Components

### Base Class Hierarchy

```mermaid
classDiagram
    BaseModel <|-- BaseDetector
    BaseDetector <|-- TwoStageDetector
    TwoStageDetector <|-- FasterRCNN
    TwoStageDetector <|-- MaskRCNN
    TwoStageDetector <|-- CascadeRCNN
    TwoStageDetector <|-- GridRCNN
    TwoStageDetector <|-- HybridTaskCascade
    
    class BaseDetector {
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    class TwoStageDetector {
        +backbone
        +neck
        +rpn_head
        +roi_head
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    class FasterRCNN {
        "Faster R-CNN Implementation"
    }
    class MaskRCNN {
        "Mask R-CNN Implementation"
    }
    class CascadeRCNN {
        "Cascade R-CNN Implementation"
    }
```

Sources:
- [mmdet/models/detectors/two_stage.py:15-244]()
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/__init__.py:1-75]()
- [mmdet/models/detectors/faster_rcnn.py:1-29]()
- [mmdet/models/detectors/mask_rcnn.py:1-31]()
- [mmdet/models/detectors/cascade_rcnn.py:1-30]()

### TwoStageDetector Class

The `TwoStageDetector` class is the foundational class for all two-stage detector implementations in MMDetection. It inherits from `BaseDetector` and implements the core functionality for two-stage detection.

```mermaid
classDiagram
    class TwoStageDetector {
        +backbone: ConfigType
        +neck: OptConfigType
        +rpn_head: OptConfigType
        +roi_head: OptConfigType
        +train_cfg: OptConfigType
        +test_cfg: OptConfigType
        +with_rpn: bool
        +with_roi_head: bool
        +extract_feat(batch_inputs): Tuple[Tensor]
        +_forward(batch_inputs, batch_data_samples): tuple
        +loss(batch_inputs, batch_data_samples): dict
        +predict(batch_inputs, batch_data_samples, rescale): SampleList
    }
```

Sources:
- [mmdet/models/detectors/two_stage.py:15-244]()

## Two-Stage Detection Process

### Stage 1: Region Proposal

The first stage uses a Region Proposal Network (RPN) to generate potential object locations called "proposals" or "regions of interest" (RoIs).

1. Extract features from the input image using the backbone and neck
2. Feed these features to the RPN
3. Generate region proposals with objectness scores
4. Filter and select top proposals

```mermaid
flowchart LR
    subgraph "Stage 1: Region Proposal"
        direction LR
        Input[/"Input Image"/] --> Backbone["extract_feat()"]
        Backbone --> |"Feature Maps"| RPN["rpn_head"]
        RPN --> |"Raw Proposals"| Filtering["NMS & Filtering"]
        Filtering --> |"Filtered Proposals"| Proposals[/"Region Proposals"/]
    end
```

Sources:
- [mmdet/models/detectors/two_stage.py:100-114]()
- [mmdet/models/detectors/rpn.py:1-82]()

### Stage 2: ROI Processing

The second stage refines the proposals and classifies them:

1. Extract ROI features for each proposal using an ROI extractor
2. Process these features through the ROI head
3. Perform classification and bounding box regression
4. (Optional) Generate instance masks for instance segmentation

```mermaid
flowchart LR
    subgraph "Stage 2: ROI Processing"
        direction LR
        Props[/"Region Proposals"/] --> ROIExtract["bbox_roi_extractor"]
        FeatureMaps[/"Feature Maps"/] --> ROIExtract
        ROIExtract --> |"ROI Features"| BBoxHead["bbox_head"]
        BBoxHead --> |"Classification"| ClsScore["cls_score"]
        BBoxHead --> |"Box Refinement"| BBoxPred["bbox_pred"]
        ClsScore --> PostProcess["Post-processing\n(NMS)"]
        BBoxPred --> PostProcess
        PostProcess --> Results[/"Detection Results"/]
    end
```

Sources:
- [mmdet/models/roi_heads/standard_roi_head.py:16-419]()
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py:22-571]()

## Forward, Loss, and Prediction

The `TwoStageDetector` implements three key methods that handle different phases of the detection process:

### Forward Process

The `_forward` method implements the forward pass of the network without post-processing:

```mermaid
flowchart TD
    subgraph "_forward method"
        direction TB
        Input["Input Images"] --> ExtractFeat["extract_feat()"]
        ExtractFeat --> |"Multi-level Features"| RPNForward["rpn_head.predict()"]
        RPNForward --> |"RPN Results"| ROIForward["roi_head.forward()"]
        ROIForward --> Results["Detection Results\n(before post-processing)"]
    end
```

Sources:
- [mmdet/models/detectors/two_stage.py:115-144]()

### Loss Calculation

The `loss` method calculates losses for training:

```mermaid
flowchart TD
    subgraph "loss method"
        direction TB
        Input["Input Images & GT Data"] --> ExtractFeat["extract_feat()"]
        ExtractFeat --> |"Multi-level Features"| RPNLoss["RPN Loss Calculation"]
        ExtractFeat --> |"Multi-level Features"| ROILoss["ROI Head Loss Calculation"]
        RPNLoss --> |"RPN Losses"| AggregateLoss["Aggregate Losses"]
        ROILoss --> |"ROI Losses"| AggregateLoss
        AggregateLoss --> TotalLoss["Total Loss"]
    end
```

Sources:
- [mmdet/models/detectors/two_stage.py:146-194]()

### Prediction Process

The `predict` method performs inference with post-processing:

```mermaid
flowchart TD
    subgraph "predict method"
        direction TB
        Input["Input Images"] --> ExtractFeat["extract_feat()"]
        ExtractFeat --> |"Multi-level Features"| RPNPredict["rpn_head.predict()"]
        RPNPredict --> |"RPN Results"| ROIPredict["roi_head.predict()"]
        ROIPredict --> |"Raw Predictions"| PostProcess["Post-processing"]
        PostProcess --> DetResults["Detection Results"]
    end
```

Sources:
- [mmdet/models/detectors/two_stage.py:196-243]()

## Implementation Details

### Key Properties

The `TwoStageDetector` class provides several properties to check for the presence of different components:

- `with_rpn`: Whether the detector has a Region Proposal Network
- `with_roi_head`: Whether the detector has a RoI head
- `with_bbox`: Whether the detector has a bbox head
- `with_mask`: Whether the detector has a mask head
- `with_shared_head`: Whether the detector has a shared head in the RoI head

Sources:
- [mmdet/models/detectors/two_stage.py:90-98]()
- [mmdet/models/detectors/base.py:34-56]()

### Region Proposal Network

The Region Proposal Network (RPN) is a critical component that generates region proposals. In the `TwoStageDetector`, the RPN is implemented through the `rpn_head` attribute.

```python
# During loss calculation:
# Set cat_id of gt_labels to 0 in RPN (binary classification)
for data_sample in rpn_data_samples:
    data_sample.gt_instances.labels = torch.zeros_like(data_sample.gt_instances.labels)

rpn_losses, rpn_results_list = self.rpn_head.loss_and_predict(
    x, rpn_data_samples, proposal_cfg=proposal_cfg)
```

Sources:
- [mmdet/models/detectors/two_stage.py:165-181]()
- [mmdet/models/detectors/rpn.py:1-82]()

### ROI Head

The ROI head processes the region proposals to perform classification and bounding box regression. In MMDetection, there are several ROI head implementations, with the `StandardRoIHead` being the most basic one.

```python
# During prediction:
roi_losses = self.roi_head.loss(x, rpn_results_list, batch_data_samples)
```

Sources:
- [mmdet/models/detectors/two_stage.py:190-192]()
- [mmdet/models/roi_heads/standard_roi_head.py:16-419]()

## Common Two-Stage Detectors

MMDetection implements several classic two-stage detectors that inherit from `TwoStageDetector`:

### Faster R-CNN

Faster R-CNN is the pioneering two-stage detector that introduced the Region Proposal Network.

Sources:
- [mmdet/models/detectors/faster_rcnn.py:1-29]()

### Mask R-CNN

Mask R-CNN extends Faster R-CNN by adding a branch for predicting instance segmentation masks.

Sources:
- [mmdet/models/detectors/mask_rcnn.py:1-31]()

### Cascade R-CNN

Cascade R-CNN uses a sequence of detectors with increasing IoU thresholds to progressively refine the detections.

```mermaid
flowchart LR
    subgraph "Cascade R-CNN Architecture"
        direction LR
        Proposals[/"Region Proposals"/] --> ROIExtract1["ROI Extract\n(Stage 1)"]
        ROIExtract1 --> BBoxHead1["BBox Head\n(Stage 1)"]
        BBoxHead1 --> |"Refined Boxes"| ROIExtract2["ROI Extract\n(Stage 2)"]
        ROIExtract2 --> BBoxHead2["BBox Head\n(Stage 2)"]
        BBoxHead2 --> |"Refined Boxes"| ROIExtract3["ROI Extract\n(Stage 3)"]
        ROIExtract3 --> BBoxHead3["BBox Head\n(Stage 3)"]
        BBoxHead3 --> Results[/"Final Results"/]
    end
```

Sources:
- [mmdet/models/detectors/cascade_rcnn.py:1-30]()
- [mmdet/models/roi_heads/cascade_roi_head.py:20-568]()

### Hybrid Task Cascade (HTC)

HTC improves Cascade R-CNN by incorporating semantic segmentation features and adding a mask refinement process.

Sources:
- [mmdet/models/detectors/htc.py:1-17]()
- [mmdet/models/roi_heads/htc_roi_head.py:18-651]()

## Performance Considerations

Two-stage detectors generally achieve higher detection accuracy compared to single-stage detectors, particularly for small objects. However, they tend to be slower due to the sequential two-stage process. The computational cost is primarily driven by:

1. The complexity of the backbone network
2. The number of region proposals processed
3. The complexity of the ROI head

Most modern two-stage detectors allow for configuration trade-offs between speed and accuracy through parameters such as:
- Number of proposals
- Score thresholds
- NMS thresholds
- ROI pooling resolution

Sources:
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py:425-571]()
- [mmdet/models/layers/bbox_nms.py:1-20]()

## Conclusion

Two-stage detectors in MMDetection provide a powerful framework for high-accuracy object detection. The modular design allows for easy customization and extension of each component, enabling the implementation of various detector variants. While they are generally slower than single-stage detectors, they often achieve higher detection accuracy, especially for complex scenes and small objects.

For faster detection with potentially lower accuracy, see [Single-Stage Detectors](#4.2). For advanced transformer-based approaches, see [Transformer-Based Detectors](#4.4).

---

# Page: Transformer-Based Detectors

# Transformer-Based Detectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/README.md](configs/glip/README.md)
- [configs/grounding_dino/README.md](configs/grounding_dino/README.md)
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)
- [configs/grounding_dino/metafile.yml](configs/grounding_dino/metafile.yml)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)
- [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)
- [mmdet/models/layers/transformer/grounding_dino_layers.py](mmdet/models/layers/transformer/grounding_dino_layers.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [requirements/multimodal.txt](requirements/multimodal.txt)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/runtime.txt](requirements/runtime.txt)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This document provides a technical overview of transformer-based object detection architectures implemented in MMDetection. Unlike traditional object detectors that use convolution networks with predefined anchors (such as single-stage detectors like RetinaNet, covered in [Single-Stage Detectors](#4.2)) or region proposal networks (like two-stage detectors such as Faster R-CNN, covered in [Two-Stage Detectors](#4.3)), transformer-based detectors leverage attention mechanisms to model global dependencies and object relationships directly.

## Architecture Overview

Transformer-based detectors in MMDetection follow a common pattern that differs significantly from CNN-based approaches. They typically use a CNN backbone for feature extraction, followed by a transformer encoder-decoder architecture that processes features and produces detection outputs directly, without using traditional components like anchor generation or non-maximum suppression.

```mermaid
graph TD
    subgraph "Transformer-Based Detector Architecture"
        InputImage["Input Image"] --> Backbone["Backbone\n(ResNet, Swin, etc.)"]
        Backbone --> Neck["Neck\n(FPN, etc.)"]
        
        Neck --> TransformerEncoder["Transformer Encoder"]
        
        Query["Query Embeddings"] --> TransformerDecoder["Transformer Decoder"]
        TransformerEncoder --> TransformerDecoder
        PositionalEncoding["Positional Encoding"] --> TransformerDecoder
        
        TransformerDecoder --> DetectionHead["Detection Head"]
        DetectionHead --> BBoxes["Bounding Boxes"]
        DetectionHead --> Classes["Class Predictions"]
    end
```

Sources: [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py), [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)

## Inheritance Hierarchy

Transformer-based detectors in MMDetection follow a class hierarchy that builds upon the `BaseDetector` class. Unlike single-stage and two-stage detectors, they often have different inheritance patterns to accommodate their unique transformer architecture.

```mermaid
graph TD
    BaseDetector["BaseDetector"] --> DetectionTransformer["DetectionTransformer"]
    BaseDetector --> SingleStageDetector["SingleStageDetector"]
    BaseDetector --> TwoStageDetector["TwoStageDetector"]
    
    DetectionTransformer --> DETR["DETR"]
    DetectionTransformer --> DeformableDETR["DeformableDETR"]
    DetectionTransformer --> ConditionalDETR["ConditionalDETR"]
    DetectionTransformer --> DABDETR["DAB-DETR"]
    DetectionTransformer --> DDQDETR["DDQ-DETR"]
    
    DeformableDETR --> DINO["DINO"]
    DINO --> GroundingDINO["GroundingDINO"]
    
    SingleStageDetector --> GLIP["GLIP"]
```

Sources: [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py), [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)

## Key Transformer Detector Types

### 1. DETR (DEtection TRansformer)

DETR is the original transformer-based detector that uses a set-based global loss and directly outputs the detection predictions without requiring post-processing like NMS. It employs:

- A CNN backbone for feature extraction
- A transformer encoder-decoder architecture
- Bipartite matching loss to assign predictions to ground truth
- Fixed number of learnable object queries

### 2. Deformable DETR

An improved version of DETR that addresses convergence speed and performance issues by:

- Introducing deformable attention mechanism that only attends to a small set of key sampling points
- Multi-scale feature processing
- Iterative bounding box refinement

### 3. DINO (DETR with Improved deNoising anchor boxes)

DINO builds upon Deformable DETR with:

- Contrastive denoising training
- Mixed query selection
- Look forward twice training scheme

```python
@MODELS.register_module()
class DINO(DeformableDETR):
    r"""Implementation of `DINO: DETR with Improved DeNoising Anchor Boxes
    for End-to-End Object Detection <https://arxiv.org/abs/2203.03605>`_
    """
```

Sources: [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)

### 4. Vision-Language Transformer Detectors

MMDetection includes transformer-based detectors that combine vision and language modalities:

#### 4.1 GLIP (Grounded Language-Image Pre-training)

GLIP unifies object detection and phrase grounding by treating detection as a phrase grounding task. It uses:

- A vision backbone
- A language model (BERT)
- A cross-modal fusion module
- Phrase grounding objective

```python
@MODELS.register_module()
class GLIP(SingleStageDetector):
    """Implementation of `GLIP <https://arxiv.org/abs/2112.03857>`_"""
```

Sources: [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)

#### 4.2 Grounding DINO

Grounding DINO combines DINO with grounded pre-training for open-set object detection. It:

- Extends DINO architecture
- Adds language processing capabilities
- Performs open-vocabulary detection

```python
@MODELS.register_module()
class GroundingDINO(DINO):
    """Implementation of `Grounding DINO: Marrying DINO with Grounded Pre-
    Training for Open-Set Object Detection.
    <https://arxiv.org/abs/2303.05499>`_
    """
```

Sources: [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)

## Architecture Components

### 1. Transformer Encoder

The transformer encoder processes feature maps from the backbone network:

```mermaid
graph TD
    subgraph "Transformer Encoder Architecture"
        FeatureMaps["Feature Maps"] --> SelfAttention["Self-Attention"]
        SelfAttention --> Norm1["Layer Normalization"]
        Norm1 --> FFN["Feed-Forward Network"]
        FFN --> Norm2["Layer Normalization"]
        Norm2 --> EncoderOutput["Encoder Output"]
    end
```

The encoder implementations vary across detector types:
- `DetrTransformerEncoder`: Standard encoder used in DETR
- `DeformableDetrTransformerEncoder`: Uses deformable attention for efficient processing
- `GroundingDinoTransformerEncoder`: Integrates language features

Sources: [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py), [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)

### 2. Transformer Decoder

The decoder takes learned object queries and processes them with the encoder output:

```mermaid
graph TD
    subgraph "Transformer Decoder Architecture"
        Queries["Object Queries"] --> SelfAttention["Self-Attention"]
        SelfAttention --> Norm1["Layer Normalization"]
        
        Norm1 --> CrossAttention["Cross-Attention"]
        EncoderOutput["Encoder Output"] --> CrossAttention
        
        CrossAttention --> Norm2["Layer Normalization"]
        Norm2 --> FFN["Feed-Forward Network"]
        FFN --> Norm3["Layer Normalization"]
        Norm3 --> DecoderOutput["Decoder Output"]
    end
```

Different decoder implementations include:
- `DetrTransformerDecoder`: Used in DETR
- `DeformableDetrTransformerDecoder`: Uses deformable attention
- `DinoTransformerDecoder`: Implements DINO-specific features
- `GroundingDinoTransformerDecoder`: Adds language-guided decoding

Sources: [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py), [mmdet/models/layers/transformer/dino_layers.py](mmdet/models/layers/transformer/dino_layers.py)

### 3. Query Generation

Object queries are a key component of transformer-based detectors:

- In DETR: Fixed number of learnable embeddings
- In DAB-DETR: Dynamic anchor boxes as queries
- In DINO: Contrastive denoising query generation via `CdnQueryGenerator`

```python
class CdnQueryGenerator(BaseModule):
    """A query generator for DINO."""
```

Sources: [mmdet/models/layers/transformer/dino_layers.py](mmdet/models/layers/transformer/dino_layers.py)

### 4. Positional Encoding

Positional encoding is crucial for transformer models to understand spatial relationships:

```python
class SinePositionalEncoding(BaseModule):
    """Position encoding with sine and cosine functions."""
```

Sources: [mmdet/models/layers/positional_encoding.py](mmdet/models/layers/positional_encoding.py)

## Vision-Language Integration

For detectors like GLIP and Grounding DINO, the integration of vision and language features is a key component:

```mermaid
graph TD
    subgraph "Vision-Language Transformer Architecture"
        ImageInput["Image Input"] --> Backbone["Vision Backbone"]
        TextInput["Text Input\n(e.g., 'cat on sofa')"] --> LanguageModel["Language Model\n(BERT)"]
        
        Backbone --> VisualFeatures["Visual Features"]
        LanguageModel --> TextFeatures["Text Features"]
        
        VisualFeatures --> FeatureFusion["Feature Fusion Module"]
        TextFeatures --> FeatureFusion
        
        FeatureFusion --> TransformerEncoder["Transformer Encoder"]
        TransformerEncoder --> TransformerDecoder["Transformer Decoder"]
        
        TransformerDecoder --> BBoxes["Bounding Boxes"]
        TransformerDecoder --> GroundingScores["Grounding Scores"]
    end
```

Key components include:

1. **Language Model**: Usually BERT-based for text encoding
   ```python
   @MODELS.register_module()
   class BertModel(BaseModel):
       """BERT model for language embedding only encoder."""
   ```

2. **Text-Vision Fusion**: Mechanisms to combine text and image features
   ```python
   class ContrastiveEmbed(nn.Module):
       """text visual ContrastiveEmbed layer."""
   ```

3. **Text-Guided Detection**: Methods to use text prompts to guide detection
   ```python
   def get_tokens_positive_and_prompts(self, original_caption, custom_entities, enhanced_text_prompt, tokens_positive):
       """Get the tokens positive and prompts for the caption."""
   ```

Sources: [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py), [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)

## Forward Pass and Loss Calculation

The forward process in transformer-based detectors typically involves:

1. **Feature Extraction**: Extract features from backbone and neck
   ```python
   def extract_feat(self, batch_inputs: Tensor) -> Tuple[Tensor]:
       """Extract features."""
       x = self.backbone(batch_inputs)
       if self.with_neck:
           x = self.neck(x)
       return x
   ```

2. **Transformer Processing**: Pass features through encoder and decoder
   ```python
   def forward_transformer(self, img_feats, batch_data_samples=None):
       """Forward process of Transformer."""
   ```

3. **Loss Calculation**: Apply specialized loss functions
   - Set-based matching loss (Hungarian algorithm)
   - Classification loss
   - Bounding box regression loss
   - For vision-language models: Text-image contrastive loss

4. **Prediction**: Generate final detection results
   ```python
   def predict(self, batch_inputs, batch_data_samples, rescale=True):
       """Predict results."""
   ```

Sources: [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py), [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)

## Configuration Examples

### Basic DINO Configuration

```python
model = dict(
    type='DINO',
    num_queries=900,
    with_box_refine=True,
    as_two_stage=True,
    backbone=dict(
        type='ResNet',
        depth=50,
        num_stages=4,
        out_indices=(1, 2, 3),
    ),
    neck=dict(
        type='ChannelMapper',
        in_channels=[512, 1024, 2048],
        out_channels=256,
    ),
    encoder=dict(
        num_layers=6,
        layer_cfg=dict(
            self_attn_cfg=dict(embed_dims=256, num_levels=4, dropout=0.0),
        )
    ),
    decoder=dict(
        num_layers=6,
        return_intermediate=True,
    ),
    bbox_head=dict(
        type='DINOHead',
        num_classes=80,
    ),
    # DeNoising Config
    dn_cfg=dict(
        label_noise_scale=0.5,
        box_noise_scale=1.0,
        group_cfg=dict(dynamic=True, num_groups=None, num_dn_queries=100),
    ),
)
```

### Grounding DINO Configuration

```python
model = dict(
    type='GroundingDINO',
    num_queries=900,
    with_box_refine=True,
    as_two_stage=True,
    language_model=dict(
        type='BertModel',
        name='bert-base-uncased',
        pad_to_max=False,
        use_sub_sentence_represent=True,
        special_tokens_list=['[CLS]', '[SEP]', '.', '?'],
    ),
    backbone=dict(
        type='SwinTransformer',
        embed_dims=96,
        depths=[2, 2, 6, 2],
        num_heads=[3, 6, 12, 24],
    ),
    encoder=dict(
        num_layers=6,
        text_layer_cfg=dict(
            self_attn_cfg=dict(num_heads=4, embed_dims=256, dropout=0.0),
        ),
        fusion_layer_cfg=dict(
            v_dim=256,
            l_dim=256,
        ),
    ),
    bbox_head=dict(
        type='GroundingDINOHead',
        contrastive_cfg=dict(max_text_len=256),
    ),
)
```

Sources: [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)

## Comparison with Other Detector Types

| Feature | Transformer-Based Detectors | Two-Stage Detectors | Single-Stage Detectors |
|---------|----------------------------|---------------------|------------------------|
| Architecture | Transformer encoder-decoder | Backbone + RPN + RoI Head | Backbone + Dense prediction head |
| Object Localization | Direct set prediction | Region proposals + refinement | Dense anchors or points |
| Global Context | Attention mechanisms | Limited by convolution receptive field | Limited by convolution receptive field |
| NMS Required | No | Yes | Yes |
| Training Time | Typically longer | Moderate | Faster |
| Inference Speed | Moderate to slow | Moderate | Fast |
| Language Integration | Native in some models (GLIP, Grounding DINO) | Requires custom additions | Requires custom additions |

## Performance Characteristics

Transformer-based detectors offer several advantages:

1. **Global Receptive Field**: Attention mechanisms capture relationships between all positions
2. **Set-Based Prediction**: Avoids duplicate predictions and NMS
3. **Open-Vocabulary Detection**: Vision-language models can detect objects based on text prompts
4. **End-to-End Training**: No post-processing required

But also have some limitations:

1. **Computational Cost**: Typically more expensive to train than CNN-based detectors
2. **Convergence Speed**: May require longer training schedules
3. **Resolution Sensitivity**: Performance can degrade with small objects

## Conclusion

Transformer-based detectors represent a significant paradigm shift in object detection, moving away from traditional CNN-based approaches with hand-designed components toward end-to-end architectures that leverage attention mechanisms. In MMDetection, these detectors are implemented with a flexible design that allows for various configurations and extensions, including the integration of language models for open-vocabulary detection.

The evolution from DETR to advanced models like DINO and Grounding DINO demonstrates continuous improvements in performance, convergence speed, and capabilities. Vision-language models like GLIP and Grounding DINO further extend these capabilities by enabling text-guided detection, making these models particularly versatile for real-world applications.

---

# Page: Model Backbones

# Model Backbones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/backbones/hrnet.py](mmdet/models/backbones/hrnet.py)
- [mmdet/models/backbones/resnet.py](mmdet/models/backbones/resnet.py)
- [mmdet/models/backbones/resnext.py](mmdet/models/backbones/resnext.py)
- [mmdet/models/backbones/ssd_vgg.py](mmdet/models/backbones/ssd_vgg.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This page documents the backbone networks available in MMDetection. Backbones are the feature extraction networks responsible for transforming input images into feature representations that can be further processed by detection heads. For information about detection heads, see [Detection Heads](#4.6).

## Overview

In object detection pipelines, backbone networks serve as the foundation for feature extraction. Typically pre-trained on large-scale image classification datasets like ImageNet, these networks extract hierarchical features from input images at different scales. MMDetection provides various backbone options with different architectures, depths, and computational requirements.

```mermaid
flowchart LR
    subgraph "MMDetection Model Architecture"
        direction LR
        Input["Input Image"] --> Backbone["Backbone Network"]
        Backbone --> Neck["Neck (FPN, etc.)"]
        Neck --> Head["Detection Head"]
        Head --> Output["Detection Results"]
    end

    subgraph "Backbone Components"
        direction TB
        BaseModule["BaseModule"] --> ResNet["ResNet Family"]
        BaseModule --> HRNet["HRNet"]
        BaseModule --> SSDVGG["SSDVGG"]
        ResNet --> ResNetV1d["ResNetV1d"]
        ResNet --> ResNeXt["ResNeXt"]
    end
```

Sources: [mmdet/models/backbones/resnet.py](), [mmdet/models/backbones/resnext.py](), [mmdet/models/backbones/hrnet.py](), [mmdet/models/backbones/ssd_vgg.py]()

## Backbone Registration

Backbones in MMDetection are registered using the MODELS registry, which allows them to be built dynamically from configuration files. This registration is done using the `@MODELS.register_module()` decorator.

```mermaid
flowchart LR
    subgraph "Registration Process"
        Config["Config File"] --> BuildFunc["build_from_cfg()"]
        BuildFunc --> MODELS["MODELS Registry"]
        MODELS --> BackboneClass["Backbone Class"]
        BackboneClass --> BackboneInstance["Backbone Instance"]
    end

    subgraph "Backbone Registration"
        direction TB
        ModelRegistry["@MODELS.register_module()"] --> ResNetClass["class ResNet"]
        ModelRegistry --> ResNeXtClass["class ResNeXt"]
        ModelRegistry --> HRNetClass["class HRNet"]
        ModelRegistry --> SSDVGGClass["class SSDVGG"]
    end
```

Sources: [mmdet/models/backbones/resnet.py:305-306](), [mmdet/models/backbones/resnext.py:109-110](), [mmdet/models/backbones/hrnet.py:203-204](), [mmdet/models/backbones/ssd_vgg.py:12-13]()

## ResNet Family

The ResNet (Residual Network) family is the most commonly used backbone in object detection. MMDetection implements various ResNet architectures with different depths.

### Architecture

ResNet consists of multiple stages, each containing stacked residual blocks. The key innovation in ResNet is the residual connection (skip connection) that helps train deeper networks by addressing the vanishing gradient problem.

```mermaid
flowchart LR
    subgraph "ResNet Architecture"
        Input["Input"] --> Stem["Stem Layer"]
        Stem --> Stage1["Stage 1"]
        Stage1 --> Stage2["Stage 2"]
        Stage2 --> Stage3["Stage 3"]
        Stage3 --> Stage4["Stage 4"]
        Stage4 --> Output["Output Features"]
    end

    subgraph "Residual Block"
        direction TB
        X["Input x"] --> Conv1["Conv1"]
        Conv1 --> Norm1["Norm1"]
        Norm1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2"]
        Conv2 --> Norm2["Norm2"]
        X --> Add(("+"))
        Norm2 --> Add
        Add --> ReLU2["ReLU"]
        ReLU2 --> Out["Output"]
    end
```

Sources: [mmdet/models/backbones/resnet.py:14-96](), [mmdet/models/backbones/resnet.py:97-302]()

### ResNet Variants

MMDetection provides several ResNet variants:

| Variant | Description | Class |
|---------|-------------|-------|
| ResNet | Standard ResNet with depths of 18, 34, 50, 101, and 152 | `ResNet` |
| ResNetV1d | Variant with deeper stem and average pooling downsampling | `ResNetV1d` |
| ResNeXt | Extension of ResNet with grouped convolutions | `ResNeXt` |

The architecture settings for each depth are defined in the `arch_settings` dictionary:

```python
arch_settings = {
    18: (BasicBlock, (2, 2, 2, 2)),
    34: (BasicBlock, (3, 4, 6, 3)),
    50: (Bottleneck, (3, 4, 6, 3)),
    101: (Bottleneck, (3, 4, 23, 3)),
    152: (Bottleneck, (3, 8, 36, 3))
}
```

Sources: [mmdet/models/backbones/resnet.py:361-367](), [mmdet/models/backbones/resnet.py:660-672](), [mmdet/models/backbones/resnext.py:137-141]()

### ResNet Block Types

ResNet uses two types of blocks:

1. **BasicBlock**: Used in shallower networks (ResNet-18, ResNet-34)
   - Contains two 3×3 convolution layers
   - Expansion factor of 1

2. **Bottleneck**: Used in deeper networks (ResNet-50, ResNet-101, ResNet-152)
   - Contains three convolution layers (1×1, 3×3, 1×1)
   - Expansion factor of 4 (increases channels by 4x)

Sources: [mmdet/models/backbones/resnet.py:14-96](), [mmdet/models/backbones/resnet.py:97-302]()

### ResNeXt

ResNeXt is an extension of ResNet that introduces grouped convolutions (also called "cardinality"). Instead of a single 3×3 convolution, ResNeXt uses multiple parallel 3×3 convolutions and aggregates their results.

The main differences in the `ResNeXt` implementation are:
- Additional parameters `groups` and `base_width`
- Modified Bottleneck block with grouped convolutions

Sources: [mmdet/models/backbones/resnext.py:12-107](), [mmdet/models/backbones/resnext.py:109-154]()

## HRNet

High-Resolution Network (HRNet) maintains high-resolution representations throughout the network, which is beneficial for tasks requiring fine-grained spatial details.

### Architecture

HRNet starts with a high-resolution convolution stream and gradually adds high-to-low resolution streams. The multi-resolution streams are repeatedly fused together.

```mermaid
flowchart TD
    subgraph "HRNet Architecture"
        Input["Input Image"] --> Stem["Stem Network"]
        Stem --> Stage1["Stage 1 (single resolution)"]
        Stage1 --> Stage2["Stage 2 (dual resolution)"]
        Stage2 --> Stage3["Stage 3 (triple resolution)"]
        Stage3 --> Stage4["Stage 4 (quad resolution)"]
        Stage4 --> Output["Multi-resolution Output"]
    end

    subgraph "HRNet Module"
        direction LR
        In1["High Resolution"] --> Branch1["Branch 1"]
        In2["Medium Resolution"] --> Branch2["Branch 2"]
        In3["Low Resolution"] --> Branch3["Branch 3"]
        
        Branch1 --> Fuse["Fusion Layer"]
        Branch2 --> Fuse
        Branch3 --> Fuse
        
        Fuse --> Out1["High Resolution"]
        Fuse --> Out2["Medium Resolution"]
        Fuse --> Out3["Low Resolution"]
    end
```

Sources: [mmdet/models/backbones/hrnet.py:13-218](), [mmdet/models/backbones/hrnet.py:204-590]()

### Features

- **Multi-resolution parallel branches**: Maintains multiple resolution streams in parallel
- **Repeated fusion**: Fuses information across different resolutions repeatedly
- **High-resolution output**: Produces high-resolution feature maps even in deep layers
- **Configurable stages**: Can have different numbers of stages, branches, and blocks

Sources: [mmdet/models/backbones/hrnet.py:204-590]()

## SSDVGG

SSDVGG is a VGG-based backbone specifically designed for Single Shot Detector (SSD). It modifies the standard VGG network with additional layers to generate multi-scale feature maps.

### Architecture

SSDVGG extends the standard VGG network by:
- Removing the final pooling layer
- Converting FC layers to convolutional layers
- Adding extra convolutional layers

```mermaid
flowchart LR
    subgraph "SSDVGG Architecture"
        Input["Input Image"] --> VGGBase["VGG Base Layers"]
        VGGBase --> Pool5["Modified MaxPool5"]
        Pool5 --> Conv6["Conv6 (3x3, dilation=6)"]
        Conv6 --> ReLU6["ReLU"]
        ReLU6 --> Conv7["Conv7 (1x1)"]
        Conv7 --> ReLU7["ReLU"]
        ReLU7 --> Extra["Extra Layers"]
        Extra --> Output["Multi-scale Features"]
    end
```

Sources: [mmdet/models/backbones/ssd_vgg.py:13-128]()

### Features

- Based on VGG architecture
- Additional layers for multi-scale feature extraction
- L2 normalization for feature scaling
- Configurable for different input sizes (300×300 or 512×512)

Sources: [mmdet/models/backbones/ssd_vgg.py:45-48](), [mmdet/models/backbones/ssd_vgg.py:14-44]()

## Backbone Configuration

Backbones in MMDetection are configured through Python dictionaries in configuration files. Here's an example of how to configure a ResNet-50 backbone:

```python
model = dict(
    type='FasterRCNN',
    backbone=dict(
        type='ResNet',
        depth=50,
        num_stages=4,
        out_indices=(0, 1, 2, 3),
        frozen_stages=1,
        norm_cfg=dict(type='BN', requires_grad=True),
        norm_eval=True,
        style='pytorch',
        init_cfg=dict(type='Pretrained', checkpoint='torchvision://resnet50')),
    # other model components...
)
```

Here's an example of how to configure a Swin Transformer backbone:

```python
model = dict(
    type='GroundingDINO',
    backbone=dict(
        type='SwinTransformer',
        pretrain_img_size=384,
        embed_dims=128,
        depths=[2, 2, 18, 2],
        num_heads=[4, 8, 16, 32],
        window_size=12,
        drop_path_rate=0.3,
        patch_norm=True),
    neck=dict(in_channels=[256, 512, 1024]),
    # other model components...
)
```

Sources: [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py:5-16]()

## Common Parameters

Most backbone networks support the following common parameters:

| Parameter | Description |
|-----------|-------------|
| `in_channels` | Number of input channels (typically 3 for RGB images) |
| `out_indices` | Which stage outputs to use (e.g., `(0, 1, 2, 3)` to use all stages) |
| `frozen_stages` | Which stages to freeze during training (setting to `-1` means no freezing) |
| `norm_cfg` | Configuration for normalization layers |
| `norm_eval` | Whether to set norm layers to evaluation mode during training |
| `style` | Style of residual blocks (e.g., 'pytorch' or 'caffe') |
| `init_cfg` | Initialization configuration, often for loading pre-trained weights |

Sources: [mmdet/models/backbones/resnet.py:309-344](), [mmdet/models/backbones/hrnet.py:210-237]()

## Advanced Features

### Checkpoint Usage

Backbones support gradient checkpointing (`with_cp=True`) to save memory at the cost of recomputation during backward pass:

```python
backbone=dict(
    type='ResNet',
    depth=50,
    with_cp=True,  # Enable checkpoint to save memory
    # other params...
)
```

Sources: [mmdet/models/backbones/resnet.py:388]()

### Deep Supervision

Some backbones produce multi-scale features that can be used for deep supervision:

```python
backbone=dict(
    type='HRNet',
    extra=dict(
        stage1=dict(...),
        stage2=dict(...),
        stage3=dict(...),
        stage4=dict(...)
    ),
    # other params...
)
```

Sources: [mmdet/models/backbones/hrnet.py:313-315]()

### DCN Integration

Deformable Convolution Networks (DCN) can be integrated into backbones:

```python
backbone=dict(
    type='ResNet',
    depth=50,
    dcn=dict(type='DCN', deform_groups=1, fallback_on_stride=False),
    stage_with_dcn=(False, True, True, True),
    # other params...
)
```

Sources: [mmdet/models/backbones/resnet.py:385-386]()

## Integration with Detectors

Backbones are a key component in the overall detector architecture. They connect to the detector's neck (if present) and head components:

```mermaid
flowchart LR
    subgraph "Object Detection Pipeline"
        direction LR
        Image["Input Image"] --> Backbone["Backbone Network"]
        Backbone --> FeatureMaps["Multi-scale Feature Maps"]
        FeatureMaps --> |"With Neck"| Neck["Neck (e.g., FPN)"]
        Neck --> NeckFeatures["Processed Features"]
        NeckFeatures --> Head["Detection Head"]
        FeatureMaps --> |"Without Neck"| Head
        Head --> Predictions["Detection Predictions"]
    end
```

Sources: [mmdet/models/detectors/__init__.py:1-75]()

### Feature Outputs

Backbones typically output a tuple of tensors representing features at different scales. The output shape depends on the backbone architecture and configuration:

| Backbone | Example Output Shape |
|----------|----------------------|
| ResNet-50 | `[(B, 256, H/4, W/4), (B, 512, H/8, W/8), (B, 1024, H/16, W/16), (B, 2048, H/32, W/32)]` |
| HRNet-W32 | `[(B, 32, H/4, W/4), (B, 64, H/8, W/8), (B, 128, H/16, W/16), (B, 256, H/32, W/32)]` |

Where `B` is batch size, `H` is image height, and `W` is image width.

Sources: [mmdet/models/backbones/resnet.py:346-358](), [mmdet/models/backbones/hrnet.py:267-276]()

## Summary

MMDetection provides a variety of backbone networks for different detection tasks, balancing accuracy, speed, and memory usage. These backbones serve as the foundation for feature extraction in object detection models and can be easily configured and customized to meet specific requirements.

---

# Page: Detection Heads

# Detection Heads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/dense_heads/anchor_free_head.py](mmdet/models/dense_heads/anchor_free_head.py)
- [mmdet/models/dense_heads/anchor_head.py](mmdet/models/dense_heads/anchor_head.py)
- [mmdet/models/dense_heads/atss_head.py](mmdet/models/dense_heads/atss_head.py)
- [mmdet/models/dense_heads/base_dense_head.py](mmdet/models/dense_heads/base_dense_head.py)
- [mmdet/models/dense_heads/cascade_rpn_head.py](mmdet/models/dense_heads/cascade_rpn_head.py)
- [mmdet/models/dense_heads/dense_test_mixins.py](mmdet/models/dense_heads/dense_test_mixins.py)
- [mmdet/models/dense_heads/fcos_head.py](mmdet/models/dense_heads/fcos_head.py)
- [mmdet/models/dense_heads/fovea_head.py](mmdet/models/dense_heads/fovea_head.py)
- [mmdet/models/dense_heads/fsaf_head.py](mmdet/models/dense_heads/fsaf_head.py)
- [mmdet/models/dense_heads/ga_rpn_head.py](mmdet/models/dense_heads/ga_rpn_head.py)
- [mmdet/models/dense_heads/gfl_head.py](mmdet/models/dense_heads/gfl_head.py)
- [mmdet/models/dense_heads/guided_anchor_head.py](mmdet/models/dense_heads/guided_anchor_head.py)
- [mmdet/models/dense_heads/reppoints_head.py](mmdet/models/dense_heads/reppoints_head.py)
- [mmdet/models/dense_heads/rpn_head.py](mmdet/models/dense_heads/rpn_head.py)
- [mmdet/models/dense_heads/sabl_retina_head.py](mmdet/models/dense_heads/sabl_retina_head.py)
- [mmdet/models/dense_heads/yolact_head.py](mmdet/models/dense_heads/yolact_head.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/yolact.py](mmdet/models/detectors/yolact.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py](mmdet/models/roi_heads/bbox_heads/bbox_head.py)
- [mmdet/models/roi_heads/bbox_heads/sabl_head.py](mmdet/models/roi_heads/bbox_heads/sabl_head.py)
- [mmdet/models/roi_heads/cascade_roi_head.py](mmdet/models/roi_heads/cascade_roi_head.py)
- [mmdet/models/roi_heads/grid_roi_head.py](mmdet/models/roi_heads/grid_roi_head.py)
- [mmdet/models/roi_heads/htc_roi_head.py](mmdet/models/roi_heads/htc_roi_head.py)
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py](mmdet/models/roi_heads/mask_scoring_roi_head.py)
- [mmdet/models/roi_heads/scnet_roi_head.py](mmdet/models/roi_heads/scnet_roi_head.py)
- [mmdet/models/roi_heads/standard_roi_head.py](mmdet/models/roi_heads/standard_roi_head.py)
- [mmdet/models/roi_heads/test_mixins.py](mmdet/models/roi_heads/test_mixins.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_roi_heads/test_bbox_heads/test_sabl_bbox_head.py](tests/test_models/test_roi_heads/test_bbox_heads/test_sabl_bbox_head.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



Detection heads are critical components in object detection frameworks that transform feature maps into prediction outputs such as bounding boxes, class scores, and optionally segmentation masks. This document explains the detection head architectures in MMDetection, their types, and how they operate within the detection pipeline.

For information about model backbones, see [Model Backbones](#4.5). For information about loss functions used with detection heads, see [Loss Functions](#4.7).

## 1. Overview of Detection Heads

Detection heads in MMDetection process feature maps (typically from a backbone network and/or neck) to produce detection predictions. They can be broadly categorized into:

1. **Dense Heads**: Operate on all spatial locations of feature maps
   - Anchor-based heads (e.g., RetinaNet, YOLO)
   - Anchor-free heads (e.g., FCOS, RepPoints)
   
2. **RoI Heads**: Process regions of interest proposed by a region proposal network
   - Classification and regression heads
   - Mask prediction heads
   - Cascade variants

```mermaid
flowchart TD
    subgraph "Detection Head Taxonomy"
        DH["Detection Heads"]
        DH --> DenseHeads["Dense Heads"]
        DH --> RoIHeads["RoI-based Heads"]
        
        DenseHeads --> AnchorBased["Anchor-based Heads"]
        DenseHeads --> AnchorFree["Anchor-free Heads"]
        
        AnchorBased --> SingleStage["Single-stage\n(RetinaHead, YOLOHead, etc.)"]
        AnchorBased --> TwoStage["Two-stage first step\n(RPNHead)"]
        
        AnchorFree --> FCOSHead["FCOSHead"]
        AnchorFree --> RepPointsHead["RepPointsHead"]
        AnchorFree --> Others1["Other Anchor-free"]
        
        RoIHeads --> StandardRoI["StandardRoIHead"]
        RoIHeads --> CascadeRoI["CascadeRoIHead"]
        RoIHeads --> HTCRoI["HybridTaskCascadeRoIHead"]
        RoIHeads --> Others2["Other RoI Heads"]
    end
```

Sources: [mmdet/models/dense_heads/__init__.py:1-73](mmdet/models/dense_heads/__init__.py:1-73), [mmdet/models/detectors/__init__.py:1-76](mmdet/models/detectors/__init__.py:1-76)

## 2. Base Classes for Detection Heads

The detection heads in MMDetection follow a hierarchical design with several base classes:

```mermaid
classDiagram
    direction TB
    class BaseModule {
        +init_weights()
    }
    
    class BaseDenseHead {
        +forward()
        +loss()
        +predict()
        +loss_by_feat()*
        +predict_by_feat()
    }
    
    class AnchorHead {
        +forward_single()
        +loss_by_feat()
        +_get_targets_single()
        +get_targets()
    }
    
    class AnchorFreeHead {
        +_init_layers()
        +forward()
        +get_targets()
    }
    
    class BaseRoIHead {
        +init_assigner_sampler()
        +init_bbox_head()
        +init_mask_head()
        +forward_train()
        +simple_test()
    }
    
    BaseModule <|-- BaseDenseHead
    BaseDenseHead <|-- AnchorHead
    BaseDenseHead <|-- AnchorFreeHead
    BaseModule <|-- BaseRoIHead
    
    AnchorHead <|-- RPNHead
    AnchorHead <|-- RetinaHead
    AnchorHead <|-- YOLOHead
    AnchorHead <|-- GFLHead
    AnchorHead <|-- ATSSHead
    
    AnchorFreeHead <|-- FCOSHead
    AnchorFreeHead <|-- RepPointsHead
    
    BaseRoIHead <|-- StandardRoIHead
    BaseRoIHead <|-- CascadeRoIHead
```

Sources: [mmdet/models/dense_heads/base_dense_head.py:23-436](mmdet/models/dense_heads/base_dense_head.py:23-436), [mmdet/models/dense_heads/anchor_head.py:21-531](mmdet/models/dense_heads/anchor_head.py:21-531), [mmdet/models/dense_heads/anchor_free_head.py:19-361](mmdet/models/dense_heads/anchor_free_head.py:19-361)

### 2.1 BaseDenseHead

`BaseDenseHead` is the base class for all dense heads. It defines the interface for loss calculation and predictions:

1. **Forward Pass**: Processes feature maps to produce raw outputs
2. **Loss Calculation**: Computes losses based on predictions and ground truth
3. **Prediction**: Generates final detection results

The key methods include:
- `forward()`: Network forward processing
- `loss()`: Combines forward pass and loss calculation
- `predict()`: Combines forward pass and prediction
- `loss_by_feat()`: Abstract method for calculating loss using features
- `predict_by_feat()`: Transforms features into detection results

Sources: [mmdet/models/dense_heads/base_dense_head.py:23-436](mmdet/models/dense_heads/base_dense_head.py:23-436)

### 2.2 AnchorHead

`AnchorHead` extends `BaseDenseHead` and provides implementations for anchor-based detection heads:

1. Defines and manages anchor generation
2. Implements target assignment (matching anchors to ground truth)
3. Provides loss calculation based on classification and regression

Key components:
- Anchor generation using prior generators
- Target assignment using assigners and samplers
- Classification and regression branch design

Sources: [mmdet/models/dense_heads/anchor_head.py:21-531](mmdet/models/dense_heads/anchor_head.py:21-531)

### 2.3 AnchorFreeHead

`AnchorFreeHead` extends `BaseDenseHead` and implements the framework for anchor-free detection:

1. Uses points rather than anchor boxes
2. Directly predicts at pixel/point locations
3. Provides feature extraction and prediction architecture

Sources: [mmdet/models/dense_heads/anchor_free_head.py:19-361](mmdet/models/dense_heads/anchor_free_head.py:19-361)

### 2.4 BaseRoIHead

`BaseRoIHead` is the base class for all RoI-based heads:

1. Manages region of interest processing
2. Coordinates bbox head and mask head (if present)
3. Defines the interface for two-stage detection

Sources: [mmdet/models/roi_heads/base_roi_head.py](mmdet/models/roi_heads/base_roi_head.py)

## 3. Dense Heads in Detail

Dense heads process all spatial locations of feature maps and can be categorized as anchor-based or anchor-free.

### 3.1 Anchor-Based Heads

#### 3.1.1 RPNHead

`RPNHead` is the Region Proposal Network head used in two-stage detectors:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> RPNconv["RPN Conv\n(3×3 Conv + ReLU)"]
    RPNconv --> ClassificationBranch["cls_score\n(1×1 Conv)"]
    RPNconv --> RegressionBranch["bbox_pred\n(1×1 Conv)"]
    ClassificationBranch --> ObjectnessScores["Objectness Scores\n(binary classification)"]
    RegressionBranch --> BBoxDeltas["Bbox Deltas\n(dx, dy, dw, dh)"]
    ObjectnessScores --> RegionProposals["Region Proposals"]
    BBoxDeltas --> RegionProposals
```

Key features:
- Binary classification (foreground vs. background)
- Bounding box regression
- NMS for proposal filtering

Implementation details:
- Typically 1 or more convolutional layers
- Simple structure with classification and regression branches
- Outputs are used as proposals for RoI heads

Sources: [mmdet/models/dense_heads/rpn_head.py:21-303](mmdet/models/dense_heads/rpn_head.py:21-303)

#### 3.1.2 RetinaHead / GFLHead / ATSSHead

These heads are used in single-stage detectors with similar architectures but different assignment and loss strategies:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> ClassConvs["Classification Tower\n(4× 3×3 Conv)"]
    FeatureMaps --> RegConvs["Regression Tower\n(4× 3×3 Conv)"]
    
    ClassConvs --> ClassHead["Classification Head\n(3×3 Conv)"]
    RegConvs --> RegHead["Regression Head\n(3×3 Conv)"]
    
    ClassHead --> ClassScores["Class Scores\n(C channels)"]
    RegHead --> BBoxPreds["Bbox Predictions\n(4 channels)"]
    
    subgraph GFL["GFL Head Additional"]
        RegHead --> DistributionPred["Distribution Prediction\n(4×(reg_max+1) channels)"]
        DistributionPred --> Integral["Integral Operation"]
        Integral --> BBoxPreds
    end

    subgraph ATSS["ATSS Head Additional"]
        RegHead --> Centerness["Centerness\n(1 channel)"]
    end
```

Key differences:
- **RetinaHead**: Basic implementation with focal loss
- **GFLHead**: Uses quality focal loss and distribution focal loss
- **ATSSHead**: Implements Adaptive Training Sample Selection for better anchor assignment

Sources: [mmdet/models/dense_heads/gfl_head.py:59-623](mmdet/models/dense_heads/gfl_head.py:59-623), [mmdet/models/dense_heads/atss_head.py:19-416](mmdet/models/dense_heads/atss_head.py:19-416)

### 3.2 Anchor-Free Heads

#### 3.2.1 FCOSHead

`FCOSHead` is a fully convolutional anchor-free head:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> SharedConvs["Shared Convs\n(4× 3×3 Conv)"]
    
    SharedConvs --> ClassBranch["Class Branch"]
    SharedConvs --> RegBranch["Regression Branch"]
    SharedConvs --> CentBranch["Centerness Branch"]
    
    ClassBranch --> ClassHead["Classification Head\n(3×3 Conv)"]
    RegBranch --> RegHead["Regression Head\n(3×3 Conv)"]
    CentBranch --> CentHead["Centerness Head\n(3×3 Conv)"]
    
    ClassHead --> ClassScores["Class Scores\n(C channels)"]
    RegHead --> BBoxPreds["Distances to 4 sides\n(4 channels)"]
    CentHead --> Centerness["Centerness Scores\n(1 channel)"]
```

Key features:
- Predicts distances to object boundaries
- Uses centerness to suppress low-quality predictions
- Per-pixel predictions instead of per-anchor

Sources: [mmdet/models/dense_heads/fcos_head.py:21-504](mmdet/models/dense_heads/fcos_head.py:21-504)

#### 3.2.2 RepPointsHead

`RepPointsHead` uses sets of points to represent objects:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> SharedFeat["Shared Feature"]
    
    SharedFeat --> ClsFeat["Classification Feature"]
    SharedFeat --> PtsFeat["Points Feature"]
    
    PtsFeat --> InitPts["Initial Points Pred"]
    InitPts --> Refine["Points Refinement"]
    Refine --> RefPts["Refined Points"]
    
    ClsFeat --> ClassHead["Classification Head"]
    RefPts --> Transform["Transform to Box"]
    
    ClassHead --> ClassScores["Class Scores"]
    Transform --> BBoxPreds["Bbox Predictions"]
```

Key features:
- Uses deformable points to represent objects
- Two-step refinement process
- Transforms point sets to bounding boxes

Sources: [mmdet/models/dense_heads/reppoints_head.py:21-1097](mmdet/models/dense_heads/reppoints_head.py:21-1097)

## 4. RoI Heads in Detail

RoI (Region of Interest) heads process proposed regions from an RPN or other region proposal methods.

### 4.1 StandardRoIHead

`StandardRoIHead` is the basic RoI head implementation:

```mermaid
flowchart TD
    Proposals["Region Proposals"] --> RoIExtractor["RoI Extractor"]
    FeatureMaps["Feature Maps"] --> RoIExtractor
    
    RoIExtractor --> BBoxHead["Bbox Head"]
    BBoxHead --> ClassScores["Class Scores"]
    BBoxHead --> BBoxRefinement["Bbox Refinement"]
    
    Proposals --> MaskRoIExtractor["Mask RoI Extractor"]
    FeatureMaps --> MaskRoIExtractor
    MaskRoIExtractor --> MaskHead["Mask Head"]
    MaskHead --> MaskPrediction["Mask Prediction"]
```

Key components:
- **RoI Extractor**: Extracts features for each proposal
- **BBox Head**: Classifies and refines proposals
- **Mask Head** (optional): Generates instance segmentation masks

Sources: [mmdet/models/roi_heads/standard_roi_head.py:16-474](mmdet/models/roi_heads/standard_roi_head.py:16-474)

### 4.2 CascadeRoIHead

`CascadeRoIHead` implements a multi-stage detection refinement:

```mermaid
flowchart TD
    Proposals["Region Proposals"] --> RoIExtractor1["RoI Extractor (Stage 1)"]
    FeatureMaps["Feature Maps"] --> RoIExtractor1
    
    RoIExtractor1 --> BBoxHead1["Bbox Head (Stage 1)"]
    BBoxHead1 --> ClassScores1["Class Scores (S1)"]
    BBoxHead1 --> BBoxRefinement1["Bbox Refinement (S1)"]
    
    BBoxRefinement1 --> RoIExtractor2["RoI Extractor (Stage 2)"]
    FeatureMaps --> RoIExtractor2
    
    RoIExtractor2 --> BBoxHead2["Bbox Head (Stage 2)"]
    BBoxHead2 --> ClassScores2["Class Scores (S2)"]
    BBoxHead2 --> BBoxRefinement2["Bbox Refinement (S2)"]
    
    BBoxRefinement2 --> RoIExtractor3["RoI Extractor (Stage 3)"]
    FeatureMaps --> RoIExtractor3
    
    RoIExtractor3 --> BBoxHead3["Bbox Head (Stage 3)"]
    BBoxHead3 --> ClassScores3["Class Scores (S3)"]
    BBoxHead3 --> BBoxRefinement3["Bbox Refinement (S3)"]
    
    BBoxRefinement3 --> MaskHead["Mask Head"]
    MaskHead --> MaskPrediction["Mask Prediction"]
```

Key features:
- Multiple stages of detection refinement
- Different IoU thresholds at each stage
- Progressively improved localization

Sources: [mmdet/models/roi_heads/cascade_roi_head.py:21-569](mmdet/models/roi_heads/cascade_roi_head.py:21-569)

### 4.3 HybridTaskCascadeRoIHead

`HybridTaskCascadeRoIHead` extends `CascadeRoIHead` with semantic features and information flow:

```mermaid
flowchart TD
    Proposals["Region Proposals"] --> RoIExtractor1["RoI Extractor (Stage 1)"]
    FeatureMaps["Feature Maps"] --> RoIExtractor1
    SemanticFeature["Semantic Feature"] --> RoIExtractor1
    
    RoIExtractor1 --> BBoxHead1["Bbox Head (Stage 1)"]
    BBoxHead1 --> BBoxRefinement1["Bbox Refinement (S1)"]
    
    BBoxRefinement1 --> MaskRoIExtractor1["Mask RoI Extractor (S1)"]
    FeatureMaps --> MaskRoIExtractor1
    SemanticFeature --> MaskRoIExtractor1
    
    MaskRoIExtractor1 --> MaskHead1["Mask Head (S1)"]
    MaskHead1 --> MaskPreds1["Mask Preds (S1)"]
    
    BBoxRefinement1 --> RoIExtractor2["RoI Extractor (Stage 2)"]
    FeatureMaps --> RoIExtractor2
    SemanticFeature --> RoIExtractor2
    
    RoIExtractor2 --> BBoxHead2["Bbox Head (Stage 2)"]
    BBoxHead2 --> BBoxRefinement2["Bbox Refinement (S2)"]
    
    BBoxRefinement2 --> MaskRoIExtractor2["Mask RoI Extractor (S2)"]
    FeatureMaps --> MaskRoIExtractor2
    SemanticFeature --> MaskRoIExtractor2
    MaskPreds1 --> MaskRoIExtractor2
    
    MaskRoIExtractor2 --> MaskHead2["Mask Head (S2)"]
    MaskHead2 --> MaskPreds2["Mask Preds (S2)"]
```

Key features:
- Information flow between mask and detection branches
- Integration of semantic features
- Interleaved execution of detection and segmentation

Sources: [mmdet/models/roi_heads/htc_roi_head.py:19-602](mmdet/models/roi_heads/htc_roi_head.py:19-602)

## 5. BBox and Mask Heads

BBox and mask heads are specific components used within RoI heads for classification, regression, and mask prediction.

### 5.1 BBox Head

The `BBoxHead` performs classification and bounding box regression on RoI features:

```mermaid
flowchart TD
    RoIFeatures["RoI Features"] --> FC1["FC Layer(s)"]
    FC1 --> FeatVector["Feature Vector"]
    
    FeatVector --> ClsFC["Classification FC"]
    FeatVector --> RegFC["Regression FC"]
    
    ClsFC --> ClassScores["Class Scores\n(num_classes)"]
    RegFC --> BBoxDeltas["Bbox Deltas\n(4 or 4×num_classes)"]
```

Key components:
- Feature extraction (typically FC layers)
- Classification branch
- Regression branch
- Loss calculation for both tasks

Sources: [mmdet/models/roi_heads/bbox_heads/bbox_head.py:22-576](mmdet/models/roi_heads/bbox_heads/bbox_head.py:22-576)

### 5.2 FCN Mask Head

The `FCNMaskHead` generates pixel-wise instance segmentation masks:

```mermaid
flowchart TD
    RoIFeatures["RoI Features"] --> ConvLayers["Conv Layers\n(4× 3×3 Conv)"]
    ConvLayers --> Upsample["Upsample\n(2×)"]
    Upsample --> MaskConv["Mask Conv\n(1×1 Conv)"]
    MaskConv --> MaskLogits["Mask Logits\n(C or 1 channels)"]
```

Key features:
- Fully convolutional architecture
- Upsampling for higher resolution masks
- Class-specific or class-agnostic mask prediction

Sources: [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py:29-475](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py:29-475)

## 6. Core Mechanisms

### 6.1 Forward and Loss Calculation

The detection heads follow similar patterns for forward propagation and loss calculation:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> Forward["Head Forward\n(feature processing)"]
    Forward --> Outputs["Raw Outputs\n(cls_scores, bbox_preds, etc.)"]
    
    Outputs --> LossByFeat["loss_by_feat()\n(loss calculation)"]
    GTBboxes["Ground Truth Bboxes"] --> GetTargets["get_targets()\n(target generation)"]
    GTLabels["Ground Truth Labels"] --> GetTargets
    
    GetTargets --> Targets["Targets\n(cls_targets, reg_targets)"]
    Targets --> LossByFeat
    Outputs --> LossByFeat
    
    LossByFeat --> ClassLoss["Classification Loss"]
    LossByFeat --> RegLoss["Regression Loss"]
    LossByFeat --> OtherLosses["Other Losses\n(e.g., centerness)"]
```

Sources: [mmdet/models/dense_heads/base_dense_head.py:101-125](mmdet/models/dense_heads/base_dense_head.py:101-125), [mmdet/models/dense_heads/anchor_head.py:467-530](mmdet/models/dense_heads/anchor_head.py:467-530)

### 6.2 Prediction and Post-processing

The prediction process converts raw outputs to final detections:

```mermaid
flowchart TD
    FeatureMaps["Feature Maps"] --> Forward["Head Forward\n(feature processing)"]
    Forward --> Outputs["Raw Outputs\n(cls_scores, bbox_preds, etc.)"]
    
    Outputs --> PredictByFeat["predict_by_feat()\n(post-processing)"]
    PredictByFeat --> Decode["Decode Bboxes"]
    Decode --> FilterScores["Filter by Scores"]
    FilterScores --> NMS["Non-Maximum Suppression"]
    NMS --> TopK["Select Top-K"]
    
    TopK --> Detections["Final Detections\n(bboxes, scores, labels)"]
```

Sources: [mmdet/models/dense_heads/base_dense_head.py:171-436](mmdet/models/dense_heads/base_dense_head.py:171-436), [mmdet/models/dense_heads/anchor_head.py:134-443](mmdet/models/dense_heads/anchor_head.py:134-443)

## 7. Key Implementation Patterns

### 7.1 Multi-level Feature Processing

Most detection heads process features from multiple FPN levels:

```python
def forward(self, x):
    """Process multi-level features."""
    return multi_apply(self.forward_single, x, self.scales, self.strides)

def forward_single(self, x, scale, stride):
    """Process single-level features."""
    # Process feature map of a single scale level
    cls_feat = x
    reg_feat = x
    # Apply convolutional layers
    for cls_conv in self.cls_convs:
        cls_feat = cls_conv(cls_feat)
    for reg_conv in self.reg_convs:
        reg_feat = reg_conv(reg_feat)
    # Generate predictions
    cls_score = self.conv_cls(cls_feat)
    bbox_pred = scale(self.conv_reg(reg_feat))
    # Return results
    return cls_score, bbox_pred
```

Sources: [mmdet/models/dense_heads/atss_head.py:129-174](mmdet/models/dense_heads/atss_head.py:129-174), [mmdet/models/dense_heads/fcos_head.py:134-190](mmdet/models/dense_heads/fcos_head.py:134-190)

### 7.2 Target Assignment

Target assignment associates predictions with ground truth:

```python
def get_targets(self, anchor_list, valid_flag_list, gt_bboxes_list,
                img_metas, gt_bboxes_ignore_list=None):
    """Compute regression and classification targets for anchors.
    
    Args:
        anchor_list (list[list[Tensor]]): Multi level anchors of each image
        valid_flag_list (list[list[Tensor]]): Valid flags of each image
        gt_bboxes_list (list[Tensor]): Ground truth bboxes of each image
        img_metas (list[dict]): Meta info of each image
        gt_bboxes_ignore_list (list[Tensor]): Ignored bboxes
        
    Returns:
        tuple: Targets for training
    """
    # Assign gts and sample anchors
    num_imgs = len(img_metas)
    assign_results = []
    sampled_anchors = []
    sampled_gts = []
    sampled_gt_labels = []
    
    for i in range(num_imgs):
        # Handle single image
        assign_result = self.assigner.assign(
            anchors, gt_bboxes, gt_bboxes_ignore)
        sampling_result = self.sampler.sample(
            assign_result, anchors, gt_bboxes)
            
        # Collect results
        sampled_anchors.append(sampling_result.pos_bboxes)
        sampled_gts.append(sampling_result.pos_gt_bboxes)
        sampled_gt_labels.append(sampling_result.pos_gt_labels)
        
    # Convert to targets
    labels, label_weights, bbox_targets, bbox_weights = self._get_target_single(
        sampled_anchors, sampled_gts, sampled_gt_labels)
        
    return labels, label_weights, bbox_targets, bbox_weights
```

Sources: [mmdet/models/dense_heads/anchor_head.py:308-414](mmdet/models/dense_heads/anchor_head.py:308-414), [mmdet/models/dense_heads/fcos_head.py:306-359](mmdet/models/dense_heads/fcos_head.py:306-359)

## 8. Creating Custom Detection Heads

To create custom detection heads, follow these steps:

1. Inherit from an appropriate base class:
   - `AnchorHead` for anchor-based methods
   - `AnchorFreeHead` for anchor-free methods
   - `BaseRoIHead` for two-stage methods

2. Implement required methods:
   - `_init_layers()`: Initialize network layers
   - `forward_single()`: Process single-level features
   - `loss_by_feat()`: Calculate losses
   - `get_targets()`: Generate training targets
   - `_predict_by_feat_single()`: Post-process predictions

3. Register your head with the MODELS registry:
   ```python
   @MODELS.register_module()
   class MyCustomHead(AnchorHead):
       # Implementation
   ```

Sources: [mmdet/models/dense_heads/anchor_head.py:21-531](mmdet/models/dense_heads/anchor_head.py:21-531), [mmdet/models/dense_heads/fcos_head.py:21-504](mmdet/models/dense_heads/fcos_head.py:21-504)

## Summary

Detection heads are critical components in object detection models that transform feature maps into prediction outputs. MMDetection provides a comprehensive and modular framework for implementing various detection heads, from simple anchor-based designs to complex anchor-free and RoI-based approaches.

The design is highly extensible, allowing for customization and development of new detection head architectures while reusing common components and mechanisms. Understanding the architecture and implementation patterns in these detection heads is essential for both using existing models effectively and developing new detection algorithms.

Sources: [mmdet/models/dense_heads/__init__.py:1-73](mmdet/models/dense_heads/__init__.py:1-73), [mmdet/models/roi_heads/standard_roi_head.py:16-474](mmdet/models/roi_heads/standard_roi_head.py:16-474)

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mmdet/models/dense_heads/anchor_free_head.py](mmdet/models/dense_heads/anchor_free_head.py)
- [mmdet/models/dense_heads/anchor_head.py](mmdet/models/dense_heads/anchor_head.py)
- [mmdet/models/dense_heads/atss_head.py](mmdet/models/dense_heads/atss_head.py)
- [mmdet/models/dense_heads/base_dense_head.py](mmdet/models/dense_heads/base_dense_head.py)
- [mmdet/models/dense_heads/cascade_rpn_head.py](mmdet/models/dense_heads/cascade_rpn_head.py)
- [mmdet/models/dense_heads/dense_test_mixins.py](mmdet/models/dense_heads/dense_test_mixins.py)
- [mmdet/models/dense_heads/fcos_head.py](mmdet/models/dense_heads/fcos_head.py)
- [mmdet/models/dense_heads/fovea_head.py](mmdet/models/dense_heads/fovea_head.py)
- [mmdet/models/dense_heads/fsaf_head.py](mmdet/models/dense_heads/fsaf_head.py)
- [mmdet/models/dense_heads/ga_rpn_head.py](mmdet/models/dense_heads/ga_rpn_head.py)
- [mmdet/models/dense_heads/gfl_head.py](mmdet/models/dense_heads/gfl_head.py)
- [mmdet/models/dense_heads/guided_anchor_head.py](mmdet/models/dense_heads/guided_anchor_head.py)
- [mmdet/models/dense_heads/reppoints_head.py](mmdet/models/dense_heads/reppoints_head.py)
- [mmdet/models/dense_heads/rpn_head.py](mmdet/models/dense_heads/rpn_head.py)
- [mmdet/models/dense_heads/sabl_retina_head.py](mmdet/models/dense_heads/sabl_retina_head.py)
- [mmdet/models/dense_heads/yolact_head.py](mmdet/models/dense_heads/yolact_head.py)
- [mmdet/models/detectors/yolact.py](mmdet/models/detectors/yolact.py)
- [mmdet/models/losses/__init__.py](mmdet/models/losses/__init__.py)
- [mmdet/models/losses/accuracy.py](mmdet/models/losses/accuracy.py)
- [mmdet/models/losses/ae_loss.py](mmdet/models/losses/ae_loss.py)
- [mmdet/models/losses/balanced_l1_loss.py](mmdet/models/losses/balanced_l1_loss.py)
- [mmdet/models/losses/cross_entropy_loss.py](mmdet/models/losses/cross_entropy_loss.py)
- [mmdet/models/losses/eqlv2_loss.py](mmdet/models/losses/eqlv2_loss.py)
- [mmdet/models/losses/focal_loss.py](mmdet/models/losses/focal_loss.py)
- [mmdet/models/losses/gaussian_focal_loss.py](mmdet/models/losses/gaussian_focal_loss.py)
- [mmdet/models/losses/gfocal_loss.py](mmdet/models/losses/gfocal_loss.py)
- [mmdet/models/losses/ghm_loss.py](mmdet/models/losses/ghm_loss.py)
- [mmdet/models/losses/iou_loss.py](mmdet/models/losses/iou_loss.py)
- [mmdet/models/losses/kd_loss.py](mmdet/models/losses/kd_loss.py)
- [mmdet/models/losses/mse_loss.py](mmdet/models/losses/mse_loss.py)
- [mmdet/models/losses/seesaw_loss.py](mmdet/models/losses/seesaw_loss.py)
- [mmdet/models/losses/smooth_l1_loss.py](mmdet/models/losses/smooth_l1_loss.py)
- [mmdet/models/losses/utils.py](mmdet/models/losses/utils.py)
- [mmdet/models/losses/varifocal_loss.py](mmdet/models/losses/varifocal_loss.py)
- [mmdet/models/roi_heads/bbox_heads/sabl_head.py](mmdet/models/roi_heads/bbox_heads/sabl_head.py)
- [tests/test_models/test_losses/test_loss.py](tests/test_models/test_losses/test_loss.py)
- [tests/test_models/test_roi_heads/test_bbox_heads/test_sabl_bbox_head.py](tests/test_models/test_roi_heads/test_bbox_heads/test_sabl_bbox_head.py)

</details>



This document provides a comprehensive overview of loss functions in MMDetection. Loss functions are crucial components that measure the difference between predicted and ground truth values during model training, guiding the optimization process. This page focuses on the various loss functions available in MMDetection, their purpose, implementation details, and how they are integrated into detection heads.

For information on how these loss functions are used in specific detection heads, see [Detection Heads](#4.6).

## Overview of Loss Functions

MMDetection provides a rich collection of loss functions designed for different aspects of object detection:

1. **Classification Losses**: Measure how well the model classifies objects
2. **Regression Losses**: Measure the accuracy of bounding box predictions
3. **IoU-based Losses**: Specialized regression losses based on Intersection over Union
4. **Specialized Losses**: Task-specific losses for detection tasks

All loss functions in MMDetection follow a unified interface, registered via the `MODELS` registry, and typically include weight and reduction operations through a common utility decorator.

```mermaid
flowchart TD
    subgraph "Detection Pipeline"
        Model["Detection Model"] --> Heads["Detection Heads"]
        Heads --> Pred["Predictions\n(cls_scores, bbox_preds)"]
        Pred --> Losses["Loss Functions"]
        GT["Ground Truth"] --> Losses
        Losses --> TotalLoss["Total Loss"]
    end

    subgraph "Loss Components"
        Losses --> ClsLoss["Classification Losses\n- CrossEntropyLoss\n- FocalLoss\n- Others"]
        Losses --> RegLoss["Regression Losses\n- SmoothL1Loss\n- L1Loss\n- IoU-based Losses"]
        Losses --> OtherLoss["Specialized Losses\n- CenternessLoss\n- VarFocalLoss\n- Others"]
    end

    TotalLoss --> Backprop["Backpropagation"]
```

Sources: [mmdet/models/losses/__init__.py:1-42](), [mmdet/models/dense_heads/anchor_head.py:420-465]()

## Loss Function Architecture

In MMDetection, loss functions follow a common design pattern:

```mermaid
classDiagram
    class BaseLoss {
        loss_weight: float
        reduction: str
        forward(pred, target, weight, avg_factor, reduction_override)
    }

    class ClassificationLoss {
        use_sigmoid: bool
        use_mask: bool
    }

    class RegressionLoss {
        beta: float
    }

    class IoUBasedLoss {
        eps: float
        mode: str
    }

    BaseLoss <|-- ClassificationLoss
    BaseLoss <|-- RegressionLoss
    RegressionLoss <|-- IoUBasedLoss

    ClassificationLoss --> "CrossEntropyLoss\nFocalLoss"
    RegressionLoss --> "SmoothL1Loss\nL1Loss\nMSELoss"
    IoUBasedLoss --> "IoULoss\nGIoULoss\nDIoULoss\nCIoULoss"
```

Sources: [mmdet/models/losses/cross_entropy_loss.py:202-302](), [mmdet/models/losses/smooth_l1_loss.py:55-121](), [mmdet/models/losses/iou_loss.py:408-493]()

### Common Loss Function Parameters

Most loss functions share these common parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `reduction` | str | Method to reduce loss: 'none', 'mean', or 'sum' |
| `loss_weight` | float | Weight of the loss component |
| `weight` | Tensor | Sample-wise weights |
| `avg_factor` | int | Normalization factor for loss |
| `reduction_override` | str | Override default reduction method |

Sources: [mmdet/models/losses/cross_entropy_loss.py:204-237](), [mmdet/models/losses/smooth_l1_loss.py:67-74]()

## Classification Losses

Classification losses measure how well the predicted class probabilities match the ground truth labels.

### CrossEntropyLoss

Standard cross-entropy loss with support for class weighting, sigmoid/softmax activation, and mask-specific variants.

```python
loss_cls = dict(
    type='CrossEntropyLoss',
    use_sigmoid=True,  # For binary classification
    loss_weight=1.0
)
```

Sources: [mmdet/models/losses/cross_entropy_loss.py:202-302]()

### FocalLoss

The Focal Loss addresses class imbalance by down-weighting easy examples:

```python
loss_cls = dict(
    type='FocalLoss',
    use_sigmoid=True,
    gamma=2.0,  # Focusing parameter
    alpha=0.25,  # Class balance factor
    loss_weight=1.0
)
```

This loss is particularly useful for dense detectors like RetinaNet where foreground-background imbalance is severe.

Sources: [mmdet/models/losses/focal_loss.py:164-258]()

### Quality Focal Loss (QFL)

Extends focal loss by incorporating IoU prediction quality:

```python
loss_cls = dict(
    type='QualityFocalLoss',
    use_sigmoid=True,
    beta=2.0,
    loss_weight=1.0
)
```

Used in GFL head to jointly learn classification and localization quality.

Sources: [mmdet/models/dense_heads/gfl_head.py:319-324]()

## Regression Losses

Regression losses measure the accuracy of bounding box coordinates prediction.

### Smooth L1 Loss

The default regression loss in many detectors, balancing L1 and L2 losses:

```python
loss_bbox = dict(
    type='SmoothL1Loss',
    beta=1.0 / 9.0,  # Controls smoothness threshold
    loss_weight=1.0
)
```

Sources: [mmdet/models/losses/smooth_l1_loss.py:55-121]()

### L1 Loss

Simple L1 distance, less sensitive to outliers than MSE:

```python
loss_bbox = dict(
    type='L1Loss',
    loss_weight=1.0
)
```

Sources: [mmdet/models/losses/smooth_l1_loss.py:124-163]()

### Balanced L1 Loss

Modified L1 loss that promotes more balanced regression gradients:

```python
loss_bbox = dict(
    type='BalancedL1Loss',
    alpha=0.5,
    gamma=1.5,
    beta=1.0,
    loss_weight=1.0
)
```

Sources: [mmdet/models/losses/balanced_l1_loss.py:11-106]()

## IoU-based Losses

IoU-based losses directly optimize the Intersection over Union metric, which better correlates with detection performance.

### IoU Loss Family

MMDetection implements several IoU-based losses:

| Loss Type | Description | Key Features |
|-----------|-------------|--------------|
| IoULoss | Basic IoU loss | Optimizes IoU directly |
| GIoULoss | Generalized IoU | Addresses non-overlapping boxes |
| DIoULoss | Distance IoU | Considers center point distance |
| CIoULoss | Complete IoU | Adds aspect ratio consistency |
| EIoULoss | Extended IoU | Unified treatment of boundary boxes |
| SIoULoss | Scale IoU | Adds angle and shape consistency |

Example configuration:
```python
loss_bbox = dict(
    type='GIoULoss',
    loss_weight=2.0
)
```

Sources: [mmdet/models/losses/iou_loss.py:15-926]()

The image below illustrates how IoU-based losses have evolved to address limitations of earlier variants:

```mermaid
graph TD
    IoU["IoULoss"] -->|"Non-overlapping boxes issue"| GIoU["GIoULoss"]
    GIoU -->|"Optimize center distance"| DIoU["DIoULoss"]
    DIoU -->|"Add aspect ratio consistency"| CIoU["CIoULoss"]
    DIoU -->|"Smooth EIoU treatment"| EIoU["EIoULoss"]
    DIoU -->|"Add angle cost & shape cost"| SIoU["SIoULoss"]
```

Sources: [mmdet/models/losses/iou_loss.py:123-148](), [mmdet/models/losses/iou_loss.py:565-631](), [mmdet/models/losses/iou_loss.py:635-702](), [mmdet/models/losses/iou_loss.py:706-774](), [mmdet/models/losses/iou_loss.py:778-846](), [mmdet/models/losses/iou_loss.py:850-926]()

### BoundedIoULoss

Specialized IoU loss variant for optimizing boundary boxes:

```python
loss_bbox = dict(
    type='BoundedIoULoss',
    beta=0.2,
    loss_weight=1.0
)
```

Sources: [mmdet/models/losses/iou_loss.py:496-561]()

## Specialized Losses

MMDetection includes specialized losses for specific detection tasks.

### Distribution Focal Loss (DFL)

Used in GFL head for learning general distribution of bounding box:

```python
loss_dfl = dict(
    type='DistributionFocalLoss',
    loss_weight=0.25
)
```

Sources: [mmdet/models/dense_heads/gfl_head.py:309-313]()

### Centerness Loss

Measures how centered objects are within predicted bounding boxes:

```python
loss_centerness = dict(
    type='CrossEntropyLoss',
    use_sigmoid=True,
    loss_weight=1.0
)
```

Used in FCOS, ATSS, and other anchor-free detectors.

Sources: [mmdet/models/dense_heads/fcos_head.py:294-295](), [mmdet/models/dense_heads/atss_head.py:242-244]()

### GHM Losses

Gradient Harmonizing Mechanism losses help balance easy and hard examples:

```python
loss_cls = dict(
    type='GHMC',
    bins=30,
    momentum=0.75,
    loss_weight=1.0
)

loss_bbox = dict(
    type='GHMR',
    mu=0.02,
    bins=10,
    momentum=0.7,
    loss_weight=10.0
)
```

Sources: [mmdet/models/losses/ghm_loss.py:22-264]()

## Loss Function Integration

Loss functions in MMDetection are integrated into detection heads through various mechanisms:

```mermaid
flowchart TD
    subgraph "Detection Head"
        Feat["Feature Maps"] --> Forward["Forward Pass"]
        Forward --> Predict["Predictions"]
        Predict --> LossByFeat["loss_by_feat() method"]
        GT["Ground Truth"] --> LossByFeat
        LossByFeat --> MultiLoss["Multiple Loss Terms"]
        MultiLoss --> LossDict["Loss Dictionary"]
    end

    subgraph "Loss Registration"
        LossConfig["Loss Configuration"] --> BuildLoss["MODELS.build()"]
        BuildLoss --> LossObj["Loss Object"]
        LossObj --> LossByFeat
    end
```

Sources: [mmdet/models/dense_heads/anchor_head.py:446-465](), [mmdet/models/dense_heads/base_dense_head.py:115-124](), [mmdet/models/dense_heads/rpn_head.py:125-132]()

### Common Head Integration Pattern

Most detection heads use a similar pattern to calculate and combine losses:

1. Forward pass to get predictions (`cls_scores`, `bbox_preds`)
2. Get targets for each feature level
3. Calculate classification and regression losses
4. Return combined loss as a dictionary

Example from AnchorHead:

```python
def loss_by_feat(self, cls_scores, bbox_preds, batch_gt_instances, ...):
    # Get targets
    cls_reg_targets = self.get_targets(...)
    (labels_list, label_weights_list, bbox_targets_list, bbox_weights_list, avg_factor) = cls_reg_targets
    
    # Calculate losses
    losses_cls, losses_bbox = multi_apply(
        self.loss_by_feat_single,
        cls_scores, bbox_preds, ..., avg_factor=avg_factor)
    
    # Return combined loss
    return dict(loss_cls=losses_cls, loss_bbox=losses_bbox)
```

Sources: [mmdet/models/dense_heads/anchor_head.py:467-529]()

### Loss Function Usage Examples

Different detection heads use various loss combinations:

| Detection Head | Classification Loss | Regression Loss | Additional Losses |
|----------------|---------------------|-----------------|-------------------|
| RPNHead | CrossEntropyLoss | SmoothL1Loss | - |
| RetinaHead | FocalLoss | SmoothL1Loss/GIoULoss | - |
| FCOSHead | FocalLoss | IoULoss | Centerness Loss |
| ATSSHead | FocalLoss | GIoULoss | Centerness Loss |
| GFLHead | QualityFocalLoss | GIoULoss | Distribution Focal Loss |

Sources: [mmdet/models/dense_heads/rpn_head.py:124-132](), [mmdet/models/dense_heads/fcos_head.py:267-302](), [mmdet/models/dense_heads/atss_head.py:242-321](), [mmdet/models/dense_heads/gfl_head.py:393-394]()

## Configuring Loss Functions

Loss functions are specified in the model configuration file. Here's how to configure different loss types:

### Basic Loss Configuration
```python
model = dict(
    bbox_head=dict(
        loss_cls=dict(
            type='CrossEntropyLoss',
            use_sigmoid=True,
            loss_weight=1.0),
        loss_bbox=dict(
            type='SmoothL1Loss',
            beta=1.0 / 9.0,
            loss_weight=1.0)
    )
)
```

### Using IoU-based Regression Loss

When using IoU-based losses, set `reg_decoded_bbox=True` to apply loss on decoded bboxes:

```python
model = dict(
    bbox_head=dict(
        reg_decoded_bbox=True,  # Important for IoU-based losses
        loss_cls=dict(
            type='CrossEntropyLoss',
            use_sigmoid=True,
            loss_weight=1.0),
        loss_bbox=dict(
            type='GIoULoss',
            loss_weight=10.0)
    )
)
```

Sources: [mmdet/models/dense_heads/anchor_head.py:36-41](), [mmdet/models/dense_heads/atss_head.py:56-57]()

## Common Design Patterns

### Weighted Loss Decorator

Most loss functions use the `weighted_loss` decorator to handle weight and reduction operations:

```python
@weighted_loss
def smooth_l1_loss(pred, target, beta=1.0):
    """Smooth L1 loss."""
    assert beta > 0
    diff = torch.abs(pred - target)
    loss = torch.where(diff < beta, 0.5 * diff * diff / beta, diff - 0.5 * beta)
    return loss
```

Sources: [mmdet/models/losses/smooth_l1_loss.py:12-33](), [mmdet/models/losses/utils.py:42-103]()

### Loss Class Structure

Loss classes follow a consistent structure with common methods:

```python
@MODELS.register_module()
class SmoothL1Loss(nn.Module):
    def __init__(self, beta=1.0, reduction='mean', loss_weight=1.0):
        super().__init__()
        self.beta = beta
        self.reduction = reduction
        self.loss_weight = loss_weight
    
    def forward(self, pred, target, weight=None, avg_factor=None, 
                reduction_override=None, **kwargs):
        # Input validation and loss calculation
        loss_bbox = self.loss_weight * smooth_l1_loss(
            pred, target, weight, beta=self.beta, 
            reduction=reduction, avg_factor=avg_factor)
        return loss_bbox
```

Sources: [mmdet/models/losses/smooth_l1_loss.py:55-121]()

## Implementing Custom Loss Functions

To implement a custom loss function:

1. Create a loss function with the `@weighted_loss` decorator
2. Create a loss class that wraps the function and registers with `@MODELS.register_module()`
3. Use the loss class in your model configuration

Example skeleton:

```python
@weighted_loss
def my_custom_loss(pred, target, my_param=1.0):
    # Loss calculation
    loss = ...
    return loss

@MODELS.register_module()
class MyCustomLoss(nn.Module):
    def __init__(self, my_param=1.0, reduction='mean', loss_weight=1.0):
        super().__init__()
        self.my_param = my_param
        self.reduction = reduction
        self.loss_weight = loss_weight
    
    def forward(self, pred, target, weight=None, avg_factor=None, 
                reduction_override=None, **kwargs):
        # Call the loss function with appropriate parameters
        loss = self.loss_weight * my_custom_loss(
            pred, target, weight, my_param=self.my_param,
            reduction=reduction, avg_factor=avg_factor)
        return loss
```

Sources: [mmdet/models/losses/iou_loss.py:15-66](), [mmdet/models/losses/iou_loss.py:408-493]()

## Summary

Loss functions are essential components in MMDetection that guide the model's learning process. The framework provides a comprehensive set of classification, regression, and specialized losses that can be configured based on detection requirements. Understanding the appropriate loss functions and their configurations is key to optimizing detection performance.

By leveraging the loss functions described in this document, you can customize detection models to address various challenges such as class imbalance, localization accuracy, and specialized detection tasks.

Sources: [mmdet/models/losses/__init__.py:1-42]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [configs/lvis/README.md](configs/lvis/README.md)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)

</details>



This page documents the dataset system in MMDetection, which is responsible for loading, processing, and managing different object detection datasets. The dataset system ensures standardized access to various dataset formats and integrates with the transformation pipeline for data preprocessing.

For information about how to prepare datasets for training and evaluation, see [Dataset Preparation](#5.3). For details about data transformations, see [Data Transforms](#5.2).

## Dataset System Architecture

The dataset system in MMDetection follows a modular design with a uniform interface, making it easy to add support for new datasets while maintaining compatibility with the existing framework.

```mermaid
flowchart TD
    subgraph "Dataset System"
        BaseDetDataset["BaseDetDataset"] 
        XMLDataset["XMLDataset"] --> BaseDetDataset
        CocoDataset["CocoDataset"] --> BaseDetDataset
        VOCDataset["VOCDataset"] --> XMLDataset
        LVISDataset["LVISDataset"] --> CocoDataset
        CityscapesDataset["CityscapesDataset"] --> CocoDataset
        WIDERFaceDataset["WIDERFaceDataset"] --> XMLDataset
        ConcatDataset["ConcatDataset"]
        MultiImageMixDataset["MultiImageMixDataset"]
    end

    subgraph "Registry System"
        DATASETS["DATASETS Registry"]
    end

    subgraph "Data Processing"
        DataLoading["Data Loading"]
        Transforms["Transforms"]
        DetDataSample["DetDataSample"]
    end

    subgraph "Training System"
        DataLoader["DataLoader"]
        Trainer["Trainer"]
    end

    BaseDetDataset --> |"register_module()"| DATASETS
    BaseDetDataset --> DataLoading
    DataLoading --> Transforms
    Transforms --> DetDataSample
    DATASETS --> DataLoader
    DataLoader --> Trainer
```

Sources: [mmdet/datasets/__init__.py:1-53](), [mmdet/datasets/base_det_dataset.py](), [mmdet/datasets/coco.py:13-101](), [mmdet/datasets/xml_style.py:13-33]()

## Base Dataset Class

The foundation of MMDetection's dataset system is the `BaseDetDataset` class, which provides core functionality for all dataset implementations:

1. **Data Loading**: Loading annotations from dataset files
2. **Data Parsing**: Converting raw annotations to a standardized format
3. **Data Filtering**: Filtering instances based on configurable criteria
4. **Metadata Management**: Defining class names, palettes, and other dataset metadata

All specific dataset implementations inherit from this base class and implement dataset-specific loading and parsing logic.

Sources: [mmdet/datasets/base_det_dataset.py]()

## Dataset Registry

Datasets in MMDetection are registered with the `DATASETS` registry, allowing dynamic instantiation based on configuration files. This design enables users to easily switch between different dataset types in their experiments.

```python
@DATASETS.register_module()
class CocoDataset(BaseDetDataset):
    """Dataset for COCO."""
    # Implementation details...
```

Sources: [mmdet/datasets/coco.py:13-14](), [mmdet/datasets/voc.py:6-7](), [mmdet/datasets/lvis.py:12-13]()

## Standard Dataset Format

All datasets in MMDetection are converted to a standardized internal format, which consists of a list of dictionaries. Each dictionary represents one image and its annotations:

```mermaid
graph TD
    subgraph "Standardized Data Format"
        DataInfo["data_info dictionary"]
        ImgInfo["Image Information<br>- img_path<br>- img_id<br>- height<br>- width"]
        Instances["Instances List"]
        Instance["Instance<br>- bbox [x1,y1,x2,y2]<br>- bbox_label<br>- ignore_flag<br>- mask (optional)"]
        
        DataInfo --> ImgInfo
        DataInfo --> Instances
        Instances --> Instance
        Instances --> |"Multiple instances"| Instance
    end
```

Sources: [mmdet/datasets/coco.py:102-164](), [mmdet/datasets/xml_style.py:74-112]()

## Supported Dataset Types

MMDetection supports several common dataset formats out of the box:

### COCO Format Datasets

The `CocoDataset` class handles the COCO annotation format, which uses JSON files to store annotations.

```python
# COCO dataset example
{
    'img_path': 'data/coco/train2017/000000000001.jpg',
    'img_id': 1,
    'height': 480,
    'width': 640,
    'instances': [
        {'bbox': [10, 20, 100, 200], 'bbox_label': 0, 'ignore_flag': 0},
        # More instances...
    ]
}
```

Several datasets inherit from `CocoDataset`:
- COCO Detection
- COCO Panoptic
- LVIS (Large Vocabulary Instance Segmentation)
- Cityscapes (when converted to COCO format)

Sources: [mmdet/datasets/coco.py:13-201](), [mmdet/datasets/lvis.py:12-341](), [mmdet/datasets/cityscapes.py:9-61]()

### XML Format Datasets

The `XMLDataset` class handles datasets with XML annotation files, like Pascal VOC.

```python
# XML dataset example
{
    'img_path': 'data/VOCdevkit/VOC2007/JPEGImages/000001.jpg',
    'img_id': '000001',
    'height': 500,
    'width': 353,
    'instances': [
        {'bbox': [48, 240, 195, 371], 'bbox_label': 11, 'ignore_flag': 0},
        # More instances...
    ]
}
```

Datasets that inherit from `XMLDataset`:
- Pascal VOC
- WIDER Face

Sources: [mmdet/datasets/xml_style.py:13-186](), [mmdet/datasets/voc.py:6-31](), [mmdet/datasets/wider_face.py:14-90]()

## Dataset Wrappers

MMDetection provides dataset wrapper classes to extend functionality:

### ConcatDataset

`ConcatDataset` combines multiple datasets into a single dataset, allowing training on multiple datasets simultaneously.

### MultiImageMixDataset

`MultiImageMixDataset` supports advanced data augmentation techniques that involve mixing multiple images, such as Mosaic and MixUp.

```mermaid
flowchart TD
    Dataset1["Dataset 1"]
    Dataset2["Dataset 2"]
    Dataset3["Dataset 3"]
    ConcatDataset["ConcatDataset"]
    MultiImageMixDataset["MultiImageMixDataset"]
    MixAug["Mixing Augmentations<br>(Mosaic, MixUp)"]
    
    Dataset1 --> ConcatDataset
    Dataset2 --> ConcatDataset
    Dataset3 --> ConcatDataset
    
    Dataset1 --> MultiImageMixDataset
    MultiImageMixDataset --> MixAug
    MixAug --> |"Mixed Images"| Model["Model Training"]
    ConcatDataset --> |"Combined Data"| Model
```

Sources: [mmdet/datasets/dataset_wrappers.py:13-171](), [mmdet/datasets/dataset_wrappers.py:174-260]()

## Data Processing Pipeline

The dataset system integrates with MMDetection's transformation pipeline for data preprocessing:

```mermaid
flowchart LR
    subgraph "Dataset"
        Raw["Raw Annotations"]
        StandardFormat["Standardized Data Format"]
    end
    
    subgraph "Transform Pipeline"
        Loading["Loading Transforms<br>- LoadImageFromFile<br>- LoadAnnotations"]
        Augmentation["Augmentation Transforms<br>- Resize<br>- RandomFlip<br>- etc."]
        Formatting["Formatting Transforms<br>- PackDetInputs"]
    end
    
    subgraph "Model"
        DetDataSample["DetDataSample"]
        Network["Network Forward"]
    end
    
    Raw --> |"parse_data_info()"| StandardFormat
    StandardFormat --> Loading
    Loading --> Augmentation
    Augmentation --> Formatting
    Formatting --> DetDataSample
    DetDataSample --> Network
```

Sources: [mmdet/datasets/utils.py:9-48]()

## Dataset Metadata

Each dataset in MMDetection defines its metadata in a `METAINFO` attribute, which includes:

1. **classes**: List of class names
2. **palette**: Color palette for visualization
3. **Other dataset-specific information**

Example from `VOCDataset`:

```python
METAINFO = {
    'classes': (
        'aeroplane', 'bicycle', 'bird', 'boat', 'bottle', 'bus', 'car',
        'cat', 'chair', 'cow', 'diningtable', 'dog', 'horse', 'motorbike',
        'person', 'pottedplant', 'sheep', 'sofa', 'train', 'tvmonitor'
    ),
    'palette': [(106, 0, 228), (119, 11, 32), ...] # Color values for visualization
}
```

Sources: [mmdet/datasets/voc.py:10-21](), [mmdet/datasets/coco.py:17-54](), [mmdet/datasets/lvis.py:16-271]()

## Filter Mechanism

Datasets in MMDetection include a filtering mechanism to exclude certain samples based on configurable criteria:

1. **Empty GT Filter**: Skip images without annotations
2. **Size Filter**: Skip images smaller than a minimum size
3. **Custom Filters**: Dataset-specific filters (e.g., crowd annotations)

The filtering logic is implemented in the `filter_data` method of each dataset class.

Sources: [mmdet/datasets/coco.py:166-201](), [mmdet/datasets/xml_style.py:163-186](), [mmdet/datasets/cityscapes.py:22-61]()

## Conclusion

The dataset system in MMDetection provides a flexible and extensible framework for working with various object detection datasets. Its modular design allows for easy integration of new datasets while maintaining a consistent interface for the rest of the framework. The standardized data format ensures compatibility with the transformation pipeline and model training process.

---

# Page: Dataset Registry

# Dataset Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [MANIFEST.in](MANIFEST.in)
- [configs/lvis/README.md](configs/lvis/README.md)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)

</details>



The Dataset Registry is a central component of MMDetection's architecture that manages all available dataset classes and enables dynamic dataset construction from configuration files. This system allows users to easily select, customize, and extend datasets for object detection tasks.

This document explains how the dataset registry works, the available registered datasets, and how to use or extend them. For information about dataset preparation, see [Dataset Preparation](#5.3).

## Registry System Overview

The dataset registry in MMDetection follows the same pattern as other registries in the MMDetection framework, using the `Registry` class from MMEngine. Datasets are registered with the `DATASETS` registry, which allows them to be instantiated dynamically from configuration files.

```mermaid
flowchart TD
    subgraph "Dataset Registry System"
        DATASETS["DATASETS Registry"]
        BaseDetDataset["BaseDetDataset"]
        XMLDataset["XMLDataset"]
        CocoDataset["CocoDataset"]
        VOCDataset["VOCDataset"]
        LVISDataset["LVISDataset"]
        OtherDatasets["Other Datasets..."]
        WrapperDatasets["Dataset Wrappers"]
        
        DATASETS --> BaseDetDataset
        BaseDetDataset --> CocoDataset
        BaseDetDataset --> XMLDataset
        XMLDataset --> VOCDataset
        CocoDataset --> LVISDataset
        CocoDataset --> CityscapesDataset
        BaseDetDataset --> OtherDatasets
        DATASETS --> WrapperDatasets
    end
    
    subgraph "Usage"
        ConfigFile["Config File"]
        DATASETS_build["DATASETS.build()"]
        DatasetInstance["Dataset Instance"]
        
        ConfigFile --> DATASETS_build
        DATASETS_build --> DatasetInstance
    end
```

Sources: [mmdet/datasets/__init__.py:1-53](), [mmdet/datasets/coco.py:8-13](), [mmdet/datasets/xml_style.py:9-14](), [mmdet/datasets/voc.py:2-7]()

## Dataset Hierarchy

MMDetection provides a rich hierarchy of dataset classes, with `BaseDetDataset` as the root class for all object detection datasets. Different dataset formats have their own implementation classes that inherit from the base class:

```mermaid
classDiagram
    class DATASETS {
        <<Registry>>
        +build()
    }
    
    class BaseDetDataset {
        +METAINFO
        +load_data_list()
        +parse_data_info()
        +filter_data()
        +prepare_data()
    }
    
    class XMLDataset {
        +METAINFO
        +load_data_list()
        +parse_data_info()
        +_parse_instance_info()
    }
    
    class CocoDataset {
        +METAINFO
        +COCOAPI
        +ANN_ID_UNIQUE
        +load_data_list()
        +parse_data_info()
        +filter_data()
    }
    
    class VOCDataset {
        +METAINFO
    }
    
    class LVISV05Dataset {
        +METAINFO
        +load_data_list()
    }
    
    class LVISV1Dataset {
        +METAINFO
    }
    
    class CityscapesDataset {
        +METAINFO
        +filter_data()
    }
    
    DATASETS --> BaseDetDataset : registers
    BaseDetDataset <|-- XMLDataset : inherits
    BaseDetDataset <|-- CocoDataset : inherits
    XMLDataset <|-- VOCDataset : inherits
    CocoDataset <|-- LVISV05Dataset : inherits
    LVISV05Dataset <|-- LVISV1Dataset : inherits
    CocoDataset <|-- CityscapesDataset : inherits
```

Sources: [mmdet/datasets/coco.py:13-201](), [mmdet/datasets/xml_style.py:13-186](), [mmdet/datasets/voc.py:6-31](), [mmdet/datasets/lvis.py:12-333](), [mmdet/datasets/cityscapes.py:11-61]()

## Registered Datasets

MMDetection has a variety of registered datasets available for different object detection tasks. Here's a table of the main datasets:

| Dataset Class | Description | Annotation Format | Purpose |
|--------------|-------------|-------------------|---------|
| `CocoDataset` | COCO dataset | COCO JSON | General object detection |
| `VOCDataset` | Pascal VOC dataset | XML annotations | General object detection |
| `CityscapesDataset` | Cityscapes dataset | COCO JSON (converted) | Autonomous driving |
| `LVISV05Dataset` / `LVISV1Dataset` | Large Vocabulary Instance Segmentation | COCO-like JSON | Instance segmentation with many classes |
| `WIDERFaceDataset` | WIDER Face dataset | XML annotations | Face detection |
| `MultiImageMixDataset` | Dataset wrapper for mixed data augmentation | Various | Data augmentation |
| `ConcatDataset` | Dataset wrapper to concatenate multiple datasets | Various | Combined datasets |

Sources: [mmdet/datasets/__init__.py:1-53](), [mmdet/datasets/coco.py:13-14](), [mmdet/datasets/voc.py:6-7](), [mmdet/datasets/lvis.py:12-334](), [mmdet/datasets/cityscapes.py:11-12](), [mmdet/datasets/wider_face.py:14-15](), [mmdet/datasets/dataset_wrappers.py:13-14](), [mmdet/datasets/dataset_wrappers.py:174-175]()

## Dataset Registration

All datasets in MMDetection are registered to the `DATASETS` registry using the `@DATASETS.register_module()` decorator. This allows for dynamic dataset creation from configuration files.

Here's an example of how a dataset is registered:

```python
from mmdet.registry import DATASETS
from .base_det_dataset import BaseDetDataset

@DATASETS.register_module()
class CocoDataset(BaseDetDataset):
    """Dataset for COCO."""
    
    METAINFO = {
        'classes': ('person', 'bicycle', 'car', ...), 
        'palette': [(220, 20, 60), (119, 11, 32), ...]
    }
    
    # Implementation of dataset methods
    ...
```

Sources: [mmdet/datasets/coco.py:8-54](), [mmdet/datasets/voc.py:2-22](), [mmdet/datasets/lvis.py:8-13]()

## Dataset Configuration and Building

Datasets are typically built from configuration files. The configuration specifies the dataset type, paths, and any preprocessing or transformations to apply. Here's a simplified example of a dataset configuration:

```python
dataset_cfg = dict(
    type='CocoDataset',
    data_root='data/coco/',
    ann_file='annotations/instances_train2017.json',
    data_prefix=dict(img='train2017/'),
    filter_cfg=dict(filter_empty_gt=True, min_size=32),
    pipeline=[
        dict(type='LoadImageFromFile'),
        dict(type='LoadAnnotations', with_bbox=True),
        # ... other transformations
    ]
)

# The dataset is built using the DATASETS registry
from mmdet.registry import DATASETS
dataset = DATASETS.build(dataset_cfg)
```

The build process converts the dictionary configuration into an actual dataset instance using the registered dataset class.

Sources: [mmdet/datasets/coco.py:59-100](), [mmdet/datasets/utils.py:9-48]()

## Dataset Wrappers

MMDetection provides two main dataset wrapper classes that can be applied to any registered dataset:

### MultiImageMixDataset

This wrapper supports training on multiple images mixed data augmentation like mosaic and mixup. It's useful for data augmentation strategies that involve multiple images.

```python
multi_image_mix_dataset_cfg = dict(
    type='MultiImageMixDataset',
    dataset=dict(
        type='CocoDataset',
        # ... dataset configurations
    ),
    pipeline=[
        # ... transformations including multi-image operations
    ]
)
```

### ConcatDataset

This wrapper concatenates multiple datasets into a single dataset. Useful when you want to train on multiple datasets at once.

```python
concat_dataset_cfg = dict(
    type='ConcatDataset',
    datasets=[
        dict(type='CocoDataset', ...),
        dict(type='VOCDataset', ...)
    ]
)
```

Sources: [mmdet/datasets/dataset_wrappers.py:13-171](), [mmdet/datasets/dataset_wrappers.py:174-260]()

## Key Dataset Methods

All dataset classes derived from `BaseDetDataset` implement several key methods that are essential for dataset operation:

1. **`load_data_list()`**: Loads annotations from files and returns a list of data information dictionaries.
2. **`parse_data_info()`**: Parses raw annotation data into a standard format.
3. **`filter_data()`**: Filters annotations based on criteria (e.g., removing empty ground truth boxes).
4. **`prepare_data()`**: Prepares the data for model training/inference by applying transformations.

```mermaid
sequenceDiagram
    participant C as Config
    participant R as DATASETS Registry
    participant D as Dataset Instance
    participant P as Pipeline Transforms
    
    C->>R: DATASETS.build(config)
    R->>D: Create dataset instance
    D->>D: load_data_list()
    D->>D: parse_data_info()
    D->>D: filter_data()
    
    Note over D: Dataset is initialized
    
    D->>P: Apply transforms
    P->>D: Return processed data
    D->>D: prepare_data()
    D->>R: Return processed batch
```

Sources: [mmdet/datasets/coco.py:59-100](), [mmdet/datasets/coco.py:102-164](), [mmdet/datasets/coco.py:166-201](), [mmdet/datasets/xml_style.py:37-64](), [mmdet/datasets/xml_style.py:74-112](), [mmdet/datasets/xml_style.py:163-186]()

## Dataset METAINFO

Each dataset class defines a `METAINFO` class variable that provides essential metadata about the dataset, particularly the class names and color palette for visualization. For example:

```python
# From CocoDataset
METAINFO = {
    'classes': ('person', 'bicycle', 'car', ...), 
    'palette': [(220, 20, 60), (119, 11, 32), ...]
}

# From VOCDataset
METAINFO = {
    'classes': ('aeroplane', 'bicycle', 'bird', ...),
    'palette': [(106, 0, 228), (119, 11, 32), ...]
}
```

This metadata is used throughout the framework for tasks like visualization and model output interpretation.

Sources: [mmdet/datasets/coco.py:17-54](), [mmdet/datasets/voc.py:10-21](), [mmdet/datasets/cityscapes.py:15-19](), [mmdet/datasets/lvis.py:16-270]()

## Dataset Filtering

Datasets often include a `filter_data()` method that can filter out unwanted samples based on criteria specified in the configuration. Common filtering options include:

1. **`filter_empty_gt`**: Remove images with no ground truth annotations
2. **`min_size`**: Filter out images with small dimensions
3. **Class-based filtering**: Keep only images with specific classes

```python
# Example configuration with filtering
dataset_cfg = dict(
    type='CocoDataset',
    # ...
    filter_cfg=dict(
        filter_empty_gt=True, 
        min_size=32
    ),
    # ...
)
```

Sources: [mmdet/datasets/coco.py:166-201](), [mmdet/datasets/xml_style.py:163-186](), [mmdet/datasets/cityscapes.py:22-61]()

## Utility Functions

MMDetection provides utility functions to work with datasets, such as `get_loading_pipeline()` which extracts only loading-related transformations from a pipeline configuration. This is useful for certain operations that require only data loading without all the augmentations.

```python
from mmdet.datasets.utils import get_loading_pipeline

# Extract only loading operations from a full pipeline
loading_pipeline = get_loading_pipeline(full_pipeline_cfg)
```

Sources: [mmdet/datasets/utils.py:9-48]()

## Creating Custom Datasets

To create a custom dataset, you need to:

1. Create a new dataset class that inherits from `BaseDetDataset` or an existing dataset class
2. Register it with the `@DATASETS.register_module()` decorator
3. Implement required methods like `load_data_list()` and `parse_data_info()`
4. Optionally, define the `METAINFO` class variable with class names and palette

Here's a simplified example:

```python
from mmdet.registry import DATASETS
from .base_det_dataset import BaseDetDataset

@DATASETS.register_module()
class MyCustomDataset(BaseDetDataset):
    METAINFO = {
        'classes': ('class1', 'class2', 'class3'),
        'palette': [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
    }
    
    def load_data_list(self):
        # Load your annotations and convert to a list of data information
        data_list = []
        # ...
        return data_list
        
    def parse_data_info(self, raw_data_info):
        # Parse raw annotations to the standard format
        data_info = {}
        # ...
        return data_info
```

Sources: [mmdet/datasets/coco.py:13-201](), [mmdet/datasets/xml_style.py:13-186](), [mmdet/datasets/wider_face.py:14-90]()

## Conclusion

The Dataset Registry in MMDetection provides a flexible and extensible system for working with various object detection datasets. By understanding how datasets are registered, configured, and used in MMDetection, you can effectively use existing datasets and create custom ones for your specific needs.

---

# Page: Data Transforms

# Data Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/lvis/README.md](configs/lvis/README.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/transforms/__init__.py](mmdet/datasets/transforms/__init__.py)
- [mmdet/datasets/transforms/formatting.py](mmdet/datasets/transforms/formatting.py)
- [mmdet/datasets/transforms/frame_sampling.py](mmdet/datasets/transforms/frame_sampling.py)
- [mmdet/datasets/transforms/loading.py](mmdet/datasets/transforms/loading.py)
- [mmdet/datasets/transforms/transforms.py](mmdet/datasets/transforms/transforms.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/test_time_augs/merge_augs.py](mmdet/models/test_time_augs/merge_augs.py)
- [mmdet/structures/det_data_sample.py](mmdet/structures/det_data_sample.py)
- [tests/test_datasets/test_transforms/test_formatting.py](tests/test_datasets/test_transforms/test_formatting.py)
- [tests/test_datasets/test_transforms/test_frame_sampling.py](tests/test_datasets/test_transforms/test_frame_sampling.py)
- [tests/test_datasets/test_transforms/test_loading.py](tests/test_datasets/test_transforms/test_loading.py)
- [tests/test_datasets/test_transforms/test_transforms.py](tests/test_datasets/test_transforms/test_transforms.py)
- [tests/test_structures/test_det_data_sample.py](tests/test_structures/test_det_data_sample.py)

</details>



This document explains the data transformation pipeline in MMDetection, which is responsible for processing images and annotations before they are fed to models for training or inference. For information about dataset preparation, see [Dataset Preparation](#5.3), and for understanding the high-level dataset system, see [Dataset Registry](#5.1).

## Overview

Data transforms in MMDetection convert raw image data and annotations into the standardized format required by detection models. These transforms handle operations like loading images and annotations, applying geometric transformations, performing data augmentation, and formatting data into tensors.

```mermaid
flowchart LR
    Input["Raw Data\n(Images & Annotations)"] --> Loading["Loading Transforms"]
    Loading --> Processing["Processing Transforms"]
    Processing --> Augmentation["Augmentation Transforms"]
    Augmentation --> Formatting["Formatting Transforms"]
    Formatting --> Output["Model-Ready Data\n(DetDataSample)"]
    
    subgraph "Data Transform Pipeline"
    Loading
    Processing
    Augmentation
    Formatting
    end
```

Sources: [mmdet/datasets/transforms/transforms.py](), [mmdet/datasets/transforms/loading.py]()), [mmdet/datasets/transforms/formatting.py]()

## Transform Registry and Pipeline

MMDetection uses a registry-based system for transforms, where all transform operations are registered to the `TRANSFORMS` registry. This allows for flexible pipeline construction through configuration files.

```mermaid
classDiagram
    class TRANSFORMS {
        +register_module()
        +build()
    }
    
    class BaseTransform {
        +transform()
        +__call__()
    }
    
    class LoadingTransforms {
        +LoadAnnotations
        +LoadImageFromFile
        +LoadPanopticAnnotations
    }
    
    class GeometricTransforms {
        +Resize
        +RandomFlip
        +RandomCrop
        +Pad
    }
    
    class AugmentationTransforms {
        +PhotoMetricDistortion
        +Expand
        +MinIoURandomCrop
        +Mosaic
        +MixUp
    }
    
    class FormattingTransforms {
        +PackDetInputs
        +ToTensor
        +ImageToTensor
    }
    
    BaseTransform <|-- LoadingTransforms
    BaseTransform <|-- GeometricTransforms
    BaseTransform <|-- AugmentationTransforms
    BaseTransform <|-- FormattingTransforms
    
    TRANSFORMS --> BaseTransform: builds
```

Sources: [mmdet/registry.py](), [mmdet/datasets/transforms/__init__.py:1-45]()

## Transform Categories

### 1. Loading Transforms

Loading transforms are responsible for loading images and annotations from disk or memory.

#### Key Loading Transforms:

- **LoadImageFromFile**: Loads an image from a file path
- **LoadAnnotations**: Loads bounding boxes, segmentation masks, and semantic segmentation maps
- **LoadPanopticAnnotations**: Loads panoptic segmentation annotations
- **LoadMultiChannelImageFromFiles**: Loads multi-channel images

Example of how `LoadAnnotations` works:

```mermaid
flowchart TD
    Input["Input Dict: img_path, instances, seg_map_path"] --> Load["`LoadAnnotations`"]
    
    subgraph "Transform Operations"
    Load --> LoadBboxes["_load_bboxes()"]
    Load --> LoadLabels["_load_labels()"]
    Load --> LoadMasks["_load_masks()"]
    Load --> LoadSeg["_load_seg_map()"]
    end
    
    LoadBboxes --> Boxes["gt_bboxes: BaseBoxes"]
    LoadLabels --> Labels["gt_bboxes_labels: np.ndarray"]
    LoadMasks --> Masks["gt_masks: BitmapMasks/PolygonMasks"]
    LoadSeg --> SegMap["gt_seg_map: np.ndarray"]
    
    Boxes --> Output["Output Dict"]
    Labels --> Output
    Masks --> Output
    SegMap --> Output
```

Sources: [mmdet/datasets/transforms/loading.py:153-462](), [mmdet/datasets/utils.py:1-49]()

### 2. Geometric Transforms

Geometric transforms modify the spatial properties of images and annotations, such as size, orientation, and position.

#### Key Geometric Transforms:

- **Resize**: Resizes images and corresponding annotations
- **RandomFlip**: Randomly flips images and annotations horizontally or vertically
- **RandomCrop**: Randomly crops a patch from images and annotations
- **Pad**: Pads images and annotations to a specified size

Example of `Resize` transform:

```mermaid
flowchart TD
    Input["Input Dict: img, gt_bboxes, gt_masks"] --> Resize["Resize"]
    
    subgraph "Resize Operations"
    Resize --> ResizeImg["_resize_img()"]
    Resize --> ResizeBboxes["_resize_bboxes()"]
    Resize --> ResizeMasks["_resize_masks()"]
    Resize --> ResizeSeg["_resize_seg()"]
    Resize --> RecordMatrix["_record_homography_matrix()"]
    end
    
    ResizeImg --> ImgOut["img: resized image"]
    ResizeBboxes --> BboxOut["gt_bboxes: rescaled boxes"]
    ResizeMasks --> MaskOut["gt_masks: rescaled masks"]
    ResizeSeg --> SegOut["gt_seg_map: rescaled segmentation"]
    RecordMatrix --> MatrixOut["homography_matrix: for geometric tracking"]
    
    ImgOut --> Output["Output Dict"]
    BboxOut --> Output
    MaskOut --> Output
    SegOut --> Output
    MatrixOut --> Output
```

Sources: [mmdet/datasets/transforms/transforms.py:133-246]()

### 3. Augmentation Transforms

Augmentation transforms add variety to the training data by applying various perturbations, helping models generalize better.

#### Key Augmentation Transforms:

- **PhotoMetricDistortion**: Applies color distortions like brightness and contrast
- **Expand**: Expands the image by placing it on a larger canvas
- **MinIoURandomCrop**: Randomly crops with minimum IoU requirements for bboxes
- **MixUp**: Mixes two images and their annotations
- **Mosaic**: Combines four images into one
- **RandomShift**: Randomly shifts images and bounding boxes

Example of data augmentation flow:

```mermaid
flowchart LR
    Input["Input Image\n& Annotations"] --> PhotoDist["PhotoMetricDistortion"]
    PhotoDist --> RandomFlip["RandomFlip"]
    RandomFlip --> RandomCrop["RandomCrop"]
    RandomCrop --> Others["Other Augmentations..."]
    Others --> Output["Augmented Data"]
    
    subgraph "Optional Advanced Augmentations"
    Mosaic["Mosaic\n(4 images)"]
    MixUp["MixUp\n(2 images)"]
    CopyPaste["Copy-Paste\n(instance-level)"]
    end
    
    Input --> Mosaic --> MixUp --> CopyPaste --> Output
```

Sources: [mmdet/datasets/transforms/transforms.py:247-702]()

### 4. Formatting Transforms

Formatting transforms convert the processed data into the format required by models.

#### Key Formatting Transforms:

- **PackDetInputs**: Packs processed data into a `DetDataSample` object
- **ToTensor**: Converts numpy arrays to PyTorch tensors
- **ImageToTensor**: Converts image arrays to tensors with channel first
- **Transpose**: Transposes arrays according to specified dimensions

The `PackDetInputs` transform is particularly important as it structures all the data into the `DetDataSample` format:

```mermaid
flowchart TD
    Input["Processed Dict:\nimg, gt_bboxes, gt_masks, etc."] --> PackDetInputs["PackDetInputs"]
    
    PackDetInputs --> ConvertImg["Convert img to Tensor"]
    PackDetInputs --> ProcessInstance["Process instance data"]
    PackDetInputs --> ProcessSegMap["Process segmentation maps"]
    PackDetInputs --> ProcessMeta["Collect meta information"]
    
    ConvertImg --> Inputs["inputs: Tensor"]
    ProcessInstance --> GtInstances["gt_instances: InstanceData"]
    ProcessInstance --> IgnoredInstances["ignored_instances: InstanceData"]
    ProcessSegMap --> GtSemSeg["gt_sem_seg: PixelData"]
    ProcessMeta --> MetaInfo["metainfo: Dict"]
    
    Inputs --> DataSample["DetDataSample"]
    GtInstances --> DataSample
    IgnoredInstances --> DataSample
    GtSemSeg --> DataSample
    MetaInfo --> DataSample
    
    DataSample --> Output["Output:\n{inputs: Tensor, data_samples: DetDataSample}"]
```

Sources: [mmdet/datasets/transforms/formatting.py:15-146](), [mmdet/structures/det_data_sample.py:1-160]()

## Transform Pipeline Configuration

Transforms are typically configured as a list in the dataset config, where each transform is applied sequentially. Here's an example of a typical transform pipeline:

```
train_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(type='LoadAnnotations', with_bbox=True, with_mask=True),
    dict(type='Resize', scale=(1333, 800), keep_ratio=True),
    dict(type='RandomFlip', prob=0.5),
    dict(type='PackDetInputs')
]
```

The pipeline is constructed at runtime, with each transform being instantiated from its configuration dictionary. The output of each transform becomes the input to the next one.

Sources: [mmdet/datasets/utils.py:9-48]()

## Data Structures

Understanding the data structures that flow through the transform pipeline is important:

### Input Structure
Raw annotations are typically structured as:
```
{
    'img_path': 'path/to/image.jpg',
    'height': 800,
    'width': 1200,
    'instances': [
        {
            'bbox': [x1, y1, x2, y2],
            'bbox_label': class_id,
            'mask': [[polygon points] or RLE],
            'ignore_flag': 0 or 1
        },
        ...
    ],
    'seg_map_path': 'path/to/segmentation.png'
}
```

### Output Structure
After transformation, data is structured as:
```
{
    'inputs': Tensor,  # Image tensor
    'data_samples': DetDataSample  # Contains gt_instances, gt_sem_seg, etc.
}
```

The `DetDataSample` contains:
- `gt_instances`: Bounding boxes, labels, and masks for objects
- `gt_sem_seg`: Semantic segmentation maps
- `metainfo`: Image metadata like shape, scale factor, etc.

Sources: [mmdet/datasets/transforms/formatting.py:15-146](), [mmdet/datasets/transforms/loading.py:155-191]()

## Special Transform Types

### Multi-Image Transforms

Some transforms operate on multiple images simultaneously:

- **Mosaic**: Combines four images into one
- **MixUp**: Blends two images and their annotations
- **CopyPaste**: Pastes instances from one image onto another

These transforms use `MultiImageMixDataset` wrapper to handle the cross-image operations.

Sources: [mmdet/datasets/dataset_wrappers.py:13-172]()

### Test-Time Transforms

During testing, a simpler transform pipeline is typically used, focusing on preparing the data for inference without augmentations:

```
test_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(type='Resize', scale=(1333, 800), keep_ratio=True),
    dict(type='LoadAnnotations', with_bbox=True, with_mask=True),
    dict(
        type='PackDetInputs',
        meta_keys=('img_id', 'img_path', 'ori_shape', 'img_shape', 'scale_factor')
    )
]
```

## Custom Transforms

Creating custom transforms involves:

1. Inheriting from `BaseTransform`
2. Implementing the `transform` method
3. Registering the transform with `@TRANSFORMS.register_module()`

Example structure for a custom transform:

```python
from mmcv.transforms import BaseTransform
from mmdet.registry import TRANSFORMS

@TRANSFORMS.register_module()
class MyCustomTransform(BaseTransform):
    def __init__(self, param1=default1, param2=default2):
        self.param1 = param1
        self.param2 = param2
        
    def transform(self, results):
        # Perform transformation on results
        # ...
        return results
```

## Conclusion

The data transform system in MMDetection is a flexible and powerful pipeline for processing detection datasets. It handles all aspects of data preparation, from loading to formatting, allowing models to receive consistently formatted inputs regardless of the source dataset.

The transformation pipeline is highly configurable through config files, enabling users to customize the data processing for their specific needs, whether for training, validation, or inference.

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [.pre-commit-config-zh-cn.yaml](.pre-commit-config-zh-cn.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [configs/hrnet/metafile.yml](configs/hrnet/metafile.yml)
- [configs/lvis/README.md](configs/lvis/README.md)
- [configs/panoptic_fpn/README.md](configs/panoptic_fpn/README.md)
- [configs/panoptic_fpn/metafile.yml](configs/panoptic_fpn/metafile.yml)
- [configs/res2net/metafile.yml](configs/res2net/metafile.yml)
- [configs/resnest/metafile.yml](configs/resnest/metafile.yml)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docker/serve/config.properties](docker/serve/config.properties)
- [docker/serve/entrypoint.sh](docker/serve/entrypoint.sh)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/datasets/__init__.py](mmdet/datasets/__init__.py)
- [mmdet/datasets/cityscapes.py](mmdet/datasets/cityscapes.py)
- [mmdet/datasets/coco.py](mmdet/datasets/coco.py)
- [mmdet/datasets/dataset_wrappers.py](mmdet/datasets/dataset_wrappers.py)
- [mmdet/datasets/lvis.py](mmdet/datasets/lvis.py)
- [mmdet/datasets/utils.py](mmdet/datasets/utils.py)
- [mmdet/datasets/voc.py](mmdet/datasets/voc.py)
- [mmdet/datasets/wider_face.py](mmdet/datasets/wider_face.py)
- [mmdet/datasets/xml_style.py](mmdet/datasets/xml_style.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [setup.cfg](setup.cfg)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/dataset_converters/images2coco.py](tools/dataset_converters/images2coco.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)

</details>



This page provides detailed instructions on how to prepare and organize datasets for use in MMDetection. It covers supported dataset formats, directory structures, download procedures, and dataset conversion tools.

## Overview

MMDetection supports numerous public datasets including COCO, Pascal VOC, Cityscapes, LVIS, and many more. This guide will help you set up these datasets properly so they can be seamlessly used with the detection models in MMDetection.

```mermaid
flowchart LR
    subgraph "Dataset Preparation Pipeline"
        direction LR
        A["Raw Dataset\n Download"] --> B["Dataset\n Extraction"]
        B --> C["Format\n Conversion"]
        C --> D["Directory\n Organization"]
        D --> E["Dataset\n Registration"]
    end
    
    E --> F["MMDetection\n Training/Testing"]
```

Sources: [docs/en/user_guides/dataset_prepare.md:1-14]()`

## Basic Directory Structure

MMDetection expects datasets to be organized in a specific directory structure. The standard practice is to place the datasets in a folder outside the MMDetection project and create a symbolic link to the `data` directory in the MMDetection root.

```mermaid
flowchart TD
    subgraph "MMDetection Directory Structure"
        direction TB
        mmdetection["mmdetection"] --> mmdet["mmdet/"]
        mmdetection --> tools["tools/"]
        mmdetection --> configs["configs/"]
        mmdetection --> data["data/"]
        data --> coco["coco/"]
        data --> VOCdevkit["VOCdevkit/"]
        data --> cityscapes["cityscapes/"]
        
        coco --> annotations["annotations/"]
        coco --> train2017["train2017/"]
        coco --> val2017["val2017/"]
        coco --> test2017["test2017/"]
        
        VOCdevkit --> VOC2007["VOC2007/"]
        VOCdevkit --> VOC2012["VOC2012/"]
        
        cityscapes --> lefImg8bit["leftImg8bit/"]
        cityscapes --> gtFine["gtFine/"]
        cityscapes --> cityscapes_annotations["annotations/"]
    end
```

Sources: [docs/en/user_guides/dataset_prepare.md:16-38]()

## Supported Datasets and Preparation Steps

### COCO Dataset

The COCO dataset is one of the most widely used datasets for object detection, instance segmentation, and panoptic segmentation tasks.

#### Basic COCO

1. Download the COCO2017 dataset:
```shell
python tools/misc/download_dataset.py --dataset-name coco2017
```

2. Extract the files to maintain the following structure:
```
mmdetection
├── data
│   ├── coco
│   │   ├── annotations
│   │   │   ├── instance_train2017.json
│   │   │   ├── instance_val2017.json
│   │   │   ├── ...
│   │   ├── train2017
│   │   │   ├── 000000000001.jpg
│   │   │   ├── ...
│   │   ├── val2017
│   │   ├── test2017
```

#### Additional COCO Datasets

For some advanced models like HTC, DetectoRS, and SCNet, you'll need additional COCO-stuff data:

```shell
# Download COCO-stuff
wget http://calvin.inf.ed.ac.uk/wp-content/uploads/data/cocostuffdataset/stuffthingmaps_trainval2017.zip
unzip stuffthingmaps_trainval2017.zip -d data/coco/
```

For panoptic segmentation models, download the panoptic annotations:

```shell
wget http://images.cocodataset.org/annotations/panoptic_annotations_trainval2017.zip
unzip panoptic_annotations_trainval2017.zip -d data/coco/
```

Sources: [docs/en/user_guides/dataset_prepare.md:1-67](), [mmdet/datasets/coco.py:1-201]()

### Pascal VOC Dataset

Pascal VOC is another commonly used dataset for object detection tasks.

1. Download the VOC2007 and VOC2012 datasets:
```shell
python tools/misc/download_dataset.py --dataset-name voc2007
python tools/misc/download_dataset.py --dataset-name voc2012
```

2. Extract the datasets to maintain the following structure:
```
mmdetection
├── data
│   ├── VOCdevkit
│   │   ├── VOC2007
│   │   │   ├── Annotations
│   │   │   ├── ImageSets
│   │   │   ├── JPEGImages
│   │   ├── VOC2012
│   │   │   ├── Annotations
│   │   │   ├── ImageSets
│   │   │   ├── JPEGImages
```

Pascal VOC uses XML annotation files, which MMDetection parses through the `XMLDataset` class.

Sources: [docs/en/user_guides/dataset_prepare.md:38-39](), [mmdet/datasets/xml_style.py:1-186](), [mmdet/datasets/voc.py:1-31]()

### Cityscapes Dataset

Cityscapes is a dataset for semantic urban scene understanding.

1. Download the Cityscapes dataset from the [official website](https://www.cityscapes-dataset.com/).

2. Extract to maintain the following structure:
```
mmdetection
├── data
│   ├── cityscapes
│   │   ├── leftImg8bit
│   │   │   ├── train
│   │   │   ├── val
│   │   ├── gtFine
│   │   │   ├── train
│   │   │   ├── val
```

3. Convert Cityscapes annotations to COCO format:
```shell
pip install cityscapesscripts

python tools/dataset_converters/cityscapes.py \
    ./data/cityscapes \
    --nproc 8 \
    --out-dir ./data/cityscapes/annotations
```

This generates COCO-style annotation files in the annotations directory.

Sources: [docs/en/user_guides/dataset_prepare.md:67-78](), [mmdet/datasets/cityscapes.py:1-62]()

### LVIS Dataset

LVIS (Large Vocabulary Instance Segmentation) is a dataset for instance segmentation with over 1000 object categories.

1. Download the LVIS dataset:
```shell
python tools/misc/download_dataset.py --dataset-name lvis
```

2. Install the LVIS API:
```shell
pip install git+https://github.com/lvis-dataset/lvis-api.git
```

LVIS uses the same images as COCO but with different annotations. Ensure your directory structure is set up as:

```
mmdetection
├── data
│   ├── coco
│   │   ├── annotations
│   │   │   ├── lvis_v0.5_train.json
│   │   │   ├── lvis_v0.5_val.json
│   │   │   ├── lvis_v1_train.json
│   │   │   ├── lvis_v1_val.json
│   │   ├── train2017
│   │   ├── val2017
```

Sources: [configs/lvis/README.md:1-57](), [mmdet/datasets/lvis.py:1-328]()

## Dataset Classes and Relationships

MMDetection uses a flexible and extensible dataset system that allows for easy addition of new datasets. Here's a visual representation of the dataset class hierarchy:

```mermaid
classDiagram
    class BaseDetDataset {
        +load_data_list()
        +parse_data_info()
        +filter_data()
    }
    class CocoDataset {
        +METAINFO
        +load_data_list()
        +parse_data_info()
        +filter_data()
    }
    class XMLDataset {
        +load_data_list()
        +parse_data_info()
        +_parse_instance_info()
    }
    class VOCDataset {
        +METAINFO
    }
    class CityscapesDataset {
        +METAINFO
        +filter_data()
    }
    class LVISV05Dataset {
        +METAINFO
        +load_data_list()
    }
    class LVISV1Dataset {
        +METAINFO
    }
    
    BaseDetDataset <|-- CocoDataset
    BaseDetDataset <|-- XMLDataset
    XMLDataset <|-- VOCDataset
    CocoDataset <|-- CityscapesDataset
    CocoDataset <|-- LVISV05Dataset
    LVISV05Dataset <|-- LVISV1Dataset
```

Additionally, MMDetection provides dataset wrappers to enhance functionality:

```mermaid
classDiagram
    class ConcatDataset {
        +get_dataset_source()
    }
    class MultiImageMixDataset {
        +__getitem__()
        +update_skip_type_keys()
    }
    
    ConcatDataset -- BaseDetDataset : Combines multiple
    MultiImageMixDataset -- BaseDetDataset : Applies data augmentation
```

Sources: [mmdet/datasets/__init__.py:1-53](), [mmdet/datasets/dataset_wrappers.py:1-261](), [mmdet/datasets/coco.py:1-201](), [mmdet/datasets/xml_style.py:1-186](), [mmdet/datasets/lvis.py:1-328]()

## Data Processing Pipeline

When using datasets in MMDetection, they go through a data processing pipeline that transforms raw data into the format required by models:

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        direction TB
        A["Raw Dataset"] --> B["Dataset Class\n(e.g., CocoDataset)"]
        B --> C["Data Loading\n(load_data_list)"]
        C --> D["Data Parsing\n(parse_data_info)"]
        D --> E["Data Filtering\n(filter_data)"]
        E --> F["Data Transforms\n(pipeline)"]
        F --> G["Model-Ready Data"]
    end
```

The data processing pipeline consists of:

1. **Loading**: Reading annotation files and image lists
2. **Parsing**: Converting annotations to a standardized format
3. **Filtering**: Removing invalid samples based on criteria
4. **Transformations**: Applying data augmentation and preprocessing operations

Sources: [mmdet/datasets/coco.py:59-100](), [mmdet/datasets/xml_style.py:37-64](), [mmdet/datasets/utils.py:1-48]()

## Dataset Download Tools

MMDetection provides tools to download commonly used datasets:

```shell
# Download COCO
python tools/misc/download_dataset.py --dataset-name coco2017

# Download VOC2007
python tools/misc/download_dataset.py --dataset-name voc2007

# Download VOC2012
python tools/misc/download_dataset.py --dataset-name voc2012

# Download LVIS
python tools/misc/download_dataset.py --dataset-name lvis
```

For users in China, datasets can also be downloaded from [OpenDataLab](https://opendatalab.com/?source=OpenMMLab%20GitHub) for better download speeds:

```bash
# Install OpenXLab CLI tools
pip install -U openxlab
# Log in to OpenXLab
openxlab login

# Download through MIM
pip install -U openmim
mim download mmdet --dataset voc2007
mim download mmdet --dataset voc2012
mim download mmdet --dataset coco2017
```

Sources: [docs/en/user_guides/dataset_prepare.md:446-452](), [docs/en/user_guides/dataset_prepare.md:284-309]()

## Dataset Conversion Tools

MMDetection provides tools to convert datasets to the required formats:

### Cityscapes to COCO
```shell
python tools/dataset_converters/cityscapes.py ${CITYSCAPES_PATH} \
    --nproc 8 \
    --out-dir ${OUT_DIR}
```

### Pascal VOC to COCO
```shell
python tools/dataset_converters/pascal_voc.py ${DEVKIT_PATH} \
    -o ${OUT_DIR}
```

### COCO Semantic Segmentation from Panoptic Annotations
```shell
python tools/dataset_converters/prepare_coco_semantic_annos_from_panoptic_annos.py data/coco
```

Sources: [docs/en/user_guides/dataset_prepare.md:430-436](), [docs/en/user_guides/dataset_prepare.md:156-183]()

## Custom Dataset Preparation

To use a custom dataset with MMDetection, you have two options:

1. **Convert to Supported Format**: Convert your custom dataset to COCO or VOC format, which is the easiest approach
2. **Create a Custom Dataset Class**: Extend the base classes to support your dataset format

For example, to convert images to COCO format:

```shell
python tools/dataset_converters/images2coco.py ${IMG_PATH} ${CLASSES} ${OUT}
```

Sources: [tools/dataset_converters/images2coco.py:1-26]()

## Working with Dataset Objects

To use dataset objects programmatically:

```python
from mmdet.datasets import CocoDataset

# Create a dataset instance
dataset = CocoDataset(
    ann_file='data/coco/annotations/instances_train2017.json',
    data_prefix=dict(img='data/coco/train2017/'),
    filter_cfg=dict(filter_empty_gt=True, min_size=32),
    pipeline=train_pipeline
)

# Get a sample
sample = dataset[0]
```

The sample will contain the image path, ground truth annotations, and metadata required for model training or evaluation.

Sources: [mmdet/datasets/coco.py:14-164]()

## Conclusion

Proper dataset preparation is crucial for training and evaluating object detection models effectively. MMDetection provides a comprehensive set of tools and utilities to download, convert, and prepare various datasets for your deep learning tasks.

For information on creating custom datasets, see the advanced guides on customizing datasets in the MMDetection documentation.

---

# Page: Training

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

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/large_image.jpg](demo/large_image.jpg)
- [demo/large_image_demo.py](demo/large_image_demo.py)
- [mmdet/models/losses/__init__.py](mmdet/models/losses/__init__.py)
- [mmdet/models/losses/accuracy.py](mmdet/models/losses/accuracy.py)
- [mmdet/models/losses/ae_loss.py](mmdet/models/losses/ae_loss.py)
- [mmdet/models/losses/balanced_l1_loss.py](mmdet/models/losses/balanced_l1_loss.py)
- [mmdet/models/losses/cross_entropy_loss.py](mmdet/models/losses/cross_entropy_loss.py)
- [mmdet/models/losses/eqlv2_loss.py](mmdet/models/losses/eqlv2_loss.py)
- [mmdet/models/losses/focal_loss.py](mmdet/models/losses/focal_loss.py)
- [mmdet/models/losses/gaussian_focal_loss.py](mmdet/models/losses/gaussian_focal_loss.py)
- [mmdet/models/losses/gfocal_loss.py](mmdet/models/losses/gfocal_loss.py)
- [mmdet/models/losses/ghm_loss.py](mmdet/models/losses/ghm_loss.py)
- [mmdet/models/losses/iou_loss.py](mmdet/models/losses/iou_loss.py)
- [mmdet/models/losses/kd_loss.py](mmdet/models/losses/kd_loss.py)
- [mmdet/models/losses/mse_loss.py](mmdet/models/losses/mse_loss.py)
- [mmdet/models/losses/seesaw_loss.py](mmdet/models/losses/seesaw_loss.py)
- [mmdet/models/losses/smooth_l1_loss.py](mmdet/models/losses/smooth_l1_loss.py)
- [mmdet/models/losses/utils.py](mmdet/models/losses/utils.py)
- [mmdet/models/losses/varifocal_loss.py](mmdet/models/losses/varifocal_loss.py)
- [mmdet/utils/__init__.py](mmdet/utils/__init__.py)
- [mmdet/utils/large_image.py](mmdet/utils/large_image.py)
- [mmdet/utils/misc.py](mmdet/utils/misc.py)
- [mmdet/utils/setup_env.py](mmdet/utils/setup_env.py)
- [tests/test_models/test_losses/test_loss.py](tests/test_models/test_losses/test_loss.py)
- [tests/test_utils/test_setup_env.py](tests/test_utils/test_setup_env.py)
- [tools/test.py](tools/test.py)
- [tools/train.py](tools/train.py)

</details>



This document describes the training pipeline in MMDetection, which refers to the end-to-end process of training object detection models. It covers the key components, workflow, and customization options in the training process. For information about inference and evaluation, see [Inference](#7) and for dataset preparation, see [Dataset Preparation](#5.3).

## Overview

The training pipeline in MMDetection is built on top of the MMEngine Runner system, which handles the training loop, evaluation, and logging. It provides a standardized way to train models with various detection architectures and datasets.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration File"]
        Runner["MMEngine Runner"]
        Dataset["Dataset Loading"]
        Model["Detection Model"]
        Optimizer["Optimizer"]
        Hooks["Training Hooks"]
        Loss["Loss Calculation"]
        
        Config --> Runner
        Runner --> |build| Model
        Runner --> |build| Dataset
        Runner --> |build| Optimizer
        Runner --> |build| Hooks
        
        Dataset --> |data batch| Model
        Model --> |forward| Loss
        Loss --> |backward| Optimizer
        Optimizer --> |update| Model
        Hooks --> |monitor| Runner
        
        Runner --> |save| Checkpoint["Model Checkpoint"]
    end
```

Sources:
- [tools/train.py:60-117]()
- [tools/test.py:66-146]()

## Training Entry Point

The main entry point for training in MMDetection is the `tools/train.py` script. This script loads the configuration, initializes necessary components, and starts the training process.

```mermaid
flowchart LR
    subgraph "Training Entry Process"
        CLI["Command Line Interface"]
        Config["Configuration Loading"]
        Build["Build Components"]
        Train["Start Training"]
        
        CLI --> |parse_args| Args["Command Arguments"]
        Args --> Config
        Config --> |setup environment| Build
        Build --> |initialize runner| Train
    end
```

Sources:
- [tools/train.py:13-59]()
- [tools/train.py:107-117]()

### Command Line Arguments

The training script supports various command line arguments to customize the training process:

| Argument | Description |
|----------|-------------|
| `config` | Path to the configuration file |
| `--work-dir` | Directory to save logs and models |
| `--resume` | Resume from a previous checkpoint |
| `--amp` | Enable automatic mixed precision training |
| `--auto-scale-lr` | Enable automatic scaling of learning rate |
| `--cfg-options` | Override settings in the config file |
| `--launcher` | Job launcher for distributed training |

Sources:
- [tools/train.py:13-57]()

## Training Configuration and Setup

Before training begins, MMDetection performs several setup steps:

1. **Loading the configuration**: The configuration file is loaded using `Config.fromfile()`
2. **Environment setup**: Cache limits, multi-processing settings, and device configuration
3. **Work directory setup**: Directory for saving logs, checkpoints, and results
4. **Optimizer configuration**: Setting up AMP and auto-scale learning rate if enabled
5. **Resume settings**: Configuring checkpoint loading for resuming training

Sources:
- [tools/train.py:67-105]()
- [mmdet/utils/setup_env.py:15-119]()

## Runner and Training Loop

MMDetection uses the MMEngine Runner to manage the training loop. The Runner handles:

1. Model building
2. Dataset and dataloader creation
3. Optimization process
4. Hook registration and execution
5. Logging and checkpoint saving

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction LR
        Init["Initialize Runner"]
        
        subgraph "Each Epoch"
            IterStart["Iteration Start"]
            DataLoad["Load Batch Data"]
            Forward["Model Forward"]
            LossCalc["Calculate Losses"]
            Backward["Backward and Optimize"]
            IterEnd["Iteration End"]
            
            IterStart --> DataLoad
            DataLoad --> Forward
            Forward --> LossCalc
            LossCalc --> Backward
            Backward --> IterEnd
            IterEnd --> |next iteration| IterStart
        end
        
        Init --> |"train()"| IterStart
        IterEnd --> |"epoch end hooks"| Validate["Validation"]
        Validate --> |"epoch end hooks"| SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> |"next epoch"| IterStart
    end
```

Sources:
- [tools/train.py:107-117]()

## Loss Functions in Training

Loss functions are a critical component of the training pipeline. MMDetection provides a comprehensive set of loss functions for object detection tasks.

### Loss Function Hierarchy

```mermaid
flowchart TD
    subgraph "Loss Function System"
        BaseLoss["Base Loss Mechanisms"]
        
        subgraph "Classification Losses"
            CE["CrossEntropyLoss"]
            FL["FocalLoss"]
            GHMC["GHMC Loss"]
            VFL["VarifocalLoss"]
            QFL["QualityFocalLoss"]
            SL["SeesawLoss"]
        end
        
        subgraph "Regression Losses"
            L1["L1Loss"]
            SL1["SmoothL1Loss"]
            IoU["IoULoss"]
            GIoU["GIoULoss"]
            DIoU["DIoULoss"]
            CIoU["CIoULoss"]
            BL1["BalancedL1Loss"]
        end
        
        BaseLoss --> |classification| CE
        BaseLoss --> |regression| SL1
        
        BaseLoss --> |weighted_loss decorator| Utils["Loss Utilities"]
        Utils --> |weight_reduce_loss| Reduction["Loss Reduction"]
    end
```

Sources:
- [mmdet/models/losses/__init__.py:1-42]()
- [mmdet/models/losses/utils.py:10-126]()
- [mmdet/models/losses/iou_loss.py:15-926]()
- [mmdet/models/losses/smooth_l1_loss.py:12-165]()
- [mmdet/models/losses/cross_entropy_loss.py:13-402]()
- [mmdet/models/losses/focal_loss.py:13-371]()

### Common Loss Functions

MMDetection includes various loss functions for different detection tasks:

1. **Classification Losses**:
   - Cross Entropy Loss: Standard classification loss
   - Focal Loss: For addressing class imbalance
   - Quality Focal Loss: Incorporating IoU information
   - Seesaw Loss: For long-tailed recognition

2. **Regression Losses**:
   - Smooth L1 Loss: Robust regression loss
   - IoU-based Losses: GIoU, DIoU, CIoU for better bounding box regression
   - Balanced L1 Loss: Balances easy and hard examples

Sources:
- [mmdet/models/losses/cross_entropy_loss.py:202-302]()
- [mmdet/models/losses/focal_loss.py:164-254]()
- [mmdet/models/losses/iou_loss.py:409-492]()
- [mmdet/models/losses/smooth_l1_loss.py:56-114]()

### Loss Computation Workflow

```mermaid
flowchart LR
    subgraph "Loss Computation"
        Model["Model Forward"] --> Preds["Predictions"]
        Preds --> Losses["Loss Functions"]
        GT["Ground Truth"] --> Losses
        Losses --> Combined["Combined Loss"]
        Combined --> Backward["Backward Pass"]
        Backward --> Optimizer["Optimizer Step"]
    end
```

Sources:
- [mmdet/models/losses/utils.py:68-125]()

## Optimization in Training

The optimization process in MMDetection involves several components:

### Optimizer Configuration

MMDetection supports various optimizers from PyTorch, including SGD, Adam, and AdamW. The optimizer can be configured in the configuration file:

| Parameter | Description |
|-----------|-------------|
| `optimizer` | The optimizer type |
| `lr` | Learning rate |
| `weight_decay` | Weight decay parameter |
| `momentum` | Momentum parameter (for SGD) |
| `paramwise_cfg` | Parameter-wise optimization settings |

### Learning Rate Scheduler

Learning rate schedulers adjust the learning rate during training:

| Scheduler | Description |
|-----------|-------------|
| `StepLR` | Decreases LR at fixed steps |
| `MultiStepLR` | Decreases LR at specified steps |
| `CosineAnnealingLR` | Cosine annealing schedule |
| `PolyLR` | Polynomial decay schedule |

### Automatic Mixed Precision (AMP)

Mixed precision training can be enabled with the `--amp` flag, which configures the optimizer wrapper:

```python
if args.amp is True:
    cfg.optim_wrapper.type = 'AmpOptimWrapper'
    cfg.optim_wrapper.loss_scale = 'dynamic'
```

Sources:
- [tools/train.py:82-85]()

## Training Utilities and Features

### Checkpointing

MMDetection automatically saves checkpoints during training. The checkpoint includes:
- Model state
- Optimizer state
- Learning rate scheduler state
- Training iteration count

### Resuming Training

Training can be resumed from a checkpoint using the `--resume` flag:

```python
if args.resume == 'auto':
    cfg.resume = True
    cfg.load_from = None
elif args.resume is not None:
    cfg.resume = True
    cfg.load_from = args.resume
```

Sources:
- [tools/train.py:99-105]()
- [mmdet/utils/misc.py:18-49]()

### Environment Setup

MMDetection includes utilities to set up the training environment:

1. **Multi-processing setup**: Configures process start method
2. **OpenCV thread limitation**: Controls OpenCV thread usage
3. **OMP and MKL thread settings**: Optimizes CPU thread usage
4. **Cache size limit for dynamo**: Improves compiled function caching

Sources:
- [mmdet/utils/setup_env.py:40-83]()
- [mmdet/utils/setup_env.py:15-38]()

## Conclusion

The training pipeline in MMDetection provides a comprehensive framework for training object detection models. It offers flexibility through configuration, supports a wide range of loss functions, and includes utilities for efficient training. Understanding this pipeline allows users to effectively train custom models and adapt the framework to their specific needs.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config-zh-cn.yaml](.pre-commit-config-zh-cn.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [configs/hrnet/metafile.yml](configs/hrnet/metafile.yml)
- [configs/panoptic_fpn/README.md](configs/panoptic_fpn/README.md)
- [configs/panoptic_fpn/metafile.yml](configs/panoptic_fpn/metafile.yml)
- [configs/res2net/metafile.yml](configs/res2net/metafile.yml)
- [configs/resnest/metafile.yml](configs/resnest/metafile.yml)
- [demo/large_image.jpg](demo/large_image.jpg)
- [demo/large_image_demo.py](demo/large_image_demo.py)
- [docker/serve/config.properties](docker/serve/config.properties)
- [docker/serve/entrypoint.sh](docker/serve/entrypoint.sh)
- [mmdet/utils/__init__.py](mmdet/utils/__init__.py)
- [mmdet/utils/large_image.py](mmdet/utils/large_image.py)
- [mmdet/utils/misc.py](mmdet/utils/misc.py)
- [mmdet/utils/setup_env.py](mmdet/utils/setup_env.py)
- [setup.cfg](setup.cfg)
- [tests/test_utils/test_setup_env.py](tests/test_utils/test_setup_env.py)
- [tools/dataset_converters/images2coco.py](tools/dataset_converters/images2coco.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)
- [tools/test.py](tools/test.py)
- [tools/train.py](tools/train.py)

</details>



## Overview

The Configuration System in MMDetection provides a flexible and extensible way to configure the training, testing, and inference processes. It leverages Python-based configuration files to define all aspects of the detection pipeline, from model architecture to training hyperparameters, and allows for easy modification and customization of experimental settings.

This page explains how the configuration system works, its structure, and how to use it effectively. For information about the training pipeline that uses these configurations, see [Training Pipeline](#6.1).

Sources: [tools/train.py:60-117](), [tools/test.py:66-146]()

## Configuration Workflow

The configuration system workflow starts from loading a config file and flows through to building models and other components for training or inference. Understanding this flow helps in effectively using and customizing configurations.

```mermaid
flowchart TD
    subgraph "Configuration Loading"
        A["Config File (.py)"] --> B["Config.fromfile()"]
        C["Command Line Args"] --> D["cfg_options"]
        B --> E["Loaded Config"]
        D --> F["merge_from_dict()"]
        E --> F
        F --> G["Final Config"]
    end
    
    subgraph "Configuration Usage"
        G --> H["Model Building"]
        G --> I["Dataset Setup"]
        G --> J["Optimizer Config"]
        G --> K["Runner Config"]
    end
    
    H & I & J & K --> L["Runner.from_cfg(cfg)"]
    L --> M["Training/Testing Process"]
```

Sources: [tools/train.py:67-114](), [tools/test.py:74-128]()

## Configuration File Structure

MMDetection configurations are Python files that define dictionaries, allowing for flexibility and inheritance. The following diagram shows the typical structure of a configuration file:

```mermaid
graph TD
    subgraph "Config File Structure"
        ROOT["ConfigDict Root"] --> MODEL["model"]
        ROOT --> DATA["data/dataloader"]
        ROOT --> TRAIN["train_cfg"]
        ROOT --> TEST["test_cfg"]
        ROOT --> RUNTIME["runtime settings"]
        
        MODEL --> BACKBONE["backbone"]
        MODEL --> NECK["neck"]
        MODEL --> HEAD["head"]
        MODEL --> TRAIN_CFG["train_cfg"]
        MODEL --> TEST_CFG["test_cfg"]
        
        DATA --> TRAIN_DATA["train_dataloader"]
        DATA --> VAL_DATA["val_dataloader"]
        DATA --> TEST_DATA["test_dataloader"]
        
        TRAIN --> OPTIM["optimizer"]
        TRAIN --> SCHED["scheduler"]
        TRAIN --> EPOCHS["max_epochs"]
        
        RUNTIME --> WORK_DIR["work_dir"]
        RUNTIME --> HOOKS["default_hooks"]
        RUNTIME --> CUSTOM["custom_hooks"]
    end
```

Each node in the configuration represents a Python dictionary containing parameters for that component. This structure enables a modular approach where components can be easily swapped or modified.

Sources: [tools/train.py:67-114](), [tools/test.py:74-135]()

## Loading and Modifying Configurations

### Basic Configuration Loading

Configurations in MMDetection are loaded using the `Config.fromfile()` method from MMEngine:

```python
from mmengine.config import Config
cfg = Config.fromfile('configs/faster_rcnn/faster-rcnn_r50_fpn_1x_coco.py')
```

The loaded configuration is a hierarchical dictionary-like object that can be accessed using attribute or dictionary notation.

Sources: [tools/train.py:68](), [tools/test.py:74]()

### Command Line Arguments

Both the training and testing scripts support command-line arguments to override configuration settings:

| Argument | Purpose |
|----------|---------|
| `--config` | Specifies the configuration file path |
| `--work-dir` | Sets the directory to save logs and models |
| `--resume` | Resumes from a checkpoint |
| `--cfg-options` | Overrides settings in configuration |
| `--launcher` | Specifies job launcher (none, pytorch, slurm, mpi) |
| `--auto-scale-lr` | Enables automatic scaling of learning rate |

The `--cfg-options` argument is particularly useful for quick experiments without modifying the configuration file. It accepts settings in `key=value` format.

Sources: [tools/train.py:13-57](), [tools/test.py:18-63]()

### Merging Configuration Options

When command-line options are provided, they're merged into the loaded configuration:

```mermaid
flowchart LR
    subgraph "Configuration Merging Process"
        A["Base Config"] --> C["Final Config"]
        B["Command Line Options"] --> D["merge_from_dict()"]
        D --> C
    end
```

The merging is handled by the `merge_from_dict()` method, which recursively updates the configuration.

Sources: [tools/train.py:70-71](), [tools/test.py:76-77]()

## Key Configuration Components

### Model Configuration

The model configuration defines the detection model architecture, including backbone, neck, head, and other components:

```mermaid
graph TD
    subgraph "Model Configuration Structure"
        MODEL["model"] --> TYPE["type (detector class)"]
        MODEL --> BACKBONE["backbone (feature extractor)"]
        MODEL --> NECK["neck (feature processor)"]
        MODEL --> ROI_HEAD["roi_head (for two-stage)"]
        MODEL --> BBOX_HEAD["bbox_head (for single-stage)"]
        MODEL --> TRAIN_CFG["train_cfg"]
        MODEL --> TEST_CFG["test_cfg"]
        
        BACKBONE --> BACKBONE_TYPE["type (backbone class)"]
        BACKBONE --> BACKBONE_PARAMS["backbone parameters"]
        
        NECK --> NECK_TYPE["type (neck class)"]
        NECK --> NECK_PARAMS["neck parameters"]
    end
```

Each component is registered in the MMDetection registry system, allowing for easy component swapping.

Sources: [tools/train.py:108-114]()

### Data Configuration

The data configuration defines datasets, transforms, and data loaders for training, validation, and testing:

```mermaid
graph TD
    subgraph "Data Configuration Structure"
        DATA["data"] --> TRAIN["train_dataloader"]
        DATA --> VAL["val_dataloader"]
        DATA --> TEST["test_dataloader"]
        
        TRAIN --> TRAIN_DS["dataset"]
        TRAIN --> TRAIN_BATCH["batch_size"]
        TRAIN --> TRAIN_WORKERS["num_workers"]
        
        TRAIN_DS --> DS_TYPE["type (dataset class)"]
        TRAIN_DS --> PIPELINE["pipeline (transforms)"]
        
        PIPELINE --> LOAD["loading transforms"]
        PIPELINE --> AUG["augmentation transforms"]
        PIPELINE --> FORMAT["formatting transforms"]
    end
```

The data configuration is crucial for defining how data is loaded, preprocessed, and fed to the model.

Sources: [tools/train.py:74-80](), [mmdet/utils/setup_env.py:40-84]()

### Training Configuration

The training configuration defines optimization settings, learning rate schedules, and other training parameters:

```mermaid
graph TD
    subgraph "Training Configuration"
        TRAIN["train_cfg"] --> OPTIMIZER["optimizer"]
        TRAIN --> SCHEDULER["param_scheduler"]
        TRAIN --> EPOCHS["max_epochs"]
        
        OPTIMIZER --> OPT_TYPE["type (optimizer class)"]
        OPTIMIZER --> LR["lr"]
        OPTIMIZER --> WEIGHT_DECAY["weight_decay"]
        
        SCHEDULER --> SCHED_TYPE["type (scheduler class)"]
        SCHEDULER --> WARMUP["warmup"]
    end
```

The training configuration controls how the model is optimized during training.

Sources: [tools/train.py:82-97]()

### Runtime Configuration

The runtime configuration defines hooks, logging, evaluation, and other runtime behaviors:

```mermaid
graph TD
    subgraph "Runtime Configuration"
        RUNTIME["runtime settings"] --> WORK_DIR["work_dir"]
        RUNTIME --> SEED["seed"]
        RUNTIME --> HOOKS["default_hooks"]
        RUNTIME --> CUSTOM["custom_hooks"]
        
        HOOKS --> LOGGER["logger_hook"]
        HOOKS --> CHECKPOINT["checkpoint_hook"]
        HOOKS --> ITER["iteration_timer_hook"]
        HOOKS --> PARAM["param_scheduler_hook"]
    end
```

The runtime configuration determines how the training or testing process is executed and monitored.

Sources: [tools/train.py:73-80](), [tools/test.py:79-86]()

## Advanced Usage

### Configuration Inheritance

MMDetection configurations support inheritance, allowing for reusing common settings across experiments:

```python
_base_ = ['../_base_/models/faster_rcnn_r50_fpn.py',
          '../_base_/datasets/coco_detection.py',
          '../_base_/schedules/schedule_1x.py', 
          '../_base_/default_runtime.py']
```

When a configuration file includes the `_base_` field, it inherits settings from the specified files. Local definitions override inherited settings.

### Automatic Learning Rate Scaling

MMDetection supports automatic learning rate scaling based on batch size:

```mermaid
flowchart TD
    subgraph "Auto Learning Rate Scaling"
        A["Command Line Flag: --auto-scale-lr"] --> B{"auto_scale_lr.enable?"}
        B -->|Yes| C["Scale LR based on auto_scale_lr.base_batch_size"]
        B -->|No| D["Use original LR"]
    end
```

This is controlled by the `auto_scale_lr` section in the configuration and can be enabled via the command line.

Sources: [tools/train.py:87-97]()

### Work Directory Management

The work directory, which stores logs, checkpoints, and other outputs, is determined in this priority:

1. Command-line argument (`--work-dir`)
2. Configuration file (`work_dir` field)
3. Default based on config filename (`./work_dirs/{config_name}`)

```mermaid
flowchart TD
    subgraph "Work Directory Determination"
        A{"args.work_dir?"}
        A -->|Yes| B["Use args.work_dir"]
        A -->|No| C{"cfg.work_dir?"}
        C -->|Yes| D["Use cfg.work_dir"]
        C -->|No| E["Use ./work_dirs/{config_name}"]
    end
```

Sources: [tools/train.py:73-80](), [tools/test.py:79-86]()

## Best Practices

### Configuration Organization

- Keep base configurations in `_base_` directory
- Use inheritance to avoid duplicating common settings
- Organize configurations by model architecture and dataset
- Use descriptive names for configuration files

### Experiment Tracking

- Use unique work directories for different experiments
- Include important hyperparameters in the configuration file name
- Document configuration changes in the configuration file comments
- Use version control to track configuration changes

### Common Modifications

| Component | Common Modifications |
|-----------|----------------------|
| Model | Change backbone, adjust ROI heads, modify loss weights |
| Data | Adjust batch size, modify data augmentation, change dataset |
| Training | Tune learning rate, modify optimizer, adjust training schedule |
| Runtime | Change evaluation interval, adjust checkpoint saving frequency |

Sources: [tools/train.py:87-117](), [tools/test.py:89-146]()

## Configuration Processing in Training and Testing

During training and testing, the configuration is processed in several steps:

1. Load the configuration file
2. Process command-line arguments and merge them into the configuration
3. Set work directory and other runtime settings
4. Process special settings (e.g., automatic learning rate scaling)
5. Build the model, datasets, and other components based on the configuration
6. Initialize the training/testing runner with the configuration
7. Start the training/testing process

This systematic approach ensures consistent and reproducible experiments.

Sources: [tools/train.py:60-117](), [tools/test.py:66-146]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)

</details>



This document describes the inference system in MMDetection, which allows you to perform object detection on images or videos using pre-trained models. Inference refers to the process of applying a trained model to make predictions on new data. For information about training models, see [Training](#6).

## Overview

MMDetection provides a comprehensive and flexible inference system that supports various object detection tasks, including:

- Single-stage and two-stage object detection
- Instance segmentation
- Multi-object tracking
- Text-guided detection (with models like GLIP and Grounding DINO)

The inference system is designed to be easy to use while offering advanced customization options for specific needs.

```mermaid
flowchart LR
    subgraph "Inference Process"
        direction LR
        Input["Input\n(Image/Video)"] --> ModelInit["Model Initialization\ninit_detector()"]
        ModelInit --> Inference["Inference\ninference_detector()"]
        Inference --> Results["Detection Results\nDetDataSample"]
    end
    
    subgraph "Configuration"
        Config["Config File"] --> ModelInit
        Checkpoint["Pre-trained Weights"] --> ModelInit
    end
    
    subgraph "Visualization/Usage"
        Results --> Visualize["Visualize Results"]
        Results --> Save["Save Results"]
        Results --> Process["Post-processing"]
    end
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [demo/image_demo.py:174-189]()

## Inference Architecture

MMDetection inference is built around several key components:

1. **Model Initialization**: Loading model architectures and weights
2. **Test Pipeline**: Transforming input data for model consumption
3. **Inference Engine**: Performing the actual inference
4. **Result Processing**: Converting raw predictions to structured formats

```mermaid
flowchart TD
    subgraph "Model Architecture"
        direction TB
        BaseDetector["BaseDetector"] --> SingleStage["SingleStageDetector"]
        BaseDetector --> TwoStage["TwoStageDetector"]
        SingleStage --> |e.g.| RetinaNet["RetinaNet, YOLO, etc."]
        TwoStage --> |e.g.| FasterRCNN["Faster R-CNN, Mask R-CNN, etc."]
    end
    
    subgraph "Inference Flow"
        direction TB
        Input["Input Image"] --> DataPrep["Data\nPreprocessing"]
        DataPrep --> Extract["Feature\nExtraction"]
        Extract --> HeadInfer["Head\nInference"]
        HeadInfer --> PostProc["Post-\nprocessing"]
        PostProc --> Result["Prediction\nResults"]
    end

    Input -.- DataPrep
    BaseDetector -.- Extract
    SingleStage -.- HeadInfer
    TwoStage -.- HeadInfer
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()

### Inference Components

#### BaseDetector

At the heart of the inference system is the `BaseDetector` class, which provides the foundational infrastructure for all detection models. It defines the common interface for forward pass, prediction, and feature extraction.

Key methods of `BaseDetector`:
- `forward`: The unified entry point that dispatches to appropriate methods
- `predict`: Abstract method implemented by subclasses for prediction with post-processing
- `extract_feat`: Abstract method for feature extraction
- `add_pred_to_datasample`: Adds predictions to data samples

Sources:
- [mmdet/models/detectors/base.py:17-156]()

#### Detector Types

MMDetection supports two main types of detectors:

1. **SingleStageDetector**: Directly predicts object locations and categories from feature maps
   - Examples: RetinaNet, YOLO, RepPoints

2. **TwoStageDetector**: Uses a region proposal network (RPN) to generate regions of interest, followed by a second stage for classification and regression
   - Examples: Faster R-CNN, Mask R-CNN, Cascade R-CNN

Both detector types implement their own version of the `predict` method to handle their specific inference flow.

Sources:
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/cascade_rcnn.py:8-29]()
- [mmdet/models/detectors/mask_scoring_rcnn.py:8-31]()

## Inference API

MMDetection provides several API functions for inference:

### Model Initialization

```python
model = init_detector(config, checkpoint, device='cuda:0')
```

The `init_detector` function initializes a model from a configuration file and optionally loads weights from a checkpoint.

Parameters:
- `config`: Path to the config file or a Config object
- `checkpoint`: Path to the checkpoint file (optional)
- `palette`: Color palette for visualization
- `device`: Device to run inference on (e.g., 'cuda:0', 'cpu')
- `cfg_options`: Options to override config settings

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/__init__.py:1-9]()

### Basic Inference

```python
results = inference_detector(model, images)
```

The `inference_detector` function performs inference on one or more images.

Parameters:
- `model`: The detector model
- `imgs`: Input image(s) - can be a path string, numpy array, or a list/tuple of these
- `test_pipeline`: Custom test pipeline (optional)
- `text_prompt`: Text prompt for text-guided detection models (optional)
- `custom_entities`: Flag for customizing entity names in text prompts (optional)

Returns:
- `DetDataSample` or list of `DetDataSample` containing detection results

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/apis/__init__.py:1-9]()

### Asynchronous Inference

```python
results = await async_inference_detector(model, images)
```

The `async_inference_detector` function provides asynchronous inference capabilities.

Sources:
- [mmdet/apis/inference.py:200-245]()
- [mmdet/apis/__init__.py:1-9]()

### High-level Inferencer

MMDetection also provides a higher-level `DetInferencer` class for easier inference:

```python
inferencer = DetInferencer(model='rtmdet-s', weights='xxx.pth', device='cuda:0')
inferencer(inputs='demo.jpg', out_dir='outputs')
```

Sources:
- [demo/image_demo.py:174-189]()
- [mmdet/apis/__init__.py:1-9]()

## Inference Workflow

The following diagram illustrates the detailed inference workflow in MMDetection:

```mermaid
sequenceDiagram
    participant User
    participant API as "Inference API"
    participant Model as "Detector Model"
    participant Pipeline as "Test Pipeline"
    participant Backbone
    participant Neck
    participant Head as "Detection Head"
    
    User->>API: init_detector(config, checkpoint)
    API->>Model: build model
    API->>Model: load weights
    User->>API: inference_detector(model, image)
    API->>Pipeline: prepare data
    Pipeline->>Pipeline: transform image
    API->>Model: model.test_step(data)
    Model->>Model: model.predict(inputs, data_samples)
    Model->>Backbone: extract_feat(inputs)
    Backbone->>Neck: forward(features)
    Note over Model: SingleStageDetector path
    Model->>Head: bbox_head.predict(feats, data_samples)
    Note over Model: TwoStageDetector path
    Model->>Head: rpn_head.predict(feats, data_samples)
    Model->>Head: roi_head.predict(feats, proposals, data_samples)
    Model->>Model: add_pred_to_datasample(data_samples, results)
    Model->>API: return data_samples
    API->>User: return detection results
```

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/base.py:58-117]()
- [mmdet/models/detectors/single_stage.py:81-114]()
- [mmdet/models/detectors/two_stage.py:196-243]()

### Data Flow During Inference

```mermaid
flowchart TD
    subgraph "Input Formats"
        ImagePath["Image Path"] 
        NumpyArray["Numpy Array"]
        ImageList["List of Images"]
    end
    
    subgraph "Data Preprocessing"
        TestPipeline["Test Pipeline"]
        LoadImage["Load Image"]
        Resize["Resize"]
        Normalize["Normalize"]
        Pad["Pad"]
        ToTensor["To Tensor"]
        PackDetInputs["Pack Det Inputs"]
    end
    
    subgraph "Model Execution"
        ForwardPass["Forward Pass"]
        FeatureExtraction["Feature Extraction"]
        PredictionHeads["Prediction Heads"]
        PostProcess["Post-processing"]
    end
    
    subgraph "Output Format"
        DetDataSample["DetDataSample"]
        PredInstances["pred_instances:\n- bboxes\n- scores\n- labels\n- masks (optional)"]
    end
    
    ImagePath --> LoadImage
    NumpyArray --> LoadImage
    ImageList --> LoadImage
    
    LoadImage --> Resize --> Normalize --> Pad --> ToTensor --> PackDetInputs
    
    PackDetInputs --> ForwardPass
    ForwardPass --> FeatureExtraction --> PredictionHeads --> PostProcess
    
    PostProcess --> DetDataSample
    DetDataSample --> PredInstances
```

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/base.py:130-156]()

## Using the Inference API

### Basic Usage Example

```python
from mmdet.apis import init_detector, inference_detector

# Initialize the detector
config = 'configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py'
checkpoint = 'checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth'
model = init_detector(config, checkpoint, device='cuda:0')

# Perform inference
img = 'test.jpg'  # or a numpy array
result = inference_detector(model, img)

# Process the results
bboxes = result.pred_instances.bboxes
labels = result.pred_instances.labels
scores = result.pred_instances.scores
```

### Text-guided Detection

For models that support text-guided detection (like GLIP or Grounding DINO):

```python
# Using predefined categories
result = inference_detector(model, img, text_prompt="$: coco")

# Using custom text prompt
result = inference_detector(model, img, text_prompt="a red car in the upper right corner")

# Using custom entity names
result = inference_detector(model, img, text_prompt="car . person . dog .", custom_entities=True)
```

Sources:
- [demo/image_demo.py:10-47]()
- [mmdet/apis/inference.py:122-196]()

## Using DetInferencer

The `DetInferencer` class provides a more user-friendly interface for inference:

```python
from mmdet.apis import DetInferencer

# Initialize the inferencer
inferencer = DetInferencer(
    model='rtmdet-s',  # Model name or config file
    weights='path/to/weights.pth',  # Optional
    device='cuda:0',
    palette='coco'
)

# Perform inference
inferencer(
    inputs='image.jpg',  # Can be a file, directory, or list
    out_dir='outputs',
    pred_score_thr=0.3,  # Score threshold
    show=False,  # Display results
    print_result=True,  # Print results
)
```

Sources:
- [demo/image_demo.py:57-192]()
- [mmdet/apis/__init__.py:1-9]()

## Output Format

The inference results are returned as `DetDataSample` objects, which contain:

- `pred_instances`: Contains prediction results with these attributes:
  - `bboxes`: Bounding boxes with shape (N, 4) in (x1, y1, x2, y2) format
  - `scores`: Classification scores with shape (N,)
  - `labels`: Class labels with shape (N,)
  - `masks`: Instance masks (for instance segmentation) with shape (N, H, W)

Example of parsing predictions:

```python
result = inference_detector(model, img)

# Access prediction results
bboxes = result.pred_instances.bboxes.cpu().numpy()
scores = result.pred_instances.scores.cpu().numpy()
labels = result.pred_instances.labels.cpu().numpy()

# Filter by score threshold
valid_indices = scores > 0.5
filtered_bboxes = bboxes[valid_indices]
filtered_labels = labels[valid_indices]
```

Sources:
- [mmdet/models/detectors/base.py:130-156]()
- [mmdet/apis/inference.py:122-196]()

## Advanced Inference

### Multi-Object Tracking

MMDetection also supports inference for multi-object tracking models:

```python
from mmdet.apis import init_track_model, inference_mot

model = init_track_model(config, checkpoint, device='cuda:0')
result = inference_mot(model, img, frame_id, video_len)
```

Sources:
- [mmdet/apis/inference.py:269-302]()
- [mmdet/apis/inference.py:305-372]()

### Batch Inference

For processing multiple images efficiently:

```python
images = ['img1.jpg', 'img2.jpg', 'img3.jpg']
results = inference_detector(model, images)  # Returns a list of results
```

Sources:
- [mmdet/apis/inference.py:122-196]()

## Performance Considerations

To optimize inference performance:

1. **Batch Processing**: Process multiple images in a batch when possible
2. **Device Selection**: Use GPU for faster inference with `device='cuda:0'`
3. **Input Resolution**: Lower resolution inputs process faster but may reduce detection quality
4. **Score Threshold**: Set appropriate `pred_score_thr` to filter low-confidence detections
5. **Half-precision**: Some models support FP16 inference for faster processing

## Conclusion

MMDetection provides a powerful and flexible inference system for object detection tasks. Through the `init_detector` and `inference_detector` functions, users can easily perform inference with pre-trained models, while advanced options allow for customization of the inference process for specific needs.

For more information on specific model types, see [Models](#4).

---

# Page: Inference API

# Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)

</details>



The MMDetection Inference API provides a streamlined interface for performing object detection on images using trained models. This document explains the key functions, components, and usage patterns for performing inference with MMDetection.

## Core Inference Functions

The MMDetection inference system is built around two main functions that form the foundation of the inference API.

### Model Initialization

The `init_detector` function loads a model configuration and weights, then constructs a ready-to-use detector:

```python
from mmdet.apis import init_detector

# Initialize from a config file and checkpoint
model = init_detector(config_path, checkpoint_path, device='cuda:0')
```

Key parameters:
- `config`: Path to configuration file or Config object
- `checkpoint`: Path to model weights (optional)
- `device`: Device to run inference on (default: 'cuda:0')
- `palette`: Color palette for visualization

This function handles:
- Loading and parsing the configuration
- Building the model architecture
- Loading weights from checkpoint
- Extracting dataset metadata (class names)
- Setting device and evaluation mode

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/__init__.py:1-9]()

### Performing Inference

Once a model is initialized, the `inference_detector` function processes images and returns detection results:

```python
from mmdet.apis import inference_detector

# Perform inference on an image
result = inference_detector(model, image)
```

Key parameters:
- `model`: Initialized detector model
- `imgs`: Image file path(s) or numpy array(s)
- `test_pipeline`: Optional custom test pipeline
- `text_prompt`: Optional text prompt for grounded object detection

This function:
- Processes single images or batches
- Applies the test pipeline transformations
- Performs model inference
- Returns results as `DetDataSample` objects

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/apis/__init__.py:1-9]()

## Inference Process Architecture

Below is a diagram illustrating the complete inference flow from initialization to results:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        config["Config File/Object"] --> initDet["init_detector()"]
        checkpoint["Checkpoint File"] --> initDet
        initDet --> detModel["Detection Model"]
        detModel --> |"Initialized"| modelReady["Model Ready for Inference"]
    end
    
    subgraph "Inference Phase"
        img["Input Image(s)"] --> infDet["inference_detector()"]
        modelReady --> infDet
        infDet --> preproc["Data Preprocessing"]
        preproc --> modelStep["model.test_step()"]
        modelStep --> predict["model.predict()"]
        predict --> results["Detection Results"]
    end
    
    subgraph "Result Structure"
        results --> detSample["DetDataSample"]
        detSample --> predInst["pred_instances"]
        predInst --> boxes["bboxes"]
        predInst --> scores["scores"] 
        predInst --> labels["labels"]
        predInst --> masks["masks (optional)"]
    end
```

Sources:
- [mmdet/apis/inference.py:26-196]()
- [mmdet/models/detectors/base.py:58-90]()

### Detector Model Architecture

MMDetection implements different detector architectures, which handle inference differently:

```mermaid
flowchart TD
    baseDet["BaseDetector"] --> singleStage["SingleStageDetector"]
    baseDet --> twoStage["TwoStageDetector"]
    singleStage --> retinaNet["RetinaNet, YOLO, etc."]
    twoStage --> fasterRCNN["Faster R-CNN, Mask R-CNN, etc."]
    
    subgraph "SingleStageDetector Inference"
        singleExt["extract_feat()"] --> singleHead["bbox_head.predict()"]
        singleHead --> singleRes["Detection Results"]
    end
    
    subgraph "TwoStageDetector Inference"
        twoExt["extract_feat()"] --> rpnHead["rpn_head.predict()"]
        rpnHead --> |"proposals"| roiHead["roi_head.predict()"]
        twoExt --> |"features"| roiHead
        roiHead --> twoRes["Detection Results"]
    end
```

The detector model's inference process follows these steps:
1. Extract features from input image using the backbone and neck
2. For two-stage detectors, generate proposals using the RPN
3. Predict bounding boxes, classes, and optionally masks
4. Post-process results and return as DetDataSample

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:12-149]()
- [mmdet/models/detectors/two_stage.py:15-243]()

## DetInferencer: High-Level Inference API

MMDetection also provides a high-level `DetInferencer` class that wraps the core functions with additional features:

```python
from mmdet.apis import DetInferencer

# Initialize the inferencer
inferencer = DetInferencer(model='rtmdet-s', weights='path/to/weights', device='cuda:0')

# Run inference
inferencer(inputs='demo.jpg', return_vis=True)
```

`DetInferencer` advantages:
- Accepts various input formats (image path, folder, URL, numpy array)
- Built-in visualization capabilities
- Flexible result formatting
- Support for text prompts in grounded object detection

Sources:
- [demo/image_demo.py:1-192]()
- [mmdet/apis/__init__.py:1-9]()

## Common Inference Patterns

### Basic Image Inference

```python
from mmdet.apis import init_detector, inference_detector

# Initialize the detector
model = init_detector('configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py', 
                     'faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth', 
                     device='cuda:0')

# Inference with a single image
result = inference_detector(model, 'test.jpg')

# Access detection results
bboxes = result.pred_instances.bboxes
labels = result.pred_instances.labels
scores = result.pred_instances.scores
```

### Batch Processing

```python
# Inference with multiple images
images = ['image1.jpg', 'image2.jpg', 'image3.jpg']
results = inference_detector(model, images)

# results is a list of DetDataSample objects, one for each input image
for result in results:
    # Process each result
    print(f"Detected {len(result.pred_instances)} objects")
```

### Text-Guided Detection (GLIP or Grounding DINO)

```python
# Initialize a grounded object detection model
model = init_detector('configs/glip/glip_atss_swin-t_fpn_dyhead_pretrain.py',
                     'glip_tiny_model_latest.pth')

# Perform text-guided inference
result = inference_detector(model, 'demo.jpg', text_prompt="a red car and a person")
```

## Internal Inference Pipeline

When `inference_detector` is called, the following process takes place:

1. **Data Preparation**: Convert input image(s) to the expected format.
2. **Test Pipeline Application**: Apply preprocessing operations like resizing and normalization.
3. **Inference Call**: Feed processed data through the model using `model.test_step()`.
4. **Model Prediction**: The model performs prediction via its implementation of `predict()`.
5. **Result Processing**: Format results into DetDataSample structures.

### Test Pipeline Components

The test pipeline automatically configured from the model config typically includes:

- **Loading**: Load image from file or array
- **Transforms**: Resize, pad, normalize image to model requirements
- **Formatting**: Convert to model input format
- **Packing**: Pack inputs into a DetDataSample structure

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/utils/get_test_pipeline_cfg]() (referenced in the code)

## Async Inference Support

For applications requiring non-blocking operations, MMDetection provides `async_inference_detector`:

```python
import asyncio
from mmdet.apis import async_inference_detector

async def main():
    result = await async_inference_detector(model, image)
    # Process result

asyncio.run(main())
```

This function operates similarly to `inference_detector` but returns an awaitable result, suitable for asynchronous processing contexts.

Sources:
- [mmdet/apis/inference.py:199-245]()

## Specialized Inference Functions

MMDetection also provides specialized inference functions for specific tasks:

### Multi-Object Tracking Inference

```python
from mmdet.apis import init_track_model, inference_mot

# Initialize the tracker
tracker = init_track_model('configs/mot/bytetrack/bytetrack_yolox_x_8xb4-80e_crowdhuman-mot17.py',
                          'bytetrack_yolox_x_crowdhuman_mot17.pth')

# Perform tracking on video frames
for frame_id, img in enumerate(video_frames):
    result = inference_mot(tracker, img, frame_id, len(video_frames))
    # Process tracking results
```

Sources:
- [mmdet/apis/inference.py:269-302]()
- [mmdet/apis/inference.py:305-372]()

## Result Structure

Inference results are returned as `DetDataSample` objects with the following structure:

- **pred_instances**: Contains detection results
  - **bboxes**: Bounding box coordinates (x1, y1, x2, y2)
  - **scores**: Confidence scores
  - **labels**: Class indices
  - **masks**: Segmentation masks (for instance segmentation models)

For batch inference, a list of `DetDataSample` objects is returned, one for each input image.

Sources:
- [mmdet/models/detectors/base.py:130-156]()
- [mmdet/structures]() (referenced in the code)

## Summary

The MMDetection Inference API provides flexible and powerful capabilities for object detection:

- Core functions for model initialization and inference
- Support for different detector architectures
- High-level API through DetInferencer
- Support for batch processing and asynchronous operations
- Specialized inference functions for tracking

This system is designed to be both user-friendly for simple use cases and flexible for more complex applications.

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/docker/Dockerfile](.circleci/docker/Dockerfile)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.pre-commit-config-zh-cn.yaml](.pre-commit-config-zh-cn.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/hrnet/metafile.yml](configs/hrnet/metafile.yml)
- [configs/panoptic_fpn/README.md](configs/panoptic_fpn/README.md)
- [configs/panoptic_fpn/metafile.yml](configs/panoptic_fpn/metafile.yml)
- [configs/res2net/metafile.yml](configs/res2net/metafile.yml)
- [configs/resnest/metafile.yml](configs/resnest/metafile.yml)
- [demo/image_demo.py](demo/image_demo.py)
- [docker/serve/config.properties](docker/serve/config.properties)
- [docker/serve/entrypoint.sh](docker/serve/entrypoint.sh)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [requirements/tests.txt](requirements/tests.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tools/dataset_converters/images2coco.py](tools/dataset_converters/images2coco.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)

</details>



This document explains how to deploy trained MMDetection models for inference in various production environments. It covers the essential components, workflows, and tools available in MMDetection for model deployment. For inference API details, see [Inference API](#7.1).

## 1. Overview of Model Deployment in MMDetection

MMDetection offers several approaches to deploy trained models for inference:

1. **Python API**: Direct model inference in Python applications
2. **TorchServe**: Model serving via TorchServe for web-based deployments
3. **Demo Applications**: Simplified interfaces for common use cases

The deployment process generally involves converting a trained model (from training checkpoints and configs) into a format suitable for the target deployment environment.

```mermaid
flowchart LR
    subgraph "Model Development"
        Train["Training Process"]
        Config["Config Files"]
        Checkpoint["Model Checkpoint"]
    end

    subgraph "Deployment Options"
        PythonAPI["Python Inference API
        init_detector()
        inference_detector()"]
        
        TorchServe["TorchServe
        mmdet2torchserve.py"]
        
        DemoApps["Demo Applications
        image_demo.py"]
    end

    Train --> Checkpoint
    Config --> Train
    
    Checkpoint --> PythonAPI
    Config --> PythonAPI
    
    Checkpoint --> TorchServe
    Config --> TorchServe
    
    PythonAPI --> DemoApps
    
    style Train fill:#f5f5f5,stroke:#333
    style Config fill:#f5f5f5,stroke:#333
    style Checkpoint fill:#f5f5f5,stroke:#333
    style PythonAPI fill:#f5f5f5,stroke:#333
    style TorchServe fill:#f5f5f5,stroke:#333
    style DemoApps fill:#f5f5f5,stroke:#333
```

Sources:
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [demo/image_demo.py](demo/image_demo.py)

## 2. Python Inference API

The most straightforward deployment method is using MMDetection's Python inference API, which provides functions to initialize models and perform inference.

### 2.1 Core API Functions

```mermaid
classDiagram
    class init_detector {
        +config: Union[str, Path, Config]
        +checkpoint: Optional[str]
        +palette: str
        +device: str
        +cfg_options: Optional[dict]
        Returns model: nn.Module
    }
    
    class inference_detector {
        +model: nn.Module
        +imgs: ImagesType
        +test_pipeline: Optional[Compose]
        +text_prompt: Optional[str]
        +custom_entities: bool
        Returns results: Union[DetDataSample, SampleList]
    }
    
    class DetInferencer {
        +model: str
        +weights: str
        +device: str
        +palette: str
        +__call__(inputs, texts, custom_entities, ...)
    }
    
    init_detector --> inference_detector: provides model
    inference_detector --> DetDataSample: returns
    DetInferencer --> init_detector: uses
    DetInferencer --> inference_detector: calls
```

Sources:
- [mmdet/apis/inference.py:26-116](mmdet/apis/inference.py:26-116)
- [mmdet/apis/inference.py:122-196](mmdet/apis/inference.py:122-196)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)

### 2.2 Basic Usage

To deploy a model using the Python API:

1. Initialize a detector with the model config and checkpoint
2. Run inference on images
3. Process the results

This approach is best for:
- Python applications
- Integration into larger ML pipelines
- Customized deployment scenarios

Example usage pattern:

```python
from mmdet.apis import init_detector, inference_detector

# Initialize the detector
model = init_detector(config_file, checkpoint_file, device='cuda:0')

# Perform inference
results = inference_detector(model, image)

# Process results
for result in results.pred_instances:
    # Access bboxes, scores, labels, etc.
    bboxes = result.bboxes
    scores = result.scores
    labels = result.labels
```

Sources:
- [mmdet/apis/inference.py:26-116](mmdet/apis/inference.py:26-116)
- [mmdet/apis/inference.py:122-196](mmdet/apis/inference.py:122-196)
- [demo/image_demo.py:174-180](demo/image_demo.py:174-180)

## 3. TorchServe Deployment

MMDetection supports deployment with TorchServe, which enables serving models via REST API endpoints.

### 3.1 TorchServe Architecture

```mermaid
flowchart TD
    subgraph "Model Preparation"
        Config["Config (.py)"]
        Checkpoint["Checkpoint (.pth)"]
        converter["mmdet2torchserve.py"]
    end

    subgraph "TorchServe Environment"
        MarFile["Model Archive (.mar)"]
        torchserve["TorchServe Server"]
        handler["MMdetHandler Class"]
    end

    subgraph "Client Applications"
        Client["HTTP Client"]
        Image["Input Image"]
        Results["Detection Results JSON"]
    end

    Config --> converter
    Checkpoint --> converter
    converter --> MarFile
    MarFile --> torchserve
    handler --> torchserve
    Client -- "HTTP POST Request" --> torchserve
    Image -- "Base64 Encoded" --> Client
    torchserve -- "HTTP Response" --> Client
    Client --> Results

    style Config fill:#f5f5f5,stroke:#333
    style Checkpoint fill:#f5f5f5,stroke:#333
    style converter fill:#f5f5f5,stroke:#333
    style MarFile fill:#f5f5f5,stroke:#333
    style torchserve fill:#f5f5f5,stroke:#333
    style handler fill:#f5f5f5,stroke:#333
    style Client fill:#f5f5f5,stroke:#333
    style Image fill:#f5f5f5,stroke:#333
    style Results fill:#f5f5f5,stroke:#333
```

Sources:
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)

### 3.2 Converting Models to TorchServe Format

MMDetection provides the `mmdet2torchserve.py` tool to convert trained models into TorchServe's model archive (`.mar`) format:

```bash
python tools/deployment/mmdet2torchserve.py \
    ${CONFIG_FILE} \
    ${CHECKPOINT_FILE} \
    --output-folder ${MODEL_STORE} \
    --model-name ${MODEL_NAME}
```

The tool packages the model, config, and required metadata into a single archive file that TorchServe can load.

Sources:
- [tools/deployment/mmdet2torchserve.py:16-69](tools/deployment/mmdet2torchserve.py:16-69)
- [tools/deployment/mmdet2torchserve.py:72-102](tools/deployment/mmdet2torchserve.py:72-102)

### 3.3 Custom Handler for MMDetection Models

MMDetection provides a custom TorchServe handler (`MMdetHandler`) that implements the necessary methods for serving detection models:

| Method | Description |
|--------|-------------|
| `initialize()` | Sets up the model from the provided checkpoint and config |
| `preprocess()` | Converts input data (images) into the format required by the model |
| `inference()` | Performs object detection using the model |
| `postprocess()` | Formats the detection results into a client-friendly JSON response |

Sources:
- [tools/deployment/mmdet_handler.py:13-72](tools/deployment/mmdet_handler.py:13-72)

### 3.4 Testing TorchServe Deployments

MMDetection includes a `test_torchserver.py` script to test TorchServe deployments and compare results with direct Python inference to ensure consistency:

```bash
python tools/deployment/test_torchserver.py \
    ${IMAGE_FILE} \
    ${CONFIG_FILE} \
    ${CHECKPOINT_FILE} \
    ${MODEL_NAME} \
    --inference-addr=127.0.0.1:8080
```

Sources:
- [tools/deployment/test_torchserver.py:14-113](tools/deployment/test_torchserver.py:14-113)

## 4. Demo Applications

MMDetection provides demo applications that demonstrate how to use deployed models in common scenarios.

### 4.1 Image Demo

The `image_demo.py` script shows how to use a deployed model for inference on images:

```bash
python demo/image_demo.py \
    ${IMAGE_PATH} \
    ${CONFIG_OR_MODEL_NAME} \
    --weights ${CHECKPOINT_FILE} \
    --device cuda:0 \
    --pred-score-thr 0.3
```

This script uses the `DetInferencer` class, which offers a high-level interface to the inference API.

Sources:
- [demo/image_demo.py](demo/image_demo.py)
- [demo/image_demo.py:174-189](demo/image_demo.py:174-189)

### 4.2 DetInferencer Class

The `DetInferencer` class provides a high-level interface for inference that handles:

1. Model initialization
2. Input preprocessing
3. Inference execution
4. Result visualization and saving

```mermaid
flowchart TD
    subgraph "DetInferencer API Flow"
        Init["Initialize
        DetInferencer(model, weights, device)"]
        Input["Process Input
        (images, video, folder)"]
        Inference["Run Inference
        inference_detector()"]
        Output["Generate Output
        (visualizations, JSON)"]
    end

    Input --> Inference
    Init --> Inference
    Inference --> Output

    style Init fill:#f5f5f5,stroke:#333
    style Input fill:#f5f5f5,stroke:#333
    style Inference fill:#f5f5f5,stroke:#333
    style Output fill:#f5f5f5,stroke:#333
```

Sources:
- [mmdet/apis/__init__.py:2](mmdet/apis/__init__.py:2)
- [demo/image_demo.py:179-184](demo/image_demo.py:179-184)

## 5. Deployment Considerations

When deploying MMDetection models, consider the following factors:

### 5.1 Hardware and Device Selection

Models can be deployed on different devices by setting the `device` parameter:

```python
# CPU deployment
model = init_detector(config, checkpoint, device='cpu')

# GPU deployment
model = init_detector(config, checkpoint, device='cuda:0')
```

The model's performance can vary significantly based on the selected device.

Sources:
- [mmdet/apis/inference.py:26-116](mmdet/apis/inference.py:26-116)

### 5.2 Model Optimizations

For deployment, you may want to optimize your model:

1. **Batch processing**: For high-throughput applications, process multiple images in batches
2. **Quantization**: Reduce model precision to improve inference speed
3. **Model pruning**: Remove unnecessary parameters to create smaller models

### 5.3 Inference Parameters

Configure inference behavior with parameters such as:

- `score_thr`: Confidence threshold for filtering predictions
- `chunked_size`: For large-vocabulary detection models like GLIP with LVIS dataset
- Custom text prompts for text-guided object detection

Sources:
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py:3-6](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py:3-6)
- [demo/image_demo.py:88-144](demo/image_demo.py:88-144)

## 6. Summary

MMDetection provides a flexible set of tools for deploying models:

1. **Python Inference API**: For direct integration into Python applications
2. **TorchServe**: For web service deployments
3. **Demo Applications**: For quick testing and visualization

Choose the deployment method that best fits your application requirements, considering factors like latency, throughput, and integration needs.

For further customization and optimization, refer to the implementation details in the MMDetection codebase, particularly in the `mmdet/apis/inference.py` file and the `tools/deployment/` directory.

Sources:
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [demo/image_demo.py](demo/image_demo.py)

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [.dev_scripts/benchmark_valid_flops.py](.dev_scripts/benchmark_valid_flops.py)
- [.dev_scripts/gather_models.py](.dev_scripts/gather_models.py)
- [MANIFEST.in](MANIFEST.in)
- [configs/simple_copy_paste/metafile.yml](configs/simple_copy_paste/metafile.yml)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/models/layers/normed_predictor.py](mmdet/models/layers/normed_predictor.py)
- [mmdet/models/roi_heads/sparse_roi_head.py](mmdet/models/roi_heads/sparse_roi_head.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [mmdet/utils/util_random.py](mmdet/utils/util_random.py)
- [pytest.ini](pytest.ini)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/analyze_results.py](tools/analysis_tools/analyze_results.py)
- [tools/analysis_tools/benchmark.py](tools/analysis_tools/benchmark.py)
- [tools/analysis_tools/confusion_matrix.py](tools/analysis_tools/confusion_matrix.py)
- [tools/analysis_tools/eval_metric.py](tools/analysis_tools/eval_metric.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/analysis_tools/get_flops.py](tools/analysis_tools/get_flops.py)
- [tools/analysis_tools/optimize_anchors.py](tools/analysis_tools/optimize_anchors.py)
- [tools/analysis_tools/test_robustness.py](tools/analysis_tools/test_robustness.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)
- [tools/misc/print_config.py](tools/misc/print_config.py)
- [tools/model_converters/publish_model.py](tools/model_converters/publish_model.py)
- [tools/model_converters/upgrade_model_version.py](tools/model_converters/upgrade_model_version.py)
- [tools/model_converters/upgrade_ssd_version.py](tools/model_converters/upgrade_ssd_version.py)

</details>



MMDetection offers a comprehensive suite of tools for analysis, benchmarking, dataset preparation, model conversion, and deployment. This page documents the available utilities in the MMDetection codebase to help users extract insights from their models, convert between formats, analyze performance, and deploy their trained models.

This page focuses on standalone command-line utilities. For information about dataset preparation, see [Dataset Prepare](#5.3). For information about training and inference, see [Training](#6) and [Inference](#7) respectively.

## Overview of Available Tools

MMDetection provides a wide range of tools organized into the following categories:

```mermaid
flowchart TD
    subgraph "Tools Categories"
        A["Analysis Tools"] --> A1["Result Analysis"]
        A --> A2["Log Analysis"]
        A --> A3["Benchmarking"]
        A --> A4["Visualization"]
        A --> A5["Error Analysis"]
        A --> A6["Optimization"]
        
        B["Model Conversion Tools"] --> B1["Format Conversion"]
        B --> B2["Version Migration"]
        B --> B3["Publishing Tools"]
        
        C["Dataset Tools"] --> C1["Dataset Conversion"]
        C --> C2["Dataset Download"]
        C --> C3["Dataset Analysis"]
        
        D["Deployment Tools"] --> D1["Model Serving"]
        D --> D2["ONNX Conversion"]
        
        E["Miscellaneous"] --> E1["Config Utilities"]
        E --> E2["Development Helpers"]
    end
```

Sources: [docs/en/user_guides/useful_tools.md](), [tools/analysis_tools/analyze_results.py](), [tools/analysis_tools/benchmark.py](), [tools/model_converters/publish_model.py]()

## Analysis Tools

Analysis tools help you assess model performance, interpret results, and gain insights into your models' behavior.

### Log Analysis

The log analysis tool allows you to plot loss/mAP curves from training logs and calculate average training speed.

```shell
# Plot loss curves
python tools/analysis_tools/analyze_logs.py plot_curve ${LOG_FILE} [--keys ${KEYS}] [--title ${TITLE}] [--legend ${LEGEND}] [--out ${OUT_FILE}]

# Calculate training speed
python tools/analysis_tools/analyze_logs.py cal_train_time ${LOG_FILE} [--include-outliers]
```

**Example:**
```shell
# Plot classification and regression loss curves
python tools/analysis_tools/analyze_logs.py plot_curve log.json --keys loss_cls loss_bbox --out losses.pdf

# Compare bbox mAP from two runs
python tools/analysis_tools/analyze_logs.py plot_curve log1.json log2.json --keys bbox_mAP --legend run1 run2
```

Sources: [docs/en/user_guides/useful_tools.md:4-49](), [docs/zh_cn/user_guides/useful_tools.md:4-49]()

### Results Analysis

The results analysis tool calculates per-image mAP and visualizes the best and worst performing detections.

```shell
python tools/analysis_tools/analyze_results.py \
      ${CONFIG} \
      ${PREDICTION_PATH} \
      ${SHOW_DIR} \
      [--show] \
      [--wait-time ${WAIT_TIME}] \
      [--topk ${TOPK}] \
      [--show-score-thr ${SHOW_SCORE_THR}] \
      [--cfg-options ${CFG_OPTIONS}]
```

Arguments:
- `config`: Model config file path
- `prediction_path`: Path to prediction results (pickle format) from `tools/test.py`
- `show_dir`: Directory to save visualized images
- `--topk`: Number of top and bottom performing images to save (default: 20)
- `--show-score-thr`: Score threshold for detections (default: 0)

Sources: [docs/en/user_guides/useful_tools.md:51-112](), [tools/analysis_tools/analyze_results.py]()

### Performance Benchmarking

#### FLOPs and Parameters Calculation

Compute model complexity (FLOPs and parameter count):

```shell
python tools/analysis_tools/get_flops.py ${CONFIG_FILE} [--shape ${INPUT_SHAPE}]
```

Output example:
```
==============================
Input shape: (3, 1280, 800)
Flops: 239.32 GFLOPs
Params: 37.74 M
==============================
```

Notes:
- FLOPs depend on input shape (default: 1, 3, 1280, 800)
- Some operators like GN and custom operators may not be counted
- Two-stage detector FLOPs depend on proposal count

Sources: [docs/en/user_guides/useful_tools.md:362-386](), [tools/analysis_tools/get_flops.py]()

#### FPS Benchmarking

Measure model inference speed:

```shell
python -m torch.distributed.launch --nproc_per_node=1 --master_port=${PORT} tools/analysis_tools/benchmark.py \
    ${CONFIG} \
    [--checkpoint ${CHECKPOINT}] \
    [--repeat-num ${REPEAT_NUM}] \
    [--max-iter ${MAX_ITER}] \
    [--log-interval ${LOG_INTERVAL}] \
    --launcher pytorch
```

Sources: [docs/en/user_guides/useful_tools.md:481-501](), [tools/analysis_tools/benchmark.py]()

### Confusion Matrix

The confusion matrix tool analyzes detection results and generates a confusion matrix visualization.

```shell
python tools/analysis_tools/confusion_matrix.py ${CONFIG} ${DETECTION_RESULTS} ${SAVE_DIR} --show
```

Example output:

![Confusion Matrix Example]

Sources: [docs/en/user_guides/useful_tools.md:569-585](), [tools/analysis_tools/confusion_matrix.py]()

### Error Analysis for COCO

Analyze COCO results by different error categories:

```shell
python tools/analysis_tools/coco_error_analysis.py ${RESULT} ${OUT_DIR} [--ann ${ANN}] [--types ${TYPES[TYPES...]}]
```

Example:
```shell
# Analyze bbox errors
python tools/analysis_tools/coco_error_analysis.py \
       results.bbox.json \
       results \
       --ann=data/coco/annotations/instances_val2017.json
```

Sources: [docs/en/user_guides/useful_tools.md:213-254](), [docs/zh_cn/user_guides/useful_tools.md:213-254]()

### Robustness Testing

Evaluates model robustness against various corruptions like noise, blur, weather effects, etc.

```shell
python tools/analysis_tools/test_robustness.py ${CONFIG} ${CHECKPOINT} \
       --out ${OUTPUT_FILE} \
       --corruptions ${CORRUPTION_TYPES} \
       --severities ${SEVERITY_LEVELS}
```

Available corruption types:
- Individual: `gaussian_noise`, `shot_noise`, `impulse_noise`, `defocus_blur`, etc.
- Groups: `all`, `benchmark`, `noise`, `blur`, `weather`, `digital`

Sources: [docs/en/user_guides/useful_tools.md:475-478](), [tools/analysis_tools/test_robustness.py]()

### YOLO Anchor Optimization

Optimize anchor boxes for YOLO models using:
1. K-means clustering
2. Differential evolution

```shell
# Using k-means
python tools/analysis_tools/optimize_anchors.py ${CONFIG} --algorithm k-means --input-shape ${INPUT_SHAPE [WIDTH HEIGHT]} --output-dir ${OUTPUT_DIR}

# Using differential evolution
python tools/analysis_tools/optimize_anchors.py ${CONFIG} --algorithm differential_evolution --input-shape ${INPUT_SHAPE [WIDTH HEIGHT]} --output-dir ${OUTPUT_DIR}
```

Example:
```shell
python tools/analysis_tools/optimize_anchors.py configs/yolo/yolov3_d53_8xb8-320-273e_coco.py --algorithm differential_evolution --input-shape 608 608 --device cuda --output-dir work_dirs
```

Sources: [docs/en/user_guides/useful_tools.md:525-546](), [tools/analysis_tools/optimize_anchors.py]()

### Multi-Model Fusion

Fuse predictions from multiple models using Weighted Boxes Fusion (WBF):

```shell
python tools/analysis_tools/fuse_results.py \
       ${PRED_RESULTS} \
       [--annotation ${ANNOTATION}] \
       [--weights ${WEIGHTS}] \
       [--fusion-iou-thr ${FUSION_IOU_THR}] \
       [--skip-box-thr ${SKIP_BOX_THR}] \
       [--conf-type ${CONF_TYPE}] \
       [--eval-single ${EVAL_SINGLE}] \
       [--save-fusion-results ${SAVE_FUSION_RESULTS}] \
       [--out-dir ${OUT_DIR}]
```

Parameters:
- `--weights`: Model weights for fusion (default: equal weights)
- `--fusion-iou-thr`: IoU threshold for matching (default: 0.55)
- `--skip-box-thr`: Confidence threshold to exclude from fusion (default: 0)
- `--conf-type`: Confidence computation method (`avg`, `max`, `box_and_model_avg`, `absent_model_aware_avg`)

Sources: [docs/en/user_guides/useful_tools.md:114-186](), [tools/analysis_tools/fuse_results.py](), [mmdet/models/utils/wbf.py]()

### Evaluation Metrics

Run a standalone evaluation with specific metrics:

```shell
python tools/analysis_tools/eval_metric.py ${CONFIG} ${PKL_RESULTS} [--cfg-options ${CFG_OPTIONS}]
```

Sources: [docs/en/user_guides/useful_tools.md:505-513](), [tools/analysis_tools/eval_metric.py]()

### Separated & Occluded Mask Metric

Evaluate detection of occluded vs separated instances:

```shell
python tools/analysis_tools/coco_occluded_separated_recall.py results.pkl --out occluded_separated_recall.json
```

Sample output:
```
+-----------+--------+-------------+
| mask type | recall | num correct |
+-----------+--------+-------------+
| occluded  | 58.79% | 3263        |
| separated | 31.94% | 1125        |
+-----------+--------+-------------+
```

Sources: [docs/en/user_guides/useful_tools.md:587-636]()

## Visualization Tools

### Dataset Visualization

Browse dataset images and annotations visually:

```shell
python tools/analysis_tools/browse_dataset.py ${CONFIG} [--output-dir ${OUTPUT_DIR}] [--not-show] [--show-interval ${SHOW_INTERVAL}]
```

Sources: [docs/en/user_guides/useful_tools.md:189-198]()

### Model Visualization

Visualize model architecture by first converting to ONNX format (limited support, RetinaNet supported).

Sources: [docs/en/user_guides/useful_tools.md:200-207]()

### Detection Result Visualization

MMDetection also offers [DetVisGUI](https://github.com/Chien-Hung/DetVisGUI/tree/mmdetection) for lightweight visualization of detection results.

Sources: [docs/en/user_guides/useful_tools.md:209-210]()

## Model Conversion Tools

```mermaid
flowchart TD
    subgraph "Model Conversion Workflow"
        A["MMDetection Models"] -->|"publish_model.py"| B["Deployable Models"]
        A -->|"regnet2mmdet.py"| A
        A -->|"detectron2pytorch.py"| A
        A -->|"upgrade_model_version.py"| A
        A -->|"upgrade_ssd_version.py"| A
        
        B -->|"mmdet2torchserve.py"| C["TorchServe Model"]
        
        A -->|"ONNX Conversion"| D["ONNX Model"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [docs/en/user_guides/useful_tools.md:389-445](), [tools/model_converters/publish_model.py]()

### Model Publishing

Prepare a model for publication:

```shell
python tools/model_converters/publish_model.py ${INPUT_FILENAME} ${OUTPUT_FILENAME}
```

This tool:
1. Converts model weights to CPU tensors
2. Removes optimizer states
3. Computes and appends checksum to filename

Example:
```shell
python tools/model_converters/publish_model.py work_dirs/faster_rcnn/latest.pth faster_rcnn_r50_fpn_1x_20190801.pth
```

Output: `faster_rcnn_r50_fpn_1x_20190801-{hash id}.pth`

Sources: [docs/en/user_guides/useful_tools.md:423-445](), [tools/model_converters/publish_model.py]()

### Model Version Migration

#### MMDetection 1.x to 2.x

```shell
python tools/model_converters/upgrade_model_version.py ${IN_FILE} ${OUT_FILE} [--num-classes NUM_CLASSES]
```

#### RegNet to MMDetection

```shell
python tools/model_converters/regnet2mmdet.py ${SRC} ${DST}
```

#### Detectron ResNet to PyTorch

```shell
python tools/model_converters/detectron2pytorch.py ${SRC} ${DST} ${DEPTH}
```

#### SSD Version Upgrade

```shell
python tools/model_converters/upgrade_ssd_version.py ${IN_FILE} ${OUT_FILE}
```

Sources: [docs/en/user_guides/useful_tools.md:394-421](), [tools/model_converters/upgrade_model_version.py](), [tools/model_converters/upgrade_ssd_version.py]()

## Dataset Tools

### Dataset Conversion

Convert between dataset formats:

```shell
# Convert Cityscapes to COCO format
python tools/dataset_converters/cityscapes.py ${CITYSCAPES_PATH} [--img-dir ${IMG_DIR}] [--gt-dir ${GT_DIR}] [-o ${OUT_DIR}] [--nproc ${NPROC}]

# Convert Pascal VOC to COCO format
python tools/dataset_converters/pascal_voc.py ${DEVKIT_PATH} [-o ${OUT_DIR}]
```

Sources: [docs/en/user_guides/useful_tools.md:447-454]()

### Dataset Download

Download common datasets:

```shell
# Download COCO 2017
python tools/misc/download_dataset.py --dataset-name coco2017

# Download Pascal VOC 2007
python tools/misc/download_dataset.py --dataset-name voc2007

# Download LVIS
python tools/misc/download_dataset.py --dataset-name lvis
```

For users in China, datasets can also be downloaded from [OpenDataLab](https://opendatalab.com/?source=OpenMMLab%20GitHub).

Sources: [docs/en/user_guides/useful_tools.md:456-472](), [docs/zh_cn/user_guides/dataset_prepare.md:282-309]()

## Deployment Tools

### Model Serving with TorchServe

MMDetection supports deploying models via TorchServe:

#### 1. Install TorchServe

```shell
python -m pip install torchserve torch-model-archiver torch-workflow-archiver nvgpu
```

#### 2. Convert to TorchServe format

```shell
python tools/deployment/mmdet2torchserve.py ${CONFIG_FILE} ${CHECKPOINT_FILE} \
--output-folder ${MODEL_STORE} \
--model-name ${MODEL_NAME}
```

#### 3. Start TorchServe

```shell
torchserve --start --ncs \
  --model-store ${MODEL_STORE} \
  --models ${MODEL_NAME}.mar
```

#### 4. Test deployment

```shell
curl -O https://raw.githubusercontent.com/pytorch/serve/master/docs/images/3dogs.jpg
curl http://127.0.0.1:8080/predictions/${MODEL_NAME} -T 3dogs.jpg
```

#### 5. Compare with PyTorch results

```shell
python tools/deployment/test_torchserver.py ${IMAGE_FILE} ${CONFIG_FILE} ${CHECKPOINT_FILE} ${MODEL_NAME} \
[--inference-addr ${INFERENCE_ADDR}] [--device ${DEVICE}] [--score-thr ${SCORE_THR}]
```

Sources: [docs/en/user_guides/useful_tools.md:256-358]()

## Miscellaneous Utilities

### Config Examination

Print full configurations with expanded imports:

```shell
python tools/misc/print_config.py ${CONFIG} [--options ${OPTIONS}]
```

Sources: [docs/en/user_guides/useful_tools.md:515-522](), [tools/misc/print_config.py]()

### Model Collection

`tools/gather_models.py` helps collect benchmark models:

```shell
python tools/misc/gather_models.py ${ROOT} --out ${OUT_DIR} [--best]
```

This utility:
1. Finds all models in a directory
2. Converts checkpoints to a standardized format
3. Collects metrics and generates metadata files

Sources: [.dev_scripts/gather_models.py]()

## Tool Calling Workflow

The diagram below illustrates the typical workflow for using MMDetection tools:

```mermaid
flowchart TD
    subgraph "Model Development Lifecycle"
        A["Data Preparation"] --> B["Training"]
        B --> C["Evaluation"]
        C --> D["Analysis"]
        D --> E["Deployment"]
        
        A1["Dataset Download/Convert<br>download_dataset.py<br>dataset_converters/*.py"] --> A
        A2["Dataset Visualization<br>browse_dataset.py"] --> A
        
        B1["Config Examination<br>print_config.py"] --> B
        B2["Anchor Optimization<br>optimize_anchors.py"] --> B
        
        C1["Testing<br>test.py"] --> C
        C2["Evaluation<br>eval_metric.py"] --> C
        
        D1["Results Analysis<br>analyze_results.py"] --> D
        D2["Log Analysis<br>analyze_logs.py"] --> D
        D3["Error Analysis<br>coco_error_analysis.py"] --> D
        D4["Robustness Testing<br>test_robustness.py"] --> D
        D5["Confusion Matrix<br>confusion_matrix.py"] --> D
        D6["Model Complexity<br>get_flops.py"] --> D
        D7["Benchmarking<br>benchmark.py"] --> D
        
        E1["Model Publication<br>publish_model.py"] --> E
        E2["Model Conversion<br>model_converters/*.py"] --> E
        E3["Model Serving<br>mmdet2torchserve.py"] --> E
    end
```

Sources: [docs/en/user_guides/useful_tools.md]()

## Development Tools

These tools are primarily for MMDetection developers:

### Memory Profiler Hook

```python
custom_hooks = [
    dict(type='MemoryProfilerHook', interval=50)
]
```

This hook monitors memory usage during training, helping detect memory leaks and abnormal memory consumption.

Sample output:
```
The system has 250 GB (246360 MB + 9407 MB) of memory and 8 GB (5740 MB + 2452 MB) of swap memory in total. Currently 9407 MB (4.4%) of memory and 5740 MB (29.9%) of swap memory were consumed. And the current training process consumed 5434 MB of memory.
```

Sources: [docs/en/user_guides/useful_hooks.md:10-33](), [docs/zh_cn/user_guides/useful_hooks.md:10-35]()

### Check Invalid Loss Hook

```python
custom_hooks = [
    dict(type='CheckInvalidLossHook', interval=50)
]
```

This hook monitors for NaN or infinite losses during training.

Sources: [docs/en/user_guides/useful_hooks.md:45-103](), [docs/zh_cn/user_guides/useful_hooks.md:47-107]()

### Additional Development Hooks

MMDetection also provides specialized hooks like:
- `NumClassCheckHook`: Verifies class count consistency 
- `SetEpochInfoHook`: Updates epoch information
- `SyncNormHook`: Synchronizes normalization layers
- `YOLOXLrUpdaterHook`: Special learning rate updater for YOLOX
- `YOLOXModeSwitchHook`: Handles YOLOX training mode switching

Sources: [docs/en/user_guides/useful_hooks.md:6-44]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [.dev_scripts/benchmark_valid_flops.py](.dev_scripts/benchmark_valid_flops.py)
- [.dev_scripts/gather_models.py](.dev_scripts/gather_models.py)
- [MANIFEST.in](MANIFEST.in)
- [configs/simple_copy_paste/metafile.yml](configs/simple_copy_paste/metafile.yml)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/models/layers/normed_predictor.py](mmdet/models/layers/normed_predictor.py)
- [mmdet/models/roi_heads/sparse_roi_head.py](mmdet/models/roi_heads/sparse_roi_head.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/analyze_results.py](tools/analysis_tools/analyze_results.py)
- [tools/analysis_tools/benchmark.py](tools/analysis_tools/benchmark.py)
- [tools/analysis_tools/confusion_matrix.py](tools/analysis_tools/confusion_matrix.py)
- [tools/analysis_tools/eval_metric.py](tools/analysis_tools/eval_metric.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/analysis_tools/get_flops.py](tools/analysis_tools/get_flops.py)
- [tools/analysis_tools/optimize_anchors.py](tools/analysis_tools/optimize_anchors.py)
- [tools/analysis_tools/test_robustness.py](tools/analysis_tools/test_robustness.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)
- [tools/misc/print_config.py](tools/misc/print_config.py)
- [tools/model_converters/publish_model.py](tools/model_converters/publish_model.py)
- [tools/model_converters/upgrade_model_version.py](tools/model_converters/upgrade_model_version.py)
- [tools/model_converters/upgrade_ssd_version.py](tools/model_converters/upgrade_ssd_version.py)

</details>



Analysis tools in MMDetection provide a comprehensive suite of utilities for evaluating, analyzing, and optimizing object detection models. These tools help researchers and practitioners understand model performance, diagnose issues, and extract insights from the training and inference processes.

## Overview

MMDetection offers a diverse set of analysis tools that can be broadly categorized into several groups:

1. **Log Analysis** - Tools for parsing and visualizing training logs
2. **Result Analysis** - Tools for evaluating detection results
3. **Model Complexity Analysis** - Tools for measuring FLOPs and parameters
4. **Visualization Tools** - Tools for visualizing model predictions and datasets
5. **Error Analysis** - Tools for analyzing error patterns
6. **Benchmarking** - Tools for benchmarking model performance
7. **Optimization Tools** - Tools for optimizing model hyperparameters

The analysis tools are primarily located in the `tools/analysis_tools/` directory and are designed to be executed from the command line.

Sources:
- [docs/en/user_guides/useful_tools.md:1-14]()
- [tools/analysis_tools/analyze_logs.py]()
- [tools/analysis_tools/analyze_results.py]()
- [tools/analysis_tools/get_flops.py]()

## Log Analysis

The log analysis tools help you extract and visualize valuable information from training logs, such as loss curves, accuracy metrics, and training speed.

### Plot Curves

The `analyze_logs.py` script can plot loss/mAP curves based on training logs:

```shell
python tools/analysis_tools/analyze_logs.py plot_curve [--keys ${KEYS}] [--eval-interval ${EVALUATION_INTERVAL}] [--title ${TITLE}] [--legend ${LEGEND}] [--backend ${BACKEND}] [--style ${STYLE}] [--out ${OUT_FILE}]
```

For example, to plot the classification and regression loss:

```shell
python tools/analysis_tools/analyze_logs.py plot_curve log.json --keys loss_cls loss_bbox --out losses.pdf
```

### Calculate Training Speed

You can also calculate the average training speed with:

```shell
python tools/analysis_tools/analyze_logs.py cal_train_time log.json [--include-outliers]
```

This outputs statistics about training time per epoch and per iteration.

Sources:
- [docs/en/user_guides/useful_tools.md:4-49]()
- [tools/analysis_tools/analyze_logs.py]()

## Result Analysis

### Single Image mAP Analysis

The `analyze_results.py` tool helps calculate per-image mAP and save or display images with the best and worst performance:

```shell
python tools/analysis_tools/analyze_results.py \
      ${CONFIG} \
      ${PREDICTION_PATH} \
      ${SHOW_DIR} \
      [--show] \
      [--wait-time ${WAIT_TIME}] \
      [--topk ${TOPK}] \
      [--show-score-thr ${SHOW_SCORE_THR}] \
      [--cfg-options ${CFG_OPTIONS}]
```

This tool processes a model's output predictions and sorts images by performance, saving the top-k and bottom-k performing images for visual inspection.

#### Key functionality of the ResultVisualizer class

```mermaid
classDiagram
    class ResultVisualizer {
        -show: bool
        -wait_time: float
        -score_thr: float
        -runner: Runner
        -visualizer: DetLocalVisualizer
        -evaluator: Evaluator
        +__init__(show, wait_time, score_thr, runner)
        +_save_image_gts_results(dataset, results, performances, out_dir, task)
        +evaluate_and_show(dataset, results, topk, show_dir)
        +detection_evaluate(dataset, results, topk, eval_fn)
        +panoptic_evaluate(dataset, results, topk)
    }
```

The `ResultVisualizer` class handles the visualization of detection results, including:
1. Evaluating model performance on each image
2. Sorting images by performance
3. Visualizing ground truth and predictions
4. Saving the results to specified directories

Sources:
- [docs/en/user_guides/useful_tools.md:51-112]()
- [tools/analysis_tools/analyze_results.py:74-313]()

### Result Fusion

MMDetection provides tools for fusing predictions from multiple models using the Weighted Boxes Fusion (WBF) method:

```shell
python tools/analysis_tools/fuse_results.py \
       ${PRED_RESULTS} \
       [--annotation ${ANNOTATION}] \
       [--weights ${WEIGHTS}] \
       [--fusion-iou-thr ${FUSION_IOU_THR}] \
       [--skip-box-thr ${SKIP_BOX_THR}] \
       [--conf-type ${CONF_TYPE}] \
       [--eval-single ${EVAL_SINGLE}] \
       [--save-fusion-results ${SAVE_FUSION_RESULTS}] \
       [--out-dir ${OUT_DIR}]
```

This tool allows you to combine predictions from different models to potentially improve overall detection performance.

Sources:
- [docs/en/user_guides/useful_tools.md:114-186]()
- [tools/analysis_tools/fuse_results.py]()
- [mmdet/models/utils/wbf.py]()

## Error Analysis

### COCO Error Analysis

MMDetection includes a tool for analyzing COCO results by category and different error types:

```shell
python tools/analysis_tools/coco_error_analysis.py ${RESULT} ${OUT_DIR} [-h] [--ann ${ANN}] [--types ${TYPES[TYPES...]}]
```

This tool helps you understand common error patterns in your model's predictions, such as localization errors, classification errors, or background false positives.

### Confusion Matrix

The `confusion_matrix.py` tool analyzes detection results and generates a confusion matrix:

```shell
python tools/analysis_tools/confusion_matrix.py ${CONFIG} ${PREDICTION_PATH} ${SAVE_DIR} [--show] [--color-theme ${COLOR_THEME}] [--score-thr ${SCORE_THR}] [--tp-iou-thr ${TP_IOU_THR}] [--nms-iou-thr ${NMS_IOU_THR}]
```

The confusion matrix visualizes how often each class is correctly predicted or confused with other classes.

```mermaid
flowchart TD
    subgraph "Confusion Matrix Generation"
        A["Load Predictions\nand Config"]
        B["Initialize Matrix\nnum_classes x num_classes"]
        C["Analyze Each Image"]
        D["Process Detection Results"]
        E["Calculate IoU with GT"]
        F["Update Confusion Matrix"]
        G["Normalize and Plot Matrix"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources:
- [docs/en/user_guides/useful_tools.md:212-254]()
- [tools/analysis_tools/confusion_matrix.py]()

## Model Complexity Analysis

### FLOPs and Parameters Calculation

The `get_flops.py` tool helps you measure the computational complexity of your model:

```shell
python tools/analysis_tools/get_flops.py ${CONFIG_FILE} [--shape ${INPUT_SHAPE}]
```

This tool calculates:
1. The number of floating-point operations (FLOPs)
2. The total number of parameters in the model

It's useful for understanding model complexity and comparing efficiency between different architectures.

```mermaid
flowchart TD
    A["Parse Config File"] --> B["Build Model"]
    B --> C["Create Input Tensor"]
    C --> D["Get FLOPs and Params\nusing get_model_complexity_info()"]
    D --> E["Format and Display Results"]
    
    subgraph "FLOPs Calculation Process"
        D1["Initialize Handlers"]
        D2["Register Hooks"]
        D3["Forward Pass"]
        D4["Accumulate FLOPs/Params"]
        D5["Return Results"]
        
        D1 --> D2 --> D3 --> D4 --> D5
    end
    
    D --> D1
```

Notes:
- FLOPs are dependent on input shape (default: 1, 3, 1280, 800)
- Some operators (like GN and custom ops) might not be counted accurately
- For two-stage detectors, FLOPs depend on the number of proposals

Sources:
- [docs/en/user_guides/useful_tools.md:361-386]()
- [tools/analysis_tools/get_flops.py]()

## Benchmarking

### FPS Benchmarking

The `benchmark.py` tool helps measure the inference speed of models in frames per second (FPS):

```shell
python -m torch.distributed.launch --nproc_per_node=1 --master_port=${PORT} tools/analysis_tools/benchmark.py \
    ${CONFIG} \
    [--checkpoint ${CHECKPOINT}] \
    [--repeat-num ${REPEAT_NUM}] \
    [--max-iter ${MAX_ITER}] \
    [--log-interval ${LOG_INTERVAL}] \
    --launcher pytorch
```

This tool provides a standardized way to measure model inference speed, which includes both forward pass and post-processing time.

### Robustness Benchmarking

The `test_robustness.py` tool allows you to evaluate model robustness against common image corruptions:

```shell
python tools/analysis_tools/test_robustness.py ${CONFIG} ${CHECKPOINT} --corruptions ${CORRUPTIONS} --severities ${SEVERITIES}
```

It supports different corruption types:
- Noise: gaussian_noise, shot_noise, impulse_noise
- Blur: defocus_blur, glass_blur, motion_blur, zoom_blur
- Weather: snow, frost, fog, brightness
- Digital: contrast, elastic_transform, pixelate, jpeg_compression

This helps assess how well models perform under various image quality degradations.

Sources:
- [docs/en/user_guides/useful_tools.md:474-501]()
- [tools/analysis_tools/benchmark.py]()
- [tools/analysis_tools/test_robustness.py]()

## Advanced Analysis Tools

### Anchor Optimization

MMDetection provides tools for optimizing anchor configurations, particularly useful for YOLO-style detectors:

```shell
python tools/analysis_tools/optimize_anchors.py ${CONFIG} --algorithm k-means --input-shape ${INPUT_SHAPE} --output-dir ${OUTPUT_DIR}
```

The anchor optimization includes two methods:
1. **K-means clustering** - Groups the ground truth boxes into clusters
2. **Differential evolution** - Uses an evolutionary algorithm to optimize anchors

```mermaid
flowchart TD
    subgraph "Anchor Optimization Process"
        A["Dataset Analysis"] --> B["Extract Ground Truth Boxes"]
        B --> C["Resize to Input Shape"]
        
        C --> D1["K-means Method"] & D2["Differential Evolution Method"]
        
        D1 --> E1["Initialize Random Clusters"]
        E1 --> F1["Assign Boxes to Clusters"]
        F1 --> G1["Update Cluster Centers"]
        G1 --> H1["Check Convergence"]
        H1 --> |"No"| F1
        H1 --> |"Yes"| I["Output Optimized Anchors"]
        
        D2 --> E2["Initialize Population"]
        E2 --> F2["Mutate and Recombine"]
        F2 --> G2["Evaluate Fitness"]
        G2 --> H2["Select Best Candidates"]
        H2 --> |"Not Converged"| F2
        H2 --> |"Converged"| I
    end
```

Sources:
- [docs/en/user_guides/useful_tools.md:524-546]()
- [tools/analysis_tools/optimize_anchors.py]()

### COCO Occluded and Separated Mask Metrics

MMDetection includes tools for evaluating detection performance on occluded objects:

```shell
python tools/analysis_tools/coco_occluded_separated_recall.py results.pkl --out occluded_separated_recall.json
```

This specialized evaluation helps understand how well models perform on challenging cases like occluded objects or separated object parts.

Sources:
- [docs/en/user_guides/useful_tools.md:587-636]()

## Other Useful Tools

### Dataset Conversion

MMDetection provides tools to convert datasets to COCO format:

```shell
python tools/dataset_converters/cityscapes.py ${CITYSCAPES_PATH} [-h] [--img-dir ${IMG_DIR}] [--gt-dir ${GT_DIR}] [-o ${OUT_DIR}] [--nproc ${NPROC}]
python tools/dataset_converters/pascal_voc.py ${DEVKIT_PATH} [-h] [-o ${OUT_DIR}]
```

### Dataset Download

Tools for downloading popular datasets:

```shell
python tools/misc/download_dataset.py --dataset-name coco2017
python tools/misc/download_dataset.py --dataset-name voc2007
python tools/misc/download_dataset.py --dataset-name lvis
```

### Config Printing

A utility to print the entire configuration with all imports expanded:

```shell
python tools/misc/print_config.py ${CONFIG} [-h] [--options ${OPTIONS [OPTIONS...]}]
```

Sources:
- [docs/en/user_guides/useful_tools.md:429-522]()
- [tools/misc/print_config.py]()

## Relationship Between Analysis Tools

The following diagram illustrates the relationships between the different analysis tools in MMDetection:

```mermaid
graph TD
    subgraph "Analysis Tools Ecosystem"
        direction TB
        
        A["Model Training"] --> B["Training Logs"]
        A --> C["Checkpoint Files"]
        A --> D["Prediction Results"]
        
        B --> E["analyze_logs.py\nLog Analysis"]
        C --> F["get_flops.py\nModel Complexity"]
        C --> G["benchmark.py\nSpeed Benchmark"]
        C --> H["test_robustness.py\nRobustness Testing"]
        D --> I["analyze_results.py\nResult Analysis"]
        D --> J["confusion_matrix.py\nConfusion Matrix"]
        D --> K["coco_error_analysis.py\nError Analysis"]
        D --> L["fuse_results.py\nResult Fusion"]
        
        M["Dataset Files"] --> N["optimize_anchors.py\nAnchor Optimization"]
        M --> O["browse_dataset.py\nDataset Visualization"]
        
        P["Hyperparameters"] --> N
    end
    
    style A fill:#f9f,stroke:#333
    style B fill:#ccf,stroke:#333
    style C fill:#ccf,stroke:#333
    style D fill:#ccf,stroke:#333
    style M fill:#ccf,stroke:#333
```

This diagram shows the flow of data between different components of the analysis ecosystem and how the various tools interact with model outputs and training artifacts.

Sources:
- [docs/en/user_guides/useful_tools.md]()
- [tools/analysis_tools/]()

## Command-Line Tools Reference

The following table summarizes the command-line tools available for analysis:

| Tool | Purpose | Main Arguments | Output |
|------|---------|----------------|--------|
| `analyze_logs.py` | Extract metrics from logs | log files, keys to plot | Loss/accuracy curves, training speed |
| `analyze_results.py` | Analyze detection results | config, prediction file | Visualized detection results, per-image metrics |
| `get_flops.py` | Calculate model complexity | config file, input shape | FLOPs, parameters count |
| `confusion_matrix.py` | Generate confusion matrix | config, prediction file | Confusion matrix visualization |
| `benchmark.py` | Measure inference speed | config, checkpoint | FPS statistics |
| `test_robustness.py` | Test model robustness | config, checkpoint, corruption types | Performance under different corruptions |
| `optimize_anchors.py` | Optimize anchor boxes | config, algorithm | Optimized anchor configurations |
| `fuse_results.py` | Fuse multiple model results | prediction files | Fused detection results |
| `coco_error_analysis.py` | Analyze error patterns | result file, annotation | Error analysis by category |

Sources:
- [docs/en/user_guides/useful_tools.md]()

## Implementation Details

The analysis tools are implemented with a consistent structure that follows MMDetection's design philosophy. They typically:

1. Parse command-line arguments
2. Load configuration files
3. Build necessary components (models, datasets, etc.)
4. Perform analysis or evaluation
5. Save or display results

Most tools leverage the core functionality of MMEngine and MMDetection, such as the Runner, Evaluator, and Visualizer components.

```mermaid
sequenceDiagram
    participant User
    participant Script as "Analysis Script"
    participant Config as "Config System"
    participant Registry as "Registry"
    participant Engine as "MMEngine Components"
    participant Output as "Output Handler"
    
    User->>Script: Run with arguments
    Script->>Config: Load and parse config
    Script->>Registry: Build components
    Script->>Engine: Perform analysis
    Engine->>Output: Generate results
    Output->>User: Display/save results
```

This sequence diagram illustrates the typical flow of execution for analysis tools, showing how they integrate with MMDetection's core components.

Sources:
- [tools/analysis_tools/analyze_results.py]()
- [tools/analysis_tools/get_flops.py]()
- [tools/analysis_tools/benchmark.py]()

## Conclusion

MMDetection's analysis tools provide a comprehensive suite for evaluating, understanding, and optimizing object detection models. These tools help researchers and practitioners extract insights from model performance, diagnose issues, and make informed decisions to improve their models.

By leveraging these tools, users can:
- Track training progress and analyze learning dynamics
- Understand model complexity and computational requirements
- Identify error patterns and areas for improvement
- Compare performance across different models
- Optimize model hyperparameters
- Visualize and interpret model predictions

The suite of analysis tools is an essential component of the MMDetection ecosystem, facilitating research and development in the field of object detection.

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/test.yml](.circleci/test.yml)
- [.dev_scripts/benchmark_valid_flops.py](.dev_scripts/benchmark_valid_flops.py)
- [.dev_scripts/gather_models.py](.dev_scripts/gather_models.py)
- [MANIFEST.in](MANIFEST.in)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/simple_copy_paste/metafile.yml](configs/simple_copy_paste/metafile.yml)
- [dataset-index.yml](dataset-index.yml)
- [demo/demo_multi_model.py](demo/demo_multi_model.py)
- [demo/image_demo.py](demo/image_demo.py)
- [docs/en/user_guides/dataset_prepare.md](docs/en/user_guides/dataset_prepare.md)
- [docs/en/user_guides/useful_hooks.md](docs/en/user_guides/useful_hooks.md)
- [docs/en/user_guides/useful_tools.md](docs/en/user_guides/useful_tools.md)
- [docs/zh_cn/user_guides/dataset_prepare.md](docs/zh_cn/user_guides/dataset_prepare.md)
- [docs/zh_cn/user_guides/useful_hooks.md](docs/zh_cn/user_guides/useful_hooks.md)
- [docs/zh_cn/user_guides/useful_tools.md](docs/zh_cn/user_guides/useful_tools.md)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/layers/normed_predictor.py](mmdet/models/layers/normed_predictor.py)
- [mmdet/models/roi_heads/sparse_roi_head.py](mmdet/models/roi_heads/sparse_roi_head.py)
- [mmdet/models/utils/wbf.py](mmdet/models/utils/wbf.py)
- [tests/test_models/test_seg_heads/test_panoptic_fpn_head.py](tests/test_models/test_seg_heads/test_panoptic_fpn_head.py)
- [tools/analysis_tools/analyze_results.py](tools/analysis_tools/analyze_results.py)
- [tools/analysis_tools/benchmark.py](tools/analysis_tools/benchmark.py)
- [tools/analysis_tools/confusion_matrix.py](tools/analysis_tools/confusion_matrix.py)
- [tools/analysis_tools/eval_metric.py](tools/analysis_tools/eval_metric.py)
- [tools/analysis_tools/fuse_results.py](tools/analysis_tools/fuse_results.py)
- [tools/analysis_tools/get_flops.py](tools/analysis_tools/get_flops.py)
- [tools/analysis_tools/optimize_anchors.py](tools/analysis_tools/optimize_anchors.py)
- [tools/analysis_tools/test_robustness.py](tools/analysis_tools/test_robustness.py)
- [tools/dataset_converters/scripts/preprocess_coco2017.sh](tools/dataset_converters/scripts/preprocess_coco2017.sh)
- [tools/dataset_converters/scripts/preprocess_voc2007.sh](tools/dataset_converters/scripts/preprocess_voc2007.sh)
- [tools/dataset_converters/scripts/preprocess_voc2012.sh](tools/dataset_converters/scripts/preprocess_voc2012.sh)
- [tools/misc/print_config.py](tools/misc/print_config.py)
- [tools/model_converters/publish_model.py](tools/model_converters/publish_model.py)
- [tools/model_converters/upgrade_model_version.py](tools/model_converters/upgrade_model_version.py)
- [tools/model_converters/upgrade_ssd_version.py](tools/model_converters/upgrade_ssd_version.py)

</details>



This page documents the various visualization tools available in MMDetection for dataset exploration, model architecture inspection, and detection result analysis. These tools are essential for researchers and developers to debug models, analyze performance, and present results effectively.

## Overview of Visualization Capabilities

MMDetection provides several visualization tools for different purposes:

1. **Dataset Visualization**: Helps users examine datasets with annotations
2. **Model Visualization**: Allows inspection of model architecture 
3. **Result Visualization**: Provides tools for visualizing detection outputs
4. **Analysis Visualization**: Supports performance analysis through visual aids

The following diagram shows the relationships between different visualization components:

```mermaid
graph TD
    subgraph "Visualization Tools"
        DatasetVis["Dataset Visualization"]
        ModelVis["Model Visualization"]
        ResultVis["Result Visualization"]
        AnalysisVis["Analysis Visualization"]
    end
    
    subgraph "Core Components"
        DatasetVis --> BrowseDataset["browse_dataset.py"]
        ModelVis --> ONNXConversion["ONNX Conversion"]
        ResultVis --> ImageDemo["DetInferencer/image_demo.py"]
        ResultVis --> DetVisGUI["DetVisGUI Project"]
        AnalysisVis --> AnalyzeResults["analyze_results.py"]
        AnalysisVis --> ConfusionMatrix["confusion_matrix.py"]
        AnalysisVis --> ErrorAnalysis["coco_error_analysis.py"]
    end
    
    subgraph "Output Types"
        BrowseDataset --> DatasetImages["Visualized Dataset Images"]
        ONNXConversion --> ModelArchitecture["Model Architecture Diagram"]
        ImageDemo --> AnnotatedImages["Annotated Detection Images"]
        AnalyzeResults --> TopKResults["Top/Bottom K Results"]
        ConfusionMatrix --> MatrixPlot["Confusion Matrix Plots"]
        ErrorAnalysis --> ErrorPlots["Error Analysis Plots"]
    end
```

Sources: [docs/en/user_guides/useful_tools.md:188-210](), [tools/analysis_tools/analyze_results.py](), [tools/analysis_tools/confusion_matrix.py]()

## Dataset Visualization

The `browse_dataset.py` tool allows users to visually inspect images and their annotations from a dataset. This helps in verifying the correctness of dataset preparation and understanding the ground truth annotations.

### Usage

```shell
python tools/analysis_tools/browse_dataset.py ${CONFIG} \
    [--skip-type ${SKIP_TYPE[SKIP_TYPE...]}] \
    [--output-dir ${OUTPUT_DIR}] \
    [--not-show] \
    [--show-interval ${SHOW_INTERVAL}]
```

Where:
- `CONFIG`: Path to the config file that specifies the dataset
- `--skip-type`: Optional types of annotations to skip
- `--output-dir`: Directory to save the visualization images
- `--not-show`: Do not show images, only save them
- `--show-interval`: Interval of showing images (seconds)

The tool loads the dataset specified in the config file, applies the data processing pipeline, and visualizes each sample with its annotations.

Sources: [docs/en/user_guides/useful_tools.md:189-195]()

## Model Visualization

### ONNX Conversion for Visualization

To visualize model architecture, MMDetection supports converting models to ONNX format, which can then be visualized using tools like [Netron](https://github.com/lutzroeder/netron).

The conversion requires using the MMDeploy package, which provides tools for converting MMDetection models to ONNX format. Currently, this support is experimental, and only certain model types are fully supported.

Sources: [docs/en/user_guides/useful_tools.md:200-206]()

## Result Visualization

### Image Demo

The `image_demo.py` script provides a straightforward way to perform inference on images and visualize the results. It uses the `DetInferencer` class which handles the entire pipeline from loading the model to visualizing the detection results.

```mermaid
flowchart TD
    subgraph "Detection Visualization Process"
        Input["Input Image(s)"] --> Inferencer["DetInferencer"]
        Model["Model Config/Checkpoint"] --> Inferencer
        TextPrompt["Optional Text Prompt"] --> Inferencer
        
        Inferencer --> InitDetector["init_detector()"]
        Inferencer --> InferenceDetector["inference_detector()"]
        
        InitDetector --> ModelLoaded["Loaded Model"]
        ModelLoaded --> InferenceDetector
        
        InferenceDetector --> Detection["Detection Results"]
        Detection --> Visualization["Visualization"]
        
        Visualization --> Display["Display Results"]
        Visualization --> SaveImage["Save Result Images"]
        Visualization --> SavePredictions["Save Prediction Data"]
    end
```

#### Basic Usage

```shell
# Using a pre-defined model alias
python demo/image_demo.py demo/demo.jpg rtmdet-s

# Using a custom config and checkpoint
python demo/image_demo.py demo/demo.jpg \
    configs/rtmdet/rtmdet_s_8xb32-300e_coco.py \
    --weights rtmdet_s_8xb32-300e_coco_20220905_161602-387a891e.pth

# For grounding models with text prompts
python demo/image_demo.py demo/demo.jpg \
    glip_atss_swin-t_a_fpn_dyhead_pretrain_obj365 \
    --texts "a red car in the upper right corner"
```

The script supports several important parameters:

| Parameter | Description |
|-----------|-------------|
| `--weights` | Checkpoint file if the first argument is a config file |
| `--out-dir` | Directory to save results (default: 'outputs') |
| `--texts` | Text prompts for grounding models |
| `--device` | Device for inference (default: 'cuda:0') |
| `--pred-score-thr` | Score threshold for visualization (default: 0.3) |
| `--show` | Display the visualization results |
| `--no-save-vis` | Do not save visualization results |
| `--no-save-pred` | Do not save prediction results |
| `--palette` | Color palette for visualization |

Sources: [demo/image_demo.py:1-192](), [mmdet/apis/inference.py:26-116](), [mmdet/apis/inference.py:122-196]()

### DetInferencer

At the core of the image demo is the `DetInferencer` class which provides a high-level API for inference and visualization. The class manages:

1. Model initialization
2. Inference on images
3. Visualization of results
4. Saving of both predictions and visualizations

The pipeline uses `init_detector()` to load the model and `inference_detector()` to perform the actual detection on images.

Sources: [mmdet/apis/__init__.py:1-10](), [mmdet/apis/inference.py:26-372]()

### DetVisGUI

For a lightweight GUI to visualize detection results, MMDetection recommends the [DetVisGUI project](https://github.com/Chien-Hung/DetVisGUI/tree/mmdetection). This external tool provides an interactive interface for exploring detection results from MMDetection models.

Sources: [docs/en/user_guides/useful_tools.md:208-210]()

## Analysis Visualization

### Analyze Results Tool

The `analyze_results.py` tool provides deeper analysis of detection results by calculating per-image metrics and visualizing the best and worst performing examples.

```mermaid
flowchart TD
    subgraph "Result Analysis Process"
        Config["Config File"] --> ResultAnalyzer["ResultVisualizer"]
        Predictions["Prediction File (.pkl)"] --> ResultAnalyzer
        
        ResultAnalyzer --> SingleImageEval["Single Image Evaluation"]
        ResultAnalyzer --> ResultSorting["Sort Results by Performance"]
        
        SingleImageEval --> ImageMAP["Per-image mAP"]
        ResultSorting --> GoodResults["Top K Best Results"]
        ResultSorting --> BadResults["Top K Worst Results"]
        
        GoodResults --> SaveGood["Save Top Visualizations"]
        BadResults --> SaveBad["Save Bottom Visualizations"]
    end
```

#### Basic Usage

```shell
python tools/analysis_tools/analyze_results.py \
    ${CONFIG} \
    ${PREDICTION_PATH} \
    ${SHOW_DIR} \
    [--show] \
    [--wait-time ${WAIT_TIME}] \
    [--topk ${TOPK}] \
    [--show-score-thr ${SHOW_SCORE_THR}] \
    [--cfg-options ${CFG_OPTIONS}]
```

Where:
- `CONFIG`: Path to the model configuration file
- `PREDICTION_PATH`: Path to the prediction results file (in .pkl format)
- `SHOW_DIR`: Directory to save visualized images
- `--topk`: Number of top-performing and worst-performing images to visualize (default: 20)
- `--show-score-thr`: Threshold for visualization of detection scores (default: 0)

This tool evaluates each image separately, calculating its mAP value, and then ranks images by performance. The top and bottom K images are saved to the specified directory, helping to identify which images the model performs well on and which it struggles with.

Sources: [tools/analysis_tools/analyze_results.py:1-407](), [docs/en/user_guides/useful_tools.md:51-112]()

### Confusion Matrix Visualization

The `confusion_matrix.py` tool generates and visualizes a confusion matrix from detection results. This provides valuable insights into which classes are being confused with each other.

```shell
python tools/analysis_tools/confusion_matrix.py \
    ${CONFIG} \
    ${PREDICTION_PATH} \
    ${SAVE_DIR} \
    [--show] \
    [--color-theme ${COLOR_THEME}] \
    [--score-thr ${SCORE_THR}] \
    [--tp-iou-thr ${TP_IOU_THR}] \
    [--nms-iou-thr ${NMS_IOU_THR}]
```

The tool produces a normalized confusion matrix like this:

![confusion_matrix_example](https://user-images.githubusercontent.com/12907710/140513068-994cdbf4-3a4a-48f0-8fd8-2830d93fd963.png)

Sources: [tools/analysis_tools/confusion_matrix.py:1-274](), [docs/en/user_guides/useful_tools.md:569-585]()

### COCO Error Analysis Visualization

The `coco_error_analysis.py` tool analyzes COCO detection results per category and generates plots to visualize different types of errors:

```shell
python tools/analysis_tools/coco_error_analysis.py \
    ${RESULT} \
    ${OUT_DIR} \
    [--ann ${ANN}] \
    [--types ${TYPES[TYPES...]}]
```

Where:
- `RESULT`: Path to the result file, e.g., `results.bbox.json` or `results.segm.json`
- `OUT_DIR`: Directory to save the analysis results
- `--ann`: Path to the annotation file
- `--types`: Analysis types, e.g., 'bbox' or 'segm'

This tool helps identify which categories have higher error rates and what kinds of errors are more common (e.g., localization errors vs. classification errors).

Sources: [docs/en/user_guides/useful_tools.md:212-254]()

## Benchmarking and Performance Visualization

### FPS Benchmark

The `benchmark.py` tool calculates and visualizes frames per second (FPS) performance of models:

```shell
python -m torch.distributed.launch --nproc_per_node=1 --master_port=${PORT} \
    tools/analysis_tools/benchmark.py \
    ${CONFIG} \
    [--checkpoint ${CHECKPOINT}] \
    [--repeat-num ${REPEAT_NUM}] \
    [--max-iter ${MAX_ITER}] \
    [--log-interval ${LOG_INTERVAL}] \
    --launcher pytorch
```

This tool measures inference speed including both model forward pass and post-processing time, providing valuable performance benchmarks for different models.

Sources: [tools/analysis_tools/benchmark.py:1-134](), [docs/en/user_guides/useful_tools.md:479-491]()

### Model Complexity Visualization

The `get_flops.py` tool calculates and reports FLOPs (floating point operations) and parameter counts for a model:

```shell
python tools/analysis_tools/get_flops.py ${CONFIG_FILE} [--shape ${INPUT_SHAPE}]
```

Example output:
```
==============================
Input shape: (3, 1280, 800)
Flops: 239.32 GFLOPs
Params: 37.74 M
==============================
```

This helps users understand the computational complexity of their models.

Sources: [tools/analysis_tools/get_flops.py:1-141](), [docs/en/user_guides/useful_tools.md:361-387]()

## Customizing Visualization

All visualization tools in MMDetection can be customized through configuration parameters. Common customization options include:

1. **Score threshold**: Control which detections to visualize based on confidence
2. **Color palette**: Choose different color schemes for visualization
3. **Output formats**: Save visualizations in different formats and directories
4. **Visualization density**: Control how many objects/images to visualize

For more advanced customization, users can modify the visualization utilities directly or create custom visualization tools based on the existing ones.

Sources: [docs/en/user_guides/useful_tools.md]()

## Integration with Other Analysis Tools

The visualization tools can be integrated with other analysis tools in MMDetection:

1. **Loss Curve Visualization**: Using `tools/analysis_tools/analyze_logs.py` to plot training loss curves
2. **Robustness Analysis**: Using `tools/analysis_tools/test_robustness.py` for visualizing model robustness
3. **Optimization Tools**: Visualizing anchor optimization results from `tools/analysis_tools/optimize_anchors.py`

This integration provides a comprehensive set of tools for model development, debugging, and performance analysis.

Sources: [tools/analysis_tools/analyze_logs.py](), [tools/analysis_tools/test_robustness.py:1-239](), [tools/analysis_tools/optimize_anchors.py:1-443]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/README.md](configs/glip/README.md)
- [configs/grounding_dino/README.md](configs/grounding_dino/README.md)
- [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)
- [configs/grounding_dino/metafile.yml](configs/grounding_dino/metafile.yml)
- [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)
- [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)
- [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)
- [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py)
- [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)
- [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)
- [mmdet/models/layers/transformer/grounding_dino_layers.py](mmdet/models/layers/transformer/grounding_dino_layers.py)
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py](mmdet/models/roi_heads/bbox_heads/bbox_head.py)
- [mmdet/models/roi_heads/cascade_roi_head.py](mmdet/models/roi_heads/cascade_roi_head.py)
- [mmdet/models/roi_heads/grid_roi_head.py](mmdet/models/roi_heads/grid_roi_head.py)
- [mmdet/models/roi_heads/htc_roi_head.py](mmdet/models/roi_heads/htc_roi_head.py)
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py](mmdet/models/roi_heads/mask_scoring_roi_head.py)
- [mmdet/models/roi_heads/scnet_roi_head.py](mmdet/models/roi_heads/scnet_roi_head.py)
- [mmdet/models/roi_heads/standard_roi_head.py](mmdet/models/roi_heads/standard_roi_head.py)
- [mmdet/models/roi_heads/test_mixins.py](mmdet/models/roi_heads/test_mixins.py)
- [requirements/multimodal.txt](requirements/multimodal.txt)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/runtime.txt](requirements/runtime.txt)

</details>



This document covers advanced features and techniques in MMDetection that are beyond the basic detection concepts. It details specialized detection paradigms, model architectures, and performance enhancement strategies for users who are already familiar with the fundamentals of object detection and the MMDetection framework.

For basic overview information, see [Overview](#1). For installation instructions, see [Installation and Setup](#2).

## Test-Time Augmentation

Test-Time Augmentation (TTA) is a technique that applies various transformations to test images, performs inference on each transformed image, and then merges the predictions to obtain more robust results.

```mermaid
flowchart TD
    subgraph "TTA Pipeline"
        direction LR
        img["Original Image"] --> |"Multiple Transforms"| transforms["Transformed Images"]
        transforms --> |"Model Inference"| preds["Multiple Predictions"]
        preds --> |"merge_aug_bboxes\nmerge_aug_masks"| merged["Merged Results"]
        merged --> |"NMS"| final["Final Predictions"]
    end

    subgraph "Implementation Details"
        direction LR
        merge_bbox["merge_aug_bboxes()"]
        merge_mask["merge_aug_masks()"]
        aug_test_bbox["aug_test_bboxes()"]
        aug_test_mask["aug_test_mask()"]
    end

    preds --> merge_bbox
    preds --> merge_mask
    merge_bbox --> aug_test_bbox
    merge_mask --> aug_test_mask
```

MMDetection implements TTA for both bounding box and mask predictions:

1. **Bounding Box TTA**: 
   - The `aug_test_bboxes` method in ROI heads applies different transformations (flipping, scaling) to test images.
   - Predictions from each transformation are converted to the original image space.
   - Results are merged using `merge_aug_bboxes`, which averages prediction scores across augmentations.
   - Finally, non-maximum suppression (NMS) is applied to remove duplicate detections.

2. **Mask TTA**:
   - Similar to bounding box TTA, mask predictions from different augmented views are gathered.
   - The `merge_aug_masks` function averages the mask predictions.
   - For binary masks, a threshold is applied to generate the final segmentation result.

### Implementation Example

To use TTA in cascade-style detectors:

```python
# Bounding box TTA
aug_bboxes = []
aug_scores = []
for x, img_meta in zip(feats, img_metas):
    # Apply transformations
    # Get predictions for this augmentation
    bbox_results = self._bbox_forward(x, rois)
    bboxes, scores = self.bbox_head.get_bboxes(...)
    aug_bboxes.append(bboxes)
    aug_scores.append(scores)

# Merge augmented predictions
merged_bboxes, merged_scores = merge_aug_bboxes(
    aug_bboxes, aug_scores, img_metas, rcnn_test_cfg)
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91](mmdet/models/roi_heads/test_mixins.py:52-91)
- [mmdet/models/roi_heads/test_mixins.py:141-171](mmdet/models/roi_heads/test_mixins.py:141-171)
- [mmdet/models/roi_heads/cascade_roi_head.py:425-444](mmdet/models/roi_heads/cascade_roi_head.py:425-444)

## Grounded Object Detection

Grounded Object Detection combines language understanding with visual detection to enable text-guided object detection. This paradigm allows models to detect objects described in natural language queries, bridging the gap between vision and language modalities.

### Key Concepts

```mermaid
flowchart LR
    subgraph "Grounded Object Detection"
        direction LR
        text["Text Input\n'find the dog'"] --> language["Language Model"]
        image["Image Input"] --> backbone["Image Backbone"]
        
        language --> embeddings["Text Embeddings"]
        backbone --> features["Visual Features"]
        
        embeddings --> fusion["Vision-Language Fusion"]
        features --> fusion
        
        fusion --> detector["Object Detector"]
        detector --> results["Grounded Detection Results"]
    end
```

### GLIP: Grounded Language-Image Pre-training

GLIP unifies object detection and phrase grounding through a shared localization task. It leverages both detection data with box annotations and image-text pairs with implicit localization information.

```mermaid
flowchart TD
    subgraph "GLIP Architecture"
        direction TB
        image["Input Image"] --> backbone["Backbone (Swin-T/B)"]
        text["Text Query\n'dog . cat .'"] --> tokenizer["BERT Tokenizer"]
        
        backbone --> neck["FPN Neck"]
        tokenizer --> language_model["Language Model (BERT)"]
        
        neck --> det_head["Detection Head"]
        language_model --> text_features["Text Features"]
        
        text_features --> det_head
        
        det_head --> bbox["Bounding Boxes"]
        det_head --> scores["Detection Scores"]
        
        subgraph "Text Processing Pipeline"
            direction TB
            text_input["Input Text"] --> tokens_positive["Tokens Positive"]
            tokens_positive --> positive_map["Positive Map"]
            positive_map --> labels["Label to Token Mapping"]
        end
    end
```

Key components of GLIP:

1. **Text Processing**:
   - Tokenizes text queries using BERT tokenizer
   - Identifies positive tokens corresponding to each entity
   - Creates positive maps between tokens and object classes

2. **Vision-Language Fusion**:
   - Uses BERT language model to extract text features
   - Fuses language features with visual features in the detection head

3. **Inference Process**:
   - Takes both an image and text prompts as input
   - Returns bounding boxes for objects matching the text description

Example usage:

```python
# Example text input format
text_prompt = "bench . car ."  # Each entity is separated by " . "

# For custom entities with enhanced prompts
enhanced_text_prompts = {
    "person": {"prefix": "a ", "name": "person", "suffix": " walking"}
}
```

Sources:
- [mmdet/models/detectors/glip.py:16-98](mmdet/models/detectors/glip.py:16-98)
- [mmdet/models/detectors/glip.py:193-290](mmdet/models/detectors/glip.py:193-290)
- [configs/glip/README.md:1-42](configs/glip/README.md:1-42)

### GroundingDINO

GroundingDINO enhances the DINO (Detection Transformer) architecture with grounded pre-training, marrying transformer-based detection with language understanding.

```mermaid
flowchart TD
    subgraph "GroundingDINO Architecture"
        direction TB
        image["Input Image"] --> backbone["Backbone (Swin-T/B)"]
        text["Text Query"] --> languageModel["BERT Tokenizer & Model"]
        
        backbone --> neck["FPN Neck"]
        languageModel --> textFeatures["Text Features"]
        
        neck --> encoder["Grounding DINO Transformer Encoder"]
        textFeatures --> encoder
        
        encoder --> visualFeatures["Enhanced Visual Features"]
        encoder --> memoryText["Enhanced Text Features"]
        
        visualFeatures --> decoder["Grounding DINO Transformer Decoder"]
        memoryText --> decoder
        decoder --> queries["Output Queries"]
        
        queries --> head["Grounding DINO Head"]
        memoryText --> head
        
        head --> boxes["Bounding Boxes"]
        head --> labels["Text-Aligned Labels"]
    end
```

Key improvements over GLIP:

1. **Enhanced Transformer Architecture**:
   - Incorporates cross-attention mechanisms between text and image features
   - Uses a two-stage detection approach for better localization

2. **Visual-Language Fusion**:
   - Bidirectional attention blocks for feature fusion
   - Contrastive learning between visual and text embeddings

3. **Performance**:
   - Strong zero-shot transfer capabilities
   - State-of-the-art performance on open-vocabulary detection benchmarks

Sources:
- [mmdet/models/detectors/grounding_dino.py:45-303](mmdet/models/detectors/grounding_dino.py:45-303)
- [mmdet/models/layers/transformer/grounding_dino_layers.py:25-134](mmdet/models/layers/transformer/grounding_dino_layers.py:25-134)
- [configs/grounding_dino/README.md:1-67](configs/grounding_dino/README.md:1-67)

### Language Model Integration

Both GLIP and GroundingDINO integrate BERT as their language backbone:

```mermaid
flowchart LR
    subgraph "Language Model Integration"
        direction TB
        text["Input Text"] --> tokenizer["BERT Tokenizer"]
        tokenizer --> tokens["Tokenized Input"]
        tokens --> bert["BERT Model"]
        bert --> features["Text Features"]
        
        subgraph "Special Token Processing"
            direction TB
            special["Special Tokens Detection"] --> mask["Attention Mask Generation"]
            mask --> position["Position IDs"]
        end
    end
```

Implementation details:

1. **Tokenization and Feature Extraction**:
   - Uses Hugging Face's BERT implementation
   - Generates token embeddings for text inputs

2. **Text Processing**:
   - Identifies special tokens to segment phrases
   - Creates attention masks to focus on relevant tokens
   - Handles entity extraction from plain text using NLP techniques

3. **Configuration**:
   - Models can be configured to use local BERT models if online access is restricted

Sources:
- [mmdet/models/language_models/bert.py:19-72](mmdet/models/language_models/bert.py:19-72)
- [configs/grounding_dino/README.md:28-42](configs/grounding_dino/README.md:28-42)
- [configs/glip/README.md:42-57](configs/glip/README.md:42-57)

## Advanced Region-based Detectors

MMDetection implements several advanced region-based detectors that extend the basic R-CNN framework with more sophisticated architectures.

### Cascade R-CNN and Variants

Cascade R-CNN uses a sequence of detectors trained with increasing IoU thresholds to progressively refine detection results.

```mermaid
flowchart TD
    subgraph "Cascade R-CNN Architecture"
        direction TB
        input["Input Image"] --> backbone["Backbone"]
        backbone --> neck["Neck (FPN)"]
        neck --> rpn["Region Proposal Network"]
        rpn --> rois["Region Proposals"]
        
        subgraph "Cascade of Detectors"
            direction LR
            stage1["Stage 1\nIoU=0.5"] --> stage2["Stage 2\nIoU=0.6"] --> stage3["Stage 3\nIoU=0.7"]
        end
        
        rois --> stage1
        stage1 --> refined1["Refined Boxes"]
        refined1 --> stage2
        stage2 --> refined2["Refined Boxes"]
        refined2 --> stage3
        stage3 --> final["Final Predictions"]
    end
```

Key features:

1. **Multi-stage Refinement**:
   - Each stage refines the output of the previous stage
   - Progressive IoU thresholds improve localization accuracy

2. **Quality Distribution Matching**:
   - Each stage's detector is specialized for a specific quality range
   - Avoids overfitting to a single IoU threshold

3. **Implementation**:
   - `CascadeRoIHead` manages multiple detection stages
   - `_refine_roi` method implements the box refinement process
   - Each stage has its own bbox_head and loss weights

Sources:
- [mmdet/models/roi_heads/cascade_roi_head.py:22-54](mmdet/models/roi_heads/cascade_roi_head.py:22-54)
- [mmdet/models/roi_heads/cascade_roi_head.py:446-520](mmdet/models/roi_heads/cascade_roi_head.py:446-520)

### Hybrid Task Cascade (HTC)

HTC extends Cascade R-CNN by adding interleaved detection and segmentation tasks, and incorporating spatial context.

```mermaid
flowchart TB
    subgraph "Hybrid Task Cascade"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> rois["Region Proposals"]
        
        subgraph "Stage 1"
            direction LR
            bbox1["BBox Head 1"] --> mask1["Mask Head 1"]
        end
        
        subgraph "Stage 2"
            direction LR
            bbox2["BBox Head 2"] --> mask2["Mask Head 2"]
        end
        
        subgraph "Stage 3"
            direction LR
            bbox3["BBox Head 3"] --> mask3["Mask Head 3"]
        end
        
        rois --> bbox1
        bbox1 --> refined1["Refined Boxes 1"]
        mask1 --> mask_feat1["Mask Features 1"]
        
        refined1 --> bbox2
        mask_feat1 --> mask2
        bbox2 --> refined2["Refined Boxes 2"]
        mask2 --> mask_feat2["Mask Features 2"]
        
        refined2 --> bbox3
        mask_feat2 --> mask3
        bbox3 --> final_bbox["Final Boxes"]
        mask3 --> final_mask["Final Masks"]
        
        semantic["Semantic Segmentation"] --> bbox1
        semantic --> bbox2
        semantic --> bbox3
        semantic --> mask1
        semantic --> mask2
        semantic --> mask3
    end
```

Key features:

1. **Task Interleaving**:
   - Interleaves bounding box regression and mask prediction
   - Each stage's mask head uses refined boxes from the same stage

2. **Information Flow**:
   - Mask information flows between stages
   - Each mask head takes the features from previous mask heads

3. **Spatial Context**:
   - Incorporates semantic segmentation to provide global context
   - Fuses semantic features with box and mask features

Sources:
- [mmdet/models/roi_heads/htc_roi_head.py:20-69](mmdet/models/roi_heads/htc_roi_head.py:20-69)
- [mmdet/models/roi_heads/htc_roi_head.py:152-219](mmdet/models/roi_heads/htc_roi_head.py:152-219)

### Mask Scoring R-CNN

Mask Scoring R-CNN adds a mask IoU prediction branch to estimate the quality of each predicted mask.

```mermaid
flowchart TD
    subgraph "Mask Scoring R-CNN"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> rois["ROIs"]
        
        rois --> bbox_head["Bbox Head"] 
        bbox_head --> bbox["Detection Results"]
        
        bbox --> mask_head["Mask Head"]
        mask_head --> masks["Mask Predictions"]
        mask_head --> mask_feats["Mask Features"]
        
        mask_feats --> miou_head["Mask IoU Head"]
        masks --> miou_head
        miou_head --> miou_score["Mask IoU Scores"]
        
        masks --> final["Final Results"]
        miou_score --> final
    end
```

Key features:

1. **Mask Quality Estimation**:
   - Adds a mask IoU prediction branch
   - Predicts the IoU between each predicted mask and its ground truth

2. **Score Calibration**:
   - Re-scores masks based on predicted IoU
   - Aligns classification confidence with segmentation quality

3. **Implementation**:
   - Built on top of the standard RoI head
   - Reuses mask features for IoU prediction

Sources:
- [mmdet/models/roi_heads/mask_scoring_roi_head.py:17-31](mmdet/models/roi_heads/mask_scoring_roi_head.py:17-31)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py:31-74](mmdet/models/roi_heads/mask_scoring_roi_head.py:31-74)

### Grid R-CNN

Grid R-CNN replaces bounding box regression with a grid point localization mechanism for more accurate localization.

```mermaid
flowchart TD
    subgraph "Grid R-CNN"
        direction TB
        input["Input Image"] --> backbone["Backbone"] --> neck["Neck"]
        neck --> rpn["RPN"] --> proposals["Region Proposals"]
        
        proposals --> bbox_head["Bbox Head"]
        bbox_head --> box_cls["Box Classification"]
        
        proposals --> grid_head["Grid Head"]
        grid_head --> grid_points["Predicted Grid Points"]
        
        grid_points --> converter["Grid Point to Box Converter"]
        converter --> refined_boxes["Refined Bounding Boxes"]
        
        box_cls --> results["Detection Results"]
        refined_boxes --> results
    end
```

Key features:

1. **Grid Point Localization**:
   - Predicts a set of grid points inside each proposal
   - Uses these points to determine the object boundaries more precisely

2. **Training Strategy**:
   - Applies random jittering to positive proposals during training
   - Improves robustness to imperfect region proposals

3. **Implementation**:
   - Adds a specialized grid head to the standard RoI head
   - Extracts grid features from ROIs

Sources:
- [mmdet/models/roi_heads/grid_roi_head.py:17-37](mmdet/models/roi_heads/grid_roi_head.py:17-37)
- [mmdet/models/roi_heads/grid_roi_head.py:38-76](mmdet/models/roi_heads/grid_roi_head.py:38-76)

## Contributing to MMDetection

MMDetection welcomes contributions, especially for advanced features and models. When contributing to advanced topics, consider the following guidelines:

1. **Follow Coding Standards**:
   - Maintain consistent style with the existing codebase
   - Use proper type hints and docstrings

2. **Testing**:
   - Implement test cases for new features
   - Ensure backward compatibility

3. **Documentation**:
   - Add thorough documentation for new models and features
   - Include usage examples and model configurations

For more details, see [Contributing to MMDetection](#9.3).

Sources:
- [requirements/runtime.txt:1-8](requirements/runtime.txt:1-8)
- [requirements/optional.txt:1-5](requirements/optional.txt:1-5)
- [requirements/multimodal.txt:1-5](requirements/multimodal.txt:1-5)

---

# Page: Grounded Object Detection

# Grounded Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/README.md](configs/glip/README.md)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/grounding_dino/README.md](configs/grounding_dino/README.md)
- [configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py](configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py)
- [configs/grounding_dino/metafile.yml](configs/grounding_dino/metafile.yml)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/dense_heads/grounding_dino_head.py](mmdet/models/dense_heads/grounding_dino_head.py)
- [mmdet/models/detectors/glip.py](mmdet/models/detectors/glip.py)
- [mmdet/models/detectors/grounding_dino.py](mmdet/models/detectors/grounding_dino.py)
- [mmdet/models/language_models/bert.py](mmdet/models/language_models/bert.py)
- [mmdet/models/layers/transformer/deformable_detr_layers.py](mmdet/models/layers/transformer/deformable_detr_layers.py)
- [mmdet/models/layers/transformer/detr_layers.py](mmdet/models/layers/transformer/detr_layers.py)
- [mmdet/models/layers/transformer/grounding_dino_layers.py](mmdet/models/layers/transformer/grounding_dino_layers.py)
- [requirements/multimodal.txt](requirements/multimodal.txt)
- [requirements/optional.txt](requirements/optional.txt)
- [requirements/runtime.txt](requirements/runtime.txt)

</details>



This document provides a detailed overview of Grounded Object Detection in MMDetection. Grounded Object Detection refers to detecting objects in images guided by natural language (text) input. Unlike traditional object detection which identifies objects from a fixed set of categories, grounded object detection can detect arbitrary objects described by text prompts. This page covers the two main implementations in MMDetection: GLIP (Grounded Language-Image Pre-training) and Grounding DINO.

## 1. Introduction

Grounded Object Detection bridges the gap between vision and language by allowing users to specify what objects to detect using natural language descriptions. This approach offers several advantages:

- **Open-vocabulary detection**: Detect objects beyond a fixed set of predefined categories
- **Zero-shot capability**: Find objects not seen during training
- **Flexibility**: Use class names, phrases, or even sentences to guide detection
- **Customizability**: Focus on specific objects of interest within an image

The diagram below illustrates the high-level concept of grounded object detection:

```mermaid
flowchart LR
    subgraph Input
        direction TB
        img["Input Image"]
        txt["Text Prompt"]
    end
    
    subgraph Model
        direction TB
        vfeat["Visual Feature Extraction"]
        tfeat["Text Feature Extraction"]
        fusion["Vision-Language Fusion"]
        det["Detection Head"]
    end
    
    subgraph Output
        boxes["Bounding Boxes"]
    end
    
    img --> vfeat
    txt --> tfeat
    vfeat --> fusion
    tfeat --> fusion
    fusion --> det
    det --> boxes
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px
    class img,txt,vfeat,tfeat,fusion,det,boxes nodeStyle
```

Sources: [mmdet/models/detectors/glip.py], [mmdet/models/detectors/grounding_dino.py], [mmdet/apis/inference.py]

## 2. Grounded Object Detection Models

MMDetection provides two main implementations for grounded object detection:

### 2.1 GLIP (Grounded Language-Image Pre-training)

GLIP is a model that unifies object detection and phrase grounding through pre-training. It leverages both detection data and image-text pairs to learn object-level, language-aware, and semantic-rich visual representations.

Key features:
- Uses a vision-language fusion approach with BERT as the language model
- Can detect objects from both predefined categories and free-form text descriptions
- Supports zero-shot detection on novel categories
- Pre-trained on a mixture of detection datasets and image-text pairs

### 2.2 Grounding DINO

Grounding DINO combines the DINO (DETR with Improved deNoising anchOr boxes) object detector with grounded pre-training. It introduces text features into the detection pipeline through a tight fusion solution.

Key features:
- Based on the DINO architecture with transformer encoder-decoder
- Uses BERT for language processing
- Incorporates cross-modality fusion between vision and language features
- Achieves state-of-the-art performance on zero-shot detection benchmarks

```mermaid
flowchart TB
    subgraph "Grounded Object Detection Models"
        direction LR
        GLIP["GLIP Detector"] 
        GroundingDINO["Grounding DINO Detector"]
    end
    
    subgraph "Common Components"
        direction TB
        BERT["BERT Language Model"]
        VisionBackbone["Vision Backbone (e.g., Swin Transformer)"]
        FPN["Feature Pyramid Network"]
    end
    
    subgraph "Detection Heads"
        GLIPHead["GLIP Head (ATSS-based)"]
        DINOHead["Grounding DINO Head"]
    end
    
    BERT --> GLIP
    BERT --> GroundingDINO
    VisionBackbone --> GLIP
    VisionBackbone --> GroundingDINO
    FPN --> GLIP
    FPN --> GroundingDINO
    GLIP --> GLIPHead
    GroundingDINO --> DINOHead
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px
    class GLIP,GroundingDINO,BERT,VisionBackbone,FPN,GLIPHead,DINOHead nodeStyle
```

Sources: [mmdet/models/detectors/glip.py], [mmdet/models/detectors/grounding_dino.py], [mmdet/models/language_models/bert.py]

## 3. Architecture and Components

### 3.1 Overall Architecture

Both GLIP and Grounding DINO share a similar high-level architecture that consists of:

1. **Vision Backbone**: Extracts visual features from the input image (typically Swin Transformer)
2. **Language Model**: Processes text prompts (using BERT)
3. **Feature Fusion**: Combines visual and text features
4. **Detection Head**: Predicts bounding boxes and associates them with text entities

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction LR
        img["Input Image"] --> preproc["Image Preprocessing"]
        txt["Text Prompt"] --> tokz["Tokenization"]
        
        preproc --> backbone["Vision Backbone"]
        tokz --> lm["Language Model"]
        
        backbone --> neck["Neck (FPN)"]
        lm --> txtfeat["Text Features"]
        
        neck --> fusion["Vision-Language Fusion"]
        txtfeat --> fusion
        
        fusion --> decoder["Transformer Decoder"]
        decoder --> head["Detection Head"]
        
        head --> postproc["Post-processing"]
        postproc --> output["Detection Results"]
    end
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px
    class img,txt,preproc,tokz,backbone,lm,neck,txtfeat,fusion,decoder,head,postproc,output nodeStyle
```

Sources: [mmdet/models/detectors/glip.py], [mmdet/models/detectors/grounding_dino.py]

### 3.2 Text Processing Pipeline

The text processing pipeline is responsible for converting text prompts into features that can be used for detection:

1. **Tokenization**: Converts text into tokens using BERT tokenizer
2. **Entity Extraction**: Extracts entities (noun phrases) from the text
3. **Positive Map Creation**: Creates a mapping between tokens and potential objects
4. **Text Feature Extraction**: Processes tokens through BERT to get embeddings

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        direction TB
        Input["Text Prompt"] --> Parse["Parse Text"]
        Parse --> Tokens["Tokenization"]
        Parse --> Entities["Entity Extraction"]
        
        Tokens --> BERT["BERT Processing"]
        Entities --> PositiveMap["Create Positive Map"]
        
        BERT --> TextFeatures["Text Features"]
        PositiveMap --> TokenMap["Token-Entity Mapping"]
    end
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px
    class Input,Parse,Tokens,Entities,BERT,PositiveMap,TextFeatures,TokenMap nodeStyle
```

Sources: [mmdet/models/detectors/glip.py:193-372], [mmdet/models/detectors/grounding_dino.py:97-301], [mmdet/models/language_models/bert.py]

#### 3.2.1 Text Prompt Types

There are several ways to provide text prompts:

1. **Free-form Sentences**: "There is a car and a person in the image."
2. **Class Names with Separators**: "car . person . dog ."
3. **Dataset Category Names**: Using predefined category names (e.g., COCO, LVIS)
4. **Custom Entity Lists**: Providing a list of custom entity names

```
# Free-form text example
"There are several cars parked on the street."

# Class names with separators
"car . person . dog . bench ."

# Dataset category reference
"$: coco"  # Use all COCO categories

# Custom entity with bounding specification
"a red car in the upper right corner"
```

Sources: [demo/image_demo.py:9-48], [mmdet/models/detectors/glip.py:272-307]

### 3.3 Vision-Language Fusion

The key to grounded object detection is the fusion of vision and language features. Both models use different approaches:

#### 3.3.1 GLIP Fusion

GLIP incorporates text features by:
1. Using language features to guide the attention mechanism
2. Computing alignment between visual and text features
3. Creating a cross-modal similarity map for classification

#### 3.3.2 Grounding DINO Fusion

Grounding DINO uses a more intricate fusion mechanism:
1. Text-enhanced vision features in the encoder
2. Cross-modality attention between query and text
3. Contrastive learning between visual and text features

```mermaid
flowchart TD
    subgraph "Vision-Language Fusion"
        direction LR
        subgraph "Encoder Fusion"
            vfeat["Visual Features"] --> vencode["Vision Encoder"]
            tfeat["Text Features"] --> tencode["Text Encoder"]
            
            vencode --> cross1["Cross-Modal Attention"]
            tencode --> cross1
            
            cross1 --> enhanced["Enhanced Features"]
        end
        
        subgraph "Decoder Fusion"
            enhanced --> decoder["Decoder"]
            tfeat --> decoder
            
            decoder --> queries["Object Queries"]
            queries --> head["Contrastive Head"]
            tfeat --> head
            
            head --> preds["Predictions"]
        end
    end
    
    classDef nodeStyle fill:#fff,stroke:#000,stroke-width:1px
    class vfeat,tfeat,vencode,tencode,cross1,enhanced,decoder,queries,head,preds nodeStyle
```

Sources: [mmdet/models/detectors/grounding_dino.py:303-372], [mmdet/models/layers/transformer/grounding_dino_layers.py]

## 4. Inference Process

The inference process for grounded object detection involves several steps:

1. **Model Initialization**: Load the pre-trained model
2. **Text Processing**: Process the text prompt to extract entities and features
3. **Image Processing**: Extract visual features from the input image
4. **Vision-Language Fusion**: Combine text and visual features
5. **Prediction**: Generate bounding boxes and associate them with text entities
6. **Post-processing**: Apply non-maximum suppression and thresholding

```mermaid
sequenceDiagram
    participant User
    participant Inference as "inference_detector()"
    participant Model as "GLIP/GroundingDINO"
    participant TextProc as "Text Processor"
    participant ImgProc as "Image Processor"
    
    User->>Inference: Image + Text Prompt
    Inference->>TextProc: Process Text
    TextProc-->>Inference: Text Features
    Inference->>ImgProc: Process Image
    ImgProc-->>Inference: Visual Features
    Inference->>Model: Forward Pass
    Model->>Model: Vision-Language Fusion
    Model-->>Inference: Raw Predictions
    Inference->>Inference: Post-processing
    Inference-->>User: Detection Results
```

Sources: [mmdet/apis/inference.py:122-196]

### 4.1 Using the Inference API

The main interface for using grounded object detection is the `inference_detector` function in [mmdet/apis/inference.py]. This function has been extended to accept a `text_prompt` parameter:

```python
# Example usage of inference_detector
detection_result = inference_detector(
    model,           # The loaded GLIP or Grounding DINO model
    image,           # Input image
    text_prompt="car . person . dog",  # Text prompt
    custom_entities=True,  # Whether to use custom entity names
)
```

The `inference_detector` function adds text-related parameters to support grounded object detection:
- `text_prompt`: Specifies what objects to detect
- `custom_entities`: Whether to use custom entity names from the text prompt

Sources: [mmdet/apis/inference.py:122-196]

### 4.2 Command-line Demo

MMDetection provides a command-line demo for testing grounded object detection:

```bash
# Basic usage with GLIP
python demo/image_demo.py demo/demo.jpg \
    glip_atss_swin-t_a_fpn_dyhead_pretrain_obj365 \
    --texts "bench . car ."

# With Grounding DINO
python demo/image_demo.py demo/demo.jpg \
    grounding_dino_swin-t_pretrain_obj365_goldg_cap4m \
    --texts "a red car in the upper right corner"
```

Sources: [demo/image_demo.py:9-48]

## 5. Model Variants and Performance

MMDetection includes several pre-trained variants of GLIP and Grounding DINO:

### 5.1 GLIP Variants

| Model | Backbone | Pre-trained Data | COCO mAP (Zero-shot) | Config File |
|-------|----------|------------------|----------------------|-------------|
| GLIP-T (A) | Swin-T | O365 | 43.0 | glip_atss_swin-t_a_fpn_dyhead_pretrain_obj365.py |
| GLIP-T (B) | Swin-T | O365 | 44.9 | glip_atss_swin-t_b_fpn_dyhead_pretrain_obj365.py |
| GLIP-T (C) | Swin-T | O365, GoldG | 46.7 | glip_atss_swin-t_c_fpn_dyhead_pretrain_obj365-goldg.py |
| GLIP-T | Swin-T | O365, GoldG, CC3M, SBU | 46.6 | glip_atss_swin-t_fpn_dyhead_pretrain_obj365-goldg-cc3m-sub.py |
| GLIP-L | Swin-L | FourODs, GoldG, CC3M+12M, SBU | 51.3 | glip_atss_swin-l_fpn_dyhead_pretrain_mixeddata.py |

### 5.2 Grounding DINO Variants

| Model | Backbone | Pre-trained Data | COCO mAP (Zero-shot) | Config File |
|-------|----------|------------------|----------------------|-------------|
| Grounding DINO-T | Swin-T | O365, GoldG, Cap4M | 48.5 | grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py |
| Grounding DINO-B | Swin-B | COCO, O365, GoldG, Cap4M, OpenImage, ODinW-35, RefCOCO | 56.9 | grounding_dino_swin-b_pretrain_mixeddata.py |

Sources: [configs/glip/README.md:59-72], [configs/grounding_dino/README.md:62-71]

### 5.3 Benchmark Results

Both GLIP and Grounding DINO have been evaluated on various benchmarks:

#### LVIS Dataset

| Model | APr | APc | APf | AP |
|-------|-----|-----|-----|----| 
| GLIP-T | 18.1 | 21.2 | 33.1 | 26.7 |
| GLIP-L | 27.9 | 33.7 | 39.7 | 36.1 |
| Grounding DINO-T | 18.8 | 24.2 | 34.7 | 28.8 |
| Grounding DINO-B | 27.9 | 33.4 | 37.2 | 34.7 |

#### ODinW-13 (Object Detection in the Wild)

| Model | Average AP |
|-------|-----------|
| GLIP-T (A) | 32.5 |
| GLIP-T (B) | 32.0 |
| GLIP-T (C) | 39.2 |
| Grounding DINO-T | 51.4 |
| Grounding DINO-B | 62.1 |

Sources: [configs/glip/README.md:82-102], [configs/grounding_dino/README.md:79-112]

## 6. Implementation Details

### 6.1 Language Model

Both GLIP and Grounding DINO use BERT as their language model, implemented in [mmdet/models/language_models/bert.py]. The language model is responsible for:

1. Tokenizing text inputs
2. Extracting text features
3. Creating text embeddings for fusion with visual features

```mermaid
classDiagram
    class BertModel {
        +tokenizer
        +language_backbone
        +max_tokens
        +pad_to_max
        +forward(captions)
    }
    
    class BertEncoder {
        +model
        +language_dim
        +num_layers_of_embedded
        +forward(x)
    }
    
    BertModel --> BertEncoder : contains
    
    note for BertModel "Processes text inputs for\ngrounded detection models"
    note for BertEncoder "Wrapper around HuggingFace\nBERT implementation"
```

Sources: [mmdet/models/language_models/bert.py:74-231]

### 6.2 Detection Heads

#### 6.2.1 GLIP Head

The GLIP head is based on an ATSS (Adaptive Training Sample Selection) detection head, extended with language-guided components.

#### 6.2.2 Grounding DINO Head

The Grounding DINO head is based on the DINO (DETR with Improved deNoising anchOr boxes) head, extended with a contrastive embedding layer for text-visual matching.

```mermaid
classDiagram
    class GroundingDINOHead {
        +contrastive_cfg
        +max_text_len
        +cls_branches
        +reg_branches
        +forward(hidden_states, references, memory_text, text_token_mask)
    }
    
    class ContrastiveEmbed {
        +max_text_len
        +log_scale
        +bias
        +forward(visual_feat, text_feat, text_token_mask)
    }
    
    GroundingDINOHead --> ContrastiveEmbed : uses
    
    note for GroundingDINOHead "Detection head for Grounding DINO\nwith text-vision contrastive learning"
    note for ContrastiveEmbed "Computes alignment between\nvisual and text features"
```

Sources: [mmdet/models/dense_heads/grounding_dino_head.py:22-212]

## 7. Usage Examples

### 7.1 Basic Usage

```python
from mmdet.apis import init_detector, inference_detector

# Initialize the detector
config = 'configs/grounding_dino/grounding_dino_swin-t_pretrain_obj365_goldg_cap4m.py'
checkpoint = 'groundingdino_swint_ogc_mmdet-822d7e9d.pth'
model = init_detector(config, checkpoint, device='cuda:0')

# Run inference with text prompt
result = inference_detector(
    model,
    'demo/demo.jpg',
    text_prompt="bench . car .",
    custom_entities=True
)

# Visualize results
model.show_result(
    'demo/demo.jpg',
    result,
    show=True,
    wait_time=0
)
```

### 7.2 Advanced Usage

```python
# Using natural language sentences
result = inference_detector(
    model,
    'demo/demo.jpg',
    text_prompt="There are several cars and people in the image."
)

# Using dataset categories
result = inference_detector(
    model,
    'demo/demo.jpg',
    text_prompt="$: coco"  # Use all COCO categories
)

# With specific text portions highlighted
result = inference_detector(
    model,
    'demo/demo.jpg',
    text_prompt="a red car in the upper right corner",
    tokens_positive=-1  # -1 means the entire text is of interest
)
```

Sources: [demo/image_demo.py:9-48], [mmdet/apis/inference.py:122-196]

## 8. Requirements and Installation

To use grounded object detection models in MMDetection, you need to install additional dependencies:

```bash
# Option 1: Using pip
pip install -r requirements/multimodal.txt

# Option 2: Using mim
mim install mmdet[multimodal]
```

The required packages include:
- transformers (for BERT)
- nltk (for natural language processing)
- fairscale (for optimized training)

Sources: [requirements/multimodal.txt], [configs/glip/README.md:15-25], [configs/grounding_dino/README.md:15-25]

## 9. Conclusion

Grounded Object Detection in MMDetection provides powerful capabilities for text-guided object detection. With GLIP and Grounding DINO, users can detect objects described by natural language, enabling more flexible and powerful detection scenarios beyond fixed category sets. These models achieve impressive zero-shot performance across various datasets and can be used in a wide range of applications where arbitrary object detection is required.

---

# Page: Test-Time Augmentation

# Test-Time Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py](mmdet/models/roi_heads/bbox_heads/bbox_head.py)
- [mmdet/models/roi_heads/cascade_roi_head.py](mmdet/models/roi_heads/cascade_roi_head.py)
- [mmdet/models/roi_heads/grid_roi_head.py](mmdet/models/roi_heads/grid_roi_head.py)
- [mmdet/models/roi_heads/htc_roi_head.py](mmdet/models/roi_heads/htc_roi_head.py)
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py](mmdet/models/roi_heads/mask_heads/fcn_mask_head.py)
- [mmdet/models/roi_heads/mask_scoring_roi_head.py](mmdet/models/roi_heads/mask_scoring_roi_head.py)
- [mmdet/models/roi_heads/scnet_roi_head.py](mmdet/models/roi_heads/scnet_roi_head.py)
- [mmdet/models/roi_heads/standard_roi_head.py](mmdet/models/roi_heads/standard_roi_head.py)
- [mmdet/models/roi_heads/test_mixins.py](mmdet/models/roi_heads/test_mixins.py)

</details>



Test-Time Augmentation (TTA) is a technique used to improve model performance during inference by applying multiple augmentations to the input image, running each augmented image through the model, and then merging the predictions. This document provides an overview of MMDetection's implementation of TTA and explains how to use it effectively for object detection and instance segmentation tasks.

## Overview

Unlike training-time augmentation which helps improve model generalization, test-time augmentation focuses on enhancing the accuracy of predictions at inference time. By testing multiple augmented versions of an input image and combining the results, TTA can reduce the impact of orientation, scale, and position variations, leading to more robust predictions.

In MMDetection, TTA is integrated into the model inference pipeline and supports various model architectures and task types, including both bounding box detection and instance segmentation.

```mermaid
flowchart TD
    subgraph "Test-Time Augmentation Flow"
        direction LR
        OrigImage["Original Image"] --> AugmentationPipeline["Augmentation Pipeline"]
        AugmentationPipeline --> |"flip, scale, rotate, etc."| AugImages["Augmented Images"]
        AugImages --> ModelInference["Model Inference"]
        ModelInference --> AugPredictions["Augmented Predictions"]
        AugPredictions --> MappingBack["Map Back to Original Space"]
        MappingBack --> MergePredictions["Merge Predictions"]
        MergePredictions --> FinalResults["Final Results"]
    end
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91]()
- [mmdet/models/roi_heads/test_mixins.py:141-171]()

## Architecture

MMDetection's TTA implementation consists of several key components that work together to process augmented inputs and aggregate their results:

```mermaid
classDiagram
    class DetectionModel {
        +predict()
        +aug_test()
    }
    class RoIHead {
        +aug_test_bboxes()
        +aug_test_mask()
    }
    class TestTimeAugs {
        +merge_aug_bboxes()
        +merge_aug_masks()
    }
    class InferenceAPI {
        +inference_detector()
    }
    
    DetectionModel --> RoIHead: uses
    RoIHead --> TestTimeAugs: calls
    InferenceAPI --> DetectionModel: invokes
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py]()
- [mmdet/models/roi_heads/cascade_roi_head.py:421-444]()
- [mmdet/apis/inference.py:122-196]()

### Key Components

1. **ROI Head Augmentation Methods**: Implemented in various ROI head classes, these methods (e.g., `aug_test_bboxes`, `aug_test_mask`) handle the processing of augmented inputs for bounding box and mask predictions.

2. **Augmentation Result Merging**: The `merge_aug_bboxes` and `merge_aug_masks` functions combine predictions from multiple augmented inputs.

3. **Result Mapping**: Functions like `bbox_mapping` transform predictions from augmented image space back to the original image space.

4. **NMS and Post-processing**: After merging, non-maximum suppression (NMS) and other post-processing techniques are applied to generate the final predictions.

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91]()
- [mmdet/models/roi_heads/test_mixins.py:141-171]()
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py:425-571]()

## Implementation Details

### Box TTA Implementation

For bounding box detection, the TTA process works as follows:

1. Multiple augmented versions of the input image are created (e.g., flipped, rescaled)
2. Each augmented image is processed by the detector
3. The resulting bounding boxes are mapped back to the original image coordinates
4. The mapped boxes and scores are merged using `merge_aug_bboxes`
5. Non-maximum suppression is applied to remove duplicate detections
6. The final boxes and scores are returned

The key method for bbox TTA is `aug_test_bboxes` in `test_mixins.py`:

```python
def aug_test_bboxes(self, feats, img_metas, rpn_results_list, rcnn_test_cfg):
    # For each augmented image
    aug_bboxes = []
    aug_scores = []
    for x, img_meta in zip(feats, img_metas):
        # Map proposals to current image space
        proposals = bbox_mapping(rpn_results_list[0][:, :4], img_shape,
                                 scale_factor, flip, flip_direction)
        # Get bbox predictions for this augmented image
        rois = bbox2roi([proposals])
        bbox_results = self.bbox_forward(x, rois)
        bboxes, scores = self.bbox_head.get_bboxes(...)
        aug_bboxes.append(bboxes)
        aug_scores.append(scores)
    
    # Merge augmented results
    merged_bboxes, merged_scores = merge_aug_bboxes(
        aug_bboxes, aug_scores, img_metas, rcnn_test_cfg)
    
    # Apply NMS
    det_bboxes, det_labels = multiclass_nms(merged_bboxes,
                                            merged_scores,
                                            rcnn_test_cfg.score_thr,
                                            rcnn_test_cfg.nms,
                                            rcnn_test_cfg.max_per_img)
    return det_bboxes, det_labels
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91]()
- [mmdet/models/roi_heads/bbox_heads/bbox_head.py:425-571]()

### Mask TTA Implementation

For instance segmentation, the mask TTA process is similar:

1. Multiple augmented versions of the input image are processed
2. Mask predictions are generated for each augmentation
3. The masks are mapped back to the original image space
4. The masks are merged using `merge_aug_masks`
5. The final masks are returned

The key method for mask TTA is `aug_test_mask` in `test_mixins.py`:

```python
def aug_test_mask(self, feats, img_metas, det_bboxes, det_labels):
    if det_bboxes.shape[0] == 0:
        # Return empty results
        segm_result = [[] for _ in range(self.mask_head.num_classes)]
    else:
        aug_masks = []
        for x, img_meta in zip(feats, img_metas):
            # Map boxes to current image space
            _bboxes = bbox_mapping(det_bboxes[:, :4], img_shape,
                                  scale_factor, flip, flip_direction)
            mask_rois = bbox2roi([_bboxes])
            # Get mask predictions for this augmented image
            mask_results = self._mask_forward(x, mask_rois)
            aug_masks.append(mask_results['mask_pred'].sigmoid().cpu().numpy())
        
        # Merge augmented masks
        merged_masks = merge_aug_masks(aug_masks, img_metas, self.test_cfg)
        
        # Get final segmentation results
        segm_result = self.mask_head.get_results(
            merged_masks, det_bboxes, det_labels, self.test_cfg, 
            ori_shape, scale_factor=scale_factor, rescale=False)
    return segm_result
```

Sources:
- [mmdet/models/roi_heads/test_mixins.py:141-171]()
- [mmdet/models/roi_heads/mask_heads/fcn_mask_head.py:217-397]()
- [mmdet/models/roi_heads/cascade_roi_head.py:421-444]()

### Special Implementations in Different ROI Heads

Different ROI heads have specialized implementations of TTA:

1. **Cascade ROI Head**: Merges masks from multiple stages of the cascaded network in addition to merging augmented results.

2. **Hybrid Task Cascade ROI Head**: Handles both semantic and instance segmentation tasks with TTA.

3. **Grid ROI Head** and **Mask Scoring ROI Head**: Incorporate their specialized components (grid features and mask IoU scores) into the TTA process.

Sources:
- [mmdet/models/roi_heads/cascade_roi_head.py:421-444]()
- [mmdet/models/roi_heads/htc_roi_head.py]()
- [mmdet/models/roi_heads/grid_roi_head.py]()
- [mmdet/models/roi_heads/mask_scoring_roi_head.py]()

## How to Use TTA

Using TTA in MMDetection is straightforward. You can either:

1. Use the configuration system to enable TTA
2. Call the TTA methods directly in your code

### Using Configuration Files

To enable TTA in your config file, add the `test_pipeline` and `tta_model` configurations:

```python
# Augmentation pipeline for TTA
tta_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(
        type='TestTimeAug',
        transforms=[
            [
                dict(type='Resize', scale=(1333, 800), keep_ratio=True),
                dict(type='Resize', scale=(666, 400), keep_ratio=True),
                dict(type='Resize', scale=(2000, 1200), keep_ratio=True),
            ],
            [
                dict(type='RandomFlip', prob=0.0),
                dict(type='RandomFlip', prob=1.0),
            ],
            [dict(type='LoadAnnotations', with_bbox=True)],
            [dict(type='PackDetInputs', meta_keys=('img_id', 'img_path', 'ori_shape', 'img_shape', 'scale_factor', 'flip', 'flip_direction'))],
        ]
    )
]

# Enable TTA in the model
model = dict(
    type='TTA',
    tta_cfg=dict(nms=dict(type='nms', iou_threshold=0.5), max_per_img=100),
    module=dict(
        type='FasterRCNN',
        # normal model config...
    )
)
```

### Using Python API

When using the Python API, you can enable TTA by properly constructing the test pipeline:

```python
from mmdet.apis import inference_detector, init_detector

# Initialize the detector with a config and checkpoint
config_file = 'configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py'
checkpoint_file = 'checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth'
model = init_detector(config_file, checkpoint_file, device='cuda:0')

# Create TTA pipeline
test_pipeline = [
    dict(type='LoadImageFromFile'),
    dict(
        type='TestTimeAug',
        transforms=[
            # Define your augmentations here
        ]
    )
]

# Perform inference with TTA
result = inference_detector(model, 'test.jpg', test_pipeline=test_pipeline)
```

Sources:
- [mmdet/apis/inference.py:122-196]()

## Internal Mechanics

To understand how TTA works internally in MMDetection, let's examine the data flow and transformations:

```mermaid
sequenceDiagram
    participant User
    participant InferenceAPI as "inference_detector()"
    participant Model as "Model.test_step()"
    participant ROIHead as "ROI Head"
    participant TTA as "TTA Functions"
    
    User->>InferenceAPI: Call with image
    InferenceAPI->>InferenceAPI: Apply test pipeline (with augmentations)
    InferenceAPI->>Model: Forward multiple augmented images
    Model->>ROIHead: Process each augmented feature
    ROIHead->>TTA: Call merge_aug_bboxes/merge_aug_masks
    TTA->>TTA: Map predictions to original space
    TTA->>TTA: Combine predictions
    TTA->>ROIHead: Return merged results
    ROIHead->>Model: Return final predictions
    Model->>InferenceAPI: Return detection results
    InferenceAPI->>User: Return final results
```

### Key Implementation Notes

1. **Result Mapping**: 
   - For each augmentation, the predictions need to be properly mapped back to the original image space
   - This is done using functions like `bbox_mapping` which handle flipping, scaling, and rotation

2. **Merging Strategy**:
   - For bounding boxes, the scores are typically averaged across augmentations
   - For masks, the predictions are averaged pixel-wise
   - After merging, non-maximum suppression is applied to remove duplicates

3. **Special Cases**:
   - When using TTA with models that have multiple prediction stages (like Cascade R-CNN), each stage's predictions are merged first
   - For models with multiple heads (detection and segmentation), TTA is applied to each head independently

Sources:
- [mmdet/models/roi_heads/test_mixins.py]()
- [mmdet/models/roi_heads/cascade_roi_head.py:421-444]()
- [mmdet/models/roi_heads/standard_roi_head.py:293-419]()

## Common Augmentations

The most commonly used augmentations for TTA in object detection are:

| Augmentation | Description | Implementation |
|--------------|-------------|----------------|
| Horizontal Flip | Mirror the image horizontally | Flip flag in img_meta |
| Multi-scale | Test with different image scales | Different scale_factors in img_meta |
| Rotation | Rotate the image by small angles | Not directly implemented in core TTA |
| Brightness/Contrast | Adjust image brightness or contrast | Not directly implemented in core TTA |

Sources:
- [mmdet/models/roi_heads/test_mixins.py:52-91]()
- [mmdet/models/roi_heads/test_mixins.py:141-171]()

## Conclusion

Test-Time Augmentation is a powerful technique to improve the robustness and accuracy of object detection and instance segmentation models. MMDetection provides a flexible and efficient implementation that supports various model architectures and augmentation strategies.

By using TTA, you can often achieve better performance on challenging test cases, especially for objects with unusual orientations, scales, or partial occlusions. However, this comes at the cost of increased inference time, as multiple augmented versions of each image need to be processed.

When implementing TTA in your own projects, consider the trade-off between improved accuracy and increased computation time, and choose augmentations that are most relevant to your specific use case.

---

# Page: Contributing to MMDetection

# Contributing to MMDetection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config-zh-cn.yaml](.pre-commit-config-zh-cn.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [configs/hrnet/metafile.yml](configs/hrnet/metafile.yml)
- [configs/panoptic_fpn/README.md](configs/panoptic_fpn/README.md)
- [configs/panoptic_fpn/metafile.yml](configs/panoptic_fpn/metafile.yml)
- [configs/res2net/metafile.yml](configs/res2net/metafile.yml)
- [configs/resnest/metafile.yml](configs/resnest/metafile.yml)
- [docker/serve/Dockerfile](docker/serve/Dockerfile)
- [docker/serve/config.properties](docker/serve/config.properties)
- [docker/serve/entrypoint.sh](docker/serve/entrypoint.sh)
- [docker/serve_cn/Dockerfile](docker/serve_cn/Dockerfile)
- [docs/en/get_started.md](docs/en/get_started.md)
- [docs/en/notes/changelog.md](docs/en/notes/changelog.md)
- [docs/en/notes/faq.md](docs/en/notes/faq.md)
- [docs/zh_cn/get_started.md](docs/zh_cn/get_started.md)
- [docs/zh_cn/notes/faq.md](docs/zh_cn/notes/faq.md)
- [mmdet/__init__.py](mmdet/__init__.py)
- [mmdet/utils/util_random.py](mmdet/utils/util_random.py)
- [mmdet/version.py](mmdet/version.py)
- [pytest.ini](pytest.ini)
- [requirements/mminstall.txt](requirements/mminstall.txt)
- [requirements/readthedocs.txt](requirements/readthedocs.txt)
- [setup.cfg](setup.cfg)
- [tools/dataset_converters/images2coco.py](tools/dataset_converters/images2coco.py)
- [tools/deployment/mmdet2torchserve.py](tools/deployment/mmdet2torchserve.py)
- [tools/deployment/mmdet_handler.py](tools/deployment/mmdet_handler.py)
- [tools/deployment/test_torchserver.py](tools/deployment/test_torchserver.py)

</details>



This document provides guidelines and instructions for contributing to the MMDetection project. It covers the full contribution workflow from setting up your development environment to submitting pull requests, as well as coding standards and testing requirements.

## Introduction

MMDetection is an open-source object detection toolbox based on PyTorch and part of the [OpenMMLab](https://openmmlab.com/) project. The codebase follows a modular design philosophy, making it easy to create customized detection systems by combining different components.

Contributions to MMDetection are welcome in various forms, including:
- Bug fixes
- New features or components
- Documentation improvements
- New models or improvements to existing ones
- Performance optimizations

## Setting Up the Development Environment

### Prerequisites

Before you start contributing, make sure you have set up the required development environment:

```bash
# Clone the MMDetection repository
git clone https://github.com/open-mmlab/mmdetection.git
cd mmdetection

# Install MMDetection in development mode
pip install -v -e .
# "-v" means verbose, or more output
# "-e" means installing in editable mode
# This allows you to modify the code without reinstalling
```

### Dependencies

MMDetection has dependencies on specific versions of PyTorch, MMCV, and MMEngine:

| MMDetection version | MMCV version | MMEngine version |
| :-----------------: | :---------------------: | :----------------------: |
| main | mmcv>=2.0.0, <2.2.0 | mmengine>=0.7.1, <1.0.0 |
| 3.3.0 | mmcv>=2.0.0, <2.2.0 | mmengine>=0.7.1, <1.0.0 |

Sources: [mmdet/__init__.py](), [mmdet/version.py](), [docs/en/notes/faq.md]()

### Setting up Pre-commit Hooks

MMDetection uses pre-commit hooks to ensure code quality. Install the pre-commit hooks to automatically check code style before committing:

```bash
pip install pre-commit
pre-commit install
```

This will install hooks from `.pre-commit-config.yaml` which includes:
- flake8: Python code style checking
- isort: Python import sorting
- yapf: Python code formatter
- docformatter: Formats docstrings
- trailing-whitespace: Removes trailing whitespaces
- check-yaml: Validates YAML files
- and other useful hooks

Sources: [.pre-commit-config.yaml](), [.pre-commit-config-zh-cn.yaml]()

## Understanding the Code Structure

Before making contributions, it's important to understand the overall architecture of MMDetection.

### MMDetection Architecture Overview

```mermaid
graph TD
    subgraph "Core Components"
        Registry["Registry System"] --> Models
        Registry --> Datasets
        Registry --> Transforms
        
        Models --> Backbones["Backbones (ResNet, HRNet, etc.)"]
        Models --> Necks["Necks (FPN, etc.)"]
        Models --> Heads["Heads (Dense, ROI)"]
        Models --> Losses["Loss Functions"]
        
        Datasets --> DataLoaders["Data Loaders"]
        Datasets --> Preprocessing["Preprocessing"]
        
        Transforms --> Augmentation["Data Augmentation"]
    end
    
    subgraph "Development Tools"
        Tests["Test Suite"]
        CI["CI/CD Pipeline"]
        PreCommit["Pre-commit Hooks"]
        Documentation["Documentation"]
    end
    
    subgraph "Contribution Workflow"
        Fork["Fork Repository"]
        Develop["Develop Feature/Fix"]
        Test["Run Tests"]
        PR["Create Pull Request"]
        Review["Code Review"]
        Merge["Merge"]
    end
    
    Fork --> Develop
    Develop --> Test
    Test --> PR
    PR --> Review
    Review --> Merge
```

Sources: [README.md](), [docs/en/get_started.md]()

### Component Registration System

MMDetection uses a registry system to manage different components like models, datasets, and transforms.

```mermaid
flowchart LR
    subgraph "Component Registration"
        Code["Your Code"] --> |"register_module"| Registry["REGISTRY"]
        Registry --> |"build_from_cfg"| Instance["Component Instance"]
        Config["Config File"] --> Instance
    end
    
    subgraph "Registry Types"
        MODELS["MODELS Registry"]
        DATASETS["DATASETS Registry"]
        TRANSFORMS["TRANSFORMS Registry"]
        HOOKS["HOOKS Registry"]
    end
    
    Registry --> MODELS
    Registry --> DATASETS
    Registry --> TRANSFORMS
    Registry --> HOOKS
```

Sources: [README.md]()

## Contribution Workflow

### Step 1: Fork and Clone

1. Fork the MMDetection repository on GitHub
2. Clone your forked repository locally
3. Add the original repository as an upstream remote

```bash
git clone https://github.com/YOUR_USERNAME/mmdetection.git
cd mmdetection
git remote add upstream https://github.com/open-mmlab/mmdetection.git
```

### Step 2: Create a New Branch

Create a new branch for your contribution:

```bash
git checkout -b feature/your-feature  # for new features
# or
git checkout -b fix/your-fix  # for bug fixes
```

### Step 3: Make Your Changes

Implement your changes following the coding guidelines.

### Step 4: Test Your Changes

Before submitting your changes, make sure to run the relevant tests:

```bash
# For changes to specific modules, run the corresponding tests
pytest tests/test_models/test_your_module.py

# For more extensive testing
pytest tests/
```

### Step 5: Commit Your Changes

Commit your changes with a descriptive commit message:

```bash
git add .
git commit -m "Your descriptive commit message"
```

The pre-commit hooks will automatically run to check code style. If issues are found, fix them and commit again.

### Step 6: Keep Your Branch Updated

Regularly update your branch with the latest changes from upstream:

```bash
git fetch upstream
git rebase upstream/main
```

### Step 7: Push Your Changes

Push your changes to your forked repository:

```bash
git push origin feature/your-feature
```

### Step 8: Create a Pull Request

Create a pull request from your branch to the main MMDetection repository. Provide a clear description of your changes, including:
- What problem does it solve
- How to test the changes
- Any dependencies or breaking changes

## Coding Guidelines

### Code Style

MMDetection follows a specific code style, which is enforced by pre-commit hooks:

1. Python code should follow PEP 8 guidelines
2. Use 4 spaces for indentation (not tabs)
3. Maximum line length is 79 characters
4. Imports should be organized according to the isort configuration
5. Docstrings should follow the Google style

### Documentation

Good documentation is essential for maintainability:

1. All modules, classes, and functions should have docstrings
2. Follow the existing documentation style
3. Update README files when adding new features
4. Add examples for complex functionality
5. Update API documentation for interface changes

### Testing

All contributions should include appropriate tests:

1. New features should have corresponding unit tests
2. Bug fixes should include tests that verify the fix
3. Tests should be placed in the `tests/` directory
4. Run existing tests to ensure no regressions

## Pull Request Guidelines

When submitting a pull request:

1. Make sure all tests pass
2. Ensure your code follows the style guidelines
3. Keep PRs focused on a single issue or feature
4. Write clear descriptions of your changes
5. Link to related issues if applicable
6. Be responsive to review comments

### PR Review Process

```mermaid
sequenceDiagram
    participant C as Contributor
    participant R as Reviewer
    participant M as Maintainer
    
    C->>R: Submit Pull Request
    R->>C: Review Comments
    C->>R: Address Feedback
    
    loop Review Process
        R->>C: Additional Feedback
        C->>R: Make Requested Changes
    end
    
    R->>M: Approve PR
    M->>C: Merge PR
```

Sources: [README.md]()

## Types of Contributions

### Implementing New Models

MMDetection supports various detection algorithms. When adding a new model:

1. Place model code in appropriate subdirectories under `mmdet/models/`
2. Add configuration files in `configs/`
3. Include documentation about the model
4. Add tests for the model
5. Provide pre-trained weights if available

### Adding New Features

When adding new features:

1. Discuss major features in GitHub issues first
2. Follow the modular design philosophy
3. Maintain backward compatibility when possible
4. Document the feature thoroughly

### Fixing Bugs

When fixing bugs:

1. Link to the issue you're fixing
2. Include a test that verifies the fix
3. Describe the root cause in the PR description

### Improving Documentation

Documentation improvements are always welcome:

1. Fix typos or clarify existing documentation
2. Add examples or tutorials
3. Improve API documentation

## Continuous Integration

MMDetection uses continuous integration to ensure code quality:

1. Code style checks are run automatically
2. Tests are run on different configurations
3. Documentation builds are verified

Make sure your PR passes all CI checks before requesting review.

## Community Guidelines

When contributing to MMDetection:

1. Be respectful to other contributors
2. Help review other PRs when possible
3. Follow project decisions and direction
4. Ask questions if something is unclear

## Conclusion

Your contributions to MMDetection are greatly appreciated! By following these guidelines, you'll help maintain the quality and reliability of the codebase. If you have any questions about contributing, please open an issue on GitHub.

For more information about the MMDetection architecture, please refer to the [Architecture Overview](#3) document.

Sources: [README.md](), [setup.cfg](), [.pre-commit-config.yaml]()