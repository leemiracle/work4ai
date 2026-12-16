<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 1 Ultralytics YOLO Overview · fetched 2026-11-19 -->

# Ultralytics YOLO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/README.md](docs/README.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/models/index.md](docs/en/models/index.md)
- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
- [docs/en/yolov5/index.md](docs/en/yolov5/index.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/cfg/__init__.py](ultralytics/cfg/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the Ultralytics YOLO repository, covering its architecture, core components, supported model families, and deployment capabilities. The Ultralytics YOLO framework provides a unified API for state-of-the-art computer vision tasks, including object detection, instance segmentation, semantic segmentation, image classification, pose estimation, and oriented bounding box (OBB) detection.

For detailed information about specific subsystems:
- Core YOLO model operations (train/val/predict/export/track): see [Core YOLO System](#2)
- Neural network architecture and model variants: see [Neural Network Architecture](#3)
- Training infrastructure and workflows: see [Training System](#4)
- Inference and prediction pipelines: see [Inference and Prediction](#5)
- Data loading and augmentation: see [Data Processing Pipeline](#6)
- Pre-built CV solutions: see [Solutions and Applications](#7)
- Deployment and distribution: see [Deployment and Distribution](#8)

## Repository Structure

The Ultralytics YOLO repository is organized into modular packages to separate concerns between model definition, execution engines, and utility functions:

| Package | Purpose |
|---------|---------|
| `ultralytics/` | Root package containing core modules and lazy-loading logic [ultralytics/__init__.py:1-53](). |
| `ultralytics/engine/` | Core execution engines for training, validation, prediction, and export [ultralytics/engine/model.py:32-81](). |
| `ultralytics/nn/` | Neural network architectures, task-specific models, and functional backends [ultralytics/nn/autobackend.py:15-36](). |
| `ultralytics/data/` | Data processing pipeline, including loaders, datasets, and augmentations [ultralytics/engine/exporter.py:81-83](). |
| `ultralytics/models/` | Specialized model implementations (YOLO, SAM, RT-DETR, YOLO-World, etc.) [ultralytics/__init__.py:20](). |
| `ultralytics/utils/` | Shared utilities for metrics, plotting, system checks, and hardware abstractions [ultralytics/utils/__init__.py:61-108](). |
| `ultralytics/cfg/` | Configuration management, default parameters (`default.yaml`), and CLI entry points [ultralytics/cfg/__init__.py:59-96](). |
| `ultralytics/hub/` | Integration with the Ultralytics HUB cloud platform [ultralytics/utils/checks.py:77-100](). |
| `ultralytics/solutions/` | High-level applications built on top of the inference engine [ultralytics/cfg/__init__.py:39-56](). |

**Sources:** [ultralytics/__init__.py:1-53](), [pyproject.toml:4-11](), [ultralytics/engine/exporter.py:77-102](), [ultralytics/engine/model.py:32-81](), [ultralytics/cfg/__init__.py:1-179]()

## System Architecture Overview

The following diagram bridges the natural language concepts of the framework to the specific code entities that implement them.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "UserInterfaces"
        CLI["CLI: yolo command<br/>ultralytics.cfg:_YOLO_CLI_COMMAND"]
        PythonAPI["Python API: YOLO class<br/>ultralytics.engine.model:Model"]
        HUB["Ultralytics HUB<br/>ultralytics.hub:HUBTrainingSession"]
    end
    
    subgraph "CoreEngineLayer"
        Model["Model Interface<br/>ultralytics.engine.model:Model"]
        Trainer["Training Engine<br/>ultralytics.engine.trainer:BaseTrainer"]
        Validator["Validation Engine<br/>ultralytics.engine.validator:BaseValidator"]
        Predictor["Inference Engine<br/>ultralytics.engine.predictor:BasePredictor"]
        Exporter["Export Engine<br/>ultralytics.engine.exporter:Exporter"]
    end
    
    subgraph "NeuralNetworkLayer"
        Tasks["Task Models<br/>ultralytics.nn.tasks:BaseModel"]
        AutoBackend["Multi-Format Backend<br/>ultralytics.nn.autobackend:AutoBackend"]
        Modules["NN Modules<br/>ultralytics.nn.modules"]
    end
    
    subgraph "DataPipeline"
        Loaders["Data Loaders<br/>ultralytics.data.loaders"]
        Dataset["YOLO Dataset<br/>ultralytics.data.dataset:YOLODataset"]
        Augment["Augmentation Pipeline<br/>ultralytics.data.augment"]
    end
    
    CLI --> Model
    PythonAPI --> Model
    HUB --> Trainer
    
    Model --> Trainer
    Model --> Validator
    Model --> Predictor
    Model --> Exporter
    
    Trainer --> Tasks
    Validator --> Tasks
    Predictor --> AutoBackend
    Exporter --> Tasks
    
    Tasks --> Modules
    AutoBackend --> Modules
    
    Trainer --> Dataset
    Predictor --> Loaders
```

**Sources:** [ultralytics/__init__.py:19-44](), [ultralytics/nn/autobackend.py:92-145](), [ultralytics/engine/exporter.py:143-200](), [ultralytics/engine/trainer.py:28-72](), [ultralytics/engine/model.py:32-81]()

## User Interfaces

### Command Line Interface (CLI)

The `yolo` command is the primary entry point for terminal-based interaction. It follows a `TASK MODE ARGS` syntax [ultralytics/utils/__init__.py:132-138]().

- **MODES**: `train`, `val`, `predict`, `export`, `track`, `benchmark` [ultralytics/cfg/__init__.py:59]().
- **TASKS**: `detect`, `segment`, `semantic`, `depth`, `classify`, `pose`, `obb` [ultralytics/cfg/__init__.py:60]().
- **Configuration**: Defaults are driven by `ultralytics/cfg/default.yaml` [ultralytics/utils/__init__.py:70](). Arguments are validated and merged via `get_cfg` [ultralytics/cfg/__init__.py:201-205]().

### Python API

The Python API is centered around the `Model` class (and its aliases like `YOLO`). It provides a high-level, unified interface for all model operations [ultralytics/engine/model.py:32-81]().

```python
from ultralytics import YOLO

# Load a model (supports .pt, .yaml, and remote HUB models)
model = YOLO("yolo26n.pt") 

# Unified method calls
model.train(data="coco8.yaml")
model.val()
results = model.predict("bus.jpg")
model.export(format="onnx")
```

The root `ultralytics` package uses lazy loading via `__getattr__` to import model classes like `YOLO`, `YOLOWorld`, `YOLOE`, `NAS`, `SAM`, `FastSAM`, and `RTDETR` only when needed [ultralytics/__init__.py:39-47]().

**Sources:** [ultralytics/__init__.py:19-52](), [ultralytics/engine/model.py:32-105](), [ultralytics/cfg/__init__.py:59-87](), [ultralytics/utils/__init__.py:109-164]()

## Supported Model Families and Tasks

Ultralytics supports a wide range of state-of-the-art models beyond the standard YOLO lineage:

| Family | Key Characteristics | Supported Tasks |
|--------|---------------------|-----------------|
| **YOLO11 / YOLOv8** | Standard SOTA models | Detect, Segment, Pose, Classify, OBB |
| **YOLO26 / YOLO12** | Newest architecture variants with end-to-end NMS-free inference | Detect, Segment, Pose, OBB |
| **RT-DETR** | Real-time DEtection TRansformer | Detection |
| **SAM / SAM2 / SAM3** | Segment Anything Model | Promptable Segmentation |
| **YOLO-World** | Open-vocabulary detection | Zero-shot Detection |
| **YOLOE / NAS** | Specialized optimized models | Detection, Segmentation |

**Sources:** [ultralytics/__init__.py:20](), [pyproject.toml:29-33](), [ultralytics/engine/exporter.py:85-100](), [ultralytics/cfg/__init__.py:61-87]()

## Core System Components

### Execution Engines

The `ultralytics.engine` package contains the base logic for model operations:

- **BaseTrainer**: Manages the training loop, DDP setup, and optimization [ultralytics/engine/trainer.py:72-121]().
- **BaseValidator**: Handles post-training or standalone evaluation and metric calculation.
- **BasePredictor**: Orchestrates the inference pipeline: preprocess -> inference -> postprocess [ultralytics/engine/model.py:40-42]().
- **Exporter**: A dedicated engine for converting PyTorch models to 20+ different formats [ultralytics/engine/exporter.py:143-200]().

### AutoBackend and Inference

The `AutoBackend` class enables transparent inference across various hardware backends by detecting the model format from the file suffix (e.g., `.engine` for TensorRT, `.onnx` for ONNX Runtime) [ultralytics/nn/autobackend.py:92-145]().

**Diagram: Inference Data Flow and Backend Selection**
```mermaid
graph LR
    Input["Input Source<br/>(Image/Video/Stream)"]
    Predictor["BasePredictor<br/>ultralytics.engine.predictor"]
    AutoBackend["AutoBackend<br/>ultralytics.nn.autobackend"]
    
    subgraph "InferenceBackends"
        PT["PyTorchBackend<br/>.pt"]
        TRT["TensorRTBackend<br/>.engine"]
        OV["OpenVINOBackend<br/>_openvino_model"]
        ONNX["ONNXBackend<br/>.onnx"]
        TFL["TensorFlowBackend<br/>.tflite"]
    end
    
    Input --> Predictor
    Predictor -->|"setup_model()"| AutoBackend
    AutoBackend -->|"detect format"| PT
    AutoBackend --> TRT
    AutoBackend --> OV
    AutoBackend --> ONNX
    AutoBackend --> TFL
```

**Sources:** [ultralytics/nn/autobackend.py:147-171](), [ultralytics/engine/exporter.py:5-27](), [ultralytics/engine/model.py:138-143]()

## Export and Deployment

Ultralytics YOLO supports an extensive list of export formats, managed by the `Exporter` class [ultralytics/engine/exporter.py:143-200]().

| Format | Argument | Suffix | Optimization Args |
|--------|----------|--------|-------------------|
| PyTorch | - | `.pt` | - |
| TorchScript | `torchscript` | `.torchscript` | `quantize`, `nms`, `dynamic` |
| ONNX | `onnx` | `.onnx` | `simplify`, `dynamic`, `quantize`, `opset` |
| OpenVINO | `openvino` | `_openvino_model` | `quantize`, `half`, `nms` |
| TensorRT | `engine` | `.engine` | `quantize`, `dynamic`, `simplify` |
| CoreML | `coreml` | `.mlpackage` | `quantize`, `nms` |
| LiteRT (TFLite) | `litert` | `.tflite` | `quantize`, `half`, `nms` |
| RKNN | `rknn` | `_rknn_model` | `quantize` |
| DEEPX | `deepx` | `_deepx_model` | `quantize` |

**Sources:** [ultralytics/engine/exporter.py:143-200](), [tests/test_exports.py:52-73](), [ultralytics/cfg/__init__.py:185-197]()

## Technical Specifications

- **Version**: `8.4.128` [ultralytics/__init__.py:3]().
- **License**: AGPL-3.0 [pyproject.toml:32]().
- **Requirements**: Python >= 3.8, PyTorch >= 1.8.0 [pyproject.toml:31, 73]().
- **Hardware Support**: CPU, CUDA (NVIDIA), MPS (Apple), NPU (Huawei Ascend), Edge TPU, Jetson, Rockchip (RKNN), Axelera AI, and more [ultralytics/nn/autobackend.py:92-124](), [ultralytics/engine/exporter.py:101-119]().

**Sources:** [ultralytics/__init__.py:1-53](), [pyproject.toml:26-81](), [ultralytics/nn/autobackend.py:147-171](), [ultralytics/utils/torch_utils.py:40-62]()

---

