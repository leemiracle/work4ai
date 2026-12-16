<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 2 Installation and Setup · fetched 2026-11-19 -->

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

