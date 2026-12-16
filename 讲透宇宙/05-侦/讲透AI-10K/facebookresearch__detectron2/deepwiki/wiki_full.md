# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [MODEL_ZOO.md](MODEL_ZOO.md)
- [README.md](README.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [docs/conf.py](docs/conf.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [setup.py](setup.py)

</details>



Detectron2 is Facebook AI Research's computer vision framework that implements state-of-the-art object detection, instance segmentation, semantic segmentation, and keypoint detection algorithms. This document provides a high-level overview of the system architecture, components, and workflows of Detectron2.

For installation instructions, see [Installation Guide](#1.1). For a quick start guide, see [Getting Started](#1.2).

## System Architecture

Detectron2 is designed as a modular platform for computer vision research and applications. The system is composed of several interconnected components that enable both rapid experimentation and efficient deployment.

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System"]
        DataReg["Dataset Registration"]
        DataLoad["Data Loading"]
        Modeling["Model Architecture"]
        Training["Training Loop"]
        Eval["Evaluation"]
        Deploy["Deployment"]
    end

    Config --> Modeling
    Config --> DataLoad
    Config --> Training
    
    DataReg --> DataLoad
    Modeling --> Training
    Modeling --> Eval
    Training --> Eval
    Modeling --> Deploy

    DataLoad --> Training
```

Sources: 
- [setup.py:151-219](setup.py:151-219)
- [detectron2/engine/defaults.py:1-58](detectron2/engine/defaults.py:1-58)
- [detectron2/config/defaults.py:1-50](detectron2/config/defaults.py:1-50)

## Core Components

### Configuration System

Detectron2 uses a centralized configuration system to control all aspects of model training and inference. This system is built on YAML-based configs using the CfgNode class.

```mermaid
graph LR
    subgraph "Configuration System"
        YAML["YAML Files"] --> CfgNode["CfgNode (_C)"]
        CmdArgs["Command Line Args"] --> CfgNode
        CfgNode --> FrozenCfg["Frozen Config"]
        
        FrozenCfg --> BuildModel["build_model()"]
        FrozenCfg --> BuildDataLoader["build_detection_train_loader()"]
        FrozenCfg --> BuildOptimizer["build_optimizer()"]
        FrozenCfg --> BuildLRSched["build_lr_scheduler()"]
    end
```

Sources:
- [detectron2/config/defaults.py:1-30](detectron2/config/defaults.py:1-30)
- [detectron2/engine/defaults.py:82-143](detectron2/engine/defaults.py:82-143)
- [docs/tutorials/configs.md:1-25](docs/tutorials/configs.md:1-25)

### Data Pipeline

The data pipeline in Detectron2 handles dataset registration, loading, and processing.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        Register["DatasetCatalog.register()"] --> DataDict["Dataset Dictionaries"]
        MetaReg["MetadataCatalog.get()"] --> Metadata["Dataset Metadata"]
        
        DataDict --> Builder["build_detection_train_loader()"]
        Builder --> Mapper["DatasetMapper"]
        Mapper --> Transforms["Transforms (Augmentation)"]
        Transforms --> BatchDataLoader["Batched DataLoader"]
        
        BatchDataLoader --> Model["Model"]
    end
```

Sources:
- [detectron2/data/datasets/coco.py:25-104](detectron2/data/datasets/coco.py:25-104)
- [docs/tutorials/datasets.md:1-50](docs/tutorials/datasets.md:1-50)
- [detectron2/engine/defaults.py:574-583](detectron2/engine/defaults.py:574-583)

### Model Architecture

Detectron2 provides a hierarchical structure for model architectures, with meta-architectures, backbones, and heads.

```mermaid
classDiagram
    class MetaArchitecture {
        <<interface>>
        +forward(batched_inputs)
        +losses()
        +inference()
    }
    
    class GeneralizedRCNN {
        +backbone
        +proposal_generator
        +roi_heads
        +forward()
    }
    
    class RetinaNet {
        +backbone
        +head
        +forward()
    }
    
    class Backbone {
        <<interface>>
        +forward()
        +output_shape()
    }
    
    class ResNet {
        +stages
        +forward()
    }
    
    class FPN {
        +bottom_up
        +forward()
    }
    
    class ROIHeads {
        <<interface>>
        +forward()
    }
    
    class StandardROIHeads {
        +box_pooler
        +box_head
        +mask_head
        +forward()
    }
    
    MetaArchitecture <|-- GeneralizedRCNN
    MetaArchitecture <|-- RetinaNet
    
    Backbone <|-- ResNet
    Backbone <|-- FPN
    
    ROIHeads <|-- StandardROIHeads
    
    GeneralizedRCNN *-- Backbone
    GeneralizedRCNN *-- ROIHeads
    RetinaNet *-- Backbone
```

Sources:
- [detectron2/modeling/backbone/resnet.py:32-200](detectron2/modeling/backbone/resnet.py:32-200)
- [docs/tutorials/models.md:1-50](docs/tutorials/models.md:1-50)
- [docs/tutorials/write-models.md:1-20](docs/tutorials/write-models.md:1-20)

### Training System

Detectron2's training system is built around the TrainerBase class, with extensions for different training scenarios.

```mermaid
classDiagram
    class TrainerBase {
        +register_hooks()
        +train(start_iter, max_iter)
        +run_step()
    }
    
    class SimpleTrainer {
        +model
        +data_loader
        +optimizer
        +run_step()
    }
    
    class AMPTrainer {
        +grad_scaler
        +run_step()
    }
    
    class DefaultTrainer {
        +build_hooks()
        +build_writers()
        +build_evaluator()
    }
    
    class HookBase {
        +before_train()
        +after_train()
        +before_step()
        +after_step()
    }
    
    class EvalHook {
        +test_and_save_results()
    }
    
    class PeriodicWriter {
        +writers
    }
    
    TrainerBase <|-- SimpleTrainer
    SimpleTrainer <|-- AMPTrainer
    SimpleTrainer <|-- DefaultTrainer
    
    HookBase <|-- EvalHook
    HookBase <|-- PeriodicWriter
    
    TrainerBase "1" *-- "many" HookBase
```

Sources:
- [detectron2/engine/train_loop.py:94-225](detectron2/engine/train_loop.py:94-225)
- [detectron2/engine/defaults.py:355-398](detectron2/engine/defaults.py:355-398)
- [detectron2/engine/hooks.py:44-100](detectron2/engine/hooks.py:44-100)
- [docs/tutorials/training.md:1-20](docs/tutorials/training.md:1-20)

### Evaluation System

Detectron2 provides a flexible evaluation system based on DatasetEvaluator interface.

```mermaid
flowchart TD
    subgraph "Evaluation"
        ModelInference["Model Inference"] -->|Predictions| DatasetEval["DatasetEvaluator"]
        TestLoader["build_detection_test_loader()"] -->|Images| ModelInference
        DatasetEval -->|Metrics| Results["Evaluation Results"]
        
        subgraph "Evaluators"
            COCOEval["COCOEvaluator"]
            SemSegEval["SemSegEvaluator"]
            PanopticEval["PanopticEvaluator"]
        end
        
        DatasetEval -.-> COCOEval
        DatasetEval -.-> SemSegEval
        DatasetEval -.-> PanopticEval
    end
```

Sources:
- [detectron2/evaluation/evaluator.py:15-100](detectron2/evaluation/evaluator.py:15-100)
- [detectron2/engine/defaults.py:595-666](detectron2/engine/defaults.py:595-666)
- [docs/tutorials/evaluation.md:1-13](docs/tutorials/evaluation.md:1-13)

## Data Flow

The following diagram illustrates how data flows through Detectron2 during both training and inference.

```mermaid
flowchart TD
    subgraph "Training Flow"
        DataReg["DatasetCatalog.register()"] --> DataLoader["build_detection_train_loader()"]
        DataLoader --> Batch["Batched Data"]
        Batch --> ModelForward["Model Forward Pass"]
        ModelForward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Pass"]
        Backward --> Optimizer["Optimizer Step"]
        Optimizer --> NextIter["Next Iteration"]
        NextIter --> Batch
    end
    
    subgraph "Inference Flow"
        InputImg["Input Image"] --> Preprocess["Preprocessing"]
        Preprocess --> ModelInfer["Model Inference"]
        ModelInfer --> Postprocess["Postprocessing"]
        Postprocess --> Results["Results (Instances)"]
        Results --> Visualizer["Visualizer"]
    end
```

Sources:
- [detectron2/engine/defaults.py:284-352](detectron2/engine/defaults.py:284-352)
- [detectron2/engine/train_loop.py:226-340](detectron2/engine/train_loop.py:226-340)
- [docs/tutorials/models.md:63-96](docs/tutorials/models.md:63-96)

## Standard Data Formats

### Model Input Format

Detectron2 models use a standard input format for both training and inference. Models take a `list[dict]` as input, where each dict contains information about one image.

Key fields in the input dict include:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `image` | Tensor | Image tensor in (C, H, W) format |
| `height`, `width` | int | Original image dimensions |
| `instances` | Instances | Contains ground truth annotations for training |
| `sem_seg` | Tensor | Semantic segmentation ground truth |
| `proposals` | Instances | Pre-computed proposals for Fast R-CNN |

Sources:
- [docs/tutorials/models.md:62-96](docs/tutorials/models.md:62-96)
- [detectron2/engine/defaults.py:329-349](detectron2/engine/defaults.py:329-349)

### Model Output Format

During training, models output a dict of losses. During inference, they output a `list[dict]`, with each dict containing predictions for one image.

Key fields in the output dict include:

| Field | Type | Description |
| ----- | ---- | ----------- |
| `instances` | Instances | Detection/segmentation results |
| `sem_seg` | Tensor | Semantic segmentation prediction |
| `proposals` | Instances | Region proposals for detector |
| `panoptic_seg` | Tuple | Panoptic segmentation prediction |

Sources:
- [docs/tutorials/models.md:107-130](docs/tutorials/models.md:107-130)

## Events and Metrics

Detectron2 provides a comprehensive event system for tracking metrics and visualizing progress during training.

```mermaid
flowchart LR
    subgraph "Events & Metrics"
        Storage["EventStorage"] --> Writer["EventWriter"]
        
        subgraph "Writers"
            JSONWriter["JSONWriter"]
            TensorBoard["TensorboardXWriter"]
            Console["CommonMetricPrinter"]
        end
        
        Writer --> JSONWriter
        Writer --> TensorBoard
        Writer --> Console
        
        Model --> |"metrics"| Storage
        Storage --> |"smoothed metrics"| Writer
    end
```

Sources:
- [detectron2/utils/events.py:321-557](detectron2/utils/events.py:321-557)
- [detectron2/engine/defaults.py:262-281](detectron2/engine/defaults.py:262-281)
- [detectron2/engine/hooks.py:157-189](detectron2/engine/hooks.py:157-189)

## Extending Detectron2

Detectron2 provides several extension points for customization:

1. **Custom datasets**: Register new datasets through the DatasetCatalog and MetadataCatalog
2. **Custom models**: Register new backbones, heads, or meta-architectures
3. **Custom training loop**: Implement a custom Trainer or use hooks to customize DefaultTrainer
4. **Custom data loading**: Define a custom mapper or augmentation pipeline

Sources:
- [docs/tutorials/datasets.md:19-50](docs/tutorials/datasets.md:19-50)
- [docs/tutorials/write-models.md:10-24](docs/tutorials/write-models.md:10-24)
- [docs/tutorials/training.md:6-22](docs/tutorials/training.md:6-22)

## Model Zoo

Detectron2 provides a large collection of pre-trained models for various computer vision tasks, available through the model zoo.

```mermaid
flowchart TD
    subgraph "Model Zoo"
        RCNN["Faster/Mask R-CNN"]
        RetinaNet["RetinaNet"]
        PanopticFPN["Panoptic FPN"]
        SemanticFPN["Semantic FPN"]
        
        subgraph "Backbones"
            ResNet50["ResNet-50"]
            ResNet101["ResNet-101"]
            ResNeXt["ResNeXt"]
        end
        
        RCNN --> ResNet50
        RCNN --> ResNet101
        RCNN --> ResNeXt
        
        RetinaNet --> ResNet50
        RetinaNet --> ResNet101
        
        PanopticFPN --> ResNet50
        PanopticFPN --> ResNet101
        
        SemanticFPN --> ResNet50
        SemanticFPN --> ResNet101
    end
```

Sources:
- [MODEL_ZOO.md:1-50](MODEL_ZOO.md:1-50)
- [setup.py:110-140](setup.py:110-140)

## Conclusion

Detectron2 is a comprehensive computer vision framework that provides state-of-the-art detection and segmentation algorithms. Its modular design allows for flexibility in research and production use cases, while its standardized interfaces make it accessible for both beginners and experts.

For more detailed information on specific components, refer to the other sections in this wiki.

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install_linux_gpu_dep/action.yml](.github/actions/install_linux_gpu_dep/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/conf.py](docs/conf.py)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing Detectron2, including system requirements, installation methods, dependency management, and troubleshooting common issues. For information about getting started with training and inference after installation, see [Getting Started](#1.2).

## System Requirements

Detectron2 has specific system and software requirements that must be met before installation.

### Platform Support

| Platform | Support Level | Notes |
|----------|---------------|-------|
| Linux | Full | Primary development platform |
| macOS | Full | Supported with some compiler considerations |
| Windows | Limited | Continuous build support but no official support |

### Core Dependencies

```mermaid
graph TD
    Python["Python >= 3.7"] --> PyTorch["PyTorch >= 1.8"]
    PyTorch --> TorchVision["TorchVision (matching version)"]
    Python --> GCC["GCC & G++ >= 5.4"]
    GCC --> Ninja["Ninja (optional, recommended)"]
    PyTorch --> CUDA["CUDA (optional)"]
    CUDA --> CUDAToolkit["CUDA Toolkit"]
    Python --> OpenCV["OpenCV (optional)"]
    
    style Python fill:#f9f9f9
    style PyTorch fill:#f9f9f9
    style CUDA fill:#e6f3ff
```

**Installation Dependency Flow**

Sources: [setup.py:13-14](), [INSTALL.md:4-7]()

The installation process validates PyTorch version compatibility at build time through the assertion in [setup.py:13-14]().

### Python Dependencies

Detectron2 requires numerous Python packages, categorized by necessity:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Required** | `Pillow>=7.1`, `matplotlib`, `pycocotools>=2.0.2` | Core functionality |
| **Configuration** | `yacs>=0.1.8`, `omegaconf>=2.1`, `hydra-core>=1.1` | Config management |
| **Utilities** | `termcolor>=1.1`, `tabulate`, `tqdm>4.29.0` | Logging and progress |
| **Training** | `tensorboard`, `fvcore>=0.1.5`, `iopath>=0.1.7` | Training infrastructure |

Sources: [setup.py:162-196]()

## Installation Methods

### Method 1: Install from GitHub (Recommended)

The simplest installation method for most users:

```bash
python -m pip install 'git+https://github.com/facebookresearch/detectron2.git'
# Add --user if you don't have system-wide pip permissions
```

### Method 2: Local Development Installation

For development or customization:

```bash
git clone https://github.com/facebookresearch/detectron2.git
cd detectron2
python -m pip install -e .
```

### Method 3: macOS-Specific Installation

macOS requires specific compiler environment variables:

```bash
CC=clang CXX=clang++ ARCHFLAGS="-arch x86_64" python -m pip install -e detectron2
```

Sources: [INSTALL.md:14-24]()

## C++ Extensions Compilation

Detectron2 includes C++ extensions that are compiled during installation. The compilation process is handled by `get_extensions()` function in setup.py.

```mermaid
graph LR
    setup_start["setup.py execution"] --> check_torch["Check PyTorch >= 1.8"]
    check_torch --> get_ext["get_extensions()"]
    get_ext --> check_cuda{"CUDA Available?"}
    
    check_cuda -->|Yes| cuda_ext["CUDAExtension"]
    check_cuda -->|No| cpp_ext["CppExtension"]
    
    cuda_ext --> compile_cuda["Compile CUDA sources"]
    cpp_ext --> compile_cpp["Compile CPU sources"]
    
    compile_cuda --> detectron2_c["detectron2._C module"]
    compile_cpp --> detectron2_c
    
    detectron2_c --> install_complete["Installation Complete"]
```

**C++ Extension Compilation Process**

The extension compilation logic supports both CUDA and CPU-only builds:

- **CUDA Build**: Activated when `torch.cuda.is_available()` and `CUDA_HOME` is set
- **ROCm Support**: Alternative GPU platform support for AMD hardware  
- **CPU Fallback**: Pure C++ compilation when CUDA is unavailable

Sources: [setup.py:40-107]()

### CUDA Configuration

CUDA compilation requires specific environment setup:

| Environment Variable | Purpose | Example |
|---------------------|---------|---------|
| `CUDA_HOME` | CUDA installation path | `/usr/local/cuda` |
| `NVCC_FLAGS` | Additional NVCC compiler flags | `"-O3 -arch=sm_70"` |
| `TORCH_CUDA_ARCH_LIST` | Target GPU architectures | `"6.0;7.0;8.0"` |
| `FORCE_CUDA` | Force CUDA compilation | `"1"` |

Sources: [setup.py:66-94]()

## Environment Validation

Before installation, validate your environment using the provided diagnostic script:

```bash
python -c 'import torch; from torch.utils.cpp_extension import CUDA_HOME; print(torch.cuda.is_available(), CUDA_HOME)'
```

This should output `(True, a directory with cuda)` for GPU installations.

Post-installation, verify the build with:

```bash
python -m detectron2.utils.collect_env
```

Sources: [INSTALL.md:86-90](), [INSTALL.md:105]()

## Docker Installation

For containerized environments, use the official Dockerfile:

```mermaid
graph TD
    base["nvidia/cuda:11.1.1-cudnn8-devel-ubuntu18.04"] --> deps["Install System Dependencies"]
    deps --> user["Create Non-root User"]
    user --> python_deps["Install Python Dependencies"]
    python_deps --> torch["Install PyTorch + TorchVision"]
    torch --> fvcore["Install fvcore"]
    fvcore --> clone["Clone Detectron2"]
    clone --> force_cuda["Set FORCE_CUDA=1"]
    force_cuda --> build["Build Detectron2"]
    build --> ready["Container Ready"]
    
    style base fill:#f9f9f9
    style ready fill:#e6f3ff
```

**Docker Installation Flow**

Key Docker build considerations:
- `FORCE_CUDA="1"` environment variable required during Docker build
- `TORCH_CUDA_ARCH_LIST` controls GPU architecture support
- Default builds support multiple architectures but take longer

Sources: [docker/Dockerfile:1-48]()

## CI/CD Testing Matrix

Detectron2 is continuously tested across multiple environments:

| Platform | Python | PyTorch Versions | CUDA Support |
|----------|---------|------------------|-------------|
| Ubuntu GPU | 3.8 | 1.13.1, 2.2.2 | CUDA 11.7, 12.5 |
| Ubuntu CPU | 3.8 | 1.13.1, 2.2.2 | No |
| macOS | 3.8 | 1.13.1, 2.2.2 | No |
| Windows | 3.8 | 1.13.1, 2.2.2 | No |

Sources: [.github/workflows/workflow.yml:36-243]()

## Troubleshooting Common Issues

### PyTorch Version Mismatch

**Symptoms**: Undefined symbols containing "TH..", "at::Tensor..", "torch.."

**Solution**: 
1. Uninstall existing PyTorch and torchvision
2. Reinstall matching versions from [pytorch.org](https://pytorch.org)
3. Rebuild Detectron2: `rm -rf build/ **/*.so` then reinstall

### CUDA Compilation Issues

**Symptoms**: "nvcc not found" or "Not compiled with GPU support"

**Diagnosis**:
```bash
python -c 'import torch; from torch.utils.cpp_extension import CUDA_HOME; print(torch.cuda.is_available(), CUDA_HOME)'
```

**Solutions**:
- Install CUDA toolkit matching PyTorch version
- Set `CUDA_HOME` environment variable
- For CPU-only: Set `MODEL.DEVICE='cpu'` in config

### GPU Architecture Mismatch

**Symptoms**: "invalid device function" or "no kernel image available"

**Solution**: Rebuild with correct architecture list:
```bash
export TORCH_CUDA_ARCH_LIST="6.0;7.0;8.0"  # Adjust for your GPU
rm -rf build/ **/*.so
pip install -e .
```

### C++ Compiler Issues

**Symptoms**: "GLIBCXX.." symbols or C++ symbols not found

**Solutions**:
- Update conda runtime: `conda update libgcc`
- Use compatible compiler versions (see CUDA documentation)
- Set `LD_PRELOAD=/path/to/libstdc++.so` if needed

Sources: [INSTALL.md:29-219]()

## Rebuilding After Changes

After PyTorch updates or local modifications:

```bash
rm -rf build/ **/*.so
python -m pip install -e .
```

This cleans the build cache and forces recompilation of C++ extensions.

Sources: [INSTALL.md:26-27]()

## Special Environment Instructions

### Google Colab
Detectron2 includes step-by-step Colab installation instructions in their official tutorial notebook.

### Development Environment
For development with additional linting and testing tools:

```bash
pip install -e .[dev]
```

This installs development dependencies including `flake8`, `isort`, and `black` formatters.

Sources: [setup.py:208-216]()

The installation process integrates with Detectron2's modular architecture, ensuring that all core components (data pipeline, model architectures, training infrastructure) are properly configured and accessible after successful installation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [MODEL_ZOO.md](MODEL_ZOO.md)
- [README.md](README.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [docs/conf.py](docs/conf.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [setup.py](setup.py)

</details>



This guide covers basic usage of Detectron2: running inference with pre-trained models, training your first model, and using Detectron2 APIs programmatically. For installation instructions, see [Installation Guide](#1.1). For advanced topics like custom datasets, model architectures, and deployment, see the relevant sections in this wiki.

## Quick Inference with Pre-trained Models

Detectron2 provides a demo script to run inference on images, videos, or webcam input using pre-trained models from the Model Zoo (see [Model Zoo](#7)).

### Running the Demo Script

The demo script is located at [demo/demo.py](). It accepts various input sources and displays predictions with visualizations.

**Basic Usage:**

```bash
cd demo/
python demo.py --config-file ../configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
  --input input1.jpg input2.jpg \
  --opts MODEL.WEIGHTS detectron2://COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl
```

**Command Line Options:**

| Option | Description | Example |
|--------|-------------|---------|
| `--config-file` | Path to model config file | `../configs/COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml` |
| `--input` | Input image files | `image1.jpg image2.jpg` |
| `--webcam` | Use webcam as input | `--webcam` |
| `--video-input` | Input video file | `--video-input video.mp4` |
| `--output` | Output directory or file | `--output output_dir/` |
| `--opts` | Modify config options | `MODEL.DEVICE cpu` |

**Additional Options:**
- Run on CPU: Add `MODEL.DEVICE cpu` after `--opts`
- Save outputs: Use `--output output_dir/` to save visualizations
- Adjust confidence threshold: Add `MODEL.ROI_HEADS.SCORE_THRESH_TEST 0.7` after `--opts`

### Selecting Pre-trained Models

Pre-trained models are available in the Model Zoo. Each model has:
- A **config file** (e.g., `mask_rcnn_R_50_FPN_3x.yaml`) defining the architecture and training settings
- **Model weights** (e.g., `model_final_f10217.pkl`) containing trained parameters

Common model architectures from [MODEL_ZOO.md:76-250]():
- **Faster R-CNN**: Object detection with bounding boxes
- **Mask R-CNN**: Instance segmentation (objects + masks)
- **RetinaNet**: Single-stage detector
- **Keypoint R-CNN**: Person keypoint detection

### Inference Workflow Diagram

```mermaid
graph TB
    Input["Input Image(s)<br/>--input files"]
    ConfigFile["Config File<br/>configs/**/*.yaml"]
    Weights["Model Weights<br/>MODEL.WEIGHTS"]
    
    DemoScript["demo.py"]
    DefaultPredictor["DefaultPredictor"]
    BuildModel["build_model(cfg)"]
    LoadWeights["DetectionCheckpointer.load()"]
    
    Preprocess["Preprocessing<br/>resize, normalize"]
    ModelForward["model(inputs)"]
    Postprocess["Postprocessing<br/>scale to original size"]
    
    Visualizer["Visualizer.draw_instance_predictions()"]
    Output["Output<br/>images/video with predictions"]
    
    Input --> DemoScript
    ConfigFile --> DemoScript
    Weights --> DemoScript
    
    DemoScript --> DefaultPredictor
    DefaultPredictor --> BuildModel
    DefaultPredictor --> LoadWeights
    
    DefaultPredictor --> Preprocess
    Preprocess --> ModelForward
    ModelForward --> Postprocess
    Postprocess --> Visualizer
    Visualizer --> Output
```

Sources: [GETTING_STARTED.md:11-33](), [docs/tutorials/models.md:49-54]()

## Training Your First Model

Detectron2 provides training scripts that work with all builtin configs. The primary training script is [tools/train_net.py](), which uses the `DefaultTrainer` abstraction.

### Prerequisites

Before training, you must:
1. **Register your dataset** - See [Dataset Catalog & Registration](#2.1) for details
2. **Prepare a config file** - Use a base config from `configs/` or create your own

For COCO dataset setup, follow [datasets/README.md]() to download and organize the data.

### Training Workflow Diagram

```mermaid
graph TB
    CLI["Command Line<br/>train_net.py --config-file"]
    ConfigFile["Config File<br/>*.yaml"]
    DatasetReg["Dataset Registration<br/>DatasetCatalog.register()"]
    
    SetupLogging["default_setup()<br/>logging, output dir"]
    BuildModel["build_model(cfg)"]
    BuildOptimizer["build_optimizer(cfg, model)"]
    BuildTrainLoader["build_detection_train_loader(cfg)"]
    BuildTestLoader["build_detection_test_loader(cfg)"]
    
    DefaultTrainer["DefaultTrainer"]
    TrainingLoop["Training Loop<br/>for iteration in data"]
    
    FetchBatch["DataLoader yields batch"]
    Forward["model(batch)<br/>compute losses"]
    Backward["loss.backward()<br/>optimizer.step()"]
    Hooks["Execute Hooks<br/>LR, Checkpoint, Eval"]
    
    Checkpoint["Save Checkpoints<br/>model_*.pth"]
    Metrics["Log Metrics<br/>metrics.json, tensorboard"]
    
    CLI --> ConfigFile
    ConfigFile --> SetupLogging
    
    SetupLogging --> BuildModel
    BuildModel --> BuildOptimizer
    BuildOptimizer --> BuildTrainLoader
    BuildTrainLoader --> BuildTestLoader
    
    BuildModel --> DefaultTrainer
    BuildOptimizer --> DefaultTrainer
    BuildTrainLoader --> DefaultTrainer
    BuildTestLoader --> DefaultTrainer
    
    DefaultTrainer --> TrainingLoop
    TrainingLoop --> FetchBatch
    FetchBatch --> Forward
    Forward --> Backward
    Backward --> Hooks
    
    Hooks --> Checkpoint
    Hooks --> Metrics
    Hooks -.next iteration.-> FetchBatch
```

Sources: [GETTING_STARTED.md:35-69](), Diagram 3 from system architecture

### Basic Training Command

Train with the default 8-GPU configuration:

```bash
cd tools/
./train_net.py --num-gpus 8 \
  --config-file ../configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x.yaml
```

### Single GPU Training

For 1-GPU training, adjust the batch size and learning rate according to the [linear scaling rule](https://arxiv.org/abs/1706.02677):

```bash
./train_net.py \
  --config-file ../configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x.yaml \
  --num-gpus 1 SOLVER.IMS_PER_BATCH 2 SOLVER.BASE_LR 0.0025
```

**Parameter Adjustments:**
- `SOLVER.IMS_PER_BATCH`: Total batch size across all GPUs (default: 16 for 8 GPUs → 2 for 1 GPU)
- `SOLVER.BASE_LR`: Learning rate scaled linearly with batch size (default: 0.02 → 0.0025)

### Evaluation

Evaluate a trained model on the test set:

```bash
./train_net.py \
  --config-file ../configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x.yaml \
  --eval-only MODEL.WEIGHTS /path/to/model_final.pth
```

### Training Outputs

Training produces several outputs in the `output/` directory:

| File | Description |
|------|-------------|
| `model_final.pth` | Final model checkpoint |
| `model_NNNNNNN.pth` | Periodic checkpoints (at iterations NNNNNNN) |
| `metrics.json` | Training metrics (loss, AP, etc.) in JSON format |
| `events.out.tfevents.*` | TensorBoard event files |
| `log.txt` | Training log |

Sources: [GETTING_STARTED.md:35-69](), [MODEL_ZOO.md:14-28]()

## Using Detectron2 APIs Programmatically

Beyond command-line tools, you can use Detectron2's Python APIs directly for custom workflows. This section shows common patterns.

### Running Inference with DefaultPredictor

`DefaultPredictor` provides a simple interface for running inference on single images:

```python
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.data import MetadataCatalog
from detectron2.utils.visualizer import Visualizer
import cv2

# Setup configuration
cfg = get_cfg()
cfg.merge_from_file("configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml")
cfg.MODEL.WEIGHTS = "detectron2://COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl"
cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.5  # Confidence threshold
cfg.MODEL.DEVICE = "cuda"  # or "cpu"

# Create predictor
predictor = DefaultPredictor(cfg)

# Run inference
im = cv2.imread("input.jpg")
outputs = predictor(im)

# Visualize results
v = Visualizer(im[:, :, ::-1], MetadataCatalog.get(cfg.DATASETS.TRAIN[0]), scale=1.2)
out = v.draw_instance_predictions(outputs["instances"].to("cpu"))
cv2.imwrite("output.jpg", out.get_image()[:, :, ::-1])
```

**Output Format:**

The `outputs` dictionary contains (for instance detection/segmentation):
- `outputs["instances"]`: An `Instances` object with:
  - `pred_boxes`: Bounding boxes as a `Boxes` object
  - `scores`: Confidence scores (Tensor)
  - `pred_classes`: Class labels (Tensor)
  - `pred_masks`: Segmentation masks (Tensor, H×W per instance)

Sources: [docs/tutorials/models.md:49-60](), [docs/tutorials/models.md:107-144]()

### Building and Loading Models

For more control, build models explicitly and load checkpoints:

```python
from detectron2.config import get_cfg
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer
import torch

# Setup config
cfg = get_cfg()
cfg.merge_from_file("configs/COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")
cfg.MODEL.ROI_HEADS.NUM_CLASSES = 80  # Number of classes

# Build model
model = build_model(cfg)  # Returns a torch.nn.Module
model.eval()

# Load weights
checkpointer = DetectionCheckpointer(model)
checkpointer.load("model_final.pth")

# Run inference
with torch.no_grad():
    # inputs: list[dict], each dict has "image", "height", "width"
    outputs = model(inputs)
```

**Model Input Format:**

Models expect `inputs` as a `list[dict]`, where each dict contains:
- `"image"`: Tensor of shape (C, H, W)
- `"height"`: Original image height (for output scaling)
- `"width"`: Original image width (for output scaling)
- `"instances"`: Ground truth `Instances` (for training only)

Sources: [docs/tutorials/models.md:3-28](), [docs/tutorials/models.md:62-96]()

### Configuration System Overview

```mermaid
graph LR
    YAMLConfig["YAML Config Files<br/>configs/**/*.yaml"]
    BaseConfig["Base Configs<br/>_BASE_: parent.yaml"]
    CLIOverride["CLI Overrides<br/>--opts KEY VALUE"]
    
    GetCfg["get_cfg()"]
    CfgNode["CfgNode Object<br/>cfg.*"]
    
    MergeFile["cfg.merge_from_file()"]
    MergeList["cfg.merge_from_list()"]
    
    BuildModel["build_model(cfg)"]
    BuildOptimizer["build_optimizer(cfg, model)"]
    BuildLoader["build_detection_train_loader(cfg)"]
    
    YAMLConfig --> MergeFile
    BaseConfig --> MergeFile
    CLIOverride --> MergeList
    
    GetCfg --> CfgNode
    MergeFile --> CfgNode
    MergeList --> CfgNode
    
    CfgNode --> BuildModel
    CfgNode --> BuildOptimizer
    CfgNode --> BuildLoader
```

**Key Config Fields:**

| Config Field | Purpose | Example Value |
|--------------|---------|---------------|
| `MODEL.META_ARCHITECTURE` | Model type | `"GeneralizedRCNN"` |
| `MODEL.BACKBONE.NAME` | Backbone architecture | `"build_resnet_fpn_backbone"` |
| `MODEL.WEIGHTS` | Pre-trained weights path | `"detectron2://..."` or file path |
| `DATASETS.TRAIN` | Training dataset names | `("coco_2017_train",)` |
| `DATASETS.TEST` | Test dataset names | `("coco_2017_val",)` |
| `SOLVER.IMS_PER_BATCH` | Total batch size | `16` |
| `SOLVER.BASE_LR` | Base learning rate | `0.02` |
| `SOLVER.MAX_ITER` | Training iterations | `90000` |
| `MODEL.DEVICE` | Device to use | `"cuda"` or `"cpu"` |

Sources: [docs/tutorials/configs.md:1-44](), [docs/tutorials/models.md:3-13]()

### Registering Custom Datasets

To use a custom dataset, register it with `DatasetCatalog` and optionally add metadata:

```python
from detectron2.data import DatasetCatalog, MetadataCatalog

def get_my_dataset_dicts():
    # Return list[dict] in Detectron2 format
    # Each dict has: file_name, height, width, image_id, annotations
    return [
        {
            "file_name": "image1.jpg",
            "height": 480,
            "width": 640,
            "image_id": 0,
            "annotations": [
                {
                    "bbox": [100, 100, 200, 200],  # x, y, w, h
                    "bbox_mode": 1,  # BoxMode.XYWH_ABS
                    "category_id": 0,
                    "segmentation": [[x1, y1, x2, y2, ...]],  # polygon
                }
            ]
        }
    ]

# Register dataset
DatasetCatalog.register("my_dataset", get_my_dataset_dicts)

# Add metadata
MetadataCatalog.get("my_dataset").set(
    thing_classes=["person", "car", "dog"]
)

# Use in config
cfg.DATASETS.TRAIN = ("my_dataset",)
```

For COCO-format datasets, use the convenience function:

```python
from detectron2.data.datasets import register_coco_instances

register_coco_instances(
    "my_coco_dataset",
    {},
    "annotations.json",
    "image_directory/"
)
```

Sources: [docs/tutorials/datasets.md:19-47](), [docs/tutorials/datasets.md:248-260](), [detectron2/data/datasets/coco.py:489-518]()

## Component Interaction Diagram

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["Config YAML<br/>*.yaml"]
        CfgNode["CfgNode<br/>cfg object"]
    end
    
    subgraph "Data Layer"
        DatasetCatalog["DatasetCatalog<br/>.register(), .get()"]
        MetadataCatalog["MetadataCatalog<br/>.get(), .set()"]
        DatasetMapper["DatasetMapper<br/>augmentation, formatting"]
        DataLoader["DataLoader<br/>batching, sampling"]
    end
    
    subgraph "Model Layer"
        METAARCH["META_ARCH_REGISTRY<br/>GeneralizedRCNN, RetinaNet"]
        BuildModel["build_model(cfg)"]
        Backbone["Backbone<br/>ResNet, FPN"]
        ROIHeads["ROIHeads<br/>box/mask prediction"]
        RPN["RPN<br/>proposal generation"]
    end
    
    subgraph "Training Layer"
        DefaultTrainer["DefaultTrainer<br/>training loop + hooks"]
        Optimizer["Optimizer<br/>SGD, Adam"]
        LRScheduler["LRScheduler<br/>WarmupMultiStepLR"]
        Checkpointer["DetectionCheckpointer<br/>save/load weights"]
    end
    
    subgraph "Inference Layer"
        DefaultPredictor["DefaultPredictor<br/>simple inference API"]
        Visualizer["Visualizer<br/>draw predictions"]
    end
    
    ConfigYAML --> CfgNode
    
    CfgNode --> DatasetCatalog
    CfgNode --> BuildModel
    CfgNode --> DefaultTrainer
    CfgNode --> DefaultPredictor
    
    DatasetCatalog --> DatasetMapper
    MetadataCatalog --> DatasetMapper
    DatasetMapper --> DataLoader
    
    BuildModel --> METAARCH
    METAARCH --> Backbone
    METAARCH --> RPN
    METAARCH --> ROIHeads
    
    BuildModel --> DefaultTrainer
    DataLoader --> DefaultTrainer
    DefaultTrainer --> Optimizer
    DefaultTrainer --> LRScheduler
    DefaultTrainer --> Checkpointer
    
    BuildModel --> DefaultPredictor
    Checkpointer --> DefaultPredictor
    DefaultPredictor --> Visualizer
```

Sources: Diagram 1, Diagram 7 from system architecture

## Next Steps

Now that you understand the basics, explore these topics:

- **[Dataset Catalog & Registration](#2.1)**: Learn about dataset formats and registration in detail
- **[Configuration System](#4.2)**: Deep dive into Yacs and LazyConfig systems
- **[Model Architecture](#3)**: Understand meta-architectures, backbones, and model components
- **[Training System](#4)**: Customize trainers, hooks, and training workflows
- **[Model Zoo](#7)**: Browse pre-trained models and baselines
- **[Deployment](#8)**: Export models for production using TorchScript or ONNX

For hands-on practice, refer to the [Colab Notebook](https://colab.research.google.com/drive/16jcaJoc6bCFAQ96jDe2HwtXj7BMD_-m5) which demonstrates:
- Running inference with various pre-trained models
- Training a model on a custom dataset
- Visualizing predictions

Sources: [GETTING_STARTED.md:71-79](), [README.md:32-38]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/data/__init__.py](detectron2/data/__init__.py)
- [detectron2/data/build.py](detectron2/data/build.py)
- [detectron2/data/common.py](detectron2/data/common.py)
- [detectron2/data/dataset_mapper.py](detectron2/data/dataset_mapper.py)
- [detectron2/data/detection_utils.py](detectron2/data/detection_utils.py)
- [detectron2/data/samplers/__init__.py](detectron2/data/samplers/__init__.py)
- [detectron2/data/samplers/distributed_sampler.py](detectron2/data/samplers/distributed_sampler.py)
- [detectron2/data/transforms/augmentation.py](detectron2/data/transforms/augmentation.py)
- [detectron2/data/transforms/augmentation_impl.py](detectron2/data/transforms/augmentation_impl.py)
- [detectron2/utils/env.py](detectron2/utils/env.py)
- [detectron2/utils/serialize.py](detectron2/utils/serialize.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/test_detection_utils.py](tests/data/test_detection_utils.py)
- [tests/data/test_sampler.py](tests/data/test_sampler.py)
- [tests/data/test_transforms.py](tests/data/test_transforms.py)
- [tools/benchmark.py](tools/benchmark.py)

</details>



The Data Pipeline system in Detectron2 manages the complete flow of data from raw datasets to model inputs during training and inference. This includes dataset registration, data loading, preprocessing, augmentation, batching, and sampling strategies. The pipeline is designed to be flexible, efficient, and extensible to support various computer vision tasks including object detection, instance segmentation, and keypoint detection.

For information about model architectures that consume this data, see [Model Architecture](#3). For details about the training system that orchestrates the data pipeline, see [Training System](#4).

## Data Flow Overview

The following diagram illustrates the complete data flow from raw datasets to model consumption:

```mermaid
graph TD
    subgraph "Dataset Registration"
        A[Raw Dataset Files] --> B["DatasetCatalog.register()"]
        B --> C["MetadataCatalog.get()"]
    end
    
    subgraph "Data Loading"
        D["get_detection_dataset_dicts()"] --> E["DatasetFromList"]
        E --> F["MapDataset with DatasetMapper"]
        F --> G["ToIterableDataset with Sampler"]
    end
    
    subgraph "Augmentation & Preprocessing"
        H["DatasetMapper.__call__()"] --> I["read_image()"]
        I --> J["AugmentationList"]
        J --> K["annotations_to_instances()"]
        K --> L["Tensor Conversion"]
    end
    
    subgraph "Batching & Sampling"
        M["TrainingSampler / InferenceSampler"] --> N["build_batch_data_loader()"]
        N --> O["AspectRatioGroupedDataset"]
        O --> P["DataLoader"]
    end
    
    subgraph "Model Consumption"
        Q["Batched Data"] --> R["Model Forward Pass"]
    end
    
    C --> D
    D --> H
    G --> M
    L --> Q
    P --> Q
    
    style B fill:#e1f5fe
    style F fill:#f3e5f5
    style N fill:#e8f5e8
```

Sources: [detectron2/data/build.py:217-291](), [detectron2/data/dataset_mapper.py:144-191](), [detectron2/data/common.py:84-340]()

## Core Components

### Dataset Management

The pipeline begins with dataset registration through `DatasetCatalog` and `MetadataCatalog`. These components provide a unified interface for accessing different datasets regardless of their underlying format:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DatasetCatalog` | Maps dataset names to functions that load dataset dictionaries | `register()`, `get()`, `keys()` |
| `MetadataCatalog` | Stores dataset metadata (class names, colors, etc.) | `get()`, `set()` |

### Data Loading Functions

The core data loading is handled by several key functions:

- `get_detection_dataset_dicts()`: Loads and merges multiple datasets, applies filtering
- `build_detection_train_loader()`: Creates training data loaders with augmentation
- `build_detection_test_loader()`: Creates inference data loaders
- `build_batch_data_loader()`: Low-level batching with support for aspect ratio grouping

### Data Transformation Pipeline

```mermaid
graph LR
    subgraph "DatasetMapper Processing"
        A["Dataset Dict"] --> B["read_image()"]
        B --> C["AugmentationList.__call__()"]
        C --> D["transform_instance_annotations()"]
        D --> E["annotations_to_instances()"]
        E --> F["Tensor Conversion"]
        F --> G["Model-Ready Dict"]
    end
    
    subgraph "Augmentation Chain"
        H["ResizeShortestEdge"] --> I["RandomFlip"]
        I --> J["RandomCrop (optional)"]
        J --> K["Custom Augmentations"]
    end
    
    C --> H
    
    style C fill:#fff3e0
    style E fill:#e1f5fe
```

Sources: [detectron2/data/dataset_mapper.py:115-191](), [detectron2/data/detection_utils.py:273-334](), [detectron2/data/transforms/augmentation.py:80-174]()

## Training vs Inference Pipelines

### Training Pipeline

The training pipeline emphasizes data augmentation, infinite sampling, and efficient batching:

```mermaid
graph TD
    A["get_detection_dataset_dicts()"] --> B["DatasetFromList"]
    B --> C["MapDataset + DatasetMapper(is_train=True)"]
    C --> D["TrainingSampler (infinite)"]
    D --> E["AspectRatioGroupedDataset"]
    E --> F["Multi-worker DataLoader"]
    
    subgraph "Training Features"
        G["Heavy Augmentation"]
        H["Infinite Sampling"]
        I["Aspect Ratio Grouping"]
        J["Repeat Factor Sampling"]
    end
    
    C --> G
    D --> H
    E --> I
    D -.-> J
    
    style D fill:#f3e5f5
    style E fill:#e8f5e8
```

### Inference Pipeline

The inference pipeline prioritizes deterministic processing and complete dataset coverage:

```mermaid
graph TD
    A["get_detection_dataset_dicts()"] --> B["DatasetFromList"]
    B --> C["MapDataset + DatasetMapper(is_train=False)"]
    C --> D["InferenceSampler (deterministic)"]
    D --> E["Standard DataLoader"]
    
    subgraph "Inference Features"
        F["Minimal Augmentation"]
        G["Deterministic Order"]
        H["Complete Coverage"]
        I["Single Pass"]
    end
    
    C --> F
    D --> G
    D --> H
    E --> I
    
    style D fill:#e1f5fe
    style E fill:#e8f5e8
```

Sources: [detectron2/data/build.py:469-517](), [detectron2/data/build.py:586-617](), [detectron2/data/samplers/distributed_sampler.py:15-71](), [detectron2/data/samplers/distributed_sampler.py:254-287]()

## Key Data Structures

### Dataset Wrappers

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `DatasetFromList` | Wraps Python lists as PyTorch datasets | Serialization support, memory optimization |
| `MapDataset` | Applies transformation functions to datasets | Error handling, retry logic for failed transformations |
| `ToIterableDataset` | Converts map-style to iterable datasets | Worker-aware sharding, sampler integration |
| `AspectRatioGroupedDataset` | Groups images by aspect ratio for efficient batching | Reduces padding, improves GPU utilization |

### Sampling Strategies

The pipeline supports multiple sampling strategies for different training scenarios:

- `TrainingSampler`: Infinite random sampling for training
- `InferenceSampler`: Deterministic sampling ensuring complete coverage
- `RepeatFactorTrainingSampler`: Class-balanced sampling for imbalanced datasets
- `RandomSubsetTrainingSampler`: Subset sampling for data scaling experiments

Sources: [detectron2/data/common.py:84-340](), [detectron2/data/samplers/distributed_sampler.py:15-287]()

## Configuration and Integration

The data pipeline is configured through the main config system and integrates with the training framework:

```mermaid
graph LR
    subgraph "Configuration"
        A["cfg.DATASETS.TRAIN"] --> B["_train_loader_from_config()"]
        C["cfg.DATALOADER.*"] --> B
        D["cfg.INPUT.*"] --> B
    end
    
    subgraph "Integration Points"
        E["DefaultTrainer"] --> F["build_detection_train_loader()"]
        G["DatasetMapper.from_config()"] --> F
        H["build_augmentation()"] --> G
    end
    
    B --> F
    
    style B fill:#fff3e0
    style F fill:#e1f5fe
```

The pipeline supports extensive customization through:
- Custom dataset registration functions
- Pluggable augmentation strategies
- Configurable sampling strategies
- Custom dataset mappers
- Flexible batch collation

Sources: [detectron2/data/build.py:469-517](), [detectron2/data/dataset_mapper.py:85-113](), [detectron2/data/detection_utils.py:632-656]()

The data pipeline serves as the foundation for all training and inference workflows in Detectron2, providing a robust and flexible system for handling diverse computer vision datasets and requirements.

---

# Page: Dataset Catalog & Registration

# Dataset Catalog & Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [docs/conf.py](docs/conf.py)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [setup.py](setup.py)

</details>



This document explains Detectron2's dataset catalog and registration system, which provides a centralized way to register, manage, and access datasets for training and evaluation. The system consists of two main components: `DatasetCatalog` for storing dataset loading functions and `MetadataCatalog` for storing dataset metadata.

For information about data loading and preprocessing that occurs after dataset registration, see [Data Loading](#2.2) and [Data Preprocessing & Augmentation](#2.3).

## Core Concepts

The dataset catalog system is built around two primary registries that work together to provide a complete dataset management solution:

### DatasetCatalog

`DatasetCatalog` is a global registry that maps dataset names to functions that return dataset dictionaries. When you register a dataset, you associate a string identifier with a function that knows how to load and return the dataset in Detectron2's standard format.

```mermaid
graph TD
    A[User] --> B["DatasetCatalog.register()"]
    B --> C["Dataset Name String"]
    B --> D["Dataset Loading Function"]
    C --> E["Global Registry"]
    D --> E
    
    F[Training/Evaluation] --> G["DatasetCatalog.get()"]
    G --> E
    E --> H["Retrieve Function"]
    H --> I["Execute Function"]
    I --> J["List[Dict] Dataset"]
```

### MetadataCatalog

`MetadataCatalog` stores metadata about datasets such as class names, colors for visualization, evaluation settings, and other dataset-specific information that doesn't belong in individual data samples.

Sources: [detectron2/data/datasets/coco.py:18](), [docs/tutorials/datasets.md:172-183]()

## Dataset Registration Process

The registration process follows a standard pattern where users provide a dataset name and a function that returns the dataset in the expected format:

```mermaid
graph LR
    A["my_dataset_function()"] --> B["Returns List[Dict]"]
    C["DatasetCatalog.register()"] --> D["name: 'my_dataset'"]
    C --> E["function: my_dataset_function"]
    
    F["MetadataCatalog.get()"] --> G["name: 'my_dataset'"]
    G --> H["Set metadata attributes"]
    
    I["Later access"] --> J["DatasetCatalog.get('my_dataset')"]
    J --> K["Calls registered function"]
    K --> L["Returns dataset dicts"]
```

The basic registration pattern looks like this:

1. Implement a function that returns dataset dictionaries
2. Register the function with `DatasetCatalog.register(name, function)`
3. Optionally set metadata with `MetadataCatalog.get(name).attribute = value`
4. Access the dataset later with `DatasetCatalog.get(name)`

Sources: [docs/tutorials/datasets.md:19-37]()

## Standard Dataset Dictionary Format

Detectron2 defines a standard format for dataset dictionaries that enables compatibility across different tasks and models. Each dictionary represents one image and its associated annotations.

| Task | Required Fields |
|------|----------------|
| Common | `file_name`, `height`, `width`, `image_id` |
| Instance Detection/Segmentation | `annotations` |
| Semantic Segmentation | `sem_seg_file_name` |
| Panoptic Segmentation | `pan_seg_file_name`, `segments_info` |

### Annotation Structure

For instance-level tasks, the `annotations` field contains a list of dictionaries, each representing one object instance:

| Field | Type | Description |
|-------|------|-------------|
| `bbox` | `list[float]` | Bounding box coordinates |
| `bbox_mode` | `int` | Format specified by `BoxMode` enum |
| `category_id` | `int` | Class label in range [0, num_categories-1] |
| `segmentation` | `list[list[float]]` or `dict` | Polygon or RLE mask |
| `keypoints` | `list[float]` | Keypoint coordinates and visibility |
| `iscrowd` | `int` | COCO crowd region flag (0 or 1) |

Sources: [docs/tutorials/datasets.md:48-153]()

## COCO Dataset Registration

For datasets in COCO format, Detectron2 provides convenient registration functions that handle the standard COCO annotation structure:

```mermaid
graph TD
    A["COCO JSON File"] --> B["register_coco_instances()"]
    C["Image Directory"] --> B
    D["Dataset Name"] --> B
    E["Metadata Dict"] --> B
    
    B --> F["DatasetCatalog.register()"]
    B --> G["MetadataCatalog.get().set()"]
    
    F --> H["Registers load_coco_json function"]
    G --> I["Sets thing_classes, evaluator_type, etc."]
    
    J["Training Pipeline"] --> K["DatasetCatalog.get()"]
    K --> L["load_coco_json()"]
    L --> M["Parse COCO annotations"]
    M --> N["Standard dataset dicts"]
```

The `register_coco_instances` function automatically:
- Registers a dataset loading function that calls `load_coco_json`
- Sets appropriate metadata including class names and evaluation type
- Handles category ID mapping for COCO's non-contiguous class IDs

Sources: [detectron2/data/datasets/coco.py:489-518](), [docs/tutorials/datasets.md:248-260]()

## Metadata Management

`MetadataCatalog` stores dataset-wide information that's used by various components throughout Detectron2:

### Common Metadata Fields

| Field | Usage |
|-------|-------|
| `thing_classes` | Instance class names for detection/segmentation |
| `thing_colors` | Visualization colors for instance classes |
| `stuff_classes` | Semantic segmentation class names |
| `keypoint_names` | Keypoint detection joint names |
| `keypoint_flip_map` | Horizontal flip mappings for augmentation |
| `evaluator_type` | Specifies which evaluator to use |
| `json_file` | Path to COCO annotation file for evaluation |

### COCO-Specific Metadata

For COCO format datasets, additional metadata enables proper evaluation:
- `thing_dataset_id_to_contiguous_id`: Maps original COCO class IDs to contiguous range [0, N)
- `panoptic_root`, `panoptic_json`: Paths for panoptic evaluation

Sources: [docs/tutorials/datasets.md:190-236]()

## System Architecture

The dataset catalog system integrates with the broader data pipeline to provide seamless dataset access:

```mermaid
graph TB
    subgraph "Registration Phase"
        A["Dataset Files"] --> B["register_coco_instances()"]
        A --> C["Custom registration function"]
        B --> D["DatasetCatalog"]
        B --> E["MetadataCatalog"]
        C --> D
        C --> E
    end
    
    subgraph "Training/Evaluation Phase"
        F["Config: DATASETS.TRAIN"] --> G["build_detection_train_loader()"]
        G --> H["DatasetCatalog.get()"]
        H --> D
        D --> I["Dataset Loading Function"]
        I --> J["load_coco_json() or custom loader"]
        
        K["Visualization/Evaluation"] --> L["MetadataCatalog.get()"]
        L --> E
        E --> M["Class names, colors, etc."]
        
        J --> N["Standard Dataset Dicts"]
        N --> O["DatasetMapper"]
        M --> P["Visualizer"]
    end
```

The registration system serves as the foundation that enables:
- Consistent dataset access across training and evaluation
- Metadata-driven visualization and evaluation
- Easy integration of custom datasets
- Separation of dataset definition from usage

Sources: [detectron2/data/datasets/coco.py:35-77](), [docs/tutorials/datasets.md:1-14]()

---

# Page: Data Loading and Samplers

# Data Loading and Samplers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/data/__init__.py](detectron2/data/__init__.py)
- [detectron2/data/build.py](detectron2/data/build.py)
- [detectron2/data/common.py](detectron2/data/common.py)
- [detectron2/data/samplers/__init__.py](detectron2/data/samplers/__init__.py)
- [detectron2/data/samplers/distributed_sampler.py](detectron2/data/samplers/distributed_sampler.py)
- [detectron2/utils/env.py](detectron2/utils/env.py)
- [detectron2/utils/serialize.py](detectron2/utils/serialize.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/test_sampler.py](tests/data/test_sampler.py)
- [tools/benchmark.py](tools/benchmark.py)

</details>



This document covers Detectron2's data loading infrastructure, including the builder functions that construct PyTorch `DataLoader` instances, the various sampler implementations for training and inference, and the dataset wrapper utilities that bridge registered datasets to the data loading pipeline.

For information about dataset registration and the standard dictionary format, see [Dataset Catalog & Registration](#2.1). For data preprocessing and augmentation after loading, see [Data Preprocessing & Augmentation](#2.3).

## Purpose and Scope

The data loading system is responsible for:
- Converting registered datasets into PyTorch `DataLoader` instances
- Implementing samplers that control the order and frequency of data access
- Managing distributed training data sharding across workers
- Enabling efficient batching strategies like aspect ratio grouping
- Supporting both map-style and iterable-style datasets

## Architecture Overview

The data loading pipeline connects dataset dictionaries from the catalog to batched tensors consumed by models:

```mermaid
graph TB
    subgraph "Dataset Registration (See 2.1)"
        DatasetCatalog["DatasetCatalog"]
        DatasetDicts["Dataset Dicts<br/>(list of dict)"]
    end
    
    subgraph "Data Loading System"
        GetDicts["get_detection_dataset_dicts()"]
        DatasetFromList["DatasetFromList"]
        MapDataset["MapDataset<br/>(applies DatasetMapper)"]
        Sampler["Sampler<br/>(TrainingSampler,<br/>InferenceSampler, etc.)"]
        ToIterable["ToIterableDataset"]
        BatchLoader["build_batch_data_loader()"]
        DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph "Output"
        Batches["Batched Data<br/>(list of dicts)"]
    end
    
    DatasetCatalog --> DatasetDicts
    DatasetDicts --> GetDicts
    GetDicts --> DatasetFromList
    DatasetFromList --> MapDataset
    MapDataset --> ToIterable
    Sampler --> ToIterable
    ToIterable --> BatchLoader
    BatchLoader --> DataLoader
    DataLoader --> Batches
```

**Sources:** [detectron2/data/build.py:1-695]()

## Data Loader Builder Functions

### build_detection_train_loader

The primary function for creating training data loaders. It provides default configurations suitable for object detection training.

```mermaid
graph LR
    Config["cfg or kwargs"] --> BuildTrain["build_detection_train_loader()"]
    
    BuildTrain --> GetDataset["Get dataset dicts<br/>get_detection_dataset_dicts()"]
    BuildTrain --> CreateMapper["Create mapper<br/>DatasetMapper(cfg, is_train=True)"]
    BuildTrain --> CreateSampler["Create sampler<br/>(TrainingSampler, etc.)"]
    
    GetDataset --> Wrap["Wrap in DatasetFromList"]
    CreateMapper --> Apply["Apply via MapDataset"]
    Wrap --> Apply
    CreateSampler --> Batch["build_batch_data_loader()"]
    Apply --> Batch
    
    Batch --> Loader["torch.utils.data.DataLoader"]
```

**Key parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset` | list or Dataset | Required | Dataset dicts or PyTorch dataset |
| `mapper` | callable | `DatasetMapper(cfg, True)` | Function to transform dataset dicts |
| `sampler` | Sampler | `TrainingSampler` | Controls data sampling order |
| `total_batch_size` | int | Required | Total batch size across all GPUs |
| `aspect_ratio_grouping` | bool | True | Group images by aspect ratio |
| `num_workers` | int | 0 | Number of data loading workers |

**Function signature:**
```python
@configurable(from_config=_train_loader_from_config)
def build_detection_train_loader(
    dataset,
    *,
    mapper,
    sampler=None,
    total_batch_size,
    aspect_ratio_grouping=True,
    num_workers=0,
    collate_fn=None,
    **kwargs,
)
```

**Sources:** [detectron2/data/build.py:520-583]()

### build_detection_test_loader

Creates data loaders for inference/evaluation. Uses `InferenceSampler` by default to ensure exact coverage of all test samples across workers.

```mermaid
graph LR
    Config["cfg + dataset_name"] --> BuildTest["build_detection_test_loader()"]
    
    BuildTest --> GetDataset["Get dataset dicts<br/>(filter_empty=False)"]
    BuildTest --> CreateMapper["Create mapper<br/>DatasetMapper(cfg, is_train=False)"]
    BuildTest --> CreateSampler["Create sampler<br/>InferenceSampler"]
    
    GetDataset --> Batch["torch.utils.data.DataLoader"]
    CreateMapper --> Batch
    CreateSampler --> Batch
    
    Batch --> Loader["DataLoader<br/>(batch_size=1, drop_last=False)"]
```

**Key differences from training loader:**
- Default `batch_size=1` (configurable)
- `drop_last=False` to include all samples
- Uses `InferenceSampler` for deterministic, complete iteration
- `filter_empty=False` to evaluate on all images

**Sources:** [detectron2/data/build.py:586-682]()

### build_batch_data_loader

Low-level function that wraps a dataset and sampler into a PyTorch `DataLoader`. Both train and test loaders use this internally.

**Key features:**
- Converts map-style datasets to iterable using `ToIterableDataset`
- Supports aspect ratio grouping via `AspectRatioGroupedDataset`
- Handles distributed training batch size calculation
- Uses `trivial_batch_collator` by default (no collation)

**Sources:** [detectron2/data/build.py:294-389]()

## Samplers

Samplers control the order in which dataset indices are accessed. Detectron2 provides several sampler implementations optimized for different use cases.

### TrainingSampler

An infinite sampler that produces shuffled indices for distributed training.

```mermaid
graph TD
    Init["TrainingSampler(size, shuffle=True, seed)"]
    
    Init --> SharedSeed["Synchronize seed<br/>across workers"]
    SharedSeed --> InfiniteLoop["Infinite loop"]
    
    InfiniteLoop --> Shuffle{"shuffle?"}
    Shuffle -->|Yes| RandPerm["torch.randperm(size)"]
    Shuffle -->|No| Range["torch.arange(size)"]
    
    RandPerm --> Shard["Yield indices[rank::world_size]"]
    Range --> Shard
    
    Shard --> InfiniteLoop
```

**Properties:**
- Produces infinite stream of indices
- Automatically shards across distributed workers
- Each worker gets indices `[rank::world_size]`
- Repeats dataset indefinitely: `shuffle(range(size)) + shuffle(range(size)) + ...`

**Example usage:**
```python
sampler = TrainingSampler(len(dataset), seed=cfg.SEED)
# Produces: [3, 7, 1, 5, ...] for worker 0
#           [2, 9, 4, 8, ...] for worker 1
```

**Sources:** [detectron2/data/samplers/distributed_sampler.py:15-71]()

### InferenceSampler

A finite sampler that ensures each sample is processed exactly once across all workers, even when the dataset size is not divisible by the number of workers.

```mermaid
graph TD
    Init["InferenceSampler(size)"]
    
    Init --> CalcShard["Calculate shard size per worker"]
    CalcShard --> Distribute["Distribute remainder<br/>to first workers"]
    
    Distribute --> W0["Worker 0: range(begin0, end0)"]
    Distribute --> W1["Worker 1: range(begin1, end1)"]
    Distribute --> Wn["Worker n: range(beginn, endn)"]
    
    W0 --> Cover["Complete coverage,<br/>no duplicates"]
    W1 --> Cover
    Wn --> Cover
```

**Distribution strategy:**
For dataset size 42 with 4 workers:
- Worker 0: indices 0-10 (11 samples)
- Worker 1: indices 11-21 (11 samples)
- Worker 2: indices 22-31 (10 samples)
- Worker 3: indices 32-41 (10 samples)

**Sources:** [detectron2/data/samplers/distributed_sampler.py:254-288]()

### RepeatFactorTrainingSampler

Samples images with different frequencies based on category distribution, useful for handling class imbalance (e.g., LVIS dataset).

**Algorithm:**

1. **Calculate category frequency:** For each category `c`, compute `f(c) = images_containing_c / total_images`

2. **Calculate category repeat factor:** `r(c) = max(1.0, sqrt(threshold / f(c)))`

3. **Calculate image repeat factor:** For each image `I`, `r(I) = max(r(c) for c in I)`

4. **Stochastic rounding:** Since repeat factors are fractional, use probabilistic rounding each epoch

```mermaid
graph TD
    Dataset["Dataset with annotations"] --> CalcFreq["Calculate category<br/>frequencies f(c)"]
    
    CalcFreq --> CalcRep["Calculate category<br/>repeat factors r(c)"]
    
    CalcRep --> ImageRep["For each image:<br/>r(I) = max r(c) over categories in I"]
    
    ImageRep --> Split["Split into integer<br/>and fractional parts"]
    
    Split --> Stochastic["Stochastic rounding:<br/>int_part + (rand < frac_part)"]
    
    Stochastic --> Repeat["Repeat each image<br/>according to rounded factor"]
    
    Repeat --> Shuffle["Shuffle indices"]
    
    Shuffle --> Yield["Yield to workers"]
```

**Configuration:**

| Parameter | Config Key | Description |
|-----------|------------|-------------|
| `repeat_thresh` | `DATALOADER.REPEAT_THRESHOLD` | Frequency threshold (e.g., 0.001) |
| `sqrt` | `DATALOADER.REPEAT_SQRT` | Apply square root to repeat factors |

**Sources:** [detectron2/data/samplers/distributed_sampler.py:130-252](), [detectron2/data/build.py:494-498]()

### RandomSubsetTrainingSampler

Similar to `TrainingSampler` but only samples a random subset of the full dataset, useful for data efficiency experiments.

**Sources:** [detectron2/data/samplers/distributed_sampler.py:73-128]()

## Dataset Wrappers

### DatasetFromList

Wraps a Python list into a PyTorch map-style dataset with efficient serialization for multi-process data loading.

**Key features:**
- Serializes list elements to avoid copy-on-write in forked processes
- Uses `_TorchSerializedList` by default for memory efficiency
- Stores concatenated pickle-serialized bytes in a single tensor

```mermaid
graph LR
    List["Python list<br/>[dict, dict, ...]"] --> Serialize["Serialize each element<br/>pickle.dumps()"]
    
    Serialize --> Concat["Concatenate to<br/>single byte tensor"]
    
    Concat --> Store["_TorchSerializedList"]
    
    Store --> GetItem["__getitem__(idx):<br/>Deserialize slice"]
```

**Memory benefit:** Parent and child processes share the underlying tensor memory, avoiding duplication.

**Sources:** [detectron2/data/common.py:205-249]()

### MapDataset

Applies a callable (typically `DatasetMapper`) to transform each dataset element.

**Behavior:**
- For map-style datasets: Retries with random fallback on `None` return
- For iterable datasets: Skips `None` returns and continues

```python
# Wraps dataset with transformation
dataset = DatasetFromList(dataset_dicts)
dataset = MapDataset(dataset, mapper)  # mapper is DatasetMapper

# __getitem__ applies mapper
transformed = dataset[idx]  # returns mapper(dataset_dicts[idx])
```

**Sources:** [detectron2/data/common.py:84-142]()

### ToIterableDataset

Converts a map-style dataset with a sampler into an iterable dataset, enabling use with PyTorch's `IterableDataset` interface.

**Sharding behavior:**
- Shards sampler outputs across DataLoader workers
- Worker `i` gets indices `[i*chunk_size::num_workers*chunk_size]`
- Ensures workers don't produce duplicate data

```mermaid
graph TD
    MapStyle["Map-style Dataset"] --> Combine["Combine with Sampler"]
    Sampler["Sampler"] --> Combine
    
    Combine --> ToIter["ToIterableDataset"]
    
    ToIter --> Shard["Shard across<br/>DataLoader workers"]
    
    Shard --> W0["Worker 0:<br/>yields dataset[sampler[0::workers]]"]
    Shard --> W1["Worker 1:<br/>yields dataset[sampler[1::workers]]"]
```

**Sources:** [detectron2/data/common.py:251-300]()

## Aspect Ratio Grouping

`AspectRatioGroupedDataset` batches images with similar aspect ratios to minimize padding waste.

**Algorithm:**
1. Maintain two buckets: wide images (w > h) and tall images (w < h)
2. Each bucket accumulates until reaching `batch_size`
3. Yield complete batches from whichever bucket fills first

```mermaid
graph TD
    Input["Images from DataLoader"] --> CheckAR{"width > height?"}
    
    CheckAR -->|Yes| Bucket0["Bucket 0 (wide)<br/>append image"]
    CheckAR -->|No| Bucket1["Bucket 1 (tall)<br/>append image"]
    
    Bucket0 --> Full0{"len == batch_size?"}
    Bucket1 --> Full1{"len == batch_size?"}
    
    Full0 -->|Yes| Yield0["Yield batch<br/>Clear bucket 0"]
    Full1 -->|Yes| Yield1["Yield batch<br/>Clear bucket 1"]
    
    Full0 -->|No| Input
    Full1 -->|No| Input
```

**Benefits:**
- Reduces padding required in batches
- Improves GPU memory efficiency
- Speeds up training (less wasted computation)

**Requirements:**
- Each dataset element must have `"width"` and `"height"` keys
- Only enabled when `aspect_ratio_grouping=True` in builder

**Sources:** [detectron2/data/common.py:302-340]()

## Helper Functions

### get_detection_dataset_dicts

Loads dataset dictionaries from the catalog and applies preprocessing:

```mermaid
graph TD
    Names["Dataset names"] --> Load["Load from DatasetCatalog"]
    
    Load --> Concat["Concatenate multiple datasets"]
    
    Concat --> FilterEmpty{"filter_empty?"}
    FilterEmpty -->|Yes| RemoveCrowd["Remove crowd-only<br/>and empty images"]
    FilterEmpty -->|No| FilterKP
    
    RemoveCrowd --> FilterKP{"min_keypoints > 0?"}
    FilterKP -->|Yes| RemoveKP["Remove images with<br/>few keypoints"]
    FilterKP -->|No| Proposals
    
    RemoveKP --> Proposals{"proposal_files?"}
    Proposals -->|Yes| LoadProp["Load precomputed proposals"]
    Proposals -->|No| Check
    
    LoadProp --> Check["Check metadata consistency"]
    
    Check --> Histogram["Print class histogram"]
    
    Histogram --> Return["Return filtered dicts"]
```

**Sources:** [detectron2/data/build.py:217-291]()

### load_proposals_into_dataset

Loads precomputed object proposals from pickle files and adds them to dataset dictionaries.

**Proposal file format:**
```python
{
    "ids": [image_id1, image_id2, ...],
    "boxes": [np.ndarray, ...],  # Nx4 boxes per image
    "objectness_logits": [np.ndarray, ...],  # N scores per image
    "bbox_mode": BoxMode.XYXY_ABS  # optional
}
```

**Sources:** [detectron2/data/build.py:111-162]()

## Configuration Integration

The data loading system integrates with Detectron2's configuration system through the `@configurable` decorator:

**Training loader from config:**
```python
# Automatic from CfgNode
data_loader = build_detection_train_loader(cfg)

# Equivalent manual construction
data_loader = build_detection_train_loader(
    dataset=get_detection_dataset_dicts(
        cfg.DATASETS.TRAIN,
        filter_empty=cfg.DATALOADER.FILTER_EMPTY_ANNOTATIONS,
        min_keypoints=cfg.MODEL.ROI_KEYPOINT_HEAD.MIN_KEYPOINTS_PER_IMAGE,
    ),
    mapper=DatasetMapper(cfg, is_train=True),
    sampler=TrainingSampler(len(dataset)),
    total_batch_size=cfg.SOLVER.IMS_PER_BATCH,
    aspect_ratio_grouping=cfg.DATALOADER.ASPECT_RATIO_GROUPING,
    num_workers=cfg.DATALOADER.NUM_WORKERS,
)
```

**Relevant config keys:**

| Config Key | Description |
|------------|-------------|
| `DATASETS.TRAIN` | Training dataset names |
| `DATASETS.TEST` | Test dataset names |
| `DATALOADER.SAMPLER_TRAIN` | Sampler type: `"TrainingSampler"`, `"RepeatFactorTrainingSampler"`, etc. |
| `DATALOADER.NUM_WORKERS` | Number of data loading workers |
| `DATALOADER.ASPECT_RATIO_GROUPING` | Enable aspect ratio grouping |
| `DATALOADER.FILTER_EMPTY_ANNOTATIONS` | Filter images without annotations |
| `DATALOADER.REPEAT_THRESHOLD` | Threshold for `RepeatFactorTrainingSampler` |
| `SOLVER.IMS_PER_BATCH` | Total batch size across all GPUs |
| `SEED` | Random seed for samplers |

**Sources:** [detectron2/data/build.py:469-517](), [detectron2/data/build.py:586-617]()

## Worker Initialization

The `worker_init_reset_seed` function ensures each DataLoader worker has a different random seed:

```python
def worker_init_reset_seed(worker_id):
    initial_seed = torch.initial_seed() % 2**31
    seed_all_rng(initial_seed + worker_id)
```

This is critical for:
- Ensuring different augmentation randomness per worker
- Preventing identical data transformations across workers
- Maintaining reproducibility when using `cfg.SEED`

**Sources:** [detectron2/data/build.py:692-694]()

## Summary

The data loading system provides a flexible, efficient pipeline for feeding data to models:

1. **Dataset dicts** are loaded from `DatasetCatalog` via `get_detection_dataset_dicts`
2. **Wrapped** in `DatasetFromList` for efficient serialization
3. **Transformed** via `MapDataset` applying `DatasetMapper`
4. **Sampled** using `TrainingSampler` (training) or `InferenceSampler` (testing)
5. **Converted** to iterable format via `ToIterableDataset`
6. **Batched** by `build_batch_data_loader` with optional aspect ratio grouping
7. **Loaded** through PyTorch `DataLoader` with multiple workers

This architecture supports distributed training, efficient memory usage, and various sampling strategies for different training scenarios.

---

# Page: Data Preprocessing & Augmentation

# Data Preprocessing & Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/data/dataset_mapper.py](detectron2/data/dataset_mapper.py)
- [detectron2/data/detection_utils.py](detectron2/data/detection_utils.py)
- [detectron2/data/transforms/augmentation.py](detectron2/data/transforms/augmentation.py)
- [detectron2/data/transforms/augmentation_impl.py](detectron2/data/transforms/augmentation_impl.py)
- [tests/data/test_detection_utils.py](tests/data/test_detection_utils.py)
- [tests/data/test_transforms.py](tests/data/test_transforms.py)

</details>



This document covers the data preprocessing and augmentation pipeline in Detectron2, which transforms raw dataset dictionaries into model-ready inputs. This includes image loading, augmentation application, and annotation transformation. For information about dataset registration and metadata management, see [Dataset Catalog & Registration](#2.1). For details about data loaders and sampling strategies, see [Data Loading](#2.2).

## Overview

The data preprocessing pipeline transforms dataset dictionaries (containing file paths and annotations) into tensors suitable for model training and inference. The core components are `DatasetMapper` which orchestrates the process, the augmentation framework for applying transforms, and utilities for handling images and annotations.

```mermaid
graph TD
    A["Dataset Dict"] --> B["DatasetMapper.__call__"]
    B --> C["read_image()"]
    B --> D["AugmentationList"]
    C --> E["AugInput"]
    D --> E
    E --> F["Transform Application"]
    F --> G["transform_instance_annotations()"]
    F --> H["annotations_to_instances()"]
    G --> H
    H --> I["Model Input Dict"]
    
    J["Config (cfg)"] --> K["build_augmentation()"]
    K --> D
    
    L["Image File"] --> C
    M["Annotations"] --> G
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [detectron2/data/dataset_mapper.py:144-191](), [detectron2/data/detection_utils.py:632-659]()

## DatasetMapper

`DatasetMapper` is the main callable that transforms dataset dictionaries into model inputs. It coordinates image loading, augmentation application, and annotation processing.

### Core Workflow

```mermaid
graph TD
    A["dataset_dict"] --> B["DatasetMapper.__call__"]
    B --> C["utils.read_image()"]
    B --> D["T.AugInput creation"]
    C --> D
    D --> E["self.augmentations(aug_input)"]
    E --> F["Image & annotations transformed"]
    F --> G["torch.as_tensor conversion"]
    F --> H["_transform_annotations()"]
    H --> I["utils.annotations_to_instances()"]
    I --> J["utils.filter_empty_instances()"]
    G --> K["Final dataset_dict"]
    J --> K
    
    L["sem_seg_file_name"] --> M["Semantic segmentation loading"]
    M --> D
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

### Key Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__` | Configure mapper | Set augmentations, image format, mask/keypoint flags |
| `from_config` | Create from config | Build augmentations via `utils.build_augmentation()` |
| `__call__` | Transform dataset dict | Load image, apply augmentations, process annotations |
| `_transform_annotations` | Process annotations | Transform boxes/masks/keypoints, create `Instances` |

Sources: [detectron2/data/dataset_mapper.py:20-192]()

## Augmentation Framework

The augmentation system is built on three core abstractions: `Augmentation`, `AugInput`, and `Transform`.

### Core Classes

```mermaid
graph TD
    A["Augmentation"] --> B["get_transform()"]
    B --> C["Transform"]
    
    D["AugInput"] --> E["image, boxes, sem_seg"]
    E --> F["transform()"]
    
    G["AugmentationList"] --> H["Sequential application"]
    H --> I["TransformList"]
    
    A --> J["RandomFlip"]
    A --> K["ResizeShortestEdge"] 
    A --> L["RandomCrop"]
    
    C --> M["HFlipTransform"]
    C --> N["ResizeTransform"]
    C --> O["CropTransform"]
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style C fill:#f9f9f9
```

### Augmentation Execution Flow

The augmentation process follows this pattern:

1. **Policy Definition**: `Augmentation` defines what transform to apply
2. **Transform Generation**: `get_transform()` creates deterministic `Transform`
3. **Data Application**: `Transform` modifies image, boxes, masks, etc.
4. **Coordinate Consistency**: All annotations transform consistently with image

Sources: [detectron2/data/transforms/augmentation.py:80-175](), [detectron2/data/transforms/augmentation_impl.py:28-45]()

## Image Processing

### Image Loading

The `read_image()` function handles image loading with format conversion and EXIF orientation correction:

```mermaid
graph TD
    A["file_name"] --> B["PathManager.open()"]
    B --> C["PIL.Image.open()"]
    C --> D["_apply_exif_orientation()"]
    D --> E["convert_PIL_to_numpy()"]
    E --> F["Format conversion"]
    F --> G["HWC numpy array"]
    
    H["format parameter"] --> I["RGB/BGR/YUV-BT.601/L"]
    I --> F
    
    J["EXIF orientation"] --> K["Image.transpose()"]
    K --> D
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
```

### Supported Formats

| Format | Description | Output Range |
|--------|-------------|--------------|
| `RGB` | Standard RGB | 0-255 uint8 |
| `BGR` | Blue-Green-Red | 0-255 uint8 |
| `L` | Grayscale | 0-255 uint8 |
| `YUV-BT.601` | YUV color space | 0-1 float |

Sources: [detectron2/data/detection_utils.py:166-186](), [detectron2/data/detection_utils.py:60-91]()

## Annotation Transformation

Annotations (bounding boxes, segmentation masks, keypoints) must be transformed consistently with their corresponding images.

### Transform Instance Annotations

```mermaid
graph TD
    A["annotation dict"] --> B["transform_instance_annotations()"]
    B --> C["BoxMode.convert to XYXY_ABS"]
    C --> D["transforms.apply_box()"]
    D --> E["Clip to image bounds"]
    
    B --> F["Segmentation handling"]
    F --> G["Polygon coordinates"]
    F --> H["RLE masks"]
    G --> I["transforms.apply_polygons()"]
    H --> J["transforms.apply_segmentation()"]
    
    B --> K["Keypoint handling"]
    K --> L["transforms.apply_coords()"]
    L --> M["Out-of-bounds marking"]
    M --> N["Horizontal flip mapping"]
    
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
    style L fill:#f9f9f9
```

### Annotations to Instances

The `annotations_to_instances()` function converts annotation dictionaries into `Instances` objects:

| Annotation Field | Instances Field | Data Structure |
|------------------|-----------------|----------------|
| `bbox` | `gt_boxes` | `Boxes` |
| `category_id` | `gt_classes` | `torch.Tensor` |
| `segmentation` | `gt_masks` | `PolygonMasks` or `BitMasks` |
| `keypoints` | `gt_keypoints` | `Keypoints` |

Sources: [detectron2/data/detection_utils.py:273-334](), [detectron2/data/detection_utils.py:385-457]()

## Common Augmentations

### Resize Augmentations

```mermaid
graph TD
    A["ResizeShortestEdge"] --> B["Aspect ratio preserving"]
    B --> C["Scale shorter edge to target"]
    C --> D["Respect max_size constraint"]
    
    E["Resize"] --> F["Fixed target size"]
    F --> G["May change aspect ratio"]
    
    H["ResizeScale"] --> I["Random scale factor"]
    I --> J["Scale within min/max range"]
    
    K["Input: (h, w)"] --> L["get_output_shape()"]
    L --> M["Output: (new_h, new_w)"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

### Geometric Augmentations

| Augmentation | Purpose | Key Parameters |
|--------------|---------|----------------|
| `RandomFlip` | Horizontal/vertical flipping | `prob`, `horizontal`, `vertical` |
| `RandomCrop` | Random region extraction | `crop_type`, `crop_size` |
| `RandomRotation` | Image rotation | `angle`, `expand`, `center` |
| `FixedSizeCrop` | Crop to fixed size with padding | `crop_size`, `pad`, `pad_value` |

### Photometric Augmentations

| Augmentation | Effect | Parameters |
|--------------|--------|------------|
| `RandomBrightness` | Brightness adjustment | `intensity_min`, `intensity_max` |
| `RandomContrast` | Contrast adjustment | `intensity_min`, `intensity_max` |
| `RandomSaturation` | Saturation adjustment | `intensity_min`, `intensity_max` |
| `RandomLighting` | PCA-based color jittering | `scale` |

Sources: [detectron2/data/transforms/augmentation_impl.py:114-651]()

## Default Augmentation Pipeline

The `build_augmentation()` function creates the standard augmentation pipeline:

```mermaid
graph TD
    A["build_augmentation(cfg, is_train)"] --> B["Training mode check"]
    B --> C["ResizeShortestEdge"]
    C --> D["cfg.INPUT.MIN_SIZE_TRAIN/TEST"]
    D --> E["cfg.INPUT.MAX_SIZE_TRAIN/TEST"]
    
    B --> F["Random flip (training only)"]
    F --> G["cfg.INPUT.RANDOM_FLIP"]
    G --> H["horizontal/vertical/none"]
    
    I["Additional crops (optional)"] --> J["RandomCrop"]
    J --> K["cfg.INPUT.CROP.TYPE/SIZE"]
    
    C --> L["AugmentationList"]
    F --> L
    J --> L
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style F fill:#f9f9f9
```

### Training vs Inference

| Mode | Augmentations | Purpose |
|------|---------------|---------|
| Training | Resize + RandomFlip + optional crops | Data augmentation for robustness |
| Inference | Resize only | Consistent preprocessing without randomness |

Sources: [detectron2/data/detection_utils.py:632-659]()

## Custom Augmentations

### Creating Custom Augmentations

To implement custom augmentations, extend the `Augmentation` base class:

```python
class CustomAugmentation(Augmentation):
    def __init__(self, param1, param2):
        super().__init__()
        self._init(locals())
    
    def get_transform(self, image):
        # Generate transform based on image properties
        return CustomTransform(...)
```

### Integration with DatasetMapper

Custom augmentations can be integrated by:

1. **Config-based**: Modify `build_augmentation()` function
2. **Custom Mapper**: Extend `DatasetMapper` with custom augmentation logic  
3. **AugmentationList**: Compose with existing augmentations

Sources: [detectron2/data/transforms/augmentation.py:80-149](), [detectron2/data/dataset_mapper.py:85-113]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/layers/__init__.py](detectron2/layers/__init__.py)
- [detectron2/layers/wrappers.py](detectron2/layers/wrappers.py)
- [detectron2/modeling/backbone/backbone.py](detectron2/modeling/backbone/backbone.py)
- [detectron2/modeling/backbone/fpn.py](detectron2/modeling/backbone/fpn.py)
- [detectron2/modeling/meta_arch/panoptic_fpn.py](detectron2/modeling/meta_arch/panoptic_fpn.py)
- [detectron2/modeling/meta_arch/rcnn.py](detectron2/modeling/meta_arch/rcnn.py)
- [detectron2/modeling/meta_arch/retinanet.py](detectron2/modeling/meta_arch/retinanet.py)
- [detectron2/modeling/meta_arch/semantic_seg.py](detectron2/modeling/meta_arch/semantic_seg.py)
- [detectron2/modeling/roi_heads/cascade_rcnn.py](detectron2/modeling/roi_heads/cascade_rcnn.py)
- [detectron2/modeling/roi_heads/fast_rcnn.py](detectron2/modeling/roi_heads/fast_rcnn.py)
- [detectron2/modeling/roi_heads/roi_heads.py](detectron2/modeling/roi_heads/roi_heads.py)
- [detectron2/modeling/roi_heads/rotated_fast_rcnn.py](detectron2/modeling/roi_heads/rotated_fast_rcnn.py)
- [projects/TensorMask/tensormask/arch.py](projects/TensorMask/tensormask/arch.py)

</details>



This document covers the high-level model architectures and core components that compose detection models in Detectron2. It focuses on the meta-architectures, their component hierarchies, and the registry system that enables modular model construction.

For information about specific ROI head implementations and their internal workings, see [ROI Heads](#3.2). For details about backbone networks and feature extraction, see the backbone documentation. For training infrastructure and model building, see [Training System](#4).

## Overview

Detectron2's model architecture is built around a modular design where different components can be combined to create various detection models. The architecture follows a hierarchical structure with meta-architectures at the top level that orchestrate lower-level components like backbones, heads, and prediction layers.

## Meta-Architectures

Meta-architectures are the top-level model classes registered in `META_ARCH_REGISTRY` that define complete detection models. Each meta-architecture combines different components to implement specific detection paradigms.

```mermaid
graph TD
    subgraph "META_ARCH_REGISTRY"
        A["GeneralizedRCNN"] 
        B["RetinaNet"]
        C["SemanticSegmentor"] 
        D["PanopticFPN"]
        E["ProposalNetwork"]
    end
    
    subgraph "Core Components"
        F["Backbone"]
        G["ProposalGenerator"] 
        H["ROIHeads"]
        I["SemSegHead"]
        J["RetinaNetHead"]
    end
    
    A --> F
    A --> G  
    A --> H
    B --> F
    B --> J
    C --> F
    C --> I
    D --> F
    D --> G
    D --> H
    D --> I
    E --> F
    E --> G
```

**Meta-Architecture Registry and Components**

Sources: [detectron2/modeling/meta_arch/rcnn.py:24-25](), [detectron2/modeling/meta_arch/retinanet.py:28-29](), [detectron2/modeling/meta_arch/semantic_seg.py:33-34](), [detectron2/modeling/meta_arch/panoptic_fpn.py:20-21]()

### GeneralizedRCNN

`GeneralizedRCNN` implements the two-stage R-CNN family of detectors including Faster R-CNN, Mask R-CNN, and variants. It combines three main components:

1. **Backbone**: Feature extraction network (e.g., ResNet, FPN)
2. **ProposalGenerator**: Generates object proposals (typically RPN)  
3. **ROIHeads**: Processes proposals to make final predictions

```mermaid
graph LR
    A["Input Images"] --> B["preprocess_image()"]
    B --> C["backbone()"]
    C --> D["proposal_generator()"]
    C --> E["roi_heads()"]
    D --> E
    E --> F["_postprocess()"]
    F --> G["Final Predictions"]
    
    subgraph "GeneralizedRCNN Components"
        C
        D  
        E
    end
```

**GeneralizedRCNN Forward Flow**

The forward method handles both training and inference modes, with training requiring ground truth instances and inference supporting optional pre-computed proposals.

Sources: [detectron2/modeling/meta_arch/rcnn.py:25-83](), [detectron2/modeling/meta_arch/rcnn.py:126-176]()

### RetinaNet

`RetinaNet` implements the single-stage detector with focal loss. It extends `DenseDetector` and uses anchor-based prediction across multiple feature pyramid levels.

Key components:
- **Backbone**: Feature pyramid network
- **RetinaNetHead**: Classification and box regression heads
- **AnchorGenerator**: Generates anchors across pyramid levels
- **Focal Loss**: Addresses class imbalance in dense prediction

Sources: [detectron2/modeling/meta_arch/retinanet.py:28-149](), [detectron2/modeling/meta_arch/retinanet.py:311-439]()

### SemanticSegmentor  

`SemanticSegmentor` handles pixel-level semantic segmentation tasks. It consists of:
- **Backbone**: Feature extraction
- **SemSegHead**: Semantic segmentation prediction head (e.g., `SemSegFPNHead`)

Sources: [detectron2/modeling/meta_arch/semantic_seg.py:33-131]()

### PanopticFPN

`PanopticFPN` combines instance and semantic segmentation for panoptic segmentation. It inherits from `GeneralizedRCNN` and adds a semantic segmentation head, then combines outputs using `combine_semantic_and_instance_outputs()`.

Sources: [detectron2/modeling/meta_arch/panoptic_fpn.py:20-88](), [detectron2/modeling/meta_arch/panoptic_fpn.py:184-269]()

## Component Hierarchy

The model architecture follows a clear component hierarchy where higher-level components compose lower-level ones through well-defined interfaces.

```mermaid
graph TD
    subgraph "Meta-Architecture Level"
        A["GeneralizedRCNN<br/>RetinaNet<br/>SemanticSegmentor"]
    end
    
    subgraph "Component Level"  
        B["Backbone<br/>(ResNet, FPN)"]
        C["ProposalGenerator<br/>(RPN)"]
        D["ROIHeads<br/>(StandardROIHeads)"]
        E["AnchorGenerator"]
        F["Matcher"]
    end
    
    subgraph "Head Level"
        G["BoxHead"]
        H["MaskHead"] 
        I["KeypointHead"]
        J["FastRCNNOutputLayers"]
        K["RetinaNetHead"]
    end
    
    subgraph "Layer Level"
        L["ROIPooler"]
        M["Conv2d Layers"]
        N["Linear Layers"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> G
    D --> H
    D --> I
    D --> J
    G --> L
    J --> N
    K --> M
```

**Component Hierarchy and Dependencies**

Sources: [detectron2/modeling/meta_arch/rcnn.py:72-82](), [detectron2/modeling/roi_heads/roi_heads.py:38-43]()

## Registry System

Detectron2 uses a registry pattern to enable modular construction and easy extension of model components. Key registries include:

| Registry | Purpose | Key Components |
|----------|---------|----------------|
| `META_ARCH_REGISTRY` | Top-level model architectures | `GeneralizedRCNN`, `RetinaNet`, `SemanticSegmentor` |
| `ROI_HEADS_REGISTRY` | ROI processing components | `StandardROIHeads`, `Res5ROIHeads`, `CascadeROIHeads` |
| `BACKBONE_REGISTRY` | Feature extraction networks | `build_resnet_backbone`, `build_resnet_fpn_backbone` |
| `SEM_SEG_HEADS_REGISTRY` | Semantic segmentation heads | `SemSegFPNHead` |

```mermaid
graph LR
    A["build_model()"] --> B["META_ARCH_REGISTRY.get()"]
    B --> C["GeneralizedRCNN.from_config()"]
    C --> D["build_backbone()"]
    C --> E["build_roi_heads()"] 
    D --> F["BACKBONE_REGISTRY.get()"]
    E --> G["ROI_HEADS_REGISTRY.get()"]
    
    subgraph "Registry Resolution"
        B
        F
        G
    end
```

**Model Building Through Registries**

Sources: [detectron2/modeling/roi_heads/roi_heads.py:25-33](), [detectron2/modeling/meta_arch/semantic_seg.py:26-30]()

## ROI Heads Architecture

ROI heads process region proposals generated by the proposal generator. The base `ROIHeads` class provides common functionality for proposal matching and sampling.

```mermaid
graph TD
    A["ROIHeads (Base)"] --> B["StandardROIHeads"]
    A --> C["Res5ROIHeads"] 
    A --> D["CascadeROIHeads"]
    A --> E["RROIHeads"]
    
    subgraph "StandardROIHeads Components"
        F["box_pooler"]
        G["box_head"] 
        H["box_predictor"]
        I["mask_pooler"]
        J["mask_head"]
        K["keypoint_pooler"]
        L["keypoint_head"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    subgraph "Prediction Layers"
        M["FastRCNNOutputLayers"]
        N["MaskRCNNHead"]
        O["KeypointRCNNHead"]
    end
    
    H --> M
    J --> N
    L --> O
```

**ROI Heads Inheritance and Component Structure**

The `StandardROIHeads` represents the most common implementation where each task (box, mask, keypoint) has independent poolers and heads. `Res5ROIHeads` shares computation between box and mask heads using a ResNet block.

Sources: [detectron2/modeling/roi_heads/roi_heads.py:123-180](), [detectron2/modeling/roi_heads/roi_heads.py:530-599](), [detectron2/modeling/roi_heads/roi_heads.py:342-385]()

## Key Interfaces

### Configurable Interface

Most components implement the `@configurable` decorator pattern for initialization:

```python
@configurable
def __init__(self, *, param1, param2, ...):
    # Component initialization

@classmethod  
def from_config(cls, cfg):
    # Extract parameters from config
    return {"param1": value1, "param2": value2}
```

This pattern enables flexible configuration while maintaining type safety and clear parameter specification.

### Forward Method Contracts

Meta-architectures implement consistent forward method signatures:
- **Training mode**: Returns loss dictionary
- **Inference mode**: Returns prediction instances  
- **Input**: Batched inputs from DatasetMapper
- **Output**: Standardized format for downstream processing

Sources: [detectron2/modeling/meta_arch/rcnn.py:126-176](), [detectron2/modeling/roi_heads/roi_heads.py:304-338]()

## Shape Specifications

Components communicate shape requirements through `ShapeSpec` objects that specify channels, height, width, and stride information. This enables automatic shape compatibility checking and resolution.

```mermaid
graph LR
    A["Backbone.output_shape()"] --> B["ShapeSpec Objects"]
    B --> C["build_roi_heads()"]
    B --> D["build_proposal_generator()"]
    C --> E["ROIPooler(scales=...)"]
    D --> F["AnchorGenerator(...)"]
    
    subgraph "Shape Flow"
        B
        E
        F
    end
```

**Shape Specification Flow**

Sources: [detectron2/modeling/meta_arch/rcnn.py:72-82](), [detectron2/modeling/roi_heads/roi_heads.py:618-632]()

---

# Page: Meta Architectures

# Meta Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/modeling/backbone/backbone.py](detectron2/modeling/backbone/backbone.py)
- [detectron2/modeling/backbone/fpn.py](detectron2/modeling/backbone/fpn.py)
- [detectron2/modeling/meta_arch/panoptic_fpn.py](detectron2/modeling/meta_arch/panoptic_fpn.py)
- [detectron2/modeling/meta_arch/rcnn.py](detectron2/modeling/meta_arch/rcnn.py)
- [detectron2/modeling/meta_arch/retinanet.py](detectron2/modeling/meta_arch/retinanet.py)
- [detectron2/modeling/meta_arch/semantic_seg.py](detectron2/modeling/meta_arch/semantic_seg.py)
- [projects/TensorMask/tensormask/arch.py](projects/TensorMask/tensormask/arch.py)

</details>



This document covers the high-level model architectures in Detectron2 that coordinate backbone networks, heads, and other components to implement complete object detection and segmentation models. Meta architectures define the overall forward pass, loss computation, and inference pipeline for different detection paradigms.

For information about backbone networks (ResNet, FPN), see [Backbone Networks](#3.2). For details about ROI processing components, see [ROI Heads](#3.2). For anchor generation systems, see [Proposal Generation](#3.3).

## Overview

Meta architectures in Detectron2 are complete, end-to-end models that orchestrate multiple components to perform object detection, instance segmentation, semantic segmentation, or panoptic segmentation. Each meta architecture implements a specific detection paradigm and handles the coordination between:

- **Backbone networks** for feature extraction
- **Proposal generators** for region proposals (in two-stage detectors)
- **Detection heads** for classification and regression
- **Loss computation** during training
- **Post-processing** during inference

## Meta Architecture Registry

All meta architectures are registered in the `META_ARCH_REGISTRY` and can be instantiated through the configuration system.

```mermaid
graph TD
    subgraph "META_ARCH_REGISTRY"
        A["@META_ARCH_REGISTRY.register()"]
        B["RetinaNet"]
        C["GeneralizedRCNN"] 
        D["SemanticSegmentor"]
        E["PanopticFPN"]
        F["TensorMask"]
    end
    
    subgraph "Configuration System"
        G["cfg.MODEL.META_ARCHITECTURE"]
        H["build_model()"]
    end
    
    subgraph "Components"
        I["build_backbone()"]
        J["build_proposal_generator()"]
        K["build_roi_heads()"]
        L["build_sem_seg_head()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    G --> H
    H --> B
    H --> C
    H --> D
    H --> E
    
    B --> I
    C --> I
    C --> J
    C --> K
    D --> I
    D --> L
```

**Meta Architecture Registration and Instantiation**

Sources: [detectron2/modeling/meta_arch/build.py:19](), [detectron2/modeling/meta_arch/retinanet.py:28](), [detectron2/modeling/meta_arch/rcnn.py:24]()

## RetinaNet

`RetinaNet` implements the single-stage object detection architecture described in the RetinaNet paper. It uses Feature Pyramid Networks with anchor-based detection and focal loss for classification.

### Architecture Components

```mermaid
graph TD
    subgraph "RetinaNet Architecture"
        A["RetinaNet"]
        B["DenseDetector"]
        C["backbone: Backbone"]
        D["head: RetinaNetHead"]
        E["anchor_generator"]
        F["box2box_transform: Box2BoxTransform"]
        G["anchor_matcher: Matcher"]
    end
    
    subgraph "RetinaNetHead"
        H["cls_subnet: nn.Sequential"]
        I["bbox_subnet: nn.Sequential"] 
        J["cls_score: nn.Conv2d"]
        K["bbox_pred: nn.Conv2d"]
    end
    
    subgraph "Forward Pass"
        L["preprocess_image()"]
        M["backbone()"]
        N["head()"]
        O["anchor_generator()"]
        P["label_anchors()"]
        Q["losses()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    D --> H
    D --> I
    D --> J
    D --> K
    
    L --> M
    M --> N
    N --> O
    O --> P
    P --> Q
```

**RetinaNet Component Architecture**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `backbone` | Feature extraction (typically ResNet+FPN) | `cfg.MODEL.BACKBONE` |
| `head` | Classification and box regression | `cfg.MODEL.RETINANET.NUM_CONVS` |
| `anchor_generator` | Generate anchors at multiple scales | `cfg.MODEL.ANCHOR_GENERATOR` |
| `box2box_transform` | Convert anchor deltas to boxes | `cfg.MODEL.RETINANET.BBOX_REG_WEIGHTS` |
| `anchor_matcher` | Match anchors to ground truth | `cfg.MODEL.RETINANET.IOU_THRESHOLDS` |

### Training and Inference

The RetinaNet forward pass differs between training and inference modes:

**Training**: [detectron2/modeling/meta_arch/retinanet.py:151-158]()
- Generates anchors from feature maps
- Labels anchors using ground truth boxes
- Computes focal loss for classification and smooth L1 loss for regression

**Inference**: [detectron2/modeling/meta_arch/retinanet.py:257-273]()
- Applies sigmoid to classification scores
- Transforms anchor deltas to boxes
- Performs NMS and score thresholding

Sources: [detectron2/modeling/meta_arch/retinanet.py:29-114](), [detectron2/modeling/meta_arch/retinanet.py:311-439]()

## GeneralizedRCNN

`GeneralizedRCNN` implements the two-stage R-CNN family of detectors including Faster R-CNN, Mask R-CNN, and Cascade R-CNN. It separates region proposal generation from final detection.

### Architecture Flow

```mermaid
graph TD
    subgraph "GeneralizedRCNN Pipeline"
        A["preprocess_image()"]
        B["backbone(images.tensor)"]
        C["proposal_generator(images, features, gt_instances)"]
        D["roi_heads(images, features, proposals, gt_instances)"]
        E["_postprocess()"]
    end
    
    subgraph "Components"
        F["backbone: Backbone"]
        G["proposal_generator: nn.Module"]
        H["roi_heads: nn.Module"]
    end
    
    subgraph "Training Outputs"
        I["proposal_losses"]
        J["detector_losses"]
        K["combined_losses"]
    end
    
    subgraph "Inference Outputs"
        L["Instances"]
        M["pred_boxes"]
        N["pred_classes"]
        O["scores"]
        P["pred_masks (optional)"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> D
    D --> E
    
    F --> B
    G --> C
    H --> D
    
    C --> I
    D --> J
    I --> K
    J --> K
    
    E --> L
    L --> M
    L --> N
    L --> O
    L --> P
```

**GeneralizedRCNN Training and Inference Pipeline**

### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `forward()` | Main forward pass | Training: losses dict, Inference: list of result dicts |
| `inference()` | Inference-only forward pass | List of Instances with predictions |
| `preprocess_image()` | Normalize and batch images | ImageList |
| `_postprocess()` | Scale predictions to original image size | List of processed results |

The `GeneralizedRCNN.from_config()` method [detectron2/modeling/meta_arch/rcnn.py:72-82]() builds the complete model from configuration, instantiating the backbone, proposal generator, and ROI heads.

Sources: [detectron2/modeling/meta_arch/rcnn.py:25-251]()

## SemanticSegmentor

`SemanticSegmentor` implements dense pixel-wise semantic segmentation models. Unlike object detection models, it produces per-pixel class predictions without instance boundaries.

### Architecture

```mermaid
graph TD
    subgraph "SemanticSegmentor"
        A["SemanticSegmentor"]
        B["backbone: Backbone"]
        C["sem_seg_head: nn.Module"]
    end
    
    subgraph "SemSegFPNHead"
        D["scale_heads: List[nn.Sequential]"]
        E["predictor: Conv2d"]
        F["in_features"]
        G["common_stride"]
    end
    
    subgraph "Forward Pass"
        H["preprocess_images()"]
        I["backbone(images.tensor)"]
        J["sem_seg_head(features, targets)"]
        K["sem_seg_postprocess()"]
    end
    
    A --> B
    A --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    H --> I
    I --> J
    J --> K
```

**SemanticSegmentor Architecture**

The `SemSegFPNHead` [detectron2/modeling/meta_arch/semantic_seg.py:143-268]() processes multi-scale FPN features by:

1. **Scale Processing**: Each FPN level is processed through separate conv layers
2. **Upsampling**: Features are upsampled to a common stride 
3. **Feature Fusion**: Upsampled features are added together
4. **Prediction**: Final 1x1 conv produces per-pixel class logits

Sources: [detectron2/modeling/meta_arch/semantic_seg.py:34-131](), [detectron2/modeling/meta_arch/semantic_seg.py:143-268]()

## PanopticFPN

`PanopticFPN` extends `GeneralizedRCNN` to perform both instance segmentation and semantic segmentation, then combines the outputs to produce panoptic segmentation.

### Combined Architecture

```mermaid
graph TD
    subgraph "PanopticFPN (extends GeneralizedRCNN)"
        A["backbone: Backbone"]
        B["proposal_generator: nn.Module"]
        C["roi_heads: nn.Module"]
        D["sem_seg_head: nn.Module"]
    end
    
    subgraph "Training Forward"
        E["backbone(images.tensor)"]
        F["proposal_generator(images, features, gt_instances)"]
        G["roi_heads(images, features, proposals, gt_instances)"]
        H["sem_seg_head(features, gt_sem_seg)"]
        I["combine_losses()"]
    end
    
    subgraph "Inference Forward"
        J["instance_detection"]
        K["semantic_segmentation"]
        L["combine_semantic_and_instance_outputs()"]
        M["panoptic_segmentation"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    F --> I
    G --> I
    H --> I
    
    J --> L
    K --> L
    L --> M
```

**PanopticFPN Dual-Task Architecture**

### Panoptic Combination

The `combine_semantic_and_instance_outputs()` function [detectron2/modeling/meta_arch/panoptic_fpn.py:184-270]() merges instance and semantic predictions:

1. **Instance Priority**: High-scoring instances are placed first
2. **Overlap Resolution**: Overlapping regions are resolved by overlap threshold
3. **Stuff Filling**: Semantic predictions fill remaining background areas
4. **Area Filtering**: Small stuff regions below area threshold are removed

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `combine_overlap_thresh` | Maximum overlap before instance removal | 0.5 |
| `combine_stuff_area_thresh` | Minimum area for stuff segments | 4096 |
| `combine_instances_score_thresh` | Minimum instance confidence | 0.5 |

Sources: [detectron2/modeling/meta_arch/panoptic_fpn.py:21-181](), [detectron2/modeling/meta_arch/panoptic_fpn.py:184-270]()

## Configuration and Instantiation

Meta architectures are configured through the `MODEL.META_ARCHITECTURE` configuration key and instantiated via the `build_model()` function:

```mermaid
graph LR
    subgraph "Configuration"
        A["cfg.MODEL.META_ARCHITECTURE"]
        B["'RetinaNet'"]
        C["'GeneralizedRCNN'"]
        D["'SemanticSegmentor'"]
        E["'PanopticFPN'"]
    end
    
    subgraph "Build Process"
        F["build_model(cfg)"]
        G["META_ARCH_REGISTRY.get()"]
        H["architecture_class.from_config(cfg)"]
    end
    
    subgraph "Constructed Model"
        I["Complete Detection Model"]
        J["Training Ready"]
        K["Inference Ready"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
```

**Model Configuration and Instantiation Flow**

Each meta architecture implements a `from_config()` class method that constructs the model from configuration parameters, automatically building and connecting all required components.

Sources: [detectron2/modeling/meta_arch/build.py](), [detectron2/modeling/meta_arch/retinanet.py:115-149](), [detectron2/modeling/meta_arch/rcnn.py:71-82]()

---

# Page: Backbones

# Backbones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GETTING_STARTED.md](GETTING_STARTED.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [detectron2/data/datasets/coco.py](detectron2/data/datasets/coco.py)
- [detectron2/modeling/backbone/backbone.py](detectron2/modeling/backbone/backbone.py)
- [detectron2/modeling/backbone/fpn.py](detectron2/modeling/backbone/fpn.py)
- [detectron2/modeling/backbone/resnet.py](detectron2/modeling/backbone/resnet.py)
- [detectron2/modeling/meta_arch/panoptic_fpn.py](detectron2/modeling/meta_arch/panoptic_fpn.py)
- [detectron2/modeling/meta_arch/rcnn.py](detectron2/modeling/meta_arch/rcnn.py)
- [detectron2/modeling/meta_arch/retinanet.py](detectron2/modeling/meta_arch/retinanet.py)
- [detectron2/modeling/meta_arch/semantic_seg.py](detectron2/modeling/meta_arch/semantic_seg.py)
- [docs/conf.py](docs/conf.py)
- [docs/notes/changelog.md](docs/notes/changelog.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/datasets.md](docs/tutorials/datasets.md)
- [projects/TensorMask/tensormask/arch.py](projects/TensorMask/tensormask/arch.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the backbone architecture system in Detectron2, which provides feature extraction networks that serve as the foundation for all detection and segmentation models. Backbones are responsible for transforming input images into multi-scale feature representations that downstream task-specific heads use for predictions.

For information about how these features are used by detection heads, see [ROI Heads](#3.3) and [Proposal Generation](#3.4). For the complete model architectures that utilize backbones, see [Meta Architectures](#3.1).

## Backbone Interface

All backbone networks in Detectron2 inherit from the abstract `Backbone` base class, which defines the standard interface for feature extraction networks.

### Core Abstract Class

The `Backbone` class establishes the contract that all backbone implementations must follow:

```mermaid
classDiagram
    class Backbone {
        <<abstract>>
        +forward()* dict[str, Tensor]
        +output_shape() dict[str, ShapeSpec]
        +size_divisibility int
        +padding_constraints dict
    }
    
    class ResNet {
        +stem Module
        +stages List[Module]
        +num_classes int
        +freeze(freeze_at)
        +make_stage()$
    }
    
    class FPN {
        +bottom_up Backbone
        +lateral_convs ModuleList
        +output_convs ModuleList
        +top_block Module
    }
    
    Backbone <|-- ResNet
    Backbone <|-- FPN
    FPN *-- Backbone : wraps
```

**Sources:** [detectron2/modeling/backbone/backbone.py:11-75]()

### Key Methods and Properties

| Member | Type | Description |
|--------|------|-------------|
| `forward()` | Abstract Method | Returns dict mapping feature names (e.g., "res2", "res3") to feature tensors |
| `output_shape()` | Method | Returns dict mapping feature names to `ShapeSpec` objects describing channels and stride |
| `size_divisibility` | Property | Minimum divisibility requirement for input dimensions (0 if none) |
| `padding_constraints` | Property | Dict with optional constraints like `size_divisibility` or `square_size` |

The `forward()` method must return a dictionary where keys are feature level names and values are feature map tensors. This standardized interface allows meta-architectures to work with any backbone implementation.

**Sources:** [detectron2/modeling/backbone/backbone.py:22-74]()

## Backbone Registry and Builder Pattern

Detectron2 uses a registry pattern to enable flexible backbone construction from configuration files.

```mermaid
graph TB
    Config["cfg.MODEL.BACKBONE.NAME<br/>(e.g., 'build_resnet_fpn_backbone')"]
    Registry["BACKBONE_REGISTRY"]
    Builder["build_backbone(cfg, input_shape)"]
    
    ResNetBuilder["build_resnet_backbone()"]
    FPNBuilder["build_resnet_fpn_backbone()"]
    RetinaNetFPNBuilder["build_retinanet_resnet_fpn_backbone()"]
    
    BackboneInstance["Backbone Instance<br/>(ResNet, FPN, etc.)"]
    
    Config --> Builder
    Builder --> Registry
    Registry --> ResNetBuilder
    Registry --> FPNBuilder
    Registry --> RetinaNetFPNBuilder
    
    ResNetBuilder --> BackboneInstance
    FPNBuilder --> BackboneInstance
    RetinaNetFPNBuilder --> BackboneInstance
    
    style Registry fill:#f9f9f9
    style Builder fill:#f9f9f9
```

Backbones are registered using the `@BACKBONE_REGISTRY.register()` decorator. The `build_backbone()` function queries the registry using the configuration to instantiate the appropriate backbone.

**Sources:** [detectron2/modeling/backbone/build.py](), [detectron2/modeling/backbone/resnet.py:613-614](), [detectron2/modeling/backbone/fpn.py:224-225]()

## ResNet Backbone

ResNet is the most commonly used backbone in Detectron2, implementing the architecture from the ResNet paper with several enhancements.

### Architecture Components

```mermaid
graph LR
    Input["Input Image<br/>(3, H, W)"]
    Stem["BasicStem<br/>7x7 conv, stride=2<br/>MaxPool"]
    Res2["res2 Stage<br/>(Blocks)"]
    Res3["res3 Stage<br/>(Blocks)"]
    Res4["res4 Stage<br/>(Blocks)"]
    Res5["res5 Stage<br/>(Blocks)"]
    
    Output["Output Features<br/>{res2: Tensor,<br/>res3: Tensor,<br/>res4: Tensor,<br/>res5: Tensor}"]
    
    Input --> Stem
    Stem --> Res2
    Res2 --> Res3
    Res3 --> Res4
    Res4 --> Res5
    Res5 --> Output
    
    style Output fill:#f9f9f9
```

**Sources:** [detectron2/modeling/backbone/resnet.py:362-458]()

### Block Types

ResNet supports three types of residual blocks:

| Block Class | Use Case | Convolution Pattern |
|-------------|----------|---------------------|
| `BasicBlock` | ResNet-18, ResNet-34 | Two 3x3 convolutions |
| `BottleneckBlock` | ResNet-50, ResNet-101, ResNet-152 | 1x1 → 3x3 → 1x1 convolutions |
| `DeformBottleneckBlock` | Deformable convolution variants | 1x1 → Deformable 3x3 → 1x1 |

**Sources:** [detectron2/modeling/backbone/resnet.py:32-98](), [detectron2/modeling/backbone/resnet.py:100-211](), [detectron2/modeling/backbone/resnet.py:213-328]()

### Stage Construction

ResNet stages are constructed using the `make_stage()` static method or `make_default_stages()` for standard configurations:

```mermaid
graph TD
    MakeStage["ResNet.make_stage()"]
    Params["Parameters:<br/>- block_class (BasicBlock/BottleneckBlock)<br/>- num_blocks<br/>- in_channels, out_channels<br/>- stride_per_block<br/>- bottleneck_channels"]
    
    Blocks["List of Blocks:<br/>[Block1, Block2, ..., BlockN]"]
    
    Stage["nn.Sequential(*blocks)"]
    
    MakeStage --> Params
    Params --> Blocks
    Blocks --> Stage
    
    DefaultStages["make_default_stages(depth)"]
    DepthConfig["Depth → Block Config:<br/>18: [2,2,2,2]<br/>34: [3,4,6,3]<br/>50: [3,4,6,3]<br/>101: [3,4,23,3]<br/>152: [3,8,36,3]"]
    
    DefaultStages --> DepthConfig
    DepthConfig --> MakeStage
```

**Sources:** [detectron2/modeling/backbone/resnet.py:492-597]()

### ResNet Builder Function

The `build_resnet_backbone()` function constructs a ResNet from configuration:

**Configuration Keys:**
- `MODEL.RESNETS.DEPTH` - ResNet variant (18, 34, 50, 101, 152)
- `MODEL.RESNETS.NORM` - Normalization type (BN, SyncBN, GN, etc.)
- `MODEL.RESNETS.OUT_FEATURES` - Which stages to return (e.g., ["res2", "res3", "res4", "res5"])
- `MODEL.RESNETS.STRIDE_IN_1X1` - Whether to put stride in 1x1 or 3x3 conv
- `MODEL.RESNETS.DEFORM_ON_PER_STAGE` - Enable deformable convolutions per stage
- `MODEL.BACKBONE.FREEZE_AT` - Number of initial stages to freeze

**Sources:** [detectron2/modeling/backbone/resnet.py:614-684]()

### Feature Freezing

The `freeze()` method allows freezing early layers during fine-tuning:

```python
# freeze_at=2 freezes stem and res2 stage
backbone.freeze(freeze_at=2)
```

This is commonly used when fine-tuning on small datasets to prevent overfitting on low-level features.

**Sources:** [detectron2/modeling/backbone/resnet.py:468-490]()

## Feature Pyramid Network (FPN)

FPN wraps a bottom-up backbone (typically ResNet) to create multi-scale feature pyramids with strong semantic information at all levels.

### FPN Architecture

```mermaid
graph TB
    subgraph "Bottom-Up Pathway (ResNet)"
        Input["Input Image"]
        C2["C2 (res2)<br/>stride=4"]
        C3["C3 (res3)<br/>stride=8"]
        C4["C4 (res4)<br/>stride=16"]
        C5["C5 (res5)<br/>stride=32"]
    end
    
    subgraph "Lateral Connections"
        L2["1x1 conv"]
        L3["1x1 conv"]
        L4["1x1 conv"]
        L5["1x1 conv"]
    end
    
    subgraph "Top-Down Pathway"
        P5["P5 (3x3 conv)<br/>stride=32"]
        P4["P4 (3x3 conv)<br/>stride=16"]
        P3["P3 (3x3 conv)<br/>stride=8"]
        P2["P2 (3x3 conv)<br/>stride=4"]
    end
    
    subgraph "Top Block (Optional)"
        P6["P6<br/>stride=64"]
        P7["P7<br/>stride=128"]
    end
    
    Input --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    
    C2 --> L2
    C3 --> L3
    C4 --> L4
    C5 --> L5
    
    L5 --> P5
    P5 -.upsample + add.-> L4
    L4 --> P4
    P4 -.upsample + add.-> L3
    L3 --> P3
    P3 -.upsample + add.-> L2
    L2 --> P2
    
    P5 --> P6
    P6 --> P7
    
    Output["FPN Features:<br/>{p2, p3, p4, p5, p6, p7}"]
    P2 --> Output
    P3 --> Output
    P4 --> Output
    P5 --> Output
    P6 --> Output
    P7 --> Output
```

**Sources:** [detectron2/modeling/backbone/fpn.py:17-176]()

### FPN Components

The FPN class wraps a bottom-up backbone and adds lateral and output convolutions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `bottom_up` | Feature extraction | Typically a ResNet instance |
| `lateral_convs` | 1x1 convolutions to match channels | One per input feature level |
| `output_convs` | 3x3 convolutions for final features | One per feature level |
| `top_block` | Additional downsampling | `LastLevelMaxPool`, `LastLevelP6P7`, or None |

**Sources:** [detectron2/modeling/backbone/fpn.py:25-117]()

### FPN Forward Pass

The forward method implements the top-down pathway with lateral connections:

1. Extract bottom-up features from wrapped backbone
2. Apply lateral 1x1 convolution to highest-resolution feature
3. For each lower resolution:
   - Upsample previous top-down feature (2x bilinear)
   - Apply lateral convolution to bottom-up feature
   - Add upsampled and lateral features (or average if `fuse_type="avg"`)
   - Apply output 3x3 convolution
4. Optionally apply top block for extra levels

**Sources:** [detectron2/modeling/backbone/fpn.py:126-167]()

### FPN Variants

Detectron2 provides two FPN builder functions:

**`build_resnet_fpn_backbone()`** - Standard FPN with `LastLevelMaxPool`:
- Used by Faster R-CNN, Mask R-CNN
- Adds P6 via max pooling from P5
- Feature names: ["p2", "p3", "p4", "p5", "p6"]

**`build_retinanet_resnet_fpn_backbone()`** - FPN with `LastLevelP6P7`:
- Used by RetinaNet
- Adds P6 and P7 via 3x3 convolutions with stride 2
- Feature names: ["p2", "p3", "p4", "p5", "p6", "p7"]

**Sources:** [detectron2/modeling/backbone/fpn.py:224-268]()

### Top Block Extensions

```mermaid
classDiagram
    class LastLevelMaxPool {
        +num_levels = 1
        +in_feature = "p5"
        +forward(x) List[Tensor]
    }
    
    class LastLevelP6P7 {
        +num_levels = 2
        +in_feature = "res5"
        +p6 Conv2d
        +p7 Conv2d
        +forward(c5) List[Tensor]
    }
```

- **LastLevelMaxPool**: Simple max pooling to create P6 from P5 (stride 2)
- **LastLevelP6P7**: Two 3x3 convolutions to create P6 and P7 from C5 feature

**Sources:** [detectron2/modeling/backbone/fpn.py:188-221]()

## Integration with Meta-Architectures

Backbones are instantiated by meta-architectures and used to extract features from preprocessed images.

### Usage in GeneralizedRCNN

```mermaid
sequenceDiagram
    participant Input as batched_inputs
    participant RCNN as GeneralizedRCNN
    participant Backbone as Backbone
    participant RPN as ProposalGenerator
    participant ROI as ROIHeads
    
    Input->>RCNN: forward(batched_inputs)
    RCNN->>RCNN: preprocess_image()
    RCNN->>Backbone: forward(images.tensor)
    Backbone-->>RCNN: features: dict[str, Tensor]
    RCNN->>RPN: forward(images, features, gt)
    RPN-->>RCNN: proposals, losses
    RCNN->>ROI: forward(images, features, proposals, gt)
    ROI-->>RCNN: results, losses
```

**Sources:** [detectron2/modeling/meta_arch/rcnn.py:72-76](), [detectron2/modeling/meta_arch/rcnn.py:158-159](), [detectron2/modeling/meta_arch/rcnn.py:204]()

### Usage in RetinaNet

```mermaid
sequenceDiagram
    participant Config as Config
    participant RetinaNet as RetinaNet
    participant Backbone as Backbone (FPN)
    participant Head as RetinaNetHead
    
    Config->>RetinaNet: from_config(cfg)
    RetinaNet->>Backbone: build_backbone(cfg)
    Backbone-->>RetinaNet: FPN instance
    
    Note over RetinaNet: During forward pass:
    RetinaNet->>Backbone: forward(images.tensor)
    Backbone-->>RetinaNet: features: {p3, p4, p5, p6, p7}
    RetinaNet->>Head: forward(features)
    Head-->>RetinaNet: logits, bbox_deltas
```

**Sources:** [detectron2/modeling/meta_arch/retinanet.py:116-121]()

### Usage in SemanticSegmentor

```mermaid
graph LR
    Input["Input Image"]
    Backbone["Backbone<br/>(ResNet)"]
    SemSegHead["SemSegFPNHead"]
    Output["Semantic Logits"]
    
    Input --> Backbone
    Backbone --> SemSegHead
    SemSegHead --> Output
    
    Note["Features from backbone<br/>are used directly by<br/>semantic segmentation head"]
```

**Sources:** [detectron2/modeling/meta_arch/semantic_seg.py:62-64](), [detectron2/modeling/meta_arch/semantic_seg.py:108]()

## Output Shape Specification

Backbones describe their output using `ShapeSpec` objects, which downstream modules use to configure themselves.

```mermaid
graph TD
    Backbone["Backbone Instance"]
    OutputShape["output_shape()"]
    ShapeDict["Dict[str, ShapeSpec]"]
    
    Example["Example Output:<br/>{<br/> 'res2': ShapeSpec(channels=256, stride=4),<br/> 'res3': ShapeSpec(channels=512, stride=8),<br/> 'res4': ShapeSpec(channels=1024, stride=16),<br/> 'res5': ShapeSpec(channels=2048, stride=32)<br/>}"]
    
    Backbone --> OutputShape
    OutputShape --> ShapeDict
    ShapeDict --> Example
    
    Usage["Used by downstream modules to:<br/>- Configure input channels<br/>- Build anchors at correct scales<br/>- Align feature maps"]
    ShapeDict --> Usage
```

The `ShapeSpec` contains:
- **channels**: Number of output channels for this feature
- **stride**: Downsampling factor relative to input image

**Sources:** [detectron2/modeling/backbone/backbone.py:63-74](), [detectron2/modeling/backbone/resnet.py:460-466](), [detectron2/modeling/backbone/fpn.py:169-175]()

## Configuration Example

Here's how backbones are typically configured in Detectron2:

### ResNet-50 Backbone Configuration
```yaml
MODEL:
  BACKBONE:
    NAME: "build_resnet_backbone"
    FREEZE_AT: 2
  RESNETS:
    DEPTH: 50
    OUT_FEATURES: ["res2", "res3", "res4", "res5"]
    NORM: "FrozenBN"
    STRIDE_IN_1X1: False
    RES5_DILATION: 1
```

### ResNet-50-FPN Backbone Configuration
```yaml
MODEL:
  BACKBONE:
    NAME: "build_resnet_fpn_backbone"
    FREEZE_AT: 2
  RESNETS:
    DEPTH: 50
    OUT_FEATURES: ["res2", "res3", "res4", "res5"]
  FPN:
    IN_FEATURES: ["res2", "res3", "res4", "res5"]
    OUT_CHANNELS: 256
    NORM: ""
    FUSE_TYPE: "sum"
```

**Sources:** [detectron2/modeling/backbone/resnet.py:614-684](), [detectron2/modeling/backbone/fpn.py:225-244]()

## Summary

The backbone system in Detectron2 provides a modular and extensible architecture for feature extraction:

1. **Abstract Interface**: All backbones inherit from `Backbone` class with standardized `forward()` and `output_shape()` methods
2. **Registry Pattern**: Backbones are registered and built via `BACKBONE_REGISTRY` for configuration-based instantiation
3. **ResNet Implementation**: Full-featured ResNet with support for multiple depths, normalization types, and deformable convolutions
4. **FPN Wrapper**: Creates multi-scale features with lateral connections, wrapping any bottom-up backbone
5. **Flexible Integration**: Meta-architectures consume backbone features through the standard interface

This design allows researchers to easily swap backbones or add new ones while maintaining compatibility with all meta-architectures in the framework.

**Sources:** [detectron2/modeling/backbone/]()

---

# Page: ROI Heads

# ROI Heads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/layers/__init__.py](detectron2/layers/__init__.py)
- [detectron2/layers/wrappers.py](detectron2/layers/wrappers.py)
- [detectron2/modeling/roi_heads/cascade_rcnn.py](detectron2/modeling/roi_heads/cascade_rcnn.py)
- [detectron2/modeling/roi_heads/fast_rcnn.py](detectron2/modeling/roi_heads/fast_rcnn.py)
- [detectron2/modeling/roi_heads/roi_heads.py](detectron2/modeling/roi_heads/roi_heads.py)
- [detectron2/modeling/roi_heads/rotated_fast_rcnn.py](detectron2/modeling/roi_heads/rotated_fast_rcnn.py)

</details>



ROI Heads perform per-region computation in region-based object detection models like R-CNN variants. They take region proposals from a proposal generator and backbone features, then produce final object detections including classification scores, bounding box refinements, and optional outputs like masks or keypoints.

This document covers the ROI head implementations and their role in the detection pipeline. For information about proposal generation, see [Proposal Generation](#3.3). For meta-architectures that use ROI heads, see [Meta Architectures](#3.1).

## Architecture Overview

ROI heads operate as the second stage in two-stage detectors, processing regions of interest identified by the first stage proposal generator.

```mermaid
graph TD
    subgraph "Input"
        A["Backbone Features<br/>(Dict[str, Tensor])"]
        B["Proposals<br/>(List[Instances])"]
        C["Targets<br/>(List[Instances])<br/>Training Only"]
    end
    
    subgraph "ROI Head Components"
        D["ROIPooler<br/>Feature Extraction"]
        E["Box Head<br/>Feature Processing"]
        F["Box Predictor<br/>FastRCNNOutputLayers"]
        G["Mask Head<br/>Optional"]
        H["Keypoint Head<br/>Optional"]
    end
    
    subgraph "Training Pipeline"
        I["Proposal Matching<br/>Matcher"]
        J["Proposal Sampling<br/>subsample_labels"]
        K["Loss Computation"]
    end
    
    subgraph "Inference Pipeline"
        L["fast_rcnn_inference<br/>NMS & Filtering"]
        M["Output Processing"]
    end
    
    subgraph "Output"
        N["Detections<br/>(List[Instances])"]
        O["Losses<br/>(Dict[str, Tensor])<br/>Training Only"]
    end
    
    A --> D
    B --> D
    D --> E
    E --> F
    E --> G
    E --> H
    
    C --> I
    I --> J
    J --> K
    F --> K
    G --> K
    H --> K
    K --> O
    
    F --> L
    L --> M
    M --> N
    G --> N
    H --> N
```

Sources: [detectron2/modeling/roi_heads/roi_heads.py:123-339](), [detectron2/modeling/roi_heads/fast_rcnn.py:174-570]()

## Registry and Builder

ROI heads are registered in the `ROI_HEADS_REGISTRY` and built using the `build_roi_heads` function.

| Component | Function | Purpose |
|-----------|----------|---------|
| Registry | `ROI_HEADS_REGISTRY` | Central registry for all ROI head implementations |
| Builder | `build_roi_heads(cfg, input_shape)` | Factory function to create ROI heads from config |
| Base Class | `ROIHeads` | Abstract base defining the interface |

```mermaid
graph TD
    A["build_roi_heads"]
    B["ROI_HEADS_REGISTRY"]
    C["StandardROIHeads"]
    D["Res5ROIHeads"]
    E["CascadeROIHeads"]
    F["RROIHeads"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G["Box + Mask + Keypoint<br/>Independent Processing"]
    D --> H["Shared Res5 Block<br/>C4 Architecture"]
    E --> I["Multi-Stage Refinement<br/>Cascade Training"]
    F --> J["Rotated Bounding Boxes<br/>Oriented Objects"]
```

Sources: [detectron2/modeling/roi_heads/roi_heads.py:25-43](), [detectron2/modeling/roi_heads/cascade_rcnn.py:31-32](), [detectron2/modeling/roi_heads/rotated_fast_rcnn.py:168-169]()

## Base ROIHeads Class

The `ROIHeads` base class provides core functionality for proposal matching and sampling during training.

### Key Configuration Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_classes` | int | Number of foreground object classes |
| `batch_size_per_image` | int | Number of proposals to sample per image |
| `positive_fraction` | float | Fraction of positive samples in batch |
| `proposal_matcher` | Matcher | IoU-based matching strategy |
| `proposal_append_gt` | bool | Whether to augment proposals with ground truth |

### Training Pipeline

The base class implements the proposal preparation pipeline used by all ROI head variants:

```mermaid
graph TD
    A["Raw Proposals<br/>List[Instances]"]
    B["Ground Truth<br/>List[Instances]"]
    C["add_ground_truth_to_proposals<br/>Optional GT Augmentation"]
    D["pairwise_iou<br/>Compute IoU Matrix"]
    E["proposal_matcher<br/>Match Proposals to GT"]
    F["_sample_proposals<br/>Balanced Sampling"]
    G["Sampled Proposals<br/>with GT Labels"]
    
    A --> C
    B --> C
    C --> D
    B --> D
    D --> E
    E --> F
    F --> G
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [detectron2/modeling/roi_heads/roi_heads.py:220-302](), [detectron2/modeling/roi_heads/roi_heads.py:181-217]()

## StandardROIHeads

`StandardROIHeads` is the most commonly used implementation, supporting independent processing of box, mask, and keypoint predictions.

### Architecture Components

```mermaid
graph TD
    subgraph "Feature Extraction"
        A["Box Pooler<br/>ROIPooler"]
        B["Mask Pooler<br/>ROIPooler"]
        C["Keypoint Pooler<br/>ROIPooler"]
    end
    
    subgraph "Head Processing"
        D["Box Head<br/>build_box_head"]
        E["Mask Head<br/>build_mask_head"]
        F["Keypoint Head<br/>build_keypoint_head"]
    end
    
    subgraph "Prediction Layers"
        G["FastRCNNOutputLayers<br/>Classification + Regression"]
        H["Mask Predictions<br/>Per-pixel Segmentation"]
        I["Keypoint Predictions<br/>Heatmaps"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
```

### Multi-task Training Strategy

The `StandardROIHeads` processes each task independently with separate poolers and heads:

| Task | Input Features | Pooler | Head Builder | Output |
|------|---------------|---------|--------------|---------|
| Box | `box_in_features` | `box_pooler` | `build_box_head` | Classification + Regression |
| Mask | `mask_in_features` | `mask_pooler` | `build_mask_head` | Segmentation masks |
| Keypoint | `keypoint_in_features` | `keypoint_pooler` | `build_keypoint_head` | Keypoint heatmaps |

Sources: [detectron2/modeling/roi_heads/roi_heads.py:530-878](), [detectron2/modeling/roi_heads/roi_heads.py:617-720]()

## FastRCNNOutputLayers

The `FastRCNNOutputLayers` class implements the final prediction layers for box classification and regression.

### Network Architecture

```mermaid
graph TD
    A["Input Features<br/>(N, C, H, W)"]
    B["Flatten<br/>torch.flatten"]
    C["Classification Head<br/>nn.Linear(input_size, num_classes + 1)"]
    D["Regression Head<br/>nn.Linear(input_size, num_classes * 4)"]
    E["Class Scores<br/>(N, K+1)"]
    F["Box Deltas<br/>(N, K*4)"]
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
```

### Loss Computation

| Loss Type | Function | Purpose |
|-----------|----------|---------|
| Classification | `cross_entropy` or `sigmoid_cross_entropy_loss` | Object vs background classification |
| Box Regression | `_dense_box_regression_loss` | Bounding box refinement |
| Federated Loss | `get_fed_loss_classes` | Handles class imbalance in large vocabularies |

### Inference Pipeline

```mermaid
graph TD
    A["Raw Predictions<br/>Scores + Deltas"]
    B["predict_boxes<br/>Apply Box Transform"]
    C["predict_probs<br/>Softmax/Sigmoid"]
    D["fast_rcnn_inference<br/>Per-image Processing"]
    E["Score Filtering<br/>score_thresh"]
    F["NMS<br/>batched_nms"]
    G["Top-K Selection<br/>topk_per_image"]
    H["Final Detections<br/>List[Instances]"]
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [detectron2/modeling/roi_heads/fast_rcnn.py:174-570](), [detectron2/modeling/roi_heads/fast_rcnn.py:46-86](), [detectron2/modeling/roi_heads/fast_rcnn.py:118-172]()

## Specialized Implementations

### Res5ROIHeads

`Res5ROIHeads` implements the C4 architecture where box and mask heads share a ResNet stage 5 block for feature computation.

```mermaid
graph TD
    A["Pooled Features"]
    B["Shared Res5 Block<br/>nn.Sequential"]
    C["Box Predictor<br/>FastRCNNOutputLayers"]
    D["Mask Head<br/>build_mask_head"]
    E["Box Predictions"]
    F["Mask Predictions"]
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    
    style B fill:#ffebee
```

Key characteristics:
- Shared computation between tasks reduces parameters
- Uses `_shared_roi_transform` for feature extraction
- Builds ResNet stage 5 with `_build_res5_block`
- Common in C4 backbone architectures

Sources: [detectron2/modeling/roi_heads/roi_heads.py:342-527]()

### CascadeROIHeads

`CascadeROIHeads` implements Cascade R-CNN with multiple stages of refinement.

```mermaid
graph TD
    subgraph "Stage 0"
        A["RPN Proposals"]
        B["Box Head 0"]
        C["Box Predictor 0"]
        D["Refined Boxes 0"]
    end
    
    subgraph "Stage 1"
        E["Box Head 1"]
        F["Box Predictor 1"]
        G["Refined Boxes 1"]
    end
    
    subgraph "Stage 2"
        H["Box Head 2"]
        I["Box Predictor 2"]
        J["Final Predictions"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    style A fill:#e3f2fd
    style D fill:#f3e5f5
    style G fill:#f3e5f5
    style J fill:#e8f5e8
```

Key features:
- Multiple `box_heads` and `box_predictors` for each stage
- Different IoU thresholds via `proposal_matchers`
- Gradient scaling with `_ScaleGradient` for stable training
- Progressive box refinement through stages

Sources: [detectron2/modeling/roi_heads/cascade_rcnn.py:32-300]()

### RROIHeads (Rotated)

`RROIHeads` extends `StandardROIHeads` for oriented object detection with rotated bounding boxes.

| Component | Standard | Rotated |
|-----------|----------|---------|
| Box Transform | `Box2BoxTransform` | `Box2BoxTransformRotated` |
| Output Layers | `FastRCNNOutputLayers` | `RotatedFastRCNNOutputLayers` |
| NMS | `batched_nms` | `batched_nms_rotated` |
| IoU Computation | `pairwise_iou` | `pairwise_iou_rotated` |
| Pooler Type | `ROIAlign` | `ROIAlignRotated` |

Sources: [detectron2/modeling/roi_heads/rotated_fast_rcnn.py:168-272]()

## Training and Inference Flow

### Training Mode

```mermaid
graph TD
    A["Input: Features + Proposals + Targets"]
    B["label_and_sample_proposals<br/>Match and Sample"]
    C["_forward_box<br/>Box Predictions"]
    D["_forward_mask<br/>Mask Predictions"]
    E["_forward_keypoint<br/>Keypoint Predictions"]
    F["Loss Computation"]
    G["Combined Losses"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> F
    E --> F
    F --> G
```

### Inference Mode

```mermaid
graph TD
    A["Input: Features + Proposals"]
    B["_forward_box<br/>Box Predictions"]
    C["fast_rcnn_inference<br/>NMS + Filtering"]
    D["forward_with_given_boxes<br/>Mask/Keypoint on Top Boxes"]
    E["Final Instances"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [detectron2/modeling/roi_heads/roi_heads.py:722-751](), [detectron2/modeling/roi_heads/roi_heads.py:753-778]()

---

# Page: Proposal Generation

# Proposal Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/modeling/backbone/backbone.py](detectron2/modeling/backbone/backbone.py)
- [detectron2/modeling/backbone/fpn.py](detectron2/modeling/backbone/fpn.py)
- [detectron2/modeling/meta_arch/panoptic_fpn.py](detectron2/modeling/meta_arch/panoptic_fpn.py)
- [detectron2/modeling/meta_arch/rcnn.py](detectron2/modeling/meta_arch/rcnn.py)
- [detectron2/modeling/meta_arch/retinanet.py](detectron2/modeling/meta_arch/retinanet.py)
- [detectron2/modeling/meta_arch/semantic_seg.py](detectron2/modeling/meta_arch/semantic_seg.py)
- [projects/TensorMask/tensormask/arch.py](projects/TensorMask/tensormask/arch.py)

</details>



This document explains proposal generation in Detectron2, a critical component in object detection systems that identifies regions of interest in images which potentially contain objects. For information about how these proposals are processed further, see [ROI Heads](#3.2).

## Overview

Proposal generation is the process of creating candidate bounding boxes (region proposals) that potentially contain objects of interest. In two-stage detectors like Faster R-CNN, proposal generation serves as the first stage, while in single-stage detectors like RetinaNet, the equivalent process occurs implicitly within the detection framework.

```mermaid
flowchart TD
    subgraph "Proposal Generation Process"
        direction LR
        Image["Input Image"] --> Backbone["Backbone Network"]
        Backbone --> FeatureMaps["Feature Maps"]
        FeatureMaps --> AnchorGen["Anchor Generation"]
        FeatureMaps --> RPN["Region Proposal Network"]
        AnchorGen --> Anchors["Anchors"]
        Anchors --> RPN
        RPN --> BoxPred["Box Prediction"]
        RPN --> ObjPred["Objectness Prediction"]
        BoxPred --> BoxTrans["Box Transformation"]
        ObjPred --> NMS["NMS Filtering"]
        BoxTrans --> NMS
        NMS --> Proposals["Final Proposals"]
    end
```

Sources: 
- [detectron2/modeling/proposal_generator/rpn.py:180-533]()
- [detectron2/modeling/meta_arch/rcnn.py:24-251]()
- [detectron2/modeling/meta_arch/retinanet.py:28-308]()

## Anchor Generation

Anchors are predefined boxes of various sizes and aspect ratios that serve as reference points for detecting objects. The anchor generator creates these reference boxes at different positions across feature maps.

### DefaultAnchorGenerator

The most commonly used anchor generator creates a set of axis-aligned rectangular anchors:

```mermaid
graph TD
    subgraph "DefaultAnchorGenerator"
        direction LR
        FeatMaps["Feature Maps
        from Backbone"] --> GenAnchors["Generate anchors at each
        feature level"]
        GenAnchors --> GridAnchors["Grid anchors across 
        spatial positions"]
        
        subgraph "For each level"
            CellAnchors["Cell anchors of 
            different sizes and 
            aspect ratios"] --> ShiftBox["Shift to create
            anchors at all positions"]
            ShiftBox --> FeatureAnchors["Feature map anchors"]
        end
    end

    classDef nodeStyle fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class FeatMaps,GenAnchors,GridAnchors,CellAnchors,ShiftBox,FeatureAnchors nodeStyle;
```

Sources:
- [detectron2/modeling/anchor_generator.py:85-231]()

### Key Parameters

- **Sizes**: Base sizes of anchors (in pixels)
- **Aspect Ratios**: Height/width ratios for anchors
- **Strides**: Spatial stride between anchors
- **Offset**: Determines anchor positions relative to feature map cells

The anchors are created in a two-step process:
1. Generate "cell anchors" centered at (0,0) with various sizes and aspect ratios
2. Shift these anchors to all positions on the feature map grid

```python
# Example of anchor configuration:
ANCHOR_GENERATOR:
  SIZES: [[32], [64], [128], [256], [512]]  # One size for each feature level
  ASPECT_RATIOS: [[0.5, 1.0, 2.0]]  # Same ratios at each level
  OFFSET: 0.5  # Center anchors at cell centers
```

Sources:
- [detectron2/modeling/anchor_generator.py:97-134]()
- [detectron2/modeling/anchor_generator.py:180-216]()

## Region Proposal Network (RPN)

The Region Proposal Network (RPN) is a fully convolutional network that processes feature maps to generate region proposals. It was introduced in the Faster R-CNN paper.

### Architecture

```mermaid
flowchart LR
    subgraph "RPN Architecture"
        direction TB
        Features["Feature Maps"] --> Conv["3x3 Conv + ReLU"]
        Conv --> ObjBranch["1x1 Conv
        (Objectness Score)"]
        Conv --> BoxBranch["1x1 Conv
        (Bounding Box Regression)"]
        ObjBranch --> ObjScores["N×A×H×W Objectness Scores"]
        BoxBranch --> BoxDeltas["N×A×4×H×W Box Deltas"]
    end
```

Sources:
- [detectron2/modeling/proposal_generator/rpn.py:66-177]()

### StandardRPNHead

The `StandardRPNHead` class implements the core operations:

1. A shared 3×3 convolutional layer transforms input features
2. Two 1×1 convolutional layers make predictions:
   - Objectness scores: Probability of an anchor containing an object
   - Box deltas: Adjustments to transform the anchor into a precise object proposal

The head classifies each anchor as foreground or background and predicts how to transform the anchor into a better-fitting box.

Sources:
- [detectron2/modeling/proposal_generator/rpn.py:66-177]()

### RPN Forward Pass

During the forward pass, the RPN:

1. Processes feature maps through the RPN head
2. Generates anchors for each feature level
3. During training: 
   - Matches anchors to ground truth boxes
   - Computes classification and regression losses
4. During inference:
   - Transforms anchors using predicted deltas
   - Filters proposals based on scores and NMS

```mermaid
sequenceDiagram
    participant F as Feature Maps
    participant H as RPN Head
    participant A as Anchor Generator
    participant P as Proposal Processing
    
    F->>H: Input features
    H->>H: Apply conv layers
    H->>P: pred_objectness_logits, pred_anchor_deltas
    F->>A: Generate anchors
    A->>P: anchors
    
    alt Training
        P->>P: Match anchors to ground truth
        P->>P: Calculate losses
    else Inference
        P->>P: Apply box deltas to anchors
        P->>P: Score proposals
        P->>P: Apply NMS
    end
    
    P->>P: Return proposals or losses
```

Sources:
- [detectron2/modeling/proposal_generator/rpn.py:431-480]()
- [detectron2/modeling/proposal_generator/rpn.py:482-533]()

## Box Transformation

Detectron2 implements box transformation through the `Box2BoxTransform` class, which defines how to convert from anchor boxes to ground truth boxes (during training) or predicted boxes (during inference).

### Box Encoding

The transformation is parameterized by 4 values (dx, dy, dw, dh):
- (dx, dy): Offset of the center, normalized by the anchor width and height
- (dw, dh): Log-space scaling of width and height

```mermaid
graph LR
    subgraph "Box Transformation"
        direction TB
        A["Anchor Box
        (x, y, w, h)"] --> |"Apply deltas
        (dx, dy, dw, dh)"| P["Proposal Box
        (x', y', w', h')"]
        
        G["Ground Truth Box"] --> |"Get deltas"| D["Box Deltas"]
        A --> |"Used as reference"| D
    end
```

Sources:
- [detectron2/modeling/box_regression.py:20-117]()

### Box Decoding

During inference, the predicted deltas are applied to anchors to get proposal boxes:

```
pred_ctr_x = dx * anchor_width + anchor_ctr_x
pred_ctr_y = dy * anchor_height + anchor_ctr_y
pred_w = exp(dw) * anchor_width
pred_h = exp(dh) * anchor_height
```

Detectron2 also includes variants like `Box2BoxTransformRotated` for rotated boxes and `Box2BoxTransformLinear` for FCOS-style predictions.

Sources:
- [detectron2/modeling/box_regression.py:78-116]()

## Anchor Matching

To train the proposal generator, anchors must be matched to ground truth boxes to determine which should be considered positive, negative, or ignored examples.

### Matcher

The `Matcher` class assigns labels to anchors based on their overlap (IoU) with ground truth boxes:

```mermaid
flowchart TD
    subgraph "Anchor Matching Process"
        direction TB
        GT["Ground Truth Boxes"] --> IoU["Calculate IoU Matrix"]
        Anchors["Anchors"] --> IoU
        IoU --> Match["Match Anchors to GT 
        Based on Thresholds"]
        Match --> Split["Split Anchors into:"]
        Split --> Pos["Positive Anchors
        (IoU ≥ high_threshold)"]
        Split --> Neg["Negative Anchors
        (IoU < low_threshold)"]
        Split --> Ign["Ignored Anchors 
        (low_threshold ≤ IoU < high_threshold)"]
    end
```

Sources:
- [detectron2/modeling/matcher.py:9-127]()
- [detectron2/modeling/proposal_generator/rpn.py:287-363]()

### RPN Anchor Matching 

In RPN, the matching uses two IoU thresholds:
- Anchors with IoU ≥ 0.7 with any ground truth box are positive
- Anchors with IoU < 0.3 with all ground truth boxes are negative
- Anchors in between are ignored

Additionally, RPN allows low-quality matches: if a ground truth box's highest IoU is with an anchor below the positive threshold, that anchor is still considered positive. This ensures every ground truth box has at least one positive anchor.

Sources:
- [detectron2/modeling/proposal_generator/rpn.py:305-363]()

## RetinaNet's Approach

While RPN generates explicit proposals for two-stage detectors, RetinaNet is a one-stage detector that makes predictions directly from the anchors:

```mermaid
flowchart TB
    subgraph "RetinaNet vs. RPN"
        direction LR
        
        subgraph "RPN (Two-Stage)"
            FeatRPN["Feature Maps"] --> RPN["RPN"]
            RPN --> Props["Proposals"]
            Props --> ROI["ROI Heads"]
            ROI --> Detect["Detection Results"]
        end
        
        subgraph "RetinaNet (One-Stage)"
            FeatRet["Feature Maps"] --> RetHead["RetinaNet Head"]
            RetHead --> Cls["Class Prediction"]
            RetHead --> Box["Box Regression"]
            Cls --> DetectRet["Detection Results"]
            Box --> DetectRet
        end
    end
```

RetinaNet still uses anchors but predicts the final class scores and box coordinates directly from features without a separate proposal refinement step. It uses focal loss to address class imbalance between foreground and background examples.

Sources:
- [detectron2/modeling/meta_arch/retinanet.py:28-308]()

## Integration with Meta Architectures

Proposal generation is integrated into Detectron2's meta architectures, particularly `GeneralizedRCNN`:

```mermaid
flowchart TD
    subgraph "GeneralizedRCNN Components"
        direction TB
        Input["Input Image"] --> Backbone["Backbone"]
        Backbone --> Features["Feature Maps"]
        Features --> PropGen["Proposal Generator"]
        Features --> ROIHeads["ROI Heads"]
        PropGen --> Proposals["Proposals"]
        Proposals --> ROIHeads
        ROIHeads --> Output["Detection Results"]
    end
```

During training, `GeneralizedRCNN` first runs the proposal generator which produces both proposals and proposal losses. The proposals are then passed to ROI heads for further refinement.

During inference, proposals are generated without ground truth, and the resulting boxes are passed through the ROI heads for classification and further refinement.

Sources:
- [detectron2/modeling/meta_arch/rcnn.py:24-251]()
- [detectron2/modeling/meta_arch/rcnn.py:126-176]()
- [detectron2/modeling/meta_arch/rcnn.py:178-221]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/data/dataset_mapper.py](detectron2/data/dataset_mapper.py)
- [detectron2/data/detection_utils.py](detectron2/data/detection_utils.py)
- [detectron2/data/transforms/augmentation.py](detectron2/data/transforms/augmentation.py)
- [detectron2/data/transforms/augmentation_impl.py](detectron2/data/transforms/augmentation_impl.py)
- [detectron2/export/README.md](detectron2/export/README.md)
- [detectron2/export/__init__.py](detectron2/export/__init__.py)
- [detectron2/export/flatten.py](detectron2/export/flatten.py)
- [detectron2/structures/image_list.py](detectron2/structures/image_list.py)
- [detectron2/utils/develop.py](detectron2/utils/develop.py)
- [detectron2/utils/testing.py](detectron2/utils/testing.py)
- [detectron2/utils/torch_version_utils.py](detectron2/utils/torch_version_utils.py)
- [tests/data/test_detection_utils.py](tests/data/test_detection_utils.py)
- [tests/data/test_transforms.py](tests/data/test_transforms.py)
- [tests/structures/test_imagelist.py](tests/structures/test_imagelist.py)
- [tests/test_export_torchscript.py](tests/test_export_torchscript.py)
- [tools/deploy/export_model.py](tools/deploy/export_model.py)

</details>



This document covers the fundamental data structures that form the backbone of Detectron2's object detection pipeline. These structures provide standardized representations for bounding boxes, batched images, and detection results that enable efficient processing and interoperability across the framework.

For information about meta-architectures that consume these structures, see [Meta Architectures](#3.1). For details about data loading and preprocessing that produces these structures, see [Data Loading](#2.2).

## Overview

Detectron2 defines three core data structures that are used throughout the framework:

- **`Boxes`**: Represents collections of bounding boxes with geometric operations
- **`ImageList`**: Batches variable-sized images into padded tensors
- **`Instances`**: Stores per-object detection results and annotations

## Core Data Structure Relationships

```mermaid
graph TB
    subgraph "Input Processing"
        A["Raw Images"] --> B["ImageList.from_tensors()"]
        B --> C["ImageList"]
    end
    
    subgraph "Detection Pipeline"
        C --> D["Model Forward"]
        D --> E["Instances"]
        E --> F["pred_boxes: Boxes"]
        E --> G["scores: Tensor"]
        E --> H["pred_classes: Tensor"]
        E --> I["pred_masks: Tensor"]
    end
    
    subgraph "Box Operations"
        F --> J["box.area()"]
        F --> K["box.clip()"]
        F --> L["pairwise_iou()"]
    end
    
    subgraph "Box Representations"
        M["BoxMode.XYXY_ABS"] --> N["BoxMode.convert()"]
        O["BoxMode.XYWH_ABS"] --> N
        P["BoxMode.XYWHA_ABS"] --> N
        N --> F
    end
```

Sources: [detectron2/structures/boxes.py:130-426](), [detectron2/structures/image_list.py:12-137](), [tests/test_export_torchscript.py:57-64]()

## Boxes Structure

The `Boxes` class provides a standardized container for bounding box collections with built-in geometric operations.

### Core Implementation

```mermaid
graph TB
    subgraph "Boxes Class Structure"
        A["Boxes"] --> B["tensor: torch.Tensor (Nx4)"]
        A --> C["Methods"]
        
        C --> D["area()"]
        C --> E["clip(box_size)"]
        C --> F["nonempty(threshold)"]
        C --> G["inside_box(box_size)"]
        C --> H["get_centers()"]
        C --> I["scale(scale_x, scale_y)"]
        
        subgraph "Static Methods"
            J["cat(boxes_list)"]
            K["to(device)"]
        end
        
        subgraph "Indexing Support"
            L["__getitem__(item)"]
            M["__len__()"]
            N["__iter__()"]
        end
    end
```

Sources: [detectron2/structures/boxes.py:130-311]()

### Box Format Conversions

The `BoxMode` enum provides conversion between different box coordinate representations:

| Format | Description | Values |
|--------|-------------|--------|
| `XYXY_ABS` | (x1, y1, x2, y2) absolute coordinates | `BoxMode(0)` |
| `XYWH_ABS` | (x, y, width, height) absolute coordinates | `BoxMode(1)` |
| `XYWHA_ABS` | (xc, yc, w, h, angle) rotated boxes | `BoxMode(4)` |

```mermaid
graph LR
    A["XYXY_ABS<br/>(x1,y1,x2,y2)"] --> D["BoxMode.convert()"]
    B["XYWH_ABS<br/>(x,y,w,h)"] --> D
    C["XYWHA_ABS<br/>(xc,yc,w,h,a)"] --> D
    D --> E["Target Format"]
    
    F["Input: torch.Tensor<br/>list, tuple, np.ndarray"] --> D
    D --> G["Output: Same Type<br/>as Input"]
```

Sources: [detectron2/structures/boxes.py:12-128]()

### Geometric Operations

The framework provides efficient pairwise operations between box collections:

```mermaid
graph TB
    A["boxes1: Boxes (N boxes)"] --> C["pairwise_intersection()"]
    B["boxes2: Boxes (M boxes)"] --> C
    C --> D["Tensor (N×M)"]
    
    A --> E["pairwise_iou()"]
    B --> E
    E --> F["IoU Matrix (N×M)"]
    
    A --> G["pairwise_ioa()"]
    B --> G
    G --> H["IoA Matrix (N×M)"]
    
    I["points: Tensor (N×2)"] --> J["pairwise_point_box_distance()"]
    B --> J
    J --> K["Distance Tensor (N×M×4)"]
```

Sources: [detectron2/structures/boxes.py:312-398]()

## ImageList Structure

`ImageList` batches variable-sized images into a single padded tensor while preserving original dimensions.

### Architecture

```mermaid
graph TB
    subgraph "ImageList Structure"
        A["ImageList"] --> B["tensor: torch.Tensor"]
        A --> C["image_sizes: List[Tuple[int, int]]"]
        
        B --> D["Shape: (N, C, H_max, W_max)"]
        C --> E["Original sizes: [(h1,w1), (h2,w2), ...]"]
    end
    
    subgraph "Creation Process"
        F["List[torch.Tensor]<br/>Variable sizes"] --> G["ImageList.from_tensors()"]
        G --> H["Padding Parameters"]
        H --> I["size_divisibility"]
        H --> J["pad_value"]
        H --> K["padding_constraints"]
        G --> A
    end
    
    subgraph "Access Methods"
        A --> L["__getitem__(idx)<br/>Returns original size"]
        A --> M["__len__()<br/>Number of images"]
        A --> N["to(device)<br/>Device movement"]
    end
```

Sources: [detectron2/structures/image_list.py:12-137]()

### Padding Strategy

The padding logic handles various constraints for model compatibility:

| Parameter | Purpose | Effect |
|-----------|---------|--------|
| `size_divisibility` | Ensure dimensions divisible by stride | Pads to next multiple |
| `square_size` | Force square padding | Sets both H and W to fixed size |
| `pad_value` | Fill value for padding | Usually 0.0 for images |

Sources: [detectron2/structures/image_list.py:59-136]()

## Instances Structure

`Instances` represents collections of object instances with associated attributes and predictions.

### Field Management

```mermaid
graph TB
    subgraph "Instances Structure"
        A["Instances"] --> B["image_size: Tuple[int, int]"]
        A --> C["Fields Dictionary"]
        
        C --> D["pred_boxes: Boxes"]
        C --> E["scores: torch.Tensor"]
        C --> F["pred_classes: torch.Tensor"]
        C --> G["pred_masks: torch.Tensor"]
        C --> H["pred_keypoints: torch.Tensor"]
        C --> I["objectness_logits: torch.Tensor"]
    end
    
    subgraph "Operations"
        A --> J["get_fields()"]
        A --> K["set(field_name, value)"]
        A --> L["has(field_name)"]
        A --> M["remove(field_name)"]
        A --> N["to(device)"]
        A --> O["__getitem__(slice)"]
    end
```

Sources: [tests/test_export_torchscript.py:57-74](), [detectron2/export/flatten.py:124-137]()

## Integration with PyTorch Operations

These structures are designed for seamless integration with PyTorch's tracing and scripting systems.

### TorchScript Compatibility

```mermaid
graph TB
    subgraph "Export Pipeline"
        A["Model with<br/>Rich Structures"] --> B["TracingAdapter"]
        B --> C["flatten_to_tuple()"]
        
        C --> D["Boxes → tensor"]
        C --> E["Instances → fields + image_size"]
        C --> F["ImageList → tensor + sizes"]
        
        D --> G["torch.jit.trace()"]
        E --> G
        F --> G
        
        G --> H["Traced Model<br/>(Tensor inputs/outputs)"]
    end
    
    subgraph "Schema System"
        I["TensorWrapSchema<br/>for Boxes"] --> J["Schema.__call__()"]
        K["InstancesSchema<br/>for Instances"] --> J
        L["IdentitySchema<br/>for tensors"] --> J
        
        J --> M["Reconstructed<br/>Rich Structures"]
    end
```

Sources: [detectron2/export/flatten.py:140-184](), [tests/test_export_torchscript.py:308-320]()

### Device Movement and Batching

All core structures support efficient device movement and batching operations:

```mermaid
graph LR
    A["CPU Structures"] --> B[".to(device)"]
    B --> C["GPU Structures"]
    
    D["Individual Items"] --> E["Boxes.cat()"]
    E --> F["Batched Collection"]
    
    G["Variable Sizes"] --> H["ImageList.from_tensors()"]
    H --> I["Padded Batch"]
```

Sources: [detectron2/structures/boxes.py:168-171](), [detectron2/structures/image_list.py:51-53](), [tests/structures/test_boxes.py:194-196]()

## Usage in Model Pipeline

These structures flow through the detection pipeline as standardized interfaces:

```mermaid
graph TB
    subgraph "Data Loading"
        A["Dataset"] --> B["DatasetMapper"]
        B --> C["ImageList + Instances"]
    end
    
    subgraph "Model Forward"
        C --> D["Backbone"]
        D --> E["FPN/Neck"]
        E --> F["RPN Head"]
        F --> G["ROI Heads"]
        
        G --> H["Predicted Instances"]
        H --> I["pred_boxes: Boxes"]
        H --> J["scores: Tensor"]
        H --> K["pred_classes: Tensor"]
    end
    
    subgraph "Post-processing"
        H --> L["detector_postprocess()"]
        L --> M["Final Instances<br/>(original image size)"]
    end
    
    subgraph "Evaluation"
        M --> N["instances_to_coco_json()"]
        N --> O["COCO Format<br/>for evaluation"]
    end
```

Sources: [tools/deploy/export_model.py:113-119](), [detectron2/evaluation/rotated_coco_evaluation.py:126-148]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



The training system in Detectron2 provides a comprehensive infrastructure for training computer vision models. It encompasses trainer classes, configuration management, hook-based extensibility, event logging, and distributed training capabilities. The system is designed to handle the complete training lifecycle from initialization through checkpointing and evaluation.

## Overview

Detectron2's training infrastructure is built around several key components that work together to provide a flexible and extensible training framework:

### Core Components

| Component | Key Classes | Purpose |
|-----------|-------------|---------|
| **Trainer Classes** | `TrainerBase`, `SimpleTrainer`, `AMPTrainer`, `DefaultTrainer` | Core training loop execution |
| **Configuration** | `CfgNode`, config defaults in `defaults.py` | Training parameter management |
| **Hook System** | `HookBase`, specific hooks in `hooks.py` | Extensible training behaviors |
| **Event System** | `EventStorage`, `EventWriter` classes | Metric storage and logging |
| **Utilities** | `default_setup`, `default_writers`, `create_ddp_model` | Common training utilities |

### Training Infrastructure Architecture

```mermaid
flowchart TB
    subgraph cfg["Configuration Layer"]
        CfgNode["CfgNode<br>(config/defaults.py)"]
        LazyConfig["LazyConfig"]
    end
    
    subgraph trainers["Trainer Classes"]
        TrainerBase["TrainerBase<br>(train_loop.py:94)"]
        SimpleTrainer["SimpleTrainer<br>(train_loop.py:226)"] 
        AMPTrainer["AMPTrainer<br>(train_loop.py:437)"]
        DefaultTrainer["DefaultTrainer<br>(defaults.py:355)"]
    end
    
    subgraph hooks["Hook System"]
        HookBase["HookBase<br>(train_loop.py:19)"]
        IterationTimer["IterationTimer"]
        LRScheduler["LRScheduler"]
        EvalHook["EvalHook"]
        PeriodicCheckpointer["PeriodicCheckpointer"]
    end
    
    subgraph events["Event System"]
        EventStorage["EventStorage<br>(events.py:321)"]
        CommonMetricPrinter["CommonMetricPrinter"]
        JSONWriter["JSONWriter"]
        TensorboardXWriter["TensorboardXWriter"]
    end
    
    CfgNode --> DefaultTrainer
    TrainerBase --> SimpleTrainer
    SimpleTrainer --> AMPTrainer
    TrainerBase --> DefaultTrainer
    DefaultTrainer --> hooks
    TrainerBase --> HookBase
    HookBase --> hooks
    hooks --> EventStorage
    EventStorage --> events
```

The training system separates concerns into distinct layers, allowing for modular customization while providing sensible defaults for common use cases.

Sources:
- [detectron2/engine/train_loop.py:16-531](detectron2/engine/train_loop.py:16-531)
- [detectron2/engine/defaults.py:50-738](detectron2/engine/defaults.py:50-738)
- [detectron2/utils/events.py:16-557](detectron2/utils/events.py:16-557)
- [detectron2/config/defaults.py:1-657](detectron2/config/defaults.py:1-657)

## Trainer Classes

The training system provides a hierarchy of trainer classes, each building upon the previous to add functionality while maintaining flexibility.

### Trainer Class Hierarchy

```mermaid
classDiagram
    class TrainerBase {
        +iter: int
        +max_iter: int  
        +storage: EventStorage
        +register_hooks(hooks)
        +train(start_iter, max_iter)
        +run_step()
    }
    
    class SimpleTrainer {
        +model: nn.Module
        +data_loader: DataLoader
        +optimizer: Optimizer
        +run_step()
    }
    
    class AMPTrainer {
        +grad_scaler: GradScaler
        +precision: torch.dtype
        +run_step()
    }
    
    class DefaultTrainer {
        +cfg: CfgNode
        +checkpointer: DetectionCheckpointer
        +scheduler: LRScheduler
        +build_model()
        +build_optimizer()
        +build_hooks()
    }
    
    TrainerBase <|-- SimpleTrainer
    SimpleTrainer <|-- AMPTrainer
    TrainerBase <|-- DefaultTrainer
    DefaultTrainer --> SimpleTrainer : uses internally
```

### Key Trainer Responsibilities

| Trainer | File Location | Primary Purpose |
|---------|---------------|-----------------|
| `TrainerBase` | [train_loop.py:94-224](detectron2/engine/train_loop.py:94-224) | Base training loop with hook management |
| `SimpleTrainer` | [train_loop.py:226-435](detectron2/engine/train_loop.py:226-435) | Standard SGD training with loss computation |
| `AMPTrainer` | [train_loop.py:437-531](detectron2/engine/train_loop.py:437-531) | Mixed precision training with `autocast` |
| `DefaultTrainer` | [defaults.py:355-738](detectron2/engine/defaults.py:355-738) | Config-driven training with standard hooks |

### DefaultTrainer Construction Flow

```mermaid
flowchart TD
    cfg["CfgNode Config"] --> auto_scale["auto_scale_workers()"]
    auto_scale --> build_model["build_model(cfg)"]
    auto_scale --> build_optimizer["build_optimizer(cfg, model)"]
    auto_scale --> build_train_loader["build_train_loader(cfg)"]
    auto_scale --> build_lr_scheduler["build_lr_scheduler(cfg, optimizer)"]
    
    build_model --> create_ddp["create_ddp_model(model)"]
    create_ddp --> trainer_choice{"AMP Enabled?"}
    build_train_loader --> trainer_choice
    build_optimizer --> trainer_choice
    
    trainer_choice -->|Yes| AMPTrainer
    trainer_choice -->|No| SimpleTrainer
    
    build_lr_scheduler --> build_hooks["build_hooks()"]
    AMPTrainer --> build_hooks
    SimpleTrainer --> build_hooks
    
    build_hooks --> register_hooks["register_hooks()"]
```

Sources:
- [detectron2/engine/defaults.py:398-430](detectron2/engine/defaults.py:398-430)
- [detectron2/engine/defaults.py:452-500](detectron2/engine/defaults.py:452-500)
- [detectron2/engine/defaults.py:60-79](detectron2/engine/defaults.py:60-79)

## Hook System

The hook system provides extensibility by allowing custom behaviors to be injected at specific points in the training loop. Hooks follow a well-defined interface and execution order.

### Hook Interface and Execution

```mermaid
sequenceDiagram
    participant TrainerBase
    participant HookBase
    participant EventStorage
    
    TrainerBase->>HookBase: before_train()
    loop "for iter in range(start_iter, max_iter)"
        TrainerBase->>EventStorage: storage.iter = iter
        TrainerBase->>HookBase: before_step()
        TrainerBase->>TrainerBase: run_step()
        TrainerBase->>HookBase: after_backward()
        TrainerBase->>HookBase: after_step()
    end
    TrainerBase->>HookBase: after_train()
```

### Standard Hook Implementations

| Hook Class | File Location | Execution Point | Purpose |
|------------|---------------|-----------------|---------|
| `IterationTimer` | [hooks.py:85-155](detectron2/engine/hooks.py:85-155) | `before_step`, `after_step` | Time tracking |
| `LRScheduler` | [hooks.py:307-375](detectron2/engine/hooks.py:307-375) | `after_step` | Learning rate updates |
| `PeriodicCheckpointer` | [hooks.py:191-208](detectron2/engine/hooks.py:191-208) | `after_step` | Model checkpointing |
| `EvalHook` | [hooks.py:502-565](detectron2/engine/hooks.py:502-565) | `after_step`, `after_train` | Periodic evaluation |
| `PeriodicWriter` | [hooks.py:157-189](detectron2/engine/hooks.py:157-189) | `after_step`, `after_train` | Metric writing |
| `PreciseBN` | [hooks.py:567-637](detectron2/engine/hooks.py:567-637) | `after_step` | BatchNorm statistics |

The `HookBase` class defines the interface that all hooks must follow, with optional method implementations for different training events.

Sources:
- [detectron2/engine/train_loop.py:19-91](detectron2/engine/train_loop.py:19-91)
- [detectron2/engine/hooks.py:30-690](detectron2/engine/hooks.py:30-690)

## Event System

The event system manages metric collection, storage, and output during training through a centralized `EventStorage` and pluggable writer system.

### Event Storage Architecture

```mermaid
flowchart TD
    subgraph sources["Metric Sources"]
        SimpleTrainer_write["SimpleTrainer._write_metrics()"]
        LRScheduler_put["LRScheduler: storage.put_scalar('lr')"]
        IterationTimer_put["IterationTimer: storage.put_scalars(time=sec)"]
    end
    
    subgraph storage["EventStorage<br>(events.py:321)"]
        put_scalar["put_scalar(name, value)"]
        put_scalars["put_scalars(**kwargs)"] 
        put_image["put_image(name, tensor)"]
        history_buffer["HistoryBuffer<br>(per metric)"]
    end
    
    subgraph writers["EventWriter Implementations"]
        CommonMetricPrinter["CommonMetricPrinter<br>(events.py:195)"]
        JSONWriter["JSONWriter<br>(events.py:60)"]
        TensorboardXWriter["TensorboardXWriter<br>(events.py:141)"]
    end
    
    subgraph outputs["Output Destinations"]
        terminal["Terminal/Console"]
        json_file["metrics.json"]
        tensorboard["TensorBoard Events"]
    end
    
    sources --> put_scalar
    sources --> put_scalars
    put_scalar --> history_buffer
    put_scalars --> history_buffer
    
    history_buffer --> CommonMetricPrinter
    history_buffer --> JSONWriter
    history_buffer --> TensorboardXWriter
    
    CommonMetricPrinter --> terminal
    JSONWriter --> json_file
    TensorboardXWriter --> tensorboard
```

### Default Writers Setup

The `default_writers()` function in [defaults.py:262-281](detectron2/engine/defaults.py:262-281) creates the standard writer configuration used by `DefaultTrainer`:

- `CommonMetricPrinter`: Terminal output with ETA and memory usage
- `JSONWriter`: Line-delimited JSON for metrics history  
- `TensorboardXWriter`: TensorBoard event files for visualization

Sources:
- [detectron2/utils/events.py:321-557](detectron2/utils/events.py:321-557)
- [detectron2/utils/events.py:48-320](detectron2/utils/events.py:48-320)
- [detectron2/engine/defaults.py:262-281](detectron2/engine/defaults.py:262-281)

## Configuration System

The training system relies heavily on configuration to control training parameters, model architecture, and system behavior. The configuration system provides both traditional YACS configs and modern LazyConfig support.

### Core Training Configuration Sections

```mermaid
flowchart TD
    subgraph config["Configuration Structure"]
        SOLVER["SOLVER<br>(defaults.py:522-596)"]
        DATASETS["DATASETS<br>(defaults.py:93-108)"]
        DATALOADER["DATALOADER<br>(defaults.py:113-128)"]
        MODEL["MODEL<br>(defaults.py:28-46)"]
        TEST["TEST<br>(defaults.py:600-622)"]
        OUTPUT_DIR["OUTPUT_DIR<br>(defaults.py:628)"]
    end
    
    subgraph trainer_methods["DefaultTrainer Methods"]
        build_model["build_model()"]
        build_optimizer["build_optimizer()"]
        build_train_loader["build_train_loader()"]
        build_lr_scheduler["build_lr_scheduler()"]
        build_hooks["build_hooks()"]
    end
    
    MODEL --> build_model
    SOLVER --> build_optimizer
    SOLVER --> build_lr_scheduler
    DATASETS --> build_train_loader
    DATALOADER --> build_train_loader
    SOLVER --> build_hooks
    TEST --> build_hooks
    OUTPUT_DIR --> build_hooks
```

### Key Solver Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `SOLVER.MAX_ITER` | 40000 | Training iterations |
| `SOLVER.BASE_LR` | 0.001 | Base learning rate |
| `SOLVER.IMS_PER_BATCH` | 16 | Total batch size |
| `SOLVER.LR_SCHEDULER_NAME` | "WarmupMultiStepLR" | LR schedule type |
| `SOLVER.STEPS` | (30000,) | LR decay steps |
| `SOLVER.CHECKPOINT_PERIOD` | 5000 | Checkpoint frequency |
| `SOLVER.AMP.ENABLED` | False | Mixed precision training |

The configuration system integrates with distributed training through automatic scaling via `auto_scale_workers()` in [defaults.py:669-737](detectron2/engine/defaults.py:669-737).

Sources:
- [detectron2/config/defaults.py:522-596](detectron2/config/defaults.py:522-596)
- [detectron2/engine/defaults.py:198-260](detectron2/engine/defaults.py:198-260)
- [detectron2/engine/defaults.py:669-737](detectron2/engine/defaults.py:669-737)

## System Integration

The training system integrates multiple components to provide a complete training infrastructure. Understanding these integrations helps when customizing or extending the system.

### Component Integration Flow

```mermaid
flowchart TD
    subgraph setup["Training Setup"]
        default_argument_parser["default_argument_parser()"]
        default_setup["default_setup(cfg, args)"]
    end
    
    subgraph initialization["Trainer Initialization"]
        auto_scale_workers["auto_scale_workers()"]
        build_model["build_model()"]
        build_optimizer["build_optimizer()"]
        build_train_loader["build_train_loader()"]
        create_ddp_model["create_ddp_model()"]
    end
    
    subgraph execution["Training Execution"]
        register_hooks["register_hooks()"]
        resume_or_load["resume_or_load()"]
        train["train()"]
    end
    
    subgraph outputs["Training Outputs"]
        default_writers["default_writers()"]
        checkpoints["Checkpoints"]
        metrics["Metrics"]
    end
    
    setup --> initialization
    initialization --> execution
    execution --> outputs
```

### Key Utility Functions

| Function | File Location | Purpose |
|----------|---------------|---------|
| `default_setup()` | [defaults.py:198-260](detectron2/engine/defaults.py:198-260) | Logger setup, environment info, config backup |
| `default_argument_parser()` | [defaults.py:82-143](detectron2/engine/defaults.py:82-143) | Standard CLI argument parsing |
| `create_ddp_model()` | [defaults.py:60-79](detectron2/engine/defaults.py:60-79) | DistributedDataParallel model creation |
| `default_writers()` | [defaults.py:262-281](detectron2/engine/defaults.py:262-281) | Standard event writer setup |

### Customization Points

The training system provides several extension points for customization:

1. **Custom Trainers**: Extend `TrainerBase` or override `DefaultTrainer` methods
2. **Custom Hooks**: Implement `HookBase` for additional training behaviors  
3. **Custom Evaluators**: Override `build_evaluator()` for domain-specific evaluation
4. **Custom Configuration**: Extend config with new parameters and logic

This modular design allows the training system to support diverse training scenarios while maintaining consistency and reusability across different projects.

Sources:
- [detectron2/engine/defaults.py:50-738](detectron2/engine/defaults.py:50-738)
- [detectron2/engine/train_loop.py:16-531](detectron2/engine/train_loop.py:16-531)

## Evaluation During Training

Evaluation during training is handled through the `EvalHook`, which:
- Runs periodically during training based on `TEST.EVAL_PERIOD`
- Uses dataset evaluators appropriate for the dataset
- Can save the best model based on evaluation metrics

```mermaid
sequenceDiagram
    participant Trainer
    participant EvalHook
    participant Evaluator
    participant Checkpointer
    
    Trainer->>EvalHook: after_step()
    alt is evaluation iteration
        EvalHook->>Trainer: test()
        Trainer->>Evaluator: process(inputs, outputs)
        Evaluator->>Evaluator: evaluate()
        Evaluator->>EvalHook: return metrics
        
        alt using BestCheckpointer
            EvalHook->>Checkpointer: save if metrics improved
        end
    end
```

The evaluation results are:
1. Stored in the event storage system
2. Written to the log by event writers
3. Used for model selection (if using `BestCheckpointer`)

The `DefaultTrainer` requires implementing `build_evaluator()` to use the evaluation hook:

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        return COCOEvaluator(dataset_name, cfg, False, output_dir=output_folder)
```

Sources:
- [detectron2/engine/hooks.py:210-304](detectron2/engine/hooks.py:210-304)
- [detectron2/evaluation/evaluator.py](detectron2/evaluation/evaluator.py)

## Advanced Training Options

### Automatic Mixed Precision (AMP)

Enable mixed precision training by setting `SOLVER.AMP.ENABLED = True` in your config.

The `AMPTrainer` is used automatically when AMP is enabled and handles:
- FP16/BF16 computation for better performance
- Loss scaling to prevent numerical underflow
- Automatic handling of the PyTorch AMP context manager

### Gradient Clipping

Enable gradient clipping through the config:
```python
cfg.SOLVER.CLIP_GRADIENTS.ENABLED = True
cfg.SOLVER.CLIP_GRADIENTS.CLIP_TYPE = "norm"  # or "value"
cfg.SOLVER.CLIP_GRADIENTS.CLIP_VALUE = 1.0
```

This helps with training stability for certain models.

### Precise BatchNorm

For models that use BatchNorm, you can enable precise BatchNorm calculation:
```python
cfg.TEST.PRECISE_BN.ENABLED = True
cfg.TEST.PRECISE_BN.NUM_ITER = 200
```

This hook runs forward passes through the model to compute more accurate BatchNorm statistics before evaluation.

Sources:
- [detectron2/config/defaults.py:520-596](detectron2/config/defaults.py:520-596)
- [detectron2/engine/hooks.py:617-689](detectron2/engine/hooks.py:617-689)

## Common Patterns for Customization

### Custom Training Logic

For custom training logic, there are several options:

1. **Custom hooks**: Implement custom hooks to add behavior at specific points in the training loop
2. **Extend DefaultTrainer**: Override methods in DefaultTrainer to customize behavior
3. **Write a custom training loop**: Create a new training loop from scratch using the lower-level components

### Example: Custom Validation Logic

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        # Custom evaluator
        return MyCustomEvaluator(dataset_name, output_dir=cfg.OUTPUT_DIR)
    
    @classmethod
    def test(cls, cfg, model, evaluators=None):
        # Custom evaluation logic
        results = super().test(cfg, model, evaluators)
        # Post-process results
        return results
```

Sources:
- [detectron2/engine/defaults.py:450-610](detectron2/engine/defaults.py:450-610)
- [docs/tutorials/training.md](docs/tutorials/training.md)

## Integration with Other Systems

The training system integrates with other components in Detectron2:

```mermaid
flowchart TD
    subgraph "Detectron2 Integration"
        Training["Training System"]
        Models["Model Zoo<br>Pre-trained models"]
        DataPipeline["Data Pipeline<br>Loaders & Augmentation"]
        Evaluation["Evaluation System"]
        Config["Configuration System"]
        
        Config --> Training
        Config --> Models
        Config --> DataPipeline
        
        DataPipeline --> Training
        Models --> Training
        Training --> Evaluation
        Evaluation --> Training
    end
```

### Creating a Simple End-to-End Training Script

A minimal training script using Detectron2's training system:

```python
from detectron2.config import get_cfg
from detectron2.engine import DefaultTrainer
from detectron2.data import build_detection_train_loader
from detectron2.evaluation import COCOEvaluator

# Configure training
cfg = get_cfg()
cfg.merge_from_file("config.yaml")
cfg.DATASETS.TRAIN = ("my_dataset_train",)
cfg.DATASETS.TEST = ("my_dataset_val",)
cfg.SOLVER.IMS_PER_BATCH = 4
cfg.SOLVER.BASE_LR = 0.001
cfg.SOLVER.MAX_ITER = 10000
cfg.MODEL.ROI_HEADS.NUM_CLASSES = 80
cfg.OUTPUT_DIR = "./output"

# Create a custom trainer with evaluation
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        return COCOEvaluator(dataset_name, output_dir=cfg.OUTPUT_DIR)

# Train the model
trainer = MyTrainer(cfg)
trainer.resume_or_load(resume=False)
trainer.train()
```

Sources:
- [docs/tutorials/training.md](docs/tutorials/training.md)

---

# Page: Trainer and Hooks

# Trainer and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



This page documents the training system in Detectron2, focusing on the trainer classes and hook mechanism that drive the model training workflow. The trainer system provides a flexible and extensible framework for implementing iterative training loops, while hooks offer a modular way to customize training behavior without modifying the core training logic.

For information about configuration options for training, see [Configuration System](#4.2).

## Training System Overview

Detectron2's training system is built around an iterative trainer base class and a hook mechanism. The system is designed to support standard supervised training workflows while enabling customization for specialized requirements.

```mermaid
graph TD
    subgraph "Core Training Infrastructure"
        TB["TrainerBase"] --> |"implements standard loop"| ST["SimpleTrainer"]
        TB --> |"adds AMP support"| AMPT["AMPTrainer"]
        ST --> |"extends with common features"| DT["DefaultTrainer"]
    end
    
    subgraph "Hook System"
        HB["HookBase"] --> IH["IterationTimer"]
        HB --> LRH["LRScheduler"]
        HB --> PCH["PeriodicCheckpointer"]
        HB --> EH["EvalHook"]
        HB --> PWH["PeriodicWriter"]
        HB --> PBN["PreciseBN"]
    end
    
    subgraph "Event System"
        ES["EventStorage"] --> EW["EventWriter"]
        EW --> JW["JSONWriter"]
        EW --> TBW["TensorboardXWriter"]
        EW --> CMP["CommonMetricPrinter"]
    end
    
    DT --> |"registers"| HB
    ST --> |"uses"| ES
    PWH --> |"manages"| EW
```

Sources: [detectron2/engine/train_loop.py:94-224](), [detectron2/engine/defaults.py:355-397](), [detectron2/utils/events.py:321-558]()

## Training Base Classes and Hierarchy

The training system consists of several classes that build upon each other:

1. **TrainerBase**: The abstract base class providing the core training loop and hook infrastructure
2. **SimpleTrainer**: A concrete implementation for standard single-loss, single-optimizer training
3. **AMPTrainer**: Extends SimpleTrainer with Automatic Mixed Precision training
4. **DefaultTrainer**: A high-level trainer that adds commonly used functionality and hooks

### TrainerBase

TrainerBase defines the core training loop and hook system:

```mermaid
sequenceDiagram
    participant TB as TrainerBase
    participant Hooks
    participant Model
    
    TB->>TB: train(start_iter, max_iter)
    TB->>Hooks: before_train()
    
    loop For each iteration
        TB->>Hooks: before_step()
        TB->>TB: run_step()
        TB->>Hooks: after_step()
    end
    
    TB->>Hooks: after_train()
```

The TrainerBase class is abstract and delegates the actual training step implementation to its subclasses through the `run_step()` method.

Sources: [detectron2/engine/train_loop.py:94-137](), [detectron2/engine/train_loop.py:139-224]()

### SimpleTrainer

SimpleTrainer implements a standard training loop with three steps:

1. Get data from the data loader
2. Compute loss using the model
3. Perform backward pass and optimizer step

```python
# Simplified version of SimpleTrainer.run_step()
def run_step(self):
    data = next(self._data_loader_iter)
    loss_dict = self.model(data)
    losses = sum(loss_dict.values())
    self.optimizer.zero_grad()
    losses.backward()
    self.optimizer.step()
```

Sources: [detectron2/engine/train_loop.py:226-357]()

### AMPTrainer

AMPTrainer extends SimpleTrainer with PyTorch's Automatic Mixed Precision support for faster training on compatible GPU hardware. It wraps the forward pass in an autocast context and uses a GradScaler to handle gradient scaling for stable mixed-precision training.

Sources: [detectron2/engine/train_loop.py:437-530]()

## Hook System

Hooks provide a mechanism to customize the training process by injecting code at specific points in the training loop:

```mermaid
classDiagram
    class HookBase {
        +trainer: TrainerBase
        +before_train()
        +after_train()
        +before_step()
        +after_backward()
        +after_step()
        +state_dict()
        +load_state_dict()
    }
    
    HookBase <|-- IterationTimer
    HookBase <|-- LRScheduler
    HookBase <|-- PeriodicWriter
    HookBase <|-- PeriodicCheckpointer
    HookBase <|-- EvalHook
    HookBase <|-- PreciseBN
    HookBase <|-- BestCheckpointer
    HookBase <|-- TorchProfiler
    HookBase <|-- CallbackHook
    
    class IterationTimer {
        +_step_timer: Timer
        +_total_timer: Timer
    }
    
    class LRScheduler {
        +scheduler
    }
    
    class PeriodicWriter {
        +_writers: list[EventWriter]
        +_period: int
    }
    
    class PeriodicCheckpointer {
        +checkpointer: Checkpointer
        +period: int
    }
    
    class EvalHook {
        +_period: int
        +_func: callable
    }
```

### Common Hooks

Detectron2 provides several built-in hooks for common training needs:

| Hook | Purpose |
|------|---------|
| IterationTimer | Tracks time spent in each iteration and reports training speed |
| LRScheduler | Updates learning rate according to a schedule |
| PeriodicWriter | Writes metrics to output destinations (JSON, TensorBoard, console) |
| PeriodicCheckpointer | Saves model checkpoints at regular intervals |
| EvalHook | Runs evaluation periodically during training |
| PreciseBN | Updates BatchNorm statistics more precisely |
| BestCheckpointer | Saves checkpoints when a metric reaches a new best value |

Sources: [detectron2/engine/hooks.py:19-43]()), [detectron2/engine/train_loop.py:19-93]()

## Event Storage and Metrics

Detectron2 uses a centralized EventStorage system to track metrics and other data during training:

```mermaid
flowchart TD
    subgraph "Training Process"
        direction LR
        Trainer --> |"put_scalar()"| ES["EventStorage"]
        Hooks --> |"access metrics"| ES
    end
    
    subgraph "Writers"
        ES --> |"write()"| CMP["CommonMetricPrinter"]
        ES --> |"write()"| JSON["JSONWriter"]
        ES --> |"write()"| TBX["TensorboardXWriter"]
    end
    
    subgraph "Storage Components"
        ES --> |"contains"| HB["HistoryBuffer"]
        ES --> |"maintains"| LS["latest_scalars"]
        ES --> |"tracks"| SI["smoothing_hints"]
    end
```

The EventStorage class maintains:
- A history of values for each metric
- The latest values for quick access
- Hints about whether metrics should be smoothed for display
- Additional data like images or histograms for visualization

Writers can access this data to output it in various formats.

Sources: [detectron2/utils/events.py:321-558]()), [detectron2/utils/events.py:48-320]()

## DefaultTrainer

DefaultTrainer is a higher-level implementation that builds on the base trainers and adds commonly needed functionality:

```mermaid
flowchart TD
    subgraph "DefaultTrainer Components"
        DT["DefaultTrainer"] --> |"creates"| Model["build_model()"]
        DT --> |"creates"| Optimizer["build_optimizer()"]
        DT --> |"creates"| DataLoader["build_train_loader()"]
        DT --> |"creates"| LRSched["build_lr_scheduler()"]
        DT --> |"creates"| Checkpointer["DetectionCheckpointer"]
        DT --> |"registers"| Hooks["build_hooks()"]
    end
    
    subgraph "Standard Hooks"
        Hooks --> IterTimer["IterationTimer"]
        Hooks --> LRSched
        Hooks --> PBN["PreciseBN"]
        Hooks --> PeriodicCkpt["PeriodicCheckpointer"]
        Hooks --> Eval["EvalHook"]
        Hooks --> Writers["PeriodicWriter"]
    end
    
    DataLoader --> |"provides data"| DT
    Model --> |"computes loss"| DT
    DT --> |"updates"| Model
```

DefaultTrainer provides methods that can be overridden to customize specific components:

| Method | Purpose |
|--------|---------|
| build_model | Creates the model from config |
| build_optimizer | Creates the optimizer from config |
| build_lr_scheduler | Creates the LR scheduler from config |
| build_train_loader | Creates the training data loader |
| build_test_loader | Creates the evaluation data loader | 
| build_evaluator | Creates the evaluator for testing |
| build_hooks | Creates the standard set of hooks |
| build_writers | Creates the event writers |

Sources: [detectron2/engine/defaults.py:355-397]()), [detectron2/engine/defaults.py:397-504](), [detectron2/engine/defaults.py:504-737]()

### Training Loop Flow

The complete flow of DefaultTrainer execution can be visualized as:

```mermaid
sequenceDiagram
    participant User
    participant DT as DefaultTrainer
    participant Model
    participant Hooks
    participant Storage as EventStorage
    
    User->>DT: __init__(cfg)
    DT->>Model: build_model(cfg)
    DT->>DT: build_optimizer(cfg, model)
    DT->>DT: build_train_loader(cfg)
    DT->>DT: build_lr_scheduler(cfg, optimizer)
    DT->>Hooks: register_hooks(build_hooks())
    
    User->>DT: resume_or_load()
    User->>DT: train()
    
    DT->>Storage: create EventStorage
    DT->>Hooks: before_train()
    
    loop For each iteration
        DT->>Hooks: before_step()
        DT->>DT: run_step()
        Note over DT: Get data batch
        Note over DT: Forward pass
        Note over DT: Compute losses
        Note over DT: Backward pass
        Note over DT: Optimizer step
        DT->>Storage: put_scalar(metric_name, value)
        DT->>Hooks: after_step()
    end
    
    DT->>Hooks: after_train()
    DT->>User: returns final evaluation results
```

Sources: [detectron2/engine/defaults.py:513-526]()), [detectron2/engine/train_loop.py:139-166]()

## Customizing Training with Hooks

Hooks are the primary mechanism for customizing the training process. Here's how to implement a custom hook:

1. Subclass `HookBase`
2. Override the relevant methods (`before_train`, `after_train`, `before_step`, `after_step`, or `after_backward`)
3. Register the hook with the trainer using `trainer.register_hooks([your_hook])`

Example of a simple custom hook that logs time spent in data loading:

```python
class DataLoadingTimeHook(HookBase):
    def __init__(self):
        self._data_time = 0
        self._start_time = None
        
    def before_step(self):
        self._start_time = time.perf_counter()
        
    def after_step(self):
        # Record time between before_step and after model.forward()
        data_time = time.perf_counter() - self._start_time
        self.trainer.storage.put_scalar("data_loading_time", data_time)
```

Sources: [detectron2/engine/train_loop.py:19-93]()), [detectron2/engine/hooks.py:50-83]()

## Conclusion

The Trainer and Hooks system provides a flexible framework for training models in Detectron2. By using TrainerBase and hooks, users can implement and customize various training workflows while reusing common functionality. DefaultTrainer builds on this foundation to offer a convenient implementation of standard training processes that can be customized as needed.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



This document covers Detectron2's configuration management system, which provides standardized ways to configure models, training parameters, datasets, and other experimental settings. The configuration system supports both traditional YAML-based configs and modern Python-based configs for maximum flexibility.

For information about training workflows that use these configurations, see [Trainer and Hooks](#4.1). For details about model construction from configs, see [Meta Architectures](#3.1).

## Overview

Detectron2 provides two complementary configuration systems to accommodate different use cases and user preferences:

1. **Traditional Yacs Configuration System**: Uses YAML files with a `CfgNode` object for structured, hierarchical configuration management
2. **LazyConfig System**: Uses Python files with recursive instantiation for maximum flexibility and expressiveness

Both systems integrate seamlessly with Detectron2's training infrastructure and can be used interchangeably depending on project requirements.

**Configuration System Architecture**
```mermaid
graph TB
    subgraph "Configuration Sources"
        A["defaults.py"]
        B["YAML Config Files"]
        C["Python Config Files"] 
        D["Command Line Arguments"]
    end
    
    subgraph "Configuration Objects"
        E["CfgNode"]
        F["OmegaConf/LazyConfig"]
    end
    
    subgraph "Configuration Processing"
        G["default_argument_parser"]
        H["default_setup"]
        I["_try_get_key"]
    end
    
    subgraph "System Integration"
        J["DefaultTrainer"]
        K["build_model"]
        L["build_optimizer"]
        M["build_train_loader"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> E
    D --> F
    
    E --> G
    F --> G
    G --> H
    H --> I
    
    E --> J
    F --> J
    J --> K
    J --> L
    J --> M
```

Sources: [detectron2/config/defaults.py:1-657](), [detectron2/engine/defaults.py:1-752](), [docs/tutorials/configs.md:1-63](), [docs/tutorials/lazyconfigs.md:1-171]()

## Traditional Yacs Configuration System

The traditional configuration system uses [yacs](https://github.com/rbgirshick/yacs) for hierarchical configuration management through `CfgNode` objects. This system provides type safety, validation, and a well-defined structure for common computer vision tasks.

### Default Configuration Structure

The base configuration structure is defined in `detectron2.config.defaults`, which establishes the standard hierarchy for all configuration options:

**Configuration Hierarchy**
```mermaid
graph TD
    A["_C (Root CfgNode)"] --> B["MODEL"]
    A --> C["INPUT"]
    A --> D["DATASETS"]
    A --> E["DATALOADER"]
    A --> F["SOLVER"]
    A --> G["TEST"]
    A --> H["OUTPUT_DIR"]
    
    B --> B1["WEIGHTS"]
    B --> B2["META_ARCHITECTURE"]
    B --> B3["BACKBONE"]
    B --> B4["ROI_HEADS"]
    B --> B5["RPN"]
    
    C --> C1["MIN_SIZE_TRAIN"]
    C --> C2["MAX_SIZE_TRAIN"]
    C --> C3["FORMAT"]
    
    F --> F1["MAX_ITER"]
    F --> F2["BASE_LR"]
    F --> F3["IMS_PER_BATCH"]
```

Key configuration sections include:
- `MODEL`: Architecture settings, weights, device configuration
- `INPUT`: Image preprocessing, augmentation, format specifications
- `DATASETS`: Training and test dataset specifications
- `SOLVER`: Optimization parameters, learning rate schedules
- `DATALOADER`: Data loading behavior, sampling strategies

Sources: [detectron2/config/defaults.py:22-657]()

### Configuration Loading and Manipulation

The `CfgNode` system provides methods for loading, merging, and manipulating configurations:

```python
from detectron2.config import get_cfg
cfg = get_cfg()  # Load default config
cfg.merge_from_file("config.yaml")  # Merge from file
cfg.merge_from_list(["MODEL.WEIGHTS", "path/to/weights.pth"])  # Merge from command line
```

The configuration system supports inheritance through `_BASE_` references in YAML files, allowing modular configuration composition.

Sources: [docs/tutorials/configs.md:15-45]()

## LazyConfig System

The LazyConfig system uses pure Python syntax for configuration, enabling more complex logic and better code reuse. This system uses recursive instantiation to describe object construction declaratively.

### Recursive Instantiation Pattern

LazyConfig uses dictionaries with `_target_` keys to describe function/class calls:

**LazyConfig Object Construction Flow**
```mermaid
graph LR
    A["LazyCall"] --> B["Dictionary with _target_"]
    B --> C["instantiate()"]
    C --> D["Actual Objects"]
    
    E["Python Config File"] --> F["LazyConfig.load()"]
    F --> G["OmegaConf Object"]
    G --> C
```

The `LazyCall` helper creates these dictionaries:
```python
from detectron2.config import LazyCall as L
cfg = L(Trainer)(
    optimizer=L(Optimizer)(lr=0.01, algo="SGD")
)
```

This creates a dictionary structure that `instantiate()` can later convert to actual objects.

Sources: [docs/tutorials/lazyconfigs.md:46-108]()

### Python Configuration Files

LazyConfig files are regular Python modules that define configuration dictionaries:

```python
# config.py
from detectron2.config import LazyCall as L
from detectron2.modeling import build_model

model = L(build_model)(cfg=cfg)
dataloader = L(build_detection_train_loader)(cfg=cfg)
```

This approach provides full Python expressiveness while maintaining the declarative nature needed for configuration management.

Sources: [docs/tutorials/lazyconfigs.md:8-45]()

## Configuration Management Infrastructure

### Command Line Interface

The `default_argument_parser` function provides standard command line argument handling for configuration files:

**Command Line Argument Flow**
```mermaid
graph TD
    A["default_argument_parser"] --> B["--config-file"]
    A --> C["--resume"] 
    A --> D["--eval-only"]
    A --> E["--num-gpus"]
    A --> F["opts (KEY VALUE pairs)"]
    
    B --> G["Config File Path"]
    F --> H["Config Overrides"]
    
    G --> I["CfgNode.merge_from_file()"]
    H --> J["CfgNode.merge_from_list()"]
    
    I --> K["Final Configuration"]
    J --> K
```

The argument parser supports:
- Configuration file specification via `--config-file`
- Distributed training parameters (`--num-gpus`, `--machine-rank`)
- Runtime overrides through positional `opts` arguments
- Training mode control (`--eval-only`, `--resume`)

Sources: [detectron2/engine/defaults.py:82-143]()

### Configuration Setup and Validation

The `default_setup` function performs essential configuration processing and environment setup:

```python
def default_setup(cfg, args):
    # Set up logging
    # Log environment info and command line arguments  
    # Save config to output directory
    # Set random seeds
    # Configure CUDA settings
```

Key setup operations include:
- Logger configuration with distributed rank awareness
- Environment information collection and logging
- Configuration persistence to output directories
- Deterministic training setup through seed management
- CUDA optimization settings (cuDNN benchmark, precision)

Sources: [detectron2/engine/defaults.py:198-260]()

### Cross-System Configuration Access

The `_try_get_key` helper function provides unified access to configuration values across both Yacs and LazyConfig systems:

```python
def _try_get_key(cfg, *keys, default=None):
    # Try multiple key paths until one succeeds
    # Works with both CfgNode and OmegaConf objects
```

This enables configuration code to work transparently with either configuration system.

Sources: [detectron2/engine/defaults.py:146-157]()

## Integration with Training System

### DefaultTrainer Configuration Integration

The `DefaultTrainer` class demonstrates comprehensive configuration usage throughout the training pipeline:

**Training Configuration Flow**
```mermaid
graph TD
    A["Configuration Object"] --> B["DefaultTrainer.__init__()"]
    B --> C["auto_scale_workers()"]
    C --> D["build_model()"]
    C --> E["build_optimizer()"]
    C --> F["build_train_loader()"]
    C --> G["build_lr_scheduler()"]
    
    D --> H["Model Instance"]
    E --> I["Optimizer Instance"]
    F --> J["DataLoader Instance"]
    G --> K["LR Scheduler Instance"]
    
    H --> L["Training Loop"]
    I --> L
    J --> L
    K --> L
```

The trainer uses configuration for:
- Model architecture construction via `build_model(cfg)`
- Optimizer setup through `build_optimizer(cfg, model)`
- Data loading configuration with `build_train_loader(cfg)`
- Learning rate scheduling via `build_lr_scheduler(cfg, optimizer)`
- Automatic batch size scaling with `auto_scale_workers()`

Sources: [detectron2/engine/defaults.py:355-430]()

### Configuration-Driven Component Building

Configuration values drive the construction of all major training components:

| Component | Configuration Section | Builder Function |
|-----------|----------------------|------------------|
| Model | `MODEL.*` | `build_model(cfg)` |
| Optimizer | `SOLVER.*` | `build_optimizer(cfg, model)` |
| LR Scheduler | `SOLVER.*` | `build_lr_scheduler(cfg, optimizer)` |
| Train Loader | `DATASETS.TRAIN`, `DATALOADER.*` | `build_train_loader(cfg)` |
| Test Loader | `DATASETS.TEST`, `DATALOADER.*` | `build_test_loader(cfg, dataset_name)` |

Each builder function extracts relevant configuration parameters and constructs the appropriate objects with type safety and validation.

Sources: [detectron2/engine/defaults.py:541-594]()

### Automatic Configuration Scaling

The `auto_scale_workers` method automatically adjusts configuration parameters for different hardware setups:

```python
@staticmethod
def auto_scale_workers(cfg, num_workers: int):
    # Scale batch size, learning rate, and iteration counts
    # based on number of available workers
    scale = num_workers / cfg.SOLVER.REFERENCE_WORLD_SIZE
    cfg.SOLVER.IMS_PER_BATCH = int(round(cfg.SOLVER.IMS_PER_BATCH * scale))
    cfg.SOLVER.BASE_LR = cfg.SOLVER.BASE_LR * scale
    # ... additional scaling logic
```

This enables configurations designed for specific hardware setups to work correctly on different numbers of GPUs while maintaining equivalent per-GPU batch sizes and learning rates.

Sources: [detectron2/engine/defaults.py:668-737]()

## Configuration Persistence and Debugging

### Configuration Saving and Loading

The configuration system provides comprehensive persistence capabilities:

- **Automatic Saving**: `default_setup` automatically saves the complete configuration to `{OUTPUT_DIR}/config.yaml`
- **Format Support**: Both YAML (CfgNode) and YAML (LazyConfig) output formats supported
- **Syntax Highlighting**: Configuration display includes syntax highlighting when pygments is available

### Configuration Inspection

For debugging and understanding configuration state:

```python
# For CfgNode
print(cfg.dump())  # Pretty-printed YAML format

# For LazyConfig  
from detectron2.config import LazyConfig
print(LazyConfig.to_py(cfg))  # Python syntax format
```

This enables easy inspection of final configuration state after all merging and processing.

Sources: [detectron2/engine/defaults.py:230-240](), [docs/tutorials/lazyconfigs.md:124-131]()

---

# Page: Event Storage and Logging

# Event Storage and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



This page covers Detectron2's event storage and logging system, which collects, stores, and writes training metrics to various outputs. The system consists of `EventStorage` for collecting metrics during training and `EventWriter` implementations for outputting them to files, tensorboard, and console.

For information about how these components integrate with the training loop, see [Trainer and Hooks](#4.1). For configuration options, see [Configuration System](#4.2).

## Overview

The event storage and logging system follows a producer-consumer pattern where `EventStorage` collects metrics during training, and various `EventWriter` implementations consume and output these metrics.

**System Architecture**

```mermaid
graph TD
    A["Training Loop"] --> B["EventStorage"]
    B --> C["put_scalar()"]
    B --> D["put_scalars()"]
    B --> E["put_image()"]
    B --> F["put_histogram()"]
    
    C --> G["HistoryBuffer"]
    D --> G
    
    H["PeriodicWriter Hook"] --> I["JSONWriter.write()"]
    H --> J["TensorboardXWriter.write()"]
    H --> K["CommonMetricPrinter.write()"]
    
    G --> I
    G --> J
    G --> K
    
    I --> L["metrics.json"]
    J --> M["TensorBoard Events"]
    K --> N["Console Output"]
```

**Sources:** [detectron2/utils/events.py:321-558](), [detectron2/engine/hooks.py:157-189]()

## EventStorage

`EventStorage` is the central data structure for storing metrics during training. It maintains a `HistoryBuffer` for each scalar metric and provides context manager semantics for automatic lifecycle management.

**EventStorage Lifecycle**

```mermaid
graph LR
    A["TrainerBase.train()"] --> B["with EventStorage(start_iter)"]
    B --> C["self.storage = EventStorage"]
    C --> D["Training Iterations"]
    D --> E["storage.put_scalar()"]
    D --> F["storage.put_scalars()"]
    E --> G["HistoryBuffer.update()"]
    F --> G
    D --> H["storage.step()"]
    H --> I["storage.iter += 1"]
    B --> J["__exit__: cleanup"]
```

### Core Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `put_scalar(name, value, smoothing_hint=True)` | Stores a single scalar | Adds value to named `HistoryBuffer` |
| `put_scalars(**kwargs)` | Stores multiple scalars | Batch version of `put_scalar` |
| `put_image(img_name, img_tensor)` | Stores an image | For TensorBoard visualization |
| `put_histogram(hist_name, hist_tensor)` | Stores histogram data | For TensorBoard visualization |
| `history(name)` | Returns `HistoryBuffer` | Access historical values |
| `latest()` | Returns `dict[str -> (float, int)]` | Most recent value and iteration |

### Context Manager Usage

The `EventStorage` is used as a context manager in the training loop to ensure proper setup and cleanup:

```python
# From detectron2/engine/train_loop.py:150
with EventStorage(start_iter) as self.storage:
    try:
        self.before_train()
        for self.iter in range(start_iter, max_iter):
            self.before_step()
            self.run_step()
            self.after_step()
```

The context manager pushes itself onto a global stack `_CURRENT_STORAGE_STACK`, allowing components to access it via `get_event_storage()`.

**Sources:** [detectron2/utils/events.py:321-558](), [detectron2/engine/train_loop.py:139-166]()

## EventWriter Implementations

Detectron2 provides three primary `EventWriter` implementations that consume data from `EventStorage` and output it in different formats.

**EventWriter Architecture**

```mermaid
graph TD
    A["EventWriter<br/>(Base Class)"] --> B["write()"]
    A --> C["close()"]
    
    D["JSONWriter"] --> E["write() to JSON file"]
    D --> F["metrics.json"]
    
    G["TensorboardXWriter"] --> H["write() to TensorBoard"]
    G --> I["SummaryWriter"]
    
    J["CommonMetricPrinter"] --> K["write() to console"]
    J --> L["logger.info()"]
    
    D -.implements.-> A
    G -.implements.-> A
    J -.implements.-> A
```

### JSONWriter

`JSONWriter` writes scalars to a JSON file with one JSON object per line (newline-delimited JSON). This format is easy to parse and allows incremental reading.

**Output Format:**
```json
{"iteration": 19, "loss": 1.92, "data_time": 0.008, "lr": 0.007}
{"iteration": 39, "loss": 1.28, "data_time": 0.007, "lr": 0.008}
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `json_file` | `str` | Required | Path to output JSON file |
| `window_size` | `int` | 20 | Window for median smoothing |

The writer tracks `_last_write` to avoid writing duplicate data and applies smoothing based on `smoothing_hint`:

```mermaid
graph LR
    A["storage.latest_with_smoothing_hint()"] --> B{"smoothing_hint?"}
    B -->|True| C["median(window_size)"]
    B -->|False| D["raw value"]
    C --> E["Write to JSON"]
    D --> E
    E --> F["Flush & fsync"]
```

**Sources:** [detectron2/utils/events.py:60-139]()

### TensorboardXWriter

`TensorboardXWriter` writes metrics to TensorBoard-compatible event files using `torch.utils.tensorboard.SummaryWriter`.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `log_dir` | `str` | Required | Directory for TensorBoard events |
| `window_size` | `int` | 20 | Window for median smoothing |
| `**kwargs` | - | - | Additional args for `SummaryWriter` |

The writer uses lazy initialization of the underlying `SummaryWriter` via `@cached_property` to avoid creating files until first write:

```python
# From detectron2/utils/events.py:158-162
@cached_property
def _writer(self):
    from torch.utils.tensorboard import SummaryWriter
    return SummaryWriter(**self._writer_args)
```

It handles three types of data:
- **Scalars**: Written via `add_scalar(k, v, iter)`
- **Images**: Written via `add_image(img_name, img, step_num)`
- **Histograms**: Written via `add_histogram_raw(**params)`

**Sources:** [detectron2/utils/events.py:141-193]()

### CommonMetricPrinter

`CommonMetricPrinter` prints training progress to the console, including losses, metrics, timing, ETA, and memory usage.

**Example Output:**
```
eta: 0:05:30  iter: 100  loss: 1.234  loss_cls: 0.456  lr: 0.001  time: 0.45  data_time: 0.03  max_mem: 2048M
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `max_iter` | `Optional[int]` | `None` | Total iterations for ETA calculation |
| `window_size` | `int` | 20 | Window for smoothing |

The printer computes ETA using historical timing data:

```mermaid
graph TD
    A["storage.history('time')"] --> B["median(1000)"]
    B --> C["eta_seconds = median * remaining_iters"]
    C --> D["format as HH:MM:SS"]
    D --> E["Log to console"]
```

It formats output to include:
- **ETA**: Estimated time to completion
- **Losses**: All metrics with "loss" in the name
- **Metrics**: All metrics with "[metric]" prefix
- **Timing**: Average and last iteration time
- **Data time**: Time spent in data loading
- **Learning rate**: Current LR value
- **Memory**: Max GPU memory allocated

**Sources:** [detectron2/utils/events.py:195-319]()

## Integration with Training System

The event storage and logging system integrates with Detectron2's training infrastructure through hooks and the trainer classes.

**Training Loop Integration**

```mermaid
graph TD
    A["DefaultTrainer.__init__()"] --> B["build_hooks()"]
    B --> C["hooks.IterationTimer()"]
    B --> D["hooks.PeriodicWriter()"]
    
    D --> E["build_writers()"]
    E --> F["default_writers()"]
    
    F --> G["CommonMetricPrinter(max_iter)"]
    F --> H["JSONWriter(output_dir/metrics.json)"]
    F --> I["TensorboardXWriter(output_dir)"]
    
    J["TrainerBase.train()"] --> K["with EventStorage()"]
    K --> L["before_step()"]
    L --> M["storage.iter = trainer.iter"]
    L --> N["run_step()"]
    N --> O["storage.put_scalar()"]
    O --> P["after_step()"]
    P --> Q["PeriodicWriter.after_step()"]
    Q --> R{"(iter+1) % period == 0?"}
    R -->|Yes| S["writer.write()"]
```

### PeriodicWriter Hook

The `PeriodicWriter` hook calls `write()` on all writers periodically and after the last iteration:

```python
# From detectron2/engine/hooks.py:176-181
def after_step(self):
    if (self.trainer.iter + 1) % self._period == 0 or (
        self.trainer.iter == self.trainer.max_iter - 1
    ):
        for writer in self._writers:
            writer.write()
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `writers` | `list[EventWriter]` | Required | List of writer objects |
| `period` | `int` | 20 | Write every N iterations |

### Default Writers

The `default_writers()` function creates the standard set of writers used in `DefaultTrainer`:

```python
# From detectron2/engine/defaults.py:262-281
def default_writers(output_dir: str, max_iter: Optional[int] = None):
    PathManager.mkdirs(output_dir)
    return [
        CommonMetricPrinter(max_iter),
        JSONWriter(os.path.join(output_dir, "metrics.json")),
        TensorboardXWriter(output_dir),
    ]
```

The writers are registered as a hook in `DefaultTrainer.build_hooks()`:

```python
# From detectron2/engine/defaults.py:499
ret.append(hooks.PeriodicWriter(self.build_writers(), period=20))
```

**Sources:** [detectron2/engine/hooks.py:157-189](), [detectron2/engine/defaults.py:262-281](), [detectron2/engine/defaults.py:452-500]()

## Writing Metrics from Training Code

Training code writes metrics to the `EventStorage` using various `put_*` methods. The storage is accessed via `get_event_storage()`.

**Metric Writing in SimpleTrainer**

```mermaid
graph TD
    A["SimpleTrainer.run_step()"] --> B["model(data)"]
    B --> C["loss_dict"]
    C --> D["SimpleTrainer.write_metrics()"]
    
    D --> E["get_event_storage()"]
    E --> F["storage.put_scalar('rank_data_time')"]
    E --> G["comm.gather(metrics_dict)"]
    
    G --> H{"is_main_process()?"}
    H -->|Yes| I["storage.put_scalar('data_time')"]
    H -->|Yes| J["storage.put_scalar('total_loss')"]
    H -->|Yes| K["storage.put_scalars(**metrics_dict)"]
```

### Writing Scalars

The most common pattern is writing loss values and metrics:

```python
# From detectron2/engine/train_loop.py:417-421
storage.put_scalar(
    "{}total_loss".format(prefix), total_losses_reduced, cur_iter=cur_iter
)
if len(metrics_dict) > 1:
    storage.put_scalars(cur_iter=cur_iter, **metrics_dict)
```

### Smoothing Hints

The `smoothing_hint` parameter indicates whether a metric should be smoothed when displayed:

| Use Case | `smoothing_hint` | Reason |
|----------|-----------------|--------|
| Losses | `True` (default) | Noisy, benefit from smoothing |
| Learning rate | `False` | Step function, shouldn't smooth |
| Evaluation metrics | `False` | Computed infrequently, exact values matter |
| ETA | `False` | Computed value, not raw metric |

```python
# From detectron2/engine/hooks.py:358
self.trainer.storage.put_scalar("lr", lr, smoothing_hint=False)
```

### Custom Prefixes

The `name_scope()` context manager adds prefixes to metric names:

```python
with storage.name_scope("my_module"):
    storage.put_scalar("loss", 1.0)  # Stored as "my_module/loss"
```

**Sources:** [detectron2/engine/train_loop.py:376-422](), [detectron2/utils/events.py:356-385](), [detectron2/utils/events.py:534-543]()

## Error Handling and Debugging

The distributed training system includes several safeguards and error reporting mechanisms:

### Process Group Validation
- Ensures local process groups are created before use
- Validates world size divisibility by workers per machine  
- Provides clear error messages for missing initialization

### Synchronization Points
- Barrier after process group initialization prevents race conditions
- Timeout handling for distributed operations
- Graceful fallback to single-process mode when distributed is unavailable

**Sources:** [detectron2/utils/comm.py:12-18](), [detectron2/engine/launch.py:109-112]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [detectron2/config/defaults.py](detectron2/config/defaults.py)
- [detectron2/engine/defaults.py](detectron2/engine/defaults.py)
- [detectron2/engine/hooks.py](detectron2/engine/hooks.py)
- [detectron2/engine/train_loop.py](detectron2/engine/train_loop.py)
- [detectron2/utils/events.py](detectron2/utils/events.py)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/utils/test_tensorboardx.py](tests/utils/test_tensorboardx.py)

</details>



This document describes Detectron2's evaluation framework for computing metrics on validation/test datasets. It covers the `DatasetEvaluator` interface, the `inference_on_dataset` function, integration with the training loop via `EvalHook`, and common evaluators like `COCOEvaluator`.

For information about training workflows and hooks, see [Training System](#4). For visualization of results, see [Visualization](#6).

---

## Overview

The evaluation system in Detectron2 provides a standardized framework for computing metrics during or after training. The system is designed around the `DatasetEvaluator` interface, which defines how to collect predictions and compute final metrics. The framework supports:

- Running inference on entire datasets via `inference_on_dataset`
- Computing standard metrics (AP, AR for COCO, accuracy for classification, etc.)
- Integration with the training loop through `EvalHook`
- Custom evaluator implementation for novel tasks
- Result verification against expected values

The evaluation process is separate from model inference, allowing flexible metric computation without modifying model code.

Sources: [detectron2/engine/defaults.py:32-37](), [detectron2/engine/defaults.py:613-666]()

---

## Core Components

### DatasetEvaluator Interface

The `DatasetEvaluator` class is the base interface that all evaluators must implement. It defines a protocol for processing predictions and computing metrics:

**Required Methods:**
- `reset()`: Called before starting evaluation on a dataset
- `process(inputs, outputs)`: Called for each batch, receives model inputs and outputs
- `evaluate()`: Called after all batches, computes and returns final metrics as a dict

The evaluator accumulates predictions during `process()` calls and performs metric computation in `evaluate()`. This separation allows efficient batched inference without holding all results in memory simultaneously.

Sources: [detectron2/engine/defaults.py:32-34](), [detectron2/engine/defaults.py:629-630]()

### inference_on_dataset Function

The `inference_on_dataset` function orchestrates the evaluation workflow. It takes a model, data loader, and evaluator, then:

1. Resets the evaluator
2. Iterates through the data loader
3. Runs model inference on each batch
4. Passes inputs and outputs to the evaluator's `process()` method
5. Calls `evaluate()` to obtain final metrics
6. Returns the metrics dictionary

This function handles the iteration logic so evaluators only need to implement metric computation.

```mermaid
graph TB
    Start["inference_on_dataset(model, data_loader, evaluator)"]
    Reset["evaluator.reset()"]
    Loop["For each batch in data_loader"]
    Inference["outputs = model(inputs)"]
    Process["evaluator.process(inputs, outputs)"]
    Evaluate["results = evaluator.evaluate()"]
    Return["return results"]
    
    Start --> Reset
    Reset --> Loop
    Loop --> Inference
    Inference --> Process
    Process --> Loop
    Loop --> Evaluate
    Evaluate --> Return
    
    style Start fill:#f9f9f9
    style Evaluate fill:#f9f9f9
    style Return fill:#f9f9f9
```

**Diagram: inference_on_dataset Execution Flow**

Sources: [detectron2/engine/defaults.py:653](), [detectron2/evaluation module reference]()

### Common Evaluators

**COCOEvaluator**

The most commonly used evaluator for object detection, instance segmentation, and keypoint detection tasks on COCO-format datasets. It computes:
- Box AP (Average Precision) at multiple IoU thresholds
- Mask AP for instance segmentation
- Keypoint AP for pose estimation
- AR (Average Recall) metrics

**Other Built-in Evaluators**
- `SemSegEvaluator`: For semantic segmentation (pixel accuracy, mIoU)
- `CityscapesEvaluator`: For Cityscapes-specific metrics
- `PascalVOCEvaluator`: For Pascal VOC detection metrics
- `LVISEvaluator`: For LVIS dataset evaluation
- `COCOPanopticEvaluator`: For panoptic segmentation

Sources: [detectron2/engine/defaults.py:32](), [MODEL_ZOO.md:1-28]()

---

## Evaluation Workflow

### Standard Evaluation Process

```mermaid
graph LR
    subgraph "Setup"
        Config["Config (cfg)"]
        BuildModel["build_model(cfg)"]
        BuildLoader["build_detection_test_loader(cfg, dataset_name)"]
        BuildEval["build_evaluator(cfg, dataset_name)"]
    end
    
    subgraph "Execution"
        InferenceFunc["inference_on_dataset"]
        ModelInfer["Model Inference<br/>(batched)"]
        AccumPreds["Accumulate Predictions<br/>(evaluator.process)"]
        ComputeMetrics["Compute Metrics<br/>(evaluator.evaluate)"]
    end
    
    subgraph "Output"
        ResultDict["Results Dict<br/>{bbox/AP: 0.379, ...}"]
        PrintCSV["print_csv_format"]
        LogMetrics["EventStorage Logging"]
    end
    
    Config --> BuildModel
    Config --> BuildLoader
    Config --> BuildEval
    
    BuildModel --> InferenceFunc
    BuildLoader --> InferenceFunc
    BuildEval --> InferenceFunc
    
    InferenceFunc --> ModelInfer
    ModelInfer --> AccumPreds
    AccumPreds --> ComputeMetrics
    ComputeMetrics --> ResultDict
    
    ResultDict --> PrintCSV
    ResultDict --> LogMetrics
    
    style InferenceFunc fill:#f9f9f9
    style ResultDict fill:#f9f9f9
```

**Diagram: Complete Evaluation Workflow**

The typical evaluation workflow involves:

1. **Configuration**: Specify test dataset(s) in `cfg.DATASETS.TEST`
2. **Build Components**: Create model, test data loader, and evaluator
3. **Run Inference**: Call `inference_on_dataset` which handles the loop
4. **Process Results**: Evaluator computes metrics and returns a dictionary
5. **Report Metrics**: Print or log the results

Sources: [detectron2/engine/defaults.py:613-666](), [detectron2/engine/defaults.py:637-654]()

### DefaultTrainer.test() Method

The `DefaultTrainer.test()` class method provides a convenient wrapper for evaluation:

```python
@classmethod
def test(cls, cfg, model, evaluators=None):
    """
    Evaluate the given model on cfg.DATASETS.TEST.
    
    Args:
        cfg (CfgNode): Configuration
        model (nn.Module): Model with loaded weights
        evaluators (list[DatasetEvaluator] or None): Custom evaluators
        
    Returns:
        dict: Results dictionary with metrics
    """
```

**Behavior:**
- Iterates over each dataset in `cfg.DATASETS.TEST`
- Builds test data loader via `build_test_loader(cfg, dataset_name)`
- Builds evaluator via `build_evaluator(cfg, dataset_name)` if not provided
- Calls `inference_on_dataset(model, data_loader, evaluator)`
- Logs results in CSV format
- Returns OrderedDict of results keyed by dataset name

Sources: [detectron2/engine/defaults.py:613-666]()

### Result Dictionary Format

Evaluation results are returned as a dictionary with metric names as keys:

| Metric Key | Description | Example Value |
|------------|-------------|---------------|
| `bbox/AP` | Box Average Precision | 37.9 |
| `bbox/AP50` | Box AP at IoU=0.50 | 58.2 |
| `bbox/AP75` | Box AP at IoU=0.75 | 41.3 |
| `bbox/APl` | Box AP for large objects | 48.1 |
| `segm/AP` | Mask Average Precision | 35.2 |
| `keypoint/AP` | Keypoint Average Precision | 64.2 |

The exact metrics depend on the evaluator used. COCO evaluators follow the COCO evaluation protocol.

Sources: [MODEL_ZOO.md:76-201](), [detectron2/engine/defaults.py:656-662]()

---

## Integration with Training

### EvalHook

The `EvalHook` integrates evaluation into the training loop. It runs evaluation periodically during training based on `cfg.TEST.EVAL_PERIOD`:

```mermaid
graph TB
    subgraph "Training Loop"
        TrainIter["Training Iteration"]
        CheckPeriod{"(iter + 1) % EVAL_PERIOD == 0<br/>OR<br/>iter == max_iter - 1"}
        ContinueTrain["Continue Training"]
    end
    
    subgraph "EvalHook Execution"
        TestFunc["test_and_save_results()"]
        RunTest["DefaultTrainer.test(cfg, model)"]
        SaveResults["Store in trainer._last_eval_results"]
        PutStorage["Put metrics in EventStorage"]
    end
    
    subgraph "Downstream Hooks"
        BestCheck["BestCheckpointer<br/>(saves best model)"]
        Writers["PeriodicWriter<br/>(logs metrics)"]
    end
    
    TrainIter --> CheckPeriod
    CheckPeriod -->|No| ContinueTrain
    CheckPeriod -->|Yes| TestFunc
    
    TestFunc --> RunTest
    RunTest --> SaveResults
    SaveResults --> PutStorage
    
    PutStorage --> BestCheck
    PutStorage --> Writers
    BestCheck --> ContinueTrain
    Writers --> ContinueTrain
    
    style CheckPeriod fill:#f9f9f9
    style RunTest fill:#f9f9f9
```

**Diagram: EvalHook Integration in Training**

**Configuration:**
- `cfg.TEST.EVAL_PERIOD`: Number of iterations between evaluations (0 disables)
- `cfg.DATASETS.TEST`: List of datasets to evaluate on
- Evaluation runs after the last iteration regardless of period

**Hook Registration in DefaultTrainer:**

The `EvalHook` is registered in `DefaultTrainer.build_hooks()` along with other standard hooks:

```python
def build_hooks(self):
    ret = [
        hooks.IterationTimer(),
        hooks.LRScheduler(),
        hooks.PreciseBN(...),  # if enabled
    ]
    
    if comm.is_main_process():
        ret.append(hooks.PeriodicCheckpointer(...))
    
    def test_and_save_results():
        self._last_eval_results = self.test(self.cfg, self.model)
        return self._last_eval_results
    
    ret.append(hooks.EvalHook(cfg.TEST.EVAL_PERIOD, test_and_save_results))
    
    if comm.is_main_process():
        ret.append(hooks.PeriodicWriter(self.build_writers(), period=20))
    
    return ret
```

Sources: [detectron2/engine/defaults.py:452-500](), [detectron2/engine/defaults.py:488-494](), [detectron2/engine/hooks.py:38]()

### Result Verification

The `verify_results` function checks if evaluation metrics match expected values specified in `cfg.TEST.EXPECTED_RESULTS`:

**Configuration Format:**
```python
cfg.TEST.EXPECTED_RESULTS = [
    ["bbox", "AP", 38.5, 0.2],  # [task, metric, expected_value, tolerance]
    ["segm", "AP", 35.2, 0.2],
]
```

This is useful for:
- Regression testing of model performance
- CI/CD pipelines that verify model quality
- Detecting unexpected performance degradation

The verification runs after training completes if expected results are configured.

Sources: [detectron2/engine/defaults.py:521-526](), [detectron2/config/defaults.py:601-604]()

---

## Custom Evaluators

### Implementing DatasetEvaluator

To create a custom evaluator, subclass `DatasetEvaluator` and implement three methods:

```python
class MyCustomEvaluator(DatasetEvaluator):
    def reset(self):
        """Called before evaluation begins. Initialize state."""
        self._predictions = []
        
    def process(self, inputs, outputs):
        """
        Called for each batch.
        
        Args:
            inputs: List[dict] - model inputs (same format as training)
            outputs: List[dict] - model outputs (instances, scores, etc.)
        """
        for input, output in zip(inputs, outputs):
            # Extract relevant information
            self._predictions.append({
                "image_id": input["image_id"],
                "instances": output["instances"],
            })
    
    def evaluate(self):
        """
        Called after all batches. Compute and return metrics.
        
        Returns:
            dict: Metrics dictionary, e.g. {"my_metric": 0.95}
        """
        # Compute metrics from self._predictions
        metric_value = compute_my_metric(self._predictions)
        return {"my_metric": metric_value}
```

**Key Considerations:**
- `process()` is called with the exact format the model outputs (see [Model Output Format](#3.5))
- Predictions should be accumulated efficiently (avoid excessive memory usage)
- Metrics are computed only once in `evaluate()`, not per-batch
- Return values must be JSON-serializable (primitive types, lists, dicts)

Sources: [detectron2/engine/defaults.py:629-630]()

### Registering with DefaultTrainer

To use a custom evaluator with `DefaultTrainer`, override `build_evaluator()`:

```python
class MyTrainer(DefaultTrainer):
    @classmethod
    def build_evaluator(cls, cfg, dataset_name):
        """
        Create evaluator for the given dataset.
        
        Args:
            cfg: Configuration object
            dataset_name: Name of dataset being evaluated
            
        Returns:
            DatasetEvaluator or None
        """
        if dataset_name == "my_custom_dataset":
            return MyCustomEvaluator(...)
        elif "coco" in dataset_name:
            return COCOEvaluator(dataset_name, cfg, ...)
        else:
            return None
```

This method is called by `DefaultTrainer.test()` for each dataset in `cfg.DATASETS.TEST`.

Sources: [detectron2/engine/defaults.py:596-610](), [detectron2/engine/defaults.py:644-652]()

---

## Evaluation Configuration

### Key Configuration Options

**Dataset Selection:**
- `cfg.DATASETS.TEST`: Tuple of dataset names to evaluate on (e.g., `("coco_2017_val",)`)

**Evaluation Period:**
- `cfg.TEST.EVAL_PERIOD`: Iterations between evaluations during training (0 = disabled, only final eval)

**Expected Results:**
- `cfg.TEST.EXPECTED_RESULTS`: List of [task, metric, value, tolerance] for verification

**Detection-Specific:**
- `cfg.TEST.DETECTIONS_PER_IMAGE`: Maximum detections to return per image (default: 100)
- `cfg.TEST.AUG.ENABLED`: Enable test-time augmentation
- `cfg.TEST.KEYPOINT_OKS_SIGMAS`: Keypoint OKS sigmas for evaluation

**Precise BN:**
- `cfg.TEST.PRECISE_BN.ENABLED`: Recompute BN statistics on eval set before evaluation
- `cfg.TEST.PRECISE_BN.NUM_ITER`: Number of iterations for BN recomputation

Sources: [detectron2/config/defaults.py:598-623]()

### Evaluation-Only Mode

To run evaluation without training:

```python
# Command line
python train_net.py --config-file config.yaml --eval-only MODEL.WEIGHTS /path/to/model.pth

# In code
if args.eval_only:
    model = trainer.build_model(cfg)
    DetectionCheckpointer(model, save_dir=cfg.OUTPUT_DIR).resume_or_load(
        cfg.MODEL.WEIGHTS, resume=args.resume
    )
    res = trainer.test(cfg, model)
    if cfg.TEST.EXPECTED_RESULTS:
        verify_results(cfg, res)
    return res
```

The `--eval-only` flag is handled by `default_argument_parser` and skips the training loop.

Sources: [detectron2/engine/defaults.py:116](), [tools/train_net.py example usage]()

---

## Result Utilities

### print_csv_format

The `print_csv_format` function formats evaluation results as a CSV table for easy viewing:

```python
from detectron2.evaluation import print_csv_format

results = {
    "bbox/AP": 37.9,
    "bbox/AP50": 58.2,
    "bbox/AP75": 41.3,
    "segm/AP": 35.2,
}

print_csv_format(results)
# Output:
# bbox/AP,bbox/AP50,bbox/AP75,segm/AP
# 37.9,58.2,41.3,35.2
```

This is automatically called by `DefaultTrainer.test()` for each dataset.

Sources: [detectron2/engine/defaults.py:35-36](), [detectron2/engine/defaults.py:661-662]()

### EventStorage Integration

During training with `EvalHook`, evaluation metrics are written to `EventStorage` and can be:
- Logged to JSON via `JSONWriter`
- Visualized in TensorBoard via `TensorboardXWriter`  
- Printed to console via `CommonMetricPrinter`
- Accessed programmatically via `trainer.storage.latest()`

Metrics are stored with their iteration number, allowing tracking of validation performance over time.

Sources: [detectron2/engine/defaults.py:488-494](), [detectron2/utils/events.py:321-558]()

---

## Summary

| Component | Purpose | Key Method/Function |
|-----------|---------|---------------------|
| `DatasetEvaluator` | Interface for evaluators | `process()`, `evaluate()` |
| `inference_on_dataset` | Runs model on dataset and computes metrics | Main evaluation function |
| `COCOEvaluator` | COCO-format metric computation | Standard for detection/segmentation |
| `EvalHook` | Periodic evaluation during training | Registered in `build_hooks()` |
| `DefaultTrainer.test()` | High-level evaluation wrapper | Class method for evaluation |
| `build_evaluator()` | Factory for evaluator instances | Override for custom evaluators |

The evaluation system is designed to be modular and extensible. While `COCOEvaluator` handles most standard cases, custom evaluators can be easily integrated by implementing the `DatasetEvaluator` interface and overriding `build_evaluator()` in your trainer.

Sources: [detectron2/engine/defaults.py:32-37](), [detectron2/engine/defaults.py:452-667](), [detectron2/engine/hooks.py:30-42]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/quick_schedules/panoptic_fpn_R_50_training_acc_test.yaml](configs/quick_schedules/panoptic_fpn_R_50_training_acc_test.yaml)
- [demo/demo.py](demo/demo.py)
- [demo/predictor.py](demo/predictor.py)
- [detectron2/utils/colormap.py](detectron2/utils/colormap.py)
- [detectron2/utils/video_visualizer.py](detectron2/utils/video_visualizer.py)
- [detectron2/utils/visualizer.py](detectron2/utils/visualizer.py)
- [tests/test_visualizer.py](tests/test_visualizer.py)

</details>



## Purpose and Scope

This page documents Detectron2's visualization system, which provides tools for rendering detection, segmentation, and other computer vision results on images and videos. The visualization system is designed for high-quality rendering rather than real-time performance, making it suitable for result inspection, demonstration, and publication.

For information about running inference to generate predictions, see [Getting Started](#1.2). For evaluation metrics computation without visualization, see [Evaluation](#5).

## Overview

The visualization system consists of three primary layers:

1. **Low-level rendering** - `Visualizer` class provides primitive drawing functions and high-level wrappers for different prediction types
2. **Video support** - `VideoVisualizer` extends visualization with instance tracking across frames
3. **Demo utilities** - `VisualizationDemo` combines prediction and visualization for easy deployment

```mermaid
graph TB
    subgraph "Input Data"
        Image["Input Image<br/>(numpy array)"]
        Predictions["Model Predictions<br/>(Instances, tensors)"]
        Metadata["MetadataCatalog<br/>(class names, colors)"]
    end
    
    subgraph "Core Visualization"
        Visualizer["Visualizer<br/>detectron2.utils.visualizer"]
        VisImage["VisImage<br/>matplotlib backend"]
        ColorMode["ColorMode enum<br/>IMAGE, SEGMENTATION, IMAGE_BW"]
        GenericMask["GenericMask<br/>polygon/mask conversion"]
    end
    
    subgraph "Video Extensions"
        VideoVisualizer["VideoVisualizer<br/>frame-to-frame tracking"]
        DetectedInstance["_DetectedInstance<br/>instance state"]
    end
    
    subgraph "High-Level API"
        VisualizationDemo["VisualizationDemo<br/>demo.predictor"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Output"
        RenderedImage["Rendered Image<br/>(numpy array)"]
        VideoFrames["Video Frames"]
    end
    
    Image --> Visualizer
    Predictions --> Visualizer
    Metadata --> Visualizer
    
    Visualizer --> VisImage
    Visualizer --> GenericMask
    ColorMode --> Visualizer
    
    Image --> VideoVisualizer
    Predictions --> VideoVisualizer
    VideoVisualizer --> DetectedInstance
    VideoVisualizer --> Visualizer
    
    VisualizationDemo --> DefaultPredictor
    VisualizationDemo --> Visualizer
    VisualizationDemo --> VideoVisualizer
    
    VisImage --> RenderedImage
    VideoVisualizer --> VideoFrames
```

**Sources:** [detectron2/utils/visualizer.py:1-1500](), [detectron2/utils/video_visualizer.py:1-288](), [demo/predictor.py:1-221]()

## Core Classes

### Visualizer

The `Visualizer` class is the main entry point for rendering detection and segmentation results. It maintains a matplotlib figure internally and provides both primitive drawing functions and high-level wrappers.

| Component | Type | Purpose |
|-----------|------|---------|
| `Visualizer` | Class | Main visualization engine for single images |
| `VisImage` | Class | Wrapper around matplotlib figure and canvas |
| `ColorMode` | Enum | Defines visualization color schemes |
| `GenericMask` | Class | Unified mask representation (polygons/binary masks) |
| `_PanopticPrediction` | Class | Processes panoptic segmentation format |

**Key initialization parameters:**

```python
Visualizer(
    img_rgb,              # numpy array (H, W, 3) in [0, 255]
    metadata=None,        # MetadataCatalog with class names, colors
    scale=1.0,           # output image scaling factor
    instance_mode=ColorMode.IMAGE,  # visualization mode
    font_size_scale=1.0  # text size scaling
)
```

**Sources:** [detectron2/utils/visualizer.py:331-386](), [detectron2/utils/visualizer.py:257-329]()

### ColorMode Options

The `ColorMode` enum defines three visualization styles:

| Mode | Value | Description |
|------|-------|-------------|
| `IMAGE` | 0 | Random colors per instance, low opacity overlays |
| `SEGMENTATION` | 1 | Class-consistent colors from metadata, high opacity |
| `IMAGE_BW` | 2 | Grayscale background, colored masks (instance masks only) |

```mermaid
graph LR
    subgraph "ColorMode.IMAGE"
        IMG_IN["Color Image"]
        IMG_MASKS["Random Colors<br/>Alpha=0.5"]
        IMG_OUT["Blended Output"]
        IMG_IN --> IMG_MASKS --> IMG_OUT
    end
    
    subgraph "ColorMode.SEGMENTATION"
        SEG_IN["Color Image"]
        SEG_MASKS["Class Colors<br/>Alpha=0.8"]
        SEG_OUT["High-contrast Output"]
        SEG_IN --> SEG_MASKS --> SEG_OUT
    end
    
    subgraph "ColorMode.IMAGE_BW"
        BW_IN["Grayscale Background"]
        BW_MASKS["Colored Masks<br/>Alpha=0.3"]
        BW_OUT["Focus on Masks"]
        BW_IN --> BW_MASKS --> BW_OUT
    end
```

**Sources:** [detectron2/utils/visualizer.py:36-57](), [detectron2/utils/visualizer.py:413-436]()

## High-Level Drawing Methods

### Drawing Instance Predictions

The `draw_instance_predictions` method handles `Instances` objects containing detection/segmentation results:

```python
output = visualizer.draw_instance_predictions(predictions)
# predictions: Instances with fields:
#   - pred_boxes: Boxes or RotatedBoxes
#   - pred_classes: tensor of class ids
#   - scores: tensor of confidence scores
#   - pred_masks: tensor of binary masks (optional)
#   - pred_keypoints: tensor of keypoints (optional)
```

**Processing flow:**

```mermaid
graph TD
    Input["Instances<br/>pred_boxes, pred_classes, scores, pred_masks"]
    
    ExtractBoxes["Extract Boxes<br/>convert to numpy"]
    ExtractMasks["Convert Masks<br/>wrap in GenericMask"]
    CreateLabels["Create Text Labels<br/>_create_text_labels"]
    DetermineColors["Determine Colors<br/>based on ColorMode"]
    
    CheckBW{"ColorMode<br/>== IMAGE_BW?"}
    GrayscaleConv["Convert to Grayscale<br/>_create_grayscale_image"]
    
    OverlayInstances["overlay_instances<br/>draw masks, boxes, labels"]
    
    Output["VisImage<br/>rendered result"]
    
    Input --> ExtractBoxes
    Input --> ExtractMasks
    Input --> CreateLabels
    Input --> DetermineColors
    
    ExtractBoxes --> CheckBW
    ExtractMasks --> CheckBW
    CreateLabels --> CheckBW
    DetermineColors --> CheckBW
    
    CheckBW -->|Yes| GrayscaleConv
    CheckBW -->|No| OverlayInstances
    GrayscaleConv --> OverlayInstances
    
    OverlayInstances --> Output
```

**Sources:** [detectron2/utils/visualizer.py:387-446]()

### Drawing Semantic Segmentation

The `draw_sem_seg` method renders semantic segmentation maps:

```python
output = visualizer.draw_sem_seg(
    sem_seg,              # (H, W) tensor/array of class labels
    area_threshold=None,  # filter small segments
    alpha=0.8,           # opacity
    draw_text=True,      # show class names
    edge_color=_OFF_WHITE
)
```

The method processes each semantic class separately, rendering masks sorted by area (largest first).

**Sources:** [detectron2/utils/visualizer.py:448-491]()

### Drawing Panoptic Segmentation

The `draw_panoptic_seg` (alias `draw_panoptic_seg_predictions`) method handles panoptic segmentation:

```python
output = visualizer.draw_panoptic_seg(
    panoptic_seg,    # (H, W) tensor of segment ids
    segments_info,   # list[dict] with 'id', 'category_id', 'isthing'
    area_threshold=None,
    alpha=0.7
)
```

The method uses `_PanopticPrediction` to unify different panoptic formats and renders stuff classes first, then thing instances.

**Sources:** [detectron2/utils/visualizer.py:492-557](), [detectron2/utils/visualizer.py:155-228]()

### Drawing Dataset Annotations

The `draw_dataset_dict` method visualizes annotations in Detectron2's dataset format:

```python
output = visualizer.draw_dataset_dict(dic)
# dic: dataset dict with fields:
#   - annotations: list of annotation dicts
#   - sem_seg / sem_seg_file_name: semantic segmentation
#   - pan_seg / pan_seg_file_name: panoptic segmentation
```

This method is useful for visualizing ground truth annotations during dataset inspection.

**Sources:** [detectron2/utils/visualizer.py:558-628]()

## Primitive Drawing Functions

The `Visualizer` class provides low-level drawing primitives that can be used for custom visualizations:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `draw_text` | Render text on image | `text, position, font_size, color, horizontal_alignment, rotation` |
| `draw_box` | Draw bounding box | `box_coord (x0,y0,x1,y1), alpha, edge_color, line_style` |
| `draw_rotated_box_with_label` | Draw oriented box | `rotated_box (cx,cy,w,h,angle), edge_color, label` |
| `draw_circle` | Draw circle marker | `circle_coord (x,y), color, radius` |
| `draw_line` | Draw line segment | `x_data, y_data, color, linestyle, linewidth` |
| `draw_binary_mask` | Draw binary mask | `binary_mask, color, edge_color, text, alpha, area_threshold` |
| `draw_soft_mask` | Draw soft/probabilistic mask | `soft_mask, color, edge_color, text, alpha` |
| `draw_polygon` | Draw polygon outline | `segment (Nx2 array), color, edge_color, alpha` |

**Example primitive usage:**

```python
visualizer = Visualizer(img)
visualizer.draw_box([10, 10, 100, 100], edge_color="red")
visualizer.draw_text("Object", (10, 10), color="green")
output = visualizer.output.get_image()
```

**Sources:** [detectron2/utils/visualizer.py:872-1142]()

## Video Visualization

### VideoVisualizer Class

The `VideoVisualizer` class extends visualization for video sequences by maintaining instance identity across frames through color tracking:

```python
video_visualizer = VideoVisualizer(
    metadata,                    # MetadataCatalog
    instance_mode=ColorMode.IMAGE
)
```

**Key features:**

1. **Instance tracking** - Assigns consistent colors to the same object across frames
2. **TTL mechanism** - Maintains instance state for several frames even if temporarily occluded
3. **Color pool management** - Reuses colors when instances disappear

```mermaid
graph TD
    Frame1["Frame 1<br/>Predictions"]
    Frame2["Frame 2<br/>Predictions"]
    Frame3["Frame 3<br/>Predictions"]
    
    Track1["Track Instances<br/>_assign_colors"]
    Track2["Track Instances<br/>_assign_colors"]
    Track3["Track Instances<br/>_assign_colors"]
    
    State1["_old_instances<br/>store state"]
    State2["_old_instances<br/>update state"]
    State3["_old_instances<br/>update state"]
    
    IOU1["Compute IoU<br/>match instances"]
    IOU2["Compute IoU<br/>match instances"]
    
    Color1["Assign Colors<br/>new=random, matched=preserved"]
    Color2["Assign Colors<br/>new=random, matched=preserved"]
    Color3["Assign Colors<br/>new=random, matched=preserved"]
    
    Frame1 --> Track1
    Track1 --> State1
    Track1 --> Color1
    
    Frame2 --> Track2
    State1 --> IOU1
    Track2 --> IOU1
    IOU1 --> Color2
    Color2 --> State2
    
    Frame3 --> Track3
    State2 --> IOU2
    Track3 --> IOU2
    IOU2 --> Color3
    Color3 --> State3
```

**Instance matching logic:**

1. Compute IoU between current and previous instances (using masks or boxes)
2. Match instances with IoU > threshold (0.5 for masks, 0.6 for boxes)
3. Transfer colors from matched previous instances
4. Assign random colors to new instances
5. Keep unmatched instances in state with decremented TTL

**Sources:** [detectron2/utils/video_visualizer.py:41-288](), [detectron2/utils/video_visualizer.py:211-267]()

### Video Drawing Methods

`VideoVisualizer` provides similar high-level methods adapted for video:

| Method | Purpose | Differences from Visualizer |
|--------|---------|----------------------------|
| `draw_instance_predictions` | Draw instances on video frame | Maintains color consistency across frames |
| `draw_sem_seg` | Draw semantic segmentation | Delegates to base `Visualizer` |
| `draw_panoptic_seg_predictions` | Draw panoptic segmentation | Tracks instance colors |

**Sources:** [detectron2/utils/video_visualizer.py:59-209]()

## VisualizationDemo

The `VisualizationDemo` class provides a high-level interface combining prediction and visualization:

```python
demo = VisualizationDemo(
    cfg,                          # config with model and dataset info
    instance_mode=ColorMode.IMAGE,
    parallel=False                # use AsyncPredictor for speedup
)
```

### Single Image Inference

```python
predictions, vis_output = demo.run_on_image(image)
# Returns:
#   predictions: dict with 'instances', 'sem_seg', or 'panoptic_seg'
#   vis_output: VisImage with rendered result
```

**Processing flow:**

```mermaid
graph LR
    Input["BGR Image<br/>OpenCV format"]
    
    Predict["DefaultPredictor<br/>or AsyncPredictor"]
    
    Convert["Convert to RGB"]
    
    CheckType{"Prediction<br/>Type"}
    
    DrawPanoptic["draw_panoptic_seg_predictions"]
    DrawSemSeg["draw_sem_seg"]
    DrawInstance["draw_instance_predictions"]
    
    Output["predictions dict<br/>VisImage"]
    
    Input --> Predict
    Predict --> Convert
    Convert --> CheckType
    
    CheckType -->|panoptic_seg| DrawPanoptic
    CheckType -->|sem_seg| DrawSemSeg
    CheckType -->|instances| DrawInstance
    
    DrawPanoptic --> Output
    DrawSemSeg --> Output
    DrawInstance --> Output
```

**Sources:** [demo/predictor.py:37-66]()

### Video Processing

```python
for vis_frame in demo.run_on_video(video):
    # vis_frame: BGR numpy array ready for display/writing
    cv2.imshow("window", vis_frame)
```

The video processing uses `VideoVisualizer` for consistent instance coloring and supports both synchronous and parallel (multi-GPU) prediction.

**Sources:** [demo/predictor.py:76-129](), [demo/predictor.py:132-221]()

## GenericMask

The `GenericMask` class provides a unified interface for different mask representations:

**Supported input formats:**

1. **RLE dictionary** - COCO-style run-length encoding
2. **Polygon list** - List of polygons, each as flattened array `[x0,y0,x1,y1,...]`
3. **Binary mask** - Numpy array of shape `(H, W)`

**Lazy conversion:**

```mermaid
graph TD
    Input{"Input Type"}
    
    RLE["RLE Dict<br/>_mask set"]
    Polygon["Polygon List<br/>_polygons set"]
    Binary["Binary Array<br/>_mask set"]
    
    GetMask["mask property<br/>requested"]
    GetPoly["polygons property<br/>requested"]
    
    RLE2Mask["mask_util.decode"]
    Poly2Mask["polygons_to_mask<br/>mask_util.frPyObjects"]
    Mask2Poly["mask_to_polygons<br/>cv2.findContours"]
    
    Input -->|RLE| RLE
    Input -->|list| Polygon
    Input -->|ndarray| Binary
    
    RLE --> GetMask
    Binary --> GetMask
    Polygon --> GetMask
    
    RLE --> GetPoly
    Binary --> GetPoly
    Polygon --> GetPoly
    
    GetMask -->|from RLE| RLE2Mask
    GetMask -->|from polygons| Poly2Mask
    
    GetPoly -->|from mask| Mask2Poly
```

**Key methods:**

- `mask` property: Returns binary mask, converting from polygons if needed
- `polygons` property: Returns polygon list, converting from mask if needed
- `has_holes` property: Detects if mask contains holes
- `area()`: Computes mask area
- `bbox()`: Computes bounding box

**Sources:** [detectron2/utils/visualizer.py:59-153]()

## Usage Patterns

### Basic Instance Visualization

```python
from detectron2.utils.visualizer import Visualizer
from detectron2.data import MetadataCatalog

# Setup
img = cv2.imread("image.jpg")[:, :, ::-1]  # BGR to RGB
metadata = MetadataCatalog.get("coco_2017_train")
visualizer = Visualizer(img, metadata, scale=1.2)

# Draw predictions
instances = model(img)["instances"]
output = visualizer.draw_instance_predictions(instances)

# Get result
result = output.get_image()
# or save directly
output.save("output.png")
```

**Sources:** [tests/test_visualizer.py:115-128]()

### Custom Drawing

```python
visualizer = Visualizer(img, metadata)

# Draw custom annotations
for box, label in zip(boxes, labels):
    visualizer.draw_box(box, edge_color="red")
    visualizer.draw_text(label, (box[0], box[1]), color="white")

for mask in masks:
    visualizer.draw_binary_mask(mask, color="blue", alpha=0.5)

output = visualizer.output.get_image()
```

**Sources:** [detectron2/utils/visualizer.py:629-769]()

### Video Demo

```python
from demo.predictor import VisualizationDemo
from detectron2.config import get_cfg

cfg = get_cfg()
cfg.merge_from_file("config.yaml")
cfg.MODEL.WEIGHTS = "model.pth"

demo = VisualizationDemo(cfg, instance_mode=ColorMode.IMAGE)

video = cv2.VideoCapture("input.mp4")
for vis_frame in demo.run_on_video(video):
    cv2.imshow("Demo", vis_frame)
    if cv2.waitKey(1) == 27:  # ESC
        break
```

**Sources:** [demo/demo.py:138-148]()

### Dataset Annotation Visualization

```python
from detectron2.data import DatasetCatalog

# Get dataset dicts
dataset_dicts = DatasetCatalog.get("my_dataset")

for d in dataset_dicts:
    img = cv2.imread(d["file_name"])[:, :, ::-1]
    visualizer = Visualizer(img, metadata)
    vis = visualizer.draw_dataset_dict(d)
    vis.save(f"vis_{d['image_id']}.png")
```

**Sources:** [detectron2/utils/visualizer.py:558-628](), [tests/test_visualizer.py:39-67]()

## Implementation Details

### Matplotlib Backend

`VisImage` wraps a matplotlib figure with the Agg backend for rendering:

- **Figure setup** - Creates frameless figure with exact pixel dimensions
- **Canvas** - Uses `FigureCanvasAgg` for fast rasterization
- **Image retrieval** - `get_image()` renders to buffer and returns numpy array

**Sources:** [detectron2/utils/visualizer.py:257-329]()

### Text Label Generation

The `_create_text_labels` helper function creates formatted labels:

```python
labels = _create_text_labels(
    classes=[0, 1, 2],           # class indices
    scores=[0.95, 0.87, 0.92],  # confidence scores
    class_names=["person", "car", "dog"],
    is_crowd=[False, False, True]
)
# Returns: ["person 95%", "car 87%", "dog 92%|crowd"]
```

**Sources:** [detectron2/utils/visualizer.py:230-254]()

### Color Assignment

Color selection follows these rules:

1. **COLOR mode=IMAGE**: Random color per instance via `random_color()`
2. **COLOR mode=SEGMENTATION**: Class-consistent colors from `metadata.thing_colors` with optional jittering
3. **Assigned colors**: Caller can provide explicit color list

The `_jitter` method adds small random variations to class colors to distinguish instances.

**Sources:** [detectron2/utils/visualizer.py:413-426](), [detectron2/utils/colormap.py:112-126]()

### Rendering Optimizations

Several heuristics improve visual quality:

| Heuristic | Purpose | Implementation |
|-----------|---------|----------------|
| Area-based sorting | Render large objects first | Sort by box/mask area descending |
| Small object handling | Avoid label occlusion | Move text to side for objects < 1000px² |
| Font size scaling | Readable text | Scale based on object height ratio |
| Edge color enhancement | Visible boundaries | Brighten colors for better contrast |
| Polygon hole detection | Proper mask rendering | Use `cv2.RETR_CCOMP` to detect holes |

**Sources:** [detectron2/utils/visualizer.py:694-762](), [detectron2/utils/visualizer.py:119-136]()

## Command-Line Demo

The `demo/demo.py` script provides a complete command-line interface:

```bash
python demo/demo.py \
  --config-file configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
  --input image1.jpg image2.jpg \
  --output output_dir/ \
  --confidence-threshold 0.5 \
  --opts MODEL.WEIGHTS detectron2://COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl
```

**Supported input modes:**

- `--input`: Image files or glob patterns
- `--video-input`: Video file
- `--webcam`: Live webcam feed

**Sources:** [demo/demo.py:1-195]()

---

# Page: Model Zoo

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_ZOO.md](MODEL_ZOO.md)
- [configs/Detectron1-Comparisons/README.md](configs/Detectron1-Comparisons/README.md)
- [docs/modules/config.rst](docs/modules/config.rst)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/index.rst](docs/tutorials/index.rst)
- [docs/tutorials/lazyconfigs.md](docs/tutorials/lazyconfigs.md)
- [docs/tutorials/models.md](docs/tutorials/models.md)
- [docs/tutorials/training.md](docs/tutorials/training.md)
- [docs/tutorials/write-models.md](docs/tutorials/write-models.md)

</details>



The Detectron2 Model Zoo provides pre-trained models for object detection, instance segmentation, keypoint detection, and panoptic segmentation. These models serve as baselines for research, starting points for transfer learning, and production-ready solutions trained on standard datasets like COCO.

## 1. Overview

The Model Zoo contains models with different meta-architectures (GeneralizedRCNN, RetinaNet, PanopticFPN), backbone networks (ResNet, ResNeXt, RegNet), and training configurations. All models include configuration files, pre-trained weights, and performance metrics.

### Model Zoo Architecture

```mermaid
flowchart TD
    subgraph "detectron2.model_zoo API"
        get_config["get_config()"]
        get_checkpoint_url["get_checkpoint_url()"]
        model_zoo_get_config_file["get_config_file()"]
    end
    
    subgraph "Configuration Systems"
        YamlConfig["YAML Configs<br/>CfgNode"]
        LazyConfig["Python Configs<br/>LazyConfig"]
        DefaultsConfig["config.defaults<br/>Default settings"]
    end
    
    subgraph "Model Building"
        build_model["build_model(cfg)"]
        instantiate["instantiate(cfg.model)"]
        DetectionCheckpointer["DetectionCheckpointer"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Pre-trained Assets"
        ConfigFiles["Config Files<br/>.yaml/.py"]
        ModelWeights["Model Weights<br/>.pkl/.pth"]
        MetricsJson["Performance Metrics<br/>metrics.json"]
    end
    
    get_config --> LazyConfig
    get_config_file --> YamlConfig
    get_checkpoint_url --> ModelWeights
    
    YamlConfig --> build_model
    LazyConfig --> instantiate
    
    build_model --> DetectionCheckpointer
    instantiate --> DetectionCheckpointer
    DetectionCheckpointer --> ModelWeights
    
    YamlConfig --> DefaultPredictor
    ConfigFiles --> YamlConfig
    ConfigFiles --> LazyConfig
```

Sources: [MODEL_ZOO.md:1-75](), [docs/tutorials/models.md:1-32](), [docs/tutorials/lazyconfigs.md:109-137]()
</thinking>

Looking at the source files and existing content, I'll make targeted improvements to better connect the documentation to specific code entities and improve technical precision while maintaining the comprehensive coverage.

<old_str>
### 2.1 YAML Config API

For traditional YAML-based configs, use `detectron2.model_zoo`:

```python
# Access config and weights via model_zoo module
from detectron2.model_zoo import model_zoo
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer

# Get configuration 
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Option 1: Use DefaultPredictor (handles model building and loading)
predictor = DefaultPredictor(cfg)

# Option 2: Manual model building and checkpoint loading
model = build_model(cfg)
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.MODEL.WEIGHTS)
```

### 2.2 LazyConfig API

For Python-based LazyConfigs, use `get_config` and `instantiate`:

```python
from detectron2.model_zoo import get_config
from detectron2.config import LazyConfig, instantiate
from detectron2.checkpoint import DetectionCheckpointer

# Load LazyConfig 
cfg = get_config("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x.py")

# Instantiate model from config
model = instantiate(cfg.model)

# Load weights
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.train.init_checkpoint)
```

Sources: [docs/tutorials/models.md:12-31](), [docs/tutorials/lazyconfigs.md:115-137]()
</old_str>
<new_str>
The Detectron2 Model Zoo provides pre-trained models for object detection, instance segmentation, keypoint detection, and panoptic segmentation. These models serve as baselines for research, starting points for transfer learning, and production-ready solutions trained on standard datasets like COCO.

## 1. Overview

The Model Zoo contains models with different meta-architectures (`GeneralizedRCNN`, `RetinaNet`, `PanopticFPN`), backbone networks (`ResNet`, `ResNeXt`, `RegNet`), and training configurations. All models include configuration files, pre-trained weights, and performance metrics.

### Model Zoo Architecture

```mermaid
flowchart TD
    subgraph "detectron2.model_zoo API"
        get_config["get_config()"]
        get_checkpoint_url["get_checkpoint_url()"]
        get_config_file["get_config_file()"]
    end
    
    subgraph "Configuration Systems"
        YamlConfig["YAML Configs<br/>CfgNode"]
        LazyConfig["Python Configs<br/>LazyConfig"]
        DefaultsConfig["config.defaults<br/>Default settings"]
    end
    
    subgraph "Model Building"
        build_model["build_model(cfg)"]
        instantiate["instantiate(cfg.model)"]
        DetectionCheckpointer["DetectionCheckpointer"]
        DefaultPredictor["DefaultPredictor"]
    end
    
    subgraph "Pre-trained Assets"
        ConfigFiles["Config Files<br/>.yaml/.py"]
        ModelWeights["Model Weights<br/>.pkl/.pth"]
        MetricsJson["Performance Metrics<br/>metrics.json"]
    end
    
    get_config --> LazyConfig
    get_config_file --> YamlConfig
    get_checkpoint_url --> ModelWeights
    
    YamlConfig --> build_model
    LazyConfig --> instantiate
    
    build_model --> DetectionCheckpointer
    instantiate --> DetectionCheckpointer
    DetectionCheckpointer --> ModelWeights
    
    YamlConfig --> DefaultPredictor
    ConfigFiles --> YamlConfig
    ConfigFiles --> LazyConfig
```

Sources: [MODEL_ZOO.md:1-75](), [docs/tutorials/models.md:1-32](), [docs/tutorials/lazyconfigs.md:109-137]()

## 2. Accessing Models

The Model Zoo provides two primary APIs for accessing pre-trained models, corresponding to the two configuration systems:

### 2.1 YAML Config API (`detectron2.model_zoo`)

For YAML-based configs, use functions from `detectron2.model_zoo`:

**API Functions:**
| Function | Returns | Purpose |
|----------|---------|---------|
| `model_zoo.get_config_file(name)` | `str` (path) | Returns local path to config file |
| `model_zoo.get_checkpoint_url(name)` | `str` (URL) | Returns download URL for model weights |

**Usage Example:**
```python
from detectron2.model_zoo import model_zoo
from detectron2.config import get_cfg
from detectron2.engine import DefaultPredictor
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer

# Get configuration file path
config_path = model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Setup config
cfg = get_cfg()
cfg.merge_from_file(config_path)
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Option 1: Use DefaultPredictor (handles model building and loading)
predictor = DefaultPredictor(cfg)

# Option 2: Manual model building and checkpoint loading
model = build_model(cfg)  # build_model defined in detectron2/modeling/meta_arch/build.py
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.MODEL.WEIGHTS)
```

Sources: [MODEL_ZOO.md:9](), [docs/tutorials/models.md:3-31]()

### 2.2 LazyConfig API (`detectron2.model_zoo.get_config`)

For Python-based LazyConfigs, use `get_config` and `instantiate`:

**API Function:**
| Function | Returns | Purpose |
|----------|---------|---------|
| `model_zoo.get_config(name, trained=False)` | `LazyConfig` | Returns config object from `.py` file |

**Usage Example:**
```python
from detectron2.model_zoo import get_config
from detectron2.config import instantiate
from detectron2.checkpoint import DetectionCheckpointer

# Load LazyConfig
cfg = get_config("new_baselines/mask_rcnn_R_50_FPN_100ep_LSJ.py")

# Instantiate model from recursive instantiation dict
# The cfg.model contains {"_target_": "...", ...} structure
model = instantiate(cfg.model)

# Load pre-trained weights
checkpointer = DetectionCheckpointer(model)
checkpointer.load(cfg.train.init_checkpoint)
```

Sources: [docs/tutorials/lazyconfigs.md:109-137](), [docs/tutorials/lazyconfigs.md:46-88]()

### 2.3 Direct Download

All model weights can be downloaded directly from URLs in the model tables. Files are stored in two formats:
- `.pkl` files: Detectron2 native format (includes optimizer state if saved during training)
- `.pth` files: Standard PyTorch checkpoint format

Model file integrity can be verified via MD5 hash prefix included in each filename.

Sources: [MODEL_ZOO.md:24-30](), [MODEL_ZOO.md:26]()

## 3. Model Naming Convention and Architecture

Model Zoo files follow a structured naming convention that encodes architecture information:

**Naming Convention Decoder:**

```
faster_rcnn_R_50_FPN_3x.yaml
│           │    │   │   └─ Training schedule (1x, 3x, 100ep, etc.)
│           │    │   └───── Neck architecture (FPN, C4, DC5)
│           │    └───────── Backbone (R_50, R_101, X_101_32x8d)
│           └────────────── Meta-architecture (faster_rcnn, mask_rcnn, retinanet)
└────────────────────────── Task identifier
```

**Model Component Mapping to Code:**

```mermaid
graph TB
    subgraph "Config Name Components"
        ConfigName["mask_rcnn_R_50_FPN_3x.yaml"]
        MetaArch["mask_rcnn"]
        BackboneName["R_50"]
        NeckName["FPN"]
        Schedule["3x"]
    end
    
    subgraph "Registry Lookups"
        META_ARCH_REG["META_ARCH_REGISTRY"]
        BACKBONE_REG["BACKBONE_REGISTRY"]
    end
    
    subgraph "Instantiated Classes"
        GeneralizedRCNN["GeneralizedRCNN<br/>detectron2.modeling.meta_arch"]
        ResNet["ResNet<br/>detectron2.modeling.backbone.resnet"]
        FPN["FPN<br/>detectron2.modeling.backbone.fpn"]
        StandardROIHeads["StandardROIHeads<br/>detectron2.modeling.roi_heads"]
    end
    
    ConfigName --> MetaArch
    ConfigName --> BackboneName
    ConfigName --> NeckName
    ConfigName --> Schedule
    
    MetaArch --> META_ARCH_REG
    BackboneName --> BACKBONE_REG
    
    META_ARCH_REG --> GeneralizedRCNN
    BACKBONE_REG --> ResNet
    ResNet --> FPN
    GeneralizedRCNN --> StandardROIHeads
```

### 3.1 Meta-Architectures

| Config Name Prefix | Registry Class | Implementation File |
|-------------------|----------------|---------------------|
| `faster_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |
| `mask_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |
| `retinanet_*` | `RetinaNet` | [detectron2/modeling/meta_arch/retinanet.py]() |
| `panoptic_fpn_*` | `PanopticFPN` | [detectron2/modeling/meta_arch/panoptic_fpn.py]() |
| `keypoint_rcnn_*` | `GeneralizedRCNN` | [detectron2/modeling/meta_arch/rcnn.py]() |

### 3.2 Backbone Identifiers

| Config Name | Class | Depth | Implementation |
|-------------|-------|-------|----------------|
| `R_50` | `ResNet` | 50 layers | [detectron2/modeling/backbone/resnet.py]() |
| `R_101` | `ResNet` | 101 layers | [detectron2/modeling/backbone/resnet.py]() |
| `X_101_32x8d` | `ResNet` (ResNeXt variant) | 101 layers, 32×8d groups | [detectron2/modeling/backbone/resnet.py]() |
| `regnetx_4gf_dds` | `RegNet` | RegNetX-4GF | [detectron2/modeling/backbone/regnet.py]() |
| `regnety_4gf_dds` | `RegNet` | RegNetY-4GF | [detectron2/modeling/backbone/regnet.py]() |

### 3.3 Neck Architectures

| Config Suffix | Description | Implementation |
|--------------|-------------|----------------|
| `FPN` | Feature Pyramid Network | [detectron2/modeling/backbone/fpn.py]() |
| `C4` | ResNet C4 backbone only (no FPN) | Built into ResNet via `cfg.MODEL.RESNETS.RES5_DILATION` |
| `DC5` | Dilated C5 (dilations in ResNet conv5) | Built into ResNet via `cfg.MODEL.RESNETS.RES5_DILATION = 2` |

### 3.4 Training Schedules

| Schedule | COCO Epochs | Iterations (90k images) | Notes |
|----------|-------------|------------------------|-------|
| `1x` | ~12 | 90,000 | Quick training for research iteration |
| `3x` | ~37 | 270,000 | Standard schedule, better accuracy |
| `100ep` | 100 | 590,000 | Long schedule with LSJ augmentation |
| `200ep` | 200 | 1,180,000 | Extended schedule with LSJ |
| `400ep` | 400 | 2,360,000 | Maximum schedule with LSJ |

LSJ (Large-Scale Jitter) uses aggressive scale augmentation as described in [Google's Simple Copy-Paste paper](https://arxiv.org/pdf/2012.07177.pdf).

Sources: [MODEL_ZOO.md:14-15](), [MODEL_ZOO.md:37-48](), [MODEL_ZOO.md:440-449](), [configs/COCO-Detection](), [configs/new_baselines]()

## 4. Available Models and Performance

### 4.1 Object Detection Models

#### 4.1.1 Faster R-CNN Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|----------|----------|
| R50-C4 | 1x | 0.551 | 0.102 | 4.8 | 35.7 | 137257644 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_C4_1x/137257644/model_final_721ade.pkl) |
| R50-DC5 | 1x | 0.380 | 0.068 | 5.0 | 37.3 | 137847829 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_DC5_1x/137847829/model_final_51d356.pkl) |
| R50-FPN | 1x | 0.210 | 0.038 | 3.0 | 37.9 | 137257794 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_1x/137257794/model_final_b275ba.pkl) |
| R50-C4 | 3x | 0.543 | 0.104 | 4.8 | 38.4 | 137849393 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_C4_3x/137849393/model_final_f97cb7.pkl) |
| R50-DC5 | 3x | 0.378 | 0.070 | 5.0 | 39.0 | 137849425 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_DC5_3x/137849425/model_final_68d202.pkl) |
| R50-FPN | 3x | 0.209 | 0.038 | 3.0 | 40.2 | 137849458 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_3x/137849458/model_final_280758.pkl) |
| R101-C4 | 3x | 0.619 | 0.139 | 5.9 | 41.1 | 138204752 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_C4_3x/138204752/model_final_298dad.pkl) |
| R101-DC5 | 3x | 0.452 | 0.086 | 6.1 | 40.6 | 138204841 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_DC5_3x/138204841/model_final_3e0943.pkl) |
| R101-FPN | 3x | 0.286 | 0.051 | 4.1 | 42.0 | 137851257 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_101_FPN_3x/137851257/model_final_f6e8b1.pkl) |
| X101-FPN | 3x | 0.638 | 0.098 | 6.7 | 43.0 | 139173657 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_X_101_32x8d_FPN_3x/139173657/model_final_68b088.pkl) |

#### 4.1.2 RetinaNet Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|----------|----------|
| R50-FPN | 1x | 0.205 | 0.041 | 4.1 | 37.4 | 190397773 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_50_FPN_1x/190397773/model_final_bfca0b.pkl) |
| R50-FPN | 3x | 0.205 | 0.041 | 4.1 | 38.7 | 190397829 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_50_FPN_3x/190397829/model_final_5bd44e.pkl) |
| R101-FPN | 3x | 0.291 | 0.054 | 5.2 | 40.4 | 190397697 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/retinanet_R_101_FPN_3x/190397697/model_final_971ab9.pkl) |

Sources: [MODEL_ZOO.md:76-201](), [MODEL_ZOO.md:202-250]()

### 4.2 Instance Segmentation Models

#### 4.2.1 Mask R-CNN Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Mask AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|---------|----------|----------|
| R50-C4 | 1x | 0.584 | 0.110 | 5.2 | 36.8 | 32.2 | 137259246 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_C4_1x/137259246/model_final_9243eb.pkl) |
| R50-DC5 | 1x | 0.471 | 0.076 | 6.5 | 38.3 | 34.2 | 137260150 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_DC5_1x/137260150/model_final_4f86c3.pkl) |
| R50-FPN | 1x | 0.261 | 0.043 | 3.4 | 38.6 | 35.2 | 137260431 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_1x/137260431/model_final_a54504.pkl) |
| R50-C4 | 3x | 0.575 | 0.111 | 5.2 | 39.8 | 34.4 | 137849525 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_C4_3x/137849525/model_final_4ce675.pkl) |
| R50-DC5 | 3x | 0.470 | 0.076 | 6.5 | 40.0 | 35.9 | 137849551 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_DC5_3x/137849551/model_final_84107b.pkl) |
| R50-FPN | 3x | 0.261 | 0.043 | 3.4 | 41.0 | 37.2 | 137849600 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl) |
| R101-C4 | 3x | 0.652 | 0.145 | 6.3 | 42.6 | 36.7 | 138363239 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_C4_3x/138363239/model_final_a2914c.pkl) |
| R101-DC5 | 3x | 0.545 | 0.092 | 7.6 | 41.9 | 37.3 | 138363294 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_DC5_3x/138363294/model_final_0464b7.pkl) |
| R101-FPN | 3x | 0.340 | 0.056 | 4.6 | 42.9 | 38.6 | 138205316 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_R_101_FPN_3x/138205316/model_final_a3ec72.pkl) |
| X101-FPN | 3x | 0.690 | 0.103 | 7.2 | 44.3 | 39.5 | 139653917 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-InstanceSegmentation/mask_rcnn_X_101_32x8d_FPN_3x/139653917/model_final_2d9806.pkl) |

#### 4.2.2 Mask R-CNN with Large-Scale Jitter (LSJ)

These models use large-scale jitter and longer training schedules, resulting in improved performance:

| Name | Epochs | Train time (s/im) | Inference time (s/im) | Box AP | Mask AP | Model ID | Download |
|------|--------|-------------------|----------------------|--------|---------|----------|----------|
| R50-FPN | 100 | 0.376 | 0.069 | 44.6 | 40.3 | 42047764 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_100ep_LSJ/42047764/model_final_bb69de.pkl) |
| R50-FPN | 200 | 0.376 | 0.069 | 46.3 | 41.7 | 42047638 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_200ep_LSJ/42047638/model_final_89a8d3.pkl) |
| R50-FPN | 400 | 0.376 | 0.069 | 47.4 | 42.5 | 42019571 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_50_FPN_400ep_LSJ/42019571/model_final_14d201.pkl) |
| R101-FPN | 100 | 0.518 | 0.073 | 46.4 | 41.6 | 42025812 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_100ep_LSJ/42025812/model_final_4f7b58.pkl) |
| R101-FPN | 200 | 0.518 | 0.073 | 48.0 | 43.1 | 42131867 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_200ep_LSJ/42131867/model_final_0bb7ae.pkl) |
| R101-FPN | 400 | 0.518 | 0.073 | 48.9 | 43.7 | 42073830 | [model](https://dl.fbaipublicfiles.com/detectron2/new_baselines/mask_rcnn_R_101_FPN_400ep_LSJ/42073830/model_final_f96b26.pkl) |

Sources: [MODEL_ZOO.md:307-436](), [MODEL_ZOO.md:440-582]()

### 4.3 Keypoint Detection Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Keypoint AP | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|-------------|----------|----------|
| R50-FPN | 1x | 0.315 | 0.072 | 5.0 | 53.6 | 64.0 | 137261548 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_50_FPN_1x/137261548/model_final_04e291.pkl) |
| R50-FPN | 3x | 0.316 | 0.066 | 5.0 | 55.4 | 65.5 | 137849621 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_50_FPN_3x/137849621/model_final_a6e10b.pkl) |
| R101-FPN | 3x | 0.390 | 0.076 | 6.1 | 56.4 | 66.1 | 138363331 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_R_101_FPN_3x/138363331/model_final_997cc7.pkl) |
| X101-FPN | 3x | 0.738 | 0.121 | 8.7 | 57.3 | 66.0 | 139686956 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-Keypoints/keypoint_rcnn_X_101_32x8d_FPN_3x/139686956/model_final_5ad38f.pkl) |

Sources: [MODEL_ZOO.md:584-647]()

### 4.4 Panoptic Segmentation Models

| Name | Schedule | Train time (s/iter) | Inference time (s/im) | Train mem (GB) | Box AP | Mask AP | PQ | Model ID | Download |
|------|----------|---------------------|----------------------|---------------|--------|---------|-----|----------|----------|
| R50-FPN | 1x | 0.304 | 0.053 | 4.8 | 37.6 | 34.7 | 39.4 | 139514544 | [model](https://dl.fbaipublicfiles.com/detectron2/COCO-PanopticSegmentation/panoptic_fpn_R_50_1x/139514544/model_final_dbfeb4.pkl) |

Sources: [MODEL_ZOO.md:649-679]()

## 5. Using Pre-trained Models

### 5.1 Inference with DefaultPredictor

`DefaultPredictor` provides the simplest interface for running inference with Model Zoo models:

**DefaultPredictor Workflow:**

```mermaid
flowchart LR
    subgraph "DefaultPredictor Initialization"
        cfg["cfg: CfgNode<br/>Configuration"]
        build_model_call["build_model(cfg)"]
        checkpointer["DetectionCheckpointer(model)"]
        model_eval["model.eval()"]
    end
    
    subgraph "Inference Pipeline"
        input_image["Input: numpy array<br/>(H, W, C) BGR"]
        preprocess["Preprocess:<br/>ResizeShortestEdge"]
        aug_input["AugInput: transforms<br/>apply_image()"]
        to_tensor["torch.as_tensor()"]
        model_forward["model(inputs)"]
        outputs["outputs['instances']<br/>Instances object"]
    end
    
    cfg --> build_model_call
    build_model_call --> checkpointer
    checkpointer --> model_eval
    
    input_image --> preprocess
    preprocess --> aug_input
    aug_input --> to_tensor
    to_tensor --> model_forward
    model_forward --> outputs
```

**Code Example:**
```python
from detectron2.engine import DefaultPredictor
from detectron2.config import get_cfg
from detectron2.model_zoo import model_zoo
from detectron2.utils.visualizer import Visualizer
from detectron2.data import MetadataCatalog
import cv2

# Setup configuration
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml")
cfg.MODEL.ROI_HEADS.SCORE_THRESH_TEST = 0.5  # Detection threshold

# Create predictor (loads model automatically)
predictor = DefaultPredictor(cfg)  # defined in detectron2/engine/defaults.py

# Run inference
image = cv2.imread("input.jpg")  # BGR format
outputs = predictor(image)  # Returns {"instances": Instances, ...}

# Access predictions
instances = outputs["instances"]  # Instances object with pred_boxes, scores, pred_classes, pred_masks
print(f"Detected {len(instances)} objects")
print(f"Classes: {instances.pred_classes}")
print(f"Scores: {instances.scores}")

# Visualize
v = Visualizer(image[:, :, ::-1], MetadataCatalog.get(cfg.DATASETS.TRAIN[0]), scale=1.2)
out = v.draw_instance_predictions(instances.to("cpu"))
cv2.imwrite("output.jpg", out.get_image()[:, :, ::-1])
```

Sources: [docs/tutorials/models.md:49-60](), [detectron2/engine/defaults.py]()

### 5.2 Evaluation with inference_on_dataset

Model Zoo models can be evaluated on datasets using the `inference_on_dataset` function with appropriate evaluators:

**Evaluation Code Entity Flow:**

```mermaid
flowchart TD
    subgraph "Core Functions"
        inference_on_dataset["inference_on_dataset()<br/>detectron2.evaluation.evaluator"]
        build_detection_test_loader["build_detection_test_loader()<br/>detectron2.data.build"]
    end
    
    subgraph "Evaluator Implementations"
        DatasetEvaluator["DatasetEvaluator<br/>Abstract base class"]
        COCOEvaluator["COCOEvaluator<br/>detectron2.evaluation.coco_evaluation"]
        LVISEvaluator["LVISEvaluator<br/>detectron2.evaluation.lvis_evaluation"]
        PascalVOCEvaluator["PascalVOCDetectionEvaluator"]
        SemSegEvaluator["SemSegEvaluator"]
    end
    
    subgraph "COCO Metrics Computation"
        process["evaluator.process()<br/>Collect predictions"]
        evaluate["evaluator.evaluate()<br/>Compute metrics"]
        instances_to_coco_json["instances_to_coco_json()<br/>Convert format"]
        COCOeval["pycocotools.cocoeval.COCOeval<br/>Compute AP/AR"]
    end
    
    DatasetEvaluator --> COCOEvaluator
    DatasetEvaluator --> LVISEvaluator
    DatasetEvaluator --> PascalVOCEvaluator
    DatasetEvaluator --> SemSegEvaluator
    
    inference_on_dataset --> process
    process --> evaluate
    evaluate --> instances_to_coco_json
    instances_to_coco_json --> COCOeval
```

**Evaluation Example:**
```python
from detectron2.evaluation import COCOEvaluator, inference_on_dataset
from detectron2.data import build_detection_test_loader
from detectron2.checkpoint import DetectionCheckpointer

# Load model
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))
model = build_model(cfg)
DetectionCheckpointer(model).load(cfg.MODEL.WEIGHTS)
model.eval()

# Create evaluator
evaluator = COCOEvaluator(
    dataset_name="coco_2017_val",
    cfg=cfg,
    distributed=False,
    output_dir="./output/"
)

# Create test loader
val_loader = build_detection_test_loader(cfg, "coco_2017_val")

# Run evaluation
results = inference_on_dataset(model, val_loader, evaluator)
# Returns OrderedDict: {"bbox": {"AP": 40.2, "AP50": 61.8, "AP75": ..., ...}}
```

**Returned Metrics Structure (COCO):**
```python
{
    "bbox": {
        "AP": 40.2,      # Average Precision @ IoU=0.50:0.95
        "AP50": 61.8,    # AP @ IoU=0.50
        "AP75": 43.9,    # AP @ IoU=0.75
        "APs": 24.1,     # AP for small objects
        "APm": 43.8,     # AP for medium objects
        "APl": 51.2      # AP for large objects
    },
    "segm": {...}  # If instance segmentation enabled
}
```

Sources: [MODEL_ZOO.md:20-21](), [detectron2/evaluation/evaluator.py](), [detectron2/evaluation/coco_evaluation.py]()

### 5.3 Fine-tuning on Custom Datasets

Fine-tuning transfers Model Zoo weights to a new task:

**Fine-tuning with DefaultTrainer:**
```python
from detectron2.engine import DefaultTrainer
from detectron2.config import get_cfg
from detectron2.model_zoo import model_zoo

# Configure fine-tuning
cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml"))

# Load pre-trained weights as initialization
cfg.MODEL.WEIGHTS = model_zoo.get_checkpoint_url("COCO-Detection/faster_rcnn_R_50_FPN_3x.yaml")

# Set custom dataset
cfg.DATASETS.TRAIN = ("my_dataset_train",)
cfg.DATASETS.TEST = ("my_dataset_val",)

# Adjust for custom dataset
cfg.DATALOADER.NUM_WORKERS = 2
cfg.SOLVER.IMS_PER_BATCH = 4
cfg.SOLVER.BASE_LR = 0.00025  # Lower LR for fine-tuning
cfg.SOLVER.MAX_ITER = 5000
cfg.SOLVER.STEPS = (3000, 4500)  # LR decay steps
cfg.MODEL.ROI_HEADS.BATCH_SIZE_PER_IMAGE = 128
cfg.MODEL.ROI_HEADS.NUM_CLASSES = my_num_classes  # Must match custom dataset

# Output directory
cfg.OUTPUT_DIR = "./output/fine_tuning"

# Train with DefaultTrainer
trainer = DefaultTrainer(cfg)  # Defined in detectron2/engine/defaults.py
trainer.resume_or_load(resume=False)  # Load weights, don't resume training state
trainer.train()
```

**Key Configuration Parameters for Fine-tuning:**
| Config Key | Purpose | Typical Value |
|------------|---------|---------------|
| `cfg.MODEL.WEIGHTS` | Pre-trained checkpoint path | Model Zoo URL or local path |
| `cfg.MODEL.ROI_HEADS.NUM_CLASSES` | Number of classes in custom dataset | Varies by dataset |
| `cfg.SOLVER.BASE_LR` | Learning rate | `0.00025` (lower than training from scratch) |
| `cfg.SOLVER.MAX_ITER` | Training iterations | Depends on dataset size |
| `cfg.SOLVER.WARMUP_ITERS` | LR warmup iterations | `1000` (stabilize training start) |
| `cfg.TEST.EVAL_PERIOD` | Evaluation frequency | `500` (run validation every N iters) |

Sources: [docs/tutorials/training.md:25-34](), [detectron2/engine/defaults.py](), [detectron2/config/defaults.py]()

## 6. ImageNet Pre-trained Backbones

The Model Zoo also provides backbone models pre-trained on ImageNet classification tasks that can be used as starting points:

| Backbone | Source | Download |
|----------|--------|----------|
| R-50 | MSRA | [R-50.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/MSRA/R-50.pkl) |
| R-101 | MSRA | [R-101.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/MSRA/R-101.pkl) |
| X-101-32x8d | FAIR (Caffe2) | [X-101-32x8d.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/FAIR/X-101-32x8d.pkl) |
| R-50 | torchvision | [R-50.pkl](https://dl.fbaipublicfiles.com/detectron2/ImageNetPretrained/torchvision/R-50.pkl) |
| R-50-GN | Detectron | [R-50-GN.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/47261647/R-50-GN.pkl) |
| R-101-GN | Detectron | [R-101-GN.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/47592356/R-101-GN.pkl) |
| X-152-32x8d-IN5k | Detectron | [X-152-32x8d-IN5k.pkl](https://dl.fbaipublicfiles.com/detectron/ImageNetPretrained/25093814/X-152-32x8d-IN5k.pkl) |

Sources: [MODEL_ZOO.md:50-68]()

## 7. Performance Metrics Explained

### 7.1 Table Column Definitions

| Metric | Unit | Description | Measurement Method |
|--------|------|-------------|-------------------|
| **lr sched** | - | Training schedule identifier | `1x`, `3x`, `100ep`, etc. |
| **train time** | s/iter | Time per training iteration | Averaged across entire training run |
| **inference time** | s/im | Time per image during inference | Measured with `tools/train_net.py --eval-only` |
| **train mem** | GB | Peak GPU memory during training | Max allocated memory on single GPU |
| **box AP** | % | Bounding box Average Precision | COCO eval @ IoU=0.50:0.95 |
| **mask AP** | % | Instance mask Average Precision | COCO eval @ IoU=0.50:0.95 |
| **keypoint AP** | % | Keypoint Average Precision | COCO eval with OKS |
| **PQ** | % | Panoptic Quality | Panoptic segmentation metric |

### 7.2 COCO Evaluation Metrics Details

**Average Precision (AP) Variants:**
- `AP`: Primary metric, averaged over IoU thresholds [0.50:0.95] in 0.05 steps
- `AP50`: AP at IoU=0.50 (more lenient, higher values)
- `AP75`: AP at IoU=0.75 (stricter localization)
- `APs`: AP for small objects (area < 32²)
- `APm`: AP for medium objects (32² < area < 96²)
- `APl`: AP for large objects (area > 96²)

**Average Recall (AR) Variants:**
- `AR@1`: Recall with max 1 detection per image
- `AR@10`: Recall with max 10 detections per image
- `AR@100`: Recall with max 100 detections per image

### 7.3 Training and Evaluation Setup

**Standard Settings (Common to all COCO models):**
- **Training set**: `coco_2017_train` (118,287 images)
- **Validation set**: `coco_2017_val` (5,000 images)
- **Hardware**: 8× NVIDIA V100 GPUs with NVLink
- **Batch size**: Varies by model (specified in config)
- **Evaluation**: Using official COCO API via `pycocotools`

**Important Notes:**
1. Speed measurements are periodically updated with latest PyTorch/CUDA/cuDNN versions
2. Training speed may differ from `metrics.json` files due to version updates
3. Inference speed measured with batch size 1 in detectron2 directly
4. Multi-machine training speeds not provided in tables
5. Production deployment typically faster than listed inference speed due to optimizations

Sources: [MODEL_ZOO.md:13-28](), [MODEL_ZOO.md:29-31](), [MODEL_ZOO.md:16-24]()

## 8. License

All models available for download through the Model Zoo are licensed under the [Creative Commons Attribution-ShareAlike 3.0 license](https://creativecommons.org/licenses/by-sa/3.0/).

Sources: [MODEL_ZOO.md:71-74]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/export/README.md](detectron2/export/README.md)
- [detectron2/export/__init__.py](detectron2/export/__init__.py)
- [detectron2/export/c10.py](detectron2/export/c10.py)
- [detectron2/export/caffe2_export.py](detectron2/export/caffe2_export.py)
- [detectron2/export/caffe2_inference.py](detectron2/export/caffe2_inference.py)
- [detectron2/export/caffe2_modeling.py](detectron2/export/caffe2_modeling.py)
- [detectron2/export/caffe2_patch.py](detectron2/export/caffe2_patch.py)
- [detectron2/export/flatten.py](detectron2/export/flatten.py)
- [detectron2/export/shared.py](detectron2/export/shared.py)
- [detectron2/structures/image_list.py](detectron2/structures/image_list.py)
- [detectron2/utils/develop.py](detectron2/utils/develop.py)
- [detectron2/utils/testing.py](detectron2/utils/testing.py)
- [detectron2/utils/torch_version_utils.py](detectron2/utils/torch_version_utils.py)
- [tests/structures/test_imagelist.py](tests/structures/test_imagelist.py)
- [tests/test_export_torchscript.py](tests/test_export_torchscript.py)
- [tools/deploy/export_model.py](tools/deploy/export_model.py)

</details>



This page provides comprehensive documentation for deploying Detectron2 models in production environments. It covers the different export methods, formats, and runtimes supported by Detectron2, along with their requirements, limitations, and usage examples. For information about training models, see [Training System](#4), and for model evaluation, see [Evaluation](#5).

## Overview of Deployment Options

Detectron2 models need to be exported to deployable formats for production environments. The export process transforms a Python model into a serialized format that can be loaded and executed without Detectron2 dependencies.

### Deployment Architecture and Code Entity Mapping

```mermaid
graph TD
    subgraph "Export Classes and Functions"
        TracingAdapter["TracingAdapter<br/>(flatten.py)"]
        scripting_with_instances["scripting_with_instances<br/>(torchscript.py)"]
        Caffe2Tracer["Caffe2Tracer<br/>(api.py)"]
        dump_torchscript_IR["dump_torchscript_IR<br/>(torchscript.py)"]
    end

    subgraph "Output Formats"
        torch_jit_TracedModule["torch.jit.TracedModule"]
        torch_jit_ScriptModule["torch.jit.ScriptModule"]
        Caffe2Model["Caffe2Model<br/>(api.py)"]
        onnx_ModelProto["onnx.ModelProto"]
    end

    subgraph "Runtime Execution"
        torch_jit_load["torch.jit.load()"]
        ProtobufDetectionModel["ProtobufDetectionModel<br/>(caffe2_inference.py)"]
        onnxruntime["ONNX Runtime"]
    end

    TracingAdapter --> torch_jit_TracedModule
    scripting_with_instances --> torch_jit_ScriptModule
    Caffe2Tracer --> Caffe2Model
    Caffe2Tracer --> onnx_ModelProto
    Caffe2Tracer --> torch_jit_TracedModule

    torch_jit_TracedModule --> torch_jit_load
    torch_jit_ScriptModule --> torch_jit_load
    Caffe2Model --> ProtobufDetectionModel
    onnx_ModelProto --> onnxruntime
```

### Export Method Implementation Flow

```mermaid
flowchart TD
    subgraph "Core Export Pipeline"
        build_model["build_model(cfg)"]
        DetectionCheckpointer["DetectionCheckpointer.resume_or_load()"]
        get_sample_inputs["get_sample_inputs()"]
        
        subgraph "Tracing Path"
            TracingAdapter_init["TracingAdapter.__init__()"]
            torch_jit_trace["torch.jit.trace()"]
        end
        
        subgraph "Scripting Path"
            scripting_fields["Define Instance fields"]
            scripting_with_instances_call["scripting_with_instances()"]
        end
        
        subgraph "Caffe2 Path"
            Caffe2Tracer_init["Caffe2Tracer.__init__()"]
            export_caffe2["export_caffe2()"]
            export_onnx["export_onnx()"]
        end
        
        torch_jit_save["torch.jit.save()"]
    end

    build_model --> DetectionCheckpointer
    DetectionCheckpointer --> get_sample_inputs
    
    get_sample_inputs --> TracingAdapter_init
    TracingAdapter_init --> torch_jit_trace
    torch_jit_trace --> torch_jit_save
    
    get_sample_inputs --> scripting_fields
    scripting_fields --> scripting_with_instances_call
    scripting_with_instances_call --> torch_jit_save
    
    get_sample_inputs --> Caffe2Tracer_init
    Caffe2Tracer_init --> export_caffe2
    Caffe2Tracer_init --> export_onnx
```

Sources: [detectron2/export/__init__.py:1-31](), [detectron2/export/flatten.py:186-318](), [detectron2/export/api.py:22-107](), [tools/deploy/export_model.py:179-243]()

## Export Methods

Detectron2 provides three export methods implemented through specific classes and functions:

| Export Method | Implementation | Key Functions | Batch Support | Meta Architectures | Dependencies |
|---------------|----------------|---------------|---------------|-------------------|--------------|
| **Tracing** | `TracingAdapter` + `torch.jit.trace` | `TracingAdapter.__init__()`, `flatten_to_tuple()` | Fixed batch size | `GeneralizedRCNN`, `RetinaNet`, PointRend, Cascade R-CNN | PyTorch, torchvision |
| **Scripting** | `scripting_with_instances()` | `scripting_with_instances()`, `patch_builtin_len()` | Dynamic batch size | `GeneralizedRCNN`, `RetinaNet` | PyTorch, torchvision |
| **Caffe2 Tracing** | `Caffe2Tracer` | `Caffe2Tracer.export_caffe2()`, `export_onnx_model()` | No batch inference | `GeneralizedRCNN`, `RetinaNet`, `PanopticFPN` | Caffe2 ops |

### Implementation Classes

```mermaid
classDiagram
    class TracingAdapter {
        +model: nn.Module
        +flattened_inputs: Tuple[torch.Tensor]
        +inputs_schema: Schema
        +outputs_schema: Schema
        +__init__(model, inputs, inference_func)
        +forward(*args)
    }
    
    class Caffe2Tracer {
        +traceable_model: Caffe2MetaArch
        +inputs: tuple
        +traceable_inputs: tuple
        +__init__(cfg, model, inputs)
        +export_caffe2(): Caffe2Model
        +export_onnx(): onnx.ModelProto
        +export_torchscript(): torch.jit.TracedModule
    }
    
    class Caffe2Model {
        +_predict_net: caffe2_pb2.NetDef
        +_init_net: caffe2_pb2.NetDef
        +save_protobuf(output_dir)
        +__call__(inputs)
    }
    
    TracingAdapter --> Schema : uses
    Caffe2Tracer --> Caffe2Model : creates
    
    note for TracingAdapter "detectron2/export/flatten.py"
    note for Caffe2Tracer "detectron2/export/api.py"
    note for Caffe2Model "detectron2/export/api.py"
```

Sources: [detectron2/export/flatten.py:186-318](), [detectron2/export/api.py:22-107](), [detectron2/export/torchscript.py](), [docs/tutorials/deployment.md:19-52]()

### Feature Support Matrix

Each export method has different capabilities and constraints:

```mermaid
graph TD
    subgraph "Feature Support"
        direction TB
        DynamicResolution["Dynamic Input Resolution"]
        BatchInference["Batch Inference"]
        CustomExtensions["Custom Extensions"]
        CPUDeployment["CPU Deployment"]
        GPUDeployment["GPU Deployment"]
        PostProcessing["Includes Post-Processing"]
    end

    subgraph "Export Methods"
        direction TB
        Tracing["Tracing"]
        Scripting["Scripting"]
        Caffe2Tracing["Caffe2 Tracing (Deprecated)"]
    end

    Tracing --> DynamicResolution
    Scripting --> DynamicResolution
    Caffe2Tracing --> DynamicResolution

    Scripting --> BatchInference
    
    Tracing --> CustomExtensions
    Scripting --> CustomExtensions
    
    Tracing --> CPUDeployment
    Scripting --> CPUDeployment
    Caffe2Tracing --> CPUDeployment
    
    Tracing --> GPUDeployment
    Scripting --> GPUDeployment
    Caffe2Tracing --> GPUDeployment
    
    Tracing -.-> |"Partial"| PostProcessing
    Scripting -.-> |"Partial"| PostProcessing
    Caffe2Tracing -.- |"No"| PostProcessing

    style Caffe2Tracing fill:#f9f9f9,stroke:#666,stroke-width:2px,stroke-dasharray: 5 5
```

Sources: [docs/tutorials/deployment.md:19-52](https://github.com/facebookresearch/detectron2)

## TorchScript Export with Tracing or Scripting

TorchScript is the recommended approach for deploying Detectron2 models. It supports both tracing and scripting methods, with the output model being loadable in both Python and C++ without Detectron2 dependencies.

### Export Process Flow

```mermaid
flowchart TD
    subgraph "TorchScript Export Process"
        direction TB
        Start["Start Export Process"]
        BuildModel["Build Model"]
        LoadWeights["Load Weights"]
        PrepareInputs["Prepare Sample Inputs"]
        
        subgraph "Tracing Method"
            CreateAdapter["Create TracingAdapter"]
            Trace["torch.jit.trace"]
            SaveTracedModel["Save Traced Model"]
        end
        
        subgraph "Scripting Method"
            DefineFields["Define Instance Fields"]
            Script["scripting_with_instances"]
            SaveScriptedModel["Save Scripted Model"]
        end
        
        FinalModel["Deployable TorchScript Model"]
    end
    
    Start --> BuildModel
    BuildModel --> LoadWeights
    LoadWeights --> PrepareInputs
    
    PrepareInputs --> CreateAdapter
    CreateAdapter --> Trace
    Trace --> SaveTracedModel
    SaveTracedModel --> FinalModel
    
    PrepareInputs --> DefineFields
    DefineFields --> Script
    Script --> SaveScriptedModel
    SaveScriptedModel --> FinalModel
```

Sources: [tools/deploy/export_model.py:62-104](https://github.com/facebookresearch/detectron2), [tools/deploy/export_model.py:108-151](https://github.com/facebookresearch/detectron2), [detectron2/export/torchscript.py](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:186-318](https://github.com/facebookresearch/detectron2)

### TracingAdapter Implementation

`TracingAdapter` class in `detectron2/export/flatten.py` converts models with complex input/output structures into forms compatible with `torch.jit.trace`.

#### Schema System for Data Flattening

```mermaid
classDiagram
    class TracingAdapter {
        +model: nn.Module
        +flattened_inputs: Tuple[torch.Tensor]
        +inputs_schema: Schema
        +outputs_schema: Schema
        +__init__(model, inputs, inference_func, allow_non_tensor)
        +forward(*args): Tuple[torch.Tensor]
    }
    
    class Schema {
        <<dataclass>>
        +flatten(obj): Tuple[tuple, Schema]
        +__call__(values): Any
    }
    
    class InstancesSchema {
        +__call__(values): Instances
        +flatten(obj): Tuple[tuple, InstancesSchema]
    }
    
    class TensorWrapSchema {
        +class_name: str
        +__call__(values): Union[Boxes, ROIMasks]
        +flatten(obj): Tuple[tuple, TensorWrapSchema]
    }
    
    class DictSchema {
        +keys: List[str]
        +schemas: List[Schema]
        +sizes: List[int]
    }
    
    class ListSchema {
        +schemas: List[Schema]
        +sizes: List[int]
    }
    
    Schema <|-- InstancesSchema
    Schema <|-- TensorWrapSchema
    Schema <|-- DictSchema
    Schema <|-- ListSchema
    TracingAdapter --> Schema : uses
    
    note for TracingAdapter "flatten.py:186-318"
    note for InstancesSchema "flatten.py:123-137"
    note for TensorWrapSchema "flatten.py:140-154"
```

#### Flatten to Tuple Function Implementation

The `flatten_to_tuple()` function maps complex objects to tensors:

```mermaid
flowchart TD
    flatten_to_tuple["flatten_to_tuple(obj)"]
    
    subgraph "Type Detection"
        check_str["isinstance(obj, (str, bytes))"]
        check_list["isinstance(obj, list)"]
        check_tuple["isinstance(obj, tuple)"]
        check_dict["isinstance(obj, collections.abc.Mapping)"]
        check_instances["isinstance(obj, Instances)"]
        check_tensor_wrap["isinstance(obj, (Boxes, ROIMasks))"]
    end
    
    subgraph "Schema Assignment"
        IdentitySchema["IdentitySchema.flatten()"]
        ListSchema_flatten["ListSchema.flatten()"]
        TupleSchema["TupleSchema.flatten()"]
        DictSchema_flatten["DictSchema.flatten()"]
        InstancesSchema_flatten["InstancesSchema.flatten()"]
        TensorWrapSchema_flatten["TensorWrapSchema.flatten()"]
    end
    
    flatten_to_tuple --> check_str
    check_str -->|Yes| IdentitySchema
    check_str -->|No| check_list
    check_list -->|Yes| ListSchema_flatten
    check_list -->|No| check_tuple
    check_tuple -->|Yes| TupleSchema
    check_tuple -->|No| check_dict
    check_dict -->|Yes| DictSchema_flatten
    check_dict -->|No| check_instances
    check_instances -->|Yes| InstancesSchema_flatten
    check_instances -->|No| check_tensor_wrap
    check_tensor_wrap -->|Yes| TensorWrapSchema_flatten
    check_tensor_wrap -->|No| IdentitySchema
```

Sources: [detectron2/export/flatten.py:14-184](), [detectron2/export/flatten.py:186-318](), [tests/test_export_torchscript.py:287-338]()

### Usage Examples with Specific APIs

#### Tracing Export with TracingAdapter

```python
# tools/deploy/export_model.py:108-151
from detectron2.export import TracingAdapter
from detectron2.modeling.postprocessing import detector_postprocess
import torch

# Build model
model = build_model(cfg)
model.eval()

# For GeneralizedRCNN models
def inference_func(model, inputs):
    # Use do_postprocess=False to return ROI masks
    return model.inference(inputs, do_postprocess=False)[0]

# Create TracingAdapter
traceable_model = TracingAdapter(model, inputs, inference_func)

# Trace with torch.jit.trace
ts_model = torch.jit.trace(traceable_model, (image,))
torch.jit.save(ts_model, "model.ts")

# The model outputs require schema conversion
outputs = traceable_model.outputs_schema(ts_model(input["image"]))
```

#### Scripting Export with scripting_with_instances

```python
# tests/test_export_torchscript.py:42-97
from detectron2.export import scripting_with_instances
from detectron2.structures import Boxes
from torch import Tensor

# Define Instance fields mapping
fields = {
    "proposal_boxes": Boxes,
    "objectness_logits": Tensor,
    "pred_boxes": Boxes,
    "scores": Tensor,
    "pred_classes": Tensor,
    "pred_masks": Tensor,
}

# Script the model with instance field definitions
script_model = scripting_with_instances(model, fields)
torch.jit.save(script_model, "model.ts")

# Usage in production
script_model = torch.jit.load("model.ts")
outputs = script_model.inference(inputs, do_postprocess=False)
```

#### Caffe2 Export with Caffe2Tracer

```python
# tools/deploy/export_model.py:40-59
from detectron2.export import Caffe2Tracer

# Initialize tracer
tracer = Caffe2Tracer(cfg, model, inputs)

# Export to different formats
caffe2_model = tracer.export_caffe2()
onnx_model = tracer.export_onnx()
ts_model = tracer.export_torchscript()

# Save Caffe2 protobuf
caffe2_model.save_protobuf(output_dir)
caffe2_model.save_graph(os.path.join(output_dir, "model.svg"), inputs=inputs)

# Use the model
results = caffe2_model(inputs)  # Returns detectron2 format
```

Sources: [tools/deploy/export_model.py:108-151](), [tests/test_export_torchscript.py:42-97](), [tools/deploy/export_model.py:40-59](), [detectron2/export/__init__.py:5-6]()

## Caffe2 Export (Deprecated)

The Caffe2 export method is being deprecated but is still available. It converts parts of the model to Caffe2 operators and then exports to Caffe2, TorchScript, or ONNX format.

### Caffe2 Export Implementation

The Caffe2 export system consists of several key classes that convert PyTorch models to Caffe2 format.

#### Caffe2Tracer and Model Classes

```mermaid
classDiagram
    class Caffe2Tracer {
        +traceable_model: Caffe2MetaArch
        +inputs: tuple
        +traceable_inputs: tuple
        +__init__(cfg: CfgNode, model: nn.Module, inputs)
        +export_caffe2(): Caffe2Model
        +export_onnx(): onnx.ModelProto
        +export_torchscript(): torch.jit.TracedModule
    }
    
    class Caffe2Model {
        +_predict_net: caffe2_pb2.NetDef
        +_init_net: caffe2_pb2.NetDef
        +_predictor: ProtobufDetectionModel
        +save_protobuf(output_dir)
        +save_graph(output_file, inputs)
        +load_protobuf(dir): Caffe2Model
        +__call__(inputs): List[Dict]
    }
    
    class ProtobufDetectionModel {
        +protobuf_model: ProtobufModel
        +size_divisibility: int
        +device: str
        +_convert_outputs: Callable
        +forward(batched_inputs)
    }
    
    class ProtobufModel {
        +ws_name: str
        +net: core.Net
        +_input_blobs: List[str]
        +forward(inputs): Tuple[torch.Tensor]
    }
    
    Caffe2Tracer --> Caffe2Model : creates
    Caffe2Model --> ProtobufDetectionModel : uses
    ProtobufDetectionModel --> ProtobufModel : contains
    
    note for Caffe2Tracer "api.py:22-108"
    note for Caffe2Model "api.py:110-230"
    note for ProtobufDetectionModel "caffe2_inference.py:125-161"
    note for ProtobufModel "caffe2_inference.py:17-123"
```

#### Meta Architecture Conversion Classes

```mermaid
classDiagram
    class Caffe2MetaArch {
        <<abstract>>
        +_wrapped_model: nn.Module
        +tensor_mode: bool
        +get_caffe2_inputs(batched_inputs): tuple
        +encode_additional_info(predict_net, init_net)
        +forward(inputs): tuple
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class Caffe2GeneralizedRCNN {
        +roi_heads_patcher: ROIHeadsPatcher
        +forward(inputs): tuple
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class Caffe2RetinaNet {
        +forward(inputs): tuple
        +_encode_anchor_generator_cfg(predict_net)
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class ROIHeadsPatcher {
        +heads: ROIHeads
        +use_heatmap_max_keypoint: bool
        +patch_roi_heads(tensor_mode)
        +mock_roi_heads(tensor_mode)
    }
    
    Caffe2MetaArch <|-- Caffe2GeneralizedRCNN
    Caffe2MetaArch <|-- Caffe2RetinaNet
    Caffe2GeneralizedRCNN --> ROIHeadsPatcher : uses
    
    note for Caffe2MetaArch "caffe2_modeling.py:135-243"
    note for Caffe2GeneralizedRCNN "caffe2_modeling.py:245-287"
    note for Caffe2RetinaNet "caffe2_modeling.py:290-414"
    note for ROIHeadsPatcher "caffe2_patch.py:117-189"
```

#### META_ARCH_CAFFE2_EXPORT_TYPE_MAP

The export system uses a registry to map meta architectures to their Caffe2 equivalents:

```python
META_ARCH_CAFFE2_EXPORT_TYPE_MAP = {
    "GeneralizedRCNN": Caffe2GeneralizedRCNN,
    "RetinaNet": Caffe2RetinaNet,
}
```

Sources: [detectron2/export/api.py:22-108](), [detectron2/export/caffe2_modeling.py:135-243](), [detectron2/export/caffe2_modeling.py:245-287](), [detectron2/export/caffe2_modeling.py:417-420](), [detectron2/export/caffe2_inference.py:17-161](), [detectron2/export/caffe2_patch.py:117-189]()

### Export Process Flow

```mermaid
flowchart TD
    subgraph "Caffe2 Export Process"
        direction TB
        Start["Start Export Process"]
        BuildModel["Build Model"]
        LoadWeights["Load Weights"]
        PrepareInputs["Prepare Sample Inputs"]
        CreateTracer["Create Caffe2Tracer"]
        
        subgraph "Export Options"
            ExportCaffe2["export_caffe2()"]
            ExportONNX["export_onnx()"]
            ExportTS["export_torchscript()"]
        end
        
        SaveModel["Save Model"]
        FinalModel["Deployable Model"]
    end
    
    Start --> BuildModel
    BuildModel --> LoadWeights
    LoadWeights --> PrepareInputs
    PrepareInputs --> CreateTracer
    CreateTracer --> ExportCaffe2
    CreateTracer --> ExportONNX
    CreateTracer --> ExportTS
    ExportCaffe2 --> SaveModel
    ExportONNX --> SaveModel
    ExportTS --> SaveModel
    SaveModel --> FinalModel
```

Sources: [detectron2/export/api.py:22-107](https://github.com/facebookresearch/detectron2), [tools/deploy/export_model.py:40-59](https://github.com/facebookresearch/detectron2)

### Caffe2 Export Implementation Details

#### Export Process with ONNX Intermediate Format

```mermaid
flowchart TD
    subgraph "Caffe2 Export Pipeline"
        Caffe2Tracer_init["Caffe2Tracer.__init__()"]
        META_ARCH_MAP["META_ARCH_CAFFE2_EXPORT_TYPE_MAP lookup"]
        create_traceable["Create traceable model (Caffe2GeneralizedRCNN/Caffe2RetinaNet)"]
        get_caffe2_inputs["get_caffe2_inputs()"]
        
        subgraph "ONNX Conversion"
            export_onnx_model["export_onnx_model()"]
            onnx_graph_to_caffe2["Caffe2Backend.onnx_graph_to_caffe2_net()"]
        end
        
        subgraph "Optimization"
            fuse_alias_placeholder["fuse_alias_placeholder()"]
            remove_reshape_for_fc["remove_reshape_for_fc()"]
            group_norm_replace["group_norm_replace_aten_with_caffe2()"]
        end
        
        encode_additional_info["encode_additional_info()"]
        Caffe2Model_create["Caffe2Model(predict_net, init_net)"]
    end
    
    Caffe2Tracer_init --> META_ARCH_MAP
    META_ARCH_MAP --> create_traceable
    create_traceable --> get_caffe2_inputs
    get_caffe2_inputs --> export_onnx_model
    export_onnx_model --> onnx_graph_to_caffe2
    onnx_graph_to_caffe2 --> fuse_alias_placeholder
    fuse_alias_placeholder --> remove_reshape_for_fc
    remove_reshape_for_fc --> group_norm_replace
    group_norm_replace --> encode_additional_info
    encode_additional_info --> Caffe2Model_create
```

#### Caffe2 Compatible Classes

The system uses Caffe2-compatible implementations in `detectron2/export/c10.py`:

```python
# Key Caffe2 compatible components
class Caffe2RPN(Caffe2Compatible, rpn.RPN)
class Caffe2ROIPooler(Caffe2Compatible, poolers.ROIPooler)
class Caffe2FastRCNNOutputsInference
class Caffe2MaskRCNNInference  
class Caffe2KeypointRCNNInference
```

#### Usage Example with Full Pipeline

```python
# Based on tools/deploy/export_model.py and detectron2/export/api.py
from detectron2.export import Caffe2Tracer
import onnx

tracer = Caffe2Tracer(cfg, model, inputs)

# Method 1: Export to Caffe2 protobuf
caffe2_model = tracer.export_caffe2()
caffe2_model.save_protobuf("output_dir")  # Saves model.pb, model_init.pb, model.pbtxt

# Method 2: Export to ONNX
onnx_model = tracer.export_onnx()
onnx.save(onnx_model, "model.onnx")

# Method 3: Export to TorchScript via Caffe2 tracing
ts_model = tracer.export_torchscript()
torch.jit.save(ts_model, "model.ts")
```

Sources: [detectron2/export/api.py:22-107](), [detectron2/export/caffe2_export.py:125-169](), [detectron2/export/caffe2_modeling.py:417-420](), [detectron2/export/c10.py:172-289]()

## Using Exported Models

### Python Inference with TorchScript Models

```python
import torch

# Load the model
model = torch.jit.load("model.ts")

# Prepare input
image = prepare_image()  # returns a tensor of shape CHW
inputs = {"image": image, "height": image.shape[1], "width": image.shape[2]}

# Run inference
with torch.no_grad():
    outputs = model([inputs])
    
# Post-process outputs
# The structure depends on how the model was exported
```

### C++ Inference with TorchScript Models

```cpp
#include <torch/script.h>

int main() {
    // Load the model
    torch::jit::script::Module model = torch::jit::load("model.ts");
    
    // Prepare input tensor
    torch::Tensor image = /* load your image as a tensor */;
    
    // Create a vector of inputs
    std::vector<torch::jit::IValue> inputs;
    inputs.push_back(image);
    
    // Run inference
    auto outputs = model.forward(inputs).toTuple();
    
    // Process outputs
    // ...
    
    return 0;
}
```

### Python Inference with Caffe2 Models

```python
from detectron2.export import Caffe2Model

# Load the model
model = Caffe2Model.load_protobuf("output_dir")

# Prepare input
inputs = [{"image": image}]

# Run inference
outputs = model(inputs)

# Outputs are in Detectron2's format (list of Instances objects)
```

Sources: [docs/tutorials/deployment.md:126-132](https://github.com/facebookresearch/detectron2), [detectron2/export/api.py:110-230](https://github.com/facebookresearch/detectron2), [detectron2/export/caffe2_inference.py:125-161](https://github.com/facebookresearch/detectron2)

## C++ Deployment with Caffe2

For Caffe2 models, a C++ deployment example is provided with Detectron2:

```mermaid
flowchart TD
    subgraph "C++ Deployment Architecture"
        direction TB
        Init["Initialize Caffe2"]
        Load["Load Protobuf Files"]
        CreateWorkspace["Create Workspace"]
        PreprocessInput["Preprocess Input"]
        RunNetOnce["Run Net Once"]
        FetchOutputs["Fetch Outputs"]
        PostProcess["Post-process Outputs"]
    end

    Input["Input Image"] --> PreprocessInput
    Init --> Load
    Load --> CreateWorkspace
    CreateWorkspace --> PreprocessInput
    PreprocessInput --> RunNetOnce
    RunNetOnce --> FetchOutputs
    FetchOutputs --> PostProcess
    PostProcess --> Result["Detection Results"]
```

Sources: [docs/tutorials/deployment.md:112-125](https://github.com/facebookresearch/detectron2)

## Important Considerations

1. **Post-processing**: The exported models may not include post-processing operations. You might need to implement them separately.

2. **Input Format**: 
   - For TorchScript models, the input format depends on how the model was exported.
   - For Caffe2 models, inputs need a special format described in the documentation.

3. **Dynamic Resolution**: All export methods support dynamic input resolution, but tracing requires fixed batch size.

4. **Custom Extensions**: If your model contains custom extensions, verify they are supported by the chosen export method.

5. **Caffe2 Deployment**: The exported Caffe2 model does not contain post-processing steps. You'll need to implement these yourself.

Sources: [docs/tutorials/deployment.md:120-132](https://github.com/facebookresearch/detectron2)

## Command-Line Export Tool

The `tools/deploy/export_model.py` script provides a complete export interface:

### Command Line Arguments

```bash
python tools/deploy/export_model.py \
    --config-file CONFIG_FILE \
    --output OUTPUT_DIR \
    --format {caffe2,onnx,torchscript} \
    --export-method {caffe2_tracing,tracing,scripting} \
    [--sample-image IMAGE_FILE] \
    [--run-eval] \
    [--opts CONFIG_OVERRIDES]
```

### Export Function Implementations

```mermaid
flowchart TD
    main["main()"]
    setup_cfg["setup_cfg(args)"]
    build_model_call["build_model(cfg)"]
    DetectionCheckpointer_load["DetectionCheckpointer(torch_model).resume_or_load()"]
    
    subgraph "Export Method Dispatch"
        export_caffe2_tracing["export_caffe2_tracing(cfg, torch_model, inputs)"]
        export_scripting["export_scripting(torch_model)"]
        export_tracing["export_tracing(torch_model, inputs)"]
    end
    
    subgraph "Implementation Functions"
        Caffe2Tracer_export["Caffe2Tracer.export_caffe2()"]
        scripting_with_instances_call["scripting_with_instances()"]
        TracingAdapter_trace["TracingAdapter + torch.jit.trace()"]
    end
    
    main --> setup_cfg
    setup_cfg --> build_model_call
    build_model_call --> DetectionCheckpointer_load
    
    DetectionCheckpointer_load --> export_caffe2_tracing
    DetectionCheckpointer_load --> export_scripting
    DetectionCheckpointer_load --> export_tracing
    
    export_caffe2_tracing --> Caffe2Tracer_export
    export_scripting --> scripting_with_instances_call
    export_tracing --> TracingAdapter_trace
```

### Sample Input Generation

The `get_sample_inputs()` function in `tools/deploy/export_model.py:154-176` handles input preparation:

```python
def get_sample_inputs(args):
    if args.sample_image is None:
        # Get from dataset
        data_loader = build_detection_test_loader(cfg, cfg.DATASETS.TEST[0])
        first_batch = next(iter(data_loader))
        return first_batch
    else:
        # Process single image
        original_image = detection_utils.read_image(args.sample_image, format=cfg.INPUT.FORMAT)
        # Apply same preprocessing as DefaultPredictor
        aug = T.ResizeShortestEdge([cfg.INPUT.MIN_SIZE_TEST, cfg.INPUT.MIN_SIZE_TEST], cfg.INPUT.MAX_SIZE_TEST)
        image = aug.get_transform(original_image).apply_image(original_image)
        return [{"image": torch.as_tensor(image.astype("float32").transpose(2, 0, 1)), 
                 "height": height, "width": width}]
```

Sources: [tools/deploy/export_model.py:179-243](), [tools/deploy/export_model.py:154-176](), [tools/deploy/export_model.py:40-104]()

## Troubleshooting

Common issues when exporting models:

1. **Unsupported Operations**: Some custom operations may not be supported in the target format. Consider replacing them with standard operations.

2. **Input Shape Issues**: Tracing is sensitive to input shapes. Make sure to use representative inputs for tracing.

3. **Dynamic Control Flow**: Models with control flow that depends on input values might not trace correctly. Consider using scripting instead.

4. **Device Placement**: Ensure inputs and models are on the same device (CPU/GPU) during export.

5. **Post-processing Differences**: The exported model might produce outputs in a different format than the original model. Make sure your post-processing logic handles this correctly.

Sources: [tests/test_export_torchscript.py:36-39](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:246-278](https://github.com/facebookresearch/detectron2)

## Related Tools and Utilities

- **dump_torchscript_IR**: Utility to dump the TorchScript IR for debugging.
- **flatten_to_tuple**: Function to flatten complex objects to tuples for tracing.
- **TracingAdapter**: Class to adapt a model for tracing by handling input/output format conversion.
- **Caffe2Tracer**: Class for tracing models to Caffe2 format.
- **Caffe2Model**: Class to wrap Caffe2 models with a PyTorch-like interface.

Sources: [detectron2/export/__init__.py:1-31](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:158-184](https://github.com/facebookresearch/detectron2)

---

# Page: TorchScript Export

# TorchScript Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/export/README.md](detectron2/export/README.md)
- [detectron2/export/__init__.py](detectron2/export/__init__.py)
- [detectron2/export/flatten.py](detectron2/export/flatten.py)
- [detectron2/structures/image_list.py](detectron2/structures/image_list.py)
- [detectron2/utils/develop.py](detectron2/utils/develop.py)
- [detectron2/utils/testing.py](detectron2/utils/testing.py)
- [detectron2/utils/torch_version_utils.py](detectron2/utils/torch_version_utils.py)
- [tests/structures/test_imagelist.py](tests/structures/test_imagelist.py)
- [tests/test_export_torchscript.py](tests/test_export_torchscript.py)
- [tools/deploy/export_model.py](tools/deploy/export_model.py)

</details>



## Purpose and Scope

This document explains how to export Detectron2 models to TorchScript format for deployment. TorchScript enables models to run independently of Python, supporting deployment in C++ environments via LibTorch or on mobile platforms. This page covers the two export approaches (scripting and tracing), the schema system for handling complex data structures, and utilities for debugging exported models.

For exporting to Caffe2 format, see [Caffe2 Export](#8.2). For ONNX export, see [ONNX Export](#8.3).

## Export Approaches Overview

Detectron2 supports two methods for TorchScript export, each addressing different challenges when converting models that use rich input/output structures (e.g., `Instances`, `Boxes`) to TorchScript's tensor-only interface.

**System Architecture**

```mermaid
graph TB
    subgraph "PyTorch Model"
        Model["Detectron2 Model<br/>(GeneralizedRCNN, RetinaNet)"]
        RichIO["Rich I/O Structures<br/>(Instances, Boxes, dicts)"]
    end
    
    subgraph "Scripting Path"
        ScriptFunc["scripting_with_instances()"]
        FieldsSpec["Fields Specification<br/>(dict mapping field names to types)"]
        ScriptedModel["Scripted Model<br/>(torch.jit.ScriptModule)"]
    end
    
    subgraph "Tracing Path"
        TracingAdapter["TracingAdapter"]
        FlattenOp["flatten_to_tuple()"]
        SchemaSystem["Schema System<br/>(ListSchema, InstancesSchema, etc.)"]
        TracedModel["Traced Model<br/>(torch.jit.ScriptModule)"]
    end
    
    subgraph "Deployment"
        LibTorch["LibTorch (C++)"]
        Mobile["TorchScript Mobile"]
        SavedModel[".pt / .pth file"]
    end
    
    Model --> ScriptFunc
    RichIO --> ScriptFunc
    FieldsSpec --> ScriptFunc
    ScriptFunc --> ScriptedModel
    
    Model --> TracingAdapter
    RichIO --> FlattenOp
    TracingAdapter --> FlattenOp
    FlattenOp --> SchemaSystem
    SchemaSystem --> TracingAdapter
    TracingAdapter --> TracedModel
    
    ScriptedModel --> SavedModel
    TracedModel --> SavedModel
    SavedModel --> LibTorch
    SavedModel --> Mobile
```

**Sources:** [detectron2/export/__init__.py:1-30](), [tools/deploy/export_model.py:62-104](), [detectron2/export/flatten.py:186-331]()

## Scripting Export

The scripting approach uses `torch.jit.script` to compile models. This method analyzes Python source code and converts it to TorchScript's intermediate representation without executing the model.

### Key Function: `scripting_with_instances`

The `scripting_with_instances` function is the primary interface for scripting Detectron2 models. It handles the conversion of models that use `Instances` objects:

```mermaid
graph LR
    Input["Model + Fields<br/>Specification"]
    ScriptFunc["scripting_with_instances()"]
    Patching["patch_builtin_len()"]
    Scripting["torch.jit.script()"]
    Output["ScriptModule"]
    
    Input --> ScriptFunc
    ScriptFunc --> Patching
    Patching --> Scripting
    Scripting --> Output
```

**Sources:** [detectron2/export/torchscript.py]() (referenced in [detectron2/export/__init__.py:6]()), [tests/test_export_torchscript.py:42-97]()

### Fields Specification

The `fields` parameter defines the expected structure of `Instances` objects by mapping field names to their types:

| Field Name | Type | Purpose |
|------------|------|---------|
| `proposal_boxes` | `Boxes` | Region proposals |
| `objectness_logits` | `Tensor` | Objectness scores |
| `pred_boxes` | `Boxes` | Predicted bounding boxes |
| `scores` | `Tensor` | Detection confidence scores |
| `pred_classes` | `Tensor` | Predicted class labels |
| `pred_masks` | `Tensor` | Instance segmentation masks |
| `pred_keypoints` | `Tensor` | Keypoint coordinates |
| `pred_keypoint_heatmaps` | `Tensor` | Keypoint heatmaps |

**Sources:** [tests/test_export_torchscript.py:57-64](), [tests/test_export_torchscript.py:81-85](), [tools/deploy/export_model.py:65-74]()

### Example Usage

```python
# Define expected fields in Instances objects
fields = {
    "proposal_boxes": Boxes,
    "objectness_logits": Tensor,
    "pred_boxes": Boxes,
    "scores": Tensor,
    "pred_classes": Tensor,
    "pred_masks": Tensor,
}

# Script the model
script_model = scripting_with_instances(model, fields)

# Save and reload
torch.jit.save(script_model, "model.pt")
loaded_model = torch.jit.load("model.pt")
```

**Sources:** [tests/test_export_torchscript.py:53-76](), [tools/deploy/export_model.py:99-102]()

### Limitations

- Cannot save/load scripted models across processes in some PyTorch versions ([pytorch/pytorch#46944](https://github.com/pytorch/pytorch/issues/46944))
- Requires models to be compatible with TorchScript's Python subset
- May need manual patching for certain operations (e.g., `patch_builtin_len()`)

**Sources:** [tests/test_export_torchscript.py:95-96](), [detectron2/export/flatten.py:280]()

## Tracing Export

The tracing approach uses `torch.jit.trace` to record operations during model execution. Unlike scripting, tracing executes the model with example inputs and records the sequence of operations.

### TracingAdapter Architecture

The `TracingAdapter` class is the core component that makes Detectron2 models traceable:

```mermaid
graph TB
    subgraph "Input Processing"
        RichInputs["Rich Inputs<br/>(dicts, Instances)"]
        FlattenInput["flatten_to_tuple()"]
        FlatInputs["Flattened Inputs<br/>(tuple of tensors)"]
        InputSchema["inputs_schema<br/>(Schema object)"]
    end
    
    subgraph "TracingAdapter"
        Adapter["TracingAdapter.forward()"]
        UnflattenIn["inputs_schema(args)"]
        ModelCall["inference_func(model, inputs)"]
        FlattenOut["flatten_to_tuple(outputs)"]
        OutputSchema["outputs_schema<br/>(Schema object)"]
    end
    
    subgraph "Output Processing"
        FlatOutputs["Flattened Outputs<br/>(tuple of tensors)"]
        UnflattenOut["outputs_schema(outputs)"]
        RichOutputs["Rich Outputs<br/>(Instances, dicts)"]
    end
    
    RichInputs --> FlattenInput
    FlattenInput --> FlatInputs
    FlattenInput --> InputSchema
    
    FlatInputs --> Adapter
    InputSchema --> UnflattenIn
    UnflattenIn --> ModelCall
    ModelCall --> FlattenOut
    FlattenOut --> FlatOutputs
    FlattenOut --> OutputSchema
    
    FlatOutputs --> UnflattenOut
    OutputSchema --> UnflattenOut
    UnflattenOut --> RichOutputs
```

**Sources:** [detectron2/export/flatten.py:186-331]()

### TracingAdapter Class

The `TracingAdapter` wraps a model to handle input/output flattening:

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `nn.Module` | The wrapped Detectron2 model |
| `flattened_inputs` | `Tuple[Tensor]` | Flattened version of inputs |
| `inputs_schema` | `Schema` | Schema to rebuild inputs from tensors |
| `outputs_schema` | `Schema` | Schema to rebuild outputs from tensors |
| `inference_func` | `Callable` | Custom function to call the model |
| `allow_non_tensor` | `bool` | Allow non-tensor objects in inputs/outputs |

**Sources:** [detectron2/export/flatten.py:210-223](), [detectron2/export/flatten.py:225-278]()

### Tracing Workflow

```mermaid
graph TD
    Start["Create TracingAdapter"]
    Example["Provide Example Inputs"]
    Flatten["Inputs Flattened Automatically"]
    Trace["torch.jit.trace(adapter, inputs)"]
    Save["Save Traced Model"]
    Load["Load in Deployment"]
    Reconstruct["Use outputs_schema to<br/>reconstruct rich outputs"]
    
    Start --> Example
    Example --> Flatten
    Flatten --> Trace
    Trace --> Save
    Save --> Load
    Load --> Reconstruct
```

**Sources:** [tests/test_export_torchscript.py:100-201](), [tools/deploy/export_model.py:108-151]()

### Example Usage

```python
# Define inference function
def inference_func(model, image):
    inputs = [{"image": image}]
    return model.inference(inputs, do_postprocess=False)[0]

# Create adapter
wrapper = TracingAdapter(model, inputs, inference_func)

# Trace the model
traced_model = torch.jit.trace(wrapper, wrapper.flattened_inputs)

# Save
torch.jit.save(traced_model, "model.pt")

# In deployment: convert flattened outputs back
flattened_outputs = traced_model(*inputs)
outputs = wrapper.outputs_schema(flattened_outputs)
```

**Sources:** [tests/test_export_torchscript.py:102-119](), [tools/deploy/export_model.py:108-134]()

### Batch Inference Support

Tracing supports models that process batches of images with different sizes:

```python
# Trace with smaller images
trace_inputs = tuple(
    nn.functional.interpolate(image, scale_factor=0.5)
    for _ in range(batch_size)
)
traced_model = torch.jit.trace(wrapper, trace_inputs)

# Can use with different sizes
different_sized_inputs = [{"image": img1}, {"image": img2}]
outputs = model.inference(different_sized_inputs, do_postprocess=False)
```

**Sources:** [tests/test_export_torchscript.py:173-178](), [tests/test_export_torchscript.py:203-210]()

## Schema System

The schema system enables flattening of complex Detectron2 data structures into tuples of tensors and rebuilding them from flattened outputs.

### Schema Hierarchy

```mermaid
graph TB
    Schema["Schema<br/>(base class)"]
    
    IdentitySchema["IdentitySchema<br/>(pass-through)"]
    ListSchema["ListSchema<br/>(list → tuple)"]
    TupleSchema["TupleSchema<br/>(tuple → tuple)"]
    DictSchema["DictSchema<br/>(dict → tuple)"]
    InstancesSchema["InstancesSchema<br/>(Instances → tuple)"]
    TensorWrapSchema["TensorWrapSchema<br/>(Boxes/ROIMasks → tensor)"]
    
    Schema --> IdentitySchema
    Schema --> ListSchema
    Schema --> TupleSchema
    ListSchema --> TupleSchema
    ListSchema --> DictSchema
    DictSchema --> InstancesSchema
    Schema --> TensorWrapSchema
    
    IdentitySchema -.handles.-> Primitives["str, bytes, Tensor"]
    ListSchema -.handles.-> List["list"]
    TupleSchema -.handles.-> Tuple["tuple"]
    DictSchema -.handles.-> Dict["dict"]
    InstancesSchema -.handles.-> Instances["Instances"]
    TensorWrapSchema -.handles.-> Wrappers["Boxes, ROIMasks"]
```

**Sources:** [detectron2/export/flatten.py:14-184]()

### Schema Classes

| Schema Class | Purpose | Input Type | Flattened Output |
|--------------|---------|------------|------------------|
| `IdentitySchema` | Pass-through for primitives | `str`, `bytes`, `Tensor` | Single element tuple |
| `ListSchema` | Flatten list elements | `list` | Concatenated tuples + metadata |
| `TupleSchema` | Flatten tuple elements | `tuple` | Concatenated tuples + metadata |
| `DictSchema` | Flatten dict values (sorted keys) | `dict` | Concatenated tuples + keys |
| `InstancesSchema` | Flatten Instances fields | `Instances` | Fields as tuples + image_size |
| `TensorWrapSchema` | Unwrap tensor containers | `Boxes`, `ROIMasks` | Underlying tensor |

**Sources:** [detectron2/export/flatten.py:95-154]()

### Flatten and Rebuild Process

```mermaid
graph LR
    subgraph "Flattening"
        Object["Complex Object<br/>(Instances with Boxes, masks)"]
        FlattenFunc["flatten_to_tuple()"]
        Tuple["Tuple of Tensors"]
        Schema["Schema Object"]
    end
    
    subgraph "Rebuilding"
        TupleIn["Tuple of Tensors"]
        SchemaCall["schema(tuple)"]
        ObjectOut["Reconstructed Object<br/>(Instances with Boxes, masks)"]
    end
    
    Object --> FlattenFunc
    FlattenFunc --> Tuple
    FlattenFunc --> Schema
    
    TupleIn --> SchemaCall
    Schema --> SchemaCall
    SchemaCall --> ObjectOut
```

**Sources:** [detectron2/export/flatten.py:158-184](), [detectron2/export/flatten.py:40-41]()

### Instances Flattening Example

The `InstancesSchema` handles `Instances` objects by flattening their fields:

```python
# Original Instances object
instances = Instances(
    image_size=(800, 1200),
    pred_boxes=Boxes(tensor([[10, 20, 30, 40]])),
    scores=torch.tensor([0.9]),
    pred_classes=torch.tensor([1])
)

# After flattening
flattened, schema = flatten_to_tuple(instances)
# flattened = (
#   tensor([[10, 20, 30, 40]]),  # from pred_boxes
#   tensor([1]),                   # pred_classes
#   tensor([0.9]),                 # scores
#   tensor([800, 1200])            # image_size
# )

# Rebuilding
reconstructed = schema(flattened)
# reconstructed is equivalent to original instances
```

**Sources:** [detectron2/export/flatten.py:124-137](), [tests/test_export_torchscript.py:308-320]()

### Schema Serialization

Schemas are dataclasses that can be serialized to YAML/JSON for documentation and verification:

```python
from detectron2.config.instantiate import dump_dataclass

schema_dict = dump_dataclass(schema)
# Can be serialized to YAML/JSON for inspection
```

**Sources:** [tests/test_export_torchscript.py:299-306]()

## Device Casting and Portability

Traced models must not contain hardcoded device references to ensure portability across different hardware.

### Device-Agnostic Tracing

```mermaid
graph TD
    Model["Model on Device A"]
    Trace["Trace Model"]
    Check["Check for Hardcoded Devices"]
    Save["Save Model"]
    LoadB["Load on Device B"]
    Cast["model.to(device_B)"]
    Run["Run Inference"]
    
    Model --> Trace
    Trace --> Check
    Check -->|Pass| Save
    Check -->|Fail| Error["Error: Hardcoded Device"]
    Save --> LoadB
    LoadB --> Cast
    Cast --> Run
```

**Sources:** [tests/test_export_torchscript.py:139-189]()

### Testing Device Portability

The test suite validates that traced models can be moved between devices:

```python
# Test that model can be cast to different devices
testing_devices = ["cpu", "cuda:0", "cuda:1"]

for device in testing_devices:
    with torch.no_grad():
        outputs = inference_func(model.to(device), *inputs)
        traced_outputs = wrapper.outputs_schema(
            traced_model.to(device)(*inputs)
        )
    assert_instances_allclose(outputs, traced_outputs)
```

**Sources:** [tests/test_export_torchscript.py:151-200]()

### ImageList Tracing Compatibility

The `ImageList` structure is specially designed to support tracing without hardcoded sizes:

```python
# During tracing, image_sizes becomes List[Tensor] instead of List[Tuple[int, int]]
if torch.jit.is_tracing():
    image_sizes = image_sizes_tensor  # Use tensor version
```

**Sources:** [detectron2/structures/image_list.py:105-109](), [tests/structures/test_imagelist.py:11-42]()

## Command-Line Export Tool

The `export_model.py` script provides a convenient interface for exporting models:

### Export Methods

| Method | Description | Output |
|--------|-------------|--------|
| `caffe2_tracing` | Export via Caffe2 backend (deprecated) | `.pb` files |
| `scripting` | Use `scripting_with_instances` | `.ts` file |
| `tracing` | Use `TracingAdapter` | `.ts` or `.onnx` file |

**Sources:** [tools/deploy/export_model.py:182-193]()

### Usage Examples

```bash
# Export using tracing (default)
python tools/deploy/export_model.py \
    --config-file configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
    --output ./output \
    --format torchscript \
    --export-method tracing

# Export using scripting
python tools/deploy/export_model.py \
    --config-file configs/COCO-Detection/retinanet_R_50_FPN_3x.yaml \
    --output ./output \
    --format torchscript \
    --export-method scripting

# Run evaluation on exported model
python tools/deploy/export_model.py \
    --config-file configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
    --output ./output \
    --format torchscript \
    --export-method tracing \
    --run-eval
```

**Sources:** [tools/deploy/export_model.py:179-241]()

### Export Functions

```mermaid
graph TD
    Main["main()"]
    SetupCfg["setup_cfg()"]
    BuildModel["build_model()"]
    GetInputs["get_sample_inputs()"]
    
    ExportMethod{Export Method?}
    Caffe2["export_caffe2_tracing()"]
    Scripting["export_scripting()"]
    Tracing["export_tracing()"]
    
    RunEval{Run Eval?}
    Evaluate["inference_on_dataset()"]
    Done["Done"]
    
    Main --> SetupCfg
    SetupCfg --> BuildModel
    BuildModel --> GetInputs
    GetInputs --> ExportMethod
    
    ExportMethod -->|caffe2_tracing| Caffe2
    ExportMethod -->|scripting| Scripting
    ExportMethod -->|tracing| Tracing
    
    Caffe2 --> RunEval
    Scripting --> RunEval
    Tracing --> RunEval
    
    RunEval -->|Yes| Evaluate
    RunEval -->|No| Done
    Evaluate --> Done
```

**Sources:** [tools/deploy/export_model.py:179-241]()

## Debugging and Inspection

### TorchScript IR Dumping

The `dump_torchscript_IR` function exports intermediate representations for debugging:

```python
from detectron2.export import dump_torchscript_IR

# Dump IR to directory
dump_torchscript_IR(traced_model, "./output")

# Creates files:
# - model_ts_code.txt: Python-like TorchScript code
# - model_ts_IR.txt: Low-level IR
# - model_ts_IR_inlined.txt: Inlined IR
# - model.txt: Model structure
```

**Sources:** [tools/deploy/export_model.py:59](), [tools/deploy/export_model.py:129](), [tests/test_export_torchscript.py:249-285]()

### Script Model Reload Testing

The `reload_script_model` utility saves and reloads a model to catch serialization issues:

```python
from detectron2.utils.testing import reload_script_model

# Test save/load cycle
script_model = scripting_with_instances(model, fields)
reloaded_model = reload_script_model(script_model)

# Verify outputs match
outputs_original = script_model(inputs)
outputs_reloaded = reloaded_model(inputs)
```

**Sources:** [detectron2/utils/testing.py:142-150](), [tests/test_export_torchscript.py:66]()

### Converting Scripted Instances

The `convert_scripted_instances` utility converts scripted `Instances` back to regular `Instances` for testing:

```python
from detectron2.utils.testing import convert_scripted_instances

# Convert scripted output to regular Instances
scripted_output = script_model(inputs)
regular_instances = convert_scripted_instances(scripted_output)

# Can now use regular Instances API
boxes = regular_instances.pred_boxes
scores = regular_instances.scores
```

**Sources:** [detectron2/utils/testing.py:80-92](), [tests/test_export_torchscript.py:92-93]()

## Model Support and Testing

### Tested Models

The test suite validates export for these model architectures:

| Model Type | Config | Scripting | Tracing |
|------------|--------|-----------|---------|
| Mask R-CNN FPN | `mask_rcnn_R_50_FPN_3x.yaml` | ✓ | ✓ |
| Mask R-CNN C4 | `mask_rcnn_R_50_C4_3x.yaml` | ✓ | ✓ |
| RetinaNet | `retinanet_R_50_FPN_3x.yaml` | ✓ | ✓ |
| Cascade R-CNN | `cascade_mask_rcnn_R_50_FPN_3x.yaml` | - | ✓ |
| Keypoint R-CNN | Components tested individually | - | ✓ |

**Sources:** [tests/test_export_torchscript.py:42-137](), [tests/test_export_torchscript.py:212-244]()

### Special Considerations

**Keypoint Heads**: Require `patch_builtin_len()` during tracing to handle dynamic shapes:

```python
from detectron2.export.torchscript_patch import patch_builtin_len

with torch.no_grad(), patch_builtin_len():
    trace = torch.jit.trace(model, inputs, check_trace=False)
```

**Sources:** [tests/test_export_torchscript.py:237-238]()

## Best Practices

1. **Choose the Right Method**:
   - Use **tracing** for most models (simpler, more reliable)
   - Use **scripting** when model has complex control flow

2. **Test Device Portability**:
   - Verify traced models work on different devices (CPU, CUDA)
   - Check for hardcoded device references in saved `.pt` files

3. **Validate Outputs**:
   - Compare scripted/traced model outputs with original model
   - Use `assert_instances_allclose` for structured comparisons

4. **Debug with IR Dumps**:
   - Use `dump_torchscript_IR` to inspect converted models
   - Review generated code for unexpected operations

5. **Handle Batch Inference**:
   - Trace with appropriate batch sizes
   - Test with different input shapes to verify generalization

**Sources:** [tests/test_export_torchscript.py:165-201](), [tools/deploy/export_model.py:179-241](), [detectron2/export/flatten.py:186-331]()

---

# Page: Caffe2 Export

# Caffe2 Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/export/c10.py](detectron2/export/c10.py)
- [detectron2/export/caffe2_export.py](detectron2/export/caffe2_export.py)
- [detectron2/export/caffe2_inference.py](detectron2/export/caffe2_inference.py)
- [detectron2/export/caffe2_modeling.py](detectron2/export/caffe2_modeling.py)
- [detectron2/export/caffe2_patch.py](detectron2/export/caffe2_patch.py)
- [detectron2/export/shared.py](detectron2/export/shared.py)

</details>



## Purpose and Scope

The Caffe2 Export system provides functionality to convert trained Detectron2 models into Caffe2 protobuf format for deployment in production environments. This system replaces PyTorch-specific operations with Caffe2-compatible alternatives and exports models that can run without Detectron2 dependencies on CPU or GPU runtimes.

**Note**: Caffe2 export is being deprecated in favor of TorchScript export. For modern deployment approaches, see [TorchScript Export](#8.1).

The system supports most models under `GeneralizedRCNN`, `RetinaNet`, and `PanopticFPN` meta-architectures, but does not support batch inference or certain specialized architectures like Cascade R-CNN.

## System Architecture

The Caffe2 export system consists of several interconnected components that handle model transformation, tracing, and deployment:

```mermaid
graph TD
    A["Caffe2Tracer"] --> B["Caffe2MetaArch"]
    B --> C["Caffe2GeneralizedRCNN"]
    B --> D["Caffe2RetinaNet"]
    
    A --> E["export_caffe2()"]
    A --> F["export_onnx()"]
    A --> G["export_torchscript()"]
    
    E --> H["export_caffe2_detection_model"]
    F --> I["export_onnx_model"]
    
    H --> J["Caffe2Model"]
    I --> K["onnx.ModelProto"]
    
    J --> L["ProtobufDetectionModel"]
    
    M["Original PyTorch Model"] --> A
    N["Sample Inputs"] --> A
    
    C --> O["Caffe2RPN"]
    C --> P["Caffe2ROIPooler"]
    C --> Q["ROIHeadsPatcher"]
    
    style A fill:#f9f9f9
    style B fill:#e1f5fe
    style J fill:#e8f5e8
```

**Main Export Pipeline Components**

Sources: [detectron2/export/api.py:22-108](), [detectron2/export/caffe2_modeling.py:135-243](), [detectron2/export/caffe2_export.py:125-168]()

## Core Components

### Caffe2Tracer

The `Caffe2Tracer` class serves as the main entry point for converting Detectron2 models to deployment formats. It creates a traceable version of the model by replacing components with Caffe2-compatible alternatives.

```mermaid
graph LR
    A["cfg: CfgNode"] --> B["Caffe2Tracer"]
    C["model: nn.Module"] --> B
    D["inputs: sample_data"] --> B
    
    B --> E["traceable_model: Caffe2MetaArch"]
    B --> F["traceable_inputs: tensor_tuple"]
    
    E --> G["export_caffe2()"]
    E --> H["export_onnx()"]
    E --> I["export_torchscript()"]
    
    G --> J["Caffe2Model"]
    H --> K["onnx.ModelProto"]
    I --> L["torch.jit.TracedModule"]
    
    style B fill:#f9f9f9
    style E fill:#e1f5fe
```

**Key Methods**:
- `export_caffe2()`: Exports to Caffe2 protobuf format
- `export_onnx()`: Exports to ONNX format with Caffe2 operators
- `export_torchscript()`: Exports to TorchScript via tracing

Sources: [detectron2/export/api.py:45-108]()

### Caffe2MetaArch Hierarchy

The system uses a hierarchy of Caffe2-compatible meta-architectures that mirror the original Detectron2 architectures:

| Original Architecture | Caffe2 Compatible Version | Supported Features |
|----------------------|---------------------------|-------------------|
| `GeneralizedRCNN` | `Caffe2GeneralizedRCNN` | Object detection, instance segmentation, keypoint detection |
| `RetinaNet` | `Caffe2RetinaNet` | Single-stage object detection |
| `PanopticFPN` | Not implemented | Panoptic segmentation |

Sources: [detectron2/export/caffe2_modeling.py:417-420](), [detectron2/export/caffe2_modeling.py:245-288](), [detectron2/export/caffe2_modeling.py:290-414]()

### Component Replacement System

The export process replaces key Detectron2 components with Caffe2-compatible versions:

```mermaid
graph TD
    A["Original Components"] --> B["Component Patching"]
    B --> C["Caffe2 Compatible Components"]
    
    A1["rpn.RPN"] --> B
    A2["poolers.ROIPooler"] --> B
    A3["FastRCNNOutputLayers"] --> B
    A4["MaskRCNNHead"] --> B
    A5["KeypointRCNNHead"] --> B
    
    B --> C1["Caffe2RPN"]
    B --> C2["Caffe2ROIPooler"]
    B --> C3["Caffe2FastRCNNOutputsInference"]
    B --> C4["Caffe2MaskRCNNInference"]
    B --> C5["Caffe2KeypointRCNNInference"]
    
    D["patch_generalized_rcnn"] --> B
    E["ROIHeadsPatcher"] --> B
    
    style B fill:#fff3e0
    style D fill:#e1f5fe
    style E fill:#e1f5fe
```

**Key Replacement Components**:
- `Caffe2RPN`: Replaces standard RPN with Caffe2 operators like `GenerateProposals`
- `Caffe2ROIPooler`: Uses `RoIAlign` and `DistributeFpnProposals` operators
- Various inference functions: Replace PyTorch post-processing with Caffe2 equivalents

Sources: [detectron2/export/c10.py:172-290](), [detectron2/export/caffe2_patch.py:73-78](), [detectron2/export/caffe2_patch.py:117-190]()

## Export Process Workflow

The export process follows these key steps:

```mermaid
graph TD
    A["Original PyTorch Model"] --> B["Create Caffe2MetaArch"]
    B --> C["Component Patching"]
    C --> D["ONNX Export"]
    D --> E["ONNX to Caffe2 Conversion"]
    E --> F["Protobuf Optimization"]
    F --> G["Device Assignment"]
    G --> H["Final Caffe2 Model"]
    
    B1["Model Architecture Detection"] --> B
    B2["META_ARCH_CAFFE2_EXPORT_TYPE_MAP"] --> B
    
    C1["patch_generalized_rcnn"] --> C
    C2["ROIHeadsPatcher.patch_roi_heads"] --> C
    
    D1["torch.onnx.export"] --> D
    D2["OperatorExportTypes.ONNX_ATEN_FALLBACK"] --> D
    
    E1["Caffe2Backend.onnx_graph_to_caffe2_net"] --> E
    
    F1["fuse_alias_placeholder"] --> F
    F2["remove_reshape_for_fc"] --> F
    F3["group_norm_replace_aten_with_caffe2"] --> F
    
    G1["_assign_device_option"] --> G
    G2["infer_device_type"] --> G
    
    style D fill:#e1f5fe
    style F fill:#fff3e0
```

**Process Details**:

1. **Model Architecture Detection**: Maps original meta-architecture to Caffe2 equivalent
2. **Component Patching**: Replaces PyTorch components with Caffe2-compatible versions
3. **ONNX Export**: Traces the model and exports to ONNX format
4. **Caffe2 Conversion**: Converts ONNX graph to Caffe2 protobuf format
5. **Optimization**: Applies various optimizations to the protobuf graph
6. **Device Assignment**: Assigns proper device options for GPU/CPU execution

Sources: [detectron2/export/caffe2_export.py:125-168](), [detectron2/export/caffe2_modeling.py:246-259]()

## Tensor Mode and Data Structures

The system operates in two modes to handle different input/output formats:

### InstancesList vs Standard Instances

The export system uses specialized data structures for batch processing:

```mermaid
graph LR
    A["Standard Mode"] --> B["List[Instances]"]
    C["Tensor Mode"] --> D["InstancesList"]
    
    B --> E["Individual Instance Objects"]
    D --> F["Batched Tensor Representation"]
    
    F --> G["im_info: Tensor"]
    F --> H["indices: Tensor"] 
    F --> I["batch_extra_fields: Dict"]
    
    G --> J["Image sizes and scales"]
    H --> K["Batch assignment indices"]
    I --> L["Caffe2Boxes, scores, classes"]
    
    style C fill:#e1f5fe
    style D fill:#fff3e0
```

**Key Data Structures**:
- `InstancesList`: Batched tensor representation for Caffe2 compatibility
- `Caffe2Boxes`: Boxes with batch indices in first column
- Tensor mode flag: Controls input/output format expectations

Sources: [detectron2/export/c10.py:39-153](), [detectron2/export/c10.py:23-36]()

## Caffe2 Operator Integration

The system leverages custom Caffe2 operators for key detection operations:

| Detection Operation | Caffe2 Operator | Purpose |
|-------------------|-----------------|---------|
| Proposal Generation | `GenerateProposals` | RPN proposal generation |
| Proposal Collection | `CollectRpnProposals` | Multi-scale proposal aggregation |
| ROI Pooling | `RoIAlign`, `RoIAlignRotated` | Feature extraction from ROIs |
| FPN Distribution | `DistributeFpnProposals` | Distribute proposals across FPN levels |
| Box Transform | `BBoxTransform` | Apply box regression deltas |
| NMS | `BoxWithNMSLimit` | Non-maximum suppression |
| Keypoint Processing | `HeatmapMaxKeypoint` | Keypoint heatmap to coordinates |

Sources: [detectron2/export/c10.py:204-220](), [detectron2/export/c10.py:338-380](), [detectron2/export/c10.py:446-478]()

## Usage and Deployment

### Basic Export Example

```python
# Create tracer with config, model, and sample inputs
tracer = Caffe2Tracer(cfg, model, sample_inputs)

# Export to different formats
c2_model = tracer.export_caffe2()  # Returns Caffe2Model
onnx_model = tracer.export_onnx()  # Returns onnx.ModelProto
ts_model = tracer.export_torchscript()  # Returns TracedModule
```

### Deployment Model Usage

The exported `Caffe2Model` provides methods for saving and loading:

```python
# Save protobuf files
c2_model.save_protobuf("./exported_model/")

# Load and use model
loaded_model = Caffe2Model.load_protobuf("./exported_model/")
results = loaded_model(inputs)  # Same interface as original PyTorch model
```

**Generated Files**:
- `model.pb`: Network definition (visualizable with tools like Netron)
- `model_init.pb`: Model parameters
- `model.pbtxt`: Human-readable network definition

Sources: [detectron2/export/api.py:149-174](), [detectron2/export/api.py:198-230]()

### Limitations and Considerations

**Supported Architectures**:
- ✅ GeneralizedRCNN (Faster R-CNN, Mask R-CNN, Keypoint R-CNN)
- ✅ RetinaNet
- ❌ Cascade R-CNN
- ❌ PointRend architectures

**Runtime Limitations**:
- No batch inference support
- Requires ONNX ≥ 1.6
- Some operations may not have GPU implementations in Caffe2
- Custom post-processing often required for deployment

Sources: [docs/tutorials/deployment.md:95-103](), [docs/tutorials/deployment.md:33-47]()

---

# Page: ONNX Export

# Model Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/export/README.md](detectron2/export/README.md)
- [detectron2/export/__init__.py](detectron2/export/__init__.py)
- [detectron2/export/flatten.py](detectron2/export/flatten.py)
- [detectron2/structures/image_list.py](detectron2/structures/image_list.py)
- [detectron2/utils/develop.py](detectron2/utils/develop.py)
- [detectron2/utils/testing.py](detectron2/utils/testing.py)
- [detectron2/utils/torch_version_utils.py](detectron2/utils/torch_version_utils.py)
- [tests/structures/test_imagelist.py](tests/structures/test_imagelist.py)
- [tests/test_export_torchscript.py](tests/test_export_torchscript.py)
- [tools/deploy/export_model.py](tools/deploy/export_model.py)

</details>



This document covers Detectron2's model analysis capabilities for measuring computational costs, memory usage, and model structure. The analysis system provides tools to count FLOPs (floating-point operations), activations, parameters, and identify unused parameters in detection models.

For information about model deployment and export, see [TorchScript Export](#8.1) and [Caffe2 Export](#8.2). For evaluation metrics and performance measurement, see [Evaluation Framework](#5.1).

## Overview

The model analysis system in Detectron2 provides computational profiling capabilities specifically designed for detection models. It extends the fvcore analysis library to handle the complex input/output structure of detection models, which typically take lists of dictionaries as input rather than simple tensors.

The system supports four main types of analysis:
- **FLOP counting**: Measures floating-point operations by operator type
- **Activation counting**: Measures memory requirements for intermediate activations  
- **Parameter counting**: Counts model parameters with hierarchical breakdown
- **Structure analysis**: Displays the complete model architecture

## Core Analysis Components

```mermaid
graph TD
    subgraph "Analysis Interface"
        A["FlopCountAnalysis"] --> B["fvcore.nn.FlopCountAnalysis"]
        C["flop_count_operators"] --> A
        D["activation_count_operators"] --> E["_wrapper_count_operators"]
        F["parameter_count_table"] --> G["fvcore.nn.parameter_count_table"]
        H["find_unused_parameters"] --> I["Gradient Analysis"]
    end
    
    subgraph "Model Adaptation"
        J["TracingAdapter"] --> K["Model Wrapping"]
        K --> L["Input Flattening"]
        L --> M["fvcore Analysis"]
    end
    
    subgraph "Input Processing"
        N["Detectron2 Input<br/>list[dict]"] --> O["Extract 'image' key"]
        O --> P["Tensor Input"]
        P --> J
    end
    
    A --> J
    E --> J
    
    style A fill:#e1f5fe
    style J fill:#f3e5f5
    style N fill:#fff3e0
```

Sources: [detectron2/utils/analysis.py:55-100](), [detectron2/export/tracing.py]()

### FlopCountAnalysis Class

The `FlopCountAnalysis` class extends fvcore's FLOP counting to support Detectron2 models. It uses `TracingAdapter` to convert detection models into a format compatible with standard analysis tools.

| Feature | Description |
|---------|-------------|
| Base Class | `fvcore.nn.FlopCountAnalysis` |
| Key Enhancement | Supports `list[dict]` inputs via `TracingAdapter` |
| Ignored Operations | Elementwise ops, batch norm, NMS (see `_IGNORED_OPS`) |
| Input Requirements | Model and sample inputs in Detectron2 format |

The class automatically handles model wrapping and input preprocessing:

```mermaid
graph LR
    A["Model + Inputs"] --> B["TracingAdapter"]
    B --> C["Wrapped Model"]
    B --> D["Flattened Inputs"]
    C --> E["fvcore.FlopCountAnalysis"]
    D --> E
    E --> F["FLOP Results"]
    
    style B fill:#e1f5fe
    style E fill:#f3e5f5
```

Sources: [detectron2/utils/analysis.py:55-68]()

### FLOP Counting Functions

The `flop_count_operators` function provides a high-level interface for FLOP analysis:

```mermaid
flowchart TD
    A["flop_count_operators"] --> B["Set model to eval()"]
    B --> C["Create FlopCountAnalysis"]
    C --> D["Run by_operator()"]
    D --> E["Convert to GFLOPs"]
    E --> F["Restore training mode"]
    F --> G["Return operator counts"]
    
    subgraph "Important Notes"
        H["Input-dependent results"]
        I["Proposal-dependent FLOPs"]
        J["Recommend averaging"]
    end
    
    style A fill:#e1f5fe
    style H fill:#fff3e0
```

Sources: [detectron2/utils/analysis.py:71-100]()

### Activation Counting

The activation counting system measures memory requirements for intermediate feature maps:

```mermaid
graph TD
    A["activation_count_operators"] --> B["_wrapper_count_operators"]
    B --> C["Extract image tensor"]
    C --> D["Create TracingAdapter"]
    D --> E["fvcore.activation_count"]
    E --> F["Return activation counts"]
    
    subgraph "Processing Steps"
        G["Validate batch_size=1"]
        H["Remove non-image keys"]
        I["Handle DistributedDataParallel"]
    end
    
    B --> G
    B --> H
    B --> I
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
```

Sources: [detectron2/utils/analysis.py:103-155]()

## Command-Line Analysis Tool

The `tools/analyze_model.py` script provides a comprehensive command-line interface for model analysis:

### Supported Tasks

| Task | Description | Requirements |
|------|-------------|--------------|
| `flop` | Count floating-point operations | Model weights + data |
| `activation` | Count activation memory | Model weights + data |
| `parameter` | Count model parameters | Configuration only |
| `structure` | Display model architecture | Configuration only |

### Analysis Workflow

```mermaid
flowchart TD
    A["analyze_model.py"] --> B["Parse Arguments"]
    B --> C["Setup Configuration"]
    C --> D["Load Model & Data"]
    
    D --> E{Task Type}
    E -->|flop| F["do_flop()"]
    E -->|activation| G["do_activation()"]  
    E -->|parameter| H["do_parameter()"]
    E -->|structure| I["do_structure()"]
    
    F --> J["FlopCountAnalysis"]
    F --> K["Process Multiple Inputs"]
    F --> L["Compute Statistics"]
    
    G --> M["activation_count_operators"]
    G --> N["Aggregate Results"]
    
    H --> O["parameter_count_table"]
    I --> P["Model String Representation"]
    
    style A fill:#e1f5fe
    style J fill:#f3e5f5
    style M fill:#f3e5f5
```

Sources: [tools/analyze_model.py:40-161]()

### Data-Dependent Analysis

FLOP and activation counts are data-dependent because detection models have variable computational costs based on:

- Number of proposals generated by RPN
- Number of detected objects
- Input image dimensions
- Box/mask head processing requirements

The tool processes multiple inputs and computes statistics:

```mermaid
graph LR
    A["Multiple Inputs"] --> B["Per-Input Analysis"]
    B --> C["Collect Counts"]
    C --> D["Compute Mean ± Std"]
    
    subgraph "Per-Input Processing"
        E["FlopCountAnalysis"]
        F["by_operator()"]
        G["total()"]
    end
    
    B --> E
    E --> F
    E --> G
    
    style A fill:#fff3e0
    style D fill:#e1f5fe
```

Sources: [tools/analyze_model.py:52-68]()

## Model Adaptation Layer

The `TracingAdapter` serves as a critical bridge between Detectron2's input format and fvcore's analysis requirements:

### Input Transformation Process

```mermaid
flowchart TD
    A["Detectron2 Input<br/>[{'image': tensor, 'height': int, ...}]"] --> B["TracingAdapter"]
    B --> C["Extract tensor inputs"]
    C --> D["Flatten to tuple"]
    D --> E["fvcore-compatible format"]
    
    subgraph "Adapter Features"
        F["Handle non-tensor inputs"]
        G["Preserve model behavior"]
        H["Enable JIT compatibility"]
    end
    
    B --> F
    B --> G
    B --> H
    
    style B fill:#e1f5fe
    style A fill:#fff3e0
    style E fill:#f3e5f5
```

Sources: [detectron2/utils/analysis.py:66-67](), [detectron2/export/tracing.py]()

## Unused Parameter Detection

The `find_unused_parameters` function identifies parameters that don't contribute to the loss computation:

### Detection Algorithm

```mermaid
graph TD
    A["find_unused_parameters"] --> B["Clear all gradients"]
    B --> C["Forward pass with loss"]
    C --> D["Backward pass"]
    D --> E["Check gradient existence"]
    E --> F["Collect unused parameters"]
    F --> G["Clear gradients"]
    
    subgraph "Requirements"
        H["Model in training mode"]
        I["Loss-producing forward pass"]
        J["Gradient computation enabled"]
    end
    
    A --> H
    C --> I
    D --> J
    
    style A fill:#e1f5fe
    style E fill:#f3e5f5
```

Sources: [detectron2/utils/analysis.py:158-188]()

## Integration with Testing

The analysis system includes comprehensive tests that validate accuracy across different model architectures:

### Test Coverage

| Model Type | FLOP Test | Parameter Test | Features Tested |
|------------|-----------|----------------|-----------------|
| RetinaNet | ✓ | ✓ | Single-stage detection |
| Faster R-CNN | ✓ | ✓ | Two-stage detection |
| Mask R-CNN | ✓ | - | Instance segmentation |

### Expected FLOP Counts

The tests verify expected computational costs for standard configurations:

- **RetinaNet R-50**: ~146B FLOPs (conv operations)
- **Faster R-CNN R-50**: ~117B FLOPs (backbone + RPN)
- **Mask R-CNN R-50**: ≥117B FLOPs (additional mask head)

Sources: [tests/test_model_analysis.py:12-65]()

## Usage Patterns

### Programmatic Usage

```python
# FLOP analysis
from detectron2.utils.analysis import flop_count_operators
flops = flop_count_operators(model, inputs)

# Parameter analysis  
from detectron2.utils.analysis import parameter_count_table
print(parameter_count_table(model))

# Unused parameter detection
from detectron2.utils.analysis import find_unused_parameters
unused = find_unused_parameters(model, inputs)
```

### Command-Line Usage

```bash
# Parameter analysis (no weights needed)
python tools/analyze_model.py --tasks parameter \
  --config-file configs/COCO-Detection/faster_rcnn_R_50_FPN_1x.yaml

# FLOP analysis (requires weights and data)
python tools/analyze_model.py --tasks flop --num-inputs 100 \
  --config-file configs/COCO-Detection/faster_rcnn_R_50_FPN_1x.yaml \
  MODEL.WEIGHTS /path/to/weights.pkl
```

Sources: [tools/analyze_model.py:119-132](), [detectron2/utils/analysis.py:12-18]()

---

# Page: Projects

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/DensePose/densepose/__init__.py](projects/DensePose/densepose/__init__.py)
- [projects/DensePose/densepose/config.py](projects/DensePose/densepose/config.py)
- [projects/DensePose/densepose/data/build.py](projects/DensePose/densepose/data/build.py)
- [projects/DensePose/train_net.py](projects/DensePose/train_net.py)

</details>



Projects are self-contained research extensions built on top of Detectron2 that demonstrate how to extend the framework for new computer vision tasks. Each project is a complete implementation of a research paper or experimental feature, packaged with its own configurations, data loaders, models, and training scripts. Projects serve as both functional implementations and as examples for researchers building custom extensions.

For detailed information about the core training system that projects build upon, see [Training System](#4). For model architecture components that projects can extend, see [Model Architecture](#3).

## Purpose and Scope

Projects in Detectron2 are located in the `projects/` directory and represent experimental or task-specific extensions that:
- Implement research papers with full reproducibility
- Extend Detectron2's configuration, data, and modeling systems
- Provide reference implementations for custom task development
- Demonstrate best practices for extending the framework

The primary example project is **DensePose**, which extends Detectron2 for dense human pose estimation. For comprehensive documentation of the DensePose project, see [DensePose](#9.1).

## Project Structure

### Directory Organization

A typical Detectron2 project follows a standardized structure that mirrors and extends the core framework:

```mermaid
graph TB
    subgraph "projects/ProjectName/"
        TrainScript["train_net.py<br/>Main training entry point"]
        ConfigsDir["configs/<br/>YAML/Python configs"]
        
        subgraph "projectname/ (Python package)"
            Init["__init__.py<br/>Registration & imports"]
            Config["config.py<br/>Config extensions"]
            
            subgraph "data/"
                DataBuild["build.py<br/>Data loader builders"]
                DataMapper["dataset_mapper.py<br/>Custom mappers"]
                Datasets["datasets/<br/>Dataset registration"]
            end
            
            subgraph "modeling/"
                Models["Custom model components"]
                ROIHeads["roi_heads.py"]
                Predictors["predictors.py"]
            end
            
            subgraph "evaluation/"
                Evaluators["Custom evaluators"]
            end
        end
    end
    
    TrainScript --> Init
    ConfigsDir --> Config
    Init --> Config
    Init --> DataBuild
    Init --> Models
    Init --> Evaluators
```

**Sources:** [projects/DensePose/train_net.py:1-85](), [projects/DensePose/densepose/__init__.py:1-23]()

### Core Components

Each project typically contains:

| Component | Purpose | Example (DensePose) |
|-----------|---------|---------------------|
| Training Script | Main entry point for training/evaluation | `train_net.py` |
| Configuration Extensions | Task-specific config options | `config.py` with `add_densepose_config()` |
| Data Pipeline | Custom data loading and preprocessing | `data/build.py`, `data/dataset_mapper.py` |
| Model Components | Task-specific architectures | `modeling/roi_heads/`, `modeling/predictors/` |
| Evaluators | Custom evaluation metrics | `evaluation/` |
| Datasets | Dataset registration and utilities | `data/datasets/builtin.py` |

**Sources:** [projects/DensePose/densepose/__init__.py:1-23]()

## Integration with Detectron2

Projects integrate with the core Detectron2 framework through several extension mechanisms:

```mermaid
graph LR
    subgraph "Detectron2 Core"
        CoreConfig["CfgNode<br/>Base Config"]
        CoreRegistry["Registry System<br/>META_ARCH, BACKBONE, etc."]
        CoreData["build_detection_train_loader<br/>build_detection_test_loader"]
        CoreTrainer["DefaultTrainer"]
    end
    
    subgraph "Project (e.g., DensePose)"
        ProjectConfig["add_densepose_config()<br/>Extends CfgNode"]
        ProjectRegistry["Register custom components<br/>@META_ARCH_REGISTRY.register()"]
        ProjectData["Custom build functions<br/>build_detection_train_loader"]
        ProjectTrainer["Custom Trainer<br/>extends DefaultTrainer"]
    end
    
    ProjectConfig -->|"Adds new fields"| CoreConfig
    ProjectRegistry -->|"Registers new classes"| CoreRegistry
    ProjectData -->|"Wraps/extends"| CoreData
    ProjectTrainer -->|"Inherits from"| CoreTrainer
```

**Sources:** [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/densepose/__init__.py:1-23]()

### Registration Pattern

Projects use Detectron2's registry system to register custom components:

```python
# In project __init__.py
from .data.datasets import builtin  # Registers datasets via import
from .converters import builtin as builtin_converters  # Registers converters
from .modeling.roi_heads import DensePoseROIHeads  # Registers via decorator
```

The import-based registration pattern ensures that project components are automatically available when the project module is imported.

**Sources:** [projects/DensePose/densepose/__init__.py:3-22]()

## Configuration Extension System

### Adding Project-Specific Configuration

Projects extend the base configuration by adding new fields to the `CfgNode`:

```mermaid
graph TD
    GetCfg["get_cfg()<br/>Returns base CfgNode"]
    AddProject["add_densepose_config(cfg)<br/>Adds project fields"]
    MergeFile["cfg.merge_from_file()<br/>Load project config"]
    MergeOpts["cfg.merge_from_list()<br/>CLI overrides"]
    Freeze["cfg.freeze()<br/>Lock configuration"]
    
    GetCfg --> AddProject
    AddProject --> MergeFile
    MergeFile --> MergeOpts
    MergeOpts --> Freeze
    
    subgraph "Configuration Fields Added"
        DensePoseHead["MODEL.ROI_DENSEPOSE_HEAD.*<br/>Head architecture settings"]
        CSEConfig["MODEL.ROI_DENSEPOSE_HEAD.CSE.*<br/>Continuous Surface Embeddings"]
        EvalConfig["DENSEPOSE_EVALUATION.*<br/>Evaluation settings"]
        BootstrapConfig["BOOTSTRAP_DATASETS<br/>BOOTSTRAP_MODEL.*"]
        DatasetConfig["DATASETS.CATEGORY_MAPS<br/>DATASETS.WHITELISTED_CATEGORIES"]
    end
    
    AddProject -.-> DensePoseHead
    AddProject -.-> CSEConfig
    AddProject -.-> EvalConfig
    AddProject -.-> BootstrapConfig
    AddProject -.-> DatasetConfig
```

**Sources:** [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/train_net.py:26-35]()

### Configuration Functions

The DensePose project demonstrates multiple configuration extension patterns:

| Function | Purpose | Config Scope |
|----------|---------|--------------|
| `add_densepose_head_config()` | Adds DensePose head architecture settings | `MODEL.ROI_DENSEPOSE_HEAD.*` |
| `add_densepose_head_cse_config()` | Adds Continuous Surface Embeddings config | `MODEL.ROI_DENSEPOSE_HEAD.CSE.*` |
| `add_hrnet_config()` | Adds HRNet backbone configuration | `MODEL.HRNET.*` |
| `add_bootstrap_config()` | Adds bootstrapping dataset config | `BOOTSTRAP_DATASETS`, `BOOTSTRAP_MODEL.*` |
| `add_dataset_category_config()` | Adds category mapping/whitelisting | `DATASETS.CATEGORY_MAPS`, `DATASETS.WHITELISTED_CATEGORIES` |
| `add_evaluation_config()` | Adds evaluation-specific settings | `DENSEPOSE_EVALUATION.*` |

**Sources:** [projects/DensePose/densepose/config.py:8-278]()

### Nested Configuration Nodes

Projects can add deeply nested configuration with `CfgNode(new_allowed=True)` for flexible schema:

```python
# Example: CSE configuration with nested options
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE = CN()
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.EMBED_SIZE = 16
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.EMBEDDERS = CN(new_allowed=True)
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.SHAPE_TO_SHAPE_CYCLE_LOSS = CN({"ENABLED": False})
_C.MODEL.ROI_DENSEPOSE_HEAD.CSE.PIX_TO_SHAPE_CYCLE_LOSS = CN({"ENABLED": False})
```

**Sources:** [projects/DensePose/densepose/config.py:105-156]()

## Data Pipeline Extensions

### Custom Data Loaders

Projects can override or wrap the core data loading functions to add custom functionality:

```mermaid
graph TB
    CoreLoader["d2_build_detection_train_loader<br/>(Detectron2 core)"]
    
    ProjectWrapper["build_detection_train_loader<br/>(DensePose wrapper)"]
    
    subgraph "DensePose Extensions"
        CategoryMerge["_merge_categories()<br/>Merge categories across datasets"]
        CategoryMap["_add_category_maps_to_metadata()<br/>Apply category mappings"]
        ClassToMesh["_maybe_add_class_to_mesh_name_map_to_metadata()<br/>Class → mesh mapping"]
        CombineDatasets["combine_detection_dataset_dicts()<br/>Combine multiple datasets"]
        FilterInstances["_get_train_keep_instance_predicate()<br/>Filter annotations"]
    end
    
    subgraph "Bootstrap Loaders"
        InferenceLoader["build_inference_based_loader()<br/>Model-driven data generation"]
        CombinedLoader["CombinedDataLoader<br/>Mix supervised + bootstrap data"]
    end
    
    ProjectWrapper --> CategoryMap
    ProjectWrapper --> ClassToMesh
    CategoryMap --> CombineDatasets
    ClassToMesh --> CombineDatasets
    CombineDatasets --> FilterInstances
    FilterInstances --> CoreLoader
    
    InferenceLoader --> CombinedLoader
    CoreLoader --> CombinedLoader
```

**Sources:** [projects/DensePose/densepose/data/build.py:428-461](), [projects/DensePose/densepose/data/build.py:651-703]()

### Category Merging and Mapping

DensePose implements sophisticated category handling to train on multiple datasets:

```mermaid
graph LR
    Dataset1["Dataset A<br/>cat_id: 1 (person)"]
    Dataset2["Dataset B<br/>cat_id: 225 (cat)<br/>mapped_id: 1"]
    
    CategoryMap["DATASETS.CATEGORY_MAPS<br/>{225: 1}"]
    
    MergeFunc["_merge_categories()<br/>Collect all category mappings"]
    
    ContiguousMap["thing_dataset_id_to_contiguous_id<br/>{1: 0, 225: 0}"]
    
    MergedMeta["MetadataCatalog<br/>thing_classes: ['person']"]
    
    Dataset1 --> MergeFunc
    Dataset2 --> MergeFunc
    CategoryMap --> MergeFunc
    
    MergeFunc --> ContiguousMap
    ContiguousMap --> MergedMeta
```

This allows training class-agnostic models by mapping different animal categories to the same class as human data.

**Sources:** [projects/DensePose/densepose/data/build.py:85-109](), [projects/DensePose/densepose/data/build.py:316-352]()

### Instance Filtering

Projects define custom predicates to filter training instances:

```python
# Combines multiple filtering criteria
def _get_train_keep_instance_predicate(cfg):
    - Has annotations and not crowd-only
    - Has sufficient keypoints (if keypoint task enabled)
    - Has mask annotations (if mask task enabled)  
    - Has DensePose annotations (if DensePose task enabled)
```

**Sources:** [projects/DensePose/densepose/data/build.py:152-246]()

## Model and Component Extensions

### Training Script Customization

Projects provide their own `train_net.py` that sets up project-specific components:

```mermaid
graph TD
    ArgParse["default_argument_parser()<br/>Parse command line args"]
    
    Setup["setup(args)<br/>Initialize configuration"]
    GetCfg["get_cfg()"]
    AddConfig["add_densepose_config(cfg)"]
    MergeConfig["merge_from_file + merge_from_list"]
    
    BuildModel["Trainer.build_model(cfg)<br/>Build model with project components"]
    
    CreateTrainer["Trainer(cfg)<br/>Custom trainer instance"]
    
    Train["trainer.train()<br/>Execute training loop"]
    
    ArgParse --> Setup
    Setup --> GetCfg
    GetCfg --> AddConfig
    AddConfig --> MergeConfig
    
    MergeConfig --> BuildModel
    BuildModel --> CreateTrainer
    CreateTrainer --> Train
```

**Sources:** [projects/DensePose/train_net.py:1-84]()

### Custom Trainer Extensions

Projects can extend `DefaultTrainer` to add custom functionality:

```python
class Trainer(DefaultTrainer):
    # Custom model building
    # Custom evaluator selection
    # Custom data loader building
    # Custom hooks registration
```

The DensePose project uses a custom `Trainer` class (imported from `densepose.engine`) that handles DensePose-specific requirements like bootstrap datasets and custom evaluation.

**Sources:** [projects/DensePose/train_net.py:22](), [projects/DensePose/train_net.py:45-62]()

## Bootstrap Training System

DensePose demonstrates an advanced training technique using inference-based data loaders:

```mermaid
graph TB
    subgraph "Supervised Data Stream"
        SupervisedDataset["Annotated DensePose Dataset"]
        SupervisedLoader["build_detection_train_loader()"]
    end
    
    subgraph "Bootstrap Data Stream"
        VideoDataset["Video/Image Dataset<br/>(unlabeled)"]
        TrainedModel["Pre-trained Model<br/>BOOTSTRAP_MODEL.WEIGHTS"]
        InferenceLoader["InferenceBasedLoader<br/>Run inference on unlabeled data"]
        DataSampler["build_data_sampler()<br/>Sample predictions as pseudo-GT"]
        DataFilter["ScoreBasedFilter<br/>Filter low-confidence predictions"]
    end
    
    subgraph "Combined Training"
        CombinedLoader["CombinedDataLoader<br/>Mix both streams with RATIO"]
        TrainingLoop["Training Loop<br/>Train on real + pseudo labels"]
    end
    
    SupervisedDataset --> SupervisedLoader
    
    VideoDataset --> InferenceLoader
    TrainedModel --> InferenceLoader
    InferenceLoader --> DataSampler
    DataSampler --> DataFilter
    
    SupervisedLoader --> CombinedLoader
    DataFilter --> CombinedLoader
    CombinedLoader --> TrainingLoop
```

**Sources:** [projects/DensePose/densepose/data/build.py:50-52](), [projects/DensePose/densepose/data/build.py:651-703](), [projects/DensePose/densepose/config.py:50-103]()

### Bootstrap Configuration

Bootstrap datasets are configured as a list of specifications:

```python
BOOTSTRAP_DATASETS = [
    {
        "DATASET": "video_dataset_name",
        "RATIO": 0.1,  # Mix ratio with supervised data
        "IMAGE_LOADER": {...},
        "INFERENCE": {"INPUT_BATCH_SIZE": 4, "OUTPUT_BATCH_SIZE": 2},
        "DATA_SAMPLER": {"TYPE": "densepose_uniform", ...},
        "FILTER": {"TYPE": "detection_score", "MIN_VALUE": 0.5}
    }
]
```

**Sources:** [projects/DensePose/densepose/config.py:59-85]()

## Key Takeaways

### Extending Detectron2 for New Tasks

To create a new project:

1. **Create project structure** in `projects/YourProject/`
2. **Extend configuration** via `add_yourproject_config(cfg)` functions
3. **Register components** using Detectron2's registry system
4. **Customize data pipeline** by wrapping or replacing data loaders
5. **Implement custom models** by extending base classes and registering them
6. **Provide training script** that sets up project-specific components
7. **Add evaluators** for task-specific metrics

### DensePose as Reference Implementation

DensePose demonstrates:
- Complex configuration with nested options (CSE, evaluation, bootstrap)
- Multi-dataset training with category mapping
- Custom data filtering and instance predicates
- Bootstrap training with inference-based pseudo-labeling
- Integration of custom model components (ROI heads, predictors)
- Task-specific evaluation metrics

**Sources:** [projects/DensePose/densepose/__init__.py:1-23](), [projects/DensePose/densepose/config.py:1-278](), [projects/DensePose/densepose/data/build.py:1-739]()

---

# Page: DensePose

# DensePose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/DensePose/densepose/__init__.py](projects/DensePose/densepose/__init__.py)
- [projects/DensePose/densepose/config.py](projects/DensePose/densepose/config.py)
- [projects/DensePose/densepose/data/build.py](projects/DensePose/densepose/data/build.py)
- [projects/DensePose/train_net.py](projects/DensePose/train_net.py)

</details>



## Purpose and Scope

This document covers the **DensePose** project within Detectron2, which provides tools for dense human pose estimation. DensePose maps all human pixels of an RGB image to a 3D surface of the human body. The project supports two main approaches:

1. **Chart-based (IUV)**: Traditional DensePose that predicts body part segmentation and UV coordinates
2. **Continuous Surface Embeddings (CSE)**: Embedding-based approach that learns continuous representations

This document focuses on DensePose-specific configuration, data pipeline, model architecture, and training procedures. For general Detectron2 concepts, see:
- Configuration system basics: [Configuration System](#4.2)
- Training infrastructure: [Training System](#4)
- Data loading fundamentals: [Data Pipeline](#2)
- ROI heads architecture: [ROI Heads](#3.3)

**Sources:** [projects/DensePose/densepose/__init__.py:1-23](), [projects/DensePose/densepose/config.py:1-278]()

---

## Configuration System

DensePose extends Detectron2's configuration system with additional options for DensePose-specific features. The configuration is added through the `add_densepose_config()` function which aggregates multiple sub-configurations.

### Configuration Components

```mermaid
graph TB
    subgraph "Main Config Function"
        AddDPConfig["add_densepose_config()"]
    end
    
    subgraph "Sub-Configuration Functions"
        AddHead["add_densepose_head_config()"]
        AddCSE["add_densepose_head_cse_config()"]
        AddHRNet["add_hrnet_config()"]
        AddBootstrap["add_bootstrap_config()"]
        AddCategory["add_dataset_category_config()"]
        AddEval["add_evaluation_config()"]
    end
    
    subgraph "Configuration Nodes"
        HeadCfg["cfg.MODEL.ROI_DENSEPOSE_HEAD<br/>Head architecture, losses, predictors"]
        CSECfg["cfg.MODEL.ROI_DENSEPOSE_HEAD.CSE<br/>Embedding size, losses, cycle consistency"]
        HRNetCfg["cfg.MODEL.HRNET<br/>HRNet backbone stages"]
        BootstrapCfg["cfg.BOOTSTRAP_DATASETS<br/>Bootstrap training datasets"]
        CategoryCfg["cfg.DATASETS.CATEGORY_MAPS<br/>Category ID mappings"]
        EvalCfg["cfg.DENSEPOSE_EVALUATION<br/>Evaluation type and storage"]
    end
    
    AddDPConfig --> AddHead
    AddDPConfig --> AddHRNet
    AddDPConfig --> AddBootstrap
    AddDPConfig --> AddCategory
    AddDPConfig --> AddEval
    
    AddHead --> HeadCfg
    AddHead --> AddCSE
    AddCSE --> CSECfg
    AddHRNet --> HRNetCfg
    AddBootstrap --> BootstrapCfg
    AddCategory --> CategoryCfg
    AddEval --> EvalCfg
```

**Sources:** [projects/DensePose/densepose/config.py:272-278](), [projects/DensePose/densepose/__init__.py:6-13]()

### Key Configuration Options

| Configuration Group | Key Parameters | Purpose |
|-------------------|----------------|---------|
| **ROI_DENSEPOSE_HEAD** | `NAME`, `PREDICTOR_NAME`, `LOSS_NAME` | Model architecture selection |
| | `NUM_PATCHES`, `HEATMAP_SIZE` | Output resolution and body parts |
| | `INDEX_WEIGHTS`, `PART_WEIGHTS`, `POINT_REGRESSION_WEIGHTS` | Loss weights |
| **CSE** | `EMBED_SIZE` | Dimensionality of embedding space |
| | `EMBEDDERS` | Mesh-specific embedder configurations |
| | `EMBED_LOSS_NAME` | Embedding loss type (EmbeddingLoss, SoftEmbeddingLoss) |
| | `SHAPE_TO_SHAPE_CYCLE_LOSS`, `PIX_TO_SHAPE_CYCLE_LOSS` | Cycle consistency losses |
| **DENSEPOSE_EVALUATION** | `TYPE` | Evaluator type ("iou" or "cse") |
| | `STORAGE` | Result storage ("none", "ram", "file") |
| | `DISTRIBUTED_INFERENCE` | Enable distributed evaluation |
| **BOOTSTRAP_DATASETS** | `DATASET`, `RATIO` | Bootstrap dataset and mixing ratio |
| | `DATA_SAMPLER.TYPE` | Sampling strategy for pseudo-labels |

**Sources:** [projects/DensePose/densepose/config.py:158-235](), [projects/DensePose/densepose/config.py:21-48](), [projects/DensePose/densepose/config.py:105-156]()

### Predictor and Loss Registry

DensePose uses registries for modular predictor and loss selection:

**Predictor Options** (set via `cfg.MODEL.ROI_DENSEPOSE_HEAD.PREDICTOR_NAME`):
- `"DensePoseChartPredictor"`: Predicts segmentation and UV coordinates
- `"DensePoseChartWithConfidencePredictor"`: Adds confidence estimates (default)
- `"DensePoseEmbeddingWithConfidencePredictor"`: CSE-based predictor

**Loss Options** (set via `cfg.MODEL.ROI_DENSEPOSE_HEAD.LOSS_NAME`):
- `"DensePoseChartLoss"`: Basic chart-based loss
- `"DensePoseChartWithConfidenceLoss"`: Confidence-aware loss (default)

**Sources:** [projects/DensePose/densepose/config.py:200-214]()

---

## Data Pipeline

DensePose extends Detectron2's data pipeline to support multi-dataset training with category mapping and bootstrap training from model predictions.

### Data Pipeline Architecture

```mermaid
graph LR
    subgraph "Dataset Registration"
        Builtin["builtin datasets<br/>(COCO DensePose, LVIS)"]
        Catalog["DatasetCatalog"]
        MetaCatalog["MetadataCatalog<br/>(categories, class_to_mesh_name)"]
    end
    
    subgraph "Category Processing"
        WhitelistCfg["WHITELISTED_CATEGORIES"]
        MapCfg["CATEGORY_MAPS"]
        MergeCategories["_merge_categories()"]
        AddContiguous["_add_category_id_to_contiguous_id_maps_to_metadata()"]
    end
    
    subgraph "Data Loading"
        CombineDatasets["combine_detection_dataset_dicts()"]
        FilterInstances["keep_instance_predicate<br/>_get_train_keep_instance_predicate()"]
        DatasetMapper["DatasetMapper"]
        BuildTrainLoader["build_detection_train_loader()"]
    end
    
    subgraph "Bootstrap Training"
        BootstrapDatasets["BOOTSTRAP_DATASETS config"]
        BuildBootstrap["build_bootstrap_dataset()"]
        InferenceLoader["InferenceBasedLoader"]
        DataSampler["build_data_sampler()<br/>(uniform, confidence-based)"]
        CombinedLoader["CombinedDataLoader"]
    end
    
    Builtin --> Catalog
    Builtin --> MetaCatalog
    
    WhitelistCfg --> MergeCategories
    MapCfg --> MergeCategories
    MergeCategories --> AddContiguous
    AddContiguous --> MetaCatalog
    
    Catalog --> CombineDatasets
    MetaCatalog --> CombineDatasets
    FilterInstances --> CombineDatasets
    CombineDatasets --> DatasetMapper
    DatasetMapper --> BuildTrainLoader
    
    BootstrapDatasets --> BuildBootstrap
    BuildBootstrap --> InferenceLoader
    DataSampler --> InferenceLoader
    InferenceLoader --> CombinedLoader
    BuildTrainLoader --> CombinedLoader
```

**Sources:** [projects/DensePose/densepose/data/build.py:428-461](), [projects/DensePose/densepose/data/build.py:372-426]()

### Category Mapping and Whitelisting

DensePose supports training with multiple datasets that have different category sets. Categories can be mapped and filtered:

**Category Whitelisting**: Filter datasets to only include specific category IDs
```python
cfg.DATASETS.WHITELISTED_CATEGORIES = {
    "dataset_name": [1, 2, 3]  # Only include these category IDs
}
```

**Category Mapping**: Map source category IDs to target IDs (e.g., for class-agnostic training)
```python
cfg.DATASETS.CATEGORY_MAPS = {
    "lvis_v1_animals": {
        225: 1,  # Map cat (ID 225) to person (ID 1)
        226: 1,  # Map dog (ID 226) to person (ID 1)
    }
}
```

**Class to Mesh Mapping**: Associate object classes with 3D mesh templates
```python
cfg.DATASETS.CLASS_TO_MESH_NAME_MAPPING = {
    "person": "smpl_27554",
    "animal": "animal_mesh"
}
```

The `_merge_categories()` function combines categories from multiple datasets and creates contiguous category IDs for training.

**Sources:** [projects/DensePose/densepose/data/build.py:273-294](), [projects/DensePose/densepose/data/build.py:316-370](), [projects/DensePose/densepose/config.py:8-18]()

### Instance Filtering

DensePose data loaders filter instances based on available annotations:

```mermaid
graph TD
    KeepPredicate["keep_instance_predicate"]
    
    subgraph "General Filters"
        HasAnnotations["has_annotations()"]
        NotCrowdOnly["not has_only_crowd_annotations()"]
    end
    
    subgraph "Task-Specific Filters"
        KeypointFilter["has_sufficient_num_keypoints()"]
        MaskFilter["has_mask_annotations()"]
        DensePoseFilter["has_densepose_annotations()"]
    end
    
    KeepPredicate --> HasAnnotations
    KeepPredicate --> NotCrowdOnly
    KeepPredicate --> KeypointFilter
    KeepPredicate --> MaskFilter
    KeepPredicate --> DensePoseFilter
```

The `has_densepose_annotations()` function checks for either:
- IUV annotations: `dp_x`, `dp_y`, `dp_I`, `dp_U`, `dp_V`
- CSE annotations: `dp_x`, `dp_y`, `dp_vertex`, `ref_model`
- Mask annotations (if `COARSE_SEGM_TRAINED_BY_MASKS=True`)

**Sources:** [projects/DensePose/densepose/data/build.py:197-214](), [projects/DensePose/densepose/data/build.py:233-246]()

### Bootstrap Training

Bootstrap training uses model predictions on unlabeled data to generate pseudo-labels. This enables training on diverse image sources without manual annotation.

```mermaid
graph TB
    subgraph "Bootstrap Configuration"
        BSConfig["BOOTSTRAP_DATASETS config"]
        Dataset["DATASET name"]
        ImageLoader["IMAGE_LOADER<br/>(batch size, categories)"]
        DataSamplerCfg["DATA_SAMPLER<br/>(type, count_per_class)"]
        FilterCfg["FILTER<br/>(detection_score threshold)"]
    end
    
    subgraph "Bootstrap Dataset"
        VideoList["VideoKeyframeDataset"]
        FrameSelector["build_frame_selector()<br/>(random_k, first_k, last_k)"]
        Transform["ImageResizeTransform"]
    end
    
    subgraph "Inference Pipeline"
        Model["Pretrained Model<br/>(BOOTSTRAP_MODEL.WEIGHTS)"]
        DataLoader["torch.utils.data.DataLoader"]
        InferenceLoader["InferenceBasedLoader"]
    end
    
    subgraph "Data Sampling"
        Predictor["Model predictions"]
        Sampler["Data Sampler<br/>(uniform, confidence-based, CSE)"]
        PseudoGT["Pseudo ground truth<br/>(gt_densepose, gt_masks)"]
    end
    
    subgraph "Combined Training"
        RegularData["Regular labeled data"]
        BootstrapData["Bootstrap pseudo-labeled data"]
        CombinedLoader["CombinedDataLoader<br/>(mixed with RATIO)"]
    end
    
    BSConfig --> Dataset
    BSConfig --> ImageLoader
    BSConfig --> DataSamplerCfg
    BSConfig --> FilterCfg
    
    Dataset --> VideoList
    ImageLoader --> FrameSelector
    ImageLoader --> Transform
    
    VideoList --> DataLoader
    Model --> InferenceLoader
    DataLoader --> InferenceLoader
    
    InferenceLoader --> Predictor
    Predictor --> Sampler
    DataSamplerCfg --> Sampler
    Sampler --> PseudoGT
    
    RegularData --> CombinedLoader
    PseudoGT --> BootstrapData
    BootstrapData --> CombinedLoader
```

**Sources:** [projects/DensePose/densepose/data/build.py:529-551](), [projects/DensePose/densepose/data/build.py:651-681](), [projects/DensePose/densepose/config.py:50-103]()

### Data Samplers

Bootstrap training uses data samplers to convert model predictions into training targets:

| Sampler Type | Description | Configuration |
|-------------|-------------|---------------|
| `"densepose_uniform"` | Uniform sampling across body parts | `DensePoseUniformSampler` with `COUNT_PER_CLASS` |
| `"densepose_UV_confidence"` | Confidence-based sampling on UV predictions | `DensePoseConfidenceBasedSampler` with `sigma_2` channel |
| `"densepose_fine_segm_confidence"` | Confidence-based on fine segmentation | Uses `fine_segm_confidence` channel |
| `"densepose_coarse_segm_confidence"` | Confidence-based on coarse segmentation | Uses `coarse_segm_confidence` channel |
| `"densepose_cse_uniform"` | Uniform sampling for CSE | `DensePoseCSEUniformSampler` with embedder |
| `"densepose_cse_coarse_segm_confidence"` | Confidence-based CSE sampling | `DensePoseCSEConfidenceBasedSampler` |

Each sampler implements `PredictionToGroundTruthSampler` pattern, converting `pred_densepose` to `gt_densepose` and `gt_masks`.

**Sources:** [projects/DensePose/densepose/data/build.py:553-641]()

---

## Model Architecture

DensePose models follow Detectron2's ROI-based architecture with specialized DensePose heads.

### DensePose ROI Head Components

```mermaid
graph TB
    subgraph "Meta Architecture"
        RCNN["GeneralizedRCNN"]
        Backbone["Backbone<br/>(ResNet, HRNet)"]
        RPN["RPN"]
        ROIHeads["DensePoseROIHeads"]
    end
    
    subgraph "DensePose Head Architecture"
        HeadRegistry["ROI_DENSEPOSE_HEAD.NAME<br/>(registry lookup)"]
        DPHead["DensePose Head<br/>(stacked convs + deconv)"]
        DeepLabHead["DeepLab variant<br/>(if configured)"]
    end
    
    subgraph "Predictors"
        PredictorRegistry["PREDICTOR_NAME<br/>DENSEPOSE_PREDICTOR_REGISTRY"]
        ChartPredictor["DensePoseChartPredictor<br/>(IUV output)"]
        ChartConfPredictor["DensePoseChartWithConfidencePredictor<br/>(IUV + confidence)"]
        EmbedPredictor["DensePoseEmbeddingWithConfidencePredictor<br/>(CSE embeddings)"]
    end
    
    subgraph "Losses"
        LossRegistry["LOSS_NAME<br/>DENSEPOSE_LOSS_REGISTRY"]
        ChartLoss["DensePoseChartLoss"]
        ChartConfLoss["DensePoseChartWithConfidenceLoss"]
        CSELoss["Embedding losses<br/>(EmbeddingLoss, SoftEmbeddingLoss)"]
        CycleLoss["Cycle consistency losses<br/>(shape-to-shape, pix-to-shape)"]
    end
    
    RCNN --> Backbone
    RCNN --> RPN
    RCNN --> ROIHeads
    
    ROIHeads --> HeadRegistry
    HeadRegistry --> DPHead
    HeadRegistry --> DeepLabHead
    
    DPHead --> PredictorRegistry
    PredictorRegistry --> ChartPredictor
    PredictorRegistry --> ChartConfPredictor
    PredictorRegistry --> EmbedPredictor
    
    ChartPredictor --> LossRegistry
    ChartConfPredictor --> LossRegistry
    EmbedPredictor --> LossRegistry
    
    LossRegistry --> ChartLoss
    LossRegistry --> ChartConfLoss
    LossRegistry --> CSELoss
    LossRegistry --> CycleLoss
```

**Sources:** [projects/DensePose/densepose/__init__.py:14-22](), [projects/DensePose/densepose/config.py:158-235]()

### DensePose Head Configuration

The DensePose head is configured through `cfg.MODEL.ROI_DENSEPOSE_HEAD`:

**Architecture Parameters:**
- `NUM_STACKED_CONVS`: Number of convolutional layers (default: 8)
- `CONV_HEAD_DIM`: Channel dimension for conv layers (default: 512)
- `CONV_HEAD_KERNEL`: Kernel size for conv layers (default: 3)
- `DECONV_KERNEL`: Kernel size for deconvolution upsampling (default: 4)
- `UP_SCALE`: Upsampling factor (default: 2)
- `HEATMAP_SIZE`: Output heatmap resolution (default: 112)

**Pooling Parameters:**
- `POOLER_TYPE`: ROI pooling method (default: "ROIAlignV2")
- `POOLER_RESOLUTION`: ROI feature resolution (default: 28)
- `POOLER_SAMPLING_RATIO`: Sampling ratio for ROIAlign (default: 2)

**Output Dimensions:**
- `NUM_PATCHES`: Number of body part patches (default: 24)
- `NUM_COARSE_SEGM_CHANNELS`: Coarse segmentation channels (2 or 15)

**Sources:** [projects/DensePose/densepose/config.py:166-195]()

### Continuous Surface Embeddings (CSE)

CSE is an alternative to chart-based IUV representation that learns continuous embeddings for body surface points.

#### CSE Architecture

```mermaid
graph TB
    subgraph "Input"
        ROIFeatures["ROI Features<br/>from backbone"]
    end
    
    subgraph "DensePose Head"
        ConvLayers["Stacked Conv Layers"]
        Deconv["Deconvolution Upsampling"]
    end
    
    subgraph "CSE Predictor"
        CoarseSeg["Coarse Segmentation<br/>(body vs background)"]
        Embeddings["Embeddings<br/>(EMBED_SIZE dimensions)"]
        Confidence["Confidence Maps<br/>(optional)"]
    end
    
    subgraph "Embedders"
        EmbedderRegistry["EMBEDDERS config<br/>(per mesh_name)"]
        VertexEmbeddings["Vertex Embeddings<br/>(learned per mesh)"]
    end
    
    subgraph "CSE Losses"
        EmbedLoss["Embedding Loss<br/>(EmbeddingLoss or SoftEmbeddingLoss)"]
        S2SCycle["Shape-to-Shape Cycle Loss<br/>(cross-mesh consistency)"]
        P2SCycle["Pix-to-Shape Cycle Loss<br/>(image-mesh-image cycle)"]
    end
    
    ROIFeatures --> ConvLayers
    ConvLayers --> Deconv
    Deconv --> CoarseSeg
    Deconv --> Embeddings
    Deconv --> Confidence
    
    EmbedderRegistry --> VertexEmbeddings
    
    Embeddings --> EmbedLoss
    VertexEmbeddings --> EmbedLoss
    Embeddings --> S2SCycle
    Embeddings --> P2SCycle
    VertexEmbeddings --> S2SCycle
    VertexEmbeddings --> P2SCycle
```

**Sources:** [projects/DensePose/densepose/config.py:105-156]()

#### CSE Configuration

Key CSE parameters in `cfg.MODEL.ROI_DENSEPOSE_HEAD.CSE`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `EMBED_SIZE` | Embedding dimension | 16 |
| `EMBEDDERS` | Per-mesh embedder configs | {} |
| `EMBED_LOSS_NAME` | Loss type | "EmbeddingLoss" |
| `EMBED_LOSS_WEIGHT` | Embedding loss weight | 0.6 |
| `EMBEDDING_DIST_GAUSS_SIGMA` | Embedding distance normalization | 0.01 |
| `GEODESIC_DIST_GAUSS_SIGMA` | Geodesic distance normalization | 0.01 |

**Cycle Consistency Losses:**

**Shape-to-Shape Cycle Loss** (`SHAPE_TO_SHAPE_CYCLE_LOSS`):
- Tests consistency across different mesh templates
- Enabled with `ENABLED: True`
- Weight controlled by `WEIGHT` (default: 0.025)
- Uses similarity matrices with temperature normalization

**Pixel-to-Shape Cycle Loss** (`PIX_TO_SHAPE_CYCLE_LOSS`):
- Tests image → mesh → image cycle consistency  
- Enabled with `ENABLED: True`
- Weight controlled by `WEIGHT` (default: 0.0001)
- Samples pixels (`NUM_PIXELS_TO_SAMPLE`) and maps to mesh vertices

**Sources:** [projects/DensePose/densepose/config.py:105-156]()

### HRNet Backbone Support

DensePose supports HRNet (High-Resolution Network) as an alternative backbone:

**Stage Configuration** (example for HRNet-W32):
- **STAGE2**: 2 branches, [32, 64] channels
- **STAGE3**: 3 branches, [32, 64, 128] channels  
- **STAGE4**: 4 branches, [32, 64, 128, 256] channels

**HRFPN**: HRNet Feature Pyramid Network with 256 output channels

**Sources:** [projects/DensePose/densepose/config.py:237-270]()

---

## Training

DensePose training uses a custom `Trainer` class that extends Detectron2's `DefaultTrainer` with DensePose-specific functionality.

### Training Script Flow

```mermaid
graph TD
    subgraph "Setup Phase"
        CLI["Command line args<br/>(--config-file, --opts)"]
        GetCfg["get_cfg()"]
        AddDPCfg["add_densepose_config(cfg)"]
        MergeConfig["cfg.merge_from_file()<br/>cfg.merge_from_list()"]
        SetupLogger["setup_logger()<br/>for 'densepose' module"]
    end
    
    subgraph "Training or Evaluation"
        CheckEvalOnly{"args.eval_only?"}
        
        subgraph "Evaluation Only"
            BuildModelEval["Trainer.build_model(cfg)"]
            LoadCheckpoint["DensePoseCheckpointer.resume_or_load()"]
            RunTest["Trainer.test(cfg, model)"]
            TestTTA["Trainer.test_with_TTA()<br/>(if TEST.AUG.ENABLED)"]
        end
        
        subgraph "Training"
            CreateTrainer["Trainer(cfg)"]
            ResumeLoad["trainer.resume_or_load()"]
            RegisterHooks["trainer.register_hooks()<br/>(EvalHook for TTA)"]
            Train["trainer.train()"]
        end
    end
    
    subgraph "Trainer Components"
        BuildModel["build_model()"]
        BuildOptimizer["build_optimizer()"]
        BuildDataLoader["build_detection_train_loader()<br/>build_detection_test_loader()"]
        BuildEvaluator["build_evaluator()<br/>(DensePoseCOCOEvaluator)"]
    end
    
    CLI --> GetCfg
    GetCfg --> AddDPCfg
    AddDPCfg --> MergeConfig
    MergeConfig --> SetupLogger
    SetupLogger --> CheckEvalOnly
    
    CheckEvalOnly -->|Yes| BuildModelEval
    BuildModelEval --> LoadCheckpoint
    LoadCheckpoint --> RunTest
    RunTest --> TestTTA
    
    CheckEvalOnly -->|No| CreateTrainer
    CreateTrainer --> ResumeLoad
    ResumeLoad --> RegisterHooks
    RegisterHooks --> Train
    
    CreateTrainer --> BuildModel
    CreateTrainer --> BuildOptimizer
    CreateTrainer --> BuildDataLoader
    CreateTrainer --> BuildEvaluator
```

**Sources:** [projects/DensePose/train_net.py:26-63]()

### DensePoseCheckpointer

DensePose uses a custom checkpointer `DensePoseCheckpointer` for model weight management. It handles:
- Loading pre-trained weights
- Resuming training from checkpoints
- Saving model checkpoints during training

**Sources:** [projects/DensePose/train_net.py:23](), [projects/DensePose/train_net.py:46-48]()

### Bootstrap Training Integration

When `BOOTSTRAP_DATASETS` is configured, the trainer uses `CombinedDataLoader` to mix regular annotated data with bootstrap pseudo-labeled data:

**Mixing Process:**
1. Regular data loader provides labeled training examples
2. Bootstrap loaders run inference on unlabeled images
3. Data samplers convert predictions to pseudo-labels
4. `CombinedDataLoader` mixes batches according to `RATIO` parameter

**Example Configuration:**
```python
cfg.BOOTSTRAP_DATASETS = [
    {
        "DATASET": "video_dataset_name",
        "RATIO": 0.2,  # 20% of batches from bootstrap
        "DATA_SAMPLER": {
            "TYPE": "densepose_cse_uniform",
            "COUNT_PER_CLASS": 8
        },
        "FILTER": {
            "TYPE": "detection_score",
            "MIN_VALUE": 0.8
        }
    }
]
```

**Sources:** [projects/DensePose/densepose/data/build.py:524-527](), [projects/DensePose/densepose/data/build.py:691-703]()

---

## Evaluation

DensePose provides specialized evaluation for both IUV and CSE models.

### Evaluation Configuration

```mermaid
graph LR
    subgraph "Evaluation Config"
        EvalType["DENSEPOSE_EVALUATION.TYPE"]
        Storage["DENSEPOSE_EVALUATION.STORAGE"]
        DistInf["DENSEPOSE_EVALUATION.DISTRIBUTED_INFERENCE"]
        MinIOU["DENSEPOSE_EVALUATION.MIN_IOU_THRESHOLD"]
    end
    
    subgraph "Evaluator Selection"
        IOUType["TYPE = 'iou'"]
        CSEType["TYPE = 'cse'"]
    end
    
    subgraph "Storage Options"
        NoStorage["STORAGE = 'none'<br/>(in-memory, intensive)"]
        RAMStorage["STORAGE = 'ram'<br/>(per-process RAM)"]
        FileStorage["STORAGE = 'file'<br/>(disk-based)"]
    end
    
    subgraph "Evaluation Outputs"
        COCO["DensePoseCOCOEvaluator"]
        Metrics["AP, AR metrics"]
        MeshAlign["Mesh alignment metrics<br/>(CSE only, if enabled)"]
    end
    
    EvalType --> IOUType
    EvalType --> CSEType
    Storage --> NoStorage
    Storage --> RAMStorage
    Storage --> FileStorage
    
    IOUType --> COCO
    CSEType --> COCO
    COCO --> Metrics
    CSEType --> MeshAlign
```

**Sources:** [projects/DensePose/densepose/config.py:21-48](), [projects/DensePose/densepose/__init__.py:15]()

### Evaluation Types

**IUV Evaluation (`TYPE = "iou"`)**:
- Evaluates body part segmentation and UV coordinate predictions
- Uses geodesic point similarity (GPS) metrics
- Computes per-body-part accuracy

**CSE Evaluation (`TYPE = "cse"`)**:
- Evaluates embedding-based predictions
- Can optionally evaluate mesh alignment with `EVALUATE_MESH_ALIGNMENT`
- Measures correspondence quality across meshes

**Sources:** [projects/DensePose/densepose/config.py:21-48]()

### Storage Strategies

DensePose evaluation supports three storage strategies to manage memory usage:

| Storage Type | Memory Usage | I/O Overhead | Use Case |
|-------------|--------------|--------------|----------|
| `"none"` | High | None | Small datasets, sufficient memory |
| `"ram"` | Medium | Low | Medium datasets, distributed evaluation |
| `"file"` | Low | High | Large datasets, limited memory |

**Distributed vs Non-distributed Inference:**
- `DISTRIBUTED_INFERENCE = True`: Faster but may require more RAM
- `DISTRIBUTED_INFERENCE = False`: Slower but avoids RAM OOM issues

**Sources:** [projects/DensePose/densepose/config.py:28-43](), [projects/DensePose/densepose/data/build.py:494-495]()

### Mesh Alignment Evaluation

For CSE models, mesh alignment can be evaluated by setting:
```python
cfg.DENSEPOSE_EVALUATION.EVALUATE_MESH_ALIGNMENT = True
cfg.DENSEPOSE_EVALUATION.MESH_ALIGNMENT_MESH_NAMES = ["smpl_27554", "chimp_5029"]
```

This measures how well the learned embeddings align vertices across different mesh templates.

**Sources:** [projects/DensePose/densepose/config.py:44-47]()

---

## Summary

DensePose extends Detectron2 with specialized components for dense human pose estimation:

**Key Features:**
- **Dual Approaches**: Chart-based IUV and embedding-based CSE
- **Flexible Data Pipeline**: Multi-dataset training with category mapping
- **Bootstrap Training**: Pseudo-label generation from model predictions
- **Modular Design**: Registry-based predictors and losses
- **Advanced Training**: Cycle consistency losses, confidence learning
- **Efficient Evaluation**: Multiple storage strategies for different scales

**Main Entry Points:**
- Configuration: `add_densepose_config()` in [projects/DensePose/densepose/config.py:272-278]()
- Training: `Trainer` in [projects/DensePose/train_net.py:38-62]()
- Data Loading: `build_detection_train_loader()` in [projects/DensePose/densepose/data/build.py:428-461]()
- Evaluation: `DensePoseCOCOEvaluator` in [projects/DensePose/densepose/__init__.py:15]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install_linux_gpu_dep/action.yml](.github/actions/install_linux_gpu_dep/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This page covers the development infrastructure, testing framework, and tools for contributing to Detectron2. It provides guidance on setting up development environments, running tests, and understanding the codebase's development practices.

For information about CI/CD pipelines and Docker environments, see [CI/CD and Docker](#11.1).

## Development Environment Setup

Detectron2 provides multiple ways to set up development environments, with support for both local development and containerized environments.

### Local Development Setup

The primary development setup involves building Detectron2 from source with development dependencies. The build process includes compiling custom CUDA kernels and C++ extensions that are essential for performance.

```bash
# Install with development dependencies
pip install -e .[all]

# Verify installation and collect environment info
python -m detectron2.utils.collect_env
```

### Docker Development Environment

A containerized development environment is available that includes all necessary dependencies and CUDA support. The Docker setup creates a non-root user environment suitable for development work.

**Docker Development Environment**
```mermaid
graph TD
    A["nvidia/cuda:11.1.1-cudnn8-devel-ubuntu18.04"] --> B["System Dependencies<br/>python3-opencv, git, ninja-build"]
    B --> C["User Setup<br/>appuser (non-root)"]
    C --> D["Python Environment<br/>pip, torch, torchvision"]
    D --> E["Detectron2 Build<br/>FORCE_CUDA=1"]
    E --> F["Development Ready<br/>detectron2_repo"]
```

Sources: [docker/Dockerfile:1-48]()

## Testing Infrastructure

Detectron2 employs a comprehensive testing framework that covers unit tests, integration tests, and cross-platform compatibility testing.

### Test Organization

The testing infrastructure is organized into several categories:

| Test Category | Location | Purpose |
|---------------|----------|---------|
| Layer Tests | `tests/layers/` | Test custom layers and operations |
| Data Tests | `tests/data/` | Test data loading and processing |
| Model Tests | `tests/modeling/` | Test model architectures |
| Integration Tests | `tests/` | End-to-end functionality tests |

### Test Execution Framework

The test suite uses `pytest` with parallel execution support through `pytest-xdist`. Tests are designed to work across different platforms and GPU configurations.

**Testing Pipeline Architecture**
```mermaid
graph TB
    A["Test Discovery<br/>pytest"] --> B["Platform Matrix<br/>Linux/macOS/Windows"]
    B --> C["PyTorch Version Matrix<br/>1.13.1, 2.2.2"]
    C --> D["Execution Environment"]
    
    D --> E["CPU Tests<br/>ubuntu-latest"]
    D --> F["GPU Tests<br/>4-core-ubuntu-gpu-t4"]
    D --> G["macOS Tests<br/>macos-latest"]
    D --> H["Windows Tests<br/>windows-latest"]
    
    E --> I["Test Results<br/>pytest-xdist -n 4"]
    F --> I
    G --> I
    H --> I
```

Sources: [.github/workflows/workflow.yml:10-243](), [tests/layers/test_blocks.py:16-52](), [tests/data/test_coco.py:77-140]()

### Key Test Utilities

The testing framework includes specialized utilities for testing computer vision models:

- **Dataset Testing**: Mock datasets and COCO format validation in [tests/data/test_coco.py:14-75]()
- **Layer Testing**: Custom layer validation including FP16 support in [tests/layers/test_blocks.py:25-41]()
- **Evaluation Testing**: Metric computation and API compatibility testing in [tests/data/test_coco_evaluation.py:20-125]()

## Code Quality and Linting

Detectron2 enforces code quality through automated linting and formatting tools integrated into the CI pipeline.

### Linting Tools Configuration

| Tool | Version | Purpose |
|------|---------|---------|
| `flake8` | 6.1.0 | Style guide enforcement |
| `isort` | 4.3.21 | Import sorting |
| `black` | 24.4.2 | Code formatting |

### Code Quality Pipeline

The linting process runs on every pull request and commit to ensure consistent code style:

```bash
# Import sorting check
isort -c -sp .

# Code formatting check  
black -l 100 --check .

# Style guide enforcement
flake8 .
```

Sources: [.github/workflows/workflow.yml:28-34]()

## Distributed Development Tools

Detectron2 provides robust utilities for developing and testing distributed training scenarios.

### Multi-Process Launch System

The `launch` function in `detectron2.engine.launch` provides a unified interface for starting multi-process training jobs with proper process group initialization.

**Distributed Launch Architecture**
```mermaid
graph TD
    A["launch()<br/>detectron2.engine.launch"] --> B{"World Size > 1?"}
    B -->|Yes| C["mp.start_processes<br/>_distributed_worker"]
    B -->|No| D["main_func(*args)"]
    
    C --> E["Process Initialization"]
    E --> F["dist.init_process_group<br/>NCCL/GLOO backend"]
    F --> G["comm.create_local_process_group<br/>Per-machine groups"]
    G --> H["torch.cuda.set_device<br/>GPU assignment"]
    H --> I["comm.synchronize<br/>Barrier sync"]
    I --> J["main_func(*args)"]
```

Sources: [detectron2/engine/launch.py:27-124]()

### Communication Utilities

The `detectron2.utils.comm` module provides distributed communication primitives that abstract PyTorch's distributed operations:

- **Process Group Management**: Functions like `get_world_size()`, `get_rank()`, and `get_local_rank()` in [detectron2/utils/comm.py:21-99]()
- **Data Gathering**: `all_gather()` and `gather()` for collecting data across processes in [detectron2/utils/comm.py:138-193]()
- **Synchronization**: `synchronize()` for barrier operations in [detectron2/utils/comm.py:106-124]()

### Distributed Batch Normalization

For distributed training development, Detectron2 includes `NaiveSyncBatchNorm` as a reference implementation that handles edge cases in distributed batch normalization:

```python
# Custom sync BN for development/debugging
NaiveSyncBatchNorm(channels, stats_mode="N")
```

Sources: [detectron2/layers/batch_norm.py:200-284]()

## Development Configuration

### Test Dataset Preparation

For development and testing, Detectron2 provides a script to download minimal test datasets:

```bash
# Download COCO val2017_100 (100 images subset)
./datasets/prepare_for_tests.sh
```

This creates a lightweight dataset for rapid testing and development iterations.

### Environment Variables

Key environment variables for development:

| Variable | Purpose |
|----------|---------|
| `DETECTRON2_DATASETS` | Path to test datasets |
| `FORCE_CUDA` | Force CUDA compilation in Docker |
| `TORCH_CUDA_ARCH_LIST` | CUDA architectures to build for |
| `FVCORE_CACHE` | Model cache directory |

Sources: [datasets/prepare_for_tests.sh:1-32](), [.github/workflows/workflow.yml:50-52]()

## Debugging and Development Utilities

### Environment Collection

The `detectron2.utils.collect_env` module provides comprehensive environment information for debugging:

```bash
python -m detectron2.utils.collect_env
```

This collects information about Python version, PyTorch installation, CUDA setup, and Detectron2 configuration.

### Batch Normalization Debugging

The codebase includes utilities for converting between different batch normalization types during development:

- `FrozenBatchNorm2d.convert_frozen_batchnorm()` for freezing BN layers
- `FrozenBatchNorm2d.convert_frozenbatchnorm2d_to_batchnorm2d()` for quantization compatibility

Sources: [detectron2/layers/batch_norm.py:102-166]()

This development infrastructure ensures robust, reproducible development workflows while supporting the complex requirements of computer vision model development and distributed training.

---

# Page: CI/CD and Docker

# CI/CD and Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install_linux_gpu_dep/action.yml](.github/actions/install_linux_gpu_dep/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This document covers Detectron2's continuous integration and deployment (CI/CD) infrastructure and Docker containerization setup. The CI/CD system ensures code quality through automated testing across multiple platforms and PyTorch versions, while the Docker environment provides a standardized development and deployment container.

For information about model deployment and export formats, see [Deployment](#8). For details about the testing framework and individual test files, see [Development](#11).

## CI/CD Pipeline Overview

Detectron2 uses GitHub Actions for continuous integration, implementing a comprehensive testing strategy that validates code across multiple operating systems, Python versions, and PyTorch configurations. The pipeline automatically runs on pull requests and commits to the main repository.

```mermaid
graph TD
    A["GitHub Event"] --> B["workflow.yml"]
    B --> C["linter"]
    B --> D["macos_tests"]
    B --> E["linux_gpu_tests"]
    B --> F["linux_cpu_tests"]
    B --> G["windows_cpu_tests"]
    
    C --> H["Code Quality Checks"]
    D --> I["macOS Compatibility"]
    E --> J["GPU Functionality"]
    F --> K["CPU Compatibility"]
    G --> L["Windows Compatibility"]
    
    H --> M["flake8"]
    H --> N["isort"]
    H --> O["black"]
    
    I --> P["PyTorch 1.13.1/2.2.2"]
    J --> P
    K --> P
    L --> P
    
    P --> Q["Test Results"]
```

**CI/CD Pipeline Flow**

Sources: [.github/workflows/workflow.yml:1-243]()

## GitHub Actions Workflow Structure

The main workflow is defined in [.github/workflows/workflow.yml:1-243]() and consists of five parallel jobs that test different aspects of the codebase:

### Linting Job

The `linter` job enforces code quality standards using three tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `flake8` | 6.1.0 | Python code linting and style checking |
| `isort` | 4.3.21 | Import statement sorting and organization |
| `black` | 24.4.2 | Code formatting with 100-character line limit |

The linting process follows this sequence:
1. Install Python 3.9 and dependencies
2. Run `isort -c -sp .` to check import sorting
3. Run `black -l 100 --check .` to verify code formatting
4. Run `flake8 .` to check code style and detect potential issues

Sources: [.github/workflows/workflow.yml:10-34]()

### Testing Matrix Strategy

All test jobs use a matrix strategy to test multiple PyTorch versions:

```mermaid
graph LR
    A["Test Matrix"] --> B["PyTorch 1.13.1"]
    A --> C["PyTorch 2.2.2"]
    
    B --> D["torchvision 0.14.1"]
    C --> E["torchvision 0.17.2"]
    
    B --> F["CUDA 11-7"]
    C --> G["CUDA 12-5"]
    
    D --> H["Test Execution"]
    E --> H
    F --> H
    G --> H
```

**PyTorch Version Matrix**

Sources: [.github/workflows/workflow.yml:42-48](), [.github/workflows/workflow.yml:92-100]()

### Platform-Specific Testing

#### macOS Tests
- **Runner**: `macos-latest`
- **Python Version**: 3.8
- **Dependencies**: Installed via pip with caching enabled
- **Compiler**: Uses `clang`/`clang++` for C++ extensions
- **Test Command**: `python -m pytest -n 4 --durations=15 -sv tests/`

#### Linux GPU Tests  
- **Runner**: `4-core-ubuntu-gpu-t4`
- **GPU Support**: NVIDIA T4 with CUDA
- **Custom Actions**: Uses modular GitHub Actions from `.github/actions/`
- **Environment**: `DETECTRON2_DATASETS: ~/.torch/datasets`

#### Linux CPU Tests
- **Runner**: `ubuntu-latest` 
- **CPU-Only**: Tests CPU inference and training capabilities
- **Dependencies**: Same as GPU tests but without CUDA

#### Windows Tests
- **Runner**: `windows-latest`
- **Limitations**: Caching disabled due to Windows compatibility issues
- **Custom Actions**: Uses Windows-specific installation actions

Sources: [.github/workflows/workflow.yml:36-85](), [.github/workflows/workflow.yml:86-143](), [.github/workflows/workflow.yml:144-193](), [.github/workflows/workflow.yml:195-243]()

## Testing Infrastructure

### Custom GitHub Actions

The workflow delegates complex installation and testing steps to reusable custom actions:

```mermaid
graph TD
    A["Custom Actions"] --> B["install_linux_gpu_dep"]
    A --> C["install_linux_dep"]
    A --> D["install_detectron2"]
    A --> E["run_unittests"]
    A --> F["uninstall_tests"]
    A --> G["install_windows_dep"]
    A --> H["install_detectron2_win"]
    A --> I["run_unittests_win"]
    
    B --> J["CUDA Installation"]
    C --> K["PyTorch Dependencies"]
    D --> L["Detectron2 Build"]
    E --> M["Unit Test Execution"]
    F --> N["Post-uninstall Testing"]
    G --> O["Windows Dependencies"]
    H --> P["Windows Build"]
    I --> Q["Windows Testing"]
```

**GitHub Actions Architecture**

### Test Environment Setup

Each test job follows a standardized setup process:

1. **Checkout**: Uses `actions/checkout@v4` to get source code
2. **Python Setup**: Uses `actions/setup-python@v4` with Python 3.8
3. **Dependency Caching**: Uses `actions/cache@v4` with platform-specific cache keys
4. **Environment Collection**: Runs `python collect_env.py` for debugging
5. **Build and Install**: Compiles Detectron2 with platform-specific settings
6. **Dataset Preparation**: Executes `./datasets/prepare_for_tests.sh`
7. **Test Execution**: Runs pytest with parallel execution

Sources: [.github/workflows/workflow.yml:52-84](), [.github/workflows/workflow.yml:104-142]()

### Environment Variables

Key environment variables used across test jobs:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `DETECTRON2_DATASETS` | Dataset cache location | `~/.torch/datasets` |
| `PYTORCH_INDEX` | PyTorch package index | `https://download.pytorch.org/whl/cu118` |
| `FORCE_CUDA` | Force CUDA compilation in Docker | `"1"` |
| `FVCORE_CACHE` | Model cache directory | `"/tmp"` |

Sources: [.github/workflows/workflow.yml:50-51](), [.github/workflows/workflow.yml:101-103]()

## Docker Environment

### Base Image and System Setup

The Docker environment is defined in [docker/Dockerfile:1-48]() and provides a complete development environment:

```mermaid
graph TD
    A["nvidia/cuda:11.1.1-cudnn8-devel-ubuntu18.04"] --> B["System Dependencies"]
    B --> C["python3-opencv"]
    B --> D["ca-certificates"]
    B --> E["python3-dev"]
    B --> F["git"]
    B --> G["wget"] 
    B --> H["sudo"]
    B --> I["ninja-build"]
    
    A --> J["Non-root User Setup"]
    J --> K["USER_ID=1000"]
    J --> L["appuser"]
    J --> M["sudo group"]
    
    A --> N["Python Environment"]
    N --> O["pip installation"]
    N --> P["PyTorch 1.10"]
    N --> Q["torchvision 0.11.1"]
    
    A --> R["Detectron2 Build"]
    R --> S["git clone"]
    R --> T["FORCE_CUDA=1"]
    R --> U["TORCH_CUDA_ARCH_LIST"]
    R --> V["pip install -e"]
```

**Docker Build Process**

### User and Security Configuration

The Docker image implements security best practices:

1. **Non-root User**: Creates user `appuser` with UID 1000
2. **Sudo Access**: Configures passwordless sudo for development convenience
3. **Working Directory**: Sets `/home/appuser/detectron2_repo` as workspace
4. **PATH Configuration**: Adds user's local bin to PATH

Sources: [docker/Dockerfile:9-16]()

### CUDA Architecture Support

The Docker build supports multiple CUDA architectures for broad GPU compatibility:

```bash
TORCH_CUDA_ARCH_LIST="Kepler;Kepler+Tesla;Maxwell;Maxwell+Tegra;Pascal;Volta;Turing"
```

This ensures the compiled binaries work across different GPU generations, though it increases build time significantly.

Sources: [docker/Dockerfile:29-34]()

### Dependencies and Installation

The Docker environment installs dependencies in layers for efficient caching:

| Layer | Components | Purpose |
|-------|------------|---------|
| System | `python3-opencv`, `ca-certificates`, `git` | Base system requirements |
| Python | `pip`, `tensorboard`, `cmake`, `onnx` | Python toolchain |
| PyTorch | `torch==1.10`, `torchvision==0.11.1` | Deep learning framework |
| External | `fvcore` from GitHub | Facebook core utilities |
| Detectron2 | Local build with `-e` flag | Main framework |

Sources: [docker/Dockerfile:17-36]()

### Usage Example

The Dockerfile includes a commented example for running inference:

```bash
# Download test image
wget http://images.cocodataset.org/val2017/000000439715.jpg -O input.jpg

# Run inference with Mask R-CNN
python3 demo/demo.py \
    --config-file configs/COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml \
    --input input.jpg --output outputs/ \
    --opts MODEL.WEIGHTS detectron2://COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x/137849600/model_final_f10217.pkl
```

Sources: [docker/Dockerfile:42-47]()

## Development Workflow Integration

### Continuous Integration Triggers

The CI system responds to multiple triggers:

```mermaid
graph LR
    A["Git Events"] --> B["push"]
    A --> C["pull_request"] 
    A --> D["schedule"]
    
    B --> E["All Branches"]
    C --> F["External PRs"]
    D --> G["Daily @ midnight"]
    
    E --> H["Repository Check"]
    F --> H
    G --> H
    
    H --> I["facebookresearch owner?"]
    I --> J["Run All Jobs"]
    I --> K["Run PR Jobs Only"]
```

**CI Trigger Logic**

The workflow includes a repository ownership check to prevent unnecessary runs on internal forks while ensuring external contributions are properly tested.

Sources: [.github/workflows/workflow.yml:2-6](), [.github/workflows/workflow.yml:12-13]()

### Caching Strategy

The CI system implements aggressive caching to reduce build times:

- **Python Packages**: Cached in `${{ env.pythonLocation }}/lib/python3.8/site-packages`
- **PyTorch Downloads**: Cached in `~/.torch`
- **Cache Keys**: Include OS, PyTorch version, and `setup.py` hash
- **Platform Differences**: Windows caching disabled due to compatibility issues

Sources: [.github/workflows/workflow.yml:59-65](), [.github/workflows/workflow.yml:220-228]()