# Page: Ultralytics YOLO Overview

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

# Page: Core YOLO System

# Core YOLO System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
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

This page describes the **engine layer** of the Ultralytics package—the central orchestration layer that binds model loading, configuration, training, inference, validation, and export behind a single, unified Python API and CLI.

The engine layer sits between the user-facing interfaces (CLI and Python API) and the lower-level neural network components, data pipelines, and deployment backends. It is responsible for:

- Exposing a consistent `Model` interface regardless of the model variant (YOLO11, YOLO26, YOLO12, RT-DETR, etc.) or mode used.
- Parsing, validating, and merging configuration via `cfg/default.yaml` and user overrides.
- Dispatching operations to task-specific trainers, validators, predictors, and exporters.
- Selecting the correct inference backend at runtime for any supported model file format.

For details on specific subsystems, see the child pages:
- [YOLO Model Class and Unified API](#2.1) — Documents the `Model` class and the dispatch logic for specialized subclasses like `YOLOWorld`.
- [Model Lifecycle Operations](#2.2) — Explains the transition between `train`, `val`, `predict`, and `export` modes.
- [Model Export System](#2.3) — Details the `Exporter` class and the 27+ supported output formats.
- [AutoBackend and Multi-Format Inference](#2.4) — Describes the dynamic runtime loading of inference engines for different file suffixes.

---

## Package Entry Point and Lazy Loading

The top-level `ultralytics` package utilizes a lazy import mechanism to minimize startup time and memory overhead. Model classes are only imported upon first access.

[ultralytics/__init__.py:39-47]()

The supported model names available for lazy loading are defined in the `MODELS` tuple:

```python
MODELS = ("YOLO", "YOLOWorld", "YOLOE", "NAS", "SAM", "FastSAM", "RTDETR", "LLM")
```
[ultralytics/__init__.py:20-20]()

The `__getattr__` function intercepts access to these names and dynamically imports them from `ultralytics.models`. To support IDE autocompletion, `__dir__` is extended to include these constants.

[ultralytics/__init__.py:39-52]()

**Sources:** [ultralytics/__init__.py:1-52]()

---

## Supported Tasks and Modes

The engine is architected around two primary dimensions: **Tasks** (the computer vision problem) and **Modes** (the operational stage).

| Dimension | Values |
|-----------|--------|
| `TASKS`   | `detect`, `segment`, `semantic`, `depth`, `classify`, `pose`, `obb` |
| `MODES`   | `train`, `val`, `predict`, `export`, `track`, `benchmark` |

[ultralytics/cfg/__init__.py:59-60]()

The configuration system uses mapping dictionaries to associate these tasks with default datasets, pretrained weights, and primary evaluation metrics.

| Mapping | Purpose | Example |
|---------|---------|---------|
| `TASK2DATA` | Task to default dataset YAML | `detect` → `coco8.yaml` |
| `TASK2MODEL` | Task to default weights | `pose` → `yolo26n-pose.pt` |
| `TASK2METRIC` | Task to primary metric key | `classify` → `metrics/accuracy_top1` |

[ultralytics/cfg/__init__.py:61-96]()

**Sources:** [ultralytics/cfg/__init__.py:59-96](), [ultralytics/engine/model.py:14-14](), [ultralytics/utils/benchmarks.py:43-43]()

---

## Configuration System

All engine operations are driven by a unified configuration produced by `get_cfg()`. This system merges the global `cfg/default.yaml` with user-provided overrides and performs strict validation.

**Configuration Management:**
- `get_cfg`: Loads and merges configurations from YAML files or dict overrides. [ultralytics/cfg/__init__.py:14-14]()
- `check_cfg`: Validates merged arguments against expected types (e.g., `CFG_FLOAT_KEYS`). [ultralytics/cfg/__init__.py:202-205]()
- `DEFAULT_CFG_PATH`: Points to the central configuration file. [ultralytics/utils/__init__.py:70-70]()

**Sources:** [ultralytics/cfg/__init__.py:14-205](), [ultralytics/utils/__init__.py:70-70](), [ultralytics/engine/trainer.py:131-131]()

---

## Engine Layer Architecture

The following diagram maps the central code entities and their relationships, bridging natural language concepts to specific code symbols.

**Engine Layer: Code Entity Map**

```mermaid
graph TD
    subgraph "Entry_Points"
        A["ultralytics/__init__.py\n__getattr__ lazy import"]
        B["ultralytics/utils/__init__.py\nDEFAULT_CFG_PATH"]
    end

    subgraph "Unified_API"
        C["engine/model.py\nModel class"]
    end

    subgraph "Lifecycle_Controllers"
        F["engine/trainer.py\nBaseTrainer"]
        G["engine/model.py\nModel.predict()"]
        H["engine/model.py\nModel.val()"]
        I["engine/exporter.py\nExporter class"]
    end

    subgraph "Inference_Runtime"
        J["nn/autobackend.py\nAutoBackend (nn.Module)"]
    end

    subgraph "Model_Graph"
        K["nn/tasks.py\nBaseModel & DetectionModel"]
    end

    A -->|"loads"| C
    B -->|"merges into"| C
    C -->|".train()"| F
    C -->|".predict()"| G
    C -->|".val()"| H
    C -->|".export()"| I
    G -->|"instantiates"| J
    J -->|"wraps"| K
    F -->|"optimizes"| K
```

**Sources:** [ultralytics/engine/model.py:32-81](), [ultralytics/engine/trainer.py:72-121](), [ultralytics/engine/exporter.py:144-165](), [ultralytics/nn/autobackend.py:92-145](), [ultralytics/nn/tasks.py:16-16]()

---

## The `Model` Class

The `Model` class in `ultralytics/engine/model.py` serves as the primary entry point for the Python API. It extends `torch.nn.Module` to maintain compatibility with the PyTorch ecosystem while providing high-level methods for the YOLO lifecycle.

[ultralytics/engine/model.py:32-81]()

The constructor handles diverse model sources:
- **Triton Models**: Configures remote inference via `is_triton_model`. [ultralytics/engine/model.py:123-126]()
- **Local Files**: Resolves `.yaml` for new architectures via `_new()` or `.pt` for existing weights via `_load()`. [ultralytics/engine/model.py:130-133]()
- **Callable Interface**: The `__call__` method acts as an alias for `predict()`. [ultralytics/engine/model.py:138-143]()

**Sources:** [ultralytics/engine/model.py:32-143]()

---

## Operation Dispatch

The `Model` class acts as a dispatcher, delegating complex logic to specialized engine components based on the user's requested mode.

**Operation Dispatch: Model to Subsystems**

```mermaid
flowchart LR
    M["Model (engine/model.py)"]

    M -->|".train()"| T["BaseTrainer\n(engine/trainer.py)"]
    M -->|".predict()"| P["BasePredictor\n(engine/predictor.py)"]
    M -->|".val()"| V["BaseValidator\n(engine/validator.py)"]
    M -->|".export()"| E["Exporter\n(engine/exporter.py)"]
    M -->|".benchmark()"| BK["benchmark()\n(utils/benchmarks.py)"]

    T -->|"optimizes"| NN["BaseModel\n(nn/tasks.py)"]
    E -->|"invokes"| FMT["export_onnx()\nexport_engine()\nexport_litert()"]
```

**Sources:** [ultralytics/engine/model.py:62-68](), [ultralytics/engine/trainer.py:72-121](), [ultralytics/engine/exporter.py:144-165](), [ultralytics/utils/benchmarks.py:63-95]()

---

## Infrastructure Components

### Training and Optimization
`BaseTrainer` handles the boilerplate of deep learning: DDP synchronization, checkpointing to `weights/best.pt`, and Automatic Mixed Precision (AMP). It supports the `MuSGD` optimizer for specialized convergence.

[ultralytics/engine/trainer.py:72-121](), [ultralytics/optim/__init__.py:5]()

### Export Registry
The `Exporter` supports 27+ formats (from PyTorch to Huawei Ascend), with metadata (suffix, CPU/GPU support) managed in `export_formats()`. It handles complex conversions like `int8` quantization and `dynamic` shape support.

[ultralytics/engine/exporter.py:5-27](), [ultralytics/engine/exporter.py:144-165]()

### Multi-Format Inference (`AutoBackend`)
`AutoBackend` provides a transparent interface for inference. It maps file suffixes (e.g., `.onnx`, `.engine`, `.tflite`) to specialized backend classes like `ONNXBackend` or `TensorRTBackend` via a `_BACKEND_MAP`, ensuring that `model(input)` works regardless of the source format.

[ultralytics/nn/autobackend.py:92-145](), [ultralytics/nn/autobackend.py:147-171]()

**Sources:** [ultralytics/engine/trainer.py:72-121](), [ultralytics/engine/exporter.py:144-165](), [ultralytics/nn/autobackend.py:92-171]()

---

# Page: YOLO Model Class and Unified API

# YOLO Model Class and Unified API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/models/llm.md](docs/en/models/llm.md)
- [docs/en/models/sam-3.md](docs/en/models/sam-3.md)
- [docs/en/models/yolo-world.md](docs/en/models/yolo-world.md)
- [docs/en/models/yolo26.md](docs/en/models/yolo26.md)
- [docs/en/models/yoloe.md](docs/en/models/yoloe.md)
- [docs/en/reference/models/llm.md](docs/en/reference/models/llm.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/models/__init__.py](ultralytics/models/__init__.py)
- [ultralytics/models/llm.py](ultralytics/models/llm.py)
- [ultralytics/models/yolo/__init__.py](ultralytics/models/yolo/__init__.py)
- [ultralytics/models/yolo/model.py](ultralytics/models/yolo/model.py)
- [ultralytics/models/yolo/yoloe/predict.py](ultralytics/models/yolo/yoloe/predict.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

This page documents the `Model` base class in `ultralytics/engine/model.py` and the `YOLO` subclass in `ultralytics/models/yolo/model.py`. Together, these two classes form the primary Python interface for all YOLO operations: loading models, running predictions, training, validation, export, and benchmarking.

Topics covered here:
- How model classes are lazily exported from the `ultralytics` package.
- The `Model` class: its attributes, initialization routing, and complete method surface.
- The dispatch logic in `YOLO.__init__` that transparently redirects to `YOLOWorld` or `YOLOE` subclasses.
- How `task_map` connects task strings to concrete model, trainer, validator, and predictor classes.

For how training and validation pipelines execute once a method is called, see [Model Lifecycle Operations](2.2). For the neural network architectures that `Model` wraps, see [Model Architecture and Task Variants](3.1). For the multi-format inference backend that `.pt`, `.onnx`, `.engine`, and other model files are routed through, see [AutoBackend and Multi-Format Inference](2.4).

---

## Package-Level Lazy Loading

The `ultralytics` package exports model classes lazily to reduce initial import time and memory overhead. The file `ultralytics/__init__.py` defines a `MODELS` tuple and a module-level `__getattr__` function. On first access to any name in `MODELS`, the function calls `importlib.import_module("ultralytics.models")` and returns the attribute from that module.

The `__dir__` override includes the lazy names so IDEs show autocomplete for classes like `YOLO`, `YOLOWorld`, `YOLOE`, `NAS`, `SAM`, `FastSAM`, `RTDETR`, and `LLM`.

```python
from ultralytics import YOLO
# -> calls __getattr__("YOLO") [ultralytics/__init__.py:39-42]
# -> importlib.import_module("ultralytics.models").YOLO
# -> returns ultralytics.models.yolo.model.YOLO
```

The `TYPE_CHECKING` block provides static type hints for tools like mypy without triggering the actual import at runtime.

Sources: [ultralytics/__init__.py:20-52](), [ultralytics/models/__init__.py]()

---

## The `Model` Base Class

### Role

`Model` (defined in `ultralytics/engine/model.py`) extends `torch.nn.Module` and provides a single, consistent interface regardless of model type or task. All user-visible model objects (`YOLO`, `YOLOWorld`, `YOLOE`, `NAS`, `SAM`, `FastSAM`, `RTDETR`, `LLM`) are subclasses of `Model`.

### Key Attributes

| Attribute | Type | Description |
|---|---|---|
| `model` | `torch.nn.Module` | The underlying PyTorch neural network or inference backend |
| `task` | `str` | Task type: `detect`, `segment`, `classify`, `pose`, `obb`, `semantic`, `depth` |
| `callbacks` | `dict` | Lifecycle event callbacks initialized via `get_default_callbacks()` |
| `predictor` | `BasePredictor` | The predictor object, reused across repeated `predict()` calls |
| `trainer` | `BaseTrainer` | Created during `train()`, otherwise `None` |
| `ckpt` | `dict` | Checkpoint data when loaded from a `.pt` file |
| `cfg` | `str` | YAML config path if built from a `.yaml` architecture file |
| `ckpt_path` | `str` | Absolute path to the loaded checkpoint file |
| `overrides` | `dict` | User-supplied config overrides for trainer/predictor/validator |
| `metrics` | `dict` | Latest training or validation metrics |

Sources: [ultralytics/engine/model.py:32-81](), [ultralytics/engine/model.py:109-119](), [ultralytics/nn/tasks.py:16-17]()

---

### Initialization Routing

`Model.__init__` handles distinct source types for the `model` argument. After routing, it calls `del self.training` so that `self.training` calls fall through to `self.model.training` via standard PyTorch attribute lookup.

**Diagram: Model Initialization Source Routing**

```mermaid
flowchart TD
    A["Model.__init__(model, task, verbose)"]
    B{"isinstance(model, Model)?"}
    C["Copy __dict__, return immediately"]
    D{"is_hub_model(model)?"}
    E["HUBTrainingSession.create_session(model)\nReplace model with session.model_file"]
    F{"is_triton_model(model)?"}
    G["Set self.model_name = model\nSet task=detect, return"]
    H{"model.endswith(.yaml/.yml)?"}
    I["_new(cfg, task, verbose)\nBuild architecture from YAML"]
    J["_load(weights, task)\nLoad from checkpoint (.pt)"]

    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    D -->|"Yes"| E --> H
    D -->|"No"| F
    F -->|"Yes"| G
    F -->|"No"| H
    H -->|"Yes"| I
    H -->|"No"| J
```

Sources: [ultralytics/engine/model.py:83-136]()

#### `_new`: Build from YAML Architecture Config
`_new` is called when the input ends with `.yaml`. It uses `yaml_model_load` to parse the architecture definition and instantiates the matching `torch.nn.Module` class from `task_map[task]["model"]`. [ultralytics/engine/model.py:167-187]()

#### `_load`: Restore from Checkpoint
`_load` is called for `.pt` files. It uses `load_checkpoint` (from `ultralytics.nn.tasks`) to deserialize the model. Task, class names, and config overrides are extracted directly from the checkpoint's metadata. [ultralytics/engine/model.py:189-210]()

---

### Complete Method Surface

The `Model` class exposes a unified API for the entire computer vision lifecycle.

**Diagram: Model Public Methods and Downstream Logic**

```mermaid
flowchart LR
    M["Model instance"]

    M --> P["predict(source, stream, **kwargs)\n→ BasePredictor"]
    M --> T["train(data, epochs, **kwargs)\n→ BaseTrainer"]
    M --> V["val(data, **kwargs)\n→ BaseValidator"]
    M --> E["export(format, **kwargs)\n→ Exporter"]
    M --> B["benchmark(imgsz, **kwargs)\n→ benchmark() util"]
    M --> TR["track(source, persist, **kwargs)\n→ Predictor + Tracker"]
    M --> TU["tune(data, **kwargs)\n→ Tuner"]
    M --> I["info(detailed)\n→ model_info()"]
    M --> F["fuse()\n→ model.fuse()"]
```

| Method | Description | Target Implementation |
|---|---|---|
| `__call__` | Alias for `predict` | [ultralytics/engine/model.py:138-165]() |
| `predict` | Run inference on images/video | [ultralytics/engine/model.py:238-269]() |
| `train` | Train on a dataset | [ultralytics/engine/model.py:443-478]() |
| `val` | Validate on a dataset | [ultralytics/engine/model.py:313-339]() |
| `export` | Convert model to other formats | [ultralytics/engine/model.py:367-390]() |
| `track` | Object tracking with persistence | [ultralytics/engine/model.py:271-311]() |
| `benchmark` | Profile speed/accuracy across formats | [ultralytics/engine/model.py:341-365]() |
| `fuse` | Fuse Conv2d + BatchNorm2d | [ultralytics/engine/model.py:224-236]() |
| `info` | Log parameter count and FLOPs | [ultralytics/engine/model.py:212-222]() |

Sources: [ultralytics/engine/model.py:32-81](), [ultralytics/engine/model.py:238-478]()

---

## The `YOLO` Subclass and Dispatch Logic

### Role
`YOLO` (defined in `ultralytics/models/yolo/model.py`) is the primary user-facing class. It provides the concrete `task_map` for standard YOLO tasks and implements **Transparent Dispatch** to specialized subclasses.

### Dispatch Logic
`YOLO.__init__` inspects the model filename before calling `super().__init__`. If the name matches specific patterns, it constructs a specialized instance and replaces its own class and state with that instance.

- Stem contains `"-world"` -> dispatch to `YOLOWorld`.
- Stem contains `"yoloe"` -> dispatch to `YOLOE`.
- Metadata contains `"RTDETR"` -> dispatch to `RTDETR`.

**Diagram: YOLO Initialization Dispatch**

```mermaid
flowchart TD
    A["YOLO(\"yoloe-26n-seg.pt\")"]
    B["Path(model).stem"]
    C{"\"-world\" in stem?"}
    D["instantiate YOLOWorld"]
    E{"\"yoloe\" in stem?"}
    F["instantiate YOLOE"]
    G["super().__init__(model)"]
    H["self.__class__ = YOLOE\nself.__dict__ = instance.__dict__"]
    I{"RTDETR in head?"}
    J["instantiate RTDETR"]

    A --> B --> C
    C -->|"Yes"| D --> H
    C -->|"No"| E
    E -->|"Yes"| F --> H
    E -->|"No"| G --> I
    I -->|"Yes"| J --> H
```

Sources: [ultralytics/models/yolo/model.py:60-90]()

### `task_map`: Task Implementation Binding

The `YOLO` class overrides `task_map` to wire up tasks to implementation classes. When `Model.train()` is called, it looks up `self.task_map[self.task]["trainer"]` to know which trainer to instantiate.

| Task | Model Class | Trainer Class | Validator Class | Predictor Class |
|---|---|---|---|---|
| **detect** | `DetectionModel` | `DetectionTrainer` | `DetectionValidator` | `DetectionPredictor` |
| **segment** | `SegmentationModel` | `SegmentationTrainer` | `SegmentationValidator` | `SegmentationPredictor` |
| **classify** | `ClassificationModel` | `ClassificationTrainer` | `ClassificationValidator` | `ClassificationPredictor` |
| **pose** | `PoseModel` | `PoseTrainer` | `PoseValidator` | `PosePredictor` |
| **obb** | `OBBModel` | `OBBTrainer` | `OBBValidator` | `OBBPredictor` |
| **depth** | `DepthModel` | `DepthTrainer` | `DepthValidator` | `DepthPredictor` |
| **semantic** | `SemanticSegmentationModel` | `SemanticSegmentationTrainer` | `SemanticSegmentationValidator` | `SemanticSegmentationPredictor` |

Sources: [ultralytics/models/yolo/model.py:93-138]()

---

## Unified API Execution Flow

The following diagram traces the path from a user import to a running prediction, showing how the different classes and modules interact.

**Diagram: End-to-End Execution Flow**

```mermaid
flowchart TD
    U["User: from ultralytics import YOLO"]
    LAZY["ultralytics/__init__.py\n__getattr__('YOLO')"]
    YMOD["ultralytics/models/yolo/model.py\nYOLO class"]
    
    U --> LAZY --> YMOD
    
    INST["model = YOLO('yolo26n.pt')"]
    YMOD --> INST
    
    DISP["YOLO.__init__ dispatch logic"]
    LOAD["Model._load()\nload_checkpoint()"]
    
    INST --> DISP --> LOAD
    
    CALL["results = model('img.jpg')"]
    PRED["Model.predict()"]
    TASK["_smart_load('predictor')\n(via task_map)"]
    AB["AutoBackend(weights)\n(detects .pt, .onnx, etc)"]
    
    CALL --> PRED --> TASK --> AB
```

Sources: [ultralytics/__init__.py:39-42](), [ultralytics/engine/model.py:83-134](), [ultralytics/nn/autobackend.py:174-183]()

---

## Benchmark and Export Interface

The `Model` class provides direct access to the `Exporter` and `benchmark` utilities.

- **`export()`**: Calls the `Exporter` class in `ultralytics/engine/exporter.py`. It supports formats like `onnx`, `engine` (TensorRT), `openvino`, and `tflite`. [ultralytics/engine/exporter.py:144-200]()
- **`benchmark()`**: Calls the `benchmark` function in `ultralytics/utils/benchmarks.py`. It iterates through all supported export formats, runs inference, and calculates metrics (mAP/Accuracy) and speed (ms/image). [ultralytics/utils/benchmarks.py:63-120]()

Sources: [ultralytics/engine/model.py:341-390]()

---

# Page: Model Lifecycle Operations

# Model Lifecycle Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/models/yolo12.md](docs/en/models/yolo12.md)
- [docs/en/modes/train.md](docs/en/modes/train.md)
- [docs/en/modes/val.md](docs/en/modes/val.md)
- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
- [docs/en/reference/utils/torch_utils.md](docs/en/reference/utils/torch_utils.md)
- [docs/en/usage/cfg.md](docs/en/usage/cfg.md)
- [docs/model_data.py](docs/model_data.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/cfg/__init__.py](ultralytics/cfg/__init__.py)
- [ultralytics/cfg/default.yaml](ultralytics/cfg/default.yaml)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/autobatch.py](ultralytics/utils/autobatch.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

This document explains the complete lifecycle of YOLO models from creation through deployment, covering initialization, loading, training, validation, prediction, and benchmarking operations. It details how models transition between different operational states and how configuration drives these transitions.

For information about the unified API interface that orchestrates these operations, see [YOLO Model Class and Unified API](#2.1). For model export to deployment formats, see [Model Export System](#2.3). For multi-format model loading during inference, see [AutoBackend and Multi-Format Inference](#2.4).

## Model Lifecycle Overview

The YOLO model lifecycle consists of several distinct phases, each managed by specialized components in the engine layer. A model can be created from scratch, loaded from checkpoints, trained, validated, and used for predictions in a continuous workflow.

### Lifecycle Phases

Title: Model Lifecycle State Transitions
```mermaid
stateDiagram-v2
    [*] --> Creation: "Model()"
    Creation --> Initialized: "YAML config"
    Creation --> Loaded: ".pt weights"
    
    Initialized --> Training: "model.train()"
    Loaded --> Training: "model.train()"
    
    Training --> Checkpointed: "save checkpoint"
    Checkpointed --> Training: "resume"
    
    Training --> Validated: "model.val()"
    Loaded --> Validated: "model.val()"
    
    Training --> Inference: "model.predict()"
    Validated --> Inference: "model.predict()"
    Loaded --> Inference: "model.predict()"
    
    Inference --> Exported: "model.export()"
    Trained --> Exported: "model.export()"
    
    Exported --> [*]
    Inference --> [*]
```

Sources: [ultralytics/engine/model.py:53-67](), [ultralytics/engine/model.py:83-134]()

| Phase | Entry Point | Primary Component | Output |
|-------|-------------|-------------------|--------|
| Creation | `Model.__init__()` | `Model._new()`, `Model._load()` | `Model` instance |
| Training | `model.train()` | `BaseTrainer` | Trained weights, metrics |
| Validation | `model.val()` | `BaseValidator` | Validation metrics |
| Prediction | `model.predict()` | `BasePredictor` | `Results` objects |
| Export | `model.export()` | `Exporter` | Exported model file |
| Tracking | `model.track()` | `BasePredictor` + `Trackers` | Tracking results |
| Benchmarking | `model.benchmark()` | `benchmark()` | Performance metrics |

Sources: [ultralytics/engine/model.py:62-67](), [ultralytics/engine/model.py:83-134](), [ultralytics/utils/benchmarks.py:63-95]()

## Configuration Management

The model lifecycle is driven by a centralized configuration system defined in `ultralytics/cfg/default.yaml` [ultralytics/utils/__init__.py:70-70](). This file contains default values for all parameters across all modes (`train`, `val`, `predict`, `export`, `track`, `benchmark`) [ultralytics/cfg/__init__.py:59-60]().

### Argument Validation and Merging

Arguments are validated and merged using `get_cfg` and internal validation logic. The system ensures that types are correct and that conflicting arguments are resolved.

*   **Validation**: Keys are checked against typed sets such as `CFG_FLOAT_KEYS`, `CFG_INT_KEYS`, and `CFG_BOOL_KEYS` [ultralytics/cfg/__init__.py:202-230]().
*   **Merging**: User overrides provided via the Python API or CLI are merged with `DEFAULT_CFG` to produce a final `IterableSimpleNamespace` configuration object [ultralytics/cfg/__init__.py:524-540]().
*   **Quantization Aliases**: The system maps various precision strings (e.g., `int8`, `fp16`) to canonical integer bit-widths (8, 16, 32) via `QUANTIZE_ALIASES` [ultralytics/cfg/__init__.py:185-197]().

Sources: [ultralytics/cfg/__init__.py:59-230](), [ultralytics/cfg/__init__.py:524-540](), [ultralytics/utils/__init__.py:70-70]()

## Model Creation and Initialization

Models can be created through pathways including YAML configuration files, pretrained checkpoint files, or as Triton models. The `Model` class in `ultralytics/engine/model.py` handles all initialization scenarios [ultralytics/engine/model.py:83-134]().

### Creation Pathways

Title: Natural Language to Code: Model Initialization
```mermaid
graph TB
    Input["Model(model='yolo26n.pt')"]
    
    CheckType{"Check model type"}
    
    IsYAML["YAML config<br/>(.yaml, .yml)"]
    IsPT["Checkpoint file<br/>(.pt)"]
    IsTriton["Triton model<br/>(triton://...)"]
    
    NewModel["Model._new()"]
    LoadModel["Model._load()"]
    TritonSetup["Set model_name<br/>and task"]
    
    YamlLoad["yaml_model_load()"]
    TaskGuess["guess_model_task()"]
    LoadCheckpoint["load_checkpoint()"]
    
    FinalModel["Initialized Model<br/>with model.model,<br/>model.ckpt or model.cfg"]
    
    Input --> CheckType
    CheckType -->|".yaml/.yml"| IsYAML
    CheckType -->|".pt"| IsPT
    CheckType -->|"triton://"| IsTriton
    
    IsYAML --> NewModel
    IsPT --> LoadModel
    IsTriton --> TritonSetup
    
    NewModel --> YamlLoad
    NewModel --> TaskGuess
    
    LoadModel --> LoadCheckpoint
    LoadModel --> TaskGuess
    
    YamlLoad --> FinalModel
    LoadCheckpoint --> FinalModel
    TritonSetup --> FinalModel
```

Sources: [ultralytics/engine/model.py:83-134](), [ultralytics/nn/tasks.py:16-16]()

### Creating from YAML Configuration

When a YAML configuration file is provided, the `_new()` method creates a new model architecture from scratch using `yaml_model_load()` [ultralytics/engine/model.py:181-211](). This involves parsing the network structure into PyTorch modules.

### Loading from Pretrained Checkpoint

Loading from a `.pt` file uses the `_load()` method to restore both the model architecture and trained weights via `load_checkpoint()` [ultralytics/engine/model.py:213-246](). This method also attempts to `guess_model_task()` if the task is not explicitly provided [ultralytics/nn/tasks.py:16-16]().

## Training Lifecycle

Training is managed by the `BaseTrainer` class and its task-specific subclasses. The training lifecycle includes setup, epoch loops, validation, checkpointing, and early stopping.

### Training Initialization

Title: Training Lifecycle Flow
```mermaid
graph TB
    TrainCall["model.train(data='coco8.yaml')"]
    
    GetTrainer["model._get_trainer(overrides)"]
    TaskMap["TASK_MAP[model.task]"]
    CreateTrainer["DetectionTrainer(overrides)"]
    
    InitTrainer["BaseTrainer.__init__()"]
    CheckResume["check_resume(overrides)"]
    SelectDevice["select_device(args.device)"]
    GetSaveDir["get_save_dir(args)"]
    
    SetupTrain["trainer.train()"]
    SetupModel["trainer.setup_model()"]
    LoadOrCreate["Load checkpoint or<br/>create from YAML"]
    BuildOptimizer["trainer.build_optimizer()"]
    
    TrainLoop["_do_train()"]
    
    TrainCall --> GetTrainer
    GetTrainer --> TaskMap
    TaskMap --> CreateTrainer
    
    CreateTrainer --> InitTrainer
    InitTrainer --> CheckResume
    InitTrainer --> SelectDevice
    InitTrainer --> GetSaveDir
    
    GetTrainer --> SetupTrain
    SetupTrain --> SetupModel
    SetupModel --> LoadOrCreate
    SetupTrain --> BuildOptimizer
    
    SetupTrain --> TrainLoop
```

Sources: [ultralytics/engine/model.py:654-684](), [ultralytics/engine/trainer.py:72-158](), [ultralytics/engine/trainer.py:192-230]()

### Checkpoint Structure

Ultralytics checkpoints are dictionaries containing multiple components beyond just model weights, restored via `load_checkpoint` [ultralytics/nn/tasks.py:31-31]().

| Key | Type | Description |
|-----|------|-------------|
| `model` | `nn.Module` | Model architecture or state dict |
| `epoch` | `int` | Training epoch when saved [ultralytics/engine/trainer.py:89-89]() |
| `best_fitness` | `float` | Best validation metric achieved [ultralytics/engine/trainer.py:99-99]() |
| `ema` | `ModelEMA` | Exponential Moving Average state [ultralytics/engine/trainer.py:95-95]() |
| `optimizer` | `dict` | Optimizer state dict [ultralytics/engine/trainer.py:115-115]() |
| `args` | `SimpleNamespace` | Training configuration used [ultralytics/engine/trainer.py:79-79]() |

Sources: [ultralytics/engine/trainer.py:72-115](), [ultralytics/nn/tasks.py:31-31]()

## Validation Lifecycle

Validation is executed through task-specific `BaseValidator` subclasses. The `val()` method in `Model` dispatches the operation to the appropriate validator based on the model's task [ultralytics/engine/model.py:516-541]().

### Validation Flow

Title: Code Entity Space: Validation Pipeline
```mermaid
graph TB
    ValCall["Model.val()"]
    
    GetValidator["Model._get_validator()"]
    CreateValidator["BaseValidator subclass"]
    
    SetupValidator["validator() call"]
    
    SetModel["validator.model = model"]
    InitMetrics["validator.init_metrics()"]
    
    BatchLoop["for batch in dataloader"]
    Preprocess["validator.preprocess()"]
    InferBatch["validator.model()"]
    UpdateMetrics["validator.update_metrics()"]
    
    PostProcess["validator.finalize_metrics()"]
    
    ValCall --> GetValidator
    GetValidator --> CreateValidator
    CreateValidator --> SetupValidator
    
    SetupValidator --> SetModel
    SetModel --> InitMetrics
    
    InitMetrics --> BatchLoop
    BatchLoop --> Preprocess
    Preprocess --> InferBatch
    InferBatch --> UpdateMetrics
    
    UpdateMetrics --> PostProcess
```

Sources: [ultralytics/engine/model.py:516-541](), [ultralytics/engine/validator.py:112-156]()

## Prediction Lifecycle

Prediction (inference) is handled by the `BasePredictor` class. The `predict()` method supports multiple input source types and handles preprocessing, model execution (via `AutoBackend`), and postprocessing [ultralytics/engine/model.py:437-483]().

### Source Handling

The prediction system supports multiple input source types which are resolved into loaders.

| Source Type | Examples |
|-------------|----------|
| `image` | `image.jpg`, `PIL.Image`, `np.ndarray` |
| `video` | `video.mp4`, `directory/` |
| `stream` | `rtsp://...`, `0` (webcam) |
| `tensor` | `torch.Tensor` |

Sources: [ultralytics/engine/model.py:138-155](), [ultralytics/nn/autobackend.py:98-123]()

## Benchmarking Lifecycle

The `benchmark()` method in `ultralytics/utils/benchmarks.py` allows for speed and accuracy testing across different export formats. It iterates through various formats defined in `export_formats()` and evaluates each one [ultralytics/utils/benchmarks.py:63-95]().

### Benchmark Flow

1.  **Export**: The model is exported to the target format (e.g., ONNX, TensorRT) using the `export()` method [ultralytics/engine/exporter.py:144-200]().
2.  **Validation**: The exported model is evaluated on the validation dataset using the appropriate validator [ultralytics/utils/benchmarks.py:111-112]().
3.  **Profiling**: Inference time, file size, and accuracy metrics are measured and aggregated into a `polars.DataFrame` [ultralytics/utils/benchmarks.py:88-106]().

Sources: [ultralytics/engine/exporter.py:144-200](), [ultralytics/utils/benchmarks.py:63-112]()

---

# Page: Model Export System

# Model Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/end2end-detection.md](docs/en/guides/end2end-detection.md)
- [docs/en/guides/export-non-yolo-models.md](docs/en/guides/export-non-yolo-models.md)
- [docs/en/integrations/axelera.md](docs/en/integrations/axelera.md)
- [docs/en/integrations/executorch.md](docs/en/integrations/executorch.md)
- [docs/en/reference/utils/export/tensorflow.md](docs/en/reference/utils/export/tensorflow.md)
- [docs/macros/export-args.md](docs/macros/export-args.md)
- [docs/macros/export-table.md](docs/macros/export-table.md)
- [docs/macros/predict-args.md](docs/macros/predict-args.md)
- [docs/macros/train-args.md](docs/macros/train-args.md)
- [docs/macros/validation-args.md](docs/macros/validation-args.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/nn/backends/__init__.py](ultralytics/nn/backends/__init__.py)
- [ultralytics/nn/backends/base.py](ultralytics/nn/backends/base.py)
- [ultralytics/nn/backends/rknn.py](ultralytics/nn/backends/rknn.py)
- [ultralytics/nn/backends/tensorrt.py](ultralytics/nn/backends/tensorrt.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/export/__init__.py](ultralytics/utils/export/__init__.py)
- [ultralytics/utils/export/coreml.py](ultralytics/utils/export/coreml.py)
- [ultralytics/utils/export/engine.py](ultralytics/utils/export/engine.py)
- [ultralytics/utils/export/executorch.py](ultralytics/utils/export/executorch.py)
- [ultralytics/utils/export/imx.py](ultralytics/utils/export/imx.py)
- [ultralytics/utils/export/litert.py](ultralytics/utils/export/litert.py)
- [ultralytics/utils/export/mnn.py](ultralytics/utils/export/mnn.py)
- [ultralytics/utils/export/ncnn.py](ultralytics/utils/export/ncnn.py)
- [ultralytics/utils/export/openvino.py](ultralytics/utils/export/openvino.py)
- [ultralytics/utils/export/rknn.py](ultralytics/utils/export/rknn.py)
- [ultralytics/utils/export/tensorflow.py](ultralytics/utils/export/tensorflow.py)
- [ultralytics/utils/nms.py](ultralytics/utils/nms.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

The Model Export System provides functionality to convert YOLO models from PyTorch format to over 20 deployment formats optimized for different hardware platforms and inference engines. This system enables deployment of trained models to production environments including edge devices (NVIDIA Jetson, Raspberry Pi), mobile platforms (iOS, Android), cloud servers (TensorRT), and embedded AI accelerators (Axelera, RKNN).

This document covers the export engine architecture, the unified quantization system, and the conversion process. For information about loading and running exported models, see [AutoBackend and Multi-Format Inference](2.4).

## Supported Export Formats

The export system supports a vast array of formats, each optimized for specific deployment scenarios. Valid arguments for each format are returned by the `export_formats()` registry and enforced at runtime [ultralytics/engine/exporter.py:144-255]().

| Format | Argument | File Suffix | CPU | GPU | Valid Arguments |
|--------|----------|-------------|-----|-----|-----------------|
| PyTorch | - | `.pt` | ✓ | ✓ | — |
| TorchScript | `torchscript` | `.torchscript` | ✓ | ✓ | `batch`, `quantize`, `nms`, `dynamic` |
| ONNX | `onnx` | `.onnx` | ✓ | ✓ | `batch`, `data`, `dynamic`, `quantize`, `opset`, `simplify`, `nms`, `fraction` |
| OpenVINO | `openvino` | `_openvino_model/` | ✓ | - | `batch`, `data`, `dynamic`, `quantize`, `nms`, `fraction` |
| TensorRT | `engine` | `.engine` | - | ✓ | `batch`, `data`, `dynamic`, `quantize`, `opset`, `simplify`, `workspace`, `nms`, `fraction` |
| CoreML | `coreml` | `.mlpackage` | ✓ | - | `batch`, `dynamic`, `quantize`, `nms` |
| TF SavedModel | `saved_model` | `_saved_model/` | ✓ | ✓ | `batch`, `data`, `fraction`, `quantize`, `opset`, `keras`, `nms` |
| TF GraphDef | `pb` | `.pb` | ✓ | ✓ | `batch`, `opset` |
| LiteRT | `litert` | `.tflite` | ✓ | - | `batch`, `data`, `quantize`, `nms`, `fraction` |
| TF Edge TPU | `edgetpu` | `_edgetpu.tflite` | ✓ | - | `data`, `fraction`, `quantize` |
| PaddlePaddle | `paddle` | `_paddle_model/` | ✓ | ✓ | `batch` |
| MNN | `mnn` | `.mnn` | ✓ | ✓ | `batch`, `quantize` |
| NCNN | `ncnn` | `_ncnn_model/` | ✓ | ✓ | `batch`, `quantize` |
| RKNN | `rknn` | `_rknn_model/` | - | - | `batch`, `name` |
| ExecuTorch | `executorch` | `_executorch_model/` | ✓ | - | `batch` |
| Axelera AI | `axelera` | `_axelera_model/` | - | - | `batch`, `quantize`, `fraction`, `data` |
| DEEPX | `deepx` | `_deepx_model/` | - | - | `data`, `quantize`, `optimize` |
| Qualcomm QNN | `qnn` | `_qnn.onnx` | - | - | `batch`, `data`, `dynamic`, `fraction`, `quantize`, `nms` |
| Hailo | `hailo` | `_hailo_model/` | - | - | `batch`, `data`, `quantize`, `nms`, `fraction` |
| Huawei Ascend | `ascend` | `_ascend_model/` | - | - | `batch`, `data`, `quantize`, `nms`, `fraction` |

Sources: [ultralytics/engine/exporter.py:144-255]()

## Export System Architecture

The export system bridges high-level PyTorch models and specialized inference backends through a unified orchestration layer.

### Code Entity Space Mapping

```mermaid
graph TB
    subgraph "User Interface Space"
        CLI["yolo mode=export"]
        API["YOLO.export()"]
    end
    
    subgraph "Export Engine (ultralytics/engine/exporter.py)"
        Exporter["class Exporter"]
        Validate["Exporter.validate_args()"]
        Formats["function export_formats()"]
        
        subgraph "Internal Export Handlers"
            E_ONNX["Exporter.export_onnx()"]
            E_TRT["Exporter.export_engine()"]
            E_OV["Exporter.export_openvino()"]
            E_CML["Exporter.export_coreml()"]
            E_TF["Exporter.export_saved_model()"]
            E_IMX["Exporter.export_imx()"]
        end
    end

    subgraph "Utility & Backend Space"
        C_TRT["modelopt_quantize_onnx() in utils/export/engine.py"]
        C_TF["onnx2saved_model() in utils/export/tensorflow.py"]
        C_BEST["best_onnx_opset() in utils/export/engine.py"]
        AB["AutoBackend in nn/autobackend.py"]
    end

    CLI --> Exporter
    API --> Exporter
    Exporter --> Formats
    Exporter --> Validate
    Exporter --> E_ONNX
    Exporter --> E_TRT
    E_ONNX --> C_BEST
    E_ONNX --> C_TF
    E_TRT --> C_TRT
    E_OV --> E_ONNX
    E_IMX --> E_ONNX
    Exporter -.-> AB
```

Sources: [ultralytics/engine/exporter.py:257-319](), [ultralytics/engine/exporter.py:680-1108](), [ultralytics/utils/export/engine.py:51-76](), [ultralytics/nn/autobackend.py:92-145]()

## Core Export Workflow

The conversion process follows a sequence of validation, model standardization, and format-specific execution.

```mermaid
flowchart TD
    Start["Exporter.__call__()"] --> Parse["Parse 'format' Argument"]
    Parse --> Validate["validate_args() Check"]
    Validate --> Load["Load Model & Check Device"]
    Load --> Prep["Model Preparation:<br/>model.eval(), model.fuse()"]
    Prep --> Config["Configure Modules:<br/>Detect.export=True"]
    Config --> DryRun["Forward Pass Dry Run (x2)"]
    DryRun --> Meta["Generate Metadata Dictionary"]
    Meta --> Precision["Apply Precision (quantize)"]
    Precision --> ExportSeq["Execute Handler:<br/>export_onnx(), etc."]
    ExportSeq --> Finalize["Save Artifacts & Log Success"]
```

Sources: [ultralytics/engine/exporter.py:321-636](), [ultralytics/engine/exporter.py:496-510](), [ultralytics/engine/exporter.py:548-570]()

## The Exporter Class

The `Exporter` class [ultralytics/engine/exporter.py:257]() is the central orchestrator for all model conversions.

### Key Attributes
- `args`: Merged configuration from `default.yaml` and user overrides [ultralytics/engine/exporter.py:311]().
- `callbacks`: Event handlers for export lifecycle (e.g., `on_export_start`) [ultralytics/engine/exporter.py:312]().
- `model`: The PyTorch model being exported [ultralytics/engine/exporter.py:315]().
- `metadata`: Dictionary of model properties (names, task, version, stride) embedded in exports [ultralytics/engine/exporter.py:548-570]().

### Model Preparation Phase
Before conversion, the model is standardized to ensure compatibility:
1. **Fusion**: `model.fuse()` combines Convolutional and BatchNorm layers [ultralytics/engine/exporter.py:501]().
2. **Evaluation Mode**: `model.eval()` ensures deterministic behavior [ultralytics/engine/exporter.py:500]().
3. **Module Flags**: Sets `export=True` and `dynamic=True/False` on detection heads (`Detect`, `Segment`, `Pose`, `OBB`, etc.) to modify forward behavior (e.g., skipping NMS or coordinate scaling during export) [ultralytics/engine/exporter.py:511-528]().
4. **Input Setup**: Creates a dummy input tensor `im` based on `imgsz` and `batch` [ultralytics/engine/exporter.py:487-493]().

Sources: [ultralytics/engine/exporter.py:257-534](), [ultralytics/engine/model.py:61]()

## Export Arguments and Optimization

The export system utilizes a unified `quantize` argument to control model precision, replacing legacy `half` and `int8` flags [tests/test_exports.py:128-137]().

| Argument | Type | Description |
|----------|------|-------------|
| `quantize` | int/str | Requested precision: `8` (INT8), `16` (FP16), `32` (FP32), or specialized strings like `"w8a16"` [ultralytics/engine/exporter.py:414-433](). |
| `dynamic` | bool | Enables variable input dimensions for ONNX, TensorRT, and CoreML [ultralytics/engine/exporter.py:518](). |
| `simplify` | bool | Uses `onnxslim` to optimize the ONNX graph by folding constants and removing redundant nodes [ultralytics/engine/exporter.py:722](). |
| `nms` | bool | Adds Non-Maximum Suppression to the model graph for formats like CoreML or ONNX [ultralytics/engine/exporter.py:442-449](). |
| `end2end` | bool | Exports a model that produces final detections without external post-processing [ultralytics/engine/exporter.py:570](). |
| `opset` | int | ONNX opset version; determined automatically via `best_onnx_opset` if not provided [ultralytics/utils/export/engine.py:51-76](). |

### Quantization Mapping
The system canonicalizes various inputs to standard precision values:
- `8`, `"int8"`, `"w8a8"` -> `8` (INT8)
- `16`, `"half"`, `"fp16"`, `"w16a16"` -> `16` (FP16)
- `32`, `"fp32"`, `"w32a32"` -> `32` (FP32)

Sources: [ultralytics/engine/exporter.py:414-433](), [tests/test_exports.py:99-127]()

## Format-Specific Export Methods

### ONNX Export
`export_onnx()` [ultralytics/engine/exporter.py:680-756]() uses `torch.onnx.export`. It handles `dynamic_axes` for variable input sizes and embeds metadata into the ONNX `metadata_props`. It automatically selects the optimal opset (capped for INT8 quantization compatibility) [ultralytics/utils/export/engine.py:51-76]().

### TensorRT (Engine) Export
`export_engine()` [ultralytics/engine/exporter.py:824-918]() can use NVIDIA ModelOpt for strongly-typed builds in TensorRT 11+. It supports `quantize=16` via `autocast` and `quantize=8` via explicit Q/DQ nodes with calibration data provided by `data` [ultralytics/utils/export/engine.py:126-173]().

### OpenVINO Export
`export_openvino()` [ultralytics/engine/exporter.py:758-822]() converts models to OpenVINO IR. For `quantize=8`, it utilizes the Neural Network Compression Framework (NNCF) for Post-Training Quantization (PTQ) [ultralytics/engine/exporter.py:797]().

### TensorFlow Formats
TensorFlow exports follow a conversion chain: PyTorch -> ONNX -> SavedModel -> TFLite.
- `export_saved_model()` [ultralytics/engine/exporter.py:920-1024]()
- `export_tflite()` [ultralytics/engine/exporter.py:1026-1108]() handles INT8 quantization for Edge TPU and mobile deployment.

Sources: [ultralytics/engine/exporter.py:680-1108](), [ultralytics/utils/export/engine.py:126-173]()

## Metadata and Validation

Every exported model contains metadata to allow `AutoBackend` to load it correctly without requiring external YAML files or class names.

```mermaid
graph LR
    subgraph "Metadata Content"
        M1["Model Stride"]
        M2["Task (detect/pose/etc)"]
        M3["Class Names"]
        M4["Input Image Size"]
        M5["Model Version"]
    end
    
    subgraph "Storage Mechanism"
        S1["ONNX Metadata Props"]
        S2["TorchScript extra_files"]
        S3["OpenVINO metadata.yaml"]
        S4["TensorRT embedded JSON"]
    end

    M1 & M2 & M3 & M4 & M5 --> S1 & S2 & S3 & S4
```

Sources: [ultralytics/engine/exporter.py:548-570](), [ultralytics/engine/exporter.py:734-743](), [ultralytics/nn/autobackend.py:92-145]()

## Integration with YOLO API

The `Model.export()` method in `engine/model.py` is the primary entry point for users. It instantiates the `Exporter` class and handles the transition from a PyTorch `nn.Module` to a file-based deployment artifact [ultralytics/engine/model.py:66]().

```python
# Usage Example
from ultralytics import YOLO

model = YOLO('yolo26n.pt')
# Export to ONNX with INT8 quantization using 25% of the calibration dataset
path = model.export(format='onnx', quantize=8, data='coco8.yaml', fraction=0.25)
```

Sources: [ultralytics/engine/exporter.py:32-37](), [ultralytics/engine/model.py:66](), [ultralytics/__init__.py:39-47]()

---

# Page: AutoBackend and Multi-Format Inference

# AutoBackend and Multi-Format Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/build_docs.py](docs/build_docs.py)
- [docs/en/guides/dlstreamer-intel.md](docs/en/guides/dlstreamer-intel.md)
- [docs/en/guides/index.md](docs/en/guides/index.md)
- [docs/en/guides/model-deployment-options.md](docs/en/guides/model-deployment-options.md)
- [docs/en/guides/model-deployment-practices.md](docs/en/guides/model-deployment-practices.md)
- [docs/en/guides/model-testing.md](docs/en/guides/model-testing.md)
- [docs/en/integrations/deepx.md](docs/en/integrations/deepx.md)
- [docs/en/integrations/hailo.md](docs/en/integrations/hailo.md)
- [docs/en/integrations/index.md](docs/en/integrations/index.md)
- [docs/en/integrations/litert.md](docs/en/integrations/litert.md)
- [docs/en/integrations/qnn.md](docs/en/integrations/qnn.md)
- [docs/en/reference/nn/backends/base.md](docs/en/reference/nn/backends/base.md)
- [docs/en/yolov5/environments/docker-image-quickstart-tutorial.md](docs/en/yolov5/environments/docker-image-quickstart-tutorial.md)
- [docs/en/yolov5/tutorials/multi-gpu-training.md](docs/en/yolov5/tutorials/multi-gpu-training.md)
- [docs/mkdocs_github_authors.yaml](docs/mkdocs_github_authors.yaml)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/nn/backends/ascend.py](ultralytics/nn/backends/ascend.py)
- [ultralytics/nn/backends/coreml.py](ultralytics/nn/backends/coreml.py)
- [ultralytics/nn/backends/executorch.py](ultralytics/nn/backends/executorch.py)
- [ultralytics/nn/backends/hailo.py](ultralytics/nn/backends/hailo.py)
- [ultralytics/nn/backends/litert.py](ultralytics/nn/backends/litert.py)
- [ultralytics/nn/backends/ncnn.py](ultralytics/nn/backends/ncnn.py)
- [ultralytics/nn/backends/onnx.py](ultralytics/nn/backends/onnx.py)
- [ultralytics/nn/backends/openvino.py](ultralytics/nn/backends/openvino.py)
- [ultralytics/nn/backends/paddle.py](ultralytics/nn/backends/paddle.py)
- [ultralytics/nn/backends/qnn.py](ultralytics/nn/backends/qnn.py)
- [ultralytics/nn/backends/tensorflow.py](ultralytics/nn/backends/tensorflow.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/export/onnx.py](ultralytics/utils/export/onnx.py)
- [ultralytics/utils/export/qnn.py](ultralytics/utils/export/qnn.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



## Purpose and Scope

This document describes the `AutoBackend` system, which provides automatic detection and loading of YOLO models exported to various inference formats. `AutoBackend` abstracts away format-specific details, enabling unified model inference across a wide range of backends (PyTorch, ONNX, TensorRT, OpenVINO, CoreML, LiteRT, DeepX, etc.). It acts as the central execution engine for the high-level `BasePredictor` and the `Model` API.

**Sources:** [ultralytics/nn/autobackend.py:90-143](), [ultralytics/engine/model.py:83-149]()

---

## Supported Export Formats

`AutoBackend` supports loading and running inference with 20+ different model formats. Each format has specific file suffixes, hardware compatibility, and runtime requirements.

### Format Overview Table

| Format | File Suffix | CPU | GPU | Argument |
|--------|-------------|-----|-----|----------|
| PyTorch | `.pt` | ✅ | ✅ | `-` |
| TorchScript | `.torchscript` | ✅ | ✅ | `torchscript` |
| ONNX Runtime | `.onnx` | ✅ | ✅ | `onnx` |
| OpenVINO | `_openvino_model/` | ✅ | ✅ | `openvino` |
| TensorRT | `.engine` | ❌ | ✅ | `engine` |
| CoreML | `.mlpackage` | ✅ | ❌ | `coreml` |
| TensorFlow SavedModel | `_saved_model/` | ✅ | ✅ | `saved_model` |
| TensorFlow GraphDef | `.pb` | ✅ | ✅ | `pb` |
| LiteRT (formerly TFLite) | `.tflite` | ✅ | ❌ | `litert` |
| TensorFlow Edge TPU | `_edgetpu.tflite` | ✅ | ❌ | `edgetpu` |
| PaddlePaddle | `_paddle_model/` | ✅ | ✅ | `paddle` |
| MNN | `.mnn` | ✅ | ✅ | `mnn` |
| NCNN | `_ncnn_model/` | ✅ | ✅ | `ncnn` |
| IMX | `_imx_model/` | ✅ | ✅ | `imx` |
| RKNN | `_rknn_model/` | ❌ | ❌ | `rknn` |
| ExecuTorch | `.pte` | ✅ | ❌ | `executorch` |
| Axelera AI | `_axelera_model/` | ❌ | ❌ | `axelera` |
| DeepX | `_deepx_model/` | ❌ | ❌ | `deepx` |
| Triton Inference | `triton://model` | ✅ | ✅ | `triton` |
| Qualcomm QNN | `_qnn.onnx` | ✅ | ✅ | `qnn` |
| Huawei Ascend | `_ascend_model/` | ✅ | ✅ | `ascend` |
| Hailo | `_hailo_model/` | ❌ | ❌ | `hailo` |

**Sources:** [ultralytics/nn/autobackend.py:96-122](), [ultralytics/engine/exporter.py:143-210]()

---

## AutoBackend Architecture

The `AutoBackend` class inherits from `nn.Module` and serves as a dynamic wrapper around specific backend implementations defined in `ultralytics.nn.backends`.

### High-Level Implementation Flow

```mermaid
graph TB
    Input["Model Path (str) or nn.Module"]
    DetectType["AutoBackend._model_type()"]
    Init["AutoBackend.__init__()"]
    
    subgraph "nn.backends (Code Entity Space)"
        Map["_BACKEND_MAP Lookup"]
        PT["PyTorchBackend"]
        ONNX["ONNXBackend"]
        TRT["TensorRTBackend"]
        OV["OpenVINOBackend"]
        TF["TensorFlowBackend"]
        DeepX["DeepXBackend"]
        LiteRT["LiteRTBackend"]
        Ascend["AscendBackend"]
        Hailo["HailoBackend"]
    end
    
    subgraph "Backend Lifecycle"
        Load["Backend.load()"]
        Meta["Backend.load_metadata()"]
        Warm["AutoBackend.warmup()"]
    end
    
    Input --> DetectType
    DetectType --> Init
    Init --> Map
    Map --> PT
    Map --> ONNX
    Map --> TRT
    Map --> OV
    Map --> TF
    Map --> DeepX
    Map --> LiteRT
    Map --> Ascend
    Map --> Hailo
    
    PT --> Load
    ONNX --> Load
    TRT --> Load
    OV --> Load
    
    Load --> Meta
    Meta --> Warm
    Warm --> Output["Ready AutoBackend Instance"]
```

**Sources:** [ultralytics/nn/autobackend.py:145-169](), [ultralytics/nn/autobackend.py:171-210]()

---

## Model Type Detection

The `_model_type()` static method determines the inference format by examining the file path, suffix, or protocol (e.g., `triton://`).

### Format Detection Logic

```mermaid
graph TD
    Start["_model_type(weights)"]
    Triton{"weights.startswith<br/>('triton://')?"}
    Suffix["check_suffix(weights)"]
    
    Triton -- Yes --> res1["triton=True"]
    Triton -- No --> Suffix
    
    Suffix -- ".pt" --> res2["pt=True"]
    Suffix -- ".onnx" --> res3["onnx=True"]
    Suffix -- ".engine" --> res4["engine=True"]
    Suffix -- ".mlpackage" --> res5["coreml=True"]
    Suffix -- ".tflite" --> res6["litert=True"]
    Suffix -- "_openvino_model" --> res7["xml=True"]
    Suffix -- ".pte" --> res8["executorch=True"]
    Suffix -- "_deepx_model" --> res9["deepx=True"]
    Suffix -- "_qnn.onnx" --> res10["qnn=True"]
    Suffix -- "_ascend_model" --> res11["ascend=True"]
    Suffix -- "_hailo_model" --> res12["hailo=True"]
    
    res1 --> Return["Return 23-tuple of bools"]
    res2 --> Return
    res3 --> Return
    res9 --> Return
    res10 --> Return
    res11 --> Return
    res12 --> Return
```

**Sources:** [ultralytics/nn/autobackend.py:396](), [ultralytics/utils/checks.py:12-13]()

---

## Backend Initialization Process

During `__init__`, `AutoBackend` identifies the correct backend class from its internal `_BACKEND_MAP` and instantiates it.

### Backend Mapping Table

| Suffix Key | Backend Class | Source Location |
|------------|---------------|-----------------|
| `pt` | `PyTorchBackend` | [ultralytics/nn/autobackend.py:148]() |
| `onnx` | `ONNXBackend` | [ultralytics/nn/autobackend.py:150]() |
| `engine` | `TensorRTBackend` | [ultralytics/nn/autobackend.py:153]() |
| `openvino` | `OpenVINOBackend` | [ultralytics/nn/autobackend.py:152]() |
| `litert` | `LiteRTBackend` | [ultralytics/nn/autobackend.py:168]() |
| `deepx` | `DeepXBackend` | [ultralytics/nn/autobackend.py:166]() |
| `executorch`| `ExecuTorchBackend` | [ultralytics/nn/autobackend.py:164]() |
| `qnn` | `QNNBackend` | [ultralytics/nn/autobackend.py:167]() |
| `ascend` | `AscendBackend` | [ultralytics/nn/autobackend.py:170]() |
| `hailo` | `HailoBackend` | [ultralytics/nn/autobackend.py:169]() |

**Sources:** [ultralytics/nn/autobackend.py:147-171](), [ultralytics/nn/autobackend.py:15-36]()

---

## Metadata Loading and Management

`AutoBackend` normalizes model metadata (stride, class names, task type) across all formats. This ensures that the `Results` object can be constructed consistently regardless of the source.

### Metadata Normalization Flow

```mermaid
graph LR
    subgraph "Metadata Sources (Code Entity Space)"
        PT_Meta["PT: model.names / model.stride"]
        ONNX_Meta["ONNX: custom_metadata_map"]
        TRT_Meta["TRT: Embedded JSON bytes"]
        YAML_Meta["Other: metadata.yaml"]
    end
    
    Normalize["check_class_names()"]
    
    subgraph "AutoBackend Instance State"
        Attr_Names["self.names"]
        Attr_Stride["self.stride"]
        Attr_Task["self.task"]
    end
    
    PT_Meta --> Normalize
    ONNX_Meta --> Normalize
    TRT_Meta --> Normalize
    YAML_Meta --> Normalize
    
    Normalize --> Attr_Names
    Normalize --> Attr_Stride
    Normalize --> Attr_Task
```

**Sources:** [ultralytics/nn/autobackend.py:396](), [ultralytics/nn/autobackend.py:39-67]()

---

## Inference Execution

The `forward()` method provides a unified interface. It handles input tensor placement and delegates execution to the underlying backend.

### Execution Logic

1.  **Input Handling**: Accepts `torch.Tensor`. If the model expects `NHWC` (common in TensorFlow/LiteRT), it permutes the input from `NCHW` [ultralytics/nn/autobackend.py:396]().
2.  **Half Precision**: If `fp16=True`, it casts inputs to half precision for compatible backends [ultralytics/nn/autobackend.py:396]().
3.  **Backend Dispatch**: Calls the specific backend's inference logic (e.g., `onnxruntime.InferenceSession.run()` or `tensorrt.IExecutionContext.execute_v2()`).
4.  **Output Normalization**: Returns results as a `torch.Tensor` or a list of tensors, moved to the specified `device` [ultralytics/nn/autobackend.py:396]().

**Sources:** [ultralytics/nn/autobackend.py:396]()

---

## Warmup and Model Preparation

The `warmup()` method performs dummy inference passes to initialize hardware buffers and trigger JIT optimizations. This is critical for formats like TensorRT and OpenVINO to ensure the first real prediction is not delayed by lazy loading.

```python
def warmup(self, imgsz=(1, 3, 640, 640)):
    """Warm up the model by running dummy inference."""
    # Logic for creating dummy tensors and running forward passes
```

**Sources:** [ultralytics/nn/autobackend.py:396]()

---

## Class Names Handling

`AutoBackend` includes utility functions to ensure class names are always available as a dictionary, even if not provided by the exported model.

*   **`check_class_names`**: Converts list-based names to integer-keyed dictionaries and validates indices against dataset size [ultralytics/nn/autobackend.py:39-67]().
*   **`default_class_names`**: Attempts to load names from a YAML file. If it fails, it generates generic names like `class0`, `class1`, etc. [ultralytics/nn/autobackend.py:72-89]().

**Sources:** [ultralytics/nn/autobackend.py:39-89]()

---

## Performance Considerations

### Format Performance Characteristics

| Feature | PyTorch | ONNX | TensorRT | OpenVINO |
|---------|---------|------|----------|----------|
| Startup | Fast | Medium | Slow (Engine Build/Load) | Medium |
| Inference | Baseline | ~1.4x faster | ~2-5x faster | ~1.5-3x faster |
| Dynamic Shapes | ✅ | ✅ | ⚠️ (Profile dependent) | ✅ |
| Precision | FP32/FP16 | FP32/FP16 | FP32/FP16/INT8 | FP32/FP16/INT8 |

**Sources:** [ultralytics/utils/benchmarks.py:63-152](), [ultralytics/engine/exporter.py:143-210]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)

</details>



This document describes the neural network architecture used across Ultralytics YOLO models. It covers the model class hierarchy, the three-tier architectural pattern (backbone, neck, head), and how models are constructed from reusable modules.

For specific implementation details, see:
- [Model Architecture and Task Variants](#3.1) — Document `BaseModel` and its subclasses, explaining YAML parsing into module graphs.
- [Detection Heads and Loss Functions](#3.2) — Document task-specific heads (`Detect`, `Segment`, `Pose`, `OBB`, `Classify`) and corresponding loss functions.
- [Network Building Blocks and Modules](#3.3) — Describe reusable convolutional, bottleneck, and attention blocks in `conv.py` and `block.py`.
- [Specialized Model Variants](#3.4) — Document architectures for SAM, SAM2, SAM3, RT-DETR, YOLO-World, and other specialized models like YOLO12 and YOLO26.

For information about the model lifecycle (training, validation, export), see [Core YOLO System](#2).

---

## Architectural Overview

YOLO models follow a **three-tier architecture**: Backbone → Neck → Head. The backbone extracts multi-scale features, the neck fuses features across scales, and task-specific heads produce final predictions.

### Three-Tier Architecture Pattern

```mermaid
graph LR
    Input["Input Image<br/>(3, H, W)"]
    
    subgraph Backbone["Backbone (Feature Extraction)"]
        B1["Conv/Focus<br/>Stem"]
        B2["C2f/C3/C3k2<br/>Blocks"]
        B3["Downsampling<br/>ADown/Conv"]
    end
    
    subgraph Neck["Neck (Feature Fusion)"]
        N1["SPPF/SPPELAN<br/>Spatial Pyramid"]
        N2["FPN Path<br/>Top-down"]
        N3["PAN Path<br/>Bottom-up"]
    end
    
    subgraph Head["Task-Specific Head"]
        H1["Detect/v10Detect<br/>boxes + classes"]
        H2["Segment/Segment26<br/>+ masks"]
        H3["Pose/Pose26<br/>+ keypoints"]
        H4["OBB/OBB26<br/>+ angles"]
    end
    
    Input --> B1
    B1 --> B2
    B2 --> B3
    B3 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> H1
    N3 --> H2
    N3 --> H3
    N3 --> H4
```

**Sources:** [ultralytics/nn/tasks.py:340-421](), [ultralytics/nn/modules/head.py:22-34](), [ultralytics/nn/modules/block.py:17-57]()

### Multi-Scale Feature Processing

YOLO models typically operate on multiple feature map scales (e.g., P3, P4, P5) to detect objects at different sizes. Each scale has different spatial dimensions and stride values.

| Scale | Stride | Spatial Resolution | Typical Use Case |
|-------|--------|-------------------|------------------|
| P3 | 8 | H/8 × W/8 | Small objects |
| P4 | 16 | H/16 × W/16 | Medium objects |
| P5 | 32 | H/32 × W/32 | Large objects |

The backbone produces features at these scales, the neck fuses information across them, and the head makes predictions at each scale independently. Final predictions are concatenated across all scales.

**Sources:** [ultralytics/nn/tasks.py:410-413](), [ultralytics/nn/modules/head.py:37-76]()

---

## Model Class Hierarchy

All YOLO models inherit from `BaseModel`, which provides core functionality for forward pass, weight loading, and model information display. `DetectionModel` extends `BaseModel` and serves as the foundation for most task-specific variants.

### Class Inheritance Diagram

```mermaid
graph TB
    BaseModel["BaseModel<br/>ultralytics/nn/tasks.py:117"]
    DetectionModel["DetectionModel<br/>ultralytics/nn/tasks.py:340"]
    ClassificationModel["ClassificationModel<br/>ultralytics/nn/tasks.py:620"]
    
    SegmentationModel["SegmentationModel<br/>ultralytics/nn/tasks.py:547"]
    PoseModel["PoseModel<br/>ultralytics/nn/tasks.py:579"]
    OBBModel["OBBModel<br/>ultralytics/nn/tasks.py:515"]
    WorldModel["WorldModel<br/>ultralytics/nn/tasks.py:848"]
    
    BaseModel --> DetectionModel
    BaseModel --> ClassificationModel
    
    DetectionModel --> SegmentationModel
    DetectionModel --> PoseModel
    DetectionModel --> OBBModel
    DetectionModel --> WorldModel
```

**Sources:** [ultralytics/nn/tasks.py:117-1278]()

### BaseModel

The `BaseModel` class [ultralytics/nn/tasks.py:117]() provides foundational methods:

- **`forward(x, *args, **kwargs)`**: Routes to `loss()` during training or `predict()` during inference [ultralytics/nn/tasks.py:142-157]().
- **`predict(x, profile, augment, embed)`**: Performs a forward pass through the network [ultralytics/nn/tasks.py:159-173]().
- **`fuse()`**: Fuses `Conv` and `BatchNorm` layers for inference optimization [ultralytics/nn/tasks.py:224-253]().
- **`info(detailed, verbose, imgsz)`**: Displays model information like parameters and GFLOPs [ultralytics/nn/tasks.py:274-283]().

**Sources:** [ultralytics/nn/tasks.py:117-338]()

### DetectionModel

The `DetectionModel` class [ultralytics/nn/tasks.py:340]() implements the standard YOLO detection architecture. It handles:

- **YAML Parsing**: Models are defined in YAML files and parsed via `yaml_model_load()` [ultralytics/nn/tasks.py:1531]() and internal parser logic.
- **Stride Computation**: Automatically calculates model strides by performing a dummy forward pass [ultralytics/nn/tasks.py:410]().
- **Loss Initialization**: Creates the appropriate loss criterion, such as `v8DetectionLoss` [ultralytics/nn/tasks.py:448]().

**Sources:** [ultralytics/nn/tasks.py:340-495]()

---

## Core Network Components

YOLO models are built from reusable modules defined in `ultralytics/nn/modules/`. These are aggregated in the `nn.modules` namespace for easy access during model parsing.

### Convolutional and Bottleneck Blocks

| Module | Description | File |
|--------|-------------|------|
| `Conv` | Standard Conv2d + BatchNorm2d + Activation (SiLU) | [ultralytics/nn/modules/conv.py:39]() |
| `C2f` | CSP Bottleneck with 2 convolutions and faster feature fusion | [ultralytics/nn/modules/block.py:36]() |
| `C3k2` | Optimized C3 block with 2 kernels, used in YOLO11 | [ultralytics/nn/modules/block.py:41]() |
| `SPPF` | Spatial Pyramid Pooling - Fast, used for receptive field expansion | [ultralytics/nn/modules/block.py:211]() |
| `C2fPSA` | PSA-based bottleneck for enhanced attention modeling | [ultralytics/nn/modules/block.py:39]() |
| `ADown` | Downsampling module used in advanced architectures | [ultralytics/nn/modules/block.py:31]() |

**Sources:** [ultralytics/nn/modules/conv.py:39-90](), [ultralytics/nn/modules/block.py:18-57](), [ultralytics/nn/modules/__init__.py:1-194]()

---

## Detection Heads and Losses

Task-specific heads produce the final predictions. Each head is paired with a corresponding loss function used during training.

### Head and Loss Mapping

| Task | Head Module | Loss Function | Assigner |
|------|-------------|---------------|----------|
| Detection | `Detect` / `v10Detect` | `v8DetectionLoss` / `E2ELoss` | `TaskAlignedAssigner` |
| Segmentation | `Segment` / `Segment26` | `v8SegmentationLoss` | `TaskAlignedAssigner` |
| Pose | `Pose` / `Pose26` | `v8PoseLoss` / `PoseLoss26` | `TaskAlignedAssigner` |
| OBB | `OBB` / `OBB26` | `v8OBBLoss` | `RotatedTaskAlignedAssigner` |
| Classification | `Classify` | `v8ClassificationLoss` | N/A |

**Sources:** [ultralytics/nn/modules/head.py:22-34](), [ultralytics/nn/tasks.py:92-102](), [ultralytics/nn/tasks.py:448-480]()

### Detection Head (`Detect`)
The `Detect` head [ultralytics/nn/modules/head.py:37]() implements a decoupled architecture where box regression (`cv2`) and classification (`cv3`) are handled by separate branches. It supports optional **end-to-end (NMS-free)** detection through one-to-one matching branches [ultralytics/nn/modules/head.py:135-137]().

**Sources:** [ultralytics/nn/modules/head.py:37-171]()

---

## Specialized Architectures

Ultralytics supports several specialized architectures beyond the standard YOLO family:

- **RT-DETR**: Real-time DEtection TRansformer using `RTDETRDecoder` [ultralytics/nn/modules/head.py:28]() and transformer-based components like `AIFI` [ultralytics/nn/modules/transformer.py:171]().
- **SAM / SAM2 / SAM3**: Segment Anything Model for promptable concept segmentation.
- **YOLO-World**: Open-vocabulary detection using `WorldDetect` [ultralytics/nn/modules/head.py:92]() to match visual features with text embeddings.
- **YOLOv10**: Features NMS-free training via dual-assignment matching with `v10Detect` [ultralytics/nn/modules/head.py:33]().
- **YOLO12 / YOLO26**: Advanced variants utilizing specialized blocks like `C3k2` [ultralytics/nn/modules/block.py:41]() and `Segment26` heads [ultralytics/nn/modules/head.py:90]().
- **YOLOE**: Utilizes `YOLOEDetect` [ultralytics/nn/modules/head.py:31]() and specialized segmentation heads [ultralytics/nn/modules/head.py:32]().

**Sources:** [ultralytics/nn/tasks.py:712-1278](), [ultralytics/nn/modules/head.py:22-34](), [ultralytics/nn/modules/block.py:18-57]()

---

## Summary

The Ultralytics neural network system is designed for modularity and high performance. By utilizing a unified `BaseModel` and a YAML-driven model construction system, the codebase supports a wide array of computer vision tasks—from standard object detection to complex promptable segmentation and open-vocabulary detection—within a single, consistent framework.

For further details, refer to the specific child pages:
- [Model Architecture and Task Variants](#3.1)
- [Detection Heads and Loss Functions](#3.2)
- [Network Building Blocks and Modules](#3.3)
- [Specialized Model Variants](#3.4)

---

# Page: Model Architecture and Task Variants

# Model Architecture and Task Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/model-yaml-config.md](docs/en/guides/model-yaml-config.md)
- [ultralytics/cfg/models/v9/yolov9c-seg.yaml](ultralytics/cfg/models/v9/yolov9c-seg.yaml)
- [ultralytics/cfg/models/v9/yolov9c.yaml](ultralytics/cfg/models/v9/yolov9c.yaml)
- [ultralytics/cfg/models/v9/yolov9e-seg.yaml](ultralytics/cfg/models/v9/yolov9e-seg.yaml)
- [ultralytics/cfg/models/v9/yolov9e.yaml](ultralytics/cfg/models/v9/yolov9e.yaml)
- [ultralytics/cfg/models/v9/yolov9m.yaml](ultralytics/cfg/models/v9/yolov9m.yaml)
- [ultralytics/cfg/models/v9/yolov9s.yaml](ultralytics/cfg/models/v9/yolov9s.yaml)
- [ultralytics/cfg/models/v9/yolov9t.yaml](ultralytics/cfg/models/v9/yolov9t.yaml)
- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)

</details>



## Purpose and Scope

This document describes the neural network model architecture system in Ultralytics YOLO, focusing on the model class hierarchy, YAML-based model parsing, and task-specific implementations. It covers how models are constructed from configuration files and how different computer vision tasks (detection, segmentation, pose estimation, classification, OBB) extend the base architecture.

For information about detection heads and loss functions, see [Detection Heads and Loss Functions](3.2). For details about individual network building blocks (Conv, C2f, Bottleneck, etc.), see [Network Building Blocks and Modules](3.3). For specialized variants like WorldModel and RTDETR, see [Specialized Model Variants](3.4).

---

## Model Class Hierarchy

All YOLO models in Ultralytics inherit from a common base class that provides fundamental capabilities. Task-specific models extend this base to add specialized behavior for different computer vision tasks.

### Base Classes

#### BaseModel

`BaseModel` [ultralytics/nn/tasks.py:117-338]() serves as the foundation for all YOLO models. It provides:

- **Forward pass handling**: Automatically routes between training (loss computation) and inference (predictions) based on whether the input is a dictionary or a tensor [ultralytics/nn/tasks.py:142-157]().
- **Model fusion**: Combines `Conv2d` and `BatchNorm2d` layers for inference optimization via `fuse()` [ultralytics/nn/tasks.py:254-282]().
- **Weight loading**: Intersects checkpoint weights with model architecture while maintaining metadata [ultralytics/nn/tasks.py:313-326]().
- **Model information**: Displays parameter counts, layer details, and GFLOPs [ultralytics/nn/tasks.py:284-290]().

Key methods:

| Method | Purpose |
|--------|---------|
| `forward(x, *args, **kwargs)` | Routes to `loss()` if input is dict, otherwise to `predict()` [ultralytics/nn/tasks.py:142-157]() |
| `predict(x, profile, augment, embed)` | Performs inference with optional profiling and embedding extraction [ultralytics/nn/tasks.py:159-173]() |
| `_predict_once(x, profile, embed)` | Single forward pass through the `nn.Sequential` module graph [ultralytics/nn/tasks.py:175-201]() |
| `fuse(verbose)` | Fuses Conv+BN and ConvTranspose+BN layers for optimization [ultralytics/nn/tasks.py:254-282]() |
| `load(weights, verbose)` | Loads pretrained weights into the model [ultralytics/nn/tasks.py:313-326]() |
| `loss(batch, preds)` | Computes task-specific loss (implemented by subclasses) [ultralytics/nn/tasks.py:328-333]() |

#### DetectionModel

`DetectionModel` [ultralytics/nn/tasks.py:340-495]() extends `BaseModel` for object detection. It adds:

- **YAML configuration parsing**: Constructs the model from a configuration dictionary [ultralytics/nn/tasks.py:368-422]().
- **Stride computation**: Calculates detection layer strides by running a dummy input through the backbone [ultralytics/nn/tasks.py:465-484]().
- **Augmented inference**: Implements multi-scale and flip augmentation logic [ultralytics/nn/tasks.py:428-450]().
- **End-to-end detection**: Supports NMS-free detection modes via `v10Detect` or `end2end` flags [ultralytics/nn/tasks.py:423-426]().

The initialization process [ultralytics/nn/tasks.py:368-422]():
1. Loads YAML configuration.
2. Calls `parse_model()` to construct network layers.
3. Computes strides.
4. Initializes detection head biases based on class frequency and stride.

### Class Relationship Diagram

This diagram maps the high-level task variants to their corresponding implementation classes in `nn/tasks.py`.

```mermaid
graph TB
    "BaseModel"["BaseModel<br/>(nn/tasks.py)"]
    "DetectionModel"["DetectionModel<br/>(nn/tasks.py)"]
    
    "OBBModel"["OBBModel<br/>(nn/tasks.py)"]
    "SegmentationModel"["SegmentationModel<br/>(nn/tasks.py)"]
    "PoseModel"["PoseModel<br/>(nn/tasks.py)"]
    "RTDETRDetectionModel"["RTDETRDetectionModel<br/>(nn/tasks.py)"]
    "WorldModel"["WorldModel<br/>(nn/tasks.py)"]
    "YOLOEModel"["YOLOEModel<br/>(nn/tasks.py)"]
    "ClassificationModel"["ClassificationModel<br/>(nn/tasks.py)"]
    "DepthModel"["DepthModel<br/>(nn/tasks.py)"]
    
    "BaseModel" --> "DetectionModel"
    "BaseModel" --> "ClassificationModel"
    "BaseModel" --> "DepthModel"
    
    "DetectionModel" --> "OBBModel"
    "DetectionModel" --> "SegmentationModel"
    "DetectionModel" --> "PoseModel"
    "DetectionModel" --> "RTDETRDetectionModel"
    "DetectionModel" --> "WorldModel"
    "DetectionModel" --> "YOLOEModel"
```
**Sources:** [ultralytics/nn/tasks.py:117-1260]()

---

## Model Initialization and Parsing

Models are constructed from YAML configuration files that define the network architecture. The parsing system converts these declarative configurations into PyTorch modules.

### YAML Configuration Structure

Model YAML files contain several key sections [docs/en/guides/model-yaml-config.md:13-61]():
- **Parameters**: `nc` (number of classes), `scales` (depth/width multipliers).
- **Backbone**: A list of layer definitions `[from, repeats, module, args]`.
- **Head**: Definitions for the neck (e.g., FPN/PAN) and task-specific heads.

### Model Parsing Flow

This diagram illustrates the transformation from a YAML configuration to a live `torch.nn.Sequential` module graph.

```mermaid
graph LR
    "YAML"["YAML Config File<br/>(e.g. yolo11.yaml)"]
    "LoadYAML"["yaml_model_load()<br/>(nn/tasks.py:1708)"]
    "Dict"["Configuration Dict<br/>{backbone, head, nc, ...}"]
    "ParseModel"["parse_model()<br/>(nn/tasks.py:1513)"]
    "Sequential"["torch.nn.Sequential<br/>(model.model)"]
    "Model"["DetectionModel<br/>(initialized)"]
    
    "YAML" --> "LoadYAML"
    "LoadYAML" --> "Dict"
    "Dict" --> "ParseModel"
    "ParseModel" --> "Sequential"
    "Sequential" --> "Model"
    
    "ParseModel" -.->|"creates"| "Conv"["Conv modules"]
    "ParseModel" -.->|"creates"| "C2f"["C2f blocks"]
    "ParseModel" -.->|"creates"| "ELAN1"["ELAN1 modules"]
    "ParseModel" -.->|"creates"| "Detect"["Detect head"]
```
**Sources:** [ultralytics/nn/tasks.py:368-422](), [ultralytics/nn/tasks.py:1513-1705](), [ultralytics/nn/tasks.py:1708-1728]()

### parse_model() Function

The `parse_model()` function [ultralytics/nn/tasks.py:1513-1705]() is the core of the model construction system. It iterates through layer definitions and instantiates modules.

**Key operations:**

1. **Depth and width scaling** [ultralytics/nn/tasks.py:1532-1543]():
   - Applies `depth_multiple` to the number of layer repeats (`n`).
   - Applies `width_multiple` to channel dimensions (`c2`).
   - Enforces `max_channels` constraint.

2. **Module instantiation** [ultralytics/nn/tasks.py:1606-1693]():
   - Resolves module names from `torch.nn`, `torchvision.ops`, or `ultralytics.nn.modules`.
   - Evaluates string arguments using `ast.literal_eval()`.
   - Handles special cases for detection heads (`Detect`, `Segment`, `Pose`, `OBB`, `WorldDetect`, `YOLOEDetect`, `v10Detect`).

3. **Channel tracking** [ultralytics/nn/tasks.py:1547-1704]():
   - Maintains a list of output channels (`ch`) for each layer.
   - Uses the `from` index to connect layers (e.g., `-1` for the previous layer, or indices for skip connections).
   - Handles multi-input layers like `Concat` [ultralytics/nn/tasks.py:1620-1623]() and `CBFuse` [ultralytics/cfg/models/v9/yolov9e.yaml:31]().

### Logic for Module Parsing

```mermaid
graph TB
    "Start"["parse_model(d, ch, verbose)"]
    "Init"["Initialize:<br/>layers=[], save=[], ch=[input_ch]"]
    "Loop"["For each layer in<br/>backbone + head"]
    
    "GetModule"["Get module class:<br/>torch.nn / torchvision / globals()"]
    "EvalArgs"["Evaluate string args:<br/>ast.literal_eval()"]
    
    "CheckBase"{{"Module in<br/>base_modules?"}}
    "ScaleChannels"["Apply width scaling:<br/>c2 = make_divisible(c2 * width, 8)"]
    
    "CheckRepeat"{{"Module in<br/>repeat_modules?"}}
    "InsertRepeat"["Insert repeat count:<br/>args.insert(2, n)"]
    
    "CheckDetect"{{"Module is<br/>Detect head?"}}
    "AddDetectArgs"["Add detection args:<br/>nc, reg_max, stride, etc."]
    
    "Instantiate"["m_ = m(*args)"]
    "SaveLayer"["layers.append(m_)<br/>ch.append(c2)"]
    
    "End"["Return Sequential(layers), save"]
    
    "Start" --> "Init"
    "Init" --> "Loop"
    "Loop" --> "GetModule"
    "GetModule" --> "EvalArgs"
    "EvalArgs" --> "CheckBase"
    
    "CheckBase" -->|Yes| "ScaleChannels"
    "CheckBase" -->|No| "CheckRepeat"
    "ScaleChannels" --> "CheckRepeat"
    
    "CheckRepeat" -->|Yes| "InsertRepeat"
    "CheckRepeat" -->|No| "CheckDetect"
    "InsertRepeat" --> "CheckDetect"
    
    "CheckDetect" -->|Yes| "AddDetectArgs"
    "CheckDetect" -->|No| "Instantiate"
    "AddDetectArgs" --> "Instantiate"
    
    "Instantiate" --> "SaveLayer"
    "SaveLayer" --> "Loop"
    "Loop" -->|Done| "End"
```
**Sources:** [ultralytics/nn/tasks.py:1513-1705]()

---

## Task-Specific Model Implementations

### Detection Models
Standard `DetectionModel` [ultralytics/nn/tasks.py:340-495]() supports multi-scale object detection.
- **Loss**: Uses `v8DetectionLoss` [ultralytics/utils/loss.py:98]() or `E2ELoss` [ultralytics/utils/loss.py:94]() for NMS-free variants.

### Oriented Bounding Box (OBB)
`OBBModel` [ultralytics/nn/tasks.py:497-527]() extends `DetectionModel` for rotated object detection.
- **Heads**: Uses `OBB` [ultralytics/nn/modules/head.py:23]() or `OBB26` [ultralytics/nn/modules/head.py:81]().
- **Loss**: Initialized with `v8OBBLoss` [ultralytics/utils/loss.py:99]().

### Segmentation Models
`SegmentationModel` [ultralytics/nn/tasks.py:529-559]() adds instance segmentation capabilities.
- **Architecture**: `Segment` [ultralytics/nn/modules/head.py:29]() or `Segment26` [ultralytics/nn/modules/head.py:90]() head produces mask coefficients and prototype masks via `Proto` [ultralytics/nn/modules/block.py:85]().
- **Loss**: Initialized with `v8SegmentationLoss` [ultralytics/utils/loss.py:101]().

### Pose Estimation Models
`PoseModel` [ultralytics/nn/tasks.py:561-600]() detects human keypoints.
- **Key attributes**: `kpt_shape` defines the number of keypoints and their dimensions [ultralytics/nn/tasks.py:590-595]().
- **Loss**: Initialized with `v8PoseLoss` [ultralytics/utils/loss.py:100]() or `PoseLoss26` [ultralytics/utils/loss.py:95]().

### Classification Models
`ClassificationModel` [ultralytics/nn/tasks.py:602-692]() implements image classification.
- **Architecture**: Uses the `Classify` [ultralytics/nn/modules/head.py:24]() head.
- **Reshape capability**: `reshape_outputs()` allows adapting pretrained models to new class counts by replacing the final linear layer [ultralytics/nn/tasks.py:661-688]().

---

## Advanced Model Variants

### WorldModel (Open-Vocabulary)
`WorldModel` [ultralytics/nn/tasks.py:830-958]() enables zero-shot detection with text prompts.
- **Text features**: Injected into the model via `C2fAttn` [ultralytics/nn/modules/block.py:37]() layers and the `WorldDetect` [ultralytics/nn/modules/head.py:92]() head.

### YOLOEModel (Prompt-Based)
`YOLOEModel` [ultralytics/nn/tasks.py:960-1211]() supports text and visual prompts for detection and segmentation.
- **Prompt fusion**: Can fuse prompts into the classification head for efficient offline inference using `set_vocab()` [ultralytics/nn/tasks.py:1078-1103]().
- **Architecture**: Uses specialized modules like `YOLOEDetect` [ultralytics/nn/modules/head.py:31]() and `YOLOESegment` [ultralytics/nn/modules/head.py:32]().

### Ensemble
`Ensemble` [ultralytics/nn/tasks.py:1262-1302]() combines multiple models for improved accuracy.
- **Forward pass**: Runs inference on all models and concatenates their predictions [ultralytics/nn/tasks.py:1297-1301]().

---

## Model Loading and Weight Management

### Weight Loading Functions
- **torch_safe_load()** [ultralytics/nn/tasks.py:1395-1473](): Provides robust checkpoint loading with backward compatibility for older module paths (e.g., `ultralytics.yolo.utils` → `ultralytics.utils`).
- **load_checkpoint()** [ultralytics/nn/tasks.py:1476-1510](): Loads weights, attaches metadata (task, args), and prepares the model for inference.

### Task and Scale Detection
- **guess_model_task()** [ultralytics/nn/tasks.py:1746-1813](): Automatically determines the model's task based on YAML content, filename patterns (e.g., `-seg`), or module types in the model graph.
- **guess_model_scale()** [ultralytics/nn/tasks.py:1731-1743](): Extracts size variants (n/s/m/l/x) from filenames using regex patterns.

**Sources:** [ultralytics/nn/tasks.py:1-1814](), [ultralytics/nn/modules/head.py:1-172](), [ultralytics/utils/loss.py:1-155](), [ultralytics/nn/modules/block.py:1-218](), [docs/en/guides/model-yaml-config.md:1-135]()

---

# Page: Detection Heads and Loss Functions

# Detection Heads and Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)
- [ultralytics/utils/tal.py](ultralytics/utils/tal.py)

</details>



This page documents the detection head modules and their associated loss functions in the Ultralytics YOLO architecture. Detection heads are the final layers of the neural network that transform feature maps into task-specific outputs (bounding boxes, masks, keypoints, etc.). Loss functions compute the training objectives by comparing these predictions against ground truth labels.

For information about the overall model architecture and task variants, see [Model Architecture and Task Variants](ultralytics/nn/tasks.py). For details about the network building blocks used within the architecture, see [Network Building Blocks and Modules](ultralytics/nn/modules/block.py).

## Detection Head Architecture

Detection heads are responsible for converting backbone and neck features into final predictions. All detection heads inherit from `nn.Module` and implement a `forward()` method that returns predictions during inference and training.

### Base Detect Class

The `Detect` class serves as the foundation for all YOLO detection heads. It processes multi-scale feature maps from the backbone/neck and outputs bounding box predictions and class probabilities.

**Detect Head Architecture**
```mermaid
graph TB
    subgraph "Detect Head Architecture"
        Features["Feature Maps<br/>[P3, P4, P5]<br/>from backbone/neck"]
        
        CV2["cv2: nn.ModuleList<br/>Box regression layers<br/>3x Conv blocks"]
        CV3["cv3: nn.ModuleList<br/>Classification layers<br/>3x Conv blocks"]
        
        BoxOut["Box outputs<br/>(bs, 4*reg_max, anchors)"]
        ClsOut["Class outputs<br/>(bs, nc, anchors)"]
        
        DFL["DFL module<br/>Distribution Focal Loss<br/>integral operation"]
        
        Anchors["make_anchors()<br/>Generate anchor points<br/>based on strides"]
        
        DecodedBoxes["dist2bbox()<br/>Decode box predictions<br/>to xyxy format"]
        
        FinalOut["Final predictions<br/>(bs, anchors, 4+nc)"]
        
        Features --> CV2
        Features --> CV3
        CV2 --> BoxOut
        CV3 --> ClsOut
        BoxOut --> DFL
        DFL --> DecodedBoxes
        Anchors --> DecodedBoxes
        DecodedBoxes --> FinalOut
        ClsOut --> FinalOut
    end
```

The `Detect` class contains the following key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `cv2` | `nn.ModuleList` | Box regression head - converts features to bounding box distributions [ultralytics/nn/modules/head.py:118-120]() |
| `cv3` | `nn.ModuleList` | Classification head - converts features to class probabilities [ultralytics/nn/modules/head.py:121-132]() |
| `dfl` | `DFL` | Distribution Focal Loss module - decodes box distributions to coordinates [ultralytics/nn/modules/head.py:133]() |
| `reg_max` | `int` | DFL channel count (typically 16), controls box distribution resolution [ultralytics/nn/modules/head.py:114]() |
| `nc` | `int` | Number of classes for classification [ultralytics/nn/modules/head.py:112]() |
| `nl` | `int` | Number of detection layers (typically 3 for P3/P4/P5) [ultralytics/nn/modules/head.py:113]() |

**Sources:** [ultralytics/nn/modules/head.py:37-138]()

### Forward Pass Pipeline

During training, `forward()` returns raw predictions as a dictionary containing `boxes`, `scores`, and `feats` keys. During inference, predictions are decoded and optionally post-processed.

**Inference vs Training Data Flow**
```mermaid
graph LR
    subgraph "Training Mode"
        X1["x: list[Tensor]<br/>Feature maps"]
        FH1["forward_head()<br/>Process each layer"]
        Out1["dict output<br/>boxes, scores, feats"]
        X1 --> FH1 --> Out1
    end
    
    subgraph "Inference Mode"
        X2["x: list[Tensor]<br/>Feature maps"]
        FH2["forward_head()<br/>Process each layer"]
        Inf["_inference()<br/>Decode predictions"]
        Post["postprocess()<br/>Apply NMS/filtering"]
        Out2["Final detections<br/>(bs, max_det, 6)"]
        X2 --> FH2 --> Inf --> Post --> Out2
    end
```

**Sources:** [ultralytics/nn/modules/head.py:159-168](), [ultralytics/nn/modules/head.py:170-221]()

### Task-Specific Detection Heads

#### Segment Head

The `Segment` class extends `Detect` to add instance segmentation capabilities by predicting mask coefficients alongside bounding boxes.

**Segment Head Architecture**
```mermaid
graph TB
    Detect["Detect<br/>Base detection head<br/>boxes + classes"]
    
    Segment["Segment<br/>Instance segmentation head"]
    
    Proto["Proto module<br/>Generates mask prototypes<br/>32 channels default"]
    
    MaskCoef["cv4: nn.ModuleList<br/>Mask coefficient layers<br/>Predicts coefficients"]
    
    Detect --> Segment
    Segment --> Proto
    Segment --> MaskCoef
    
    Forward["forward()<br/>Returns boxes, scores,<br/>masks, protos"]
    
    Segment --> Forward
```

The `Segment` head adds:
- `proto` module: Generates prototype masks from feature maps [ultralytics/nn/modules/head.py:270]()
- `cv4`: Predicts mask coefficients (typically 32 per detection) [ultralytics/nn/modules/head.py:267-269]()
- Final masks are processed during inference to match original image dimensions using `crop_mask` [ultralytics/utils/loss.py:14]().

**Sources:** [ultralytics/nn/modules/head.py:250-351]()

#### Pose Head

The `Pose` class extends `Detect` to predict keypoint locations for pose estimation tasks.

**Pose Head Architecture**
```mermaid
graph TB
    Detect2["Detect<br/>Base detection head"]
    
    Pose["Pose<br/>Keypoint detection head"]
    
    CV4Pose["cv4: nn.ModuleList<br/>Keypoint regression head"]
    
    KptShape["kpt_shape<br/>(num_keypoints, dims)<br/>e.g., (17, 3) for COCO"]
    
    Detect2 --> Pose
    Pose --> CV4Pose
    Pose --> KptShape
    
    ForwardPose["forward()<br/>Returns boxes, scores,<br/>keypoints"]
    
    Pose --> ForwardPose
```

The `Pose` head adds:
- `cv4`: Predicts keypoint coordinates (x, y) and visibility scores [ultralytics/nn/modules/head.py:373-375]()
- `kpt_shape`: Defines the number of keypoints and dimensions per keypoint [ultralytics/nn/modules/head.py:368]()
- Default shape for COCO: 17 keypoints with (x, y, visibility) = `(17, 3)` [ultralytics/nn/modules/head.py:354]()

**Sources:** [ultralytics/nn/modules/head.py:354-424]()

#### OBB Head

The `OBB` class extends `Detect` to predict oriented bounding boxes with rotation angles.

**OBB Head Architecture**
```mermaid
graph TB
    Detect3["Detect<br/>Base detection head"]
    OBB["OBB<br/>Oriented bbox head"]
    RotatedDFL["Box predictions<br/>Include rotation angle<br/>5 parameters: xywhr"]
    Detect3 --> OBB
    OBB --> RotatedDFL
    DecodeOBB["decode_bboxes()\nUses dist2rbox()\ninstead of dist2bbox()"]
    OBB --> DecodeOBB
```

The `OBB` head overrides `decode_bboxes()` to use `dist2rbox()` from `ultralytics/utils/tal.py` instead of `dist2bbox()` [ultralytics/nn/modules/head.py:488](). Rotated boxes are represented as `(x, y, w, h, rotation)` in radian format [ultralytics/nn/modules/head.py:446]().

**Sources:** [ultralytics/nn/modules/head.py:427-510]()

#### Classify Head

The `Classify` class is a standalone classification head that replaces the detection head for image-level classification tasks.

**Classify Head Architecture**
```mermaid
graph LR
    Input["Input feature map"]
    Pool["nn.AdaptiveAvgPool2d\nor global average pool"]
    Linear["nn.Linear\n(hidden_dim, nc)"]
    Output["Class logits\n(bs, nc)"]
    Input --> Pool --> Linear --> Output
```

The `Classify` head applies adaptive pooling to collapse spatial dimensions, then a linear layer to produce per-class logits [ultralytics/nn/modules/head.py:230-244](). Unlike the detection heads, it does not use `DFL` or anchor generation.

**Sources:** [ultralytics/nn/modules/head.py:226-247]()

### Special Detection Head Variants

#### WorldDetect Head

The `WorldDetect` class supports open-vocabulary detection by integrating text embeddings for zero-shot classification [ultralytics/nn/modules/head.py:513-572]().

#### v10Detect Head

The `v10Detect` class enables end-to-end detection without NMS during inference by using dual branches: one for standard one-to-many training and one for one-to-one matching [ultralytics/nn/modules/head.py:575-601]().

## Loss Function Architecture

Loss functions compute training objectives by comparing model predictions against ground truth labels. Each task type has a specialized loss class.

### Loss Function Hierarchy

```mermaid
graph TB
    BaseLoss["Base nn.Module<br/>Loss computation"]
    
    V8Det["v8DetectionLoss<br/>Box + Class losses"]
    V8Seg["v8SegmentationLoss<br/>+ Mask loss"]
    V8Pose["v8PoseLoss<br/>+ Keypoint loss"]
    V8OBB["v8OBBLoss<br/>Rotated box loss"]
    
    BaseLoss --> V8Det
    BaseLoss --> V8Seg
    BaseLoss --> V8Pose
    BaseLoss --> V8OBB
    
    V8Det --> V8Seg
    V8Det --> V8Pose
    V8Det --> V8OBB
```

**Sources:** [ultralytics/utils/loss.py:330-826]()

### v8DetectionLoss

The core detection loss combines multiple components to train bounding box predictions and classification.

**v8DetectionLoss Components**
```mermaid
graph TB
    subgraph "v8DetectionLoss Components"
        Input["Predictions + Targets"]
        
        TAA["TaskAlignedAssigner<br/>Assigns GT to anchors<br/>Based on alignment metric"]
        
        BCELoss["BCEWithLogitsLoss<br/>Classification loss<br/>Binary cross-entropy"]
        
        BboxLoss["BboxLoss<br/>Box regression loss<br/>CIoU + DFL"]
        
        Input --> TAA
        TAA --> BCELoss
        TAA --> BboxLoss
        
        TotalLoss["Total Loss<br/>box + cls + dfl"]
        
        BCELoss --> TotalLoss
        BboxLoss --> TotalLoss
    end
```

Loss components:
- **Classification loss**: BCE with logits between predicted and target class scores [ultralytics/utils/loss.py:441]().
- **Box loss**: CIoU (Complete IoU) for localization quality [ultralytics/utils/loss.py:133]().
- **DFL loss**: Distribution Focal Loss for box coordinate refinement [ultralytics/utils/loss.py:139]().

**Sources:** [ultralytics/utils/loss.py:330-454]()

### TaskAlignedAssigner

The `TaskAlignedAssigner` implements the Task-Aligned Assigner algorithm, matching ground truth boxes to anchor points based on a combined classification and localization metric.

**TaskAlignedAssigner: tal.py forward() flow**
```mermaid
graph LR
    pd_scores["pd_scores\n(bs, num_anchors, num_classes)"]
    pd_bboxes["pd_bboxes\n(bs, num_anchors, 4)"]
    anc_points["anc_points\n(num_anchors, 2)"]
    gt_labels["gt_labels\n(bs, n_max_boxes, 1)"]
    gt_bboxes["gt_bboxes\n(bs, n_max_boxes, 4)"]
    Metric["Alignment Metric\ncls_score^alpha * IoU^beta"]
    TopK["select_topk_candidates()\ntopk per GT"]
    Filter["select_candidates_in_gts()\nanchor inside GT"]
    Outputs["target_labels, target_bboxes\ntarget_scores, fg_mask\ntarget_gt_idx"]
    pd_scores --> Metric
    pd_bboxes --> Metric
    anc_points --> Filter
    gt_labels --> Metric
    gt_bboxes --> Metric
    Metric --> TopK
    TopK --> Filter
    Filter --> Outputs
```

The alignment metric is: `alignment = classification_score^α × IoU^β`, with default `α=1.0`, `β=6.0`, `topk=13` [ultralytics/utils/tal.py:33-36]().

**Sources:** [ultralytics/utils/tal.py:14-228]()

### BboxLoss Module

The `BboxLoss` class computes both IoU-based loss and DFL loss for bounding box predictions.

**BboxLoss Computation**
```mermaid
graph TB
    subgraph "BboxLoss Computation"
        PredBox["Predicted boxes<br/>(decoded)"]
        PredDist["Predicted distribution<br/>(4*reg_max channels)"]
        GTBox["Ground truth boxes<br/>(xyxy format)"]
        
        IoU["bbox_iou()<br/>Compute CIoU<br/>between pred and GT"]
        
        LossIoU["loss_iou<br/>(1 - CIoU) * weight"]
        
        DFL["DFLoss<br/>Distribution regression<br/>Smooth L1 on distributions"]
        
        LossDFL["loss_dfl<br/>Refinement loss"]
        
        PredBox --> IoU
        GTBox --> IoU
        IoU --> LossIoU
        
        PredDist --> DFL
        DFL --> LossDFL
        
        Total["Total box loss<br/>loss_iou + loss_dfl"]
        
        LossIoU --> Total
        LossDFL --> Total
    end
```

**Sources:** [ultralytics/utils/loss.py:111-155]()

### v8SegmentationLoss

Extends `v8DetectionLoss` with mask prediction loss using prototype masks and coefficients [ultralytics/utils/loss.py:457-570](). It uses binary cross-entropy for mask overlap [ultralytics/utils/loss.py:539-543]().

### v8PoseLoss

Extends `v8DetectionLoss` with keypoint prediction loss based on Object Keypoint Similarity (OKS) [ultralytics/utils/loss.py:573-659]().

### v8OBBLoss

Extends `v8DetectionLoss` with rotated bounding box support, using `probiou` for rotated IoU calculations [ultralytics/utils/loss.py:662-750]().

## Supporting Components

### DFL Module

The `DFL` (Distribution Focal Loss) module converts predicted distributions over discrete box offsets into continuous coordinates.

**DFL Operation**
```mermaid
graph LR
    subgraph "DFL Operation"
        Input["Input<br/>(bs, 4*reg_max, anchors)"]
        
        Reshape["Reshape<br/>(bs, 4, reg_max, anchors)"]
        
        Softmax["Softmax<br/>Over reg_max dim"]
        
        Conv["1x1 Conv<br/>weights = [0,1,2...reg_max-1]"]
        
        Output["Output<br/>(bs, 4, anchors)<br/>Continuous coordinates"]
        
        Input --> Reshape
        Reshape --> Softmax
        Softmax --> Conv
        Conv --> Output
    end
```

**Sources:** [ultralytics/nn/modules/block.py:60-82]()

### Proto Module

The `Proto` module generates prototype masks for instance segmentation.

**Proto Architecture**
```mermaid
graph LR
    subgraph "Proto Architecture"
        Input2["P3 features<br/>(lowest resolution<br/>feature map)"]
        
        CV1["Conv 3x3<br/>Reduce channels<br/>to 256"]
        
        Upsample["ConvTranspose2d<br/>2x upsampling"]
        
        CV2["Conv 3x3<br/>256 channels"]
        
        CV3["Conv 1x1<br/>Output 32 prototypes"]
        
        Output2["Prototype masks<br/>(bs, 32, H, W)"]
        
        Input2 --> CV1 --> Upsample --> CV2 --> CV3 --> Output2
    end
```

**Sources:** [ultralytics/nn/modules/block.py:85-105]()

---

# Page: Network Building Blocks and Modules

# Network Building Blocks and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/model-evaluation-insights.md](docs/en/guides/model-evaluation-insights.md)
- [docs/en/reference/data/augment.md](docs/en/reference/data/augment.md)
- [docs/en/reference/models/yolo/model.md](docs/en/reference/models/yolo/model.md)
- [docs/en/reference/models/yolo/yoloe/predict.md](docs/en/reference/models/yolo/yoloe/predict.md)
- [docs/en/reference/models/yolo/yoloe/train.md](docs/en/reference/models/yolo/yoloe/train.md)
- [docs/en/reference/models/yolo/yoloe/train_seg.md](docs/en/reference/models/yolo/yoloe/train_seg.md)
- [docs/en/reference/models/yolo/yoloe/val.md](docs/en/reference/models/yolo/yoloe/val.md)
- [docs/en/reference/nn/modules/block.md](docs/en/reference/nn/modules/block.md)
- [docs/en/reference/nn/modules/head.md](docs/en/reference/nn/modules/head.md)
- [docs/en/reference/nn/tasks.md](docs/en/reference/nn/tasks.md)
- [docs/en/reference/nn/text_model.md](docs/en/reference/nn/text_model.md)
- [docs/en/reference/utils/loss.md](docs/en/reference/utils/loss.md)
- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)

</details>



## Purpose and Scope

This document describes the reusable convolutional, bottleneck, attention, and transformer building blocks that form the backbone of the Ultralytics YOLO ecosystem. These modules are primarily defined in `ultralytics/nn/modules/conv.py`, `ultralytics/nn/modules/block.py`, and `ultralytics/nn/modules/transformer.py`. The `ultralytics/nn/modules/__init__.py` namespace aggregates these components to provide a unified interface for model construction.

---

## Module Aggregation and Namespace

The `ultralytics/nn/modules/__init__.py` file serves as the central registry for all neural network components. It exports a comprehensive list of classes via the `__all__` variable, allowing the model parsing engine to instantiate blocks by name from a single entry point [ultralytics/nn/modules/__init__.py:111-194]().

| Source File | Primary Component Types | Key Examples |
| :--- | :--- | :--- |
| `nn/modules/conv.py` | Basic and advanced convolutions | `Conv`, `DWConv`, `GhostConv`, `LightConv`, `CBAM` |
| `nn/modules/block.py` | Structural CSP and Bottleneck blocks | `C2f`, `C3k2`, `C2PSA`, `SPPF`, `Bottleneck`, `DFL` |
| `nn/modules/transformer.py` | Attention and Transformer layers | `AIFI`, `MLP`, `DeformableTransformerDecoder` |
| `nn/modules/head.py` | Task-specific prediction heads | `Detect`, `Segment`, `Pose`, `OBB`, `Classify` |

**Sources:** [ultralytics/nn/modules/__init__.py:20-109](), [ultralytics/nn/modules/__init__.py:111-194]()

---

## Convolutional Building Blocks

The foundation of the architecture lies in `nn/modules/conv.py`. These modules handle spatial feature extraction and downsampling.

### Standard Convolution (`Conv`)
The `Conv` class is the most frequently used module, encapsulating a 2D convolution, batch normalization, and an activation function (defaulting to `SiLU`) [ultralytics/nn/modules/conv.py:39-49]().

- **Auto-padding**: Uses the `autopad` function to ensure output spatial dimensions match the input when stride is 1 [ultralytics/nn/modules/conv.py:30-36]().
- **Fusion**: Supports `forward_fuse` for inference, where batch normalization is merged into the convolutional weights to reduce latency [ultralytics/nn/modules/conv.py:80-89]().

### Depth-wise and Specialized Convolutions
- **`DWConv`**: Implements depth-wise convolutions by setting groups equal to the greatest common divisor of input and output channels [ultralytics/nn/modules/conv.py:186-200]().
- **`Conv2`**: A simplified re-parameterizable module that adds a 1x1 convolution in parallel to a 3x3 convolution during training, which is later fused for inference [ultralytics/nn/modules/conv.py:92-148]().
- **`LightConv`**: Combines a 1x1 `Conv` with a `DWConv`, optimized for efficiency in architectures like HGNetV2 [ultralytics/nn/modules/conv.py:150-183]().

**Sources:** [ultralytics/nn/modules/conv.py:39-78](), [ultralytics/nn/modules/conv.py:92-148](), [ultralytics/nn/modules/conv.py:150-183](), [ultralytics/nn/modules/conv.py:186-200]()

---

## Structural Blocks and CSP Modules

Defined in `nn/modules/block.py`, these modules manage the data flow through the network's backbone and neck, often employing Cross Stage Partial (CSP) designs to balance gradient flow and computational cost.

### Spatial Pyramid Pooling (SPP and SPPF)
These blocks aggregate features from different scales to increase the receptive field.
- **`SPPF` (Spatial Pyramid Pooling - Fast)**: Uses sequential max-pooling with a fixed kernel size (default 5) to achieve the same effect as `SPP` but with significantly lower latency [ultralytics/nn/modules/block.py:211-232]().

### CSP and Attention Variants
The repository implements several generations of CSP blocks and attention-augmented structures:
- **`C2f`**: A fast implementation introduced in YOLOv8 that increases the number of shortcut connections [ultralytics/nn/modules/block.py:36]().
- **`C3k2`**: A flexible CSP block used in YOLO11 that allows for variable kernel sizes and bottleneck structures [ultralytics/nn/modules/block.py:41]().
- **`C2PSA`**: Integrates Pointwise Spatial Attention (`PSA`) within a CSP-style block to enhance global context modeling [ultralytics/nn/modules/block.py:20]().
- **`HGBlock` & `HGStem`**: Building blocks for PPHGNetV2 backbones, utilizing `LightConv` and sequential pooling [ultralytics/nn/modules/block.py:107-185]().

### Distribution Focal Loss (`DFL`)
A specialized block used in the detection head to predict bounding box offsets as a distribution rather than a single point, improving localization accuracy. It applies a 1x1 convolution with fixed weights representing the integral operation [ultralytics/nn/modules/block.py:60-83]().

**Sources:** [ultralytics/nn/modules/block.py:18-57](), [ultralytics/nn/modules/block.py:60-83](), [ultralytics/nn/modules/block.py:107-185](), [ultralytics/nn/modules/block.py:211-232]()

---

## Module Hierarchy and Data Flow

The following diagram bridges the natural language architecture concepts to the specific code entities used in model construction.

```mermaid
graph TD
    subgraph "ultralytics/nn/modules/conv.py"
        Conv["Conv (Conv2d + BN + Act)"]
        DWConv["DWConv (Depthwise)"]
        LightConv["LightConv (1x1 Conv + DWConv)"]
    end

    subgraph "ultralytics/nn/modules/block.py"
        Bottleneck["Bottleneck (Residual Block)"]
        C2f["C2f (CSP with Split/Concat)"]
        C3k2["C3k2 (Enhanced CSP)"]
        SPPF["SPPF (Fast Pooling)"]
        PSA_Block["PSA (Pointwise Spatial Attention)"]
    end

    subgraph "ultralytics/nn/modules/head.py"
        Detect["Detect (Prediction Head)"]
        DFL_Block["DFL (Distribution Focal Loss)"]
    end

    Conv --> Bottleneck
    Bottleneck --> C2f
    Bottleneck --> C3k2
    C2f --> SPPF
    PSA_Block --> C2f
    C3k2 --> Detect
    DFL_Block --> Detect
```

**Diagram: Module Composition Hierarchy**

**Sources:** [ultralytics/nn/modules/conv.py:39-78](), [ultralytics/nn/modules/block.py:32-55](), [ultralytics/nn/modules/block.py:60-83](), [ultralytics/nn/modules/head.py:37-133]()

---

## Detection Heads and Training Losses

The prediction heads in `nn/modules/head.py` translate high-level feature maps into task-specific outputs, while `utils/loss.py` defines the criteria for optimizing these outputs.

### `Detect` Head
The standard head for object detection.
- **Structure**: Uses decoupled branches for bounding box regression (`cv2`) and classification (`cv3`) [ultralytics/nn/modules/head.py:118-132]().
- **End-to-End**: Supports NMS-free inference via `one2one_cv2` and `one2one_cv3` branches when `end2end=True` [ultralytics/nn/modules/head.py:135-137]().
- **Decoding**: Uses `dist2bbox` and `make_anchors` from `ultralytics.utils.tal` to convert raw tensor outputs into bounding box coordinates [ultralytics/nn/modules/head.py:14]().

### Loss Functions
- **`BboxLoss`**: Computes IoU and DFL losses for bounding boxes [ultralytics/utils/loss.py:111-155]().
- **`FocalLoss` & `VarifocalLoss`**: Address class imbalance by focusing on hard-to-classify examples [ultralytics/utils/loss.py:22-86]().
- **`DFLoss`**: Criterion class for computing Distribution Focal Loss (DFL) specifically [ultralytics/utils/loss.py:89-109]().

```mermaid
graph LR
    subgraph "Head Entity (nn/modules/head.py)"
        DetectHead["Detect"]
        cv2["cv2 (Box Branch)"]
        cv3["cv3 (Cls Branch)"]
    end

    subgraph "Loss Logic (utils/loss.py)"
        BboxLoss["BboxLoss (IoU + DFL)"]
        VFL["VarifocalLoss"]
        DFLoss["DFLoss"]
    end

    DetectHead --> cv2
    DetectHead --> cv3
    cv2 -.-> BboxLoss
    BboxLoss -.-> DFLoss
    cv3 -.-> VFL
```

**Diagram: Head-to-Loss Association**

**Sources:** [ultralytics/nn/modules/head.py:37-172](), [ultralytics/utils/loss.py:22-155]()

---

## Transformer and Attention Modules

Defined in `nn/modules/transformer.py`, these blocks leverage self-attention mechanisms for global feature modeling.

### Transformer Encoder
- **`TransformerEncoderLayer`**: Implements a standard transformer layer with multi-head attention (`ma`) and a feedforward network (`fc1`, `fc2`) [ultralytics/nn/modules/transformer.py:32-49]().
- **`AIFI`**: An All-Levels Feature Interaction module that extends the encoder layer to handle 2D spatial data with positional embeddings [ultralytics/nn/modules/transformer.py:171-186]().

### Attention Mechanisms
- **`PSA` (Pointwise Spatial Attention)**: Aggregates spatial information to refine feature maps [ultralytics/nn/modules/block.py:26]().
- **`MSDeformAttn`**: Multi-scale deformable attention used in RT-DETR architectures for efficient global interaction [ultralytics/nn/modules/transformer.py:25]().

**Sources:** [ultralytics/nn/modules/transformer.py:32-186](), [ultralytics/nn/modules/block.py:18-32]()

---

## Utility and Support Modules

### Segmentation and Depth
- **`Proto`**: Generates mask prototypes for segmentation models, utilizing transposed convolutions for upsampling [ultralytics/nn/modules/block.py:85-104]().
- **`Depth`**: Specialized head for depth estimation tasks [ultralytics/nn/modules/head.py:25]().

**Sources:** [ultralytics/nn/modules/block.py:85-104](), [ultralytics/nn/modules/head.py:22-34]()

---

# Page: Specialized Model Variants

# Specialized Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/models/fast-sam.md](docs/en/models/fast-sam.md)
- [docs/en/models/llm.md](docs/en/models/llm.md)
- [docs/en/models/mobile-sam.md](docs/en/models/mobile-sam.md)
- [docs/en/models/rtdetr.md](docs/en/models/rtdetr.md)
- [docs/en/models/sam-2.md](docs/en/models/sam-2.md)
- [docs/en/models/sam-3.md](docs/en/models/sam-3.md)
- [docs/en/models/sam.md](docs/en/models/sam.md)
- [docs/en/models/yolo-nas.md](docs/en/models/yolo-nas.md)
- [docs/en/models/yolo-world.md](docs/en/models/yolo-world.md)
- [docs/en/models/yolo11.md](docs/en/models/yolo11.md)
- [docs/en/models/yolo26.md](docs/en/models/yolo26.md)
- [docs/en/models/yoloe.md](docs/en/models/yoloe.md)
- [docs/en/models/yolov10.md](docs/en/models/yolov10.md)
- [docs/en/models/yolov4.md](docs/en/models/yolov4.md)
- [docs/en/models/yolov5.md](docs/en/models/yolov5.md)
- [docs/en/models/yolov6.md](docs/en/models/yolov6.md)
- [docs/en/models/yolov7.md](docs/en/models/yolov7.md)
- [docs/en/models/yolov8.md](docs/en/models/yolov8.md)
- [docs/en/models/yolov9.md](docs/en/models/yolov9.md)
- [docs/en/reference/models/__init__.md](docs/en/reference/models/__init__.md)
- [docs/en/reference/models/llm.md](docs/en/reference/models/llm.md)
- [ultralytics/data/annotator.py](ultralytics/data/annotator.py)
- [ultralytics/data/split_dota.py](ultralytics/data/split_dota.py)
- [ultralytics/models/__init__.py](ultralytics/models/__init__.py)
- [ultralytics/models/fastsam/model.py](ultralytics/models/fastsam/model.py)
- [ultralytics/models/llm.py](ultralytics/models/llm.py)
- [ultralytics/models/nas/model.py](ultralytics/models/nas/model.py)
- [ultralytics/models/sam/build.py](ultralytics/models/sam/build.py)
- [ultralytics/models/sam/model.py](ultralytics/models/sam/model.py)
- [ultralytics/models/sam/modules/blocks.py](ultralytics/models/sam/modules/blocks.py)
- [ultralytics/models/sam/modules/decoders.py](ultralytics/models/sam/modules/decoders.py)
- [ultralytics/models/sam/modules/encoders.py](ultralytics/models/sam/modules/encoders.py)
- [ultralytics/models/sam/modules/sam.py](ultralytics/models/sam/modules/sam.py)
- [ultralytics/models/sam/modules/tiny_encoder.py](ultralytics/models/sam/modules/tiny_encoder.py)
- [ultralytics/models/sam/modules/utils.py](ultralytics/models/sam/modules/utils.py)
- [ultralytics/models/sam/predict.py](ultralytics/models/sam/predict.py)
- [ultralytics/models/sam/sam3/decoder.py](ultralytics/models/sam/sam3/decoder.py)
- [ultralytics/models/sam/sam3/encoder.py](ultralytics/models/sam/sam3/encoder.py)
- [ultralytics/models/sam/sam3/geometry_encoders.py](ultralytics/models/sam/sam3/geometry_encoders.py)
- [ultralytics/models/sam/sam3/model_misc.py](ultralytics/models/sam/sam3/model_misc.py)
- [ultralytics/models/sam/sam3/necks.py](ultralytics/models/sam/sam3/necks.py)
- [ultralytics/models/sam/sam3/vitdet.py](ultralytics/models/sam/sam3/vitdet.py)
- [ultralytics/models/sam/sam3/vl_combiner.py](ultralytics/models/sam/sam3/vl_combiner.py)
- [ultralytics/models/utils/loss.py](ultralytics/models/utils/loss.py)
- [ultralytics/models/utils/ops.py](ultralytics/models/utils/ops.py)
- [ultralytics/models/yolo/__init__.py](ultralytics/models/yolo/__init__.py)
- [ultralytics/models/yolo/model.py](ultralytics/models/yolo/model.py)
- [ultralytics/models/yolo/yoloe/predict.py](ultralytics/models/yolo/yoloe/predict.py)
- [ultralytics/optim/muon.py](ultralytics/optim/muon.py)

</details>



## Purpose and Scope

This document covers specialized YOLO model variants that extend beyond the standard task-specific architectures. These models implement unique detection paradigms including transformer-based detection (RT-DETR), open-vocabulary object detection (YOLO-World), and promptable segmentation systems (SAM, SAM 2, SAM 2.1, SAM 3, YOLOE). It details the implementation of video tracking memory mechanisms, open-vocabulary modules, NMS-free end-to-end inference, and the MuSGD optimizer.

## Overview of Specialized Models

Ultralytics YOLO includes families of specialized model variants that implement advanced techniques beyond traditional anchor-based or anchor-free approaches:

| Model Class | Primary Use Case | Key Feature | Implementation |
|-------------|------------------|-------------|-------------------|
| `SAM` | Promptable Segmentation | Zero-shot image segmentation | `SAMModel` in [ultralytics/models/sam/modules/sam.py:25-80]() |
| `SAM2` | Video Segmentation | Memory-based tracking & segmentation | `SAM2Model` in [ultralytics/models/sam/modules/sam.py:91-136]() |
| `RTDETR` | Real-time detection | Transformer decoder with denoising | `RTDETRDetectionModel` in [ultralytics/nn/tasks.py:712-846]() |
| `YOLO-World` | Open-vocabulary detection | CLIP integration for text-based classes | `WorldModel` in [ultralytics/nn/tasks.py:848-976]() |
| `YOLOE` | Prompt-based detection | Text and visual prompt support | `YOLOEModel` in [ultralytics/nn/tasks.py:978-1229]() |
| `YOLO12` | Attention-Centric Detection | Area-attention based backbone | `YOLO` in [ultralytics/models/yolo/model.py:28-86]() |
| `YOLO26` | End-to-end NMS-free | Optimized edge deployment | `YOLO` in [ultralytics/models/yolo/model.py:28-86]() |

### Specialized Model Class Hierarchy

```mermaid
graph TB
    BaseModel["BaseModel<br/>(nn/tasks.py)"]
    DetectionModel["DetectionModel<br/>(nn/tasks.py)"]
    SegmentationModel["SegmentationModel<br/>(nn/tasks.py)"]
    
    RTDETRDetectionModel["RTDETRDetectionModel<br/>(nn/tasks.py)"]
    WorldModel["WorldModel<br/>(nn/tasks.py)"]
    YOLOEModel["YOLOEModel<br/>(nn/tasks.py)"]
    YOLOESegModel["YOLOESegModel<br/>(nn/tasks.py)"]
    
    BaseModel --> DetectionModel
    BaseModel --> SegmentationModel
    
    DetectionModel --> RTDETRDetectionModel
    DetectionModel --> WorldModel
    DetectionModel --> YOLOEModel
    
    YOLOEModel --> YOLOESegModel
    SegmentationModel --> YOLOESegModel
    
    RTDETRDetectionModel -.->|"uses"| RTDETRDecoder["RTDETRDecoder"]
    WorldModel -.->|"uses"| WorldDetect["WorldDetect Head"]
    YOLOEModel -.->|"uses"| YOLOEDetect["YOLOEDetect Head"]
```
Sources: [ultralytics/nn/tasks.py:102-1278](), [ultralytics/models/yolo/model.py:28-127]()

## Segment Anything Models (SAM, SAM 2, SAM 3)

The SAM family provides advanced image and video segmentation through promptable interfaces.

### SAM (Segment Anything Model)
The original SAM architecture consists of a heavy image encoder (ViT), a prompt encoder (points, boxes, masks), and a lightweight mask decoder.
- **Image Encoder**: ViT-based backbone `ImageEncoderViT` [ultralytics/models/sam/modules/sam.py:33]().
- **Prompt Encoder**: Processes spatial or text clues `PromptEncoder` [ultralytics/models/sam/modules/sam.py:34]().
- **Mask Decoder**: Predicts object masks from image and prompt embeddings `MaskDecoder` [ultralytics/models/sam/modules/sam.py:35]().

### SAM 2 and Video Tracking
SAM 2 introduces a **Memory Mechanism** to handle temporal dependencies in video, allowing for real-time tracking of objects even during occlusions [docs/en/models/sam-2.md:52-55]().

**SAM 2 Memory Architecture**
```mermaid
graph LR
    Frame["Input Video Frame"]
    Encoder["Image/Video Encoder<br/>(ImageEncoderViT)"]
    MemAttn["Memory Attention<br/>(SAM2TwoWayTransformer)"]
    MemBank["Memory Bank"]
    Decoder["SAM2MaskDecoder"]
    
    Frame --> Encoder
    Encoder --> MemAttn
    MemBank --> MemAttn
    MemAttn --> Decoder
    Decoder --> Result["Mask + Memory Update"]
    Result --> MemBank
```
Sources: [ultralytics/models/sam/modules/sam.py:91-136](), [docs/en/models/sam-2.md:71-78]()

### SAM 3: Promptable Concept Segmentation (PCS)
SAM 3 enables detecting and tracking **all instances** of a visual concept using text or image exemplars [docs/en/models/sam-3.md:15-44]().
- **Presence Head**: A learned global token that predicts whether the target concept is present in the image, decoupling recognition from localization [docs/en/models/sam-3.md:70-71, 78]().
- **Interactive Exemplar Refinement**: Users can add positive or negative image exemplars to iteratively refine results [docs/en/models/sam-3.md:86]().
- **SA-Co Dataset**: Trained on the Segment Anything with Concepts dataset, featuring 1.1M images and 11M concept annotations [docs/en/models/sam-3.md:91-95]().

## RT-DETR: Real-Time DEtection TRansformer

`RTDETRDetectionModel` implements an end-to-end detection architecture that eliminates the need for Non-Maximum Suppression (NMS) by using a transformer decoder [ultralytics/nn/tasks.py:712-846]().

### Key Implementation Details
1. **RTDETRDecoder**: Replaces traditional heads. It generates fixed-size queries that are refined into object predictions [ultralytics/nn/tasks.py:843-844]().
2. **Efficient Hybrid Encoder**: Transforms multiscale features via Intrascale Feature Interaction (AIFI) and Cross-scale Feature-fusion Module (CCFM) [docs/en/models/rtdetr.md:24-28]().
3. **Denoising Training**: Uses `dn_meta` to improve convergence during training by adding noise to ground truth boxes [ultralytics/nn/tasks.py:767-811]().
4. **Adaptable Inference**: Supports `eval_idx` to stop decoding early and `num_queries` to reduce query count for lower latency [docs/en/models/rtdetr.md:84-87]().

## Open-Vocabulary and Promptable Models

### YOLO-World
`WorldModel` integrates CLIP to detect arbitrary objects based on text prompts [ultralytics/nn/tasks.py:848-976]().
- **Text Feature Extraction**: Encodes class names into embeddings using a text encoder [ultralytics/nn/tasks.py:896-917]().
- **Offline Vocabulary**: `set_classes()` allows caching text embeddings to remove the CLIP model dependency during inference [ultralytics/nn/tasks.py:885-894]().

### YOLOE
`YOLOEModel` supports text prompts, image exemplars, and internal vocabulary prompts for open-vocabulary detection and segmentation [docs/en/models/yoloe.md:34-44]().

**YOLOE Data Flow**
```mermaid
graph TD
    Text["Text Prompt"] --> TEnc["RepRTA<br/>(Region-Text Alignment)"]
    Visual["Visual Prompt"] --> VEnc["SAVPE<br/>(Visual Prompt Encoder)"]
    Internal["Internal Vocabulary"] --> LRPC["LRPC<br/>(Lazy Prompt Contrast)"]
    TEnc --> Head["YOLOEDetect Head"]
    VEnc --> Head
    LRPC --> Head
    Img["Input Image"] --> Backbone["CSP-Darknet Backbone"]
    Backbone --> Head
    Head --> Out["Detections / Masks"]
```
Sources: [ultralytics/nn/tasks.py:978-1229](), [docs/en/models/yoloe.md:34-42]()

- **RepRTA**: Re-parameterizable Region-Text Alignment that refines text embeddings from CLIP with zero inference overhead [docs/en/models/yoloe.md:36]().
- **SAVPE**: Semantic-Activated Visual Prompt Encoder for one-shot detection using reference images [docs/en/models/yoloe.md:38]().
- **LRPC**: Lazy Region-Prompt Contrast for prompt-free open-set recognition using internal embeddings [docs/en/models/yoloe.md:40]().

## Specialized Architecture Features

### YOLO12 and YOLO26
- **YOLO12**: Introduces an attention-centric architecture, utilizing area-attention mechanisms in the backbone to enhance feature extraction for complex scenes [docs/en/models/yolo11.md:32-33]().
- **YOLO26**: Features optimized NMS-free inference using **consistent dual assignment** during training to eliminate post-processing bottlenecks [docs/en/models/yolo26.md:51, 80]().
- **DFL Removal**: YOLO26 removes Distribution Focal Loss (DFL) to simplify inference and broaden support for edge devices [docs/en/models/yolo26.md:53, 60-61]().

### MuSGD Optimizer
YOLO26 introduces the **MuSGD optimizer**, a hybrid of SGD and Muon (inspired by the Muon optimizer for LLMs). This optimizer brings enhanced stability and faster convergence by transferring LLM optimization advances into computer vision [docs/en/models/yolo26.md:53, 69-70](). The Muon implementation utilizes orthogonalization to stabilize training [ultralytics/optim/muon.py:1-40]().

### Specialized Inference Mechanisms
The `Predictor` class in `ultralytics/models/sam/predict.py` implements specialized logic for interactive segmentation:
- **`set_image(im)`**: Preprocesses and caches image features to allow rapid multiple prompting [ultralytics/models/sam/predict.py:238-255]().
- **`set_prompts(prompts)`**: Updates internal state with points, bboxes, or masks for the next inference call [ultralytics/models/sam/predict.py:270-282]().

Sources: [ultralytics/models/sam/predict.py:45-300](), [ultralytics/models/yolo/model.py:56-86](), [docs/en/models/yoloe.md:28-44](), [docs/en/models/sam-3.md:60-88](), [docs/en/models/yolo26.md:11-53](), [ultralytics/optim/muon.py:1-40]()

---

# Page: Training System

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

# Page: Training Pipeline and Configuration

# Training Pipeline and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/models/yolo12.md](docs/en/models/yolo12.md)
- [docs/en/modes/train.md](docs/en/modes/train.md)
- [docs/en/modes/val.md](docs/en/modes/val.md)
- [docs/en/reference/engine/results.md](docs/en/reference/engine/results.md)
- [docs/en/reference/utils/torch_utils.md](docs/en/reference/utils/torch_utils.md)
- [docs/en/usage/cfg.md](docs/en/usage/cfg.md)
- [docs/model_data.py](docs/model_data.py)
- [pyproject.toml](pyproject.toml)
- [tests/cache_test_assets.py](tests/cache_test_assets.py)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_exports.py](tests/test_exports.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/cfg/default.yaml](ultralytics/cfg/default.yaml)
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
- [ultralytics/utils/autobatch.py](ultralytics/utils/autobatch.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/dist.py](ultralytics/utils/dist.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



This page documents the training pipeline infrastructure in Ultralytics YOLO, focusing on the `BaseTrainer` class, configuration system, optimizer setup, and training loop execution.

## Overview

The training system is built around the `BaseTrainer` class in [ultralytics/engine/trainer.py:72-121](). It provides a unified foundation for training YOLO models across different tasks—including detection, segmentation, classification, pose, and OBB—while supporting both single-GPU and multi-GPU Distributed Data Parallel (DDP) training. The configuration system uses a hierarchical override mechanism that merges default values from `default.yaml` with user-specified parameters.

---

## Configuration System

### Configuration Structure

The configuration system is implemented in [ultralytics/cfg/__init__.py]() and uses a two-tier architecture: a base configuration dictionary (`DEFAULT_CFG_DICT`) merged with user overrides via `get_cfg`.

**Configuration Loading Flow**

```mermaid
flowchart TD
    DEFAULT_CFG["DEFAULT_CFG_DICT<br/>(default.yaml)"]
    UserOverrides["User Overrides<br/>(dict or YAML)"]
    cfg2dict["cfg2dict()"]
    check_dict_alignment["check_dict_alignment()"]
    MergedDict["Merged Configuration<br/>(dict)"]
    check_cfg["check_cfg()"]
    ValidatedConfig["Validated Config"]
    IterableSimpleNamespace["IterableSimpleNamespace"]
    FinalConfig["Final Configuration<br/>(args)"]
    
    DEFAULT_CFG --> cfg2dict
    UserOverrides --> cfg2dict
    cfg2dict --> check_dict_alignment
    check_dict_alignment --> MergedDict
    MergedDict --> check_cfg
    check_cfg --> ValidatedConfig
    ValidatedConfig --> IterableSimpleNamespace
    IterableSimpleNamespace --> FinalConfig
```

Sources: [ultralytics/cfg/__init__.py:279-323](), [ultralytics/utils/__init__.py:67]()

### Key Configuration Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `get_cfg()` | Load and merge configuration with overrides | [ultralytics/cfg/__init__.py:279-323]() |
| `cfg2dict()` | Convert configuration object to dictionary | [ultralytics/cfg/__init__.py:245-276]() |
| `check_cfg()` | Validate configuration types and values | [ultralytics/cfg/__init__.py:326-410]() |
| `check_dict_alignment()` | Verify override keys match base config | [ultralytics/cfg/__init__.py:413-448]() |

### Configuration Parameter Categories

Configuration parameters are validated by type and stored in frozen sets to ensure data integrity during the `check_cfg` process.

```mermaid
graph LR
    ConfigParams["Configuration Parameters"]
    
    FloatKeys["CFG_FLOAT_KEYS<br/>warmup_epochs, box,<br/>cls, dfl, degrees,<br/>shear, time, workspace,<br/>batch"]
    FractionKeys["CFG_FRACTION_KEYS<br/>dropout, lr0, lrf,<br/>momentum, weight_decay,<br/>hsv_h, hsv_s, hsv_v,<br/>translate, scale,<br/>mosaic, mixup, conf, iou"]
    IntKeys["CFG_INT_KEYS<br/>epochs, patience,<br/>workers, seed,<br/>close_mosaic, max_det,<br/>vid_stride, save_period"]
    BoolKeys["CFG_BOOL_KEYS<br/>save, verbose, rect,<br/>cos_lr, val, half,<br/>plots, show, augment,<br/>nms, profile"]
    
    ConfigParams --> FloatKeys
    ConfigParams --> FractionKeys
    ConfigParams --> IntKeys
    ConfigParams --> BoolKeys
```

Sources: [ultralytics/cfg/__init__.py:199-242]()

---

## BaseTrainer Architecture

### Class Structure

The `BaseTrainer` class serves as the foundation for all task-specific trainers. Subclasses such as `DetectionTrainer`, `SegmentationTrainer`, `PoseTrainer`, and `ClassificationTrainer` extend this class to implement task-specific data loading and loss labeling.

```mermaid
classDiagram
    class BaseTrainer {
        +SimpleNamespace args
        +BaseValidator validator
        +nn.Module model
        +dict callbacks
        +Path save_dir
        +Path wdir
        +Path last
        +Path best
        +int batch_size
        +int epochs
        +int start_epoch
        +device device
        +bool amp
        +GradScaler scaler
        +ModelEMA ema
        +Optimizer optimizer
        +LRScheduler scheduler
        +float best_fitness
        +dict metrics
        
        +__init__(cfg, overrides, _callbacks)
        +train()
        -_do_train()
        -_setup_train()
        -_setup_scheduler()
        -_setup_ddp()
        +build_optimizer(model, name, lr, momentum, decay, iterations)
        +save_model()
        +get_dataset()
        +setup_model()
    }
    class DetectionTrainer {
        +build_dataset(img_path, mode, batch)
        +get_dataloader(dataset_path, batch_size, rank, mode)
        +preprocess_batch(batch)
        +set_model_attributes()
    }
    class ClassificationTrainer {
        +build_dataset(img_path, mode, batch)
        +get_dataloader(dataset_path, batch_size, rank, mode)
        +setup_model()
    }
    BaseTrainer <|-- DetectionTrainer
    BaseTrainer <|-- ClassificationTrainer
```

Sources: [ultralytics/engine/trainer.py:72-121](), [ultralytics/models/yolo/detect/train.py:24-53](), [ultralytics/models/yolo/classify/train.py:19-50]()

### Initialization Process

The `BaseTrainer.__init__()` method initializes the training environment, including directory creation, device selection via `select_device`, and seed initialization.

```mermaid
flowchart TD
    Start["BaseTrainer.__init__(cfg, overrides)"]
    GetCfg["get_cfg(cfg, overrides)"]
    CheckResume["check_resume(overrides)"]
    SelectDevice["select_device(args.device)"]
    InitSeeds["init_seeds(args.seed)"]
    
    CreateDirs["Create save_dir & weights/"]
    SaveArgs["YAML.save('args.yaml')"]
    
    InitCallbacks["callbacks.get_default_callbacks()"]
    
    Start --> GetCfg
    GetCfg --> CheckResume
    CheckResume --> SelectDevice
    SelectDevice --> InitSeeds
    InitSeeds --> CreateDirs
    CreateDirs --> SaveArgs
    SaveArgs --> InitCallbacks
```

Sources: [ultralytics/engine/trainer.py:123-204](), [ultralytics/utils/torch_utils.py:64]()

---

## Training Loop

### Entry Point: train() Method

The `train()` method determines whether to use multi-GPU Distributed Data Parallel (DDP) or single-device training. If multiple GPUs are detected, it spawns a subprocess using a command generated by `generate_ddp_command`.

```mermaid
flowchart TD
    TrainCall["BaseTrainer.train()"]
    CheckDDP{"self.world_size > 1?"}
    
    GenerateCmd["generate_ddp_command()"]
    RunSubprocess["subprocess.run(cmd)"]
    DDPCleanup["ddp_cleanup()"]
    
    DoTrain["_do_train()"]
    
    TrainCall --> CheckDDP
    CheckDDP -->|Yes| GenerateCmd
    GenerateCmd --> RunSubprocess
    RunSubprocess --> DDPCleanup
    
    CheckDDP -->|No| DoTrain
```

Sources: [ultralytics/engine/trainer.py:218-244](), [ultralytics/utils/dist.py:48]()

### Training Setup: _setup_train()

The `_setup_train()` method prepares all training components, including the model, dataset loaders, and optimizer. It also initializes `ModelEMA` for exponential moving averages of model weights.

```mermaid
flowchart TD
    SetupTrain["_setup_train()"]
    
    SetupModel["setup_model()"]
    CheckAMP["check_amp(model)"]
    CreateScaler["torch.amp.GradScaler(enabled=amp)"]
    
    BuildDataloaders["get_dataset() & get_dataloader()"]
    CreateEMA["ModelEMA(model)"]
    
    BuildOptimizer["build_optimizer()"]
    SetupScheduler["_setup_scheduler()"]
    
    SetupTrain --> SetupModel
    SetupModel --> CheckAMP
    CheckAMP --> CreateScaler
    CreateScaler --> BuildDataloaders
    BuildDataloaders --> CreateEMA
    CreateEMA --> BuildOptimizer
    BuildOptimizer --> SetupScheduler
```

Sources: [ultralytics/engine/trainer.py:265-359](), [ultralytics/utils/torch_utils.py:56]()

### Main Training Loop: _do_train()

The `_do_train()` method executes the core training logic across epochs and batches, handling the forward pass, loss calculation, backpropagation, and optimizer updates.

```mermaid
flowchart TD
    DoTrain["_do_train()"]
    EpochLoop["for epoch in range(epochs)"]
    BatchLoop["for i, batch in enumerate(train_loader)"]
    
    Preprocess["preprocess_batch(batch)"]
    Forward["with autocast: model(batch)"]
    Loss["Compute Loss"]
    Backward["scaler.scale(loss).backward()"]
    
    OptimizerStep["scaler.step(optimizer) & scaler.update()"]
    EMAUpdate["ema.update(model)"]
    
    DoTrain --> EpochLoop
    EpochLoop --> BatchLoop
    BatchLoop --> Preprocess
    Preprocess --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> EMAUpdate
```

Sources: [ultralytics/engine/trainer.py:360-467](), [ultralytics/models/yolo/detect/train.py:107-137]()

---

## Optimizer and Scheduler

### build_optimizer()

The optimizer is constructed with three parameter groups to apply weight decay selectively. It supports standard optimizers like SGD, Adam, and AdamW, as well as the specialized `MuSGD` for certain architectures [ultralytics/optim.py:32]().

| Group | Parameter Type | Weight Decay |
|-------|----------------|--------------|
| `g` | Normalization (BN, LN) | 0.0 |
| `p1` | Weights | `args.weight_decay` |
| `p2` | Biases | 0.0 |

Sources: [ultralytics/engine/trainer.py:532-564](), [ultralytics/optim.py:32]()

### Scheduler Setup

The learning rate scheduler supports both linear and cosine (one-cycle) decay. The `one_cycle` function is used to generate a cosine-based decay curve that starts from `lr0` and ends at `lrf`.

Sources: [ultralytics/engine/trainer.py:575-594](), [ultralytics/utils/torch_utils.py:62]()

---

## Mixed Precision (AMP)

Automatic Mixed Precision (AMP) is handled via `torch.amp.autocast` and `GradScaler`. This allows the model to use FP16 for faster computation while maintaining FP32 for critical operations to prevent numerical instability.

- **Autocast:** The `autocast` utility function selects the appropriate context manager based on the PyTorch version and device [ultralytics/utils/torch_utils.py:99-130]().
- **GradScaler:** The `scaler` scales the loss to prevent gradient underflow during backpropagation in half-precision [ultralytics/engine/trainer.py:452]().

Sources: [ultralytics/engine/trainer.py:428-454](), [ultralytics/utils/checks.py:47]()

---

## Multi-GPU (DDP)

Distributed Data Parallel (DDP) setup involves initializing the process group and wrapping the model for parallel execution across multiple GPUs.

1. **Initialization:** Initializes the process group using the `nccl` backend for GPU training [ultralytics/engine/trainer.py:258]().
2. **Wrapping:** The model is wrapped in `nn.parallel.DistributedDataParallel` for the specific `RANK` assigned to the process [ultralytics/engine/trainer.py:310]().
3. **Cleanup:** `ddp_cleanup()` is called at the end of training to terminate the process group and clean up temporary files [ultralytics/utils/dist.py:48-75]().

Sources: [ultralytics/engine/trainer.py:253-264](), [ultralytics/utils/dist.py:48-75]()

---

# Page: Validation System and Metrics

# Validation System and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultralytics/data/build.py](ultralytics/data/build.py)
- [ultralytics/data/loaders.py](ultralytics/data/loaders.py)
- [ultralytics/engine/predictor.py](ultralytics/engine/predictor.py)
- [ultralytics/engine/validator.py](ultralytics/engine/validator.py)
- [ultralytics/models/yolo/classify/val.py](ultralytics/models/yolo/classify/val.py)
- [ultralytics/models/yolo/detect/val.py](ultralytics/models/yolo/detect/val.py)
- [ultralytics/models/yolo/obb/val.py](ultralytics/models/yolo/obb/val.py)
- [ultralytics/models/yolo/pose/val.py](ultralytics/models/yolo/pose/val.py)
- [ultralytics/models/yolo/segment/val.py](ultralytics/models/yolo/segment/val.py)
- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)

</details>



## Purpose and Scope

This document describes the validation system used to evaluate YOLO model performance across different tasks (detection, segmentation, pose estimation, classification, OBB). It covers the validation pipeline architecture, metrics computation (mAP, precision, recall), IoU calculations, confusion matrix generation, and result visualization. For information about the training pipeline, see [Training Pipeline and Configuration](ultralytics/engine/trainer.py). For prediction and inference, see [Prediction Pipeline](ultralytics/engine/predictor.py).

---

## Validation Pipeline Architecture

The validation system follows a hierarchical design with `BaseValidator` as the foundation and task-specific validators extending it. Each validator handles preprocessing, inference, postprocessing, metrics computation, and result visualization.

### Validator Class Hierarchy

```mermaid
graph TB
    BaseValidator["BaseValidator<br/>ultralytics/engine/validator.py<br/>Core validation logic"]
    
    DetectionValidator["DetectionValidator<br/>ultralytics/models/yolo/detect/val.py<br/>Object detection validation"]
    
    SegmentationValidator["SegmentationValidator<br/>ultralytics/models/yolo/segment/val.py<br/>Instance segmentation"]
    
    PoseValidator["PoseValidator<br/>ultralytics/models/yolo/pose/val.py<br/>Keypoint detection"]
    
    OBBValidator["OBBValidator<br/>ultralytics/models/yolo/obb/val.py<br/>Oriented bounding boxes"]
    
    ClassificationValidator["ClassificationValidator<br/>ultralytics/models/yolo/classify/val.py<br/>Image classification"]
    
    BaseValidator --> DetectionValidator
    DetectionValidator --> SegmentationValidator
    DetectionValidator --> PoseValidator
    DetectionValidator --> OBBValidator
    BaseValidator --> ClassificationValidator
    
    style BaseValidator stroke-width:3px
```

**Sources:** [ultralytics/engine/validator.py:58-107](), [ultralytics/models/yolo/detect/val.py:21-42](), [ultralytics/models/yolo/segment/val.py:18-36](), [ultralytics/models/yolo/pose/val.py:16-53](), [ultralytics/models/yolo/obb/val.py:18-44](), [ultralytics/models/yolo/classify/val.py:18-54]()

### Validation Execution Flow

The `BaseValidator.__call__` method drives the validation loop, orchestrating the data flow from the dataloader through the model to the metrics calculators.

```mermaid
flowchart TD
    Start["BaseValidator.__call__<br/>ultralytics/engine/validator.py"] --> InitMetrics["init_metrics<br/>Initialize metrics objects"]
    InitMetrics --> BuildDataloader["get_dataloader<br/>Build validation dataset"]
    BuildDataloader --> LoopStart["Iterate batches"]
    
    LoopStart --> Preprocess["preprocess<br/>Move to device, normalize"]
    Preprocess --> Inference["Model forward pass"]
    Inference --> Postprocess["postprocess<br/>NMS, format outputs"]
    
    Postprocess --> UpdateMetrics["update_metrics<br/>Process predictions vs GT"]
    UpdateMetrics --> SaveOutputs["Optional: save_txt, save_json,<br/>plot_predictions"]
    SaveOutputs --> MoreBatches{"More<br/>batches?"}
    
    MoreBatches -->|Yes| LoopStart
    MoreBatches -->|No| GatherStats["gather_stats<br/>Sync distributed metrics"]
    
    GatherStats --> GetStats["get_stats<br/>Compute final metrics"]
    GetStats --> FinalizeMetrics["finalize_metrics<br/>Plot confusion matrix"]
    FinalizeMetrics --> PrintResults["print_results<br/>Display metrics table"]
    PrintResults --> End["Return results dict"]
```

**Sources:** [ultralytics/engine/validator.py:146-245](), [ultralytics/models/yolo/detect/val.py:169-222]()

---

## Task-Specific Validators

### DetectionValidator

The base validator for object detection tasks. Computes box-based metrics (mAP@0.5, mAP@0.5:0.95, precision, recall) and generates confusion matrices.

| Method | Purpose |
|--------|---------|
| `init_metrics()` | Initialize `DetMetrics`, `ConfusionMatrix`, check for COCO/LVIS dataset [ultralytics/models/yolo/detect/val.py:79-102]() |
| `preprocess()` | Convert images to float/half, move to device, normalize to [0,1] [ultralytics/models/yolo/detect/val.py:64-77]() |
| `postprocess()` | Apply NMS using `nms.non_max_suppression()` [ultralytics/models/yolo/detect/val.py:108-129]() |
| `_prepare_batch()` | Extract ground truth for single image, convert boxes to xyxy format [ultralytics/models/yolo/detect/val.py:131-156]() |
| `_prepare_pred()` | Prepare predictions (handle single_cls mode) [ultralytics/models/yolo/detect/val.py:158-168]() |
| `update_metrics()` | Update metrics stats, confusion matrix, optionally save outputs [ultralytics/models/yolo/detect/val.py:169-222]() |
| `get_stats()` | Call `metrics.process()` to compute final mAP values [ultralytics/models/yolo/detect/val.py:247-253]() |
| `finalize_metrics()` | Plot confusion matrix, set metrics.speed [ultralytics/models/yolo/detect/val.py:255-263]() |
| `eval_json()` | Run COCO evaluation if dataset is COCO format [ultralytics/models/yolo/detect/val.py:382-435]() |

**Key Attributes:**
- `iouv`: IoU thresholds tensor `[0.5, 0.55, ..., 0.95]` (10 thresholds) [ultralytics/models/yolo/detect/val.py:60]()
- `niou`: Number of IoU thresholds (10) [ultralytics/models/yolo/detect/val.py:61]()
- `metrics`: `DetMetrics` instance [ultralytics/models/yolo/detect/val.py:62]()
- `confusion_matrix`: `ConfusionMatrix` instance [ultralytics/models/yolo/detect/val.py:102]()

**Sources:** [ultralytics/models/yolo/detect/val.py:21-435]()

### SegmentationValidator

Extends `DetectionValidator` to add mask-based metrics.

**Key Differences:**
- Uses `SegmentMetrics` which computes both box and mask mAP [ultralytics/models/yolo/segment/val.py:49]()
- Postprocessing extracts mask prototypes and applies `process_mask()` or `process_mask_native()` [ultralytics/models/yolo/segment/val.py:92-107]()
- `_process_batch()` computes both box IoU and mask IoU using `mask_iou()` [ultralytics/models/yolo/segment/val.py:140-167]()

**Sources:** [ultralytics/models/yolo/segment/val.py:18-167](), [ultralytics/utils/metrics.py:174-180]()

### PoseValidator

Extends `DetectionValidator` to add keypoint-based metrics using Object Keypoint Similarity (OKS).

**Key Components:**
- `sigma`: OKS sigma values (default `OKS_SIGMA` for COCO 17 keypoints) [ultralytics/utils/metrics.py:18-24]()
- `kpt_shape`: Shape of keypoints, e.g., `[17, 3]` [ultralytics/models/yolo/pose/val.py:102]()
- Computes keypoint OKS using `kpt_iou()` [ultralytics/utils/metrics.py:1196-1217]()

**Sources:** [ultralytics/models/yolo/pose/val.py:16-107](), [ultralytics/utils/metrics.py:18-24]()

---

## Metrics System

The metrics system is organized into task-specific metric classes that inherit from `SimpleClass` and `DataExportMixin`.

### Metrics Class Hierarchy

```mermaid
graph TB
    SimpleClass["SimpleClass<br/>ultralytics/utils/metrics.py"]
    DataExportMixin["DataExportMixin<br/>ultralytics/utils/metrics.py"]
    
    Metric["Metric<br/>Base for YOLO metrics"]
    
    DetMetrics["DetMetrics<br/>ultralytics/utils/metrics.py<br/>Box mAP50, mAP50-95"]
    SegmentMetrics["SegmentMetrics<br/>ultralytics/utils/metrics.py<br/>Box + Mask mAP"]
    PoseMetrics["PoseMetrics<br/>ultralytics/utils/metrics.py<br/>Box + Keypoint mAP"]
    OBBMetrics["OBBMetrics<br/>ultralytics/utils/metrics.py<br/>OBB mAP"]
    ClassifyMetrics["ClassifyMetrics<br/>ultralytics/utils/metrics.py<br/>Top-1, Top-5 accuracy"]
    
    SimpleClass --> Metric
    DataExportMixin --> Metric
    
    Metric --> DetMetrics
    DetMetrics --> SegmentMetrics
    DetMetrics --> PoseMetrics
    DetMetrics --> OBBMetrics
    Metric --> ClassifyMetrics
```

**Sources:** [ultralytics/utils/metrics.py:559-1289]()

### DetMetrics: Detection Metrics

The core metrics class for object detection, handling precision, recall, and Average Precision (AP).

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `update_stats(stats)` | Accumulate stats from each batch (tp, conf, pred_cls, target_cls) [ultralytics/utils/metrics.py:612-632]() |
| `process()` | Compute AP per class and mean metrics [ultralytics/utils/metrics.py:634-666]() |
| `ap_per_class()` | Calculate AP@IoU for each class at each IoU threshold [ultralytics/utils/metrics.py:120-237]() |

**Sources:** [ultralytics/utils/metrics.py:559-817]()

---

## IoU Calculations and Matching

### IoU Functions

| Function | Input Format | Use Case |
|----------|--------------|----------|
| `box_iou()` | `[x1,y1,x2,y2]` | Standard box IoU for detection evaluation [ultralytics/utils/metrics.py:82-102]() |
| `bbox_iou()` | `[x,y,w,h]` or `[x1,y1,x2,y2]` | Training IoU with GIoU, DIoU, CIoU support [ultralytics/utils/metrics.py:105-171]() |
| `mask_iou()` | Flattened masks `[N, n]` | Mask IoU for segmentation [ultralytics/utils/metrics.py:174-180]() |
| `batch_probiou()` | `[x,y,w,h,angle]` | Probabilistic IoU for oriented boxes [ultralytics/utils/metrics.py:256-290]() |
| `bbox_ioa()` | `[x1,y1,x2,y2]` | Intersection over area [ultralytics/utils/metrics.py:51-79]() |

**Sources:** [ultralytics/utils/metrics.py:51-290]()

### Prediction Matching Algorithm

The matching logic determines True Positives (TP) by comparing predicted boxes to ground truth based on IoU.

**Matching Process:**

```mermaid
flowchart TD
    Start["IoU matrix [N_gt, N_pred]<br/>box_iou()"] --> Threshold["Filter matches<br/>IoU > iou_thres"]
    
    Threshold --> SortByIoU["Sort matches by IoU<br/>descending"]
    
    SortByIoU --> UniqueGT["Keep first match<br/>per GT box"]
    
    UniqueGT --> ResortByIoU["Re-sort by IoU"]
    
    ResortByIoU --> UniquePred["Keep first match<br/>per prediction"]
    
    UniquePred --> CheckClass{"Class<br/>matches?"}
    
    CheckClass -->|Yes| TP["True Positive<br/>for all IoU thresholds >= iou_thres"]
    CheckClass -->|No| FP["False Positive<br/>(wrong class)"]
```

**Sources:** [ultralytics/models/yolo/detect/val.py:276-290]()

---

## Confusion Matrix

The `ConfusionMatrix` class tracks true positives, false positives, and false negatives across all classes, including background.

**Matrix Interpretation (Detection):**
- `matrix[i, j]`: Count of objects with true class `j` predicted as class `i` [ultralytics/utils/metrics.py:308-558]()
- `matrix[i, nc]`: Background false positives for class `i`.
- `matrix[nc, j]`: Background false negatives for class `j`.

**Sources:** [ultralytics/utils/metrics.py:308-558]()

---

## Validation Output and Visualization

### Metrics Display Format

Validators print results in a tabular format using `get_desc()`.

**Detection Description:**
```python
# From DetectionValidator.get_desc()
return ("%22s" + "%11s" * 6) % ("Class", "Images", "Instances", "Box(P", "R", "mAP50", "mAP50-95)")
```

**Sources:** [ultralytics/models/yolo/detect/val.py:106-107]()

### Visualization Pipeline

Validation samples and predictions are plotted using the `Annotator` class to provide visual feedback on model performance.

```mermaid
graph TB
    Batch["Batch dict:<br/>img, cls, bboxes, masks, etc."] --> PlotImages["plot_images()<br/>ultralytics/utils/plotting.py"]
    
    PlotImages --> Annotator["Annotator instance<br/>ultralytics/utils/plotting.py"]
    
    Annotator --> DrawBoxes["annotator.box_label()<br/>Draw boxes + labels"]
    DrawBoxes --> DrawMasks["annotator.masks()<br/>Overlay masks"]
    DrawMasks --> DrawKpts["annotator.kpts()<br/>Draw keypoints"]
    
    DrawKpts --> Save["Save to file"]
```

**Sources:** [ultralytics/utils/plotting.py:18-120](), [ultralytics/models/yolo/detect/val.py:18]()

### JSON Export for COCO Evaluation

Predictions are saved in COCO JSON format for official evaluation when `save_json=True`. This enables the use of the `pycocotools` library for standardized metric reporting.

**Sources:** [ultralytics/models/yolo/detect/val.py:382-435]()

---

# Page: Callbacks and Extensibility

# Callbacks and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/utils/autodevice.md](docs/en/reference/utils/autodevice.md)
- [docs/en/reference/utils/callbacks/mlflow.md](docs/en/reference/utils/callbacks/mlflow.md)
- [docs/en/reference/utils/callbacks/platform.md](docs/en/reference/utils/callbacks/platform.md)
- [docs/en/reference/utils/callbacks/tensorboard.md](docs/en/reference/utils/callbacks/tensorboard.md)
- [docs/en/reference/utils/events.md](docs/en/reference/utils/events.md)
- [docs/en/reference/utils/logger.md](docs/en/reference/utils/logger.md)
- [docs/en/usage/callbacks.md](docs/en/usage/callbacks.md)
- [docs/en/usage/engine.md](docs/en/usage/engine.md)
- [docs/en/usage/python.md](docs/en/usage/python.md)
- [ultralytics/utils/autodevice.py](ultralytics/utils/autodevice.py)
- [ultralytics/utils/callbacks/base.py](ultralytics/utils/callbacks/base.py)
- [ultralytics/utils/callbacks/clearml.py](ultralytics/utils/callbacks/clearml.py)
- [ultralytics/utils/callbacks/comet.py](ultralytics/utils/callbacks/comet.py)
- [ultralytics/utils/callbacks/dvc.py](ultralytics/utils/callbacks/dvc.py)
- [ultralytics/utils/callbacks/mlflow.py](ultralytics/utils/callbacks/mlflow.py)
- [ultralytics/utils/callbacks/neptune.py](ultralytics/utils/callbacks/neptune.py)
- [ultralytics/utils/callbacks/platform.py](ultralytics/utils/callbacks/platform.py)
- [ultralytics/utils/callbacks/tensorboard.py](ultralytics/utils/callbacks/tensorboard.py)
- [ultralytics/utils/callbacks/wb.py](ultralytics/utils/callbacks/wb.py)
- [ultralytics/utils/events.py](ultralytics/utils/events.py)
- [ultralytics/utils/logger.py](ultralytics/utils/logger.py)
- [ultralytics/utils/tqdm.py](ultralytics/utils/tqdm.py)

</details>



## Purpose and Scope

This document describes the callback system and extensibility mechanisms in Ultralytics YOLO. The callback system provides event hooks throughout the training, validation, prediction, and export lifecycles, enabling integration with external tools, custom logging, and behavior modification without modifying core code. Extensibility through inheritance allows users to create custom trainers, validators, predictors, loss functions, and metrics.

For information about the core training system, see [Training Pipeline and Configuration](4.1). For validation metrics and evaluation, see [Validation System and Metrics](4.2).

## Callback System Architecture

The callback system is a centralized event-driven architecture that allows functions to be executed at specific points during model operations. The system is implemented through a dictionary of callback lists, where each event maps to a list of callback functions.

### Core Callback Structure

```mermaid
graph TB
    subgraph "Callback Registration"
        DefaultCallbacks["get_default_callbacks()"]
        IntegrationCallbacks["add_integration_callbacks()"]
        UserCallbacks["model.add_callback()"]
    end
    
    subgraph "Callback Dictionary"
        CallbackDict["self.callbacks = {<br/>'on_pretrain_routine_start': [],<br/>'on_train_start': [],<br/>'on_fit_epoch_end': [],<br/>...}"]
    end
    
    subgraph "Callback Execution"
        RunCallbacks["self.run_callbacks(event)"]
        ExecuteAll["for callback in self.callbacks[event]:<br/>callback(self)"]
    end
    
    subgraph "Core Components"
        BaseTrainer["BaseTrainer"]
        BasePredictor["BasePredictor"]
        BaseValidator["BaseValidator"]
        Exporter["Exporter"]
    end
    
    DefaultCallbacks --> CallbackDict
    IntegrationCallbacks --> CallbackDict
    UserCallbacks --> CallbackDict
    
    CallbackDict --> RunCallbacks
    RunCallbacks --> ExecuteAll
    
    BaseTrainer --> RunCallbacks
    BasePredictor --> RunCallbacks
    BaseValidator --> RunCallbacks
    Exporter --> RunCallbacks
```

**Sources:** [ultralytics/utils/callbacks/base.py:146-176](), [ultralytics/utils/callbacks/base.py:179-192](), [ultralytics/utils/callbacks/base.py:195-207]()

### Callback Initialization

The callback system is initialized in each core component's `__init__` method. The `get_default_callbacks()` function returns a `defaultdict(list)` populated with base no-op functions [ultralytics/utils/callbacks/base.py:179-192]().

| Component | Initialization Strategy | Callback Sources |
|-----------|------------------------|------------------|
| `BaseTrainer` | `self.callbacks = get_default_callbacks()` | Default + Integration + User |
| `BaseValidator` | `self.callbacks = get_default_callbacks()` | Default + Integration |
| `BasePredictor` | `self.callbacks = get_default_callbacks()` | Default + Integration |
| `Exporter` | `self.callbacks = get_default_callbacks()` | Default + Integration |

**Sources:** [ultralytics/utils/callbacks/base.py:146-176](), [ultralytics/utils/callbacks/base.py:195-207]()

## Callback Events

The callback system defines specific events at critical points throughout the model lifecycle. Each event provides access to the component's state (trainer, validator, predictor, or exporter).

### Training Lifecycle Events

```mermaid
graph LR
    Start["Training Start"] --> PretrainStart["on_pretrain_routine_start"]
    PretrainStart --> PretrainEnd["on_pretrain_routine_end"]
    PretrainEnd --> TrainStart["on_train_start"]
    TrainStart --> EpochStart["on_train_epoch_start"]
    
    EpochStart --> BatchStart["on_train_batch_start"]
    BatchStart --> BatchEnd["on_train_batch_end"]
    
    BatchEnd --> MoreBatches{"More<br/>Batches?"}
    MoreBatches -->|Yes| BatchStart
    MoreBatches -->|No| TrainEpochEnd["on_train_epoch_end"]
    
    TrainEpochEnd --> Val["Validation"]
    Val --> FitEpochEnd["on_fit_epoch_end"]
    
    FitEpochEnd --> ModelSave["on_model_save"]
    ModelSave --> MoreEpochs{"More<br/>Epochs?"}
    MoreEpochs -->|Yes| EpochStart
    MoreEpochs -->|No| TrainEnd["on_train_end"]
```

| Event | Trigger Point | Common Use Cases |
|-------|--------------|------------------|
| `on_pretrain_routine_start` | Before data loading and model setup | Initialize external logging, validate configuration |
| `on_pretrain_routine_end` | After data loading and model setup | Log model architecture, start timers |
| `on_train_start` | Before the first epoch begins | Log training parameters, initialize progress bars |
| `on_train_epoch_start` | Start of each training epoch | Update learning rate schedules, log epoch info |
| `on_train_batch_start` | Before the forward pass | Log batch information |
| `on_train_batch_end` | After the backward pass | Log batch metrics, gradient information |
| `on_train_epoch_end` | After all batches, before validation | Log epoch training results |
| `on_fit_epoch_end` | After validation and checkpoint save | Log/upload validation metrics, visualizations |
| `on_model_save` | When checkpoint is saved | Upload checkpoint to cloud, custom save logic |
| `on_train_end` | After training completes | Final metrics, cleanup, model upload |

**Sources:** [ultralytics/utils/callbacks/base.py:10-80]()

### Validation and Prediction Events

| Mode | Event | Trigger Point |
|------|-------|---------------|
| **Val** | `on_val_start` | When validation starts [ultralytics/utils/callbacks/base.py:85-87]() |
| **Val** | `on_val_batch_end` | After each validation batch [ultralytics/utils/callbacks/base.py:95-97]() |
| **Val** | `on_val_end` | When validation ends [ultralytics/utils/callbacks/base.py:100-102]() |
| **Predict** | `on_predict_start` | When prediction starts [ultralytics/utils/callbacks/base.py:108-110]() |
| **Predict** | `on_predict_batch_end` | After each prediction batch [ultralytics/utils/callbacks/base.py:118-120]() |
| **Predict** | `on_predict_end` | When prediction ends [ultralytics/utils/callbacks/base.py:128-130]() |

**Sources:** [ultralytics/utils/callbacks/base.py:82-132]()

## Built-in Callback Integrations

Ultralytics YOLO includes pre-built callback integrations for popular ML experiment tracking tools. These are automatically registered via `add_integration_callbacks()` when the respective packages are installed and enabled in settings [ultralytics/utils/callbacks/base.py:195-207]().

### Integration Callback Registration

```mermaid
graph TB
    subgraph "Callback Integration System"
        AddIntegrations["add_integration_callbacks(instance)"]
        
        CheckHub["HUB Callbacks"]
        CheckPlatform["Platform Callbacks"]
        CheckWB["W&B Callbacks"]
        CheckComet["Comet Callbacks"]
        CheckMLflow["MLflow Callbacks"]
        CheckTB["TensorBoard Callbacks"]
        CheckClearML["ClearML Callbacks"]
        CheckDVC["DVC Callbacks"]
        CheckNeptune["Neptune Callbacks"]
    end
    
    subgraph "Integration Modules"
        HubCB["ultralytics.utils.callbacks.hub"]
        PlatformCB["ultralytics.utils.callbacks.platform"]
        WBCB["ultralytics.utils.callbacks.wb"]
        CometCB["ultralytics.utils.callbacks.comet"]
        MLflowCB["ultralytics.utils.callbacks.mlflow"]
        TBCB["ultralytics.utils.callbacks.tensorboard"]
        ClearCB["ultralytics.utils.callbacks.clearml"]
        DVCCB["ultralytics.utils.callbacks.dvc"]
        NeptuneCB["ultralytics.utils.callbacks.neptune"]
    end
    
    AddIntegrations --> CheckHub & CheckPlatform
    AddIntegrations -- "if Trainer" --> CheckWB & CheckComet & CheckMLflow & CheckTB & CheckClearML & CheckDVC & CheckNeptune
    
    CheckHub --> HubCB
    CheckPlatform --> PlatformCB
    CheckWB --> WBCB
    CheckComet --> CometCB
    CheckMLflow --> MLflowCB
    CheckTB --> TBCB
    CheckClearML --> ClearCB
    CheckDVC --> DVCCB
    CheckNeptune --> NeptuneCB
```

**Sources:** [ultralytics/utils/callbacks/base.py:207]()

### Ultralytics Platform Integration

The `platform.py` module handles metrics streaming, console logging, and model uploads to the Ultralytics Platform.

- **Console Capture:** `ConsoleLogger` captures `stdout` and `stderr` output, providing batched streaming to API endpoints with intelligent deduplication [ultralytics/utils/logger.py:17-45](). It handles carriage returns and strips ANSI codes, specifically rate-limiting progress bar redraws [ultralytics/utils/logger.py:131-163]().
- **Metrics Streaming:** The `_send` function transmits events (like `console_output` or training metrics) to the platform API with retry logic [ultralytics/utils/callbacks/platform.py:96-141]().
- **Model Uploads:** `_upload_model` publishes model checkpoints to configured platform storage by requesting signed URLs [ultralytics/utils/callbacks/platform.py:157-195]().
- **Data Reduction:** `_interp_plot` interpolates curve data (like PR curves) to a fixed number of points (default 101) to minimize payload size [ultralytics/utils/callbacks/platform.py:38-63]().

**Sources:** [ultralytics/utils/callbacks/platform.py:1-200](), [ultralytics/utils/logger.py:17-188]()

### TensorBoard Integration

Logs scalars and model graphs to TensorBoard if enabled in `SETTINGS` [ultralytics/utils/callbacks/tensorboard.py:8]().

| Event | Action | Implementation |
|-------|--------|----------------|
| `on_pretrain_routine_start` | Initialize `SummaryWriter` at `trainer.save_dir` | [ultralytics/utils/callbacks/tensorboard.py:89-97]() |
| `on_train_start` | Log model graph visualization via `torch.jit.trace` | [ultralytics/utils/callbacks/tensorboard.py:100-103]() |
| `on_train_epoch_end` | Log training loss items and learning rates | [ultralytics/utils/callbacks/tensorboard.py:106-109]() |
| `on_fit_epoch_end` | Log validation metrics | [ultralytics/utils/callbacks/tensorboard.py:112-114]() |

**Sources:** [ultralytics/utils/callbacks/tensorboard.py:1-125]()

### Weights & Biases (W&B) Integration

Provides rich visualizations including custom PR curves and artifact tracking [ultralytics/utils/callbacks/wb.py:6-12]().

- **Plotting:** `_plot_curve` handles metric curve interpolation to a fixed number of points (default 100) to maintain visualization quality [ultralytics/utils/callbacks/wb.py:52-81]().
- **Metrics:** Logs training loss items with a "train" prefix and learning rates at each epoch end [ultralytics/utils/callbacks/wb.py:158-161]().
- **Artifacts:** Saves the best model as a W&B artifact at training end [ultralytics/utils/callbacks/wb.py:166-173]().

**Sources:** [ultralytics/utils/callbacks/wb.py:128-175]()

### Comet ML Integration

Supports detection and segmentation tasks [ultralytics/utils/callbacks/comet.py:26]().

- **Image Predictions:** Logs bounding boxes and masks to Comet visualizer using environment variable controls like `COMET_EVAL_LOG_IMAGE_PREDICTIONS` [ultralytics/utils/callbacks/comet.py:85-88]().
- **Scaling:** Automatically scales bounding boxes from resized training shapes back to original image coordinates using `ops.scale_boxes` [ultralytics/utils/callbacks/comet.py:148-174]().
- **Experiment Management:** Automatically resumes experiments based on trainer arguments using `comet_ml.start` [ultralytics/utils/callbacks/comet.py:90-124]().

**Sources:** [ultralytics/utils/callbacks/comet.py:1-146]()

### MLflow Integration

Enables logging of metrics, parameters, and model artifacts to an MLflow tracking server [ultralytics/utils/callbacks/mlflow.py:2-6]().

- **Initialization:** Sets tracking URI, experiment name, and starts runs based on environment variables or trainer arguments [ultralytics/utils/callbacks/mlflow.py:44-99]().
- **Metric Sanitization:** Keys are sanitized by removing parentheses and values are converted to floats before logging [ultralytics/utils/callbacks/mlflow.py:39-41]().
- **Artifact Logging:** At training end, logs the weights directory (containing `best.pt` and `last.pt`) and other result files [ultralytics/utils/callbacks/mlflow.py:128-152]().

**Sources:** [ultralytics/utils/callbacks/mlflow.py:1-163]()

### Ultralytics HUB Integration

The `hub.py` module integrates local training with the Ultralytics HUB platform.

- **Session Creation:** `on_pretrain_routine_start` creates a `HUBTrainingSession` to log local training [ultralytics/utils/callbacks/hub.py:10-14]().
- **Rate Limiting:** Implements upload rate limiting for metrics and checkpoints using timers [ultralytics/utils/callbacks/hub.py:16-21](), [ultralytics/utils/callbacks/hub.py:42-45]().
- **Checkpoint Sync:** `on_model_save` uploads model checkpoints to the HUB with rate limiting [ultralytics/utils/callbacks/hub.py:48-57]().

**Sources:** [ultralytics/utils/callbacks/hub.py:1-85]()

## Extensibility Through Inheritance

The engine layer is built on base classes designed for extension:

1.  **`BaseTrainer`**: Customize the training loop, loss computation, and optimizer building [ultralytics/utils/callbacks/base.py:7-80]().
2.  **`BaseValidator`**: Customize the evaluation pipeline and metric calculation [ultralytics/utils/callbacks/base.py:82-102]().
3.  **`BasePredictor`**: Customize input preprocessing and output post-processing [ultralytics/utils/callbacks/base.py:105-130]().

**Sources:** [ultralytics/utils/callbacks/base.py:1-144]()

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/hyperparameter-tuning.md](docs/en/guides/hyperparameter-tuning.md)
- [docs/en/integrations/ray-tune.md](docs/en/integrations/ray-tune.md)
- [ultralytics/engine/tuner.py](ultralytics/engine/tuner.py)
- [ultralytics/utils/tuner.py](ultralytics/utils/tuner.py)

</details>



Hyperparameter tuning in Ultralytics YOLO is an automated, iterative process designed to find the optimal settings for model training. The system explores a defined search space of parameters—such as learning rates, loss weights, and augmentation probabilities—to maximize model performance metrics. Ultralytics provides two primary paths for tuning: a built-in genetic algorithm implementation via the `Tuner` class and a distributed integration with Ray Tune.

---

## Architecture Overview

**Diagram: Tuning System Entry Points and Components**

```mermaid
flowchart TD
    User["User: model.tune(...)"]
    ModelTune["YOLO.tune()"]
    UseRay{"use_ray=True?"}
    TunerClass["Tuner\n(ultralytics/engine/tuner.py)"]
    RayTune["run_ray_tune()\n(ultralytics/utils/tuner.py)"]
    GeneticLoop["Tuner.__call__: evolution loop"]
    MutateMethod["Tuner._mutate()"]
    CrossoverMethod["Tuner._crossover()"]
    SubprocessTrain["subprocess: ultralytics.cfg train"]
    MongoAtlas["MongoDB Atlas\n(optional)"]
    LocalNDJSON["tune_results.ndjson"]
    RayScheduler["ASHAScheduler"]
    RayTrials["Ray Tune trials\n(parallel)"]
    WandB["WandbLoggerCallback\n(optional)"]
    BestHyp["best_hyperparameters.yaml"]
    PlotResults["plot_tune_results()"]

    User --> ModelTune
    ModelTune --> UseRay
    UseRay -- "No" --> TunerClass
    UseRay -- "Yes" --> RayTune
    TunerClass --> GeneticLoop
    GeneticLoop --> MutateMethod
    MutateMethod --> CrossoverMethod
    GeneticLoop --> SubprocessTrain
    GeneticLoop --> MongoAtlas
    GeneticLoop --> LocalNDJSON
    GeneticLoop --> BestHyp
    GeneticLoop --> PlotResults
    RayTune --> RayScheduler
    RayTune --> RayTrials
    RayTune --> WandB
```

Sources: [ultralytics/engine/tuner.py:39-85](), [ultralytics/utils/tuner.py:252-255](), [docs/en/integrations/ray-tune.md:49-57]()

---

## The `Tuner` Class

**File:** `ultralytics/engine/tuner.py`

The `Tuner` class implements an evolutionary search algorithm. It mutates the best-performing hyperparameter sets found in previous iterations to generate new candidates for training.

### Initialization

The `Tuner.__init__` method [ultralytics/engine/tuner.py:87-144]() sets up the environment for the genetic loop:

1. **Search Space:** It initializes `self.space` [ultralytics/engine/tuner.py:94-122](). If no custom space is provided in the arguments, it defaults to a comprehensive set of hyperparameters including learning rates (`lr0`, `lrf`), optimizer settings (`momentum`, `weight_decay`), and various data augmentations (`mosaic`, `mixup`, `hsv_h`, etc.).
2. **Configuration:** Normalizes training arguments using `get_cfg` [ultralytics/engine/tuner.py:127]().
3. **Storage:** Defines the `tune_dir` and the `tune_file` (NDJSON format) for logging iteration results [ultralytics/engine/tuner.py:129-131]().
4. **Distributed Setup:** Optionally initializes a MongoDB client if `mongodb_uri` is provided, allowing for distributed coordination across multiple machines [ultralytics/engine/tuner.py:138-139]().

### Default Search Space

The search space uses tuples defined as `(min, max, gain)`. The `gain` is an optional scaling factor for mutation strength.

| Parameter | Range | Notes |
|---|---|---|
| `lr0` | `(1e-5, 1e-2)` | Initial learning rate |
| `momentum` | `(0.7, 0.98, 0.3)` | Momentum with 0.3 mutation gain [ultralytics/engine/tuner.py:98]() |
| `box` | `(1.0, 20.0)` | Bounding box loss weight [ultralytics/engine/tuner.py:102]() |
| `mosaic` | `(0.0, 1.0)` | Mosaic augmentation probability [ultralytics/engine/tuner.py:117]() |
| `close_mosaic` | `(0.0, 10.0)` | Epochs to disable mosaic before end [ultralytics/engine/tuner.py:121]() |

Sources: [ultralytics/engine/tuner.py:94-122]()

---

## Evolution Loop: `__call__`

The execution logic resides in `Tuner.__call__` [ultralytics/engine/tuner.py:350-457]().

**Diagram: Genetic Algorithm Data Flow**

```mermaid
sequenceDiagram
    participant Tuner as "Tuner.__call__"
    participant Mutator as "Tuner._mutate()"
    participant Trainer as "Subprocess: train"
    participant DB as "NDJSON / MongoDB"

    Tuner->>Mutator: "Request candidate (sigma_i)"
    Mutator->>DB: "Fetch top-n parents"
    DB-->>Mutator: "Parent hyperparams"
    Mutator->>Mutator: "BLX-alpha Crossover"
    Mutator->>Mutator: "Log-normal Mutation"
    Mutator-->>Tuner: "New mutated_hyp"
    Tuner->>Trainer: "Execute training run"
    Trainer-->>Tuner: "Save best.pt"
    Tuner->>DB: "Log fitness + hyperparameters"
```

### Key Execution Logic
- **Subprocess Isolation:** Each iteration runs in a separate subprocess using `subprocess.run` [ultralytics/engine/tuner.py:393-395]() to ensure a clean memory state and prevent resource accumulation.
- **Sigma Decay:** The mutation strength `sigma` decays linearly from 0.2 to 0.1 over the first 300 iterations [ultralytics/engine/tuner.py:379-380](), facilitating broad exploration early and fine-tuning later.
- **Fitness Extraction:** After each training run, the tuner loads the saved checkpoint via `torch_load` and extracts the `fitness` metric [ultralytics/engine/tuner.py:396-402]().
- **Result Persistence:** Results are saved to `tune_results.ndjson` [ultralytics/engine/tuner.py:406-410]() and optionally synced to MongoDB [ultralytics/engine/tuner.py:413-415]().

Sources: [ultralytics/engine/tuner.py:350-457]()

---

## Mutation and Crossover Logic

### `_mutate`
The mutation process [ultralytics/engine/tuner.py:280-348]() creates a new candidate by:
1. Selecting the top `n` configurations (parents) based on fitness [ultralytics/engine/tuner.py:287-293]().
2. Applying `_crossover` to combine parental "genes" [ultralytics/engine/tuner.py:295]().
3. Perturbing values using a multiplicative factor: `exp(random.gauss(0, 1) * sigma * gain)` [ultralytics/engine/tuner.py:321]().
4. Clipping the resulting values to the hard bounds defined in the search space [ultralytics/engine/tuner.py:329-331]().

### `_crossover`
`Tuner._crossover` [ultralytics/engine/tuner.py:264-278]() implements BLX-α crossover. It selects up to 9 parents (weighted by fitness) and samples new values within the range defined by the parents, extended by an `alpha` factor of 0.2 [ultralytics/engine/tuner.py:276]().

Sources: [ultralytics/engine/tuner.py:264-348]()

---

## MongoDB Atlas Distributed Mode

The `Tuner` supports multi-machine tuning by using MongoDB as a centralized coordinator.

| Feature | Implementation |
|---|---|
| **Connection** | `_connect` uses exponential backoff for resilience [ultralytics/engine/tuner.py:146-166](). |
| **Distributed State** | Workers fetch the global top-n results from the collection via `_get_mongodb_results` [ultralytics/engine/tuner.py:187-215](). |
| **Synchronization** | `_sync_mongodb_to_csv` ensures local plotting utilities can access global results [ultralytics/engine/tuner.py:239-262](). |

Sources: [ultralytics/engine/tuner.py:146-262]()

---

## Ray Tune Integration

The `run_ray_tune` function [ultralytics/utils/tuner.py:252-353]() provides an interface to the Ray Tune framework.

### Features
- **Scheduling:** Uses `ASHAScheduler` for aggressive early stopping of poorly performing trials [ultralytics/utils/tuner.py:311-318]().
- **Search Algorithms:** Supports multiple backends via `search_alg`, including Optuna, Hyperopt, and Ax [ultralytics/utils/tuner.py:10-20]().
- **Parallelism:** Trials are distributed across available CPUs and GPUs based on `gpu_per_trial` [ultralytics/utils/tuner.py:306-308]().
- **Object Store:** The model is placed in Ray's shared object store to minimize serialization overhead [ultralytics/utils/tuner.py:302]().

### Ray Search Algorithm Support
The system provides helpers to convert the YOLO search space into formats compatible with specific Ray searchers, such as `_create_ax_search` [ultralytics/utils/tuner.py:91-115]() and `_create_bohb_search` [ultralytics/utils/tuner.py:175-192]().

Sources: [ultralytics/utils/tuner.py:252-353](), [ultralytics/utils/tuner.py:10-20]()

---

## Comparison of Tuning Modes

| Feature | Built-in `Tuner` | Ray Tune Integration |
|---|---|---|
| **Algorithm** | Genetic (Evolutionary) | Configurable (Random, Bayesian, etc.) |
| **Early Stopping** | None (Full training runs) | ASHA (Successive Halving) |
| **Execution** | Sequential Subprocesses | Parallel Workers |
| **Distributed** | MongoDB Atlas Coordination | Ray Cluster Native |
| **Requirement** | Core Ultralytics | `pip install "ray[tune]"` |

Sources: [ultralytics/engine/tuner.py:39-458](), [ultralytics/utils/tuner.py:252-353](), [docs/en/integrations/ray-tune.md:12-22]()

---

# Page: Inference and Prediction

# Inference and Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/modes/predict.md](docs/en/modes/predict.md)
- [docs/en/reference/utils/ops.md](docs/en/reference/utils/ops.md)
- [ultralytics/data/build.py](ultralytics/data/build.py)
- [ultralytics/data/loaders.py](ultralytics/data/loaders.py)
- [ultralytics/engine/predictor.py](ultralytics/engine/predictor.py)
- [ultralytics/engine/results.py](ultralytics/engine/results.py)
- [ultralytics/engine/validator.py](ultralytics/engine/validator.py)
- [ultralytics/utils/ops.py](ultralytics/utils/ops.py)
- [ultralytics/utils/plotting.py](ultralytics/utils/plotting.py)

</details>



## Purpose and Scope

This document covers the **inference and prediction system** in Ultralytics YOLO, which handles real-time and batch predictions on images, videos, streams, and other input sources. The system is built around the `BasePredictor` class and task-specific extensions that process model outputs into structured results.

For information about:
- Detailed prediction pipeline stages (preprocessing, inference, postprocessing), see page [Prediction Pipeline](#5.1)
- Results objects and output formats, see page [Results Objects and Output Formats](#5.2)
- Visualization and annotation tools, see page [Visualization and Annotation](#5.3)
- Model validation and metrics, see page [Validation System and Metrics](#4.2)
- Model export formats, see page [Model Export System](#2.3)

---

## Architecture Overview

The inference system consists of three main components: source loading, the predictor engine, and result processing. The `BasePredictor` class orchestrates the entire workflow, supporting multiple input types and streaming inference.

### Inference System Components
```mermaid
graph TB
    subgraph "Input Sources"
        Images["Images (JPG/PNG/HEIC)"]
        Videos["Videos (MP4/AVI)"]
        Streams["Streams (RTSP/HTTP)"]
        Webcam["Webcam (USB/IP)"]
        Screenshot["Screen Capture"]
        Tensors["Tensors (PyTorch/NumPy)"]
        PIL["PIL/NumPy Arrays"]
    end
    
    subgraph "Source Loading - load_inference_source()"
        LoadImagesAndVideos["LoadImagesAndVideos"]
        LoadStreams["LoadStreams"]
        LoadScreenshots["LoadScreenshots"]
        LoadTensor["LoadTensor"]
        LoadPilAndNumpy["LoadPilAndNumpy"]
        SourceTypes["SourceTypes<br/>(metadata)"]
    end
    
    subgraph "BasePredictor Engine"
        SetupModel["setup_model()<br/>AutoBackend loading"]
        SetupSource["setup_source()<br/>Dataset creation"]
        StreamInference["stream_inference()<br/>Main loop"]
        Preprocess["preprocess()<br/>LetterBox + normalize"]
        Inference["inference()<br/>Model forward pass"]
        Postprocess["postprocess()<br/>NMS + scaling"]
        WriteResults["write_results()<br/>Save + visualize"]
    end
    
    subgraph "Task Predictors"
        DetectionPredictor["DetectionPredictor<br/>Bounding boxes"]
        SegmentationPredictor["SegmentationPredictor<br/>Boxes + masks"]
        PosePredictor["PosePredictor<br/>Boxes + keypoints"]
        ClassificationPredictor["ClassificationPredictor<br/>Class probabilities"]
    end
    
    subgraph "Results & Output"
        Results["Results object<br/>boxes/masks/keypoints/probs"]
        SaveTxt["save_txt()<br/>Label files"]
        SaveCrop["save_crop()<br/>Cropped objects"]
        Plot["plot()<br/>Visualizations"]
        SaveJson["JSON export"]
    end
    
    Images --> LoadImagesAndVideos
    Videos --> LoadImagesAndVideos
    Streams --> LoadStreams
    Webcam --> LoadStreams
    Screenshot --> LoadScreenshots
    Tensors --> LoadTensor
    PIL --> LoadPilAndNumpy
    
    LoadImagesAndVideos --> SourceTypes
    LoadStreams --> SourceTypes
    LoadScreenshots --> SourceTypes
    LoadTensor --> SourceTypes
    LoadPilAndNumpy --> SourceTypes
    
    SourceTypes --> SetupModel
    SetupModel --> SetupSource
    SetupSource --> StreamInference
    
    StreamInference --> Preprocess
    Preprocess --> Inference
    Inference --> Postprocess
    Postprocess --> WriteResults
    
    BasePredictor --> DetectionPredictor
    BasePredictor --> SegmentationPredictor
    BasePredictor --> PosePredictor
    BasePredictor --> ClassificationPredictor
    
    WriteResults --> Results
    Results --> SaveTxt
    Results --> SaveCrop
    Results --> Plot
    Results --> SaveJson
```
**Sources:** [ultralytics/engine/predictor.py:1-38](), [ultralytics/data/loaders.py:27-51](), [ultralytics/data/build.py:29-36]()

---

## BasePredictor Class

The `BasePredictor` class in `ultralytics/engine/predictor.py` provides the foundation for all prediction tasks. It manages the complete inference lifecycle from source setup to result output.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `args` | `SimpleNamespace` | Configuration parameters (conf, iou, imgsz, etc.) [ultralytics/engine/predictor.py:81]() |
| `model` | `torch.nn.Module` | Loaded model via `AutoBackend` [ultralytics/engine/predictor.py:84]() |
| `dataset` | `Dataset` | Input source loader (e.g., `LoadStreams`) [ultralytics/engine/predictor.py:87]() |
| `device` | `torch.device` | Inference device (CPU/GPU) [ultralytics/engine/predictor.py:86]() |
| `batch` | `tuple` | Current batch data [ultralytics/engine/predictor.py:95]() |
| `results` | `list[Any]` | Current batch results [ultralytics/engine/predictor.py:96]() |
| `vid_writer` | `dict` | Video writers for saving outputs [ultralytics/engine/predictor.py:88]() |
| `_lock` | `threading.Lock` | Thread-safe inference lock [ultralytics/engine/predictor.py:100]() |

**Sources:** [ultralytics/engine/predictor.py:74-115]()

### Initialization and Configuration
```mermaid
graph LR
    Init["BasePredictor.__init__(cfg, overrides)"]
    GetCfg["get_cfg()<br/>Merge configuration"]
    GetSaveDir["get_save_dir()<br/>Create output directory"]
    DefaultConf["Set default conf=0.25"]
    CheckImshow["check_imshow()<br/>Verify display capability"]
    Callbacks["Initialize callbacks"]
    
    Init --> GetCfg
    GetCfg --> GetSaveDir
    GetSaveDir --> DefaultConf
    DefaultConf --> CheckImshow
    CheckImshow --> Callbacks
```
The predictor accepts configuration through `cfg` (path or dict) and `overrides` (runtime parameters). Default confidence threshold is set to 0.25 if not provided [ultralytics/engine/predictor.py:130-133]().

**Sources:** [ultralytics/engine/predictor.py:117-152]()

---

## Input Source Handling

The system supports diverse input types through specialized loaders, unified by the `SourceTypes` dataclass and various loader implementations.

### Data Loader Classes

| Loader Class | Input Type | Mode | Features |
|-------------|------------|------|----------|
| `LoadImagesAndVideos` | Files, dirs, globs | `image`/`video` | Batch support, directory walking [ultralytics/data/build.py:31]() |
| `LoadStreams` | RTSP/HTTP/webcam | `stream` | Multi-threaded capture, buffering [ultralytics/data/loaders.py:54]() |
| `LoadScreenshots` | Screen capture | `stream` | Real-time desktop capture [ultralytics/data/build.py:33]() |
| `LoadPilAndNumpy` | PIL/ndarray | `image` | In-memory processing [ultralytics/data/build.py:32]() |
| `LoadTensor` | `torch.Tensor` | `image` | Direct tensor inference [ultralytics/data/build.py:35]() |

**Sources:** [ultralytics/data/loaders.py:54-93](), [ultralytics/data/build.py:29-36]()

### LoadStreams Architecture
The `LoadStreams` class handles real-time video streams using multi-threaded capture to prevent blocking the main inference loop.

```mermaid
graph TB
    subgraph "Main Thread"
        Init["LoadStreams.__init__(sources, vid_stride, buffer)"]
        Iterator["__iter__() / __next__()"]
        GetFrame["Pop frame from imgs buffer"]
    end
    
    subgraph "Stream Thread i"
        Capture["cv2.VideoCapture(source)"]
        Loop["while running"]
        Grab["cap.grab()"]
        Retrieve["cap.retrieve()"]
        Buffer["Append to imgs[i]"]
    end
    
    Init --> Capture
    Capture --> Loop
    Loop --> Grab
    Grab --> Retrieve
    Retrieve --> Buffer
    
    Iterator --> GetFrame
    Buffer --> GetFrame
```
**Sources:** [ultralytics/data/loaders.py:54-152]()

---

## Prediction Workflow

The prediction workflow consists of five main stages executed in `stream_inference()` [ultralytics/engine/predictor.py:276-382]():

### Stage 1: Setup Model
The `setup_model()` method initializes the model via `AutoBackend` [ultralytics/nn/autobackend.py](), which detects the model format (`.pt`, `.onnx`, `.engine`, etc.) and loads the appropriate inference engine.

**Sources:** [ultralytics/engine/predictor.py:383-410]()

### Stage 2: Setup Source
The `setup_source()` method validates the inference image size with `check_imgsz()` and initializes the data loader via `load_inference_source()`.

**Sources:** [ultralytics/engine/predictor.py:247-274]()

### Stage 3: Preprocessing
The `preprocess()` method transforms raw images into model-compatible tensors. For detection models, it typically involves normalization and resizing (e.g., via `LetterBox`).

**Sources:** [ultralytics/engine/predictor.py:151-174]()

### Stage 4: Inference
The `inference()` method calls the loaded model with the preprocessed tensor. It supports Test-Time Augmentation (TTA) via the `augment` flag in `args`.

**Sources:** [ultralytics/engine/predictor.py:175-182]()

### Stage 5: Postprocessing
The `postprocess()` method is overridden by task-specific predictors (e.g., `DetectionPredictor`). It applies Non-Maximum Suppression (NMS) and scales coordinates back to the original image size using `ops.scale_boxes()` [ultralytics/utils/ops.py:122-165]().

**Sources:** [ultralytics/engine/predictor.py:102-105](), [ultralytics/utils/ops.py:122-165]()

---

## Results Objects and Structured Data

Inference results are encapsulated in the `Results` class defined in `ultralytics/engine/results.py`. This class provides a unified interface for accessing detections, masks, and keypoints.

### Results Components
The `Results` object contains specialized subclasses of `BaseTensor` [ultralytics/engine/results.py:22-59]():
- `Boxes`: Bounding boxes with coordinate format conversions (xyxy, xywh, etc.).
- `Masks`: Instance segmentation masks.
- `Keypoints`: Pose estimation keypoints.
- `Probs`: Classification probabilities.
- `OBB`: Oriented bounding boxes.

**Sources:** [ultralytics/engine/results.py:22-191]()

---

## Streaming vs Batch Inference

| Mode | Argument | Returns | Memory Usage |
|------|----------|---------|--------------|
| **Streaming** | `stream=True` | Python Generator | Low (yields one result at a time) [ultralytics/engine/predictor.py:61-71]() |
| **Batch** | `stream=False` | `list[Results]` | High (accumulates all results in RAM) [ultralytics/engine/predictor.py:61-71]() |

⚠️ **Memory Warning**: The predictor logs a `STREAM_WARNING` if `stream=True` is not used for large sources or videos to prevent out-of-memory errors [ultralytics/engine/predictor.py:61-71]().

---

## Thread Safety and Performance

### Thread-Safe Inference
`BasePredictor` uses a `threading.Lock` (`self._lock`) to ensure that inference is thread-safe when multiple threads access the same predictor instance [ultralytics/engine/predictor.py:100]().

### Performance Profiling
The system uses the `Profile` class [ultralytics/utils/ops.py:20-42]() to time preprocess, inference, and postprocess stages. Per-image millisecond timings are tracked in the `speed` attribute.

### Model Warmup
The predictor performs a model warmup during `stream_inference()` to pre-allocate memory and initialize the backend, ensuring consistent latency for the actual prediction frames [ultralytics/engine/predictor.py:306-310]().

**Sources:** [ultralytics/engine/predictor.py:100-310](), [ultralytics/utils/ops.py:20-76]()

---

# Page: Prediction Pipeline

# Prediction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/inference/index.md](docs/en/inference/index.md)
- [ultralytics/data/build.py](ultralytics/data/build.py)
- [ultralytics/data/loaders.py](ultralytics/data/loaders.py)
- [ultralytics/engine/predictor.py](ultralytics/engine/predictor.py)
- [ultralytics/engine/validator.py](ultralytics/engine/validator.py)
- [ultralytics/models/fastsam/predict.py](ultralytics/models/fastsam/predict.py)
- [ultralytics/models/nas/predict.py](ultralytics/models/nas/predict.py)
- [ultralytics/models/nas/val.py](ultralytics/models/nas/val.py)
- [ultralytics/models/rtdetr/predict.py](ultralytics/models/rtdetr/predict.py)
- [ultralytics/models/rtdetr/val.py](ultralytics/models/rtdetr/val.py)
- [ultralytics/models/yolo/classify/predict.py](ultralytics/models/yolo/classify/predict.py)
- [ultralytics/models/yolo/detect/predict.py](ultralytics/models/yolo/detect/predict.py)
- [ultralytics/models/yolo/pose/predict.py](ultralytics/models/yolo/pose/predict.py)
- [ultralytics/models/yolo/segment/predict.py](ultralytics/models/yolo/segment/predict.py)

</details>



## Purpose and Scope

This document describes the prediction pipeline in Ultralytics YOLO, covering the complete flow from input source to inference results. The pipeline handles preprocessing, model inference, and postprocessing for object detection, segmentation, pose estimation, oriented bounding box (OBB), and classification tasks. It is centered around the `BasePredictor` class, which provides a unified interface for various model formats and input types.

## Overview

The prediction pipeline orchestrates the following stages:

```mermaid
graph LR
    A["Input Source"] --> B["load_inference_source()"]
    B --> C["Loader Class"]
    C --> D["BasePredictor"]
    D --> E["preprocess()"]
    E --> F["inference()"]
    F --> G["postprocess()"]
    G --> H["Results Objects"]
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
```

**Prediction Pipeline Flow**

The pipeline is initiated through `YOLO.predict()` or by calling a YOLO model instance directly. The `BasePredictor` class coordinates all stages, managing state and callbacks throughout the process.

Sources: [ultralytics/engine/predictor.py:2-38](), [ultralytics/engine/predictor.py:74-115]()

## Entry Points

### YOLO Model Interface

Users interact with prediction through the `Model` class (or task-specific subclasses like `NAS` or `SAM`), which dispatches to task-specific predictors.

```mermaid
graph TB
    User["User Code"] --> Call["Model.__call__(source)"]
    User --> Predict["Model.predict(source)"]
    
    Call --> PredictMethod["Model.predict()"]
    Predict --> PredictMethod
    
    PredictMethod --> GetPredictor["Model._get_predictor()"]
    GetPredictor --> CheckPredictor{Predictor<br/>exists?}
    
    CheckPredictor -->|No| CreatePredictor["Create TaskPredictor<br/>(e.g. DetectionPredictor)"]
    CheckPredictor -->|Yes| ReusePredictor["Reuse existing<br/>BasePredictor"]
    
    CreatePredictor --> CallPredictor["predictor(source)"]
    ReusePredictor --> CallPredictor
    
    CallPredictor --> StreamLoop["predictor.stream_inference()"]
```

**Model Prediction Entry Points**

The `Model.__call__()` method provides a convenient alias for `predict()`. Both methods initialize or reuse a `BasePredictor` instance, enabling predictor reuse across multiple calls for efficiency. Specialized models like `NAS` and `RTDETR` map their specific tasks to predictors via task-specific mappings.

Sources: [ultralytics/engine/predictor.py:117-152](), [ultralytics/models/rtdetr/predict.py:11-33]()

## Source Loading and Input Handling

### load_inference_source Function

The `load_inference_source()` function automatically detects and loads various input source types, returning a specialized loader and a `SourceTypes` flag.

```mermaid
graph TB
    Input["Source Input"] --> DetectType{Detect<br/>Source Type}
    
    DetectType -->|"is_url()=True"| CheckYT{YouTube<br/>URL?}
    CheckYT -->|Yes| Download["get_best_youtube_url()"]
    CheckYT -->|No| Stream["Stream URL"]
    
    DetectType -->|"isinstance(list)"| ListInput["List Input"]
    DetectType -->|"Path.suffix in IMG_FORMATS"| Image["Image File"]
    DetectType -->|"Path.suffix in VID_FORMATS"| Video["Video File"]
    DetectType -->|"Path.is_dir()"| Directory["Directory"]
    DetectType -->|"'*' in str()"| Glob["Glob Pattern"]
    DetectType -->|"source == 'screen'"| Screenshot["Screenshot"]
    DetectType -->|"isinstance(Tensor)"| Tensor["torch.Tensor"]
    DetectType -->|"isinstance(ndarray)"| Numpy["np.ndarray"]
    
    Download --> CreateLoader
    Stream --> CreateLoader["Create Loader Instance"]
    ListInput --> CreateLoader
    Image --> CreateLoader
    Video --> CreateLoader
    Directory --> CreateLoader
    Glob --> CreateLoader
    Screenshot --> CreateLoader
    Tensor --> CreateLoader
    Numpy --> CreateLoader
    
    CreateLoader --> LoadStreams["LoadStreams"]
    CreateLoader --> LoadImagesAndVideos["LoadImagesAndVideos"]
    CreateLoader --> LoadScreenshots["LoadScreenshots"]
    CreateLoader --> LoadTensor["LoadTensor"]
    CreateLoader --> LoadPilAndNumpy["LoadPilAndNumpy"]
```

**Source Detection and Loader Selection**

| Loader Class | Input Types | Key Features |
|--------------|-------------|--------------|
| `LoadStreams` | RTSP, RTMP, HTTP, TCP, webcams | Multi-threaded, buffered via `Thread`. [ultralytics/data/loaders.py:54-93]() |
| `LoadImagesAndVideos` | Images, videos, directories, globs | Frame extraction, format validation. [ultralytics/data/build.py:31]() |
| `LoadScreenshots` | `source='screen'` | Real-time desktop capture. [ultralytics/data/build.py:33]() |
| `LoadTensor` | `torch.Tensor` | Direct tensor input. [ultralytics/data/build.py:35]() |
| `LoadPilAndNumpy` | PIL Images, `np.ndarray` | Batch processing for in-memory arrays. [ultralytics/data/build.py:32]() |

Sources: [ultralytics/data/build.py:29-37](), [ultralytics/data/loaders.py:27-52](), [ultralytics/data/loaders.py:95-152]()

### SourceTypes Dataclass

The `SourceTypes` dataclass tracks the nature of the input source to adjust pipeline behavior.

```python
@dataclass
class SourceTypes:
    stream: bool = False      # Video stream (RTSP, webcam, etc.)
    screenshot: bool = False  # Screen capture
    from_img: bool = False    # Image file/tensor/PIL
    tensor: bool = False      # Direct tensor input
```

Sources: [ultralytics/data/loaders.py:27-52]()

## BasePredictor Architecture

### Class Structure

The `BasePredictor` class is the central orchestrator, handling initialization, the inference loop, and result saving.

```mermaid
classDiagram
    class BasePredictor {
        +SimpleNamespace args
        +AutoBackend model
        +dict callbacks
        +Path save_dir
        +Dataset dataset
        +bool done_warmup
        +tuple batch
        +list results
        
        +preprocess(im)
        +inference(im)
        +postprocess(preds, img, orig_imgs)
        +setup_source(source)
        +stream_inference(source, model)
        +setup_model(model)
    }
    
    class DetectionPredictor {
        +postprocess(preds, img, orig_imgs)
        +construct_results(preds, img, orig_imgs)
    }
    
    class SegmentationPredictor {
        +postprocess(preds, img, orig_imgs)
        +construct_result(pred, img, orig_img, img_path, proto)
    }

    BasePredictor <|-- DetectionPredictor
    DetectionPredictor <|-- SegmentationPredictor
    DetectionPredictor <|-- PosePredictor
    BasePredictor <|-- ClassificationPredictor
    BasePredictor <|-- RTDETRPredictor
```

**BasePredictor Class Hierarchy**

Sources: [ultralytics/engine/predictor.py:74-115](), [ultralytics/models/yolo/classify/predict.py:15-37](), [ultralytics/models/yolo/detect/predict.py:8-31](), [ultralytics/models/yolo/segment/predict.py:10-32]()

## Preprocessing Stage

### LetterBox Transformation

The primary preprocessing operation for detection/segmentation is `LetterBox`, which resizes images while maintaining aspect ratio and adding padding. `RTDETRPredictor` overrides the `pre_transform` to force `scale_fill=True`.

```mermaid
graph LR
    A["Input Image<br/>(H, W, C)"] --> B["Calculate<br/>Scale Ratio"]
    B --> C["Resize Image<br/>cv2.resize()"]
    C --> D["Calculate<br/>Padding"]
    D --> E["Add Padding<br/>cv2.copyMakeBorder()"]
    E --> F["Output Image<br/>(imgsz, imgsz, C)"]
```

Sources: [ultralytics/engine/predictor.py:54](), [ultralytics/models/rtdetr/predict.py:71-83]()

### Task-Specific Preprocessing

| Predictor | Preprocessing Logic |
|-----------|---------------------|
| `BasePredictor` | Normalization (1/255), CHW conversion, device transfer. [ultralytics/engine/predictor.py:103]() |
| `ClassificationPredictor` | Uses `classify_transforms` (Crop/Resize/Normalize) instead of `LetterBox`. [ultralytics/models/yolo/classify/predict.py:62-70]() |
| `RTDETRPredictor` | Overrides `pre_transform` to use `LetterBox(auto=False, scale_fill=True)`. [ultralytics/models/rtdetr/predict.py:82]() |

## Inference Execution

### AutoBackend Integration

`AutoBackend` enables transparent inference across multiple formats (PyTorch, ONNX, TensorRT, etc.) by detecting the format and loading the appropriate backend.

```mermaid
graph TB
    Predictor["BasePredictor.inference()"] --> AutoBackend["AutoBackend.forward()"]
    
    AutoBackend --> PT["PyTorch (.pt)"]
    AutoBackend --> ONNX["ONNX (.onnx)"]
    AutoBackend --> TRT["TensorRT (.engine)"]
    AutoBackend --> OV["OpenVINO (.xml)"]
    
    PT --> Res["Raw Tensors"]
    ONNX --> Res
    TRT --> Res
    OV --> Res
```

Sources: [ultralytics/engine/predictor.py:104](), [ultralytics/nn/autobackend.py:55](), [ultralytics/engine/validator.py:43]()

## Postprocessing Stage

Postprocessing converts raw model outputs into structured `Results` objects.

### Detection Postprocessing

Uses Non-Maximum Suppression (NMS) to filter overlapping boxes and scales boxes back to original image dimensions via `ops.scale_boxes`.

Sources: [ultralytics/models/yolo/detect/predict.py:33-80](), [ultralytics/models/yolo/detect/predict.py:121]()

### Task-Specific Postprocessors

| Class | Key Postprocessing Step |
|-------|-------------------------|
| `DetectionPredictor` | `non_max_suppression` + `scale_boxes`. [ultralytics/models/yolo/detect/predict.py:54-65]() |
| `SegmentationPredictor` | NMS + `process_mask` or `process_mask_native` (upscaling masks). [ultralytics/models/yolo/segment/predict.py:101-106]() |
| `PosePredictor` | Inherits NMS + `ops.scale_coords` for keypoints. [ultralytics/models/yolo/pose/predict.py:61-67]() |
| `ClassificationPredictor` | Returns `Results` with raw `probs`. [ultralytics/models/yolo/classify/predict.py:86-90]() |
| `RTDETRPredictor` | No NMS (model is end-to-end); filters by confidence and scales `xywh` to `xyxy`. [ultralytics/models/rtdetr/predict.py:52-69]() |
| `FastSAMPredictor` | `prompt` method filters masks based on bboxes, points, or text after standard segmentation. [ultralytics/models/fastsam/predict.py:77-140]() |

## Streaming Inference

`BasePredictor.stream_inference` is the main loop for processing video or multi-image sources. It handles the `stream=True` generator logic to prevent OOM on large sources.

```mermaid
sequenceDiagram
    participant Predictor
    participant Loader
    participant Model
    
    Predictor->>Loader: __iter__()
    loop For each batch
        Loader->>Predictor: (paths, ims, orig_imgs)
        Predictor->>Predictor: preprocess(ims)
        Predictor->>Model: forward(preprocessed)
        Model-->>Predictor: raw_preds
        Predictor->>Predictor: postprocess(raw_preds)
        Predictor->>Predictor: write_results()
        Predictor-->>User: Yield Results
    end
```

Sources: [ultralytics/engine/predictor.py:108](), [ultralytics/engine/predictor.py:61-71]()

## Task-Specific Predictors

Ultralytics provides specialized predictors for different tasks, inheriting from `BasePredictor`:

1.  **DetectionPredictor**: Standard object detection (XYXY boxes). [ultralytics/models/yolo/detect/predict.py:8]()
2.  **SegmentationPredictor**: Instance segmentation (Boxes + Masks). [ultralytics/models/yolo/segment/predict.py:10]()
3.  **PosePredictor**: Keypoint detection (Boxes + Keypoints). [ultralytics/models/yolo/pose/predict.py:9]()
4.  **ClassificationPredictor**: Image classification (Probabilities). [ultralytics/models/yolo/classify/predict.py:15]()
5.  **RTDETRPredictor**: Vision Transformer-based real-time detection. [ultralytics/models/rtdetr/predict.py:11]()
6.  **NASPredictor**: Predictor for YOLO-NAS models.
7.  **FastSAMPredictor**: Specialized for promptable Fast SAM segmentation. [ultralytics/models/fastsam/predict.py:17]()
8.  **OBBPredictor**: Oriented Bounding Box detection (XYWHR).

## Configuration and Setup

### setup_model
Initializes the `AutoBackend` model and determines the device (CPU/GPU/MPS). It also performs a "warmup" inference to initialize CUDA kernels.
Sources: [ultralytics/engine/predictor.py:109]()

### setup_source
Initializes the data loader via `load_inference_source`. It sets the batch size and determines if the source is a stream (RTSP/Webcam) or static (Images/Video). For classification, it also initializes `classify_transforms`.
Sources: [ultralytics/engine/predictor.py:107](), [ultralytics/models/yolo/classify/predict.py:53-61]()

## Summary of Key Classes

| Class | File Path | Role |
|-------|-----------|------|
| `BasePredictor` | `ultralytics/engine/predictor.py` | Base engine for all prediction tasks. [ultralytics/engine/predictor.py:74]() |
| `AutoBackend` | `ultralytics/nn/autobackend.py` | Multi-format inference wrapper. [ultralytics/nn/autobackend.py:55]() |
| `LoadStreams` | `ultralytics/data/loaders.py` | Handles real-time video streams. [ultralytics/data/loaders.py:54]() |
| `SourceTypes` | `ultralytics/data/loaders.py` | Dataclass defining input source properties. [ultralytics/data/loaders.py:27]() |

Sources: [ultralytics/engine/predictor.py:74-115](), [ultralytics/data/loaders.py:27-52](), [ultralytics/data/loaders.py:54-93]()

---

# Page: Results Objects and Output Formats

# Results Objects and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/modes/predict.md](docs/en/modes/predict.md)
- [docs/en/reference/utils/ops.md](docs/en/reference/utils/ops.md)
- [ultralytics/engine/results.py](ultralytics/engine/results.py)
- [ultralytics/utils/ops.py](ultralytics/utils/ops.py)
- [ultralytics/utils/plotting.py](ultralytics/utils/plotting.py)

</details>



This page documents the structured inference output layer of the Ultralytics framework: the `Results` class and its component `BaseTensor` subclasses defined in `ultralytics/engine/results.py`. These objects are what every predictor returns to the caller after inference and postprocessing.

For the pipeline that *produces* these objects (preprocessing, model execution, NMS), see [Prediction Pipeline](#5.1). For the `Annotator` class that consumes them to render images, see [Visualization and Annotation](#5.3).

---

## Overview

Every inference call returns a list of `Results` objects, one per input image. Each `Results` holds references to zero or more task-specific data containers (`Boxes`, `Masks`, `Keypoints`, `OBB`, `Probs`), the original image, class name mapping, timing information, and the source path. All data containers inherit from `BaseTensor`, which provides device management and NumPy conversion.

**Class hierarchy and association diagram:**

```mermaid
classDiagram
    class "BaseTensor" as BaseTensor {
        +data: "Tensor|ndarray"
        +orig_shape: "tuple"
        +cpu()
        +numpy()
        +cuda()
        +to()
        +shape
        +__len__()
        +__getitem__()
    }

    class "Boxes" as Boxes {
        +data: "Tensor[N,6+]"
        +xyxy
        +xywh
        +xywhn
        +xyxyn
        +cls
        +conf
        +id
        +is_track
    }

    class "Masks" as Masks {
        +data: "Tensor[N,H,W]"
        +xy
        +xyn
    }

    class "Keypoints" as Keypoints {
        +data: "Tensor[N,K,2or3]"
        +xy
        +xyn
        +conf
    }

    class "OBB" as OBB {
        +data: "Tensor[N,7+]"
        +xywhr
        +xyxyxyxy
        +xyxyxyxyn
        +cls
        +conf
        +id
        +is_track
    }

    class "Probs" as Probs {
        +data: "Tensor[C]"
        +top1
        +top5
        +top1conf
        +top5conf
    }

    class "Results" as Results {
        +orig_img: "ndarray"
        +orig_shape: "tuple"
        +boxes: "Boxes|None"
        +masks: "Masks|None"
        +probs: "Probs|None"
        +keypoints: "Keypoints|None"
        +obb: "OBB|None"
        +speed: "dict"
        +names: "dict"
        +path: "str"
        +save_dir: "str|None"
    }

    BaseTensor <|-- Boxes
    BaseTensor <|-- Masks
    BaseTensor <|-- Keypoints
    BaseTensor <|-- OBB
    BaseTensor <|-- Probs
    Results o-- Boxes
    Results o-- Masks
    Results o-- Keypoints
    Results o-- OBB
    Results o-- Probs
```

Sources: [ultralytics/engine/results.py:22-47](), [ultralytics/engine/results.py:176-215]()

---

## BaseTensor

`BaseTensor` [ultralytics/engine/results.py:22-173]() is the shared base class for all result data containers. It wraps either a `torch.Tensor` or a `np.ndarray` along with the original image shape (`orig_shape` as `(height, width)`).

| Method | Returns | Behavior |
|--------|---------|----------|
| `.cpu()` | new instance | Moves `.data` to CPU [ultralytics/engine/results.py:75-90]() |
| `.numpy()` | new instance | Converts `.data` to `np.ndarray` [ultralytics/engine/results.py:92-106]() |
| `.cuda()` | new instance | Moves `.data` to GPU [ultralytics/engine/results.py:108-123]() |
| `.to(*args, **kwargs)` | new instance | Passes args to `torch.Tensor.to()` [ultralytics/engine/results.py:125-140]() |
| `.shape` | tuple | Shape of `.data` [ultralytics/engine/results.py:61-73]() |
| `len(x)` | int | First dimension of `.data` [ultralytics/engine/results.py:142-154]() |
| `x[idx]` | new instance | Slices `.data` at `idx` [ultralytics/engine/results.py:156-172]() |

All device-move methods return a **new instance** of the same subclass; the original object is unchanged.

Sources: [ultralytics/engine/results.py:22-173]()

---

## Boxes

`Boxes` wraps axis-aligned bounding box predictions. The underlying `.data` tensor has shape `(N, 6)` for standard detection or `(N, 7)` when tracking is active (the 5th column typically holds the track ID).

**Raw data layout:**

```
columns: [x1, y1, x2, y2, confidence, class_index]          # detection
columns: [x1, y1, x2, y2, track_id, confidence, class_index] # tracking
```

### Coordinate format properties

| Property | Format | Units | Shape |
|----------|--------|-------|-------|
| `.xyxy` | `(x1, y1, x2, y2)` top-left / bottom-right | pixels | `(N, 4)` |
| `.xywh` | `(cx, cy, w, h)` center + dimensions | pixels | `(N, 4)` |
| `.xyxyn` | `(x1, y1, x2, y2)` normalized by image size | 0–1 | `(N, 4)` |
| `.xywhn` | `(cx, cy, w, h)` normalized by image size | 0–1 | `(N, 4)` |

All conversions use helper functions from `ultralytics/utils/ops.py`: `xyxy2xywh` [ultralytics/utils/ops.py:39-39](), `xyxy2xywhn` [ultralytics/utils/ops.py:51-51](), etc.

Sources: [ultralytics/utils/ops.py:39-51]()

---

## Masks

`Masks` holds instance segmentation output. `.data` is a binary uint8 tensor of shape `(N, H, W)` where H and W match the inference resolution.

| Property | Format | Description |
|----------|--------|-------------|
| `.data` | Tensor `(N, H, W)` | Binary mask pixels |
| `.xy` | list of `ndarray` | Polygon contours in pixel space per mask |
| `.xyn` | list of `ndarray` | Polygon contours normalized to `[0, 1]` |

The `.xy` and `.xyn` properties apply contour finding to the mask and scale coordinates back to the original image size using `orig_shape`.

---

## Keypoints

`Keypoints` wraps pose estimation output. `.data` has shape `(N, K, D)` where `K` is the number of keypoints and `D` is 2 (x, y) or 3 (x, y, confidence).

| Property | Shape | Description |
|----------|-------|-------------|
| `.data` | `(N, K, D)` | Raw keypoint tensor |
| `.xy` | `(N, K, 2)` | Pixel coordinates only |
| `.xyn` | `(N, K, 2)` | Coordinates normalized to image size |
| `.conf` | `(N, K)` or `None` | Per-keypoint confidence; `None` if `D == 2` |

For default models, `K=17`. Keypoint indices are documented in `Results.__init__` [ultralytics/engine/results.py:223-266]().

Sources: [ultralytics/engine/results.py:223-266]()

---

## OBB

`OBB` wraps oriented bounding box predictions. `.data` has shape `(N, 7)` for detection or `(N, 8)` for tracking.

**Raw data layout:**

```
columns: [cx, cy, w, h, rotation, confidence, class_index]          # detection
columns: [cx, cy, w, h, rotation, track_id, confidence, class_index] # tracking
```

| Property | Shape | Description |
|----------|-------|-------------|
| `.xywhr` | `(N, 5)` | `(cx, cy, w, h, rotation_radians)` |
| `.xyxyxyxy` | `(N, 4, 2)` | Four corner points in pixels |
| `.xyxyxyxyn` | `(N, 4, 2)` | Four corner points normalized to `[0,1]` |

The corner conversion uses `ops.xywhr2xyxyxyxy` from [ultralytics/utils/ops.py:71-71]().

Sources: [ultralytics/utils/ops.py:71-71]()

---

## Probs

`Probs` [ultralytics/engine/results.py:1171-1222]() wraps classification output. `.data` is a 1-D float tensor of length `C` (number of classes), containing softmax probabilities.

| Property | Type | Description |
|----------|------|-------------|
| `.data` | Tensor `(C,)` | Per-class probability scores [ultralytics/engine/results.py:1171]() |
| `.top1` | int | Index of highest-probability class [ultralytics/engine/results.py:1196-1198]() |
| `.top5` | list[int] | Indices of top 5 classes (descending order) [ultralytics/engine/results.py:1200-1202]() |
| `.top1conf` | Tensor scalar | Confidence of top-1 prediction [ultralytics/engine/results.py:1204-1206]() |
| `.top5conf` | Tensor `(5,)` | Confidences of top-5 predictions [ultralytics/engine/results.py:1208-1210]() |

Sources: [ultralytics/engine/results.py:1171-1222]()

---

## Results Container

`Results` [ultralytics/engine/results.py:176-266]() is the top-level container returned by every predictor. It aggregates all task outputs for a single image.

### Device management

`Results` mirrors the device management API of `BaseTensor` by delegating to `_apply()` [ultralytics/engine/results.py:338-362](), which calls the named method on each non-None field:

| Method | Behavior |
|--------|----------|
| `.cpu()` | All tensors moved to CPU; returns new `Results` [ultralytics/engine/results.py:383-394]() |
| `.numpy()` | All tensor fields converted to `np.ndarray`; returns new `Results` [ultralytics/engine/results.py:396-407]() |
| `.cuda()` | All tensors moved to GPU; returns new `Results` [ultralytics/engine/results.py:409-420]() |
| `.to(*args)` | Passes args to each tensor's `.to()` [ultralytics/engine/results.py:422-433]() |

Sources: [ultralytics/engine/results.py:338-433]()

---

## Serialization and Export Methods

**Data flow for serialization:**

```mermaid
flowchart LR
    R["Results (engine/results.py)"] --> V["verbose()"]
    R --> ST["save_txt()"]
    R --> SC["save_crop()"]
    R --> SU["summary()"]
    SU --> DF["to_df()"]
    SU --> JS["to_json()"]
    SU --> CSV["to_csv()"]

    V --> |"human-readable\nlog string"| LOG["LOGGER / stdout"]
    ST --> |"YOLO label format\none line per detection"| TXT["*.txt file"]
    SC --> |"cropped JPEGs\nvia save_one_box()"| CROPS["crops/ directory"]
    JS --> |"JSON array"| JSOUT["string / file"]
    DF --> |"Polars DataFrame"| DFOUT["DataFrame"]
    CSV --> |"CSV string"| CSVOUT["string / file"]
```

Sources: [ultralytics/engine/results.py:630-850](), [ultralytics/utils/plotting.py:622-673]()

### `save_txt(txt_file, save_conf=False)`

Writes one line per detection in YOLO label format. Coordinates are normalized to `[0, 1]`. Confidence is appended only when `save_conf=True`. [ultralytics/engine/results.py:675-748]()

### `save_crop(save_dir, file_name)`

For each detected box, saves a cropped sub-image to `save_dir/class_name/file_name.jpg` using `save_one_box()` from [ultralytics/utils/plotting.py:622-673]().

### `summary(normalize=False, decimals=5)`

Returns a Python `list[dict]` with one entry per detection, including class names, confidences, and coordinates. [ultralytics/engine/results.py:750-806]()

Sources: [ultralytics/engine/results.py:630-806]()

---

## Visualization Methods

`Results` provides visualization entry points that delegate to `Annotator` [ultralytics/utils/plotting.py:223-620]():

| Method | Description |
|--------|-------------|
| `.plot(...)` | Renders all active outputs onto a copy of `orig_img` [ultralytics/engine/results.py:442-598]() |
| `.show(...)` | Displays the image [ultralytics/engine/results.py:600-611]() |
| `.save(filename, ...)` | Saves the plot and returns the path [ultralytics/engine/results.py:613-628]() |

Sources: [ultralytics/engine/results.py:442-628]()

---

## Coordinate System Reference

**Coordinate format conversion graph:**

```mermaid
flowchart TD
    XYXY["xyxy\nx1 y1 x2 y2\n(pixels)"] -->|"xyxy2xywh"| XYWH["xywh\ncx cy w h\n(pixels)"]
    XYXY -->|"xyxy2xywhn"| XYWHN["xywhn\ncx cy w h\n(normalized)"]
    XYXY -->|"divide by orig_shape"| XYXYN["xyxyn\nx1 y1 x2 y2\n(normalized)"]
    XYWH["xywh"] -->|"xywh2xyxy"| XYXY
    XYWHN["xywhn"] -->|"xywhn2xyxy"| XYXY

    XYWHR["xywhr\ncx cy w h r"] -->|"xywhr2xyxyxyxy"| CORNERS["xyxyxyxy\n4 corner points\n(N,4,2)"]
    CORNERS -->|"divide by orig_shape"| CORNERSN["xyxyxyxyn\n(normalized)"]
```

Sources: [ultralytics/utils/ops.py:39-71]()

| Format name | Meaning | Where used |
|-------------|---------|-----------|
| `xyxy` | `(x1, y1, x2, y2)` corners | `Boxes.xyxy`, NMS input |
| `xywh` | `(cx, cy, w, h)` center+dims | `Boxes.xywh` |
| `xywhn` | `xywh` normalized to `[0,1]` | `Boxes.xywhn`, `save_txt` output |
| `xywhr` | `(cx, cy, w, h, rotation)` | `OBB.xywhr`, OBB model internal |
| `xyxyxyxy` | 4 corner points `(N, 4, 2)` | `OBB.xyxyxyxy`, rendering |

Sources: [ultralytics/utils/ops.py:39-71]()

---

# Page: Visualization and Annotation

# Visualization and Annotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/vscode.md](docs/en/integrations/vscode.md)
- [docs/en/modes/predict.md](docs/en/modes/predict.md)
- [docs/en/reference/utils/ops.md](docs/en/reference/utils/ops.md)
- [docs/en/reference/utils/plotting.md](docs/en/reference/utils/plotting.md)
- [ultralytics/engine/results.py](ultralytics/engine/results.py)
- [ultralytics/utils/ops.py](ultralytics/utils/ops.py)
- [ultralytics/utils/plotting.py](ultralytics/utils/plotting.py)

</details>



This page documents the visualization and annotation infrastructure in the Ultralytics YOLO codebase, primarily centered around `ultralytics/utils/plotting.py`. These utilities handle drawing bounding boxes, masks, keypoints, Oriented Bounding Boxes (OBB), and text on images, as well as generating high-level training and validation plots.

---

## Module Organization

The visualization system is partitioned into low-level drawing primitives (`Annotator`), color management (`Colors`), and high-level data visualization functions.

| File | Key Entities | Role |
|---|---|---|
| `ultralytics/utils/plotting.py` | `Colors`, `Annotator`, `plot_images`, `plot_labels`, `save_one_box` | Core drawing and mosaic generation logic. [ultralytics/utils/plotting.py:42-812]() |
| `ultralytics/engine/results.py` | `Results.plot` | Primary consumer of `Annotator` for inference outputs. [ultralytics/engine/results.py:191-211]() |
| `ultralytics/utils/ops.py` | `scale_boxes`, `clip_boxes`, `segment2box` | Coordinate transformation and clipping for plotting. [ultralytics/utils/ops.py:77-185]() |

**Diagram: Visualization Component Relationships**

```mermaid
flowchart TD
    subgraph "ultralytics/utils/plotting.py"
        Colors["Colors Class"]
        colors_inst["colors (singleton instance)"]
        Annotator["Annotator Class"]
        plot_images["plot_images()"]
        plot_labels["plot_labels()"]
        save_one_box["save_one_box()"]
    end

    subgraph "ultralytics/engine/results.py"
        Results["Results Class"]
        Results_plot["Results.plot()"]
        BaseTensor["BaseTensor Class"]
    end

    Colors --> colors_inst
    colors_inst --> Annotator
    colors_inst --> plot_images
    Annotator --> Results_plot
    Results_plot --> Results
    Results --> BaseTensor
    Annotator --> plot_images
```

Sources: [ultralytics/utils/plotting.py:42-43](), [ultralytics/engine/results.py:191-192](), [ultralytics/engine/results.py:22-24]()

---

## `Colors` Class

The `Colors` class manages the Ultralytics color palette. It converts hex codes to RGB/BGR and provides specialized palettes for pose estimation.

[ultralytics/utils/plotting.py:42-105]()

### Palette Logic
- **General Palette:** Contains 20 distinct colors [ultralytics/utils/plotting.py:50-71](). Accessing `colors(i)` returns the $i \pmod{n}$ color from the palette, where $n$ is the number of colors [ultralytics/utils/plotting.py:108-112]().
- **Pose Palette:** A specific `np.ndarray` of shape `(20, 3)` used for keypoints and limbs, typically using warmer tones for upper body and cooler tones for lower body [ultralytics/utils/plotting.py:75-96]().
- **BGR Conversion:** The `__call__` method accepts a `bgr` boolean to reverse RGB tuples for OpenCV compatibility [ultralytics/utils/plotting.py:108-112]().

Sources: [ultralytics/utils/plotting.py:42-112]()

---

## `Annotator` Class

`Annotator` is the central engine for drawing on images. It abstracts the differences between OpenCV (`cv2`) and PIL backends.

[ultralytics/utils/plotting.py:168-187]()

### Initialization and Backend Selection
The class automatically selects a backend based on input type and character set:
- **PIL Backend:** Forced if `pil=True`, if the input image is already a `PIL.Image`, or if labels contain non-ASCII characters to support Unicode fonts [ultralytics/utils/plotting.py:204-213]().
- **cv2 Backend:** Default for `numpy` arrays and standard ASCII text [ultralytics/utils/plotting.py:214-215]().

### Core Methods

| Method | Description |
|---|---|
| `box_label` | Draws a rectangle (Detection) or polygon (OBB) with a text label [ultralytics/utils/plotting.py:302-361](). |
| `masks` | Blends segmentation masks. Supports GPU-accelerated blending if `im_gpu` is provided [ultralytics/utils/plotting.py:363-411](). |
| `kpts` | Draws keypoints and connects them with a skeleton for pose tasks [ultralytics/utils/plotting.py:413-478](). |
| `text` | Draws multiline text with optional background boxes [ultralytics/utils/plotting.py:484-512](). |
| `result` | Returns the final annotated image as a `numpy` array or `PIL.Image` [ultralytics/utils/plotting.py:519-526](). |

**Diagram: Annotator Implementation Flow**

```mermaid
flowchart TD
    Input["Image Input (np.ndarray or PIL)"] --> Init["Annotator.__init__"]
    Init --> Backend{"Backend Selection"}
    Backend -->|non-ASCII / PIL| PIL_Path["self.pil = True (PIL.ImageDraw)"]
    Backend -->|Standard np| CV2_Path["self.pil = False (cv2)"]
    
    PIL_Path --> Draw["Drawing Methods (box_label, masks, kpts)"]
    CV2_Path --> Draw
    
    Draw --> Output["self.result()"]
```

Sources: [ultralytics/utils/plotting.py:189-215](), [ultralytics/utils/plotting.py:302-526]()

---

## High-Level Plotting Utilities

### `plot_labels`
Used during training to visualize dataset statistics. It generates a 2x2 mosaic of plots including class frequencies and bounding box distribution (scatter and 2D histograms) [ultralytics/utils/plotting.py:563-619]().

### `plot_images`
Creates a mosaic grid of batch images. It handles drawing labels, boxes, masks, and keypoints for an entire batch of data [ultralytics/utils/plotting.py:676-812](). This function is often decorated with `@threaded` to run visualization in the background without blocking the training loop [ultralytics/utils/plotting.py:677]().

### `save_one_box`
Crops a specific bounding box from an image and saves it to disk. It includes parameters for `gain` (scaling the box) and `pad` (pixel padding) [ultralytics/utils/plotting.py:622-673]().

### Results Visualization
The `Results` class provides a `plot()` method which serves as a high-level wrapper around the `Annotator`. It automatically handles the visualization of boxes, masks, keypoints, and OBB based on the attributes present in the `Results` object [ultralytics/engine/results.py:191-211]().

Sources: [ultralytics/utils/plotting.py:563-812](), [ultralytics/engine/results.py:191-211]()

---

## Coordinate Handling and Scaling

Visualization often requires mapping coordinates from the model's inference space (e.g., $640 \times 640$) back to the original image dimensions.

- **`scale_boxes`**: Rescales bounding boxes while accounting for `LetterBox` padding and gain [ultralytics/utils/ops.py:122-161]().
- **`clip_boxes`**: Ensures box coordinates stay within image boundaries [ultralytics/utils/ops.py:179-201]().
- **`segment2box`**: Converts segment coordinates to bounding box coordinates by finding the min/max x and y [ultralytics/utils/ops.py:77-119]().

**Diagram: Coordinate Space Mapping**

```mermaid
flowchart LR
    subgraph "Model_Space_(Inference)"
        Pred_Box["Predicted Box (xyxy)"]
        Pred_Mask["Predicted Mask"]
    end

    subgraph "ultralytics/utils/ops.py"
        Scale_B["scale_boxes()"]
        Clip_B["clip_boxes()"]
    end

    subgraph "Natural_Image_Space_(Visualization)"
        Final_Box["Annotated Box"]
    end

    Pred_Box --> Scale_B --> Clip_B --> Final_Box
```

Sources: [ultralytics/utils/ops.py:77-201]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build_reference.py](docs/build_reference.py)
- [docs/en/reference/data/converter.md](docs/en/reference/data/converter.md)
- [ultralytics/data/augment.py](ultralytics/data/augment.py)
- [ultralytics/data/base.py](ultralytics/data/base.py)
- [ultralytics/data/build.py](ultralytics/data/build.py)
- [ultralytics/data/converter.py](ultralytics/data/converter.py)
- [ultralytics/data/dataset.py](ultralytics/data/dataset.py)
- [ultralytics/data/loaders.py](ultralytics/data/loaders.py)
- [ultralytics/data/utils.py](ultralytics/data/utils.py)
- [ultralytics/engine/predictor.py](ultralytics/engine/predictor.py)
- [ultralytics/engine/validator.py](ultralytics/engine/validator.py)
- [ultralytics/utils/instance.py](ultralytics/utils/instance.py)

</details>



The Data Processing Pipeline encompasses all systems responsible for loading, caching, transforming, and batching data for YOLO model training and inference. This includes source detection and loading, dataset management, label caching, data augmentation, and dataloader construction.

**Scope**: This page covers data input and preprocessing up to the point where batches are ready for model consumption. For model-level operations, see [Training System](#4). For inference-specific data handling, see [Prediction Pipeline](#5.1).

---

## System Overview

The data processing pipeline handles diverse input sources (images, videos, streams, tensors) and prepares them for YOLO operations through a multi-stage process:

Title: Data Flow Overview
```mermaid
graph TB
    subgraph "Input_Sources"
        ["Images"]
        ["Videos"]
        ["Streams"]
        ["Tensors"]
        ["PIL_Images"]
    end
    
    subgraph "Source_Detection_and_Loading"
        ["check_source()"]
        ["load_inference_source()"]
        
        ["LoadStreams"]
        ["LoadImagesAndVideos"]
        ["LoadScreenshots"]
        ["LoadPilAndNumpy"]
        ["LoadTensor"]
    end
    
    subgraph "Dataset_Layer"
        ["BaseDataset"]
        ["YOLODataset"]
        ["GroundingDataset"]
        
        ["cache_labels()"]
        ["load_image()"]
    end
    
    subgraph "Augmentation_Pipeline"
        ["Compose"]
        ["Mosaic"]
        ["MixUp"]
        ["LetterBox"]
        ["Format"]
    end
    
    subgraph "DataLoader_Construction"
        ["build_dataloader()"]
        ["InfiniteDataLoader"]
        ["ContiguousDistributedSampler"]
    end
    
    ["Images"] --> ["check_source()"]
    ["Videos"] --> ["check_source()"]
    ["Streams"] --> ["check_source()"]
    ["Tensors"] --> ["check_source()"]
    ["PIL_Images"] --> ["check_source()"]
    
    ["check_source()"] --> ["load_inference_source()"]
    
    ["load_inference_source()"] --> ["LoadStreams"]
    ["load_inference_source()"] --> ["LoadImagesAndVideos"]
    ["load_inference_source()"] --> ["LoadScreenshots"]
    ["load_inference_source()"] --> ["LoadPilAndNumpy"]
    ["load_inference_source()"] --> ["LoadTensor"]
    
    ["LoadImagesAndVideos"] --> ["BaseDataset"]
    ["BaseDataset"] --> ["YOLODataset"]
    ["BaseDataset"] --> ["GroundingDataset"]
    
    ["YOLODataset"] --> ["cache_labels()"]
    ["YOLODataset"] --> ["load_image()"]
    
    ["YOLODataset"] --> ["Compose"]
    ["Compose"] --> ["Mosaic"]
    ["Compose"] --> ["MixUp"]
    ["Compose"] --> ["LetterBox"]
    ["Compose"] --> ["Format"]
    
    ["YOLODataset"] --> ["build_dataloader()"]
    ["build_dataloader()"] --> ["InfiniteDataLoader"]
    ["build_dataloader()"] --> ["ContiguousDistributedSampler"]
    
    ["InfiniteDataLoader"] --> ["Batched_Model_Ready_Data"]
```

**Sources**: [ultralytics/data/build.py:45-338](), [ultralytics/data/loaders.py:1-594](), [ultralytics/data/dataset.py:1-309](), [ultralytics/data/augment.py:1-295]()

---

## Source Detection and Loading

### load_inference_source System

The `load_inference_source()` function is the entry point for all inference data loading. It automatically detects the input source type and instantiates the appropriate loader class.

Title: Inference Source Dispatcher
```mermaid
graph LR
    subgraph "Source_Type_Detection"
        ["Input_Source"] --> ["check_source()"]
        
        ["check_source()"] --> TypeCheck{"Source_Type?"}
        
        TypeCheck -->|"str/int/Path"| FileCheck{"Is_File/URL?"}
        TypeCheck -->|"PIL/ndarray"| FromImg["from_img = True"]
        TypeCheck -->|"torch.Tensor"| TensorFlag["tensor = True"]
        TypeCheck -->|"list/tuple"| ListCheck["autocast_list()"]
        
        FileCheck -->|"0-9_or_.streams"| Webcam["webcam = True"]
        FileCheck -->|"'screen'"| Screenshot["screenshot = True"]
        FileCheck -->|"RTSP/HTTP_URL"| Stream["stream = True"]
        FileCheck -->|"Image/Video_file"| FileType["Check_extension"]
    end
    
    subgraph "Loader_Selection"
        ["load_inference_source()"]
        
        Webcam --> ["load_inference_source()"]
        Screenshot --> ["load_inference_source()"]
        Stream --> ["load_inference_source()"]
        FromImg --> ["load_inference_source()"]
        TensorFlag --> ["load_inference_source()"]
        FileType --> ["load_inference_source()"]
        
        ["load_inference_source()"] -->|"tensor=True"| ["LoadTensor"]
        ["load_inference_source()"] -->|"stream=True"| ["LoadStreams"]
        ["load_inference_source()"] -->|"screenshot=True"| ["LoadScreenshots"]
        ["load_inference_source()"] -->|"from_img=True"| ["LoadPilAndNumpy"]
        ["load_inference_source()"] -->|"else"| ["LoadImagesAndVideos"]
    end
    
    ["LoadTensor"] --> ["Dataset_Entity"]
    ["LoadStreams"] --> ["Dataset_Entity"]
    ["LoadScreenshots"] --> ["Dataset_Entity"]
    ["LoadPilAndNumpy"] --> ["Dataset_Entity"]
    ["LoadImagesAndVideos"] --> ["Dataset_Entity"]
```

**Key Functions**:

- **`check_source(source)`**: Analyzes input and returns `SourceTypes` flags.
- **`load_inference_source(source, ...)`** [ultralytics/engine/predictor.py:53-53](): Main entry point that instantiates appropriate loader based on source type.

**Sources**: [ultralytics/data/loaders.py:27-52](), [ultralytics/data/build.py:29-38]()

### Loader Classes

Each loader class provides an iterator interface that yields `(paths, images, metadata)` tuples:

| Loader Class | Purpose | Input Types | Key Attributes |
|--------------|---------|-------------|----------------|
| `LoadStreams` | Video streams (RTSP, webcam, HTTP) | URLs, stream indices | `caps`, `threads`, `buffer`, `fps` [ultralytics/data/loaders.py:54-93]() |
| `LoadImagesAndVideos` | Static files and directories | Image/video files, directories, globs | `files`, `video_flag`, `cap`, `vid_stride` [ultralytics/data/loaders.py:304-350]() |
| `LoadScreenshots` | Screen capture | Screen region specification | `sct`, `monitor`, `screen` [ultralytics/data/loaders.py:227-251]() |
| `LoadPilAndNumpy` | In-memory images | PIL.Image, np.ndarray, lists | `bs`, `paths`, `im0` [ultralytics/data/loaders.py:512-536]() |
| `LoadTensor` | Tensor inputs | torch.Tensor | `bs`, `im0`, `count` [ultralytics/data/loaders.py:575-594]() |

#### LoadStreams Architecture

Supports RTSP, RTMP, HTTP, and TCP streams using threading for concurrent reading [ultralytics/data/loaders.py:54-93]().

Title: LoadStreams Threading Logic
```mermaid
graph TB
    subgraph "LoadStreams_Initialization"
        ["LoadStreams.__init__"]
        ["LoadStreams.__init__"] --> ["Parse_sources"]
        ["Parse_sources"] --> ["Create_cv2.VideoCapture"]
        ["Create_cv2.VideoCapture"] --> ["Start_daemon_threads"]
    end
    
    subgraph "Stream_Reading_Threads"
        ["LoadStreams.update"]
        ["LoadStreams.update"] --> ["cap.grab()"]
        ["cap.grab()"] --> CheckStride{"Frame % vid_stride == 0?"}
        CheckStride -->|Yes| ["cap.retrieve()"]
        CheckStride -->|No| ["cap.grab()"]
        ["cap.retrieve()"] --> CheckBuffer{"Buffer_enabled?"}
        CheckBuffer -->|Yes| ["Append_to_imgs"]
        CheckBuffer -->|No| ["Replace_in_imgs"]
        ["Append_to_imgs"] --> CheckBufferSize{"len(imgs[i]) < 30?"}
        ["Replace_in_imgs"] --> CheckBufferSize
        CheckBufferSize -->|Yes| ["cap.grab()"]
        CheckBufferSize -->|No| ["Sleep_0.01s"]
        ["Sleep_0.01s"] --> ["cap.grab()"]
    end
    
    subgraph "Iteration_Interface"
        ["LoadStreams.__next__"]
        ["LoadStreams.__next__"] --> ["Wait_for_frames"]
        ["Wait_for_frames"] --> PopFrames{"buffer_enabled?"}
        PopFrames -->|Yes| ["Pop_First_Frame"]
        PopFrames -->|No| ["Pop_Last_Frame"]
        ["Pop_First_Frame"] --> ["Return_Batch"]
        ["Pop_Last_Frame"] --> ["Return_Batch"]
    end
```

**Key Implementation Details**:
- Uses `threading.Thread` for concurrent stream reading [ultralytics/data/loaders.py:151-152]().
- Maintains per-stream buffers with max size of 30 frames [ultralytics/data/loaders.py:167-175]().
- Handles YouTube URLs by converting to best quality stream [ultralytics/data/loaders.py:124-127]().

For more details, see [Data Loaders and Input Sources](#6.1).

**Sources**: [ultralytics/data/loaders.py:54-224]()

---

## Dataset Classes

### BaseDataset

`BaseDataset` [ultralytics/data/base.py:23-70]() provides core functionality for all dataset types, including image loading and caching.

Title: BaseDataset Initialization
```mermaid
graph TB
    subgraph "Initialization_Flow"
        ["BaseDataset.__init__"] --> ["get_img_files()"]
        ["get_img_files()"] --> ["get_labels()"]
        ["get_labels()"] --> ["update_labels()"]
        ["update_labels()"] --> CheckRect{"rect=True?"}
        CheckRect -->|Yes| ["set_rectangle()"]
        CheckRect -->|No| CheckCache
        ["set_rectangle()"] --> CheckCache{"cache_setting?"}
        CheckCache -->|"'ram'"| ["check_cache_ram()"]
        CheckCache -->|"'disk'"| ["check_cache_disk()"]
        CheckCache -->|None/False| ["build_transforms()"]
        ["check_cache_ram()"] -->|sufficient| ["cache_images()"]
        ["check_cache_disk()"] -->|sufficient| ["cache_images()"]
        ["cache_images()"] --> ["build_transforms()"]
    end
```

**Caching System**:
- **RAM caching** (`cache='ram'`): All images loaded into memory [ultralytics/data/base.py:151-154]().
- **Disk caching** (`cache='disk'`): Images saved as `.npy` files for faster loading [ultralytics/data/base.py:153-154]().

**Sources**: [ultralytics/data/base.py:23-155]()

### YOLODataset

`YOLODataset` [ultralytics/data/dataset.py:55-83]() extends `BaseDataset` to support YOLO-format annotations for detection, segmentation, pose, and OBB tasks. It handles task-specific flags like `use_segments`, `use_keypoints`, and `use_obb` [ultralytics/data/dataset.py:96-98]().

**Label Management**:
- **`cache_labels()`**: Scans images and labels, verifies them via `verify_args` and `result_to_label`, and writes a `.cache` file [ultralytics/data/dataset.py:102-147]().
- **`get_labels()`**: Loads verified labels from cache or triggers a fresh scan [ultralytics/data/base.py:136-136]().

For more details, see [Dataset Classes and Label Management](#6.2).

**Sources**: [ultralytics/data/dataset.py:55-180](), [ultralytics/data/utils.py:199-249]()

---

## Data Augmentation System

### Augmentation Pipeline Architecture

The `Compose` class [ultralytics/data/augment.py:123-143]() chains transforms sequentially. Subclasses of `BaseTransform` [ultralytics/data/augment.py:28-42]() implement logic for images, instances, and semantic masks.

Title: Training Transform Composition
```mermaid
graph TB
    subgraph "v8_transforms_Composition"
        ["v8_transforms()"] --> CheckMosaic{"hyp.mosaic_>_0?"}
        CheckMosaic -->|Yes| ["Mosaic"]
        CheckMosaic -->|No| Skip1["Skip_Mosaic"]
        ["Mosaic"] --> CheckMixup{"hyp.mixup_>_0?"}
        Skip1 --> CheckMixup
        CheckMixup -->|Yes| ["MixUp"]
        CheckMixup -->|No| Skip2["Skip_Mixup"]
        ["MixUp"] --> ["Base_Transforms"]
        Skip2 --> ["Base_Transforms"]
    end
```

**Key Transforms**:
- **Mosaic**: Creates image mosaics from multiple samples [ultralytics/data/dataset.py:76-76]().
- **MixUp**: Blends two images using random weights [ultralytics/data/dataset.py:76-76]().
- **LetterBox**: Resizes images while maintaining aspect ratio with padding [ultralytics/data/dataset.py:27-27]().
- **Format**: Converts labels to final training batches [ultralytics/data/dataset.py:26-26]().

For more details, see [Data Augmentation System](#6.3).

**Sources**: [ultralytics/data/augment.py:28-160](), [ultralytics/data/dataset.py:23-33]()

---

## DataLoader Construction

### build_dataloader Function

The `build_dataloader()` function creates an `InfiniteDataLoader` with appropriate sampling strategy [ultralytics/data/build.py:286-338]().

**Key Classes**:
- **`InfiniteDataLoader`**: Extends PyTorch `DataLoader` to reuse workers for infinite iteration [ultralytics/data/build.py:45-68]().
- **`ContiguousDistributedSampler`**: Assigns contiguous batch-aligned chunks of the dataset to each GPU, critical for preserving order in rectangular training [ultralytics/data/build.py:128-158]().

**Sources**: [ultralytics/data/build.py:45-215](), [ultralytics/data/build.py:286-338]()

---

## Dataset Formats and Conversion

Ultralytics supports multiple dataset formats and provides utilities for conversion in `data/converter.py`.

- **COCO to YOLO**: `convert_coco()` converts COCO annotations to YOLO format [ultralytics/data/converter.py:232-258]().
- **Image Path Mapping**: `img2label_paths()` converts image file paths to corresponding label paths [ultralytics/data/utils.py:94-97]().
- **Performance Monitoring**: `check_file_speeds()` measures data access latency to detect slow remote storage [ultralytics/data/utils.py:100-175]().

For more details, see [Dataset Formats and Conversion](#6.4).

**Sources**: [ultralytics/data/converter.py:1-258](), [ultralytics/data/utils.py:94-175]()

---

## Child Pages

For detailed documentation on specific components, see:
- [Data Loaders and Input Sources](#6.1)
- [Dataset Classes and Label Management](#6.2)
- [Data Augmentation System](#6.3)
- [Dataset Formats and Conversion](#6.4)

---

# Page: Data Loaders and Input Sources

# Data Loaders and Input Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultralytics/data/build.py](ultralytics/data/build.py)
- [ultralytics/data/loaders.py](ultralytics/data/loaders.py)
- [ultralytics/engine/predictor.py](ultralytics/engine/predictor.py)
- [ultralytics/engine/validator.py](ultralytics/engine/validator.py)

</details>



This page documents the data loading layer that sits between raw input sources and the inference or training pipelines. It covers the five inference-time loader classes (`LoadImagesAndVideos`, `LoadStreams`, `LoadScreenshots`, `LoadPilAndNumpy`, `LoadTensor`), the source-type detection logic (`check_source`, `load_inference_source`), the `SourceTypes` dataclass, and the training-time data loading utilities (`InfiniteDataLoader`, `ContiguousDistributedSampler`, and `build_dataloader`).

This page focuses on **how data enters the system**. For how data is labeled, cached, and augmented once it reaches a `Dataset` object, see the Dataset Classes page ([6.2]()) and the Augmentation System page ([6.3]()). For how the `BasePredictor` calls into these loaders, see the Prediction Pipeline page ([5.1]()).

---

## Overview

There are two distinct loading contexts in the codebase:

| Context | Primary Interface | Key Classes |
|---|---|---|
| **Inference** | `load_inference_source` | `LoadImagesAndVideos`, `LoadStreams`, `LoadScreenshots`, `LoadPilAndNumpy`, `LoadTensor` |
| **Training / Validation** | `build_dataloader` | `InfiniteDataLoader`, `ContiguousDistributedSampler`, `_RepeatSampler` |

Both contexts produce iterators that yield batches of `(paths, images, info)` tuples, but they are designed for different lifecycle requirements: inference loaders are lightweight iterators that exhaust once, while the training dataloader is an infinite-recycling `DataLoader` wrapping a `YOLODataset`.

---

## Inference Source Detection

### `check_source`

`check_source` in [ultralytics/data/build.py:353-400]() is the entry point for classifying any input into one of six mutually exclusive categories. It returns a tuple `(source, webcam, screenshot, from_img, in_memory, tensor)`.

**Decision logic:**

```mermaid
flowchart TD
    A["check_source(source)"]
    A --> B{"isinstance(source,\nstr | int | Path)?"}
    B -- "yes" --> C{"is numeric or\n.streams or\nURL without file ext?"}
    C -- "yes" --> D["webcam = True"]
    C -- "no" --> E{"source == 'screen'?"}
    E -- "yes" --> F["screenshot = True"]
    E -- "no" --> G{"is URL with\nfile extension?"}
    G -- "yes" --> H["check_file(source) → download\nfrom_img or webcam resolved"]
    B -- "no" --> I{"isinstance(source, LOADERS)?"}
    I -- "yes" --> J["in_memory = True"]
    I -- "no" --> K{"list or tuple?"}
    K -- "yes" --> L["autocast_list(source)\nfrom_img = True"]
    K -- "no" --> M{"PIL.Image or\nnp.ndarray?"}
    M -- "yes" --> N["from_img = True"]
    M -- "no" --> O{"torch.Tensor?"}
    O -- "yes" --> P["tensor = True"]
    O -- "no" --> Q["raise TypeError"]
```

Sources: [ultralytics/data/build.py:353-400]()

`LOADERS` is a module-level tuple defined in [ultralytics/data/loaders.py:706]() as `(LoadStreams, LoadPilAndNumpy, LoadImagesAndVideos, LoadScreenshots)`. Passing an already-instantiated loader object causes `check_source` to set `in_memory = True`, which then bypasses re-construction in `load_inference_source`.

---

### `SourceTypes` Dataclass

`SourceTypes` in [ultralytics/data/loaders.py:27-51]() is a simple `@dataclass` with four boolean fields. It is attached to every dataset object returned by `load_inference_source` and is read by `BasePredictor` to determine output routing.

| Field | Meaning |
|---|---|
| `stream` | Flag indicating if the input source is a video stream [ultralytics/data/loaders.py:35-35]() |
| `screenshot` | Flag indicating if the input source is a screenshot [ultralytics/data/loaders.py:36-36]() |
| `from_img` | Flag indicating if input is in-memory (PIL/numpy) [ultralytics/data/loaders.py:37-37]() |
| `tensor` | Flag indicating if the input source is a tensor [ultralytics/data/loaders.py:38-38]() |

`BasePredictor` reads `self.source_type` to branch behavior in `write_results` and `save_predicted_images` — for example, choosing between frame-numbered labels and plain image filenames. See [ultralytics/engine/predictor.py:143-143]().

Sources: [ultralytics/data/loaders.py:26-51](), [ultralytics/engine/predictor.py:143-143]()

---

### `load_inference_source`

`load_inference_source` in [ultralytics/data/build.py:403-450]() calls `check_source` and then constructs the appropriate loader. It always attaches a `source_type` attribute to the returned dataset.

```mermaid
flowchart LR
    src["source input"]
    cs["check_source()"]
    src --> cs
    cs --> T{"tensor?"}
    T -- "yes" --> LT["LoadTensor(source)"]
    T -- "no" --> IM{"in_memory?"}
    IM -- "yes" --> pass["dataset = source\n(already a loader)"]
    IM -- "no" --> ST{"stream?"}
    ST -- "yes" --> LS["LoadStreams(source,\nvid_stride, buffer, channels)"]
    ST -- "no" --> SC{"screenshot?"}
    SC -- "yes" --> LSC["LoadScreenshots(source, channels)"]
    SC -- "no" --> FI{"from_img?"}
    FI -- "yes" --> LP["LoadPilAndNumpy(source, channels)"]
    FI -- "no" --> LI["LoadImagesAndVideos(source,\nbatch, vid_stride, channels)"]
    LT & pass & LS & LSC & LP & LI --> AT["setattr(dataset, 'source_type', ...)"]
    AT --> out["dataset (iterator)"]
```

Sources: [ultralytics/data/build.py:403-450]()

---

## Inference Loader Classes

All five loader classes share a consistent iterator protocol: `__iter__` resets state and returns `self`; `__next__` returns a `(paths, images, info)` tuple; `__len__` gives the number of batches. They differ in their source types and threading models.

**Loader class comparison:**

| Class | Source | `mode` | Threading | Channels param |
|---|---|---|---|---|
| `LoadImagesAndVideos` | Files, directories, globs, `.txt`/`.csv` lists | `"image"` or `"video"` | None | ✅ |
| `LoadStreams` | RTSP, RTMP, HTTP, TCP, YouTube, webcam `0` | `"stream"` | Daemon thread per stream | ✅ |
| `LoadScreenshots` | Screen capture (requires `mss`) | `"stream"` | None | ✅ |
| `LoadPilAndNumpy` | `PIL.Image` or `np.ndarray` objects | `"image"` | None | ✅ |
| `LoadTensor` | `torch.Tensor` (BCHW, normalized 0–1) | `"image"` | None | ❌ |

Sources: [ultralytics/data/loaders.py:53-632]()

---

### `LoadImagesAndVideos`

Defined in [ultralytics/data/loaders.py:314-482]().

**Input resolution:** Accepts a path string, `Path` object, or list. If the path is a `.txt` or `.csv` file, it reads the file contents as a list of paths [ultralytics/data/loaders.py:341-344](). Glob patterns are expanded with `glob.glob`. Directories are expanded by listing all `*.*` files within them [ultralytics/data/loaders.py:347-353]().

**Image/video classification:** Each resolved file is classified as an image if its suffix is in `IMG_FORMATS`, or as a video if it is in `VID_FORMATS` (both from `ultralytics/data/utils`) [ultralytics/data/loaders.py:355-359]().

**Batch construction:** `__next__` fills a list up to `self.bs` (batch size) by consuming from the sorted file list [ultralytics/data/loaders.py:400-410](). For video files it calls `cap.grab()` `vid_stride` times before retrieving a frame, enabling frame-rate downsampling [ultralytics/data/loaders.py:448-450]().

**Grayscale support:** The `channels` constructor argument sets `self.cv2_flag` to `cv2.IMREAD_GRAYSCALE` (value `0`) or `cv2.IMREAD_COLOR` [ultralytics/data/loaders.py:339-339](). Grayscale images are given a trailing dimension to maintain shape `(H, W, 1)` [ultralytics/data/loaders.py:433-433]().

Key method: `_new_video` in [ultralytics/data/loaders.py:471-478]() creates a new `cv2.VideoCapture` and computes total frames accounting for `vid_stride`.

Sources: [ultralytics/data/loaders.py:314-482](), [ultralytics/data/utils.py:21-21]()

---

### `LoadStreams`

Defined in [ultralytics/data/loaders.py:53-234]().

Handles multiple concurrent live streams. Each stream gets a **daemon thread** running `update()` that continuously calls `cap.grab()` and buffers frames [ultralytics/data/loaders.py:151-151]().

**YouTube support:** If a URL hostname matches `youtube.com`, `youtube.com`, or `youtu.be`, the constructor calls `get_best_youtube_url` to resolve the direct stream URL [ultralytics/data/loaders.py:125-127](). The helper function [ultralytics/data/loaders.py:654-702]() supports resolution backends like `pytubefix`, `pafy`, or `yt-dlp`.

**Buffer mode:**
- `buffer=False` (default): `__next__` always takes the **last** buffered frame and clears the rest — minimizes latency [ultralytics/data/loaders.py:171-171]().
- `buffer=True`: `__next__` takes the **first** buffered frame in FIFO order — preserves temporal order [ultralytics/data/loaders.py:174-174]().

**Resource cleanup:** `close()` in [ultralytics/data/loaders.py:188-198]() sets `self.running = False` and joins all threads before releasing `cv2.VideoCapture` objects.

Sources: [ultralytics/data/loaders.py:53-234](), [ultralytics/data/loaders.py:654-702]()

---

### `LoadScreenshots`

Defined in [ultralytics/data/loaders.py:237-311]().

Requires the `mss` library. The source string format is parsed in [ultralytics/data/loaders.py:261-278]():

```
"screen"               # full screen 0
"screen 1"             # full screen 1
"screen 100 100 640 480"          # region: left top width height
"screen 1 100 100 640 480"        # screen 1, region
```

Each call to `__next__` grabs the current screen region via `self.sct.grab(self.monitor)`, converts BGRA → BGR (or grayscale), and returns it [ultralytics/data/loaders.py:295-304]().

Sources: [ultralytics/data/loaders.py:237-311]()

---

### `LoadPilAndNumpy`

Defined in [ultralytics/data/loaders.py:485-559]().

Accepts a single image or a list of `PIL.Image` or `np.ndarray` objects. The static method `_single_check` [ultralytics/data/loaders.py:527-543]() applies the following normalization:

- **PIL input**: Converted to NumPy. For color images, channels are reversed RGB → BGR for OpenCV compatibility [ultralytics/data/loaders.py:532-535]().
- **NumPy input**: Returned as-is.
- **2D NumPy arrays**: A trailing axis is added to produce shape `(H, W, 1)` [ultralytics/data/loaders.py:541-541]().

Iteration yields exactly one batch (the entire input list) and then raises `StopIteration` [ultralytics/data/loaders.py:522-525]().

Sources: [ultralytics/data/loaders.py:485-559]()

---

### `LoadTensor`

Defined in [ultralytics/data/loaders.py:562-632]().

Expects a `torch.Tensor` in BCHW format, already normalized to `[0.0, 1.0]`. The static `_single_check` method [ultralytics/data/loaders.py:597-616]():

1. Raises `ValueError` if the tensor does not have 3 or 4 dimensions [ultralytics/data/loaders.py:603-604]().
2. Adds a batch dimension if the tensor is 3D (CHW) [ultralytics/data/loaders.py:605-606]().
3. Validates that H and W are divisible by stride (default `32`) [ultralytics/data/loaders.py:610-613]().
4. If `max > 1.0 + eps`, logs a warning and divides by 255 [ultralytics/data/loaders.py:614-616]().

Sources: [ultralytics/data/loaders.py:562-632]()

---

### Helper: `autocast_list`

`autocast_list` in [ultralytics/data/loaders.py:635-651]() converts a mixed list of `str`, `Path`, `PIL.Image`, or `np.ndarray` items into a uniform list of PIL images or NumPy arrays. String/Path entries are opened via `PIL.ImageOps.exif_transpose(Image.open(...))`, which applies EXIF orientation correction [ultralytics/data/loaders.py:644-644]().

Sources: [ultralytics/data/loaders.py:635-651]()

---

## Loader Architecture Summary

**Diagram: Loader class hierarchy and iterator protocol**

```mermaid
classDiagram
    class LoadImagesAndVideos {
        +files: list
        +nf: int
        +video_flag: list
        +mode: str
        +vid_stride: int
        +bs: int
        +cap: VideoCapture
        +cv2_flag: int
        +__iter__()
        +__next__() tuple
        +_new_video(path)
        +__len__() int
    }
    class LoadStreams {
        +sources: list
        +imgs: list
        +fps: list
        +threads: list
        +caps: list
        +buffer: bool
        +mode: str
        +bs: int
        +cv2_flag: int
        +update(i, cap, stream)
        +close()
        +__iter__()
        +__next__() tuple
        +__len__() int
    }
    class LoadScreenshots {
        +screen: int
        +monitor: dict
        +sct: mss
        +mode: str
        +bs: int
        +cv2_flag: int
        +__iter__()
        +__next__() tuple
    }
    class LoadPilAndNumpy {
        +im0: list
        +paths: list
        +mode: str
        +bs: int
        +__iter__()
        +__next__() tuple
        +__len__() int
        +_single_check(im, flag)$
    }
    class LoadTensor {
        +im0: Tensor
        +bs: int
        +mode: str
        +paths: list
        +__iter__()
        +__next__() tuple
        +__len__() int
        +_single_check(im, stride)$
    }
    class SourceTypes {
        +stream: bool
        +screenshot: bool
        +from_img: bool
        +tensor: bool
    }
    LoadImagesAndVideos ..> SourceTypes : "attached by load_inference_source"
    LoadStreams ..> SourceTypes : "attached by load_inference_source"
    LoadScreenshots ..> SourceTypes : "attached by load_inference_source"
    LoadPilAndNumpy ..> SourceTypes : "attached by load_inference_source"
    LoadTensor ..> SourceTypes : "attached by load_inference_source"
```

Sources: [ultralytics/data/loaders.py:26-707](), [ultralytics/data/build.py:403-450]()

---

## Integration with `BasePredictor`

`BasePredictor.setup_source` in [ultralytics/engine/predictor.py:248-275]() calls `load_inference_source` and stores:
- `self.dataset` — the loader object [ultralytics/engine/predictor.py:274-274]().
- `self.source_type` — the `SourceTypes` instance from `self.dataset.source_type` [ultralytics/engine/predictor.py:275-275]().

**Diagram: Data flow from source to inference loop**

```mermaid
sequenceDiagram
    participant U as "User / CLI"
    participant P as "BasePredictor"
    participant BS as "build.py: load_inference_source"
    participant CS as "build.py: check_source"
    participant L as "Loader (one of five)"
    participant ST as "SourceTypes"

    U->>P: "stream_inference(source)"
    P->>BS: "load_inference_source(source, batch, vid_stride, buffer, channels)"
    BS->>CS: "check_source(source)"
    CS-->>BS: "(source, stream, screenshot, from_img, in_memory, tensor)"
    BS->>L: "construct appropriate loader"
    BS->>ST: "SourceTypes(stream, screenshot, from_img, tensor)"
    BS->>L: "setattr(dataset, 'source_type', source_type)"
    BS-->>P: "dataset"
    P->>P: "self.source_type = dataset.source_type"
    loop "for batch in self.dataset"
        P->>L: "__next__()"
        L-->>P: "(paths, images, info)"
        P->>P: "preprocess → inference → postprocess"
    end
```

Sources: [ultralytics/engine/predictor.py:248-275](), [ultralytics/data/build.py:403-450]()

---

## Training DataLoader

### `InfiniteDataLoader`

Defined in [ultralytics/data/build.py:44-105]().

Extends `torch.utils.data.DataLoader`. The key modification is replacing `self.batch_sampler` with a `_RepeatSampler` instance [ultralytics/data/build.py:74-75](), which wraps the original batch sampler and yields from it forever.

A persistent `self.iterator` is created once and reused across epochs. `__iter__` yields exactly `len(self)` batches per epoch by calling `next(self.iterator)` that many times — so workers are never torn down and rebuilt between epochs [ultralytics/data/build.py:81-84]().

Sources: [ultralytics/data/build.py:44-105]()

---

### `_RepeatSampler`

Defined in [ultralytics/data/build.py:107-125]().

A minimal wrapper around any `torch.utils.data.Sampler`. Its `__iter__` runs `while True: yield from iter(self.sampler)` [ultralytics/data/build.py:123-124](), making `InfiniteDataLoader`'s persistent iterator never exhaust.

Sources: [ultralytics/data/build.py:107-125]()

---

### `ContiguousDistributedSampler`

Defined in [ultralytics/data/build.py:127-227]().

Used in place of `torch.utils.data.distributed.DistributedSampler` when `shuffle=False` in a DDP context. The standard PyTorch `DistributedSampler` distributes indices in round-robin. `ContiguousDistributedSampler` assigns **contiguous chunks of batches** instead [ultralytics/data/build.py:130-134]():

- GPU 0 → batches 0 … k-1
- GPU 1 → batches k … 2k-1

This preserves the ordering within `rect=True` datasets (where images are sorted by aspect ratio for minimal padding).

Sources: [ultralytics/data/build.py:127-227]()

---

### `build_dataloader`

Defined in [ultralytics/data/build.py:298-350]().

Factory function that constructs an `InfiniteDataLoader`. Key behaviors:

- **Worker count**: `nw = min(os.cpu_count() // max(nd, 1), workers)` — scales workers down on multi-GPU systems [ultralytics/data/build.py:329-329]().
- **Sampler selection**: Uses `DistributedSampler` for DDP with shuffle, `ContiguousDistributedSampler` for DDP without shuffle, or `None` for single-GPU [ultralytics/data/build.py:319-325]().

```mermaid
flowchart TD
    A["build_dataloader(dataset, batch, workers, shuffle, rank, drop_last, pin_memory)"]
    A --> B["compute nw = min(cpu_count // max(nd,1), workers)"]
    B --> C{"rank == -1?"}
    C -- "yes" --> D["sampler = None"]
    C -- "no" --> E{"shuffle?"}
    E -- "yes" --> F["DistributedSampler(dataset, shuffle=True)"]
    E -- "no" --> G["ContiguousDistributedSampler(dataset)"]
    D & F & G --> H["InfiniteDataLoader(\n  dataset, batch_size=batch,\n  num_workers=nw,\n  sampler=sampler,\n  collate_fn=dataset.collate_fn\n)"]
```

Sources: [ultralytics/data/build.py:298-350]()

---

# Page: Dataset Classes and Label Management

# Dataset Classes and Label Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build_reference.py](docs/build_reference.py)
- [docs/en/datasets/detect/index.md](docs/en/datasets/detect/index.md)
- [docs/en/datasets/index.md](docs/en/datasets/index.md)
- [docs/en/datasets/obb/index.md](docs/en/datasets/obb/index.md)
- [docs/en/datasets/pose/index.md](docs/en/datasets/pose/index.md)
- [docs/en/datasets/segment/index.md](docs/en/datasets/segment/index.md)
- [docs/en/reference/data/converter.md](docs/en/reference/data/converter.md)
- [ultralytics/data/augment.py](ultralytics/data/augment.py)
- [ultralytics/data/base.py](ultralytics/data/base.py)
- [ultralytics/data/converter.py](ultralytics/data/converter.py)
- [ultralytics/data/dataset.py](ultralytics/data/dataset.py)
- [ultralytics/data/utils.py](ultralytics/data/utils.py)
- [ultralytics/utils/instance.py](ultralytics/utils/instance.py)

</details>



This document covers the dataset class hierarchy, label file discovery, the `.cache` mechanism, image and label verification, and how task-specific dataset classes for detection, segmentation, pose estimation, OBB, and classification extend the base class. For inference-time data loading (streams, screenshots, tensors), see page [6.1]. For the augmentation transform pipeline, see page [6.3].

## Overview

The training data pipeline is built around two base classes: `BaseDataset` (in `ultralytics/data/base.py`) provides image file discovery, RAM/disk caching, and rectangular batch support; `YOLODataset` (in `ultralytics/data/dataset.py`) extends it to parse YOLO-format label files, verify image-label pairs, and build a `.cache` file to speed up subsequent runs. A single `YOLODataset` instance covers detection, segmentation, pose, and OBB tasks controlled by constructor flags. Image classification is handled separately by `ClassificationDataset`.

## Dataset Class Architecture

The dataset system uses inheritance to share common functionality while allowing task-specific customization:

```mermaid
graph TB
    subgraph "PyTorch Integration"
        ["torch.utils.data.Dataset"]
    end
    
    subgraph "Base Dataset Layer"
        BaseDataset["BaseDataset"]
        BaseDataset_attrs["<b>Attributes:</b><br/>- img_path: str<br/>- imgsz: int<br/>- cache: str<br/>- im_files: list<br/>- labels: list<br/>- ims: list (cached)<br/>- transforms: Compose"]
        BaseDataset_methods["<b>Key Methods:</b><br/>+ get_img_files()<br/>+ load_image()<br/>+ cache_images()<br/>+ check_cache_ram()<br/>+ check_cache_disk()<br/>+ set_rectangle()"]
    end
    
    subgraph "Task-Specific Datasets"
        YOLODataset["YOLODataset"]
        YOLODataset_attrs["<b>Attributes:</b><br/>- use_segments: bool<br/>- use_keypoints: bool<br/>- use_obb: bool<br/>- data: dict"]
        YOLODataset_methods["<b>Key Methods:</b><br/>+ cache_labels()<br/>+ get_labels()<br/>+ build_transforms()<br/>+ update_labels_info()<br/>+ collate_fn()"]
        
        ClassificationDataset["ClassificationDataset"]
        ClassificationDataset_attrs["<b>Attributes:</b><br/>- samples: list<br/>- torch_transforms: Compose"]
        ClassificationDataset_methods["<b>Key Methods:</b><br/>+ __getitem__()<br/>+ __len__()"]
    end
    
    ["torch.utils.data.Dataset"] --> BaseDataset
    BaseDataset --> BaseDataset_attrs
    BaseDataset --> BaseDataset_methods
    
    BaseDataset --> YOLODataset
    YOLODataset --> YOLODataset_attrs
    YOLODataset --> YOLODataset_methods
    
    ["torch.utils.data.Dataset"] --> ClassificationDataset
    ClassificationDataset --> ClassificationDataset_attrs
    ClassificationDataset --> ClassificationDataset_methods
```

**Sources:** [ultralytics/data/base.py:23-70](), [ultralytics/data/dataset.py:55-85](), [ultralytics/data/dataset.py:321-344]()

### BaseDataset Class

The `BaseDataset` class provides core image loading and caching functionality shared across all dataset types:

| Attribute | Type | Description |
|-----------|------|-------------|
| `img_path` | `str \| list[str]` | Path to image directory or list of image paths [ultralytics/data/base.py:30]() |
| `imgsz` | `int` | Target image size for resizing (default: 640) [ultralytics/data/base.py:31]() |
| `cache` | `bool \| str` | Caching mode: `False`, `True`, `"ram"`, or `"disk"` [ultralytics/data/base.py:52]() |
| `augment` | `bool` | Whether to apply data augmentation [ultralytics/data/base.py:32]() |
| `im_files` | `list[str]` | List of image file paths [ultralytics/data/base.py:39]() |
| `labels` | `list[dict]` | List of label dictionaries [ultralytics/data/base.py:40]() |
| `ims` | `list` | Cached images (when `cache="ram"`) [ultralytics/data/base.py:48]() |
| `im_hw0` | `list` | Original image dimensions `(h, w)` [ultralytics/data/base.py:49]() |
| `im_hw` | `list` | Resized image dimensions `(h, w)` [ultralytics/data/base.py:50]() |
| `npy_files` | `list[Path]` | Paths to `.npy` cache files [ultralytics/data/base.py:51]() |
| `transforms` | `callable` | Image transformation pipeline [ultralytics/data/base.py:53]() |

**Key Methods:**

- **`get_img_files(img_path)`**: Scans directories or reads image lists from text files, filtering by supported formats `IMG_FORMATS` [ultralytics/data/base.py:150-184]().
- **`load_image(i)`**: Loads image from cache (RAM/disk) or reads from file using `cv2.imread` or a custom `imread` patch [ultralytics/data/base.py:186-217]().
- **`cache_images()`**: Pre-loads all images into RAM or disk cache during initialization [ultralytics/data/base.py:218-258]().
- **`check_cache_ram()`**: Validates available RAM against dataset size requirements using file sampling [ultralytics/data/base.py:281-301]().
- **`check_cache_disk()`**: Validates available disk space for `.npy` cache files [ultralytics/data/base.py:260-279]().
- **`set_rectangle()`**: Computes batch shapes for rectangular training to minimize padding [ultralytics/data/base.py:303-320]().

**Sources:** [ultralytics/data/base.py:23-320]()

### YOLODataset Class

The `YOLODataset` class extends `BaseDataset` to support object detection, segmentation, pose estimation, and OBB tasks:

```python
# Initialization determines task type [ultralytics/data/dataset.py:96-98]
self.use_segments = task == "segment"      # Segmentation masks
self.use_keypoints = task == "pose"        # Pose keypoints
self.use_obb = task == "obb"               # Oriented bounding boxes
```

**Label Cache Format:**

Labels are cached in a `.cache` file with the following structure:

```python
{
    "version": "1.0.4",                    # DATASET_CACHE_VERSION [ultralytics/data/dataset.py:52]
    "hash": "abc123...",                   # Hash of image and label files [ultralytics/data/dataset.py:164]
    "results": (nf, nm, ne, nc, total),   # Found, missing, empty, corrupt, total [ultralytics/data/dataset.py:143]
    "msgs": ["warning1", "warning2"],      # Validation warnings [ultralytics/data/dataset.py:144]
    "labels": [                            # Per-image label data [ultralytics/data/dataset.py:115]
        {
            "im_file": "path/to/image.jpg",
            "shape": (height, width),
            "cls": np.ndarray,             # Class indices
            "bboxes": np.ndarray,          # Bounding boxes
            "segments": list,              # Polygon segments (optional)
            "keypoints": np.ndarray,       # Keypoints (optional)
            "normalized": True,            # Coordinates normalized to [0, 1]
            "bbox_format": "xywh"          # Box format
        },
        ...
    ]
}
```

**Sources:** [ultralytics/data/dataset.py:55-188](), [ultralytics/data/dataset.py:52]()

## Dataset Caching Strategies

The caching system trades memory/disk space for faster data loading during training:

```mermaid
graph TB
    subgraph "Initialization"
        Init["BaseDataset.__init__"]
        CacheParam["cache parameter:<br/>False, True, 'ram', 'disk'"]
    end
    
    subgraph "Cache Decision Flow"
        CheckType{"cache type?"}
        CheckRAM["check_cache_ram()<br/>Compare dataset size<br/>vs available RAM"]
        CheckDisk["check_cache_disk()<br/>Compare .npy size<br/>vs available disk"]
        CacheRAM["cache_images()<br/>Load all to self.ims"]
        CacheDisk["cache_images()<br/>Save .npy files"]
        NoCache["No caching<br/>Load on-demand"]
    end
    
    subgraph "Image Loading"
        LoadImage["load_image(i)"]
        FromRAM["Return self.ims[i]"]
        FromDisk["Load .npy file<br/>cv2.imread fallback"]
        FromFile["cv2.imread()<br/>or imread()"]
    end
    
    Init --> CacheParam
    CacheParam --> CheckType
    
    CheckType -->|"'ram' or True"| CheckRAM
    CheckType -->|"'disk'"| CheckDisk
    CheckType -->|"False or None"| NoCache
    
    CheckRAM -->|"RAM sufficient"| CacheRAM
    CheckRAM -->|"RAM insufficient"| NoCache
    
    CheckDisk -->|"Disk sufficient"| CacheDisk
    CheckDisk -->|"Disk insufficient"| NoCache
    
    CacheRAM --> LoadImage
    CacheDisk --> LoadImage
    NoCache --> LoadImage
    
    LoadImage -->|"cache='ram'"| FromRAM
    LoadImage -->|"cache='disk'"| FromDisk
    LoadImage -->|"cache=False"| FromFile
```

**Sources:** [ultralytics/data/base.py:133-146]()

### Cache Mode Comparison

| Mode | Speed | Memory | Disk | Use Case |
|------|-------|--------|------|----------|
| `cache=False` | Baseline | Minimal | None | Large datasets, limited resources [ultralytics/data/base.py:136]() |
| `cache="ram"` | ~3-5x faster | High | None | Small-medium datasets, ample RAM [ultralytics/data/base.py:137]() |
| `cache="disk"` | ~2-3x faster | Minimal | High | Medium-large datasets, fast SSD [ultralytics/data/base.py:144]() |

**Implementation Details:**

1. **RAM Caching** [ultralytics/data/base.py:218-239]():
   - Pre-loads all images during initialization into the `self.ims` list.
   - Falls back to no caching if `check_cache_ram()` detects insufficient memory [ultralytics/data/base.py:137-143]().

2. **Disk Caching** [ultralytics/data/base.py:241-258]():
   - Saves images as `.npy` files alongside originals for faster reading than raw image decoding.
   - Validates available space via `check_cache_disk()` [ultralytics/data/base.py:260-279]().

**Sources:** [ultralytics/data/base.py:133-301]()

## Label Loading and Verification

The label loading process ensures data integrity before training through a robust verification pipeline:

```mermaid
graph TB
    subgraph "Label Cache Flow"
        GetLabels["YOLODataset.get_labels"]
        CheckCache{"Cache file<br/>exists?"}
        LoadCache["load_dataset_cache_file()"]
        ValidateCache{"version match?<br/>hash match?"}
        CacheLabels["cache_labels()"]
    end
    
    subgraph "Label Caching Process"
        ThreadPool["ThreadPool(NUM_THREADS)"]
        VerifyFunc["verify_image_label()"]
        
        subgraph "Per-Image Verification"
            CheckImage["verify_image()<br/>- Check file exists<br/>- PIL.Image.verify()<br/>- Check size > 9px"]
            CheckLabel["Load label file<br/>- Parse YOLO format<br/>- Validate coordinates<br/>- Check class indices"]
            CheckSegments["Process segments<br/>- Resample points<br/>- Merge multi-part"]
            CheckKeypoints["Validate keypoints<br/>- Check kpt_shape<br/>- Verify dimensions"]
        end
        
        Results["Collect results:<br/>- nf: found<br/>- nm: missing<br/>- ne: empty<br/>- nc: corrupt"]
        SaveCache["save_dataset_cache_file()"]
    end
    
    subgraph "Label Structure"
        LabelDict["Label Dictionary<br/>{<br/>  'im_file': str,<br/>  'shape': tuple,<br/>  'cls': ndarray,<br/>  'bboxes': ndarray,<br/>  'segments': list,<br/>  'keypoints': ndarray,<br/>  'normalized': True,<br/>  'bbox_format': 'xywh'<br/>}"]
    end
    
    GetLabels --> CheckCache
    CheckCache -->|"Yes"| LoadCache
    CheckCache -->|"No"| CacheLabels
    LoadCache --> ValidateCache
    ValidateCache -->|"Valid"| LabelDict
    ValidateCache -->|"Invalid"| CacheLabels
    
    CacheLabels --> ThreadPool
    ThreadPool --> VerifyFunc
    VerifyFunc --> CheckImage
    CheckImage --> CheckLabel
    CheckLabel --> CheckSegments
    CheckLabel --> CheckKeypoints
    CheckSegments --> Results
    CheckKeypoints --> Results
    Results --> SaveCache
    SaveCache --> LabelDict
```

**Sources:** [ultralytics/data/dataset.py:102-147](), [ultralytics/data/dataset.py:180-188](), [ultralytics/data/utils.py:45-49]()

### Label File Format (YOLO Format)

Each image `image.jpg` has a corresponding label file `image.txt` with one line per object:

- **Detection**: `<class-index> <x_center> <y_center> <width> <height>` (normalized 0-1) [docs/en/datasets/detect/index.md:45]().
- **Segmentation**: `<class-index> <x1> <y1> <x2> <y2> ... <xn> <yn>` (normalized polygon coordinates) [docs/en/datasets/segment/index.md:27]().
- **Pose**: `<class-index> <x> <y> <w> <h> <px1> <py1> <v1> ...` (includes optional visibility `v`) [docs/en/datasets/pose/index.md:35]().
- **OBB**: `<class-index> <x1> <y1> <x2> <y2> <x3> <y3> <x4> <y4>` (four corner points, normalized) [docs/en/datasets/obb/index.md:19]().

**Validation Checks** (`verify_image_label` and `verify_image` in `ultralytics/data/utils.py`):

| Check | Description | Action on Failure |
|-------|-------------|-------------------|
| Image readable | Valid format, decodable via `PIL.Image.open` and `im.verify()` [ultralytics/data/utils.py:45]() | Skip image, increment `nc` |
| Image size | Must be > 9x9 pixels [ultralytics/data/utils.py:45]() | Skip image, increment `nc` |
| Label exists | `.txt` file present [ultralytics/data/dataset.py:155]() | Add as background, increment `nm` |
| Keypoint count | Verified against skeletal structure [docs/en/datasets/pose/index.md:76]() | Raise `ValueError` |

### Task-Specific Label Management

A single `YOLODataset` instance handles multiple YOLO tasks. The task flag set at construction time controls which fields are parsed and stored:

| Task | Flag | Label storage fields |
|------|------|-------------------|
| Detection | `task="detect"` | `cls`, `bboxes` [ultralytics/data/dataset.py:99]() |
| Segmentation | `task="segment"` | `cls`, `bboxes`, `segments` [ultralytics/data/dataset.py:96]() |
| Pose | `task="pose"` | `cls`, `bboxes`, `keypoints` [ultralytics/data/dataset.py:97]() |
| OBB | `task="obb"` | `cls`, `bboxes` (stored as corner points) [ultralytics/data/dataset.py:98]() |

The `update_labels_info()` method unifies these into an `Instances` object which handles coordinate conversions and task-specific attribute access [ultralytics/data/dataset.py:253-293]().

**Sources:** [ultralytics/data/dataset.py:86-100](), [ultralytics/data/dataset.py:102-147](), [ultralytics/data/dataset.py:253-293]()

## ClassificationDataset

`ClassificationDataset` handles image classification tasks by scanning directory structures where folder names represent class labels [ultralytics/data/dataset.py:321-344]().

- **Label Source**: Derived from the directory hierarchy rather than separate `.txt` files [ultralytics/data/dataset.py:359]().
- **Transforms**: Uses `classify_transforms` and `classify_augmentations` instead of the standard detection transforms [ultralytics/data/dataset.py:369-372]().
- **Caching**: Does not use the `.cache` mechanism used by `YOLODataset`.

**Sources:** [ultralytics/data/dataset.py:321-402]()

## Performance Utilities

The dataset system includes tools to ensure optimal training performance:

- **`check_file_speeds`**: Samples files from the dataset to measure "ping" (stat call) and read speeds. It warns the user if access is slow (e.g., when using remote/mounted storage) [ultralytics/data/utils.py:100-176]().
- **`get_hash`**: Generates a SHA-256 hash of all file paths and sizes to detect if the dataset has changed, triggering a re-cache of labels [ultralytics/data/utils.py:178-188]().

**Sources:** [ultralytics/data/utils.py:100-188]()

---

# Page: Data Augmentation System

# Data Augmentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build_reference.py](docs/build_reference.py)
- [docs/en/guides/yolo-data-augmentation.md](docs/en/guides/yolo-data-augmentation.md)
- [docs/en/help/FAQ.md](docs/en/help/FAQ.md)
- [docs/en/integrations/albumentations.md](docs/en/integrations/albumentations.md)
- [docs/en/integrations/jupyterlab.md](docs/en/integrations/jupyterlab.md)
- [docs/en/reference/data/converter.md](docs/en/reference/data/converter.md)
- [docs/macros/augmentation-args.md](docs/macros/augmentation-args.md)
- [examples/YOLO-Series-ONNXRuntime-Rust/README.md](examples/YOLO-Series-ONNXRuntime-Rust/README.md)
- [ultralytics/data/augment.py](ultralytics/data/augment.py)
- [ultralytics/data/base.py](ultralytics/data/base.py)
- [ultralytics/data/converter.py](ultralytics/data/converter.py)
- [ultralytics/data/dataset.py](ultralytics/data/dataset.py)
- [ultralytics/data/utils.py](ultralytics/data/utils.py)
- [ultralytics/utils/instance.py](ultralytics/utils/instance.py)

</details>



## Overview

The Data Augmentation System implements a composable pipeline of image transformations that enhance training data diversity and improve model robustness. This system applies spatial, photometric, and mixing augmentations to images and their corresponding annotations (bounding boxes, segmentation masks, keypoints, and oriented bounding boxes) during training.

The system is primarily defined in `ultralytics/data/augment.py`, providing a flexible architecture where transforms can be chained together to process raw data into model-ready tensors.

**Sources:** [ultralytics/data/augment.py:1-50]()

## Architecture Overview

The augmentation system uses a pipeline pattern where transforms are composed into a sequence that processes each training sample. The system supports both independent transforms (applied to single images) and mix transforms (combining multiple images).

**Augmentation Pipeline Flow**

```mermaid
graph TB
    ["YOLODataset"] -- "build_transforms(hyp)" --> ["ComposePipeline"]
    
    subgraph "v8_transforms_Pipeline"
        ["ComposePipeline"] --> ["Mosaic/CutMix"]
        ["Mosaic/CutMix"] --> ["CopyPaste"]
        ["CopyPaste"] --> ["RandomPerspective"]
        ["RandomPerspective"] --> ["MixUp"]
        ["MixUp"] --> ["Albumentations"]
        ["Albumentations"] --> ["RandomHSV"]
        ["RandomHSV"] --> ["RandomFlip"]
        ["RandomFlip"] --> ["Format"]
    end
    
    ["Format"] --> ["OutputLabelsDict"]
    
    ["MixLabelsList"] -- "via dataset.get_image_and_label()" --> ["Mosaic/CutMix"]
    ["MixLabelsList"] -- "via dataset.get_image_and_label()" --> ["MixUp"]
```

The pipeline applies transforms sequentially. Mix transforms (`Mosaic`, `MixUp`, `CopyPaste`) access additional samples from the dataset via `mix_labels`. The final `Format` transform converts data to tensor format.

**Sources:** [ultralytics/data/dataset.py:23-33](), [ultralytics/data/augment.py:139-295](), [ultralytics/data/augment.py:2048-2112]()

## Transform Class Hierarchy

The system is built on a class hierarchy that separates simple image-level transforms from complex multi-image mixing strategies.

**Transform Class Hierarchy**

```mermaid
graph TB
    ["BaseTransform"] -- "inherits" --> ["RandomPerspective"]
    ["BaseTransform"] -- "inherits" --> ["RandomHSV"]
    ["BaseTransform"] -- "inherits" --> ["RandomFlip"]
    ["BaseTransform"] -- "inherits" --> ["LetterBox"]
    ["BaseTransform"] -- "inherits" --> ["Albumentations"]
    ["BaseTransform"] -- "inherits" --> ["Format"]
    ["BaseTransform"] -- "inherits" --> ["RandomLoadText"]

    ["BaseTransform"] -- "inherits" --> ["BaseMixTransform"]
    ["BaseMixTransform"] -- "inherits" --> ["Mosaic"]
    ["BaseMixTransform"] -- "inherits" --> ["MixUp"]
    ["BaseMixTransform"] -- "inherits" --> ["CopyPaste"]
    ["BaseMixTransform"] -- "inherits" --> ["CutMix"]

    ["Compose"] -- "chains" --> ["BaseTransform"]
```

All transforms inherit from `BaseTransform`, which defines the interface for image, instance, and semantic transformations. Mix transforms additionally inherit from `BaseMixTransform` to access multiple dataset samples. `RandomLoadText` is used in open-vocabulary detection tasks.

**Sources:** [ultralytics/data/augment.py:28-137](), [ultralytics/data/augment.py:297-456](), [ultralytics/data/dataset.py:23-33]()

## Base Transform Classes

### BaseTransform

The base class for all transformations provides a common interface with extension points for different data types:

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `apply_image()` | Transform image data | labels dict | modified labels |
| `apply_instances()` | Transform object annotations | labels dict | modified labels |
| `apply_semantic()` | Transform semantic masks | labels dict | modified labels |
| `apply_depth()` | Transform depth maps | labels dict | modified labels |
| `__call__()` | Orchestrate all transforms | labels dict | transformed labels |

The `__call__()` method sequentially invokes the specific `apply_*` methods on the labels dictionary [ultralytics/data/augment.py:44-58]().

**Sources:** [ultralytics/data/augment.py:28-121]()

### Compose

The `Compose` class chains multiple transforms into a sequential pipeline [ultralytics/data/augment.py:123-143](). It supports list-like operations such as `append`, `insert`, and indexing to manage the transformation sequence dynamically [ultralytics/data/augment.py:174-216]().

**Sources:** [ultralytics/data/augment.py:123-295]()

## Mix Transformations

Mix transformations combine multiple images and their annotations to create composite training samples. These require access to the dataset to retrieve additional samples.

### BaseMixTransform

Base class for mix augmentations with probability-based application [ultralytics/data/augment.py:297-315]().

**BaseMixTransform Execution Flow**

```mermaid
graph LR
    ["InputLabels"] --> ["ProbCheck"]
    ["ProbCheck"] -- "Apply" --> ["GetIndexes"]
    ["GetIndexes"] --> ["GetSamples"]
    ["GetSamples"] --> ["PreTransform"]
    ["PreTransform"] --> ["MixLabelsUpdate"]
    ["MixLabelsUpdate"] --> ["MixTransformSubclass"]
    ["MixTransformSubclass"] --> ["Cleanup"]
    ["Cleanup"] --> ["OutputLabels"]
    ["ProbCheck"] -- "Skip" --> ["OutputLabels"]
```

**Sources:** [ultralytics/data/augment.py:297-456]()

### Mosaic Augmentation

Creates mosaics by combining 4 or 9 images into a single composite image [ultralytics/data/augment.py:458-482](). Supports 2x2 (`n=4`) and 3x3 (`n=9`) grids.

| Variant | Method | Grid Layout | Images Used |
|---------|--------|-------------|-------------|
| 4-image (default) | `_mosaic4()` | 2x2 square | 4 |
| 9-image | `_mosaic9()` | 3x3 square | 9 |

**Mosaic4 Process:**
1. Select random center point `(xc, yc)` within a specific range [ultralytics/data/augment.py:619-620]().
2. Place 4 images in quadrants around center [ultralytics/data/augment.py:633-652]().
3. Adjust bounding box coordinates by padding offsets [ultralytics/data/augment.py:654-659]().
4. Crop to final `imgsz` by removing borders [ultralytics/data/augment.py:663-667]().

**Sources:** [ultralytics/data/augment.py:458-778]()

### MixUp Augmentation

Blends two images using weighted alpha-beta mixing [ultralytics/data/augment.py:780-802](). The mixing ratio is sampled from a Beta distribution [ultralytics/data/augment.py:832-833]().

**Sources:** [ultralytics/data/augment.py:780-846]()

### CopyPaste Augmentation

Copies random instances (objects) from one image onto another [ultralytics/data/augment.py:848-870](). It uses Intersection over Area (IoA) to determine valid paste locations [ultralytics/data/augment.py:904-905]().

**Sources:** [ultralytics/data/augment.py:848-919]()

## Geometric Transformations

### RandomPerspective

Applies perspective transformation, rotation, translation, scaling, and shearing [ultralytics/data/augment.py:921-949]().

**RandomPerspective Transform Pipeline**

```mermaid
graph LR
    ["InputData"] --> ["BuildMatrix"]
    ["BuildMatrix"] --> ["WarpImage"]
    ["WarpImage"] --> ["TransformAnnotations"]
    ["TransformAnnotations"] --> ["ClipFilter"]
    ["ClipFilter"] --> ["OutputData"]
```

**Sources:** [ultralytics/data/augment.py:921-1101]()

### LetterBox

Resizes images to target size while maintaining aspect ratio, adding padding (letterboxing) [ultralytics/data/augment.py:1103-1126](). This is critical for maintaining spatial consistency during inference.

**Sources:** [ultralytics/data/augment.py:1103-1175]()

## Color Space Transformations

### RandomHSV

Randomly adjusts Hue, Saturation, and Value channels in HSV color space [ultralytics/data/augment.py:1177-1194](). It converts BGR to HSV, applies gains, and converts back [ultralytics/data/augment.py:1204-1215]().

**Sources:** [ultralytics/data/augment.py:1177-1215]()

### RandomFlip

Applies horizontal or vertical flipping based on probability [ultralytics/data/augment.py:1217-1237](). It updates both the image pixels and the coordinate systems of instances and keypoints [ultralytics/data/augment.py:1260-1288]().

**Sources:** [ultralytics/data/augment.py:1217-1319]()

## Format Transform

The `Format` transform performs final data preparation [ultralytics/data/augment.py:1689-1715](). It is responsible for producing the final training batches by:
- Normalizing pixel values to `[0, 1]` [ultralytics/data/augment.py:1754]().
- Transposing image from HWC to CHW format `(C, H, W)` [ultralytics/data/augment.py:1755]().
- Converting labels, bounding boxes, and keypoints into PyTorch tensors [ultralytics/data/augment.py:1764-1830]().

**Sources:** [ultralytics/data/augment.py:1689-1844]()

## Albumentations Integration

Wrapper for the `albumentations` library providing access to additional transforms like Blur, CLAHE, and MedianBlur [ultralytics/data/augment.py:1321-1345]().

**Sources:** [ultralytics/data/augment.py:1321-1421]()

## Transform Pipeline Configuration

### v8_transforms Function

The default augmentation pipeline for YOLO models is constructed in `v8_transforms` [ultralytics/data/augment.py:2048-2050]().

**Diagram: Default v8 Transform Pipeline**

```mermaid
graph TB
    ["Hyperparameters"] --> ["Mosaic"]
    ["Mosaic"] --> ["CopyPaste"]
    ["CopyPaste"] --> ["RandomPerspective"]
    ["RandomPerspective"] --> ["MixUp"]
    ["MixUp"] --> ["Albumentations"]
    ["Albumentations"] --> ["RandomHSV"]
    ["RandomHSV"] --> ["RandomFlip"]
    ["RandomFlip"] --> ["Format"]
    ["Format"] --> ["TrainingBatch"]
```

**Sources:** [ultralytics/data/augment.py:2048-2112]()

### Close Mosaic

During the final training epochs, mix augmentations are disabled to stabilize the model. `YOLODataset.close_mosaic()` sets mix probabilities (mosaic, mixup, copy_paste) to zero and rebuilds the transform pipeline [ultralytics/data/dataset.py:237-247]().

**Sources:** [ultralytics/data/dataset.py:237-247]()

## Classification Augmentations

Classification tasks use a separate set of transforms defined in `classify_transforms` (for validation) and `classify_augmentations` (for training) [ultralytics/data/augment.py:2114-2212](). Training augmentations include `RandomResizedCrop` and `HorizontalFlip` [ultralytics/data/augment.py:2172-2180]().

**Sources:** [ultralytics/data/augment.py:2114-2212]()

---

# Page: Dataset Formats and Conversion

# Dataset Formats and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build_reference.py](docs/build_reference.py)
- [docs/en/datasets/detect/brain-tumor.md](docs/en/datasets/detect/brain-tumor.md)
- [docs/en/datasets/detect/globalwheat2020.md](docs/en/datasets/detect/globalwheat2020.md)
- [docs/en/datasets/detect/roboflow-100.md](docs/en/datasets/detect/roboflow-100.md)
- [docs/en/datasets/detect/visdrone.md](docs/en/datasets/detect/visdrone.md)
- [docs/en/datasets/segment/carparts-seg.md](docs/en/datasets/segment/carparts-seg.md)
- [docs/en/datasets/segment/coco128-seg.md](docs/en/datasets/segment/coco128-seg.md)
- [docs/en/datasets/segment/crack-seg.md](docs/en/datasets/segment/crack-seg.md)
- [docs/en/datasets/segment/package-seg.md](docs/en/datasets/segment/package-seg.md)
- [docs/en/guides/coco-json-training.md](docs/en/guides/coco-json-training.md)
- [docs/en/guides/coco-to-yolo.md](docs/en/guides/coco-to-yolo.md)
- [docs/en/guides/data-collection-and-annotation.md](docs/en/guides/data-collection-and-annotation.md)
- [docs/en/guides/defining-project-goals.md](docs/en/guides/defining-project-goals.md)
- [docs/en/guides/preprocessing-annotated-data.md](docs/en/guides/preprocessing-annotated-data.md)
- [docs/en/guides/steps-of-a-cv-project.md](docs/en/guides/steps-of-a-cv-project.md)
- [docs/en/integrations/neural-magic.md](docs/en/integrations/neural-magic.md)
- [docs/en/integrations/roboflow.md](docs/en/integrations/roboflow.md)
- [docs/en/reference/data/converter.md](docs/en/reference/data/converter.md)
- [ultralytics/cfg/datasets/Argoverse.yaml](ultralytics/cfg/datasets/Argoverse.yaml)
- [ultralytics/cfg/datasets/GlobalWheat2020.yaml](ultralytics/cfg/datasets/GlobalWheat2020.yaml)
- [ultralytics/cfg/datasets/ImageNet.yaml](ultralytics/cfg/datasets/ImageNet.yaml)
- [ultralytics/cfg/datasets/Objects365.yaml](ultralytics/cfg/datasets/Objects365.yaml)
- [ultralytics/cfg/datasets/SKU-110K.yaml](ultralytics/cfg/datasets/SKU-110K.yaml)
- [ultralytics/cfg/datasets/VOC.yaml](ultralytics/cfg/datasets/VOC.yaml)
- [ultralytics/cfg/datasets/VisDrone.yaml](ultralytics/cfg/datasets/VisDrone.yaml)
- [ultralytics/cfg/datasets/coco-pose.yaml](ultralytics/cfg/datasets/coco-pose.yaml)
- [ultralytics/cfg/datasets/coco.yaml](ultralytics/cfg/datasets/coco.yaml)
- [ultralytics/cfg/datasets/lvis.yaml](ultralytics/cfg/datasets/lvis.yaml)
- [ultralytics/cfg/datasets/open-images-v7.yaml](ultralytics/cfg/datasets/open-images-v7.yaml)
- [ultralytics/cfg/datasets/xView.yaml](ultralytics/cfg/datasets/xView.yaml)
- [ultralytics/data/augment.py](ultralytics/data/augment.py)
- [ultralytics/data/base.py](ultralytics/data/base.py)
- [ultralytics/data/converter.py](ultralytics/data/converter.py)
- [ultralytics/data/dataset.py](ultralytics/data/dataset.py)
- [ultralytics/data/utils.py](ultralytics/data/utils.py)
- [ultralytics/utils/instance.py](ultralytics/utils/instance.py)

</details>



This page documents the dataset label formats that Ultralytics YOLO understands natively, the structure of dataset YAML configuration files, and the conversion utilities in `ultralytics/data/converter.py` that transform external formats (COCO, DOTA, binary masks, NDJSON) into the native YOLO format.

For information on how datasets are loaded at runtime and how label files are discovered and cached, see [Dataset Classes and Label Management](6.2). For information on the augmentation pipeline that operates on loaded data, see [Data Augmentation System](6.3).

---

## Supported Label Formats

All YOLO tasks share the same file-per-image convention. For each image file, a corresponding `.txt` label file must exist in a parallel `labels/` directory. If an image has no annotations, the `.txt` file is omitted. Coordinates are always **normalized** to `[0, 1]` relative to image width/height.

### Format Summary by Task

| Task | Label row format | Key fields |
|---|---|---|
| Detection | `cls cx cy w h` | Axis-aligned bounding box center + size |
| Segmentation | `cls x1 y1 x2 y2 … xn yn` | Polygon vertices (≥ 3 points) |
| Pose | `cls cx cy w h px1 py1 [v1] … pxn pyn [vn]` | Box + keypoints with optional visibility |
| OBB | `cls x1 y1 x2 y2 x3 y3 x4 y4` | Four corner points of rotated box |

### Detection Format
[ultralytics/data/dataset.py:55-83]()
```
<class_index> <x_center> <y_center> <width> <height>
```
- Class indices are zero-based integers.
- Box coordinates are normalized to image dimensions.

### Segmentation Format
[ultralytics/data/dataset.py:96-96]()
```
<class_index> <x1> <y1> <x2> <y2> ... <xn> <yn>
```
- Each row is one object instance.
- Row length varies; segments do not need to be the same size.
- Minimum of 3 `(x, y)` pairs required.

### Pose Format
[ultralytics/data/dataset.py:97-97]()
- **2D keypoints**: `<class-index> <x> <y> <width> <height> <px1> <py1> ... <pxn> <pyn>`
- **3D keypoints**: `<class-index> <x> <y> <width> <height> <px1> <py1> <v1> ... <pxn> <pyn> <vn>`
- Visibility values: `0` = not labeled, `1` = labeled but occluded, `2` = labeled and visible.

### Oriented Bounding Box (OBB) Format
[ultralytics/data/dataset.py:98-98]()
```
<class_index> <x1> <y1> <x2> <y2> <x3> <y3> <x4> <y4>
```
The four corner points are listed in clockwise order starting from the top-left. Internally the model processes boxes in `xywhr` format (center, width, height, rotation angle).

**Sources:** [ultralytics/data/dataset.py:55-100](), [ultralytics/utils/instance.py:36-181]()

---

## NDJSON Format

NDJSON (Newline Delimited JSON) is an alternative single-file dataset format supported by `convert_ndjson_to_yolo`. Each line is a self-contained JSON object.

**File structure:**
[ultralytics/data/converter.py:751-808]()
| Line | Content |
|---|---|
| Line 1 | Dataset metadata record: `task`, `class_names`, `kpt_shape` (pose), etc. |
| Lines 2–N | One image record per line: `file`, `url`, `split`, `annotations` |

**Annotation key by task:**
[ultralytics/data/converter.py:860-948]()
| Task | `annotations` key | Row format |
|---|---|---|
| detect | `"boxes"` | `[cls, cx, cy, w, h]` |
| segment | `"segments"` | `[cls, x1, y1, x2, y2, ...]` |
| pose | `"pose"` | `[cls, cx, cy, w, h, x1, y1, v1, ...]` |
| obb | `"obb"` | `[cls, x1, y1, x2, y2, x3, y3, x4, y4]` |
| classify | `"classification"` | `[cls]` |

The `convert_ndjson_to_yolo` function handles image downloading with retry logic and uses SHA-256 content hashing to skip re-conversion [ultralytics/data/converter.py:751-808]().

**Sources:** [ultralytics/data/converter.py:751-948]()

---

## Dataset YAML Configuration

Every YOLO dataset is described by a YAML file referenced by the `data=` argument at training time.

### Common Fields
[docs/en/datasets/segment/carparts-seg.md:56-65]()
```yaml
path: /datasets/mydata      # dataset root dir
train: images/train         # relative path to train images
val:   images/val           # relative path to val images
names:                      # class name dict
  0: person
  1: bicycle
```

### Pose-Specific Fields
[ultralytics/cfg/datasets/coco-pose.yaml:12-20]()
```yaml
kpt_shape: [17, 3]          # [num_keypoints, dimensions]
flip_idx: [0, 2, 1, 4, 3]   # symmetric keypoint swap indices for horizontal flip
```

**Sources:** [docs/en/datasets/segment/carparts-seg.md:56-65](), [ultralytics/cfg/datasets/coco-pose.yaml:1-25]()

---

## Directory Structure Convention

**Directory Layout Diagram**

```mermaid
graph TD
    A["dataset_root/"] --> B["images/"]
    A --> C["labels/"]
    B --> D["train/"]
    B --> E["val/"]
    C --> G["train/"]
    C --> H["val/"]
    D --> J["img001.jpg"]
    G --> K["img001.txt"]
    J -. "mirrors path" .-> K
```

**Sources:** [ultralytics/data/utils.py:94-97]()

---

## Conversion Utilities

All converter functions live in `ultralytics/data/converter.py`.

### Function Overview

**Conversion Pipeline Diagram**

```mermaid
flowchart LR
    COCO["COCO JSON"] -->|"convert_coco()"| YOLO["YOLO *.txt"]
    DOTA["DOTA *.txt"] -->|"convert_dota_to_yolo_obb()"| OBB["YOLO OBB *.txt"]
    MASKS["Binary masks"] -->|"convert_segment_masks_to_yolo_seg()"| SEG["YOLO segment *.txt"]
    BBOX["YOLO boxes"] -->|"yolo_bbox2segment()"| SEG2["YOLO segment *.txt"]
    NDJSON["*.ndjson"] -->|"convert_ndjson_to_yolo()"| YAML2["data.yaml + structure"]
```

**Sources:** [ultralytics/data/converter.py:230-948]()

---

### `convert_coco`
[ultralytics/data/converter.py:232-258]()
Converts COCO JSON annotations to YOLO format.
- Converts `[x, y, w, h]` to normalized `[cx, cy, w, h]` [ultralytics/data/converter.py:304-306]().
- Maps 91-class COCO IDs to 80-class IDs using `coco91_to_coco80_class()` [ultralytics/data/converter.py:265-265]().
- Uses `merge_multi_segment` for disconnected polygons [ultralytics/data/converter.py:314-316]().

### `convert_dota_to_yolo_obb`
[ultralytics/data/converter.py:423-512]()
Converts DOTA `x1 y1 x2 y2 x3 y3 x4 y4` format to YOLO OBB.
- Normalizes coordinates by image dimensions [ultralytics/data/converter.py:491-492]().
- Uses a `class_mapping` dictionary for DOTA categories [ultralytics/data/converter.py:456-476]().

### `convert_segment_masks_to_yolo_seg`
[ultralytics/data/converter.py:348-420]()
Converts grayscale mask images to YOLO segmentation files.
- Uses `cv2.findContours` to extract polygons from pixel intensities [ultralytics/data/converter.py:392-393]().
- Each pixel value `i+1` corresponds to class `i` [ultralytics/data/converter.py:382-383]().

### `yolo_bbox2segment`
[ultralytics/data/converter.py:581-642]()
Programmatic entry for auto-annotation.
- Uses a SAM model to generate masks from bounding box prompts [ultralytics/data/converter.py:617-622]().
- Writes results to a `labels-segment/` directory [ultralytics/data/converter.py:633-636]().

**Sources:** [ultralytics/data/converter.py:230-642]()

---

## Platform URI Resolution

The system supports `ul://` URIs for datasets hosted on the Ultralytics Platform. These are resolved to signed URLs via the platform API.

### `resolve_platform_uri`
[ultralytics/data/utils.py:31-31]()
- **Format 1**: `ul://username/datasets/slug` -> Returns signed URL to NDJSON file.
- **Format 2**: `ul://username/project/model` -> Returns signed URL to `.pt` file.
- Requires an `ULTRALYTICS_API_KEY` for authentication.
- Implements exponential backoff for network retries via `smart_request`.

**Sources:** [ultralytics/data/utils.py:31-32](), [ultralytics/data/converter.py:751-808]()

---

## Code Entity Map

**Converter Function Interaction Diagram**

```mermaid
graph LR
    subgraph "ultralytics/data/converter.py"
        COCO_FUNC["convert_coco()"]
        NDJSON_FUNC["convert_ndjson_to_yolo()"]
        SAM_CONV["yolo_bbox2segment()"]
    end
    
    subgraph "ultralytics/data/utils.py"
        HASH_UTIL["get_hash()"]
        IMG2LBL["img2label_paths()"]
    end

    COCO_FUNC -->|"remaps classes"| HELP1["coco91_to_coco80_class()"]
    NDJSON_FUNC -->|"verifies images"| HASH_UTIL
    SAM_CONV -->|"locates labels"| IMG2LBL
    SAM_CONV -->|"prompts"| SAM_MODEL["ultralytics.models.sam.SAM"]
```

**Sources:** [ultralytics/data/converter.py:230-345](), [ultralytics/data/converter.py:581-642](), [ultralytics/data/converter.py:751-948](), [ultralytics/data/utils.py:94-180]()

---

## Auto-Annotation with SAM

The `auto_annotate` feature leverages pretrained detection models (YOLO11, YOLOv8, etc.) and segment models (SAM, SAM2) to generate segmentation masks from images automatically.

### `yolo_bbox2segment` logic
[ultralytics/data/converter.py:581-642]()
1. Loads a `YOLODataset` to retrieve existing detection labels [ultralytics/data/converter.py:598-599]().
2. Iterates through images and prompts a SAM model with existing boxes [ultralytics/data/converter.py:617-622]().
3. Saves output polygons in normalized YOLO format [ultralytics/data/converter.py:633-636]().

**Sources:** [ultralytics/data/converter.py:581-642](), [ultralytics/data/dataset.py:87-100]()

---

# Page: Solutions and Applications

# Solutions and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/analytics.md](docs/en/guides/analytics.md)
- [docs/en/guides/parking-management.md](docs/en/guides/parking-management.md)
- [docs/en/guides/streamlit-live-inference.md](docs/en/guides/streamlit-live-inference.md)
- [tests/test_solutions.py](tests/test_solutions.py)
- [ultralytics/solutions/ai_gym.py](ultralytics/solutions/ai_gym.py)
- [ultralytics/solutions/analytics.py](ultralytics/solutions/analytics.py)
- [ultralytics/solutions/distance_calculation.py](ultralytics/solutions/distance_calculation.py)
- [ultralytics/solutions/heatmap.py](ultralytics/solutions/heatmap.py)
- [ultralytics/solutions/object_counter.py](ultralytics/solutions/object_counter.py)
- [ultralytics/solutions/parking_management.py](ultralytics/solutions/parking_management.py)
- [ultralytics/solutions/solutions.py](ultralytics/solutions/solutions.py)
- [ultralytics/solutions/speed_estimation.py](ultralytics/solutions/speed_estimation.py)
- [ultralytics/solutions/streamlit_inference.py](ultralytics/solutions/streamlit_inference.py)

</details>



This page provides an overview of the **Ultralytics Solutions** system — a collection of pre-built computer vision applications built on top of YOLO detection and tracking. Each solution extends a shared `BaseSolution` framework that handles model inference, object tracking, region management, and result visualization.

Detailed coverage is in the child pages:
- [Solutions Framework Architecture](#7.1): Documenting `BaseSolution`, `SolutionAnnotator`, `SolutionResults`, and `SolutionConfig`.
- [Computer Vision Solutions](#7.2): Detailed interfaces for `ObjectCounter`, `Heatmap`, `SpeedEstimation`, `DistanceCalculation`, `QueueManagement`, `AIGym`, `ParkingManagement`, `Analytics`, and other specialized classes.
- [Example Applications and Tutorials](#7.3): Jupyter notebook demonstrations, standalone Python scripts, and C++ inference examples.

For information about the core YOLO prediction pipeline, see [Inference and Prediction](#5). For model export options, see [Deployment and Distribution](#8).

## Solutions Architecture Overview

The Solutions system provides a modular framework for building specialized computer vision applications. All solutions inherit from `BaseSolution`, which integrates YOLO model inference, object tracking, region management, and output visualization into a unified interface.

### System Hierarchy and Code Mapping
The following diagram maps high-level solution concepts to their corresponding classes and modules within the `ultralytics/solutions` directory.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["yolo solutions <mode>"]
        Streamlit["Inference (streamlit_inference.py)"]
    end

    subgraph "Solutions Framework (solutions.py)"
        BaseSolution["BaseSolution Class"]
        SAnnotator["SolutionAnnotator Class"]
        SResults["SolutionResults Dataclass"]
        SConfig["SolutionConfig Class"]
    end

    subgraph "Concrete Solutions"
        OC["ObjectCounter (object_counter.py)"]
        HM["Heatmap (heatmap.py)"]
        Gym["AIGym (ai_gym.py)"]
        PM["ParkingManagement (parking_management.py)"]
        AN["Analytics (analytics.py)"]
        SE["SpeedEstimator (speed_estimation.py)"]
    end

    subgraph "Core YOLO Engine"
        YOLO["YOLO (engine/model.py)"]
        Track["model.track()"]
    end

    CLI --> OC
    CLI --> HM
    Streamlit --> YOLO
    OC --"inherits"--> BaseSolution
    HM --"inherits"--> OC
    Gym --"inherits"--> BaseSolution
    PM --"inherits"--> BaseSolution
    SE --"inherits"--> BaseSolution
    AN --"inherits"--> BaseSolution
    
    BaseSolution --"uses"--> YOLO
    BaseSolution --"uses"--> SAnnotator
    BaseSolution --"uses"--> SConfig
    BaseSolution --"produces"--> SResults
    YOLO --"calls"--> Track
```
**Diagram: Solutions System Architecture**

Sources: [ultralytics/solutions/solutions.py:21-73](), [ultralytics/solutions/object_counter.py:12-38](), [ultralytics/solutions/heatmap.py:15-36](), [ultralytics/solutions/ai_gym.py:9-31](), [ultralytics/solutions/analytics.py:15-48](), [ultralytics/solutions/speed_estimation.py:11-41]()

## Core Framework Components

### BaseSolution Class
The `BaseSolution` class provides the foundation for all solution implementations. It handles model loading, object tracking, region initialization, and output display [ultralytics/solutions/solutions.py:21-73]().

**Key Responsibilities:**
- **Model Management**: Loads and configures YOLO models via the `YOLO` class, defaulting to `yolo26n.pt` if not specified [ultralytics/solutions/solutions.py:108-111]().
- **Object Tracking**: Extracts and maintains tracking data using `model.track()` within the `extract_tracks` method [ultralytics/solutions/solutions.py:156-181]().
- **Region Management**: Initializes and manages polygonal or linear regions of interest using `shapely` geometries for spatial operations [ultralytics/solutions/solutions.py:84-92]().
- **Configuration**: Uses `SolutionConfig` to merge default settings with user-provided arguments [ultralytics/solutions/solutions.py:82-82]().

Sources: [ultralytics/solutions/solutions.py:21-259](), [ultralytics/solutions/config.py:1-20]()

### SolutionAnnotator and Results
- **SolutionAnnotator**: Extends the base `Annotator` with specialized visualization methods like `draw_region`, `plot_angle_and_count_and_stage`, and `estimate_pose_angle` [ultralytics/solutions/solutions.py:261-648](), [ultralytics/solutions/ai_gym.py:77-105]().
- **SolutionResults**: A dataclass providing a standardized output format containing the annotated image (`plot_im`) and solution-specific metrics like `in_count`, `out_count`, `workout_count`, or `total_tracks` [ultralytics/solutions/solutions.py:651-670]().

## Data Flow Through Solutions

The diagram below illustrates the lifecycle of a single frame as it passes through the solution pipeline, from raw input to annotated result.

```mermaid
sequenceDiagram
    participant Frame as "Input Frame (im0)"
    participant Base as "BaseSolution.extract_tracks()"
    participant YOLO as "YOLO.track()"
    participant Logic as "Solution Logic (e.g. ObjectCounter.process())"
    participant Ann as "SolutionAnnotator"
    participant Res as "SolutionResults"

    Frame->>Base: Pass im0
    Base->>YOLO: model.track(im0, persist=True)
    YOLO-->>Base: Return Results Object
    Base->>Base: extract boxes, track_ids, clss
    Base->>Logic: Update counters/states
    Logic->>Ann: Draw annotations (boxes, regions, text)
    Ann-->>Logic: Return annotated frame
    Logic->>Res: Wrap plot_im + metrics
    Res-->>Frame: Final Output
```
**Diagram: Data Flow and Sequence**

Sources: [ultralytics/solutions/solutions.py:156-181](), [ultralytics/solutions/object_counter.py:137-160](), [ultralytics/solutions/heatmap.py:77-128]()

## Built-in Solutions

### ObjectCounter
Counts objects entering and exiting a defined region. It supports linear counting (crossing a line) and polygonal region counting with directional logic [ultralytics/solutions/object_counter.py:12-38]().
- **Algorithm**: Uses `shapely` to check for intersections between object trajectories and defined regions [ultralytics/solutions/object_counter.py:81-115]().
- **Directional Logic**: Determines inward/outward movement based on coordinate comparisons and track history windows [ultralytics/solutions/object_counter.py:84-125]().

### Heatmap
Generates cumulative heatmaps visualizing object movement density. It extends `ObjectCounter` to add intensity accumulation and colormap overlays [ultralytics/solutions/heatmap.py:15-36]().
- **Algorithm**: Updates a persistent heatmap array using vectorized NumPy operations within a radius of tracked objects [ultralytics/solutions/heatmap.py:54-75]().

### SpeedEstimation
Estimates the speed of tracked objects in real-time video streams [ultralytics/solutions/speed_estimation.py:11-41]().
- **Algorithm**: Calculates speed based on pixel displacement over a history of frames, converted to real-world units (km/h) using a `meter_per_pixel` scale factor and video `fps` [ultralytics/solutions/speed_estimation.py:101-111]().

### AIGym
Monitors workout exercises by tracking pose keypoints and counting repetitions based on joint angles [ultralytics/solutions/ai_gym.py:9-31]().
- **Algorithm**: Calculates the angle between three specified keypoints using `annotator.estimate_pose_angle` and compares them against `up_angle` and `down_angle` thresholds to iterate repetition counts [ultralytics/solutions/ai_gym.py:78-97]().

### Analytics
Provides visual data representation through charts like line, bar, pie, and area plots based on tracking data [ultralytics/solutions/analytics.py:15-48]().
- **Implementation**: Uses `matplotlib` to render graphs which are then merged into the video frames using `cv2.addWeighted` or direct canvas plotting [ultralytics/solutions/analytics.py:55-94](), [ultralytics/solutions/analytics.py:114-136]().

### ParkingManagement
Manages parking occupancy by monitoring user-defined parking zones [ultralytics/solutions/parking_management.py:16-49]().
- **Selection Tool**: Includes `ParkingPtsSelection`, a Tkinter-based UI for defining parking slot coordinates on a reference image and saving them to JSON [ultralytics/solutions/parking_management.py:51-101]().

### Streamlit Inference
Provides a web-based interface for performing real-time object detection, segmentation, and pose estimation [ultralytics/solutions/streamlit_inference.py:18-53]().
- **Interface**: Uses the `streamlit` library to build a dashboard for uploading videos, selecting models, and adjusting confidence/IoU thresholds [ultralytics/solutions/streamlit_inference.py:84-125]().

## Testing and Examples
The solutions system is validated through a comprehensive test suite in `tests/test_solutions.py` which parametrizes various solutions including `ObjectCounter`, `Heatmap`, `SpeedEstimator`, `QueueManager`, `Analytics`, `AIGym`, and `ParkingManagement` [tests/test_solutions.py:46-178]().

Example applications and tutorials cover:
- **Jupyter Notebooks**: Interactive demonstrations for object counting, heatmaps, and tracking.
- **Python Scripts**: Standalone implementations for specific use cases like parking management and workout monitoring.

Sources: [tests/test_solutions.py:1-208](), [ultralytics/solutions/solutions.py:1-670](), [docs/en/guides/parking-management.md:38-111](), [docs/en/guides/analytics.md:36-104]()

---

# Page: Solutions Framework Architecture

# Solutions Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/region-counting.md](docs/en/guides/region-counting.md)
- [docs/en/guides/security-alarm-system.md](docs/en/guides/security-alarm-system.md)
- [docs/en/guides/similarity-search.md](docs/en/guides/similarity-search.md)
- [docs/en/reference/solutions/similarity_search.md](docs/en/reference/solutions/similarity_search.md)
- [docs/en/solutions/index.md](docs/en/solutions/index.md)
- [docs/en/usage/simple-utilities.md](docs/en/usage/simple-utilities.md)
- [docs/macros/sam-auto-annotate.md](docs/macros/sam-auto-annotate.md)
- [docs/macros/solutions-args.md](docs/macros/solutions-args.md)
- [docs/macros/visualization-args.md](docs/macros/visualization-args.md)
- [tests/test_solutions.py](tests/test_solutions.py)
- [ultralytics/solutions/__init__.py](ultralytics/solutions/__init__.py)
- [ultralytics/solutions/ai_gym.py](ultralytics/solutions/ai_gym.py)
- [ultralytics/solutions/config.py](ultralytics/solutions/config.py)
- [ultralytics/solutions/distance_calculation.py](ultralytics/solutions/distance_calculation.py)
- [ultralytics/solutions/heatmap.py](ultralytics/solutions/heatmap.py)
- [ultralytics/solutions/object_counter.py](ultralytics/solutions/object_counter.py)
- [ultralytics/solutions/object_cropper.py](ultralytics/solutions/object_cropper.py)
- [ultralytics/solutions/security_alarm.py](ultralytics/solutions/security_alarm.py)
- [ultralytics/solutions/similarity_search.py](ultralytics/solutions/similarity_search.py)
- [ultralytics/solutions/solutions.py](ultralytics/solutions/solutions.py)
- [ultralytics/solutions/speed_estimation.py](ultralytics/solutions/speed_estimation.py)

</details>



This page documents the shared infrastructure in `ultralytics/solutions/` that all pre-built computer vision solutions depend on: the `BaseSolution` base class, the `SolutionAnnotator` annotation helper, the `SolutionResults` return type, and the `SolutionConfig` configuration system. For documentation on the individual solution classes built on top of this framework (such as `ObjectCounter`, `Heatmap`, `SpeedEstimator`, etc.), see [7.2]().

---

## Package Structure

The public namespace of the solutions package is assembled in [ultralytics/solutions/__init__.py:1-41](). Every solution class is importable directly from `ultralytics.solutions`.

**Published solution classes:**

| Class | Source File |
|---|---|
| `AIGym` | [ultralytics/solutions/ai_gym.py:9-119]() |
| `Analytics` | `ultralytics/solutions/analytics.py` |
| `DistanceCalculation` | [ultralytics/solutions/distance_calculation.py:12-127]() |
| `Heatmap` | [ultralytics/solutions/heatmap.py:15-130]() |
| `InstanceSegmentation` | `ultralytics/solutions/instance_segmentation.py` |
| `ObjectBlurrer` | `ultralytics/solutions/object_blurrer.py` |
| `ObjectCounter` | [ultralytics/solutions/object_counter.py:12-205]() |
| `ObjectCropper` | `ultralytics/solutions/object_cropper.py` |
| `ParkingManagement` | `ultralytics/solutions/parking_management.py` |
| `QueueManager` | `ultralytics/solutions/queue_management.py` |
| `RegionCounter` | `ultralytics/solutions/region_counter.py` |
| `SecurityAlarm` | `ultralytics/solutions/security_alarm.py` |
| `SpeedEstimator` | [ultralytics/solutions/speed_estimation.py:11-123]() |
| `TrackZone` | `ultralytics/solutions/trackzone.py` |
| `VisionEye` | `ultralytics/solutions/vision_eye.py` |
| `VisualAISearch` | [ultralytics/solutions/similarity_search.py:20-156]() |
| `Inference` | `ultralytics/solutions/streamlit_inference.py` |

The infrastructure classes — `BaseSolution`, `SolutionAnnotator`, and `SolutionResults` — are defined in [ultralytics/solutions/solutions.py:21-838]().

Sources: [ultralytics/solutions/__init__.py:1-41](), [ultralytics/solutions/solutions.py:21-838]()

---

## Core Class Hierarchy

**Solutions class hierarchy diagram:**

```mermaid
classDiagram
    class BaseSolution {
        +CFG dict
        +model YOLO
        +names dict
        +region list
        +line_width int
        +track_history defaultdict
        +boxes list
        +clss list
        +track_ids list
        +profilers tuple
        +r_s object
        +env_check bool
        +adjust_box_label(cls, conf, track_id)
        +extract_tracks(im0)
        +store_tracking_history(track_id, box)
        +initialize_region()
        +display_output(plot_im)
        +process(*args, **kwargs)
        +__call__(*args, **kwargs)
    }

    class ObjectCounter {
        +in_count int
        +out_count int
        +counted_ids set
        +classwise_count dict
        +show_in bool
        +show_out bool
        +count_objects(centroid, track_id, prev_pos, cls)
        +display_counts(plot_im)
        +process(im0) SolutionResults
    }

    class Heatmap {
        +heatmap ndarray
        +colormap int
        +initialized bool
        +heatmap_effect(box)
        +process(im0) SolutionResults
    }

    class AIGym {
        +states dict
        +up_angle float
        +down_angle float
        +kpts list
        +process(im0) SolutionResults
    }

    class SpeedEstimator {
        +fps float
        +spd dict
        +trk_hist dict
        +locked_ids set
        +max_hist int
        +meter_per_pixel float
        +process(im0) SolutionResults
    }

    BaseSolution <|-- ObjectCounter
    BaseSolution <|-- AIGym
    BaseSolution <|-- SpeedEstimator
    BaseSolution <|-- DistanceCalculation
    ObjectCounter <|-- Heatmap
```

Sources: [ultralytics/solutions/solutions.py:21-258](), [ultralytics/solutions/object_counter.py:12-205](), [ultralytics/solutions/heatmap.py:15-130](), [ultralytics/solutions/ai_gym.py:9-119](), [ultralytics/solutions/speed_estimation.py:11-123](), [ultralytics/solutions/distance_calculation.py:12-127]()

---

## `BaseSolution`

`BaseSolution` is defined in [ultralytics/solutions/solutions.py:21-258](). It centralizes model loading, shapely geometry initialization, YOLO tracking, tracking history, region management, and display.

### Initialization

[ultralytics/solutions/solutions.py:75-138]()

The constructor signature is `__init__(self, is_cli=False, **kwargs)`. The steps performed at construction are:

1. **Configuration**: `self.CFG = vars(SolutionConfig().update(**kwargs))` — merges keyword arguments into a validated configuration dict [ultralytics/solutions/solutions.py:82]().
2. **Shapely import**: `LineString`, `Polygon`, `Point`, and `prep` from `shapely` are stored as instance attributes [ultralytics/solutions/solutions.py:85-92]().
3. **State initialization**: `self.tracks`, `self.track_data`, `self.boxes`, `self.clss`, `self.track_ids`, `self.masks`, and `self.r_s` are set to defaults [ultralytics/solutions/solutions.py:93-101]().
4. **Model loading**: `self.model = YOLO(self.CFG["model"])` loads the model [ultralytics/solutions/solutions.py:111](). Defaults to `"yolo26n.pt"` [ultralytics/solutions/solutions.py:110]().
5. **Tracking args assembly**: `self.track_add_args` collects `iou`, `conf`, `device`, `max_det`, `quantize`, `tracker`, and `imgsz` from `CFG` [ultralytics/solutions/solutions.py:118-120]().
6. **Profilers**: Two `ops.Profile` instances are created for `track` and `solution` time [ultralytics/solutions/solutions.py:134-137]().

### Configuration and `SolutionConfig`

All configuration is managed by the `SolutionConfig` dataclass in [ultralytics/solutions/config.py:11-100](). It provides type-safe parameter definitions and an `update` method that raises errors on invalid keys [ultralytics/solutions/config.py:102-116]().

**Key Configuration Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `model` | `str` | `None` | Path to YOLO model file [ultralytics/solutions/config.py:67](). |
| `region` | `list` | `None` | List of `(x, y)` tuples for ROI [ultralytics/solutions/config.py:72](). |
| `classes` | `list` | `None` | Class indices to filter detections [ultralytics/solutions/config.py:68](). |
| `line_width` | `int` | `2` | Annotation thickness [ultralytics/solutions/config.py:85](). |
| `tracker` | `str` | `"botsort.yaml"` | Tracker configuration file [ultralytics/solutions/config.py:98](). |
| `imgsz` | `int` | `640` | Input image size for inference [ultralytics/solutions/config.py:97](). |

### `extract_tracks`

[ultralytics/solutions/solutions.py:156-181]()

Calls `self.model.track(source=im0, persist=True, classes=self.classes, verbose=False, **self.track_add_args)` [ultralytics/solutions/solutions.py:165-167]() and unpacks the result:

- `self.tracks` — raw tracking result [ultralytics/solutions/solutions.py:170]().
- `self.track_data` — `.obb` if available, otherwise `.boxes` [ultralytics/solutions/solutions.py:171-174]().
- `self.boxes`, `self.clss`, `self.track_ids`, `self.confs` — extracted from `track_data` [ultralytics/solutions/solutions.py:176-179]().

### `store_tracking_history`

[ultralytics/solutions/solutions.py:183-201]()

Appends centroids to `self.track_history[track_id]`, capped at 30 entries [ultralytics/solutions/solutions.py:199](). Centroids are computed using `box.mean(dim=0)` for OBB or `(x1+x2)/2, (y1+y2)/2` for standard boxes [ultralytics/solutions/solutions.py:193-195]().

### `initialize_region`

[ultralytics/solutions/solutions.py:203-209]()

Converts `self.region` into a `LineString` (2 points) or `Polygon` (3+ points) [ultralytics/solutions/solutions.py:206-208]().

Sources: [ultralytics/solutions/solutions.py:75-209](), [ultralytics/solutions/config.py:11-116]()

---

## Per-Frame Processing Flow

**Sequence of operations within a single `__call__` invocation:**

```mermaid
sequenceDiagram
    participant User
    participant BaseSolution
    participant Subclass
    participant YOLO
    participant SolutionAnnotator
    participant SolutionResults

    User->>BaseSolution: "__call__(im0)"
    BaseSolution->>BaseSolution: "profilers[1] start"
    BaseSolution->>Subclass: "process(im0)"
    Subclass->>BaseSolution: "extract_tracks(im0)"
    BaseSolution->>YOLO: "model.track(source=im0, persist=True, ...)"
    YOLO-->>BaseSolution: "tracks result"
    BaseSolution-->>Subclass: "self.boxes, self.clss, self.track_ids, self.confs"
    Subclass->>SolutionAnnotator: "SolutionAnnotator(im0, line_width=self.line_width)"
    Subclass->>SolutionAnnotator: "box_label(), draw_region(), etc."
    Subclass->>BaseSolution: "store_tracking_history(track_id, box)"
    Subclass->>BaseSolution: "display_output(plot_im)"
    Subclass-->>SolutionResults: "SolutionResults(plot_im=..., ...)"
    SolutionResults-->>BaseSolution: "result"
    BaseSolution->>SolutionResults: "result.speed = timing dict"
    BaseSolution-->>User: "SolutionResults"
```

Sources: [ultralytics/solutions/solutions.py:240-258](), [ultralytics/solutions/object_counter.py:177-205](), [ultralytics/solutions/heatmap.py:77-130]()

---

## `SolutionAnnotator`

[ultralytics/solutions/solutions.py:261-761]()

`SolutionAnnotator` extends the core `Annotator` with specialized methods for solution visualizations.

**Key Methods:**

| Method | Description |
|---|---|
| `draw_region()` | Draws polylines and corner circles for ROIs [ultralytics/solutions/solutions.py:284-301](). |
| `display_analytics()` | Stacks text labels for counts/statistics in the corner [ultralytics/solutions/solutions.py:321-356](). |
| `estimate_pose_angle()` | Calculates joint angles for exercises [ultralytics/solutions/solutions.py:358-385](). |
| `draw_specific_kpts()` | Draws specific keypoints and connections [ultralytics/solutions/solutions.py:408-433](). |
| `plot_angle_and_count_and_stage()` | Visualizes workout repetition data [ultralytics/solutions/solutions.py:462-515](). |
| `adaptive_label()` | Draws centered labels within bounding boxes [ultralytics/solutions/solutions.py:667-761](). |

Sources: [ultralytics/solutions/solutions.py:261-761]()

---

## `SolutionResults`

[ultralytics/solutions/solutions.py:763-838]()

`SolutionResults` is a structured dataclass returned by solution `process()` methods.

| Attribute | Type | Populated By |
|---|---|---|
| `plot_im` | `np.ndarray` | All solutions |
| `in_count` | `int` | `ObjectCounter`, `Heatmap` |
| `out_count` | `int` | `ObjectCounter`, `Heatmap` |
| `classwise_count` | `dict` | `ObjectCounter`, `Heatmap` |
| `workout_count` | `list` | `AIGym` |
| `total_tracks` | `int` | All tracking solutions |
| `speed` | `dict` | Set by `BaseSolution.__call__` |
| `pixels_distance` | `float` | `DistanceCalculation` |

Sources: [ultralytics/solutions/solutions.py:763-838](), [ultralytics/solutions/distance_calculation.py:70-127]()

---

## Dependency Graph

**Component dependencies for the Solutions framework:**

```mermaid
graph TD
    SolutionConfig["SolutionConfig\n(solutions/config.py)"]
    YOLO["YOLO\n(ultralytics.YOLO)"]
    Annotator["Annotator\n(utils/plotting.py)"]
    Shapely["shapely\n(LineString, Polygon, Point, prep)"]
    ops["ops.Profile\n(ultralytics.utils.ops)"]

    SolutionConfig -->|"self.CFG = vars(SolutionConfig().update(**kwargs))"| BaseSolution
    YOLO -->|"self.model = YOLO(self.CFG['model'])"| BaseSolution
    Shapely -->|"self.LineString, self.Polygon, self.Point, self.prep"| BaseSolution
    ops -->|"self.profilers = (Profile, Profile)"| BaseSolution
    Annotator -->|"extends"| SolutionAnnotator

    BaseSolution -->|"instantiated per frame"| SolutionAnnotator
    BaseSolution -->|"returned by process()"| SolutionResults

    BaseSolution -->|"subclassed by"| ObjectCounter
    BaseSolution -->|"subclassed by"| AIGym
    BaseSolution -->|"subclassed by"| SpeedEstimator
    BaseSolution -->|"subclassed by"| DistanceCalculation
    ObjectCounter -->|"subclassed by"| Heatmap
```

Sources: [ultralytics/solutions/solutions.py:21-258](), [ultralytics/solutions/object_counter.py:12-205](), [ultralytics/solutions/heatmap.py:15-130](), [ultralytics/solutions/distance_calculation.py:12-127]()

---

## Standard Solution Implementation Pattern

Solutions generally follow this logic in their `process` method (e.g., `ObjectCounter.process` [ultralytics/solutions/object_counter.py:177-205]()):

1. **Initialize Annotator**: `self.annotator = SolutionAnnotator(im0, line_width=self.line_width)` [ultralytics/solutions/object_counter.py:180]().
2. **Extract Tracks**: `self.extract_tracks(im0)` [ultralytics/solutions/object_counter.py:179]().
3. **Region Initialization**: Call `self.initialize_region()` if not already done [ultralytics/solutions/object_counter.py:182-183]().
4. **Per-Object Loop**: Iterate over `zip(self.boxes, self.track_ids, self.clss)` [ultralytics/solutions/object_counter.py:186]().
5. **Logic and Annotation**: Call `self.store_tracking_history`, `self.count_objects`, and `self.annotator.box_label` [ultralytics/solutions/object_counter.py:187-200]().
6. **Display and Return**: Call `self.display_output(plot_im)` and return `SolutionResults` [ultralytics/solutions/object_counter.py:202-205]().

Sources: [ultralytics/solutions/object_counter.py:177-205](), [ultralytics/solutions/heatmap.py:77-130]()

---

# Page: Computer Vision Solutions

# Computer Vision Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/analytics.md](docs/en/guides/analytics.md)
- [docs/en/guides/distance-calculation.md](docs/en/guides/distance-calculation.md)
- [docs/en/guides/heatmaps.md](docs/en/guides/heatmaps.md)
- [docs/en/guides/instance-segmentation-and-tracking.md](docs/en/guides/instance-segmentation-and-tracking.md)
- [docs/en/guides/object-blurring.md](docs/en/guides/object-blurring.md)
- [docs/en/guides/object-counting.md](docs/en/guides/object-counting.md)
- [docs/en/guides/object-cropping.md](docs/en/guides/object-cropping.md)
- [docs/en/guides/parking-management.md](docs/en/guides/parking-management.md)
- [docs/en/guides/queue-management.md](docs/en/guides/queue-management.md)
- [docs/en/guides/speed-estimation.md](docs/en/guides/speed-estimation.md)
- [docs/en/guides/streamlit-live-inference.md](docs/en/guides/streamlit-live-inference.md)
- [docs/en/guides/vision-eye.md](docs/en/guides/vision-eye.md)
- [docs/en/guides/workouts-monitoring.md](docs/en/guides/workouts-monitoring.md)
- [tests/test_solutions.py](tests/test_solutions.py)
- [ultralytics/solutions/ai_gym.py](ultralytics/solutions/ai_gym.py)
- [ultralytics/solutions/analytics.py](ultralytics/solutions/analytics.py)
- [ultralytics/solutions/distance_calculation.py](ultralytics/solutions/distance_calculation.py)
- [ultralytics/solutions/heatmap.py](ultralytics/solutions/heatmap.py)
- [ultralytics/solutions/object_blurrer.py](ultralytics/solutions/object_blurrer.py)
- [ultralytics/solutions/object_counter.py](ultralytics/solutions/object_counter.py)
- [ultralytics/solutions/parking_management.py](ultralytics/solutions/parking_management.py)
- [ultralytics/solutions/queue_management.py](ultralytics/solutions/queue_management.py)
- [ultralytics/solutions/region_counter.py](ultralytics/solutions/region_counter.py)
- [ultralytics/solutions/solutions.py](ultralytics/solutions/solutions.py)
- [ultralytics/solutions/speed_estimation.py](ultralytics/solutions/speed_estimation.py)
- [ultralytics/solutions/streamlit_inference.py](ultralytics/solutions/streamlit_inference.py)
- [ultralytics/solutions/vision_eye.py](ultralytics/solutions/vision_eye.py)

</details>



This page documents the individual solution classes in `ultralytics/solutions/`, describing each class's purpose, key parameters, `process()` behavior, and the fields each populates in `SolutionResults`. It covers every class exported by `ultralytics/solutions/__init__.py`.

For the shared infrastructure — `BaseSolution`, `SolutionAnnotator`, `SolutionResults`, configuration YAML, and region initialization — see [Solutions Framework Architecture](#7.1). For runnable notebook demonstrations, see [Example Applications and Tutorials](#7.3).

---

## Class Hierarchy

Every solution except `Inference` extends `BaseSolution`. `Heatmap` is the only solution that extends another solution (`ObjectCounter`) rather than `BaseSolution` directly.

**Solution Class Inheritance**

```mermaid
classDiagram
    direction LR
    class BaseSolution["BaseSolution\n(solutions.py)"] {
        +extract_tracks()
        +initialize_region()
        +store_tracking_history()
        +display_output()
        +process()
        +__call__()
    }
    class ObjectCounter["ObjectCounter\n(object_counter.py)"] {
        +in_count
        +out_count
        +classwise_count
        +count_objects()
        +display_counts()
        +process()
    }
    class Heatmap["Heatmap\n(heatmap.py)"] {
        +heatmap
        +colormap
        +heatmap_effect()
        +process()
    }
    class SpeedEstimator["SpeedEstimator\n(speed_estimation.py)"] {
        +fps
        +meter_per_pixel
        +max_hist
        +max_speed
        +process()
    }
    class DistanceCalculation["DistanceCalculation\n(distance_calculation.py)"] {
        +selected_boxes
        +left_mouse_count
        +mouse_event_for_distance()
        +process()
    }
    class QueueManager["QueueManager\n(queue_management.py)"] {
        +counts
        +process()
    }
    class AIGym["AIGym\n(ai_gym.py)"] {
        +states
        +up_angle
        +down_angle
        +kpts
        +process()
    }
    class RegionCounter["RegionCounter\n(region_counter.py)"] {
        +counting_regions
        +region_counts
        +add_region()
        +process()
    }
    class ParkingManagement["ParkingManagement\n(parking_management.py)"] {
        +json_file
        +pr_info
        +process()
    }
    class Analytics["Analytics\n(analytics.py)"] {
        +type
        +update_graph()
        +process()
    }
    class SecurityAlarm["SecurityAlarm\n(security_alarm.py)"] {
        +records
        +email_sent
        +authenticate()
        +send_email()
        +process()
    }
    class TrackZone["TrackZone\n(trackzone.py)"] {
        +process()
    }
    class InstanceSegmentation["InstanceSegmentation\n(instance_segmentation.py)"] {
        +process()
    }
    class ObjectCropper["ObjectCropper\n(object_cropper.py)"] {
        +crop_dir
        +crop_idx
        +process()
    }
    class ObjectBlurrer["ObjectBlurrer\n(object_blurrer.py)"] {
        +blur_ratio
        +process()
    }
    class VisionEye["VisionEye\n(vision_eye.py)"] {
        +vision_point
        +process()
    }

    BaseSolution <|-- ObjectCounter
    ObjectCounter <|-- Heatmap
    BaseSolution <|-- SpeedEstimator
    BaseSolution <|-- DistanceCalculation
    BaseSolution <|-- QueueManager
    BaseSolution <|-- AIGym
    BaseSolution <|-- RegionCounter
    BaseSolution <|-- ParkingManagement
    BaseSolution <|-- Analytics
    BaseSolution <|-- SecurityAlarm
    BaseSolution <|-- TrackZone
    BaseSolution <|-- InstanceSegmentation
    BaseSolution <|-- ObjectCropper
    BaseSolution <|-- ObjectBlurrer
    BaseSolution <|-- VisionEye
```

Sources: [ultralytics/solutions/solutions.py:21-72](), [ultralytics/solutions/heatmap.py:15-36](), [ultralytics/solutions/object_counter.py:12-38]()

---

## Common Execution Pattern

All solutions are called as callables. The `__call__` method on `BaseSolution` wraps `process()` with profiling and populates `result.speed`. Subclasses only need to implement `process()`.

**Per-Frame Execution: `__call__` → `process()`**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "BaseSolution.__call__" as call
    participant "Subclass.process()" as proc
    participant "BaseSolution.extract_tracks()" as ext
    participant "YOLO.track()" as track

    caller->>call: solution(im0)
    call->>call: "profilers[1] starts"
    call->>proc: process(im0)
    proc->>ext: extract_tracks(im0)
    ext->>track: model.track(source=im0, persist=True)
    track-->>ext: "tracks result"
    ext-->>proc: "boxes, track_ids, clss, confs populated"
    proc->>proc: "SolutionAnnotator(im0)"
    proc->>proc: "per-object annotation loop"
    proc-->>call: SolutionResults(...)
    call->>call: "profilers[1] stops"
    call->>call: "result.speed = {track: ..., solution: ...}"
    call-->>caller: SolutionResults
```

Sources: [ultralytics/solutions/solutions.py:240-258](), [ultralytics/solutions/solutions.py:156-181]()

The speed dict uses key `"predict"` for `ObjectCropper` (which uses `model.predict`) and `"track"` for all other solutions.

---

## Solution Overview Table

| Class | File | Default Model | Key Config Params | Primary Output Fields |
|---|---|---|---|---|
| `ObjectCounter` | `object_counter.py` | `yolo26n.pt` | `region`, `show_in`, `show_out` | `in_count`, `out_count`, `classwise_count` |
| `Heatmap` | `heatmap.py` | `yolo26n.pt` | `region`, `colormap` | `in_count`, `out_count`, `classwise_count` |
| `SpeedEstimator` | `speed_estimation.py` | `yolo26n.pt` | `fps`, `meter_per_pixel`, `max_hist`, `max_speed` | `speed_dict`, `total_tracks` |
| `DistanceCalculation` | `distance_calculation.py` | `yolo26n.pt` | *(mouse interaction)* | `pixels_distance`, `total_tracks` |
| `QueueManager` | `queue_management.py` | `yolo26n.pt` | `region` | `queue_count`, `total_tracks` |
| `AIGym` | `ai_gym.py` | `yolo26n-pose.pt` | `kpts`, `up_angle`, `down_angle` | `workout_count`, `workout_angle`, `workout_stage` |
| `RegionCounter` | `region_counter.py` | `yolo26n.pt` | `region` (list or dict) | `region_counts`, `total_tracks` |
| `ParkingManagement` | `parking_management.py` | `yolo26n.pt` | `json_file` | `filled_slots`, `available_slots` |
| `Analytics` | `analytics.py` | `yolo26n.pt` | `analytics_type`, `figsize` | `classwise_count`, `total_tracks` |
| `SecurityAlarm` | `security_alarm.py` | `yolo26n.pt` | `records`, `to`, `from`, `password` | `email_sent`, `total_tracks` |
| `TrackZone` | `trackzone.py` | `yolo26n.pt` | `region` | `total_tracks` |
| `InstanceSegmentation` | `instance_segmentation.py` | `yolo26n-seg.pt` | *(standard)* | `total_tracks` |
| `ObjectCropper` | `object_cropper.py` | `yolo26n.pt` | `crop_dir` | `total_crop_objects` |
| `ObjectBlurrer` | `object_blurrer.py` | `yolo26n.pt` | `blur_ratio` | `total_tracks` |
| `VisionEye` | `vision_eye.py` | `yolo26n.pt` | `vision_point` | `total_tracks` |

Sources: [ultralytics/solutions/solutions.py:108-115](), [ultralytics/solutions/ai_gym.py:40-41](), [ultralytics/solutions/analytics.py:15-35]()

---

## Individual Solution Classes

### ObjectCounter

[ultralytics/solutions/object_counter.py:12-190]()

`ObjectCounter` counts objects as they cross a user-defined line or pass through a polygon region, categorizing by direction (IN/OUT) and by class.

**Key attributes:**

| Attribute | Type | Description |
|---|---|---|
| `in_count` | `int` | Objects counted entering the region |
| `out_count` | `int` | Objects counted exiting the region |
| `counted_ids` | `set[int]` | Track IDs already counted (prevents double-counting) |
| `classwise_count` | `defaultdict` | Per-class `{"IN": n, "OUT": n}` |
| `region_initialized` | `bool` | Whether `initialize_region()` has been called |
| `show_in` / `show_out` | `bool` | Controls count overlay display |

**`count_objects()` logic:**

The `count_objects` method in [ultralytics/solutions/object_counter.py:54-126]() determines direction based on whether the region is:

- **2 points (line):** Uses `shapely.LineString.intersects()` to detect crossing; direction determined by whether the centroid moved left/right (vertical line) or up/down (horizontal line) [ultralytics/solutions/object_counter.py:81-98]().
- **3+ points (polygon):** Uses `shapely.Polygon.contains()` to detect entry; direction determined by centroid movement relative to polygon aspect ratio [ultralytics/solutions/object_counter.py:101-125]().

The `display_counts()` method in [ultralytics/solutions/object_counter.py:132-151]() calls `annotator.display_analytics()` to render a count panel on the frame.

---

### Heatmap

[ultralytics/solutions/heatmap.py:15-130]()

`Heatmap` extends `ObjectCounter` and adds a per-frame cumulative intensity map overlaid on the video. Each detected bounding box contributes a circular intensity increment to a `numpy.float32` array.

**Key attributes:**

| Attribute | Type | Description |
|---|---|---|
| `heatmap` | `np.ndarray` | Float32 accumulator array, shape matching input frame |
| `colormap` | `int` | OpenCV colormap constant (e.g., `cv2.COLORMAP_PARULA`) |
| `initialized` | `bool` | Whether `heatmap` array has been allocated |

**`heatmap_effect()` behavior** [ultralytics/solutions/heatmap.py:54-75]():

For each bounding box, a circular region centered on the box center accumulates `+2` per frame using vectorized numpy operations. The result is normalized and blended with the original frame using `cv2.addWeighted(plot_im, 0.5, colored_heatmap, 0.5, 0)` [ultralytics/solutions/heatmap.py:117-119]().

If a `region` is specified, object counting (inherited from `ObjectCounter`) runs simultaneously [ultralytics/solutions/heatmap.py:103-109]().

---

### SpeedEstimator

[ultralytics/solutions/speed_estimation.py:11-114]()

`SpeedEstimator` calculates per-object speeds in km/h using pixel displacement over tracked frames, converted to real-world distance via a `meter_per_pixel` scale factor.

**Key attributes:**

| Attribute | Type | Description |
|---|---|---|
| `fps` | `float` | Video frame rate |
| `meter_per_pixel` | `float` | Meters per pixel (camera-dependent calibration) |
| `max_hist` | `int` | Minimum frames to collect before computing speed |
| `max_speed` | `int` | Cap on estimated speed (km/h) to suppress outliers |

Once `max_hist` frames are collected for a track, the speed is computed based on Euclidean distance between centroids and the time interval `dt` derived from `fps`.

---

### DistanceCalculation

[ultralytics/solutions/distance_calculation.py:12-123]()

`DistanceCalculation` lets the user select two tracked objects by left-clicking their bounding boxes. The Euclidean distance in pixels between their centroids is computed each frame.

**Key attributes:**

| Attribute | Type | Description |
|---|---|---|
| `left_mouse_count` | `int` | Number of left-click selections (max 2) |
| `selected_boxes` | `dict[int, list]` | Track ID → bounding box for up to 2 selections |

**Mouse interaction** [ultralytics/solutions/distance_calculation.py:44-66]():

- `cv2.EVENT_LBUTTONDOWN`: Selects the bounding box under the cursor.
- `cv2.EVENT_RBUTTONDOWN`: Clears all selections, resets `left_mouse_count`.

---

### QueueManager

[ultralytics/solutions/queue_management.py:9-93]()

`QueueManager` counts how many tracked objects are currently inside a defined region (representing a queue area). The count resets each frame.

Inside `process()`, for each object whose centroid is inside the polygon, `counts` is incremented. The count is displayed via `annotator.queue_counts_display()`.

---

### AIGym

[ultralytics/solutions/ai_gym.py:9-119]()

`AIGym` uses a pose estimation model to track repetition counts for exercises. It computes the angle at a specified keypoint (joint) and transitions between "up" and "down" stages to count reps.

**Key attributes:**

| Attribute | Type | Description |
|---|---|---|
| `states` | `defaultdict` | Track ID → `{"angle": float, "count": int, "stage": str}` |
| `up_angle` | `float` | Minimum angle (degrees) to transition to "up" stage |
| `down_angle` | `float` | Maximum angle (degrees) to transition to "down" stage |
| `kpts` | `list[int]` | Three keypoint indices defining the angle (e.g., `[6, 8, 10]` for pushups) |

The default model is `"yolo26n-pose.pt"`, set in `__init__` [ultralytics/solutions/ai_gym.py:40-41]().

**Rep counting logic** [ultralytics/solutions/ai_gym.py:91-96]():

```python
if state["angle"] < self.down_angle:
    if state["stage"] == "up":
        state["count"] += 1
    state["stage"] = "down"
elif state["angle"] > self.up_angle:
    state["stage"] = "up"
```

---

### RegionCounter

[ultralytics/solutions/region_counter.py:13-142]()

`RegionCounter` counts objects in multiple named regions simultaneously. Unlike `ObjectCounter`, it does not track direction (IN/OUT); it counts which objects are currently inside each region per frame.

The `region` config parameter can be a `list` of coordinates or a `dict` mapping region names to coordinate lists. `add_region()` creates a `shapely.Polygon` for each region.

---

### ParkingManagement

[ultralytics/solutions/parking_management.py:179-280]()

`ParkingManagement` monitors vehicle occupancy of predefined parking spaces. Spaces are loaded from a JSON file; each space is a 4-point polygon. The solution checks which spaces contain a vehicle centroid using `cv2.pointPolygonTest`.

**Companion utility: `ParkingPtsSelection`** [ultralytics/solutions/parking_management.py:16-176]():

A Tkinter GUI tool that lets users:
1. Upload a reference image [ultralytics/solutions/parking_management.py:110-134]()
2. Click four points to define each parking space polygon [ultralytics/solutions/parking_management.py:136-143]()
3. Save the result to a JSON file [ultralytics/solutions/parking_management.py:160-176]()

---

### Analytics

[ultralytics/solutions/analytics.py:15-264]()

`Analytics` generates Matplotlib charts from detection counts per frame. The chart is rendered to a numpy array and returned as `plot_im`.

**Chart types** (set via `analytics_type`):

| Type | Description |
|---|---|
| `"line"` | Total detection count over time |
| `"bar"` | Per-class counts, updated each frame |
| `"pie"` | Class distribution as pie chart |
| `"area"` | Per-class stacked area chart over time |

**`process()` signature** differs from other solutions — it requires a `frame_number` argument [ultralytics/solutions/analytics.py:95-136]().

---

### SecurityAlarm

[ultralytics/solutions/security_alarm.py:10-140]()

`SecurityAlarm` triggers an email alert when the number of detected objects in a frame reaches or exceeds a threshold (`records`). The `send_email()` method attaches the current annotated frame as a JPEG to the alert message.

---

### TrackZone

[ultralytics/solutions/trackzone.py:12-88]()

`TrackZone` filters object tracking to only operate within a defined convex-hull polygon region. Objects whose bounding boxes fall outside the region are excluded from annotation and results.

---

### InstanceSegmentation

[ultralytics/solutions/instance_segmentation.py:9-86]()

`InstanceSegmentation` wraps a segmentation model (default: `yolo26n-seg.pt`) and draws segmentation masks with bounding boxes and labels. It extracts masks from `self.tracks.masks`.

---

### ObjectCropper

[ultralytics/solutions/object_cropper.py:10-88]()

`ObjectCropper` saves each detected object's bounding box region as an individual image file to a directory. It uses `save_one_box()` for the actual file save.

---

### ObjectBlurrer

[ultralytics/solutions/object_blurrer.py:12-90]()

`ObjectBlurrer` applies a Gaussian blur over detected bounding box regions. The blur intensity is controlled by `blur_ratio`.

---

### VisionEye

[ultralytics/solutions/vision_eye.py:9-65]()

`VisionEye` draws a line from each detected object's centroid to a fixed `vision_point` coordinate (defaulting to the frame center).

---

## Streamlit Inference

[ultralytics/solutions/streamlit_inference.py:18-260]()

`Inference` is **not** a subclass of `BaseSolution`. It is a standalone class that builds a Streamlit web application for interactive inference across images, videos, and webcams.

**Streamlit Application Workflow**

```mermaid
flowchart TD
    A["Inference.__init__()"] --> B["inference()"]
    B --> C["web_ui()"]
    C --> D["sidebar()"]
    D --> E["source_upload()"]
    E --> F["configure()"]
    F --> G{{"Source type?"}}
    G -- "image" --> H["image_inference()"]
    G -- "video/webcam" --> I["cv2.VideoCapture loop"]
    I --> J{{"enable_trk?"}}
    J -- "Yes" --> K["model.track()"]
    J -- "No" --> L["model()"]
    K --> M["results[0].plot()"]
    L --> M
    M --> N["org_frame + ann_frame display"]
```

Sources: [ultralytics/solutions/streamlit_inference.py:18-260]()

---

## SolutionResults Reference

`SolutionResults` in [ultralytics/solutions/solutions.py:763-840]() is a data container populated by each solution's `process()` method.

| Attribute | Type | Populated by |
|---|---|---|
| `plot_im` | `np.ndarray` | All solutions |
| `in_count` | `int` | `ObjectCounter`, `Heatmap` |
| `out_count` | `int` | `ObjectCounter`, `Heatmap` |
| `classwise_count` | `dict` | `ObjectCounter`, `Heatmap`, `Analytics` |
| `workout_count` | `list[int]` | `AIGym` |
| `workout_angle` | `list[float]` | `AIGym` |
| `workout_stage` | `list[str]` | `AIGym` |
| `total_tracks` | `int` | Most solutions |

Sources: [ultralytics/solutions/solutions.py:763-840](), [ultralytics/solutions/object_counter.py:155-171](), [ultralytics/solutions/ai_gym.py:113-119]()

---

## SolutionAnnotator Methods

`SolutionAnnotator` in [ultralytics/solutions/solutions.py:261-760]() extends `Annotator` with solution-specific drawing methods.

| Method | Used by | Description |
|---|---|---|
| `draw_region()` | `ObjectCounter`, `Heatmap` | Draws polygon or line region [ultralytics/solutions/solutions.py:381-404]() |
| `display_analytics()` | `ObjectCounter` | Renders stats panel [ultralytics/solutions/solutions.py:532-564]() |
| `estimate_pose_angle()` | `AIGym` | Returns angle at joint [ultralytics/solutions/solutions.py:566-591]() |
| `plot_angle_and_count_and_stage()` | `AIGym` | Stacks info at keypoint [ultralytics/solutions/solutions.py:649-674]() |

Sources: [ultralytics/solutions/solutions.py:261-760]()

---

# Page: Example Applications and Tutorials

# Example Applications and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/modes/index.md](docs/en/modes/index.md)
- [docs/en/tasks/index.md](docs/en/tasks/index.md)
- [examples/README.md](examples/README.md)
- [examples/RTDETR-ONNXRuntime-Python/README.md](examples/RTDETR-ONNXRuntime-Python/README.md)
- [examples/RTDETR-ONNXRuntime-Python/main.py](examples/RTDETR-ONNXRuntime-Python/main.py)
- [examples/RTDETR-ONNXRuntime-Python/requirements.txt](examples/RTDETR-ONNXRuntime-Python/requirements.txt)
- [examples/YOLO-Axelera-Python/README.md](examples/YOLO-Axelera-Python/README.md)
- [examples/YOLO-Axelera-Python/yolo11-seg.py](examples/YOLO-Axelera-Python/yolo11-seg.py)
- [examples/YOLO-Axelera-Python/yolo26-pose-tracker.py](examples/YOLO-Axelera-Python/yolo26-pose-tracker.py)
- [examples/YOLO-Series-ONNXRuntime-Rust/Cargo.toml](examples/YOLO-Series-ONNXRuntime-Rust/Cargo.toml)
- [examples/YOLO-Series-ONNXRuntime-Rust/src/main.rs](examples/YOLO-Series-ONNXRuntime-Rust/src/main.rs)
- [examples/YOLOv8-Action-Recognition/action_recognition.py](examples/YOLOv8-Action-Recognition/action_recognition.py)
- [examples/YOLOv8-ONNXRuntime-Rust/Cargo.toml](examples/YOLOv8-ONNXRuntime-Rust/Cargo.toml)
- [examples/YOLOv8-ONNXRuntime-Rust/README.md](examples/YOLOv8-ONNXRuntime-Rust/README.md)
- [examples/YOLOv8-ONNXRuntime-Rust/src/cli.rs](examples/YOLOv8-ONNXRuntime-Rust/src/cli.rs)
- [examples/YOLOv8-ONNXRuntime-Rust/src/lib.rs](examples/YOLOv8-ONNXRuntime-Rust/src/lib.rs)
- [examples/YOLOv8-ONNXRuntime-Rust/src/main.rs](examples/YOLOv8-ONNXRuntime-Rust/src/main.rs)
- [examples/YOLOv8-ONNXRuntime-Rust/src/model.rs](examples/YOLOv8-ONNXRuntime-Rust/src/model.rs)
- [examples/YOLOv8-ONNXRuntime-Rust/src/ort_backend.rs](examples/YOLOv8-ONNXRuntime-Rust/src/ort_backend.rs)
- [examples/YOLOv8-ONNXRuntime-Rust/src/yolo_result.rs](examples/YOLOv8-ONNXRuntime-Rust/src/yolo_result.rs)
- [examples/YOLOv8-ONNXRuntime/main.py](examples/YOLOv8-ONNXRuntime/main.py)
- [examples/YOLOv8-OpenCV-ONNX-Python/README.md](examples/YOLOv8-OpenCV-ONNX-Python/README.md)
- [examples/YOLOv8-OpenCV-ONNX-Python/main.py](examples/YOLOv8-OpenCV-ONNX-Python/main.py)
- [examples/YOLOv8-Region-Counter/yolov8_region_counter.py](examples/YOLOv8-Region-Counter/yolov8_region_counter.py)
- [examples/YOLOv8-SAHI-Inference-Video/README.md](examples/YOLOv8-SAHI-Inference-Video/README.md)
- [examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py](examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py)
- [examples/YOLOv8-Segmentation-ONNXRuntime-Python/main.py](examples/YOLOv8-Segmentation-ONNXRuntime-Python/main.py)
- [examples/heatmaps.ipynb](examples/heatmaps.ipynb)
- [examples/object_counting.ipynb](examples/object_counting.ipynb)
- [examples/object_tracking.ipynb](examples/object_tracking.ipynb)
- [examples/tutorial.ipynb](examples/tutorial.ipynb)
- [ultralytics/nn/backends/axelera.py](ultralytics/nn/backends/axelera.py)
- [ultralytics/utils/export/axelera.py](ultralytics/utils/export/axelera.py)

</details>



This page documents the example applications and tutorial notebooks provided in the Ultralytics repository. These examples demonstrate practical usage patterns for YOLO models, from basic operations to advanced solutions and cross-platform deployments. The examples are designed as executable Jupyter notebooks and standalone scripts that show real-world implementation patterns.

For information about the solutions framework architecture, see [7.1 Solutions Framework Architecture](). For detailed documentation of individual solution classes, see [7.2 Computer Vision Solutions](). For model training, validation, and prediction workflows, see [2.2 Model Lifecycle Operations]().

## Overview

The Ultralytics repository provides tutorial notebooks organized by use case in the `examples/` directory and specialized integration scripts. These resources demonstrate:

- **Core YOLO operations**: Training, validation, prediction, and export workflows for YOLO11, YOLO12, YOLO26, and YOLOv8 models [examples/tutorial.ipynb:6-44]().
- **Solutions applications**: Object counting, heatmaps, and advanced tracking using the `ultralytics.solutions` module [examples/object_counting.ipynb:82-86](), [examples/heatmaps.ipynb:82-84]().
- **Platform integrations**: Ultralytics HUB cloud training and deployment [examples/hub.ipynb:27-29]().
- **Cross-Language Inference**: Standalone C++, Python, and Rust implementations using ONNX Runtime, OpenCV, and OpenVINO [examples/README.md:18-35]().
- **Advanced Vision Tasks**: Tiled inference (SAHI), Action Recognition, and Triton Inference Server deployment [examples/README.md:27-35]().

**Sources:** [examples/tutorial.ipynb:1-48](), [examples/object_counting.ipynb:1-33](), [examples/heatmaps.ipynb:1-33](), [examples/hub.ipynb:1-30](), [examples/README.md:1-11]()

## Example Ecosystem Structure

The diagram below bridges the natural language use cases to the specific code entities and modules within the Ultralytics framework.

**Title: Application to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Notebook Tutorials"
        Tutorial["tutorial.ipynb<br/>Main YOLO API Guide"]
        Counting["object_counting.ipynb<br/>ObjectCounter solution"]
        Heatmaps["heatmaps.ipynb<br/>Heatmap solution"]
        Hub["hub.ipynb<br/>HUB integration"]
    end
    
    subgraph "Standalone Examples"
        CPP["cpp/ONNXRuntime<br/>C++ Inference"]
        Rust["YOLOv8-ONNXRuntime-Rust<br/>Rust Inference"]
        SAHI["YOLOv8-SAHI-Inference<br/>Tiled Inference"]
        Axelera["YOLO-Axelera-Python<br/>Edge AIPU Deployment"]
    end
    
    subgraph "Core API Entities"
        YOLO_Class["YOLO Class<br/>ultralytics.models.yolo.model"]
        Solutions["solutions module<br/>ultralytics.solutions"]
        Exporter["Exporter<br/>ultralytics.engine.exporter"]
        HUB_API["hub module<br/>ultralytics.hub"]
    end
    
    Tutorial --> YOLO_Class
    Hub --> HUB_API
    Counting --> Solutions
    Heatmaps --> Solutions
    CPP --> Exporter
    Rust --> Exporter
    Axelera --> Exporter
    
```

**Sources:** [examples/README.md:12-40](), [examples/tutorial.ipynb:96-278](), [examples/hub.ipynb:68](), [examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py:14-32]()

## Main Tutorial Notebook

The primary tutorial is located at [examples/tutorial.ipynb](). This notebook provides comprehensive coverage of YOLO operations and serves as the starting point for new users.

### Tutorial Sections

| Section | Operations Covered | Key Classes/Methods |
|---------|-------------------|------------------|
| Setup | Installation and environment checks | `ultralytics.checks()` [examples/tutorial.ipynb:76]() |
| 1. Predict | Running inference on images/videos | `yolo predict` [examples/tutorial.ipynb:112]() |
| 2. Val | Model validation on datasets | `yolo val` [examples/tutorial.ipynb:125]() |
| 3. Train | Training models on custom data | `yolo train` [examples/tutorial.ipynb:154]() |
| 4. Export | Converting to deployment formats | `yolo export` [examples/tutorial.ipynb:167]() |
| 5. Python Usage | Programmatic API examples | `YOLO` class [examples/tutorial.ipynb:187]() |
| 6. Tasks | Detect, Segment, Classify, Pose, OBB | Task-specific weights [examples/tutorial.ipynb:196]() |

### CLI vs Python API Examples

The tutorial demonstrates both Command Line Interface (CLI) and Python API approaches:

**CLI Examples:**
- **Predict**: `yolo predict model=yolo26n.pt source='https://ultralytics.com/images/zidane.jpg'` [examples/tutorial.ipynb:112]()
- **Train**: `yolo train model=yolo26n.pt data=coco8.yaml epochs=3 imgsz=640` [examples/tutorial.ipynb:154]()

**Python API Examples:**
```python
from ultralytics import YOLO
model = YOLO('yolo26n.pt') # Load model [examples/tutorial.ipynb:188]
results = model.train(data='coco8.yaml', epochs=3) # Train [examples/tutorial.ipynb:189]
results = model.val() # Validate [examples/tutorial.ipynb:190]
results = model('https://ultralytics.com/images/bus.jpg') # Predict [examples/tutorial.ipynb:191]
success = model.export(format='onnx') # Export [examples/tutorial.ipynb:192]
```

**Sources:** [examples/tutorial.ipynb:111-193]()

## Solutions Examples

### Object Counting
The object counting example at [examples/object_counting.ipynb]() demonstrates using the `ObjectCounter` solution for counting objects crossing a defined region.

```python
import cv2
from ultralytics import solutions

cap = cv2.VideoCapture("path/to/video.mp4")
counter = solutions.ObjectCounter(
    show=True,
    region=[(20, 400), (1080, 400)], # Line points [examples/object_counting.ipynb:105]
    model="yolo26n.pt",
)

while cap.isOpened():
    success, im0 = cap.read()
    if not success: break
    results = counter(im0) # Process frame [examples/object_counting.ipynb:110]
```

### Heatmaps
The heatmap example at [examples/heatmaps.ipynb]() visualizes object movement patterns using the `Heatmap` solution. It transforms complex data into color-coded matrices where warmer hues indicate higher intensities [examples/heatmaps.ipynb:84]().

**Sources:** [examples/object_counting.ipynb:82-110](), [examples/heatmaps.ipynb:82-101]()

## Standalone Example Applications

### C++ Inference Examples
All C++ examples are grouped under `examples/cpp` and support every YOLO task and generation [examples/README.md:18]().
- **ONNX Runtime**: C++ implementation using `ONNX Runtime` for high-performance inference [examples/README.md:23]().
- **LibTorch**: Native PyTorch C++ API implementation [examples/README.md:24]().
- **OpenCV-DNN**: Uses the OpenCV Deep Learning module [examples/README.md:22]().
- **MNN & OpenVINO**: Specialized backends for mobile and Intel hardware [examples/README.md:25-26]().

### SAHI Tiled Inference
The example at `examples/YOLOv8-SAHI-Inference-Video` integrates **Slicing Aided Hyper Inference** (SAHI) with YOLO models to detect small objects in large images by slicing them into smaller pieces [examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py:14-25]().

- **Method**: `get_sliced_prediction` from SAHI is used within the inference loop [examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py:103-108]().

### Axelera AI Edge Deployment
Ultralytics supports deployment to **Axelera Metis® AIPU** hardware. The integration allows exporting YOLO models to `.axm` format for edge acceleration [ultralytics/utils/export/axelera.py:99-100]().

**Title: Axelera Export and Inference Flow**
```mermaid
graph LR
    PT["PyTorch Model (.pt)"] --> Export["torch2axelera"]
    Export --> Quant["axelera.compiler.quantize"]
    Quant --> Compile["axelera.compiler.compile"]
    Compile --> AXM["Compiled Model (.axm)"]
    AXM --> Voyager["Voyager SDK Inference"]
```

- **Quantization**: Requires a calibration dataset to convert models for INT8 hardware [ultralytics/utils/export/axelera.py:83-88]().
- **Implementation**: The `torch2axelera` function handles the conversion using the Axelera SDK compiler [ultralytics/utils/export/axelera.py:25-47]().

**Sources:** [examples/YOLOv8-SAHI-Inference-Video/yolov8_sahi.py:14-125](), [ultralytics/utils/export/axelera.py:25-115](), [examples/README.md:16-35]()

## Deployment & Integration Tutorials

### Ultralytics HUB Integration
The `hub.ipynb` notebook demonstrates a 3-line workflow for cloud training [examples/hub.ipynb:81]():

1. `hub.login("YOUR_API_KEY")` [examples/hub.ipynb:93]()
2. `model = YOLO("https://hub.ultralytics.com/models/YOUR_MODEL_ID")` [examples/hub.ipynb:96]()
3. `model.train()` [examples/hub.ipynb:99]()

### ONNX Runtime Python Implementation
Standalone Python examples for YOLOv8 and RT-DETR demonstrate inference without the full `ultralytics` package dependency using `onnxruntime` [examples/YOLOv8-ONNXRuntime/main.py:16-46]().

**Title: ONNX Runtime Inference Logic**
```mermaid
graph TD
    Image["Input Image"] --> Pre["preprocess()"]
    Pre --> Letterbox["letterbox()"]
    Letterbox --> Norm["Normalization / Transpose"]
    Norm --> Session["ort.InferenceSession.run()"]
    Session --> Post["postprocess()"]
    Post --> NMS["Non-Maximum Suppression"]
    NMS --> Draw["draw_detections()"]
```

- **Pre-processing**: Includes `letterbox` resizing to maintain aspect ratio [examples/YOLOv8-ONNXRuntime/main.py:68-94]().
- **Post-processing**: Implements manual NMS and coordinate scaling [examples/YOLOv8-ONNXRuntime/main.py:158-165]().

**Sources:** [examples/hub.ipynb:88-101](), [examples/YOLOv8-ONNXRuntime/main.py:16-165](), [examples/YOLOv8-Segmentation-ONNXRuntime-Python/main.py:16-74]()

## Rust Implementation
The repository includes a comprehensive Rust demonstration for YOLOv8 tasks using `ONNXRuntime` [examples/YOLOv8-ONNXRuntime-Rust/README.md:1-3]().

- **Features**: Supports Classification, Segmentation, Detection, Pose, and OBB tasks with CPU, CUDA, and TensorRT providers [examples/YOLOv8-ONNXRuntime-Rust/README.md:12-18]().
- **Performance Profiling**: Includes a `--profile` flag to measure time in preprocessing, inference, and postprocessing stages [examples/YOLOv8-ONNXRuntime-Rust/README.md:115-121]().

**Sources:** [examples/YOLOv8-ONNXRuntime-Rust/README.md:1-170](), [examples/YOLOv8-ONNXRuntime-Rust/src/main.rs:1-20]()

## Example Summary Table

| Format | Language | Key Feature | Source Path |
|--------|----------|-------------|-------------|
| Notebook | Python | Full YOLO Lifecycle | `examples/tutorial.ipynb` |
| Notebook | Python | Region Counting | `examples/object_counting.ipynb` |
| Standalone | C++ | ONNX Runtime / CUDA | `examples/cpp/ONNXRuntime` |
| Standalone | Rust | All Tasks Inference | `examples/YOLOv8-ONNXRuntime-Rust` |
| Script | Python | Axelera AIPU Export | `ultralytics/utils/export/axelera.py` |
| Script | Python | Action Recognition | `examples/YOLOv8-Action-Recognition` |
| Script | Python | RT-DETR ONNX | `examples/RTDETR-ONNXRuntime-Python` |

**Sources:** [examples/README.md:16-35](), [examples/tutorial.ipynb:1-89]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-arm64](docker/Dockerfile-arm64)
- [docker/Dockerfile-conda](docker/Dockerfile-conda)
- [docker/Dockerfile-cpu](docker/Dockerfile-cpu)
- [docker/Dockerfile-jetson-jetpack4](docker/Dockerfile-jetson-jetpack4)
- [docker/Dockerfile-jetson-jetpack5](docker/Dockerfile-jetson-jetpack5)
- [docker/Dockerfile-jetson-jetpack6](docker/Dockerfile-jetson-jetpack6)
- [docker/Dockerfile-jupyter](docker/Dockerfile-jupyter)
- [docker/Dockerfile-python](docker/Dockerfile-python)
- [docker/Dockerfile-runner](docker/Dockerfile-runner)
- [docker/Dockerfile-runner-cpu](docker/Dockerfile-runner-cpu)
- [docs/en/guides/export-non-yolo-models.md](docs/en/guides/export-non-yolo-models.md)
- [docs/en/reference/utils/export/tensorflow.md](docs/en/reference/utils/export/tensorflow.md)
- [ultralytics/nn/backends/base.py](ultralytics/nn/backends/base.py)
- [ultralytics/nn/backends/rknn.py](ultralytics/nn/backends/rknn.py)
- [ultralytics/nn/backends/tensorrt.py](ultralytics/nn/backends/tensorrt.py)
- [ultralytics/utils/export/coreml.py](ultralytics/utils/export/coreml.py)
- [ultralytics/utils/export/engine.py](ultralytics/utils/export/engine.py)
- [ultralytics/utils/export/executorch.py](ultralytics/utils/export/executorch.py)
- [ultralytics/utils/export/imx.py](ultralytics/utils/export/imx.py)
- [ultralytics/utils/export/litert.py](ultralytics/utils/export/litert.py)
- [ultralytics/utils/export/mnn.py](ultralytics/utils/export/mnn.py)
- [ultralytics/utils/export/ncnn.py](ultralytics/utils/export/ncnn.py)
- [ultralytics/utils/export/openvino.py](ultralytics/utils/export/openvino.py)
- [ultralytics/utils/export/rknn.py](ultralytics/utils/export/rknn.py)
- [ultralytics/utils/export/tensorflow.py](ultralytics/utils/export/tensorflow.py)

</details>



This document covers the deployment and distribution infrastructure of the Ultralytics YOLO repository. It explains how trained PyTorch models are exported to 20+ deployment formats, packaged into Docker containers, distributed via PyPI, and deployed to specialized hardware. This includes the export system architecture, format-specific optimizations, containerization strategies, and platform-specific deployment pipelines for NVIDIA Jetson, Raspberry Pi, Sony IMX500, and Axelera AI.

For information about model training and checkpointing, see [Training System](#4). For inference using deployed models, see [Inference and Prediction](#5).

## Deployment Architecture Overview

The Ultralytics deployment system provides multiple distribution channels to support diverse deployment targets ranging from cloud servers to edge devices. The architecture separates model export (PyTorch → target format conversion), packaging (Docker/PyPI distribution), and platform-specific deployment.

### Deployment Logic and Code Entities

The following diagram bridges high-level deployment concepts to the specific classes and workflows defined in the codebase.

```mermaid
graph TB
    subgraph "Source Models"
        [PTModel] -- "yolo26n.pt" --> [ModelClass]
    end
    
    subgraph "Export System"
        [ModelClass] -- "model.export()" --> [Exporter]
        [Exporter] -- "registry" --> [export_formats]
    end
    
    subgraph "Distribution Infrastructure"
        [pyproject.toml] -- "metadata" --> [PyPI]
        [Dockerfile] -- "build" --> [DockerHub]
    end
    
    subgraph "Target Runtimes"
        [AutoBackend] -- "detects" --> [FormatSuffix]
        [FormatSuffix] -- "loads" --> [Backends]
    end
    
    [export_formats] --> [FormatSuffix]
    [PyPI] --> [AutoBackend]
    [DockerHub] --> [CloudGPU]
    
    [ModelClass] ["Model Class<br/>ultralytics/engine/model.py"]
    [Exporter] ["Exporter Class<br/>ultralytics/engine/exporter.py"]
    [export_formats] ["export_formats()<br/>ultralytics/engine/exporter.py"]
    [AutoBackend] ["AutoBackend Class<br/>ultralytics/nn/autobackend.py"]
    [Backends] ["nn/backends/ modules<br/>ultralytics/nn/autobackend.py"]
```

**Sources:** [ultralytics/engine/exporter.py:143-145](), [ultralytics/nn/autobackend.py:90-143](), [ultralytics/engine/model.py:31-81](), [pyproject.toml:26-37]()

## Export Formats and Optimization

The model export system is centered around the `Exporter` class, which handles the conversion of PyTorch weights into optimized runtimes [ultralytics/engine/exporter.py:143-210](). The `export_formats()` function defines the registry of supported formats, their file suffixes, and valid optimization arguments [ultralytics/engine/exporter.py:143-210](). The system supports precision levels including FP32, FP16, and INT8 via the `quantize` argument [ultralytics/engine/exporter.py:154-181]().

Specific export functions such as `torch2onnx` [ultralytics/utils/export/engine.py:80-123](), `torch2openvino` [ultralytics/utils/export/openvino.py:13-79](), and `onnx2saved_model` [ultralytics/utils/export/tensorflow.py:67-95]() handle the underlying library calls for format conversion and quantization.

For details, see [Export Formats and Optimization](#8.1).

### Supported Export Matrix

The following formats are supported for export via the CLI or Python API.

| Format | Argument | Suffix | Optimization Support |
|--------|----------|--------|----------------------|
| ONNX | `onnx` | `.onnx` | batch, dynamic, quantize, opset, simplify, nms |
| OpenVINO | `openvino` | `_openvino_model/` | batch, dynamic, quantize, nms |
| TensorRT | `engine` | `.engine` | batch, dynamic, quantize, simplify, nms |
| CoreML | `coreml` | `.mlpackage` | batch, dynamic, quantize, nms |
| LiteRT (TFLite) | `litert` | `.tflite` | batch, quantize, nms |
| NCNN | `ncnn` | `_ncnn_model/` | batch, quantize |
| IMX | `imx` | `_imx_model/` | int8, nms |
| Axelera | `axelera` | `_axelera_model/` | int8 |
| DeepX | `deepx` | `_deepx_model/` | int8 |

**Sources:** [ultralytics/engine/exporter.py:143-210](), [ultralytics/engine/exporter.py:5-27]()

## Docker Deployment

Ultralytics provides a comprehensive set of Docker images tailored for different hardware architectures and software environments. The primary image is `ultralytics/ultralytics:latest`, which is CUDA-optimized for YOLO single/multi-GPU training and inference, using `pytorch/pytorch:2.11.0-cuda12.8-cudnn9-runtime` as a base [docker/Dockerfile:3-7]().

For details, see [Docker Deployment](#8.2).

### Docker Image Hierarchy

The hierarchy is built from various base images to optimize for size (CPU-only) or performance (CUDA/Jetson).

```mermaid
graph TD
    [PyTorchBase] -- "FROM" --> [Latest]
    [PythonBase] -- "FROM" --> [CPUImg]
    [UbuntuBase] -- "FROM" --> [ARMImg]
    [L4TBase] -- "FROM" --> [Jetson]

    [Latest] ["ultralytics:latest<br/>CUDA 12.8 Runtime"]
    [CPUImg] ["ultralytics:latest-cpu<br/>Python 3.13 Slim"]
    [ARMImg] ["ultralytics:latest-arm64<br/>Ubuntu 24.04 ARM"]
    [Jetson] ["ultralytics:latest-jetson-jetpack6<br/>L4T R36.4.0"]
    
    [PyTorchBase] ["pytorch/pytorch:2.11.0-cuda12.8<br/>docker/Dockerfile"]
    [PythonBase] ["python:3.13-slim-trixie<br/>docker/Dockerfile-python"]
    [UbuntuBase] ["arm64v8/ubuntu:24.04<br/>docker/Dockerfile-arm64"]
    [L4TBase] ["nvcr.io/nvidia/l4t-jetpack:r36.4.0<br/>docker/Dockerfile-jetson-jetpack6"]
```

**Sources:** [docker/Dockerfile:7](), [docker/Dockerfile-cpu:7](), [docker/Dockerfile-arm64:9](), [docker/Dockerfile-python:6](), [docker/Dockerfile-jetson-jetpack6:7]()

## Platform-Specific Deployment

The repository includes specialized logic for various edge platforms. The `AutoBackend` system facilitates seamless transitions by dynamically mapping file extensions to backend classes such as `RKNNBackend`, `AxeleraBackend`, or `DeepXBackend` [ultralytics/nn/autobackend.py:145-169](). Specific Dockerfiles are provided for Jetson JetPack 4, 5, and 6 to ensure compatibility with NVIDIA's L4T (Linux for Tegra) runtimes [docker/Dockerfile-jetson-jetpack6:3-7](), [docker/Dockerfile-jetson-jetpack4:3-7]().

For details, see [Platform-Specific Deployment](#8.3).

### Hardware Support Summary

| Platform | Recommended Format | Acceleration Hardware |
|----------|--------------------|-----------------------|
| NVIDIA Jetson | TensorRT (`.engine`) | GPU, DLA [ultralytics/utils/export/engine.py:12]() |
| Raspberry Pi | NCNN (`_ncnn_model`) | ARM CPU (SIMD) [docker/Dockerfile-arm64:4]() |
| Intel Platforms | OpenVINO (`_openvino_model`) | CPU, iGPU, NPU [ultralytics/utils/export/openvino.py:13-22]() |
| Rockchip | RKNN (`_rknn_model`) | NPU [ultralytics/utils/export/rknn.py:1-10]() |
| Sony IMX500 | IMX (`_imx_model`) | On-chip AI [ultralytics/utils/export/imx.py:1-10]() |
| Axelera | Axelera (`_axelera_model`) | Metis NPU [ultralytics/engine/exporter.py:25]() |

**Sources:** [ultralytics/nn/autobackend.py:145-169](), [ultralytics/engine/exporter.py:5-27](), [docker/Dockerfile-jetson-jetpack6:4]()

## PyPI Package Publishing

The distribution of the `ultralytics` package is managed via `pyproject.toml`. The package includes essential dependencies like `numpy`, `opencv-python`, and `torch` [pyproject.toml:64-79](), with optional dependency groups for different export runtimes such as `export-tensorflow`, `export-coreml`, and `export-deepx` [pyproject.toml:82-141]().

For details, see [PyPI Package Publishing](#8.4).

### Automated Distribution Pipeline

The project uses `setuptools` as the build backend [pyproject.toml:21-23](). The version is managed dynamically [pyproject.toml:28](), typically defined in the package root [ultralytics/__init__.py:3](). Automated workflows trigger on version increments to build wheels and source distributions using trusted publishing via GitHub Actions OIDC.

**Sources:** [pyproject.toml:21-37](), [ultralytics/__init__.py:3]()

---

# Page: Export Formats and Optimization

# Export Formats and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/end2end-detection.md](docs/en/guides/end2end-detection.md)
- [docs/en/guides/export-non-yolo-models.md](docs/en/guides/export-non-yolo-models.md)
- [docs/en/integrations/axelera.md](docs/en/integrations/axelera.md)
- [docs/en/integrations/coreml.md](docs/en/integrations/coreml.md)
- [docs/en/integrations/deepx.md](docs/en/integrations/deepx.md)
- [docs/en/integrations/edge-tpu.md](docs/en/integrations/edge-tpu.md)
- [docs/en/integrations/executorch.md](docs/en/integrations/executorch.md)
- [docs/en/integrations/litert.md](docs/en/integrations/litert.md)
- [docs/en/integrations/mnn.md](docs/en/integrations/mnn.md)
- [docs/en/integrations/ncnn.md](docs/en/integrations/ncnn.md)
- [docs/en/integrations/onnx.md](docs/en/integrations/onnx.md)
- [docs/en/integrations/openvino.md](docs/en/integrations/openvino.md)
- [docs/en/integrations/paddlepaddle.md](docs/en/integrations/paddlepaddle.md)
- [docs/en/integrations/qnn.md](docs/en/integrations/qnn.md)
- [docs/en/integrations/rockchip-rknn.md](docs/en/integrations/rockchip-rknn.md)
- [docs/en/integrations/sony-imx500.md](docs/en/integrations/sony-imx500.md)
- [docs/en/integrations/tensorrt.md](docs/en/integrations/tensorrt.md)
- [docs/en/integrations/tf-graphdef.md](docs/en/integrations/tf-graphdef.md)
- [docs/en/integrations/tf-savedmodel.md](docs/en/integrations/tf-savedmodel.md)
- [docs/en/integrations/tfjs.md](docs/en/integrations/tfjs.md)
- [docs/en/integrations/tflite.md](docs/en/integrations/tflite.md)
- [docs/en/integrations/torchscript.md](docs/en/integrations/torchscript.md)
- [docs/en/reference/utils/export/tensorflow.md](docs/en/reference/utils/export/tensorflow.md)
- [docs/macros/export-args.md](docs/macros/export-args.md)
- [docs/macros/export-table.md](docs/macros/export-table.md)
- [docs/macros/predict-args.md](docs/macros/predict-args.md)
- [docs/macros/supported-tasks.md](docs/macros/supported-tasks.md)
- [docs/macros/train-args.md](docs/macros/train-args.md)
- [docs/macros/validation-args.md](docs/macros/validation-args.md)
- [ultralytics/nn/backends/__init__.py](ultralytics/nn/backends/__init__.py)
- [ultralytics/nn/backends/base.py](ultralytics/nn/backends/base.py)
- [ultralytics/nn/backends/qnn.py](ultralytics/nn/backends/qnn.py)
- [ultralytics/nn/backends/rknn.py](ultralytics/nn/backends/rknn.py)
- [ultralytics/nn/backends/tensorrt.py](ultralytics/nn/backends/tensorrt.py)
- [ultralytics/utils/export/__init__.py](ultralytics/utils/export/__init__.py)
- [ultralytics/utils/export/coreml.py](ultralytics/utils/export/coreml.py)
- [ultralytics/utils/export/engine.py](ultralytics/utils/export/engine.py)
- [ultralytics/utils/export/executorch.py](ultralytics/utils/export/executorch.py)
- [ultralytics/utils/export/imx.py](ultralytics/utils/export/imx.py)
- [ultralytics/utils/export/litert.py](ultralytics/utils/export/litert.py)
- [ultralytics/utils/export/mnn.py](ultralytics/utils/export/mnn.py)
- [ultralytics/utils/export/ncnn.py](ultralytics/utils/export/ncnn.py)
- [ultralytics/utils/export/onnx.py](ultralytics/utils/export/onnx.py)
- [ultralytics/utils/export/openvino.py](ultralytics/utils/export/openvino.py)
- [ultralytics/utils/export/qnn.py](ultralytics/utils/export/qnn.py)
- [ultralytics/utils/export/rknn.py](ultralytics/utils/export/rknn.py)
- [ultralytics/utils/export/tensorflow.py](ultralytics/utils/export/tensorflow.py)
- [ultralytics/utils/nms.py](ultralytics/utils/nms.py)

</details>



This page documents all supported model export formats in the Ultralytics YOLO codebase, the export argument system, per-format dependencies and constraints, and the internal pipeline that drives the `Exporter` class. It covers the implementation in `ultralytics/engine/exporter.py` and the related utilities in `ultralytics/utils/export/`.

---

## Export Format Registry

The `export_formats()` function in `ultralytics/engine/exporter.py` is the single source of truth for all supported formats. It returns a dictionary defining the capabilities, suffixes, and supported optimization arguments for each format. [ultralytics/engine/exporter.py:147-183]()

| Format | `format=` Argument | Output Suffix | CPU | GPU | Supported Arguments |
|---|---|---|---|---|---|
| PyTorch | *(none)* | `.pt` | ✅ | ✅ | — |
| TorchScript | `torchscript` | `.torchscript` | ✅ | ✅ | `imgsz`, `quantize`, `dynamic`, `nms`, `batch`, `device` |
| ONNX | `onnx` | `.onnx` | ✅ | ✅ | `imgsz`, `quantize`, `dynamic`, `simplify`, `opset`, `nms`, `batch`, `data`, `fraction`, `device` |
| OpenVINO | `openvino` | `_openvino_model/` | ✅ | ❌ | `imgsz`, `quantize`, `dynamic`, `nms`, `batch`, `data`, `fraction`, `device` |
| TensorRT | `engine` | `.engine` | ❌ | ✅ | `imgsz`, `quantize`, `dynamic`, `simplify`, `opset`, `workspace`, `nms`, `batch`, `data`, `fraction`, `device` |
| CoreML | `coreml` | `.mlpackage` | ✅ | ❌ | `imgsz`, `dynamic`, `quantize`, `nms`, `batch`, `device` |
| TF SavedModel | `saved_model` | `_saved_model/` | ✅ | ✅ | `imgsz`, `keras`, `quantize`, `opset`, `nms`, `batch`, `data`, `fraction`, `device` |
| TF GraphDef | `pb` | `.pb` | ✅ | ✅ | `imgsz`, `opset`, `batch`, `device` |
| LiteRT (TFLite) | `litert` | `.tflite` | ✅ | ❌ | `imgsz`, `quantize`, `batch`, `data`, `fraction`, `device` |
| TF Edge TPU | `edgetpu` | `_edgetpu.tflite` | ✅ | ❌ | `imgsz`, `quantize`, `opset`, `data`, `fraction`, `device` |
| PaddlePaddle | `paddle` | `_paddle_model/` | ✅ | ✅ | `imgsz`, `batch`, `device` |
| MNN | `mnn` | `.mnn` | ✅ | ✅ | `imgsz`, `batch`, `dynamic`, `quantize`, `simplify`, `opset`, `nms`, `device` |
| NCNN | `ncnn` | `_ncnn_model/` | ✅ | ✅ | `imgsz`, `quantize`, `batch`, `device` |
| IMX500 | `imx` | `_imx_model/` | ✅ | ✅ | `imgsz`, `quantize`, `data`, `fraction`, `nms`, `device` |
| Rockchip RKNN | `rknn` | `_rknn_model/` | ❌ | ❌ | `imgsz`, `batch`, `name`, `quantize`, `simplify`, `opset`, `data`, `fraction`, `device` |
| ExecuTorch | `executorch` | `_executorch_model/` | ✅ | ❌ | `imgsz`, `batch`, `device` |
| Axelera | `axelera` | `_axelera_model/` | ❌ | ❌ | `imgsz`, `batch`, `quantize`, `data`, `fraction`, `device` |
| DeepX | `deepx` | `_deepx_model/` | ✅ | ✅ | `imgsz`, `quantize`, `simplify`, `opset`, `data`, `optimize`, `device` |
| Qualcomm QNN | `qnn` | `_qnn.onnx` | ✅ | ✅ | `imgsz`, `batch`, `name`, `quantize`, `simplify`, `opset`, `data`, `fraction`, `device` |

Sources: [ultralytics/engine/exporter.py:147-183](), [docs/macros/export-table.md:3-25]()

---

## Exporter Class Architecture

The `Exporter` class handles the transition from a PyTorch `nn.Module` to various deployment-ready formats. It utilizes a registry-based dispatch system where each format has a corresponding `export_*` method.

**Diagram: Exporter Class and Functional Registry**

```mermaid
classDiagram
    class Exporter {
        +args: SimpleNamespace
        +callbacks: dict
        +im: Tensor
        +model: Module
        +file: Path
        +output_shape: tuple
        +metadata: dict
        +device: device
        +imgsz: list
        +__call__(model) str
        +get_int8_calibration_dataloader(prefix) DataLoader
        +export_torchscript() Path
        +export_onnx() str
        +export_openvino() Path
        +export_engine(dla) Path
        +export_coreml() Path
        +export_saved_model() tuple
        +export_pb(keras_model) Path
        +export_litert() Path
        +export_edgetpu(tflite_model) Path
        +export_paddle() Path
        +export_mnn() Path
        +export_ncnn() Path
        +export_imx() Path
        +export_rknn() Path
        +export_executorch() Path
        +export_axelera() Path
        +export_deepx() Path
        +export_qnn() Path
    }
    class export_formats {
        <<function>>
        returns dict with Format/Argument/Suffix/CPU/GPU/Arguments
    }
    class validate_args {
        <<function>>
        checks args against valid_args list per format
    }
    class try_export {
        <<decorator>>
        wraps export methods with timing and error logging
    }
    class NMSModel {
        <<wrapper>>
        wraps model for NMS-embedded export
    }
    Exporter --> export_formats : "consults on __call__"
    Exporter --> validate_args : "calls on __call__"
    Exporter --> try_export : "decorates all export_ methods"
    Exporter --> NMSModel : "wraps model when nms=True"
```

Sources: [ultralytics/engine/exporter.py:14-145](), [ultralytics/engine/exporter.py:147-183](), [ultralytics/engine/exporter.py:214-256](), [ultralytics/engine/exporter.py:259-642]()

---

## Export Pipeline

The export process is initiated via `Exporter.__call__`, which performs validation, model preparation (fusing and evaluation mode), and dispatches to the appropriate backend. [ultralytics/engine/exporter.py:323-642]()

**Diagram: Model Export Data Flow**

```mermaid
flowchart TD
    A["Exporter.__call__(model)"] --> B["Normalize format string\n(e.g., litert to litert)"]
    B --> C["Lookup export_formats()\nIdentify target device"]
    C --> D["validate_args(fmt, args)"]
    D --> E["Prepare model:\ndeepcopy -> eval() -> fuse()"]
    E --> F["Build dummy input tensor 'im'\n(batch, ch, H, W)"]
    F --> G["Dry runs (x2) to compute 'output_shape'"]
    G --> H["Populate 'metadata' dict\n(stride, task, names, etc.)"]
    H --> I["Dispatch to export_FORMAT() method"]
    I --> J["Format-specific optimization\n(Quantization, Layer Fusion)"]
    J --> K["Return path to final artifact"]
```

Sources: [ultralytics/engine/exporter.py:323-642]()

---

## Export Arguments and Precision

Export behavior is controlled by several key arguments that impact performance and compatibility.

| Argument | Type | Default | Description |
|---|---|---|---|
| `format` | `str` | `"torchscript"` | Target format (e.g., `'onnx'`, `'engine'`, `'litert'`). [docs/macros/export-args.md:3]() |
| `name` | `str` | `None` | Hardware target name for Hailo, RKNN, Ascend, or QNN. [docs/macros/export-args.md:4]() |
| `imgsz` | `int/tuple`| `640` | Desired image size for model input. [docs/macros/export-args.md:5]() |
| `quantize` | `int/str` | `None` | Unified precision control: `16` (FP16), `8` (INT8), or strings like `"w8a8"`. [docs/macros/export-args.md:8]() |
| `dynamic` | `bool` | `False` | Allows dynamic input sizes for supported formats. [docs/macros/export-args.md:9]() |
| `simplify` | `bool` | `True` | Simplifies the model graph for ONNX-based exports. [docs/macros/export-args.md:10]() |
| `nms` | `bool` | `False` | Adds Non-Maximum Suppression (NMS) to the exported model. [docs/macros/export-args.md:13]() |
| `data` | `str` | `None` | Path to dataset configuration for INT8 calibration. [docs/macros/export-args.md:14]() |
| `fraction` | `float` | `1.0` | Fraction of dataset to use for INT8 calibration. [docs/macros/export-args.md:15]() |

**Precision Control Notes:**
- The `quantize` argument replaces legacy `half` and `int8` flags. `quantize=16` corresponds to FP16, while `quantize=8` corresponds to INT8/PTQ. [docs/macros/export-args.md:8]()
- `quantize=8` requires a calibration dataset (`data`) for formats like OpenVINO, TensorRT, CoreML, and LiteRT. [ultralytics/utils/export/engine.py:152-153]()

Sources: [docs/macros/export-args.md:1-24](), [ultralytics/engine/exporter.py:421-452]()

---

## Format-Specific Implementation Details

### ONNX and TensorRT
- **ONNX:** Uses `torch.onnx.export`. The `best_onnx_opset` function determines the optimal opset based on the PyTorch version, capping at 18 for static INT8 quantization compatibility. [ultralytics/utils/export/engine.py:51-76](), [ultralytics/utils/export/engine.py:79-123]()
- **TensorRT:** Uses NVIDIA ModelOpt for precision conversion in TensorRT 11+ (strongly-typed). FP16 is applied via AutoCast, and INT8 via Q/DQ nodes with calibration. [ultralytics/utils/export/engine.py:126-171]()

### Sony IMX500
- **Implementation:** Designed for the Raspberry Pi AI Camera featuring on-chip AI. Supports YOLOv8n and YOLO11n scales only. [docs/en/integrations/sony-imx500.md:9-13](), [docs/en/integrations/sony-imx500.md:40]()
- **Workflow:** Exports with Post-Training Quantization (PTQ) by default using a calibration dataset. [docs/en/integrations/sony-imx500.md:66]()
- **Constraint:** Semantic segmentation, OBB, and depth estimation models are not supported for IMX export. [docs/en/integrations/sony-imx500.md:40-41]()

### Rockchip RKNN
- **Hardware:** Targets Rockchip NPUs (RK3588, RK3566, etc.) using the `rknn-toolkit2`. [docs/en/integrations/rockchip-rknn.md:18](), [docs/en/integrations/rockchip-rknn.md:26]()
- **Quantization:** Supports FP16 (`quantize=16`) and INT8 (`quantize=8`) with calibration data. [docs/en/integrations/rockchip-rknn.md:79]()
- **Constraint:** Export must be performed on an X86-based Linux PC; ARM64 export is not supported. [docs/en/integrations/rockchip-rknn.md:54-56]()

### Axelera AI
- **Implementation:** Integrates with the Voyager SDK to compile models for the Metis® AIPU. [docs/en/integrations/axelera.md:9]()
- **Hardware:** Metis AIPU delivers up to 856 TOPS with low power consumption. [docs/en/integrations/axelera.md:13]()
- **Process:** Quantizes and compiles models into `.axm` artifacts. [ultralytics/utils/export/axelera.py:25-87]()

### Qualcomm QNN
- **Target:** Snapdragon CPU, Adreno GPU, and Hexagon NPU (HTP). [docs/en/integrations/qnn.md:10]()
- **Format:** Compiles locally to a QNN context binary embedded in a `*_qnn.onnx` file using `onnxruntime-qnn`. [docs/en/integrations/qnn.md:43]()
- **Quantization:** Typically uses 16-bit activations and INT8 weights (`w8a16`) for optimal Hexagon NPU performance. [docs/en/integrations/qnn.md:37]()

### CoreML
- **Target:** Apple Neural Engine (ANE) across iOS and macOS devices. [docs/en/integrations/coreml.md:9]()
- **Format:** Produces an `.mlpackage` bundle in the modern **ML Program** format. [docs/en/integrations/coreml.md:41]()
- **Performance:** YOLO26n detection runs in ~3.2 ms on iPhone 17 Pro using ANE. [docs/en/integrations/coreml.md:63]()

---

## End-to-End NMS-Free Inference

YOLO26 introduces a dual-head architecture that allows for NMS-free (end-to-end) inference by default. [docs/en/guides/end2end-detection.md:24-26]()

- **Output Shape:** `(N, 300, 6)` for detection, formatted as `[x1, y1, x2, y2, confidence, class_id]`. [docs/en/guides/end2end-detection.md:30-42]()
- **Benefit:** Simplifies deployment by removing the need for external NMS logic in runtimes like ONNX Runtime or TensorRT. [docs/en/guides/end2end-detection.md:12]()
- **Fallback:** Some formats (NCNN, RKNN, PaddlePaddle, ExecuTorch, IMX) may fall back to traditional one-to-many output due to operator constraints. [docs/en/guides/end2end-detection.md:22]()

Sources: [docs/en/guides/end2end-detection.md:8-44]()

---

## Metadata and AutoBackend Integration

Every exported model contains embedded metadata (stride, task, class names, etc.). This allows the `AutoBackend` class to load any format and perform inference without the original `.pt` file. [ultralytics/engine/exporter.py:554-575]()

**Diagram: System-to-Code Metadata Mapping**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        direction TB
        N1["Model Properties"]
        N2["Input Constraints"]
        N3["Class Labels"]
        N4["Task Type"]
    end

    subgraph "Code Entity Space (ultralytics/engine/exporter.py)"
        direction TB
        C1["Exporter.metadata['stride']"]
        C2["Exporter.metadata['imgsz']"]
        C3["Exporter.metadata['names']"]
        C4["Exporter.metadata['task']"]
    end

    N1 -- "maps to" --> C1
    N2 -- "maps to" --> C2
    N3 -- "maps to" --> C3
    N4 -- "maps to" --> C4
```

Sources: [ultralytics/engine/exporter.py:554-575](), [ultralytics/engine/exporter.py:14-145]()

---

## Benchmarking Performance

The `benchmark()` utility automates the evaluation of speed and accuracy across all supported formats to help users select the optimal deployment target.

**Key Metrics Tracked:**
- **Accuracy (mAP):** Performance on the validation set.
- **Inference Speed:** Latency measured in milliseconds per image.
- **Optimization Impact:** Effects of Layer Fusion and Precision Calibration (INT8/FP16).

Sources: [docs/en/integrations/coreml.md:61-69](), [docs/en/integrations/openvino.md:110-117](), [ultralytics/engine/exporter.py:147-183]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/create-export-env.py](.github/scripts/create-export-env.py)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-arm64](docker/Dockerfile-arm64)
- [docker/Dockerfile-conda](docker/Dockerfile-conda)
- [docker/Dockerfile-cpu](docker/Dockerfile-cpu)
- [docker/Dockerfile-export](docker/Dockerfile-export)
- [docker/Dockerfile-jetson-jetpack4](docker/Dockerfile-jetson-jetpack4)
- [docker/Dockerfile-jetson-jetpack5](docker/Dockerfile-jetson-jetpack5)
- [docker/Dockerfile-jetson-jetpack6](docker/Dockerfile-jetson-jetpack6)
- [docker/Dockerfile-jupyter](docker/Dockerfile-jupyter)
- [docker/Dockerfile-python](docker/Dockerfile-python)
- [docker/Dockerfile-python-export](docker/Dockerfile-python-export)
- [docker/Dockerfile-runner](docker/Dockerfile-runner)
- [docker/Dockerfile-runner-cpu](docker/Dockerfile-runner-cpu)

</details>



This page documents the full set of Docker images published by Ultralytics, their base image dependency chains, build commands, and run commands for each target platform. These images support a wide range of environments including GPU training, CPU inference, ARM64 devices, NVIDIA Jetson platforms, Conda environments, JupyterLab, and CI runners.

For platform-specific deployment steps beyond Docker (e.g., TensorRT on Jetson, NCNN on Raspberry Pi), see section 8.3. For the CI/CD workflow that builds and publishes these images, see section 11.1.

---

## Image Catalog

All images are published to DockerHub under the `ultralytics/ultralytics` repository.

| Image Tag | Dockerfile | Base Image | Primary Use |
|---|---|---|---|
| `latest` | `docker/Dockerfile` | `pytorch/pytorch:2.11.0-cuda12.8-cudnn9-runtime` | GPU training and inference (single/multi-GPU) |
| `latest-cpu` | `docker/Dockerfile-cpu` | `ultralytics/ultralytics:latest-python` | CPU-only inference |
| `latest-python` | `docker/Dockerfile-python` | `python:3.13-slim-trixie` | Lightweight inference, CPU PyTorch |
| `latest-python-export` | `docker/Dockerfile-python-export` | `ultralytics/ultralytics:latest-python` | Model export with EdgeTPU, NCNN, IMX support |
| `latest-export` | `docker/Dockerfile-export` | `ultralytics/ultralytics:latest` | GPU-accelerated model export benchmarks |
| `latest-arm64` | `docker/Dockerfile-arm64` | `arm64v8/ubuntu:24.04` | Apple M-series, Raspberry Pi, other ARM64 |
| `latest-conda` | `docker/Dockerfile-conda` | `continuumio/miniconda3:latest` | Conda-based installs |
| `latest-jupyter` | `docker/Dockerfile-jupyter` | `ultralytics/ultralytics:latest-python` | Interactive JupyterLab development |
| `latest-jetson-jetpack6` | `docker/Dockerfile-jetson-jetpack6` | `nvcr.io/nvidia/l4t-jetpack:r36.4.0` | Jetson AGX Orin, Orin NX, Orin Nano (JetPack 6.1) |
| `latest-jetson-jetpack5` | `docker/Dockerfile-jetson-jetpack5` | `nvcr.io/nvidia/l4t-jetpack:r35.4.1` | Jetson Xavier NX, AGX Xavier, AGX Orin (JetPack 5.1.2) |
| `latest-jetson-jetpack4` | `docker/Dockerfile-jetson-jetpack4` | `nvcr.io/nvidia/l4t-cuda:10.2.460-runtime` | Jetson Nano, TX2, Xavier NX, AGX Xavier (JetPack 4.x) |
| `latest-runner` | `docker/Dockerfile-runner` | `ultralytics/ultralytics:latest` | GitHub Actions self-hosted CI runner (GPU) |
| `latest-runner-cpu` | `docker/Dockerfile-runner-cpu` | `ultralytics/ultralytics:latest-cpu` | GitHub Actions self-hosted CI runner (CPU) |

Sources: [docker/Dockerfile:7](), [docker/Dockerfile-cpu:7](), [docker/Dockerfile-python:6](), [docker/Dockerfile-python-export:7](), [docker/Dockerfile-export:7](), [docker/Dockerfile-arm64:9](), [docker/Dockerfile-conda:7](), [docker/Dockerfile-jetson-jetpack6:7](), [docker/Dockerfile-jetson-jetpack5:7](), [docker/Dockerfile-jetson-jetpack4:7](), [docker/Dockerfile-runner:7](), [docker/Dockerfile-runner-cpu:7]()

---

## Base Image Dependency Chain

The following diagram shows how the Ultralytics images build on top of each other and their upstream base images.

**Image Dependency Graph**

```mermaid
graph TD
  pytorch["pytorch/pytorch:2.11.0-cuda12.8-cudnn9-runtime"]
  slim["python:3.13-slim-trixie"]
  ubuntu_arm["arm64v8/ubuntu:24.04"]
  miniconda["continuumio/miniconda3:latest"]
  l4t_jp6["nvcr.io/nvidia/l4t-jetpack:r36.4.0"]
  l4t_jp5["nvcr.io/nvidia/l4t-jetpack:r35.4.1"]
  l4t_jp4["nvcr.io/nvidia/l4t-cuda:10.2.460-runtime"]

  latest["ultralytics/ultralytics:latest\n(Dockerfile)"]
  cpu["ultralytics/ultralytics:latest-cpu\n(Dockerfile-cpu)"]
  python["ultralytics/ultralytics:latest-python\n(Dockerfile-python)"]
  export_py["ultralytics/ultralytics:latest-python-export\n(Dockerfile-python-export)"]
  export_gpu["ultralytics/ultralytics:latest-export\n(Dockerfile-export)"]
  arm64["ultralytics/ultralytics:latest-arm64\n(Dockerfile-arm64)"]
  conda["ultralytics/ultralytics:latest-conda\n(Dockerfile-conda)"]
  jupyter["ultralytics/ultralytics:latest-jupyter\n(Dockerfile-jupyter)"]
  jp6["ultralytics/ultralytics:latest-jetson-jetpack6\n(Dockerfile-jetson-jetpack6)"]
  jp5["ultralytics/ultralytics:latest-jetson-jetpack5\n(Dockerfile-jetson-jetpack5)"]
  jp4["ultralytics/ultralytics:latest-jetson-jetpack4\n(Dockerfile-jetson-jetpack4)"]
  runner["ultralytics/ultralytics:latest-runner\n(Dockerfile-runner)"]
  runner_cpu["ultralytics/ultralytics:latest-runner-cpu\n(Dockerfile-runner-cpu)"]

  pytorch --> latest
  slim --> python
  python --> cpu
  python --> jupyter
  python --> export_py
  latest --> export_gpu
  ubuntu_arm --> arm64
  miniconda --> conda
  l4t_jp6 --> jp6
  l4t_jp5 --> jp5
  l4t_jp4 --> jp4
  latest --> runner
  cpu --> runner_cpu
```

Sources: [docker/Dockerfile:7](), [docker/Dockerfile-cpu:7](), [docker/Dockerfile-python:6](), [docker/Dockerfile-python-export:7](), [docker/Dockerfile-export:7](), [docker/Dockerfile-arm64:9](), [docker/Dockerfile-conda:7](), [docker/Dockerfile-jetson-jetpack6:7](), [docker/Dockerfile-jetson-jetpack5:7](), [docker/Dockerfile-jetson-jetpack4:7](), [docker/Dockerfile-runner:7](), [docker/Dockerfile-runner-cpu:7]()

---

## Image Details

### `latest` — GPU Image

**Dockerfile:** `docker/Dockerfile`

Built on top of `pytorch/pytorch:2.11.0-cuda12.8-cudnn9-runtime`, this is the primary image for GPU-accelerated single- and multi-GPU training and inference.

**Key environment variables:**

| Variable | Value | Purpose |
|---|---|---|
| `MKL_THREADING_LAYER` | `GNU` | Avoids DDP incompatibility with `libgomp` [docker/Dockerfile:17]() |
| `OMP_NUM_THREADS` | `1` | Controls OpenMP thread count [docker/Dockerfile:18]() |
| `TF_CPP_MIN_LOG_LEVEL` | `3` | Suppresses TensorFlow log noise [docker/Dockerfile:19]() |
| `TORCH_CPP_LOG_LEVEL` | `ERROR` | Suppresses PyTorch C++ log noise [docker/Dockerfile:20]() |

**Notable install steps:**
- System packages: `gcc git zip unzip wget curl htop libgl1 libglib2.0-0 gnupg libsm6` [docker/Dockerfile:32]()
- Python packages via `uv`: `ultralytics` (editable install), `albumentations`, `faster-coco-eval` [docker/Dockerfile:45-46]()
- Pre-downloaded model weight: `yolo26n.pt` [docker/Dockerfile:42]()

**Build and run commands:**
```bash
t=ultralytics/ultralytics:latest
docker build -f docker/Dockerfile -t $t .
# Run with CDI device support (Docker >= 28.2.0)
docker run -it --ipc=host --device nvidia.com/gpu=all $t
```

Sources: [docker/Dockerfile:1-60]()

---

### `latest-python` — Lightweight Python Image

**Dockerfile:** `docker/Dockerfile-python`

Minimal CPU-only image built on `python:3.13-slim-trixie` [docker/Dockerfile-python:6](). Installs PyTorch from the CPU-only wheel index (`https://download.pytorch.org/whl/cpu`) with `opencv-python` replaced by `opencv-python-headless` in `pyproject.toml` [docker/Dockerfile-python:33-41]().

**Build and run commands:**
```bash
t=ultralytics/ultralytics:latest-python
docker build -f docker/Dockerfile-python -t $t .
docker run -it --ipc=host $t
```

Sources: [docker/Dockerfile-python:1-50]()

---

### `latest-python-export` — Model Export Image

**Dockerfile:** `docker/Dockerfile-python-export`

Extends `latest-python` with tools for model conversion. It includes `default-jre-headless` for Sony IMX export [docker/Dockerfile-python-export:13]() and pre-installs `paddlepaddle` and `x2paddle` [docker/Dockerfile-python-export:21]().

Sources: [docker/Dockerfile-python-export:1-31]()

---

### `latest-export` — GPU Export Image

**Dockerfile:** `docker/Dockerfile-export`

Derivative of `latest` optimized for testing and benchmarks of all export formats. It pins `numpy==1.26.4` for TensorFlow compatibility and `onnxruntime-gpu<1.27.0` to maintain CUDA 12 support [docker/Dockerfile-export:13-14]().

Sources: [docker/Dockerfile-export:1-26]()

---

### `latest-arm64` — ARM64 Image

**Dockerfile:** `docker/Dockerfile-arm64`

Built on `arm64v8/ubuntu:24.04` [docker/Dockerfile-arm64:9](), compatible with Apple M-series, Raspberry Pi, and other aarch64 targets. Installs packages from the `[export]` extras group using the CPU-only PyTorch index [docker/Dockerfile-arm64:42]().

**Build and run commands:**
```bash
t=ultralytics/ultralytics:latest-arm64
docker build --platform linux/arm64 -f docker/Dockerfile-arm64 -t $t .
docker run -it --ipc=host $t
```

Sources: [docker/Dockerfile-arm64:1-55]()

---

### `latest-jetson-jetpack6` — JetPack 6 Image

**Dockerfile:** `docker/Dockerfile-jetson-jetpack6`

Supports JetPack 6.1 for YOLO on Orin series. Installs `cudss` [docker/Dockerfile-jetson-jetpack6:27]() and specific aarch64 wheels for `onnxruntime-gpu`, `torch-2.10.0`, and `torchvision-0.25.0` [docker/Dockerfile-jetson-jetpack6:51-53](). It also upgrades TensorRT to 10.7.0 to resolve specific end-to-end build issues [docker/Dockerfile-jetson-jetpack6:31-38]().

**Build and run commands:**
```bash
t=ultralytics/ultralytics:latest-jetson-jetpack6
docker build --platform linux/arm64 -f docker/Dockerfile-jetson-jetpack6 -t $t .
docker run -it --ipc=host --runtime=nvidia $t
```

Sources: [docker/Dockerfile-jetson-jetpack6:1-65]()

---

### `latest-runner` & `latest-runner-cpu` — CI Runners

**Dockerfiles:** `docker/Dockerfile-runner`, `docker/Dockerfile-runner-cpu`

These images are used for self-hosted GitHub Actions. They download the GitHub Actions runner (version `2.334.0`) [docker/Dockerfile-runner:12](), [docker/Dockerfile-runner-cpu:12]() and use an `ENTRYPOINT` that automatically configures and starts the runner [docker/Dockerfile-runner:33](), [docker/Dockerfile-runner-cpu:34]().

**Runner Configuration:**
- `latest-runner`: Registers with label `gpu-latest` [docker/Dockerfile-runner:33]().
- `latest-runner-cpu`: Registers with label `cpu-latest` [docker/Dockerfile-runner-cpu:34]().

Sources: [docker/Dockerfile-runner:1-43](), [docker/Dockerfile-runner-cpu:1-42]()

---

## Common Configuration Applied to All Images

The following patterns are applied consistently across most Dockerfiles:

**Dockerfile build logic flow:**

```mermaid
flowchart TD
  A["FROM base_image"] --> B["ENV: PYTHONUNBUFFERED=1\nPIP_BREAK_SYSTEM_PACKAGES=1"]
  B --> C["ADD Arial.ttf + Arial.Unicode.ttf\n-> /root/.config/Ultralytics/"]
  C --> D["apt-get install\n(git, zip, wget, curl, libgl1, libglib2.0-0)"]
  D --> E["WORKDIR /ultralytics"]
  E --> F["COPY . ."]
  F --> G["sed: opencv-python -> opencv-python-headless"]
  G --> H["ADD yolo26n.pt ."]
  H --> I["uv pip install -e ."]
  I --> J["rm -rf /root/.config/Ultralytics/persistent_cache.json"]
```

Key substitutions made in every Dockerfile:
- `pyproject.toml` replaces `opencv-python` with `opencv-python-headless` (avoids Qt dependency issues in headless containers) [docker/Dockerfile:41]().
- `persistent_cache.json` is removed to avoid stale cache in the final image layer [docker/Dockerfile:46]().

Sources: [docker/Dockerfile:41-46](), [docker/Dockerfile-arm64:37-46](), [docker/Dockerfile-python:33-41]()

---

## Running Containers

### GPU Support Prerequisites

GPU-enabled containers require the **NVIDIA Container Toolkit** on the host. Modern Docker versions (>= 28.2.0) with Toolkit >= 1.18 use the **CDI (Container Device Interface)** via the `--device` flag [docker/Dockerfile:58]().

### Volume Mounting and IPC

The `--ipc=host` flag is recommended to prevent shared memory issues during training, especially with multiple workers [docker/Dockerfile:54]().

**Run Examples:**
```bash
# GPU (all devices using CDI)
docker run -it --ipc=host --device nvidia.com/gpu=all ultralytics/ultralytics:latest

# GPU (subset of devices)
docker run -it --ipc=host --device nvidia.com/gpu=2 --device nvidia.com/gpu=3 ultralytics/ultralytics:latest

# With volume mount for datasets
docker run -it --ipc=host -v "$PWD/shared/datasets:/datasets" ultralytics/ultralytics:latest-cpu
```

Sources: [docker/Dockerfile:54-57](), [docker/Dockerfile-cpu:18-19]()

---

## Dockerfile to Image Tag Mapping

**Summary diagram mapping Dockerfiles to DockerHub tags:**

```mermaid
graph LR
  subgraph "docker/ directory"
    df["Dockerfile"]
    dfcpu["Dockerfile-cpu"]
    dfpy["Dockerfile-python"]
    dfexp_py["Dockerfile-python-export"]
    dfexp_gpu["Dockerfile-export"]
    dfarm["Dockerfile-arm64"]
    dfconda["Dockerfile-conda"]
    dfjup["Dockerfile-jupyter"]
    dfjp6["Dockerfile-jetson-jetpack6"]
    dfjp5["Dockerfile-jetson-jetpack5"]
    dfjp4["Dockerfile-jetson-jetpack4"]
    dfrun["Dockerfile-runner"]
    dfruncpu["Dockerfile-runner-cpu"]
  end

  subgraph "ultralytics/ultralytics on DockerHub"
    t1["latest"]
    t2["latest-cpu"]
    t3["latest-python"]
    t4["latest-python-export"]
    t5["latest-export"]
    t6["latest-arm64"]
    t7["latest-conda"]
    t8["latest-jupyter"]
    t9["latest-jetson-jetpack6"]
    t10["latest-jetson-jetpack5"]
    t11["latest-jetson-jetpack4"]
    t12["latest-runner"]
    t13["latest-runner-cpu"]
  end

  df --> t1
  dfcpu --> t2
  dfpy --> t3
  dfexp_py --> t4
  dfexp_gpu --> t5
  dfarm --> t6
  dfconda --> t7
  dfjup --> t8
  dfjp6 --> t9
  dfjp5 --> t10
  dfjp4 --> t11
  dfrun --> t12
  dfruncpu --> t13
```

Sources: [docker/Dockerfile:3](), [docker/Dockerfile-cpu:3](), [docker/Dockerfile-python:3](), [docker/Dockerfile-python-export:3](), [docker/Dockerfile-export:3](), [docker/Dockerfile-arm64:3](), [docker/Dockerfile-conda:3](), [docker/Dockerfile-jetson-jetpack6:3](), [docker/Dockerfile-jetson-jetpack5:3](), [docker/Dockerfile-jetson-jetpack4:3](), [docker/Dockerfile-runner:3](), [docker/Dockerfile-runner-cpu:3]()

---

# Page: Platform-Specific Deployment

# Platform-Specific Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/en/guides/azureml-quickstart.md](docs/en/guides/azureml-quickstart.md)
- [docs/en/guides/conda-quickstart.md](docs/en/guides/conda-quickstart.md)
- [docs/en/guides/coral-edge-tpu-on-raspberry-pi.md](docs/en/guides/coral-edge-tpu-on-raspberry-pi.md)
- [docs/en/guides/deepstream-nvidia-jetson.md](docs/en/guides/deepstream-nvidia-jetson.md)
- [docs/en/guides/dlstreamer-intel.md](docs/en/guides/dlstreamer-intel.md)
- [docs/en/guides/docker-quickstart.md](docs/en/guides/docker-quickstart.md)
- [docs/en/guides/isolating-segmentation-objects.md](docs/en/guides/isolating-segmentation-objects.md)
- [docs/en/guides/kfold-cross-validation.md](docs/en/guides/kfold-cross-validation.md)
- [docs/en/guides/modal-quickstart.md](docs/en/guides/modal-quickstart.md)
- [docs/en/guides/nvidia-dali.md](docs/en/guides/nvidia-dali.md)
- [docs/en/guides/nvidia-jetson.md](docs/en/guides/nvidia-jetson.md)
- [docs/en/guides/raspberry-pi.md](docs/en/guides/raspberry-pi.md)
- [docs/en/guides/ros-quickstart.md](docs/en/guides/ros-quickstart.md)
- [docs/en/guides/triton-inference-server.md](docs/en/guides/triton-inference-server.md)
- [docs/en/guides/view-results-in-terminal.md](docs/en/guides/view-results-in-terminal.md)
- [docs/en/guides/yolo26-training-recipe.md](docs/en/guides/yolo26-training-recipe.md)
- [docs/en/integrations/clearml.md](docs/en/integrations/clearml.md)
- [docs/en/integrations/dvc.md](docs/en/integrations/dvc.md)
- [docs/en/integrations/edge-tpu.md](docs/en/integrations/edge-tpu.md)
- [docs/en/integrations/onnx.md](docs/en/integrations/onnx.md)
- [docs/en/integrations/openvino.md](docs/en/integrations/openvino.md)
- [docs/en/integrations/rockchip-rknn.md](docs/en/integrations/rockchip-rknn.md)
- [docs/en/integrations/sony-imx500.md](docs/en/integrations/sony-imx500.md)
- [docs/en/integrations/tensorboard.md](docs/en/integrations/tensorboard.md)
- [docs/en/integrations/tensorrt.md](docs/en/integrations/tensorrt.md)
- [docs/en/integrations/tf-graphdef.md](docs/en/integrations/tf-graphdef.md)
- [docs/en/integrations/tf-savedmodel.md](docs/en/integrations/tf-savedmodel.md)
- [docs/en/integrations/tfjs.md](docs/en/integrations/tfjs.md)
- [docs/en/integrations/tflite.md](docs/en/integrations/tflite.md)
- [docs/en/quickstart.md](docs/en/quickstart.md)
- [docs/en/reference/nn/backends/base.md](docs/en/reference/nn/backends/base.md)
- [docs/en/yolov5/environments/docker-image-quickstart-tutorial.md](docs/en/yolov5/environments/docker-image-quickstart-tutorial.md)
- [docs/en/yolov5/tutorials/multi-gpu-training.md](docs/en/yolov5/tutorials/multi-gpu-training.md)
- [docs/macros/supported-tasks.md](docs/macros/supported-tasks.md)
- [ultralytics/nn/backends/ascend.py](ultralytics/nn/backends/ascend.py)
- [ultralytics/nn/backends/coreml.py](ultralytics/nn/backends/coreml.py)
- [ultralytics/nn/backends/executorch.py](ultralytics/nn/backends/executorch.py)
- [ultralytics/nn/backends/litert.py](ultralytics/nn/backends/litert.py)
- [ultralytics/nn/backends/ncnn.py](ultralytics/nn/backends/ncnn.py)
- [ultralytics/nn/backends/onnx.py](ultralytics/nn/backends/onnx.py)
- [ultralytics/nn/backends/openvino.py](ultralytics/nn/backends/openvino.py)
- [ultralytics/nn/backends/paddle.py](ultralytics/nn/backends/paddle.py)
- [ultralytics/nn/backends/tensorflow.py](ultralytics/nn/backends/tensorflow.py)
- [ultralytics/utils/triton.py](ultralytics/utils/triton.py)

</details>



## Purpose and Scope

This document explains deployment strategies for YOLO models across diverse hardware platforms: NVIDIA Jetson embedded devices, Raspberry Pi single-board computers, Sony IMX500 on-chip AI sensors, Intel OpenVINO-compatible hardware, Rockchip RKNN, Axelera Metis, and Triton Inference Server. Each platform requires specific export formats, runtime optimizations, and hardware acceleration techniques. For the complete list of export formats, see page 8.1.

## Platform-Specific Deployment Overview

YOLO models deploy across diverse hardware platforms through platform-optimized export formats and runtime frameworks. The deployment pipeline transforms PyTorch models into formats that leverage platform-specific accelerators.

### Platform Export Formats and Acceleration

Titled: Deployment Ecosystem Mapping

```mermaid
graph TB
    subgraph "Source Model"
        PT["PyTorch Model<br/>yolo26n.pt"]
    end
    
    subgraph "Export Formats"
        TensorRT["TensorRT<br/>.engine"]
        NCNN["NCNN<br/>_ncnn_model"]
        OpenVINO["OpenVINO<br/>_openvino_model"]
        IMX["Sony IMX500<br/>_imx_model"]
        EdgeTPU["Edge TPU<br/>_edgetpu.tflite"]
        RKNN["Rockchip<br/>.rknn"]
        Axelera["Axelera<br/>.hbm"]
    end
    
    subgraph "NVIDIA Platforms"
        JetPackSDK["JetPack SDK<br/>JP4/5/6/7"]
        Triton["Triton Inference Server"]
        TensorRTEngine["TensorRT Engine"]
    end
    
    subgraph "Edge Ecosystem"
        RaspbianOS["Raspberry Pi OS<br/>Bookworm"]
        NCNNRuntime["NCNN Runtime"]
        AICamera["Pi AI Camera<br/>Sony IMX500"]
        Coral["Coral USB Accelerator"]
        Metis["Axelera Metis AIPU"]
    end
    
    subgraph "Intel Hardware"
        IntelCPU["Intel CPU<br/>intel:cpu"]
        IntelGPU["Intel GPU<br/>intel:gpu"]
        IntelNPU["Intel NPU<br/>intel:npu"]
        OVRuntime["OpenVINO Runtime"]
    end
    
    PT --> TensorRT
    PT --> NCNN
    PT --> OpenVINO
    PT --> IMX
    PT --> EdgeTPU
    PT --> Axelera
    
    TensorRT --> JetPackSDK
    TensorRT --> Triton
    JetPackSDK --> TensorRTEngine
    
    NCNN --> RaspbianOS
    RaspbianOS --> NCNNRuntime
    
    IMX --> AICamera
    EdgeTPU --> Coral
    Axelera --> Metis
    
    OpenVINO --> IntelCPU
    OpenVINO --> IntelGPU
    OpenVINO --> IntelNPU
    IntelCPU --> OVRuntime
```

**Sources:** [docs/en/guides/nvidia-jetson.md:7-31](), [docs/en/guides/raspberry-pi.md:7-50]()

## NVIDIA Jetson and Triton Deployment

NVIDIA provides high-performance AI computing through the Jetson embedded series. These leverage Blackwell or Ampere architectures and TensorRT for optimization.

### NVIDIA Jetson Series Comparison

| Platform | Architecture | AI Performance | Memory | OS Support |
|----------|--------------|----------------|--------|------------|
| **Jetson AGX Thor** | Blackwell | 2070 TFLOPS (FP4) | 128GB LPDDR5X | JetPack 7.2 |
| **Jetson AGX Orin** | Ampere | 275 TOPS | 64GB LPDDR5 | JetPack 7.2 |
| **Jetson Orin NX** | Ampere | 100 TOPS | 16GB LPDDR5 | JetPack 6.0/5.1.3 |
| **Jetson Orin Nano Super** | Ampere | 67 TOPS | 8GB LPDDR5 | JetPack 6.1 |
| **Jetson Nano** | Maxwell | 472 GFLOPS | 4GB LPDDR4 | JetPack 4.6.1 |

**Sources:** [docs/en/guides/nvidia-jetson.md:31-48]()

### TensorRT and Triton Integration

TensorRT optimizes models through layer fusion, precision calibration (INT8/FP16), and automatic kernel tuning [docs/en/integrations/tensorrt.md:29-44](). The Triton Inference Server enables cloud or edge serving with concurrent model execution [docs/en/integrations/tensorrt.md:59-60]().

```python
from ultralytics import YOLO

# Export to TensorRT format
model = YOLO("yolo26n.pt")
model.export(format="engine")  # creates 'yolo26n.engine' [docs/en/integrations/tensorrt.md:96-103]()
```

### DeepStream SDK Integration

For high-throughput Intelligent Video Analytics (IVA), YOLO26 can be integrated with NVIDIA DeepStream using the `DeepStream-Yolo` repository.

1. **Export to ONNX:** Use the specialized `export_yolo26.py` script to generate a DeepStream-compatible ONNX model [docs/en/guides/deepstream-nvidia-jetson.md:89-93]().
2. **Build Plugin:** Compile the custom `nvdsinfer_custom_impl_Yolo` library for the specific Jetson architecture [docs/en/guides/deepstream-nvidia-jetson.md:164-165]().
3. **Configure:** Update configuration files with the model path and labels [docs/en/guides/deepstream-nvidia-jetson.md:166-170]().

**Sources:** [docs/en/guides/deepstream-nvidia-jetson.md:51-163](), [docs/en/integrations/tensorrt.md:7-60]()

## Raspberry Pi Deployment

Raspberry Pi devices (RPi 4/5) are optimized using NCNN, which is specifically tuned for ARM CPUs.

### Raspberry Pi Hardware Comparison

| Feature | Raspberry Pi 3 | Raspberry Pi 4 | Raspberry Pi 5 |
|---------|----------------|----------------|----------------|
| **CPU** | Cortex-A53 | Cortex-A72 (1.8GHz) | Cortex-A76 (2.4GHz) |
| **GPU** | Videocore IV | Videocore VI (500MHz) | VideoCore VII (800MHz) |
| **Memory** | 1GB LPDDR2 | Up to 8GB LPDDR4 | Up to 8GB LPDDR4X |

**Sources:** [docs/en/guides/raspberry-pi.md:35-43]()

### NCNN Optimization

NCNN is the recommended format for ARM-based Raspberry Pi devices due to its high optimization for mobile/embedded platforms.

```python
from ultralytics import YOLO

# Load and export
model = YOLO("yolo26n.pt")
model.export(format="ncnn")  # creates 'yolo26n_ncnn_model'

# Run inference
ncnn_model = YOLO("yolo26n_ncnn_model")
results = ncnn_model("https://ultralytics.com/images/bus.jpg")
```

**Sources:** [docs/en/guides/raspberry-pi.md:107-121]()

## Sony IMX500 (AI Camera)

The Sony IMX500 Intelligent Vision Sensor is the world's first intelligent vision sensor with on-chip AI capabilities [docs/en/integrations/sony-imx500.md:21-22](). It processes data directly on the sensor, allowing for metadata-only output to reduce bandwidth and preserve privacy [docs/en/integrations/sony-imx500.md:30-35]().

Titled: IMX500 Deployment Data Flow

```mermaid
graph LR
    subgraph "Sony IMX500 Sensor"
        Raw["Raw Image Data"]
        OnChipAI["On-Chip AI Processing<br/>(Quantized YOLO11n)"]
        Metadata["Inference Metadata<br/>(Detections/Labels)"]
    end
    
    subgraph "Host (Raspberry Pi AI Camera)"
        App["Application Logic"]
        Results["Results Object"]
    end
    
    Raw --> OnChipAI
    OnChipAI --> Metadata
    Metadata -- "CSI-2/I2C" --> App
    App --> Results
```

**Supported Tasks:** Detection, Pose, Classification, and Instance Segmentation for **YOLOv8n** and **YOLO11n** models [docs/en/integrations/sony-imx500.md:38-44]().

**Sources:** [docs/en/integrations/sony-imx500.md:7-55]()

## Intel OpenVINO Deployment

OpenVINO (Open Visual Inference & Neural Network Optimization) toolkit provides up to 3x CPU speedup and hardware acceleration on Intel GPU and NPU hardware [docs/en/integrations/openvino.md:7-11](). The `OpenVINOBackend` class manages device selection and inference [ultralytics/nn/backends/openvino.py:17-22]().

### OpenVINO Export and Inference

```python
from ultralytics import YOLO

# Export to OpenVINO
model = YOLO("yolo26n.pt")
model.export(format="openvino")  # creates 'yolo26n_openvino_model/'

# Run inference on specific Intel hardware
ov_model = YOLO("yolo26n_openvino_model/")
results = ov_model("bus.jpg", device="intel:gpu") # Options: intel:cpu, intel:gpu, intel:npu
```

The backend supports automatic fallback to CPU if a requested device is unavailable [ultralytics/nn/backends/openvino.py:35-43](). It also includes specific hints for NPU Turbo mode where supported [ultralytics/nn/backends/openvino.py:79-84]().

**Sources:** [docs/en/integrations/openvino.md:36-72](), [ultralytics/nn/backends/openvino.py:17-93]()

## Rockchip RKNN Deployment

Rockchip RKNN (Rockchip Neural Network) format is optimized for Rockchip's NPU hardware found in SoCs like RK3588 and RK3566 [docs/en/integrations/rockchip-rknn.md:24-27]().

### RKNN Export Workflow

Export must be performed on an **X86-based Linux PC**; exporting directly on ARM64 Rockchip devices is not supported [docs/en/integrations/rockchip-rknn.md:54-56]().

```python
from ultralytics import YOLO

# Load model
model = YOLO("yolo26n.pt")

# Export to RKNN (FP16 default)
model.export(format="rknn", name="rk3588")

# Export INT8-quantized RKNN with calibration data
model.export(format="rknn", name="rk3588", quantize=8, data="coco8.yaml")
```

**Sources:** [docs/en/integrations/rockchip-rknn.md:73-102]()

## Coral Edge TPU Integration

The Coral Edge TPU is a hardware accelerator by Google designed for high-speed, low-power inferencing on edge devices [docs/en/integrations/edge-tpu.md:10-16](). It requires quantized INT8 models [docs/en/integrations/edge-tpu.md:22-23]().

```bash
# Export to Edge TPU format
yolo export model=yolo26n.pt format=edgetpu

# Run inference on Coral hardware
yolo predict model=yolo26n_full_integer_quant_edgetpu.tflite source='bus.jpg'
```

**Sources:** [docs/en/integrations/edge-tpu.md:74-120]()

## Triton Inference Server

Triton simplifies the deployment of YOLO models at scale, supporting dynamic model loading and multi-backend execution.

```python
from ultralytics import YOLO

# Inference via Triton HTTP Endpoint
# Note: Model must be deployed to a Triton server instance first
model = YOLO("http://127.0.0.1:8000/yolo", task="detect")
results = model("path/to/image.jpg")
```

**Sources:** [docs/en/integrations/tensorrt.md:59-60]()

---

# Page: PyPI Package Publishing

# PyPI Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/fuzz.py](.github/scripts/fuzz.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [.github/workflows/mirror.yml](.github/workflows/mirror.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



## Purpose and Scope

This document describes the automated PyPI package publishing system for Ultralytics YOLO. The system handles version checking, package building, PyPI publication, Software Bill of Materials (SBOM) generation, and Slack notifications. The workflow is triggered automatically on pushes to the `main` branch when version increments are detected in the source code.

For Docker image publishing, see [8.2 Docker Deployment](). For general CI/CD infrastructure, see [11.1 CI/CD Pipeline]().

## Publishing Pipeline Overview

The PyPI publishing workflow, defined in `.github/workflows/publish.yml` [1-193](), consists of five sequential jobs that ensure safe, automated package releases:

Title: PyPI Publishing Workflow Pipeline
```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main branch"]
        Manual["Manual workflow_dispatch"]
    end
    
    subgraph "Check Job [check]"
        CheckVersion["check_pypi_version()"]
        CompareVersions["Compare local vs PyPI"]
        CreateTag["Create Git Tag"]
        ReleaseNotes["Generate Release Notes"]
    end
    
    subgraph "Build Job [build]"
        BuildUltralytics["Build ultralytics package"]
        ModifyToml["Modify pyproject.toml"]
        BuildHeadless["Build ultralytics-opencv-headless"]
        UploadArtifacts["Upload dist/ artifacts"]
    end
    
    subgraph "Publish Job [publish]"
        DownloadArtifacts["Download dist/ artifacts"]
        PyPIPublish["PyPI Trusted Publishing (OIDC)"]
        PyPIRelease["Package live on PyPI"]
    end
    
    subgraph "SBOM Job [sbom]"
        CreateVenv["Create virtual environment"]
        GenerateSBOM["Generate SBOM SPDX JSON"]
        UploadRelease["Upload to GitHub Release"]
    end
    
    subgraph "Notify Job [notify]"
        ExtractPR["Extract PR details"]
        SlackNotify["Send Slack notification"]
    end
    
    Push --> CheckVersion
    Manual --> CheckVersion
    
    CheckVersion --> CompareVersions
    CompareVersions -->|increment=True| CreateTag
    CompareVersions -->|increment=False| Stop[Stop - No update needed]
    CreateTag --> ReleaseNotes
    
    ReleaseNotes --> BuildUltralytics
    BuildUltralytics --> ModifyToml
    ModifyToml --> BuildHeadless
    BuildHeadless --> UploadArtifacts
    
    UploadArtifacts --> DownloadArtifacts
    DownloadArtifacts --> PyPIPublish
    PyPIPublish --> PyPIRelease
    
    PyPIRelease --> CreateVenv
    CreateVenv --> GenerateSBOM
    GenerateSBOM --> UploadRelease
    
    UploadRelease --> ExtractPR
    PyPIRelease --> ExtractPR
    ExtractPR --> SlackNotify
```

**Sources:** [.github/workflows/publish.yml:1-193]()

## Version Checking and Tagging

The `check` job determines whether a new version should be published by comparing the local package version with the version currently available on PyPI.

### Version Comparison Logic

Title: check_pypi_version Logic and Tagging
```mermaid
flowchart TD
    Start["Workflow Triggered"]
    CheckActor["Check: github.actor == 'glenn-jocher'"]
    CheckRepo["Check: repository == 'ultralytics/ultralytics'"]
    InstallActions["Install ultralytics-actions"]
    
    subgraph "check_pypi_version Logic"
        ReadLocal["Read __version__ from ultralytics/__init__.py"]
        QueryPyPI["Query PyPI API for online version"]
        Compare["Compare local_version > online_version"]
        SetOutputs["Set GITHUB_OUTPUT:<br/>increment, current_tag, previous_tag"]
    end
    
    CheckIncrement{"increment == 'True'?"}
    CreateTag["git tag -a $CURRENT_TAG"]
    PushTag["git push origin $CURRENT_TAG"]
    SummarizeRelease["ultralytics-actions-summarize-release"]
    TriggerBuild["Trigger build job"]
    Skip["Skip publishing"]
    
    Start --> CheckActor
    CheckActor -->|False| Skip
    CheckActor -->|True| CheckRepo
    CheckRepo -->|False| Skip
    CheckRepo -->|True| InstallActions
    InstallActions --> ReadLocal
    ReadLocal --> QueryPyPI
    QueryPyPI --> Compare
    Compare --> SetOutputs
    SetOutputs --> CheckIncrement
    CheckIncrement -->|True| CreateTag
    CheckIncrement -->|False| Skip
    CreateTag --> PushTag
    PushTag --> SummarizeRelease
    SummarizeRelease --> TriggerBuild
```

The version checking logic at [.github/workflows/publish.yml:37-51]() uses the `check_pypi_version()` function from the `actions.utils` module in the `ultralytics-actions` utility [.github/workflows/publish.yml:43-44]() to:

1. Read the local version from the source code.
2. Query the PyPI API for the currently published version.
3. Compare versions to determine if a publication is required.
4. Export version tags as `current_tag` (e.g., `v8.3.0`) and `previous_tag` to subsequent jobs [.github/workflows/publish.yml:46-49]().

**Sources:** [.github/workflows/publish.yml:21-71]()

### Git Tagging and Release Summarization

When a new version is detected, the workflow performs automated repository maintenance at [.github/workflows/publish.yml:52-70]():

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Configure Git User | `git config --global user.name "UltralyticsAssistant"` | Standardize automated commit author [.github/workflows/publish.yml:61]() |
| Create Annotated Tag | `git tag -a "$CURRENT_TAG" -m "$(git log -1 --pretty=%B)"` | Use last commit message as tag message [.github/workflows/publish.yml:63]() |
| Push Tag | `git push origin "$CURRENT_TAG"` | Trigger GitHub Release creation [.github/workflows/publish.yml:64]() |
| Summarize Release | `ultralytics-actions-summarize-release` | Generate AI-driven release notes using `OPENAI_API_KEY` [.github/workflows/publish.yml:68]() |

**Sources:** [.github/workflows/publish.yml:52-71]()

## Package Building

The `build` job generates two distinct package variants: the standard `ultralytics` package and the `ultralytics-opencv-headless` variant for server environments.

### Package Variants and Modification

The build process at [.github/workflows/publish.yml:85-107]() creates:

1.  **Standard Package (`ultralytics`)**: Built directly using `python -m build --outdir dist/`. It includes the default dependencies defined in `pyproject.toml`, which typically include `opencv-python` [.github/workflows/publish.yml:86]().
2.  **Headless Package (`ultralytics-opencv-headless`)**: The workflow dynamically modifies `pyproject.toml` using an inline Python script to swap the package name and dependencies before building [.github/workflows/publish.yml:89-105](). It replaces `opencv-python` with `opencv-python-headless` and updates the package description [.github/workflows/publish.yml:94,97,103]().

After the headless build, the workflow reverts changes to `pyproject.toml` using `git checkout pyproject.toml` to maintain repository integrity [.github/workflows/publish.yml:107]().

**Sources:** [.github/workflows/publish.yml:72-113]()

## PyPI Publishing via Trusted Publishing

The `publish` job utilizes PyPI's **Trusted Publishing** mechanism, which leverages GitHub's OpenID Connect (OIDC) to authenticate without long-lived API tokens.

### Security Configuration and Retry Logic

Title: Trusted Publishing OIDC Flow
```mermaid
graph TB
    subgraph "GitHub Actions Context"
        JobEnv["Environment: Release - PyPI"]
        IDToken["Permission: id-token: write"]
    end
    
    subgraph "Authentication Flow"
        OIDC["GitHub OIDC Provider"]
        JWT["Signed JWT (Claims: repo, workflow, env)"]
        PyPI["PyPI Exchange"]
    end
    
    subgraph "Upload"
        PublishAction["pypa/gh-action-pypi-publish@release/v1"]
        Dist["dist/ artifacts"]
        Retry["Retry Logic (rm attestations + sleep)"]
    end
    
    JobEnv --> IDToken
    IDToken --> OIDC
    OIDC --> JWT
    JWT --> PyPI
    PyPI -->|Short-lived Token| PublishAction
    PublishAction -->|Upload| Dist
    PublishAction -->|Failure| Retry
    Retry -->|Second Attempt| PublishAction
```

The configuration at [.github/workflows/publish.yml:118-122]() sets the `Release - PyPI` environment and requests `id-token: write` permissions. This allows the `pypa/gh-action-pypi-publish` action to exchange a GitHub-issued OIDC token for a temporary PyPI upload token [.github/workflows/publish.yml:128-132](). The workflow includes a specific retry mechanism for transient failures (like sigstore/Rekor or network issues), which involves cleaning up partial `.publish.attestation` files and waiting 30 seconds before a second attempt [.github/workflows/publish.yml:133-143]().

**Sources:** [.github/workflows/publish.yml:114-143]()

## Software Bill of Materials (SBOM)

To enhance supply chain security, an SBOM is generated for every release.

### SBOM Pipeline

1.  **Environment Isolation**: A clean virtual environment `sbom-env` is created using `ultralytics/actions/setup-uv` and `uv venv` [.github/workflows/publish.yml:155,157]().
2.  **Dependency Resolution**: The package is installed into this environment using `uv pip install -e .` to resolve all transitive dependencies [.github/workflows/publish.yml:158]().
3.  **Generation**: The `anchore/sbom-action` scans the virtual environment and generates an `spdx-json` formatted file named `sbom.spdx.json` [.github/workflows/publish.yml:161-165]().
4.  **Distribution**: The resulting SBOM is uploaded to the GitHub Release associated with the new version tag using the `gh release upload` command with the `--clobber` flag [.github/workflows/publish.yml:166]().

**Sources:** [.github/workflows/publish.yml:144-169]()

## Notification and Monitoring

The `notify` job provides real-time feedback to the development team via Slack.

### Release Context Extraction

The workflow uses the GitHub CLI (`gh`) to fetch the release title for the current tag. It processes the title to format PR links (converting `#123` to markdown links) at [.github/workflows/publish.yml:184-186]() to provide clear context in the notification.

### Slack Integration

The system sends two types of notifications using `slackapi/slack-github-action`:

*   **Success Notification**: Sent when both `publish` and `sbom` jobs succeed, provided the trigger was a `push` event. It announces the new release with links to the tag and the workflow run [.github/workflows/publish.yml:187-194]().
*   **Failure Notification**: Sent if either the `publish` or `sbom` jobs fail. It alerts the team to the failure in the `Publish to PyPI` workflow [.github/workflows/publish.yml:195-203]().

Both notifications are sent to the webhook defined in `secrets.SLACK_WEBHOOK_URL_YOLO` [.github/workflows/publish.yml:192,200]().

**Sources:** [.github/workflows/publish.yml:170-203]()

---

# Page: Ultralytics HUB Integration

# Ultralytics HUB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/platform/account/billing.md](docs/en/platform/account/billing.md)
- [docs/en/platform/account/settings.md](docs/en/platform/account/settings.md)
- [docs/en/platform/api/index.md](docs/en/platform/api/index.md)
- [docs/en/platform/data/annotation.md](docs/en/platform/data/annotation.md)
- [docs/en/platform/data/datasets.md](docs/en/platform/data/datasets.md)
- [docs/en/platform/data/index.md](docs/en/platform/data/index.md)
- [docs/en/platform/explore.md](docs/en/platform/explore.md)
- [docs/en/platform/index.md](docs/en/platform/index.md)
- [docs/en/platform/quickstart.md](docs/en/platform/quickstart.md)
- [docs/en/platform/train/cloud-training.md](docs/en/platform/train/cloud-training.md)
- [docs/en/platform/train/index.md](docs/en/platform/train/index.md)
- [docs/en/platform/train/models.md](docs/en/platform/train/models.md)
- [docs/en/platform/train/projects.md](docs/en/platform/train/projects.md)
- [docs/en/reference/utils/autodevice.md](docs/en/reference/utils/autodevice.md)
- [docs/en/reference/utils/callbacks/platform.md](docs/en/reference/utils/callbacks/platform.md)
- [docs/en/reference/utils/events.md](docs/en/reference/utils/events.md)
- [docs/en/reference/utils/logger.md](docs/en/reference/utils/logger.md)
- [ultralytics/utils/autodevice.py](ultralytics/utils/autodevice.py)
- [ultralytics/utils/callbacks/platform.py](ultralytics/utils/callbacks/platform.py)
- [ultralytics/utils/events.py](ultralytics/utils/events.py)
- [ultralytics/utils/logger.py](ultralytics/utils/logger.py)
- [ultralytics/utils/tqdm.py](ultralytics/utils/tqdm.py)

</details>



## Purpose and Scope

This document describes the integration between the local Ultralytics YOLO framework and the Ultralytics HUB cloud platform (now part of the unified Ultralytics Platform). The HUB integration enables a seamless end-to-end machine learning workflow, from data preparation and annotation to cloud-based training and deployment.

Key integration features include:
1.  **Cloud-based model training**: Models configured on the [Ultralytics Platform](https://platform.ultralytics.com) can be trained using local compute agents or directly on cloud GPUs with real-time metrics streaming [ultralytics/hub/session.py:21-44]().
2.  **Metrics synchronization**: Training metrics, console logs, and system performance data automatically stream to the HUB during training via specialized callbacks [ultralytics/utils/callbacks/hub.py:23-47]().
3.  **Authentication management**: Secure access via API keys and specialized cookie-based authentication for Google Colab environments [ultralytics/hub/auth.py:128-148]().
4.  **Dataset Management**: Integration with HUB's dataset versioning and auto-annotation tools using the `ul://` URI scheme [ultralytics/utils/callbacks/platform.py:88-95]().
5.  **Model deployment**: Centralized management for exporting models to supported formats and deploying to dedicated endpoints [ultralytics/hub/__init__.py:96-122]().

The integration is primarily implemented in the `ultralytics/hub/` directory and connected to the core training engine via the callback system.

**Sources**: [ultralytics/hub/session.py:21-44](), [ultralytics/utils/callbacks/hub.py:23-47](), [ultralytics/hub/auth.py:128-148](), [ultralytics/utils/callbacks/platform.py:88-95](), [ultralytics/hub/__init__.py:96-122]()

**Related Documentation**:
- Model training concepts: See [Training Pipeline and Configuration](#4.1)
- Export formats: See [Model Export System](#2.3)
- Callback system: See [Callbacks and Extensibility](#4.3)

---

## Architecture Overview

The integration bridges the local Python environment with the Ultralytics Platform's REST API and cloud infrastructure.

**HUB Integration Component Architecture**

```mermaid
graph TB
    subgraph "Local_Environment_[Code_Entity_Space]"
        YOLO["YOLO_class<br/>engine/model.py"]
        BaseTrainer["BaseTrainer<br/>engine/trainer.py"]
        HubCallbacks["hub_callbacks<br/>utils/callbacks/hub.py"]
        PlatformCallbacks["platform_callbacks<br/>utils/callbacks/platform.py"]
        ConsoleLogger["ConsoleLogger<br/>utils/logger.py:17"]
    end
    
    subgraph "HUB_Integration_Layer_[ultralytics/hub/]"
        HubSession["HUBTrainingSession<br/>session.py:21"]
        AuthClass["Auth<br/>auth.py:11"]
        HubUtils["smart_request()<br/>utils.py:96"]
    end
    
    subgraph "Ultralytics_Platform_[Cloud_Services]"
        HubAPI["PLATFORM_API_URL<br/>api.ultralytics.com"]
        HubWeb["PLATFORM_URL<br/>hub.ultralytics.com"]
        ModelStorage["Model_Storage"]
    end
    
    YOLO -->|"hub_session_attribute"| HubSession
    BaseTrainer -->|"hub_session_attribute"| HubSession
    BaseTrainer -->|"trigger"| HubCallbacks
    BaseTrainer -->|"trigger"| PlatformCallbacks
    
    HubCallbacks -->|"upload_metrics()<br/>upload_model()"| HubSession
    PlatformCallbacks -->|"_send(event, data)"| HubAPI
    ConsoleLogger -->|"_send('console_output')"| HubAPI
    
    HubSession -->|"Auth(api_key)"| AuthClass
    HubSession -->|"smart_request()"| HubUtils
    AuthClass -->|"POST_/v1/auth"| HubAPI
    HubUtils -->|"HTTP_requests"| HubAPI
    
    HubSession -->|"_upload_model()"| ModelStorage
    HubSession -->|"_send('metrics')"| HubAPI
```

**Sources**: [ultralytics/hub/session.py:21-44](), [ultralytics/hub/auth.py:11-38](), [ultralytics/utils/callbacks/hub.py:10-14](), [ultralytics/utils/callbacks/platform.py:96-141](), [ultralytics/utils/logger.py:17-45]()

The HUB integration supports several operational workflows:

| Workflow | Code Entity | Platform Feature |
| :--- | :--- | :--- |
| **Local Agent Training** | `HUBTrainingSession` | Local machine acts as a worker for a HUB-defined model [ultralytics/hub/session.py:113-136](). |
| **Telemetry Sync** | `ConsoleLogger` / `SystemLogger` | Streams local console and hardware stats to HUB [ultralytics/utils/logger.py:17-45](). |
| **Dataset Integration** | `resolve_platform_uri` | Pulls data from HUB using `ul://` URIs [ultralytics/utils/callbacks/platform.py:88-95](). |
| **Metric Rate Limiting** | `metrics_queue` | Buffers epoch metrics to respect API rate limits [ultralytics/hub/session.py:60-63](). |

---

## HUB Session Initialization

The `HUBTrainingSession` class is the primary manager for interactions during a model's lifecycle. It handles model loading, training argument synchronization, and heartbeat monitoring.

**HUBTrainingSession Initialization Flow**

```mermaid
flowchart TD
    Start["YOLO.__init__(model_identifier)"]
    CheckHub{"is_hub_identifier?"}
    
    CreateSession["HUBTrainingSession.create_session()<br/>session.py:93"]
    ParseId["_parse_identifier()<br/>session.py:181"]
    InitAuth["Auth(api_key)<br/>auth.py:40"]
    
    CheckModelId{"model_id_exists?"}
    LoadExisting["load_model(model_id)<br/>session.py:113"]
    CreateNew["create_model(args)<br/>session.py:138"]
    
    CheckTrained{"model.is_trained()?"}
    DownloadWeights["checks.check_file(url)"]
    SetTrainArgs["_set_train_args()"]
    
    Heartbeat["model.start_heartbeat()"]
    LocalLoad["Standard_Local_Loading"]
    
    Start --> CheckHub
    CheckHub -->|"Yes"| CreateSession
    CheckHub -->|"No"| LocalLoad
    
    CreateSession --> ParseId
    ParseId --> InitAuth
    InitAuth --> CheckModelId
    
    CheckModelId -->|"Yes"| LoadExisting
    CheckModelId -->|"No"| CreateNew
    
    LoadExisting --> CheckTrained
    CheckTrained -->|"Yes"| DownloadWeights
    CheckTrained -->|"No"| SetTrainArgs
    
    CreateNew --> SetTrainArgs
    SetTrainArgs --> Heartbeat
```

**Sources**: [ultralytics/hub/session.py:93-111](), [ultralytics/hub/session.py:113-136](), [ultralytics/hub/session.py:181-210]()

For details on session lifecycle management, see [HUB Training and Model Management](#9.1).

---

## Authentication and API Key Management

The `Auth` class handles the transition from anonymous usage to authenticated platform access. It supports multiple credential sources including environment variables, local settings, and interactive prompts.

| Method | Code Entity | Target Environment |
| :--- | :--- | :--- |
| **API Key** | `SETTINGS['api_key']` | Standard CLI / Python [ultralytics/hub/auth.py:54-55](). |
| **Colab Cookies** | `request_with_credentials` | Google Colab interactive [ultralytics/hub/utils.py:23-34](). |
| **Interactive** | `request_api_key` | CLI fallback [ultralytics/hub/auth.py:84-102](). |
| **Retry Logic** | `smart_request` | Exponential backoff for transient errors [ultralytics/hub/utils.py:96-123](). |

**Sources**: [ultralytics/hub/auth.py:40-83](), [ultralytics/hub/utils.py:23-60](), [ultralytics/hub/__init__.py:25-66]()

For details on authentication logic and the `smart_request` utility, see [HUB Authentication and API](#9.2).

---

## Telemetry and Training Callbacks

The integration utilizes the callback system to ensure that local training events are mirrored on the HUB. This includes the `hub` callbacks for model/metric uploads and `platform` callbacks for system-level monitoring.

**Telemetry Streaming Components**

```mermaid
graph LR
    subgraph "Training_Loop"
        Trainer["BaseTrainer"]
    end
    
    subgraph "Telemetry_Providers"
        System["SystemLogger<br/>logger.py"]
        Console["ConsoleLogger<br/>logger.py:17"]
        Metrics["session.upload_metrics()<br/>session.py:359"]
    end
    
    Trainer -->|"on_fit_epoch_end"| Metrics
    Trainer -->|"on_train_batch_end"| Console
    Trainer -->|"periodic"| System
    
    Metrics --> HubAPI["PLATFORM_API_URL"]
    Console --> HubAPI
    System --> HubAPI
```

**Sources**: [ultralytics/hub/session.py:359-383](), [ultralytics/utils/callbacks/hub.py:23-47](), [ultralytics/utils/logger.py:17-45](), [ultralytics/utils/callbacks/platform.py:96-141]()

For details on metric rate limiting and system logging, see [Platform Callbacks and Logging](#9.3).

---

## Public API and Utilities

The `ultralytics.hub` module provides a high-level functional interface for managing models and datasets programmatically.

| Function | File:Line | Description |
| :--- | :--- | :--- |
| `login()` | [ultralytics/hub/__init__.py:25]() | Authenticates the local environment with the HUB. |
| `logout()` | [ultralytics/hub/__init__.py:67]() | Clears local credentials from settings. |
| `export_model()` | [ultralytics/hub/__init__.py:96]() | Triggers a remote export job on HUB infrastructure. |
| `check_dataset()` | [ultralytics/hub/__init__.py:154]() | Validates dataset structure before HUB upload. |
| `reset_model()` | [ultralytics/hub/__init__.py:73]() | Reverts a model to its untrained state. |

**Sources**: [ultralytics/hub/__init__.py:25-175]()

---

## Child Pages
*   [HUB Training and Model Management](#9.1) — Covers `HUBTrainingSession`, model creation, metrics queuing with rate limiting, and checkpoint uploads.
*   [HUB Authentication and API](#9.2) — Details the `Auth` class, API key management, Google Colab integration, and `smart_request` with exponential backoff.
*   [Platform Callbacks and Logging](#9.3) — Documents the streaming of training metrics, console output, and system performance data (CPU/GPU) to the Ultralytics Platform via `platform.py` and `ConsoleLogger`.

---

# Page: HUB Training and Model Management

# HUB Training and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/platform/account/billing.md](docs/en/platform/account/billing.md)
- [docs/en/platform/account/settings.md](docs/en/platform/account/settings.md)
- [docs/en/platform/api/index.md](docs/en/platform/api/index.md)
- [docs/en/platform/data/annotation.md](docs/en/platform/data/annotation.md)
- [docs/en/platform/data/datasets.md](docs/en/platform/data/datasets.md)
- [docs/en/platform/data/index.md](docs/en/platform/data/index.md)
- [docs/en/platform/explore.md](docs/en/platform/explore.md)
- [docs/en/platform/index.md](docs/en/platform/index.md)
- [docs/en/platform/quickstart.md](docs/en/platform/quickstart.md)
- [docs/en/platform/train/cloud-training.md](docs/en/platform/train/cloud-training.md)
- [docs/en/platform/train/index.md](docs/en/platform/train/index.md)
- [docs/en/platform/train/models.md](docs/en/platform/train/models.md)
- [docs/en/platform/train/projects.md](docs/en/platform/train/projects.md)
- [docs/en/reference/utils/autodevice.md](docs/en/reference/utils/autodevice.md)
- [docs/en/reference/utils/callbacks/platform.md](docs/en/reference/utils/callbacks/platform.md)
- [docs/en/reference/utils/events.md](docs/en/reference/utils/events.md)
- [docs/en/reference/utils/logger.md](docs/en/reference/utils/logger.md)
- [ultralytics/utils/autodevice.py](ultralytics/utils/autodevice.py)
- [ultralytics/utils/callbacks/platform.py](ultralytics/utils/callbacks/platform.py)
- [ultralytics/utils/events.py](ultralytics/utils/events.py)
- [ultralytics/utils/logger.py](ultralytics/utils/logger.py)
- [ultralytics/utils/tqdm.py](ultralytics/utils/tqdm.py)

</details>



## Purpose and Scope

This document explains the `HUBTrainingSession` class and its role in managing model training, metrics uploading, and checkpoint synchronization with Ultralytics HUB. It covers the complete lifecycle of a HUB training session from creation through completion, including rate limiting, queuing mechanisms, and error handling. For authentication and API details, see page 9.2.

## Overview

The `HUBTrainingSession` class in `ultralytics/hub/session.py` provides the core functionality for integrating local YOLO training with Ultralytics HUB cloud services. It manages:

- **Model lifecycle**: Creating new models or loading existing ones from HUB.
- **Training synchronization**: Uploading metrics and checkpoints during training.
- **Session monitoring**: Maintaining heartbeat signals to indicate active training.
- **Rate limiting**: Controlling upload frequency to prevent API overload via `rate_limits`.
- **Error recovery**: Retrying failed requests with exponential backoff using `request_queue`.

The session operates in the background during training, called by callbacks in `ultralytics/utils/callbacks/hub.py` to automatically sync training progress to the cloud.

### Architecture Overview

```mermaid
graph TB
    subgraph "TrainingProcess"
        Trainer["BaseTrainer<br/>engine/trainer.py"]
        Callbacks["HUB Callbacks<br/>utils/callbacks/hub.py"]
    end
    
    subgraph "HUBSessionLayer"
        Session["HUBTrainingSession<br/>hub/session.py"]
        MetricsQueue["metrics_queue<br/>Dict[int, str]"]
        FailedQueue["metrics_upload_failed_queue<br/>Dict[int, str]"]
        Timers["timers<br/>Dict[str, float]"]
    end
    
    subgraph "PlatformCallbacks"
        Platform["platform.py<br/>utils/callbacks/platform.py"]
        Console["ConsoleLogger"]
    end
    
    subgraph "HUBClientSDK"
        HUBClient["HUBClient<br/>hub_sdk"]
        ModelAPI["model.upload_metrics()<br/>model.upload_model()<br/>model.start_heartbeat()"]
    end
    
    subgraph "RateLimiting"
        RateLimits["rate_limits = {<br/>'metrics': 3,<br/>'ckpt': 900,<br/>'heartbeat': 300<br/>}"]
    end
    
    Trainer --> Callbacks
    Callbacks --> Session
    Session --> MetricsQueue
    Session --> FailedQueue
    Session --> Timers
    Session --> RateLimits
    Session --> HUBClient
    HUBClient --> ModelAPI
    Trainer --> Platform
```

**Sources:** [ultralytics/utils/callbacks/platform.py:1-160](), [ultralytics/utils/callbacks/platform.py:161-300]()

## HUBTrainingSession Initialization

### Session Creation

The `HUBTrainingSession` class is initialized with an identifier string that can be either a HUB model URL or a local model filename. The `create_session()` class method provides safe initialization with error handling.

```mermaid
graph TB
    Start["HUBTrainingSession.__init__(identifier)"]
    
    Parse["_parse_identifier(identifier)"]
    Parse --> Extract["Extract:<br/>- api_key (from URL query)<br/>- model_id (from URL path)<br/>- filename (.pt or .yaml)"]
    
    Extract --> GetCreds["Get credentials:<br/>api_key or SETTINGS['api_key']"]
    
    GetCreds --> InitClient["self.client = HUBClient(credentials)"]
    
    InitClient --> CheckID{"model_id exists?"}
    
    CheckID -->|Yes| LoadModel["self.load_model(model_id)"]
    CheckID -->|No| EmptyModel["self.model = client.model()"]
    
    LoadModel --> CheckTrained{"model.is_trained()?"}
    
    CheckTrained -->|Yes| DownloadWeights["Download best.pt<br/>to weights_dir/hub/model_id"]
    CheckTrained -->|No| SetupTraining["_set_train_args()<br/>model.start_heartbeat()"]
    
    DownloadWeights --> Ready["Session ready for inference"]
    SetupTraining --> Ready2["Session ready for training"]
    EmptyModel --> Ready3["Session ready for create_model()"]
```

**Sources:** [ultralytics/utils/callbacks/platform.py:96-141](), [ultralytics/utils/callbacks/platform.py:157-200]()

## Platform Callbacks and Metrics Upload

While `HUBTrainingSession` manages the model-specific HUB connection, `ultralytics/utils/callbacks/platform.py` provides lower-level platform integration, including console logging and centralized training control.

### Console Logging and Streaming

The `ConsoleLogger` class captures `stdout` and `stderr` to stream training logs back to the platform. It features intelligent deduplication and batching to minimize network overhead.

- **Batching**: Configurable `batch_size` (default 1) and `flush_interval` (default 5.0s) [ultralytics/utils/logger.py:47-55]().
- **Deduplication**: Filters redundant lines, especially progress bars (TQDM) to avoid flooding the log stream [ultralytics/utils/logger.py:152-162]().
- **Safe Encoding**: Uses `_sanitize_json_value` to ensure non-finite floats (NaN/Inf) are converted to `None` for JSON compliance [ultralytics/utils/callbacks/platform.py:85-93]().

### Metrics Upload with Retry Logic

Metrics are sent via the `_send` function, which implements a robust retry mechanism using the `Retry` utility.

```mermaid
sequenceDiagram
    participant Trainer as BaseTrainer
    participant Platform as platform.py
    participant API as Platform API
    
    Trainer->>Platform: _send(event, data, ...)
    Platform->>Platform: _sanitize_json_value(data)
    
    loop Retry (up to 2 times)
        Platform->>API: POST /training/metrics
        Note over API: Authorization: Bearer {api_key}
        
        alt Success (200 OK)
            API-->>Platform: Response JSON
            Platform-->>Trainer: Success
        else Client Error (401 Unauthorized)
            API-->>Platform: 401
            Platform->>Platform: Clear _api_key
            Platform-->>Trainer: Fail (no retry)
        else Rate Limit / Timeout (429/408)
            API-->>Platform: Error
            Platform->>Platform: Wait 1s (Backoff)
        end
    end
```

**Sources:** [ultralytics/utils/callbacks/platform.py:96-141](), [ultralytics/utils/logger.py:17-45](), [ultralytics/utils/logger.py:131-179]()

## Training Session Lifecycle Control

The platform can send centralized stop signals to the local trainer via webhook responses.

- **Cancellation**: The `_handle_control_response` function checks for a `cancelled` flag in the API response. If found, it sets `trainer.stop = True` to gracefully terminate the training loop [ultralytics/utils/callbacks/platform.py:143-156]().
- **Validation Payload**: For correlation analysis, `_validation_payload` samples image metrics, extracting the best and worst performers (F1 rank) to send to the platform [ultralytics/utils/callbacks/platform.py:66-82]().

### Progress Visualization

Ultralytics uses a custom `TQDM` implementation to provide rich-style progress bars that are compatible with non-interactive consoles like GitHub Actions.

- **Non-interactive detection**: Automatically increases `mininterval` to 60 seconds in CI environments to avoid log spam [ultralytics/utils/tqdm.py:82-83]().
- **Rich Formatting**: Uses Unicode block characters for smooth progress visualization [ultralytics/utils/tqdm.py:23-28]().

## Checkpoint and Model Management

Model checkpoints are uploaded to platform storage using `_upload_model`.

1. **Signed URL**: The client first requests a signed upload URL from the platform [ultralytics/utils/callbacks/platform.py:174-189]().
2. **Safe Upload**: Uses `safe_upload` to handle the multi-part or direct upload to the cloud storage provider (e.g., AWS S3 or GCP Storage) [ultralytics/utils/callbacks/platform.py:157-160]().

### Data Flow for Model Management

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User starts training"]
        Cloud["Cloud Storage"]
    end

    subgraph "Code Entity Space"
        TrainerEntity["BaseTrainer<br/>(ultralytics/engine/trainer.py)"]
        SessionEntity["HUBTrainingSession<br/>(ultralytics/hub/session.py)"]
        UploadFunc["_upload_model<br/>(ultralytics/utils/callbacks/platform.py)"]
        SafeUpload["safe_upload<br/>(ultralytics/utils/uploads.py)"]
    end

    User --> TrainerEntity
    TrainerEntity --> SessionEntity
    SessionEntity --> UploadFunc
    UploadFunc --> SafeUpload
    SafeUpload --> Cloud
```

**Sources:** [ultralytics/utils/callbacks/platform.py:157-195](), [ultralytics/utils/tqdm.py:17-21](), [ultralytics/utils/tqdm.py:118-136]()

## Platform Resource Reference

The Ultralytics Platform API organizes resources as follows:

| Resource | Path Pattern | Description |
| :--- | :--- | :--- |
| **Dataset** | `/api/datasets/{owner}/{dataset}` | Labeled image collections [docs/en/platform/api/index.md:153]() |
| **Project** | `/api/projects/{owner}/{project}` | Model workspaces [docs/en/platform/api/index.md:154]() |
| **Model** | `/api/models/{owner}/{project}/{model}` | Trained checkpoints [docs/en/platform/api/index.md:155]() |
| **Deployment** | `/api/deployments/{owner}/{deployment}` | Dedicated inference endpoints [docs/en/platform/api/index.md:156]() |

**Sources:** [docs/en/platform/api/index.md:147-163](), [docs/en/platform/index.md:44-50]()

---

# Page: HUB Authentication and API

# HUB Authentication and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/platform/account/api-keys.md](docs/en/platform/account/api-keys.md)
- [docs/en/platform/account/billing.md](docs/en/platform/account/billing.md)
- [docs/en/platform/account/settings.md](docs/en/platform/account/settings.md)
- [docs/en/platform/api/index.md](docs/en/platform/api/index.md)
- [docs/en/platform/data/annotation.md](docs/en/platform/data/annotation.md)
- [docs/en/platform/data/datasets.md](docs/en/platform/data/datasets.md)
- [docs/en/platform/data/index.md](docs/en/platform/data/index.md)
- [docs/en/platform/deploy/endpoints.md](docs/en/platform/deploy/endpoints.md)
- [docs/en/platform/deploy/index.md](docs/en/platform/deploy/index.md)
- [docs/en/platform/deploy/inference.md](docs/en/platform/deploy/inference.md)
- [docs/en/platform/deploy/monitoring.md](docs/en/platform/deploy/monitoring.md)
- [docs/en/platform/explore.md](docs/en/platform/explore.md)
- [docs/en/platform/index.md](docs/en/platform/index.md)
- [docs/en/platform/quickstart.md](docs/en/platform/quickstart.md)
- [docs/en/platform/train/cloud-training.md](docs/en/platform/train/cloud-training.md)
- [docs/en/platform/train/index.md](docs/en/platform/train/index.md)
- [docs/en/platform/train/models.md](docs/en/platform/train/models.md)
- [docs/en/platform/train/projects.md](docs/en/platform/train/projects.md)
- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
- [ultralytics/cfg/__init__.py](ultralytics/cfg/__init__.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)

</details>



This document covers the authentication mechanisms and API communication layer for Ultralytics HUB integration. It details how the system authenticates users, manages API keys, and makes HTTP requests to the HUB platform using robust utility functions and the Ultralytics Platform API.

## Overview and Purpose

The HUB authentication and API system provides secure communication between local YOLO instances and the Ultralytics HUB cloud platform. It handles three primary responsibilities:

1.  **Authentication**: Validates user credentials via API keys (Bearer tokens) or browser cookies in specialized environments.
2.  **API Communication**: Makes HTTP requests to HUB endpoints with retry logic and error handling via `smart_request` and signed URL resolution via `resolve_platform_uri`.
3.  **Credential Management**: Stores and retrieves API keys from user settings or environment variables.

The system supports multiple authentication workflows depending on the environment (local CLI vs. Google Colab) and user preferences.

Sources: [ultralytics/hub/auth.py:11-36](), [ultralytics/hub/__init__.py:1-22](), [ultralytics/utils/checks.py:77-108]()

## Authentication Architecture

The following diagram illustrates the relationship between user entry points, the `Auth` class, and the underlying HUB API endpoints.

**Figure 1: HUB Authentication Logic Flow**
```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["yolo login API_KEY"]
        PythonAPI["ultralytics.hub.login(api_key)"]
        AutoAuth["HUBTrainingSession.__init__"]
    end
    
    subgraph "Auth_Class_ultralytics.hub.auth"
        AuthInit["Auth.__init__"]
        APIKeyAuth["Auth.authenticate"]
        CookieAuth["Auth.auth_with_cookies"]
        PromptAuth["Auth.request_api_key"]
        GetHeader["Auth.get_auth_header"]
    end
    
    subgraph "Storage_and_Config"
        SETTINGS["ultralytics.utils.SETTINGS"]
        EnvVar["ULTRALYTICS_API_KEY<br/>ULTRALYTICS_HUB_API"]
    end
    
    subgraph "HUB_API_Endpoints"
        AuthEndpoint["PLATFORM_API_URL/v1/auth"]
        AutoEndpoint["PLATFORM_API_URL/v1/auth/auto"]
    end
    
    subgraph "External_SDK"
        HUBClient["hub_sdk.HUBClient"]
        ClientAuth["client.authenticated"]
    end
    
    CLI --> PythonAPI
    PythonAPI --> HUBClient
    AutoAuth --> AuthInit
    
    AuthInit --> APIKeyAuth
    AuthInit --> CookieAuth
    AuthInit --> PromptAuth
    
    APIKeyAuth --> GetHeader
    CookieAuth --> GetHeader
    PromptAuth --> APIKeyAuth
    
    GetHeader --> AuthEndpoint
    CookieAuth --> AutoEndpoint
    
    AuthInit --> SETTINGS
    APIKeyAuth --> SETTINGS
    
    HUBClient --> ClientAuth
    ClientAuth --> SETTINGS
```

Sources: [ultralytics/hub/auth.py:11-159](), [ultralytics/hub/__init__.py:25-66](), [ultralytics/utils/checks.py:105-107]()

## Auth Class

The `Auth` class is the core component managing identity tokens and API keys. It handles the logic for determining which authentication method to use based on the environment and provided arguments.

### Key Attributes and Methods

| Attribute/Method | Type | Description |
| :--- | :--- | :--- |
| `id_token` | `str \| bool` | Token used for identity verification (primarily from cookies). [ultralytics/hub/auth.py:20]() |
| `api_key` | `str \| bool` | The active API key for the session. [ultralytics/hub/auth.py:21]() |
| `__init__(api_key, verbose)` | Method | Normalizes the key, checks `SETTINGS`, and triggers authentication flow. [ultralytics/hub/auth.py:40-82]() |
| `authenticate()` | Method | Sends a POST to `/v1/auth` using headers from `get_auth_header`. [ultralytics/hub/auth.py:103-127]() |
| `auth_with_cookies()` | Method | Triggers Colab-specific cookie retrieval. [ultralytics/hub/auth.py:128-148]() |
| `get_auth_header()` | Method | Returns `{"authorization": "Bearer ..."}` or `{"x-api-key": "..."}`. [ultralytics/hub/auth.py:149-159]() |

### Authentication Logic Flow

When `Auth` is initialized, it follows a specific precedence for credential resolution:

1.  **Direct Key**: If an `api_key` is passed to the constructor, it is used. Combined keys (e.g., `key_modelID`) are split to extract only the API key part. [ultralytics/hub/auth.py:50-54]()
2.  **Saved Settings**: If no key is passed, it attempts to use `SETTINGS.get("api_key")`. [ultralytics/hub/auth.py:54]()
3.  **Google Colab**: If running in a Colab environment without a key, it attempts cookie-based authentication via `auth_with_cookies()`. [ultralytics/hub/auth.py:68-70]()
4.  **Interactive Prompt**: As a fallback, it calls `request_api_key()` to prompt the user for input via `getpass`. [ultralytics/hub/auth.py:72-73]()

Sources: [ultralytics/hub/auth.py:38-159]()

## Resource Resolution and ul:// URIs

The system utilizes `ul://` URIs to reference resources on the Ultralytics Platform without requiring direct URLs. These are resolved to signed URLs using the `resolve_platform_uri` utility.

*   **URI Formats**:
    *   `ul://username/datasets/slug` -> Resolves to a signed URL for NDJSON dataset exports. [ultralytics/utils/checks.py:81-82]()
    *   `ul://username/project/model` -> Resolves to a signed URL for `.pt` model files. [ultralytics/utils/checks.py:82-83]()
*   **Authentication**: Resolution requires an API key provided via `ULTRALYTICS_API_KEY` environment variable or `SETTINGS`. [ultralytics/utils/checks.py:105-107]()
*   **Retries**: `resolve_platform_uri` implements a 5-attempt retry loop with exponential backoff (2s, 4s, 8s, 16s) for network-related failures. [ultralytics/utils/checks.py:124-140]()

Sources: [ultralytics/utils/checks.py:77-167]()

## Google Colab Authentication

For users in Google Colab, the `request_with_credentials` utility enables seamless authentication by leveraging the browser's existing HUB session cookies. It executes a JavaScript `fetch` with `credentials: 'include'` to pass existing session data to the HUB API. [ultralytics/hub/utils.py:45-48]()

**Figure 2: Cookie-based Authentication Sequence**
```mermaid
sequenceDiagram
    participant Auth as "ultralytics.hub.auth.Auth"
    participant Util as "ultralytics.hub.utils.request_with_credentials"
    participant Colab as "google.colab.output"
    participant Browser as "Browser JavaScript"
    participant HUB as "HUB API (/v1/auth/auto)"

    Auth->>Util: "Call request_with_credentials(url)"
    Util->>Colab: "eval_js(Javascript snippet)"
    Colab->>Browser: "Execute fetch(url, {credentials: 'include'})"
    Browser->>HUB: "POST Request with Cookies"
    HUB-->>Browser: "JSON {success: true, data: {idToken: '...'}}"
    Browser-->>Colab: "Resolve Promise"
    Colab-->>Util: "Return JSON"
    Util-->>Auth: "Return authn data"
    Auth->>Auth: "Set self.id_token"
```

Sources: [ultralytics/hub/utils.py:23-61](), [ultralytics/hub/auth.py:128-148]()

## API Communication Utilities

Ultralytics HUB uses a tiered approach to HTTP requests to ensure reliability during model uploads and metrics streaming.

### smart_request Utility

The `smart_request` function is the primary wrapper for HTTP calls. It implements exponential backoff retries and optional threading.

*   **Retry Logic**: Only retries on specific status codes like `408` (Timeout) and `500` (Server Error). [ultralytics/hub/utils.py:124]()
*   **Exponential Backoff**: Waits `2**i` seconds between retries (e.g., 1s, 2s, 4s...). [ultralytics/hub/utils.py:145]()
*   **Rate Limiting**: Detects `429` status codes and logs instructions to wait based on `Retry-After` and `X-RateLimit` headers. [ultralytics/hub/utils.py:156-161]()
*   **Threading**: Can run requests in a daemon thread to prevent blocking the main training loop. [ultralytics/hub/utils.py:171-174]()

### requests_with_progress

Used for large file transfers (like model weights), this function integrates `TQDM` to provide visual feedback during the request. It iterates over response content in 1024-byte chunks and updates the progress bar based on the `content-length` header. [ultralytics/hub/utils.py:84-93]()

Sources: [ultralytics/hub/utils.py:63-94](), [ultralytics/hub/utils.py:96-175]()

## Public HUB Module Functions

The `ultralytics.hub` namespace provides high-level functions for platform interaction.

| Function | Description |
| :--- | :--- |
| `login(api_key, save)` | Authenticates the session. Uses `hub-sdk` to validate the key and updates `SETTINGS` if successful. [ultralytics/hub/__init__.py:25-66]() |
| `logout()` | Clears the `api_key` from `SETTINGS`. [ultralytics/hub/__init__.py:67-71]() |
| `reset_model(model_id)` | Sends a POST to `HUB_API_ROOT/model-reset` to revert a model to an untrained state. [ultralytics/hub/__init__.py:73-87]() |
| `export_model(model_id, format)` | Triggers a remote export request on the HUB platform via `/v1/models/{id}/export`. [ultralytics/hub/__init__.py:96-122]() |
| `get_export(model_id, format)` | Retrieves metadata and download links for a specific model export from `/get-export`. [ultralytics/hub/__init__.py:124-152]() |
| `check_dataset(path, task)` | Uses `HUBDatasetStats` to validate a dataset ZIP file structure before upload. [ultralytics/hub/__init__.py:154-175]() |

Sources: [ultralytics/hub/__init__.py:1-175]()

## Training Session Integration

Authentication and session management are tied into the training lifecycle via `HUBTrainingSession` and platform callbacks.

*   **Session Initialization**: `HUBTrainingSession` parses the model identifier (URL or key), retrieves credentials from `SETTINGS`, and initializes the `HUBClient`. [ultralytics/hub/session.py:46-78]()
*   **Heartbeat Mechanism**: For active training, the session starts heartbeats (default 300s) to monitor the training agent. [ultralytics/hub/session.py:135]()
*   **Metrics Management**: Training metrics are collected and queued. The system uses rate limits (e.g., 3 seconds for metrics, 900s for checkpoints) to control API traffic. [ultralytics/hub/session.py:60-62]()

Sources: [ultralytics/hub/session.py:21-137](), [ultralytics/hub/utils.py:16-20]()

---

# Page: Platform Callbacks and Logging

# Platform Callbacks and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/platform/integrations/amazon-s3.md](docs/en/platform/integrations/amazon-s3.md)
- [docs/en/platform/integrations/azure-blob-storage.md](docs/en/platform/integrations/azure-blob-storage.md)
- [docs/en/platform/integrations/cvat.md](docs/en/platform/integrations/cvat.md)
- [docs/en/platform/integrations/google-cloud-storage.md](docs/en/platform/integrations/google-cloud-storage.md)
- [docs/en/platform/integrations/index.md](docs/en/platform/integrations/index.md)
- [docs/en/platform/integrations/label-studio.md](docs/en/platform/integrations/label-studio.md)
- [docs/en/platform/integrations/labelbox.md](docs/en/platform/integrations/labelbox.md)
- [docs/en/platform/integrations/labelme.md](docs/en/platform/integrations/labelme.md)
- [docs/en/platform/integrations/on-premise.md](docs/en/platform/integrations/on-premise.md)
- [docs/en/platform/integrations/roboflow.md](docs/en/platform/integrations/roboflow.md)
- [docs/en/platform/integrations/slack.md](docs/en/platform/integrations/slack.md)
- [docs/en/reference/utils/autodevice.md](docs/en/reference/utils/autodevice.md)
- [docs/en/reference/utils/callbacks/platform.md](docs/en/reference/utils/callbacks/platform.md)
- [docs/en/reference/utils/events.md](docs/en/reference/utils/events.md)
- [docs/en/reference/utils/logger.md](docs/en/reference/utils/logger.md)
- [ultralytics/utils/autodevice.py](ultralytics/utils/autodevice.py)
- [ultralytics/utils/callbacks/platform.py](ultralytics/utils/callbacks/platform.py)
- [ultralytics/utils/events.py](ultralytics/utils/events.py)
- [ultralytics/utils/logger.py](ultralytics/utils/logger.py)
- [ultralytics/utils/tqdm.py](ultralytics/utils/tqdm.py)

</details>



This page documents the platform integration layer that streams training metrics, console output, and system performance data from a local training run to the Ultralytics Platform. The primary source file is [ultralytics/utils/callbacks/platform.py](), which wires itself into the trainer lifecycle via named callback hooks. Supporting infrastructure lives in [ultralytics/utils/logger.py]() (`ConsoleLogger`, `SystemLogger`), [ultralytics/utils/autodevice.py]() (`GPUInfo`), and [ultralytics/utils/tqdm.py]() (`TQDM`).

For the broader callback system and how platform callbacks are registered alongside HUB, TensorBoard, and Comet integrations, see [4.3](). For the HUB-specific training session and checkpoint upload system, see [9.1](). For the `resolve_platform_uri` function's use in loading `ul://` datasets during training, see [6.2]().

---

## Activation and Prerequisites

The callbacks in `platform.py` are only registered when all of the following conditions are met at import time:

[ultralytics/utils/callbacks/platform.py:527]()

| Condition | Check |
|---|---|
| Tests are not running | `not TESTS_RUNNING` |
| Platform logging enabled or API key present | `SETTINGS.get("platform")` or `os.getenv("ULTRALYTICS_API_KEY")` |
| API key is non-empty | `assert _api_key` |
| `requests` package importable | `import requests` |

If any condition fails, `_api_key` is set to `None` and the exported `callbacks` dict is empty, meaning no platform callbacks are registered.

The `PLATFORM_URL` defaults to `https://platform.ultralytics.com` but can be overridden via environment variables. `PLATFORM_API_URL` is derived as `{PLATFORM_URL}/api/webhooks`.

[ultralytics/utils/callbacks/platform.py:17-28]()

---

## Callback Lifecycle Overview

**Training event flow and platform callbacks**

```mermaid
sequenceDiagram
    participant "Trainer" as ["BaseTrainer"]
    participant "on_pretrain_routine_start" as ["on_pretrain_routine_start"]
    participant "on_pretrain_routine_end" as ["on_pretrain_routine_end"]
    participant "on_fit_epoch_end" as ["on_fit_epoch_end"]
    participant "on_model_save" as ["on_model_save"]
    participant "on_train_end" as ["on_train_end"]
    participant "Platform API" as ["Platform_API"]

    Trainer->>on_pretrain_routine_start: "training begins"
    on_pretrain_routine_start->>Platform API: "POST training_started (sync, retry=4)"
    Platform API-->>on_pretrain_routine_start: "modelId, modelSlug, cancelled?"
    on_pretrain_routine_start->>on_pretrain_routine_start: "starts ConsoleLogger.start_capture()"
    on_pretrain_routine_start->>on_pretrain_routine_start: "starts SystemLogger"

    Trainer->>on_pretrain_routine_end: "after _setup_train"
    on_pretrain_routine_end->>Trainer: "sets trainer.stop=True if cancelled"

    loop "each epoch"
        Trainer->>on_fit_epoch_end: "epoch completes"
        on_fit_epoch_end->>Platform API: "POST epoch_end (async, retry=1)"
        Platform API-->>on_fit_epoch_end: "cancelled?"
        Trainer->>on_model_save: "on_model_save (rate limited: 15 min)"
        on_model_save->>Platform API: "PUT model checkpoint (async)"
    end

    Trainer->>on_train_end: "training ends"
    on_train_end->>on_train_end: "ConsoleLogger.stop_capture()"
    on_train_end->>Platform API: "PUT best model (sync, progress bar)"
    on_train_end->>Platform API: "POST training_complete (sync, retry=4)"
```

Sources: [ultralytics/utils/callbacks/platform.py:527](), [ultralytics/utils/callbacks/platform.py:96-140]()

---

## Callback Functions Reference

### `on_pretrain_routine_start`
[ultralytics/utils/callbacks/platform.py:527]()

Fires once at the beginning of training. Responsibilities:
1. Calls `_get_project_name(trainer)` to derive slugified `project` and `name` strings from `trainer.args` [ultralytics/utils/callbacks/platform.py:527]().
2. Initializes a `ctx` dict on `trainer.platform` holding session state: `model_id`, `last_upload`, `cancelled`, `console_logger`, `system_logger` [ultralytics/utils/callbacks/platform.py:527]().
3. Creates a `ConsoleLogger` instance with `batch_size=5` and `flush_interval=5.0` [ultralytics/utils/callbacks/platform.py:527]().
4. Calls `_get_environment_info()` to collect hostname, OS, Python version, CPU/GPU info, and git metadata [ultralytics/utils/callbacks/platform.py:527]().
5. Sends `training_started` **synchronously** (retry=4) to obtain the `modelId` needed for subsequent API calls [ultralytics/utils/callbacks/platform.py:527]().

### `on_pretrain_routine_end`
[ultralytics/utils/callbacks/platform.py:527]()

Checks `ctx["cancelled"]` and sets `trainer.stop = True` if the platform signaled cancellation before training started. This runs *after* `_setup_train`, which resets `trainer.stop`.

### `on_fit_epoch_end`
[ultralytics/utils/callbacks/platform.py:527]()

Fires at the end of every epoch. Actions:
- Assembles `metrics` from `trainer.label_loss_items`, `trainer.metrics`, and learning rate [ultralytics/utils/callbacks/platform.py:527]().
- At epoch 0: calls `model_info_for_loggers(trainer)` to populate `modelInfo` (parameters, GFLOPs, speed) [ultralytics/utils/callbacks/platform.py:527]().
- Reads system metrics from the `SystemLogger` instance in `ctx["system_logger"]` [ultralytics/utils/callbacks/platform.py:527]().
- Submits `_send_and_check_cancel` to `_executor` (async) [ultralytics/utils/callbacks/platform.py:527]().

### `on_model_save`
[ultralytics/utils/callbacks/platform.py:527]()

Rate-limited to once every 15 minutes (900 seconds). Uploads the best available checkpoint via `_upload_model_async` [ultralytics/utils/callbacks/platform.py:527]().

### `on_train_end`
[ultralytics/utils/callbacks/platform.py:527]()

Fires when training finishes. Actions:
1. Stops `ConsoleLogger` [ultralytics/utils/callbacks/platform.py:527]().
2. Uploads `trainer.best` **synchronously** with a progress bar [ultralytics/utils/callbacks/platform.py:527]().
3. Collects plots from `trainer.plots` and `trainer.validator.plots`, interpolating curve data using `_interp_plot` [ultralytics/utils/callbacks/platform.py:527]().
4. Sends `training_complete` synchronously with final metrics, best epoch, fitness, and plots [ultralytics/utils/callbacks/platform.py:527]().

---

## Helper Utilities

### `_send` / `_send_async`
[ultralytics/utils/callbacks/platform.py:96-140]()

`_send` wraps a POST to `{PLATFORM_API_URL}/training/metrics` with the `Retry` decorator [ultralytics/utils/callbacks/platform.py:108-130](). `_send_async` submits `_send` to `_executor`, a bounded `ThreadPoolExecutor(max_workers=10)` [ultralytics/utils/callbacks/platform.py:28]().

### `_upload_model` / `_upload_model_async`
[ultralytics/utils/callbacks/platform.py:157-220]()

Two-step upload:
1. POST to `{PLATFORM_API_URL}/models/upload` to get a signed GCS URL [ultralytics/utils/callbacks/platform.py:182-189]().
2. PUT the file to that URL using `safe_upload` [ultralytics/utils/callbacks/platform.py:159]().

### `_get_environment_info`
[ultralytics/utils/callbacks/platform.py:527]()

Collects a snapshot of the training environment using `get_cpu_info` and `get_gpu_info` from `torch_utils` [ultralytics/utils/events.py:23]().

| Field | Source |
|---|---|
| `ultralyticsVersion` | `ultralytics.__version__` |
| `hostname` | `socket.gethostname()` |
| `os` | `platform.platform()` |
| `pythonVersion` | `PYTHON_VERSION` |
| `cpuCount` | `os.cpu_count()` |
| `gitCommit` | `GIT.commit[:12]` |
| `gpuCount` | `torch.cuda.device_count()` |

### `_interp_plot`
[ultralytics/utils/callbacks/platform.py:38-63]()

Reduces the size of curve data by interpolating to at most 101 evenly spaced points using `numpy.interp` [ultralytics/utils/callbacks/platform.py:54-56]().

---

## ConsoleLogger

[ultralytics/utils/logger.py:17-190]()

Captures `sys.stdout`, `sys.stderr`, and the `ultralytics` logger [ultralytics/utils/logger.py:96-102]().

**Architecture of ConsoleLogger**

```mermaid
graph TD
    stdout["sys.stdout"] --> cap1["_ConsoleCapture(stdout)"]
    stderr["sys.stderr"] --> cap2["_ConsoleCapture(stderr)"]
    logger["logging.getLogger('ultralytics')"] --> handler["_LogHandler"]

    cap1 --> queue["_queue_log()"]
    cap2 --> queue
    handler --> queue

    queue --> dedup["deduplication + timestamp"]
    dedup --> buffer["buffer list"]

    buffer -- "batch_size reached" --> flush["_flush_buffer()"]
    flushworker["_flush_worker thread"] -- "flush_interval elapsed" --> flush

    flush --> on_flush["on_flush(content, line_count, chunk_id)"]
```

Sources: [ultralytics/utils/logger.py:86-130]()

- **Deduplication**: Progress bar lines (containing Unicode block characters) are rate-limited [ultralytics/utils/logger.py:152-155]().
- **DDP safety**: `start_capture` only activates on `RANK in {-1, 0}` to prevent duplicate logging [ultralytics/utils/logger.py:92-93]().

---

## System Performance Monitoring

### SystemLogger
[ultralytics/utils/logger.py:231-408]()

Collects real-time system metrics per epoch, including CPU, RAM, Disk, and Network usage. It leverages `GPUInfo` for detailed NVIDIA statistics [ultralytics/utils/logger.py:246]().

**Metrics returned by `get_metrics(rates=True)`**
[ultralytics/utils/logger.py:291-384]()

```json
{
  "cpu": 45.2,
  "ram": 12.5,
  "disk": {"read_mbs": 5.1, "write_mbs": 2.2, "used_gb": 120.5},
  "network": {"recv_mbs": 0.5, "sent_mbs": 0.1},
  "gpus": {"0": {"usage": 88, "memory": 4096, "temp": 70, "power": 150}}
}
```

### GPUInfo and CPUInfo
- **GPUInfo**: Manages NVIDIA GPU information via `pynvml` [ultralytics/utils/autodevice.py:11-43](). It provides detailed stats like utilization, memory, temperature, and power draw [ultralytics/utils/autodevice.py:102-112]().
- **CPUInfo**: Integrated via `ultralytics.utils.torch_utils.get_cpu_info` to provide processor metadata [ultralytics/utils/events.py:23](), [ultralytics/utils/callbacks/platform.py:527]().

---

## `resolve_platform_uri`

[ultralytics/utils/callbacks/platform.py:527]()

Resolves `ul://` URIs to signed URLs by authenticating with the Ultralytics Platform. This allows models and datasets to be loaded directly from the platform using a unified URI scheme.

**URI format resolution**

```mermaid
flowchart TD
    input["ul:// URI"] --> parse["split on '/'"]
    parse --> check{"parts[1] == 'datasets'?"}

    check -- "yes" --> dataset_url["/api/webhooks/datasets/{username}/{slug}/export"]
    check -- "no (3 parts)" --> model_url["/api/webhooks/models/{username}/{project}/{model}/download"]

    dataset_url --> get["GET request (allow_redirects=False)"]
    model_url --> get2["GET request (allow_redirects=False)"]

    get --> redir{"3xx redirect?"}
    redir -- "yes" --> signed_url["return Location header"]
    redir -- "no" --> error["Handle Platform Error (401, 403, 404, 409)"]
```

Sources: [ultralytics/utils/callbacks/platform.py:527]()

---

## TQDM Progress Bar

[ultralytics/utils/tqdm.py:22-159]()

A lightweight, zero-dependency progress bar for Ultralytics that provides rich-style output suitable for console, Weights & Biases, and other logging systems [ultralytics/utils/tqdm.py:22-28]().

- **Non-interactive detection**: Automatically detects environments like GitHub Actions and increases `mininterval` to 60s to prevent console flooding [ultralytics/utils/tqdm.py:17-19](), [ultralytics/utils/tqdm.py:134-135]().
- **Unit Scaling**: Supports auto-scaling for bytes/data units (e.g., KB/s, MB/s) [ultralytics/utils/tqdm.py:150-155]().
- **Rate Smoothing**: Uses exponential smoothing for iteration rate calculations [ultralytics/utils/tqdm.py:79-81]().

Sources: [ultralytics/utils/tqdm.py:22-159]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/modes/benchmark.md](docs/en/modes/benchmark.md)
- [docs/en/modes/export.md](docs/en/modes/export.md)
- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
- [docs/en/tasks/classify.md](docs/en/tasks/classify.md)
- [docs/en/tasks/detect.md](docs/en/tasks/detect.md)
- [docs/en/tasks/obb.md](docs/en/tasks/obb.md)
- [docs/en/tasks/pose.md](docs/en/tasks/pose.md)
- [docs/en/tasks/segment.md](docs/en/tasks/segment.md)
- [docs/en/usage/cli.md](docs/en/usage/cli.md)
- [ultralytics/cfg/__init__.py](ultralytics/cfg/__init__.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)

</details>



## Purpose and Scope

This document describes the user-facing interfaces for interacting with Ultralytics YOLO models. The system provides two primary programmatic interfaces: a **Command Line Interface (CLI)** for terminal-based operations and a **Python API** for programmatic integration. Both interfaces provide access to the same underlying functionality—training, validation, prediction, export, tracking, and benchmarking—across the entire YOLO model family, including YOLO11, YOLO26, YOLO12, and specialized variants like RT-DETR and SAM [ultralytics/utils/__init__.py:109-164]().

For details on the command line syntax and supported modes, see [Command Line Interface](#10.1). For details on the Python API surface and method parameters, see [Python API](#10.2).

---

## Interface Architecture

The following table and diagram show how the user interfaces map to the underlying system components. Both interfaces serve as entry points to the unified engine core, leveraging a shared configuration system.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **CLI Entry** | `ultralytics.cfg:entrypoint` | Main CLI parser and dispatcher for `yolo` commands [ultralytics/cfg/__init__.py:96](). |
| **API Entry** | `ultralytics:YOLO` | Primary class for model interaction and lifecycle management [ultralytics/utils/__init__.py:118](). |
| **Config Engine** | `ultralytics.cfg:get_cfg` | Merges `default.yaml` with user overrides from CLI or API [ultralytics/cfg/__init__.py:70](). |
| **Task Mapping** | `TASKS` & `MODES` | Validates supported tasks (e.g., `detect`, `obb`) and modes (e.g., `train`, `export`) [ultralytics/cfg/__init__.py:59-60](). |

### System Mapping Diagram

```mermaid
graph TB
    subgraph "Natural Language / User Space"
        UserCLI["'yolo detect train model=yolo26n.pt ...'"]
        UserPython["'model.train(data=...)'"]
    end
    
    subgraph "Code Entity Space: Entry Points"
        Entrypoint["ultralytics.cfg:entrypoint()"]
        YOLO_Alias["ultralytics:YOLO"]
    end
    
    subgraph "Code Entity Space: Configuration"
        DefaultCfg["ultralytics/cfg/default.yaml"]
        GetCfg["ultralytics.cfg:get_cfg()"]
        TaskMap["ultralytics.cfg:TASKS"]
    end
    
    subgraph "Code Entity Space: Core Operations"
        Train["model.train()"]
        Val["model.val()"]
        Predict["model.predict()"]
        Export["model.export()"]
        Track["model.track()"]
        Benchmark["model.benchmark()"]
    end
    
    UserCLI --> Entrypoint
    UserPython --> YOLO_Alias
    
    Entrypoint --> GetCfg
    YOLO_Alias --> GetCfg
    
    GetCfg --> DefaultCfg
    GetCfg --> TaskMap
    
    Entrypoint --> Train
    Entrypoint --> Val
    Entrypoint --> Predict
    Entrypoint --> Export
    Entrypoint --> Track
    Entrypoint --> Benchmark
    
    YOLO_Alias --> Train
    YOLO_Alias --> Val
    YOLO_Alias --> Predict
    YOLO_Alias --> Export
    YOLO_Alias --> Track
    YOLO_Alias --> Benchmark
```

Sources: [ultralytics/cfg/__init__.py:59-173](), [ultralytics/utils/__init__.py:109-164]()

---

## Command Line Interface (CLI)

The CLI is designed for users who prefer terminal-based workflows, shell scripting, or remote execution. It allows execution of complex computer vision tasks without writing Python code [ultralytics/utils/__init__.py:130-132]().

### CLI Command Syntax
The CLI follows the pattern `yolo TASK MODE ARGS` [ultralytics/cfg/__init__.py:142]():
- **TASK**: Optional (`detect`, `segment`, `classify`, `pose`, `obb`, `semantic`, `depth`). If omitted, the task is often inferred from the model weights [ultralytics/cfg/__init__.py:144]().
- **MODE**: Required (`train`, `val`, `predict`, `export`, `track`, `benchmark`) [ultralytics/cfg/__init__.py:145]().
- **ARGS**: Optional `key=value` pairs that override defaults in `default.yaml`, such as `imgsz=640` or `device=0` [ultralytics/cfg/__init__.py:146-147]().

### Examples
- **Training**: `yolo detect train data=coco8.yaml model=yolo26n.pt epochs=10` [ultralytics/utils/__init__.py:142]().
- **Predicting**: `yolo segment predict model=yolo26n-seg.pt source='https://youtu.be/LNwODJXcvt4' imgsz=320` [ultralytics/utils/__init__.py:145]().
- **Exporting**: `yolo export model=yolo26n-cls.pt format=onnx imgsz=224,128` [ultralytics/utils/__init__.py:151]().

For a full reference of CLI commands and the `yolo solutions` sub-commands (e.g., `count`, `heatmap`), see [Command Line Interface](#10.1).

Sources: [ultralytics/cfg/__init__.py:39-56](), [ultralytics/cfg/__init__.py:96-173](), [ultralytics/utils/__init__.py:130-164]()

---

## Python API

The Python API provides a high-level, object-oriented interface via the `YOLO` class. This interface is optimized for integration into production applications, web services, and interactive notebooks [ultralytics/utils/__init__.py:116-128]().

### The YOLO Class Surface
The `YOLO` class acts as a unified wrapper that handles model loading (from `.pt`, `.yaml`, or Ultralytics HUB), task identification, and execution logic.

```mermaid
graph LR
    subgraph "Python API Entity Mapping"
        API["from ultralytics import YOLO"]
        YOLO_Class["ultralytics.models.yolo.model:YOLO"]
    end

    API --> YOLO_Class
    
    subgraph "Lifecycle Methods"
        M1["model.train(data='coco8.yaml', ...)"]
        M2["model.val()"]
        M3["model.predict(source='image.jpg')"]
        M4["model.export(format='onnx')"]
        M5["model.track(source='video.mp4')"]
        M6["model.benchmark(format='onnx')"]
    end
    
    YOLO_Class --> M1
    YOLO_Class --> M2
    YOLO_Class --> M3
    YOLO_Class --> M4
    YOLO_Class --> M5
    YOLO_Class --> M6
```

### Usage Patterns
- **Model Instantiation**: Models can be built from scratch using a YAML config or loaded from a pretrained `.pt` checkpoint [ultralytics/utils/__init__.py:121-122]().
- **Mode Execution**: Each mode is available as a method on the `YOLO` instance (e.g., `model.train()`, `model.val()`) [ultralytics/utils/__init__.py:125-126]().
- **Direct Inference**: The model instance is callable, returning a list of `Results` objects containing `boxes`, `masks`, `keypoints`, `probs`, or `obb` depending on the task [docs/en/tasks/detect.md:128-138](), [docs/en/tasks/segment.md:136-141]().

For detailed method signatures and programmatic examples, see [Python API](#10.2).

Sources: [ultralytics/utils/__init__.py:116-129](), [docs/en/tasks/detect.md:48-61](), [docs/en/tasks/obb.md:63-73]()

---

## Interface Comparison

Both interfaces are functionally equivalent, sharing the same underlying configuration validation and engine logic.

| Feature | CLI (`yolo`) | Python API (`YOLO`) |
|---------|--------------|---------------------|
| **Primary Use** | Terminal, Bash scripts, Docker | Python scripts, Notebooks, Apps |
| **Syntax** | `yolo task mode args` | `model.mode(args)` |
| **Data Types** | Strings and numeric values | Python objects (Tensors, Lists, PIL, etc.) |
| **Output** | Saves to `runs/` folder by default | Returns `Results` or metrics objects |
| **Special Commands** | `checks`, `settings`, `version` [ultralytics/cfg/__init__.py:166-168]() | `Auth`, `SettingsManager` [ultralytics/utils/checks.py:101-105]() |

Sources: [ultralytics/cfg/__init__.py:139-179](), [ultralytics/utils/__init__.py:109-164](), [docs/en/modes/benchmark.md:67-88]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/region-counting.md](docs/en/guides/region-counting.md)
- [docs/en/guides/security-alarm-system.md](docs/en/guides/security-alarm-system.md)
- [docs/en/modes/benchmark.md](docs/en/modes/benchmark.md)
- [docs/en/modes/export.md](docs/en/modes/export.md)
- [docs/en/reference/utils/__init__.md](docs/en/reference/utils/__init__.md)
- [docs/en/reference/utils/checks.md](docs/en/reference/utils/checks.md)
- [docs/en/solutions/index.md](docs/en/solutions/index.md)
- [docs/en/tasks/classify.md](docs/en/tasks/classify.md)
- [docs/en/tasks/detect.md](docs/en/tasks/detect.md)
- [docs/en/tasks/obb.md](docs/en/tasks/obb.md)
- [docs/en/tasks/pose.md](docs/en/tasks/pose.md)
- [docs/en/tasks/segment.md](docs/en/tasks/segment.md)
- [docs/en/usage/cli.md](docs/en/usage/cli.md)
- [docs/en/usage/simple-utilities.md](docs/en/usage/simple-utilities.md)
- [ultralytics/cfg/__init__.py](ultralytics/cfg/__init__.py)
- [ultralytics/solutions/__init__.py](ultralytics/solutions/__init__.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)

</details>



The Command Line Interface (CLI) provides a unified command-line entry point for all Ultralytics YOLO operations. This page documents the `yolo` CLI syntax, routing logic, configuration system, and available modes and tasks. For programmatic usage via Python scripts, see the Python API documentation.

## CLI Entry Point and Registration

The `yolo` command is registered as a console script entry point during package installation, mapping to the `entrypoint()` function in `ultralytics/cfg/__init__.py`.

**Package Registration:**
The CLI is registered via the package metadata, allowing users to invoke the system using either `yolo` or `ultralytics`. The command line arguments are captured via `sys.argv` and stored in `ARGV` [ultralytics/utils/__init__.py:62]().

Sources: [ultralytics/utils/__init__.py:60-62](), [ultralytics/cfg/__init__.py:1-15](), [ultralytics/cfg/__init__.py:514-611]()

## CLI Command Syntax

The CLI follows a structured syntax pattern with three main components:

```bash
yolo TASK MODE ARGS

# Where:
# TASK (optional) is one of [detect, segment, semantic, classify, pose, obb, depth]
# MODE (required) is one of [train, val, predict, export, track, benchmark]
# ARGS (optional) are any number of custom 'arg=value' pairs like imgsz=320
```

This syntax is defined in the `HELP_MSG` [ultralytics/utils/__init__.py:109-164]() and `CLI_HELP_MSG` [ultralytics/cfg/__init__.py:139-179]() constants which provide usage examples and documentation links.

> **Important:** Arguments must be passed as `arg=value` pairs separated by spaces. Do **not** use `--` prefixes or commas between arguments.
>
> - `yolo predict model=yolo26n.pt imgsz=640 conf=0.25` ✅
> - `yolo predict model yolo26n.pt imgsz 640 conf 0.25` ❌
> - `yolo predict --model yolo26n.pt --imgsz 640 --conf 0.25` ❌

**Alternative Invocations:**
- **Solutions**: `yolo solutions SOLUTION ARGS` for specialized computer vision applications like `count`, `blur`, or `heatmap` [ultralytics/cfg/__init__.py:99-137]().
- **Special commands**: Single-word commands like `yolo help`, `yolo checks`, `yolo version`, `yolo settings`, `yolo copy-cfg`, and `yolo cfg` [ultralytics/utils/__init__.py:151-157]().

Sources: [ultralytics/utils/__init__.py:106-161](), [ultralytics/cfg/__init__.py:138-176]()

## Command Routing Architecture

The following diagram shows how CLI commands are parsed and routed to their respective handlers:

### CLI Routing Flow
```mermaid
graph TB
    CLI["User types 'yolo' command"]
    Entry["entrypoint()<br/>ultralytics/cfg/__init__.py"]
    Parse["parse_argv()<br/>Parse sys.argv"]
    
    Special{{"Special<br/>command?"}}
    Solutions{{"Solutions<br/>command?"}}
    Standard{{"Standard<br/>TASK MODE?"}}
    
    SpecialHandler["handle_special_commands()<br/>help/checks/version/settings/cfg"]
    SolutionsHandler["handle_yolo_solutions()<br/>Load solution classes"]
    
    GetCfg["get_cfg()<br/>Merge default.yaml + overrides"]
    CheckModel["check_model_file_from_stem()<br/>Resolve model path"]
    
    YOLO["YOLO(model)<br/>ultralytics.engine.model.Model"]
    Method["model.MODE()<br/>train/val/predict/export/track"]
    
    CLI --> Entry
    Entry --> Parse
    Parse --> Special
    
    Special -->|"Yes: help, checks, etc"| SpecialHandler
    Special -->|No| Solutions
    
    Solutions -->|"Yes: solutions"| SolutionsHandler
    Solutions -->|No| Standard
    
    Standard -->|Yes| GetCfg
    GetCfg --> CheckModel
    CheckModel --> YOLO
    YOLO --> Method
```

Sources: [ultralytics/cfg/__init__.py:514-611](), [ultralytics/utils/__init__.py:60-62](), [ultralytics/cfg/__init__.py:138-176]()

## Entry Point Implementation

The `entrypoint()` function serves as the main router. It performs initial parsing of `sys.argv` to determine if the user is requesting a special utility, a solution, or a standard model operation.

### entrypoint() Logic
```mermaid
graph LR
    subgraph "entrypoint() Flow"
        Start["sys.argv parsing"]
        
        CheckSpecial{{"Match special<br/>command?"}}
        ExecuteSpecial["Execute and exit:<br/>help/checks/version/<br/>settings/copy-cfg/cfg"]
        
        CheckSolutions{{"'solutions' or<br/>'streamlit-predict'?"}}
        HandleSolutions["handle_yolo_solutions()"]
        
        ParseArgs["Parse TASK MODE ARGS<br/>from sys.argv"]
        GetConfig["get_cfg(overrides)"]
        LoadModel["YOLO(model)"]
        CallMethod["getattr(model, mode)(**kwargs)"]
        
        Start --> CheckSpecial
        CheckSpecial -->|Yes| ExecuteSpecial
        CheckSpecial -->|No| CheckSolutions
        CheckSolutions -->|Yes| HandleSolutions
        CheckSolutions -->|No| ParseArgs
        ParseArgs --> GetConfig
        GetConfig --> LoadModel
        LoadModel --> CallMethod
    end
```

**Key Implementation Details:**
- [ultralytics/cfg/__init__.py:514-611]() - `entrypoint()` main routing logic.
- [ultralytics/cfg/__init__.py:280-324]() - `get_cfg()` configuration merging.
- [ultralytics/utils/checks.py:782-824]() - `check_model_file_from_stem()` model path resolution.

Sources: [ultralytics/cfg/__init__.py:514-611](), [ultralytics/cfg/__init__.py:280-324]()

## Modes of Operation

The CLI supports six primary modes, each corresponding to a lifecycle stage of the model. These modes map directly to methods on the `Model` class (and its `YOLO` subclass).

| Mode | Description | Model Method | Example |
|------|-------------|--------------|---------|
| `train` | Train a model on a custom dataset | `model.train()` | `yolo train data=coco8.yaml epochs=10` |
| `val` | Validate model performance | `model.val()` | `yolo val model=yolo26n.pt data=coco8.yaml` |
| `predict` | Run inference on images/videos | `model.predict()` | `yolo predict model=yolo26n.pt source=bus.jpg` |
| `export` | Export to deployment formats | `model.export()` | `yolo export model=yolo26n.pt format=onnx` |
| `track` | Object tracking in video streams | `model.track()` | `yolo track model=yolo26n.pt source=video.mp4` |
| `benchmark` | Benchmark speed/accuracy across formats | `model.benchmark()` | `yolo benchmark model=yolo26n.pt` |

The `MODES` constant is defined in the configuration module [ultralytics/cfg/__init__.py:59]().

Sources: [ultralytics/cfg/__init__.py:59](), [ultralytics/utils/__init__.py:137]()

## Task Specification

Tasks define the type of computer vision problem the model is designed to solve.

### Task and Model Associations
```mermaid
graph TD
    subgraph "TASKS = frozenset"
        T1["detect"]
        T2["segment"]
        T3["classify"]
        T4["pose"]
        T5["obb"]
        T6["semantic"]
        T7["depth"]
    end
    
    subgraph "Default Models (TASK2MODEL)"
        M1["yolo26n.pt"]
        M2["yolo26n-seg.pt"]
        M3["yolo26n-cls.pt"]
        M4["yolo26n-pose.pt"]
        M5["yolo26n-obb.pt"]
        M6["yolo26n-sem.pt"]
        M7["yolo26n-depth.pt"]
    end
    
    subgraph "Default Datasets (TASK2DATA)"
        D1["coco8.yaml"]
        D2["coco8-seg.yaml"]
        D3["imagenet10"]
        D4["coco8-pose.yaml"]
        D5["dota8.yaml"]
        D6["cityscapes8.yaml"]
        D7["depth8.yaml"]
    end
    
    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    T5 --> M5
    T6 --> M6
    T7 --> M7
    
    T1 --> D1
    T2 --> D2
    T3 --> D3
    T4 --> D4
    T5 --> D5
    T6 --> D6
    T7 --> D7
```

Task constants are defined in the configuration system [ultralytics/cfg/__init__.py:60-87]():
- **TASKS**: `("detect", "segment", "semantic", "depth", "classify", "pose", "obb")`.
- **TASK2DATA**: Maps each task to its default dataset configuration (e.g., `obb` -> `dota8.yaml`).
- **TASK2MODEL**: Maps each task to its default pretrained model (e.g., `segment` -> `yolo26n-seg.pt`).

Sources: [ultralytics/cfg/__init__.py:60-87](), [ultralytics/cfg/__init__.py:144]()

## Configuration System

The CLI uses a hierarchical configuration system that merges defaults from `default.yaml` with user-provided overrides.

### Configuration Merging Pipeline
```mermaid
graph TB
    UserArgs["CLI ARGS (arg=value pairs)"]
    DefaultCfg["DEFAULT_CFG_PATH<br/>ultralytics/cfg/default.yaml"]

    Parse["Parse CLI arguments<br/>split on '=' character"]
    TypeCheck["Type checking<br/>CFG_FLOAT_KEYS, CFG_INT_KEYS,<br/>CFG_BOOL_KEYS, CFG_FRACTION_KEYS"]
    Merge["Merge: {**DEFAULT_CFG, **overrides}"]
    Validate["check_cfg(cfg)<br/>validate types and ranges"]
    Return["IterableSimpleNamespace"]
    
    UserArgs --> Parse
    DefaultCfg --> Merge
    Parse --> TypeCheck
    TypeCheck --> Merge
    Merge --> Validate
    Merge --> Validate
    Validate --> Return
```

**Configuration Files:**
- `ultralytics/cfg/default.yaml` — Central source for all default settings (epochs, batch, imgsz, etc.).
- [ultralytics/utils/__init__.py:70]() — `DEFAULT_CFG_PATH` points to the YAML source.

**Type Validation:**
The `check_cfg()` function [ultralytics/cfg/__init__.py:327-386]() ensures that user overrides match the expected data types:
- `CFG_FLOAT_KEYS`: e.g., `warmup_epochs`, `box`, `cls`, `dfl` [ultralytics/cfg/__init__.py:202-209]().
- `CFG_INT_KEYS`: e.g., `epochs`, `patience`, `workers` [ultralytics/cfg/__init__.py:238-252]().
- `CFG_BOOL_KEYS`: e.g., `save`, `exist_ok`, `pretrained`, `verbose` [ultralytics/cfg/__init__.py:253-269]().
- `CFG_FRACTION_KEYS`: e.g., `conf`, `iou`, `fraction` [ultralytics/cfg/__init__.py:210-237]().

Sources: [ultralytics/cfg/__init__.py:202-386](), [ultralytics/utils/__init__.py:70]()

## Special Commands

The CLI provides utility commands for environment management and inspection.

| Command | Function | Description |
|---------|----------|-------------|
| `yolo help` | Display help | Shows `CLI_HELP_MSG` with usage examples |
| `yolo checks` | Run environment checks | Executes `ultralytics.utils.checks.check_yolo()` |
| `yolo version` | Show version | Prints the package version |
| `yolo settings` | Display settings | Shows current global settings |
| `yolo cfg` | Show default config | Displays the content of `default.yaml` |
| `yolo copy-cfg` | Copy default config | Copies `default.yaml` to the current directory |

**Implementation:**
Special commands are intercepted at the beginning of the CLI entry point [ultralytics/cfg/__init__.py:514-545]().

Sources: [ultralytics/cfg/__init__.py:514-545](), [ultralytics/utils/checks.py:716-779]()

## Solutions Interface

The Solutions sub-commands provide high-level, ready-to-use applications.

### Solutions Dispatch Flow
```mermaid
graph TB
    Cmd["yolo solutions <solution> args"]
    
    Check{{"solution in SOLUTION_MAP?"}}
    
    LoadClass["getattr(ultralytics.solutions, class_name)"]
    Instantiate["solution_class(**kwargs)"]
    Process["solution instance runs"]
    
    TopLevel{{"yolo streamlit-predict?"}}
    StreamlitRun["subprocess.run(['streamlit', 'run', script])"]
    
    Cmd --> Check
    Check -->|"Yes"| LoadClass
    LoadClass --> Instantiate
    Instantiate --> Process
    
    Check -->|"No"| TopLevel
    TopLevel -->|"Yes"| StreamlitRun
```

**Solution Mapping:**
The `SOLUTION_MAP` maps CLI keywords to implementation classes [ultralytics/cfg/__init__.py:39-56]():
- `count` -> `ObjectCounter`
- `heatmap` -> `Heatmap`
- `speed` -> `SpeedEstimator`
- `blur` -> `ObjectBlurrer`
- `queue` -> `QueueManager`

The routing logic is implemented in `handle_yolo_solutions()` [ultralytics/cfg/__init__.py:414-465]().

Sources: [ultralytics/cfg/__init__.py:39-56](), [ultralytics/cfg/__init__.py:414-465]()

## Usage Examples

**Training a Detection Model:**
```bash
yolo detect train data=coco8.yaml model=yolo26n.pt epochs=10 imgsz=640
```
Sources: [ultralytics/utils/__init__.py:142]()

**Running Inference (Predict):**
```bash
yolo predict model=yolo26n-seg.pt source='https://youtu.be/LNwODJXcvt4' imgsz=320
```
Sources: [ultralytics/cfg/__init__.py:153]()

**Exporting to ONNX:**
```bash
yolo export model=yolo26n-cls.pt format=onnx imgsz=224,128
```
Sources: [ultralytics/cfg/__init__.py:159]()

**Running Environment Checks:**
```bash
yolo checks
```
Sources: [ultralytics/cfg/__init__.py:166]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/README.md](docs/README.md)
- [docs/en/guides/azureml-quickstart.md](docs/en/guides/azureml-quickstart.md)
- [docs/en/guides/conda-quickstart.md](docs/en/guides/conda-quickstart.md)
- [docs/en/guides/docker-quickstart.md](docs/en/guides/docker-quickstart.md)
- [docs/en/guides/isolating-segmentation-objects.md](docs/en/guides/isolating-segmentation-objects.md)
- [docs/en/guides/kfold-cross-validation.md](docs/en/guides/kfold-cross-validation.md)
- [docs/en/guides/modal-quickstart.md](docs/en/guides/modal-quickstart.md)
- [docs/en/guides/triton-inference-server.md](docs/en/guides/triton-inference-server.md)
- [docs/en/guides/view-results-in-terminal.md](docs/en/guides/view-results-in-terminal.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/integrations/clearml.md](docs/en/integrations/clearml.md)
- [docs/en/integrations/dvc.md](docs/en/integrations/dvc.md)
- [docs/en/integrations/tensorboard.md](docs/en/integrations/tensorboard.md)
- [docs/en/models/index.md](docs/en/models/index.md)
- [docs/en/quickstart.md](docs/en/quickstart.md)
- [docs/en/usage/callbacks.md](docs/en/usage/callbacks.md)
- [docs/en/usage/engine.md](docs/en/usage/engine.md)
- [docs/en/usage/python.md](docs/en/usage/python.md)
- [docs/en/yolov5/index.md](docs/en/yolov5/index.md)
- [ultralytics/utils/callbacks/base.py](ultralytics/utils/callbacks/base.py)
- [ultralytics/utils/triton.py](ultralytics/utils/triton.py)

</details>



## Purpose and Scope

This document covers the Python API for programmatic usage of Ultralytics YOLO models. It explains model initialization, configuration, training, inference, export, and results handling through the `YOLO` class and related APIs. This interface provides a unified entry point for all Ultralytics tasks including detection, segmentation, pose estimation, classification, and oriented object detection (OBB).

## Architecture Overview

The Python API provides a unified interface for all YOLO operations through a single `Model` class that serves as the base for task-specific model classes.

Title: Python API System Architecture
```mermaid
graph TB
    User["User Code"]
    
    subgraph "Public API Layer"
        YOLO["YOLO<br/>ultralytics/__init__.py"]
        YOLOWorld["YOLOWorld"]
        RTDETR["RTDETR"]
        SAM["SAM"]
        SAM2["SAM2"]
        SAM3["SAM3"]
        FastSAM["FastSAM"]
        NAS["NAS"]
        YOLOE["YOLOE"]
    end
    
    subgraph "Core Model Class"
        Model["Model<br/>engine/model.py"]
    end
    
    subgraph "Operations"
        Train["train()<br/>Calls BaseTrainer"]
        Val["val()<br/>Calls BaseValidator"]
        Predict["predict()<br/>Calls BasePredictor"]
        Track["track()<br/>Calls predictor with tracking"]
        Export["export()<br/>Calls Exporter"]
        Benchmark["benchmark()<br/>Calls benchmark()"]
    end
    
    subgraph "Engine Components"
        BaseTrainer["BaseTrainer<br/>engine/trainer.py"]
        BaseValidator["BaseValidator<br/>engine/validator.py"]
        BasePredictor["BasePredictor<br/>engine/predictor.py"]
        Exporter["Exporter<br/>engine/exporter.py"]
    end
    
    subgraph "Configuration"
        GetCfg["get_cfg()<br/>cfg/__init__.py"]
        DefaultCfg["DEFAULT_CFG<br/>cfg/default.yaml"]
    end
    
    User --> YOLO
    User --> YOLOWorld
    User --> RTDETR
    
    YOLO --> Model
    YOLOWorld --> Model
    RTDETR --> Model
    SAM --> Model
    SAM3 --> Model
    FastSAM --> Model
    NAS --> Model
    YOLOE --> Model
    
    Model --> Train
    Model --> Val
    Model --> Predict
    Model --> Track
    Model --> Export
    Model --> Benchmark
    
    Train --> BaseTrainer
    Val --> BaseValidator
    Predict --> BasePredictor
    Track --> BasePredictor
    Export --> Exporter
    
    Train --> GetCfg
    Val --> GetCfg
    Predict --> GetCfg
    GetCfg --> DefaultCfg
```

**Python API Execution Flow**

Sources: [ultralytics/__init__.py:19-44](), [ultralytics/engine/model.py:29-79]()

## Importing and Model Initialization

### Basic Import Pattern

The primary entry point is the `YOLO` class. For performance, model classes are lazy-loaded upon first access via `__getattr__` in the package root.

```python
from ultralytics import YOLO

# Lazy import - model classes loaded on first access
model = YOLO("yolo26n.pt")
```

All model classes are exported from the main package through lazy loading:

| Model Class | Description |
|------------|-------------|
| `YOLO` | Standard YOLO models (detect, segment, pose, classify, obb, depth, semantic) |
| `YOLOWorld` | Open-vocabulary detection models |
| `YOLOE` | Enhanced YOLO models with open-vocabulary capabilities |
| `RTDETR` | Real-Time DEtection TRansformer models |
| `NAS` | Neural Architecture Search models |
| `SAM` / `SAM2` / `SAM3` | Segment Anything Models (including Promptable Concept Segmentation) |
| `FastSAM` | Fast Segment Anything Model |

Sources: [ultralytics/__init__.py:19-44](), [docs/en/models/index.md:15-35](), [docs/en/index.md:44-46]()

### Model Initialization Patterns

The `Model.__init__` method handles several initialization flows based on the input type. It supports local files, remote URLs, Ultralytics HUB IDs, and Triton Inference Server URIs.

Title: Model Initialization Data Flow
```mermaid
graph LR
    subgraph "Model Sources"
        YAMLFile["YAML Config<br/>yolo26n.yaml"]
        PTFile["PyTorch Weights<br/>yolo26n.pt"]
        HUBModel["HUB Model<br/>model_id"]
        TritonModel["Triton Server<br/>triton://host"]
        ModelInstance["Model Instance"]
    end
    
    subgraph "Initialization Logic"
        IsHub["is_hub_model()"]
        IsTriton["is_triton_model()"]
        InitNew["_new()<br/>From YAML"]
        InitLoad["_load()<br/>From checkpoint"]
    end
    
    subgraph "Internal State"
        ModelObj["Model Object<br/>.model<br/>.task<br/>.ckpt"]
    end
    
    YAMLFile --> InitNew
    PTFile --> InitLoad
    HUBModel --> IsHub
    TritonModel --> IsTriton
    ModelInstance --> ModelObj
    
    IsHub --> InitLoad
    IsTriton --> ModelObj
    InitNew --> ModelObj
    InitLoad --> ModelObj
```

**Model Initialization Flow**

The `Model.__init__()` method performs these primary steps:
1. **HUB Check**: Uses `is_hub_model` to detect if the string is a HUB model ID. If so, it creates a `HUBTrainingSession`. [ultralytics/engine/model.py:123-132]()
2. **Triton Check**: Uses `is_triton_model` to detect `triton://` or `http://` (for Triton) URIs for remote inference. [ultralytics/engine/model.py:134-137](), [docs/en/guides/triton-inference-server.md:189-190]()
3. **New Model**: If the path ends in `.yaml`, it calls `_new()` to build a model from scratch. [ultralytics/engine/model.py:141-142]()
4. **Load Model**: For other extensions (like `.pt`), it calls `_load()` to load a checkpoint. [ultralytics/engine/model.py:144]()

Sources: [ultralytics/engine/model.py:81-147]()

## Core Operations

### Training (`train()`)

The `train()` method initiates model training. It merges default configurations from `default.yaml` with user overrides and dispatches the task to a specific trainer (e.g., `DetectionTrainer`).

Key training arguments:

| Argument | Type | Description |
|----------|------|-------------|
| `data` | str | Path to dataset YAML (e.g., `coco8.yaml`) |
| `epochs` | int | Number of training epochs |
| `imgsz` | int/list | Training image size |
| `batch` | int | Batch size |
| `device` | str/int | Device to train on (e.g., `0` or `cpu`) |
| `resume` | bool | Resume training from a checkpoint |

```python
from ultralytics import YOLO

model = YOLO("yolo26n.pt")
# Train the model
results = model.train(data="coco8.yaml", epochs=3, imgsz=640)
```

Sources: [ultralytics/engine/model.py:486-565](), [docs/en/usage/python.md:26-36](), [docs/en/index.md:68-72]()

### Validation (`val()`)

The `val()` method evaluates model performance. It automatically selects the correct validator based on the model's task.

```python
# Validate pretrained model
metrics = model.val(data="coco8.yaml")
# Access metrics like mAP
print(metrics.box.map)
```

Sources: [ultralytics/engine/model.py:567-613](), [docs/en/usage/python.md:38-39](), [docs/en/usage/python.md:84-116]()

### Prediction (`predict()` and `__call__`)

Prediction is the primary inference interface. The `Model` class implements `__call__`, making the instance callable as a shortcut to `predict()`. It supports various sources including URLs, PIL images, and NumPy arrays.

```python
# Inference on an image
results = model("https://ultralytics.com/images/bus.jpg")  # Shortcut for model.predict()

# Process results list
for result in results:
    boxes = result.boxes  # Boxes object for bbox outputs
    masks = result.masks  # Masks object for segmentation outputs
    result.show()         # Display to screen
```

Sources: [ultralytics/engine/model.py:149-164](), [docs/en/usage/python.md:41-42](), [docs/en/usage/python.md:123-148]()

### Tracking (`track()`)

Tracking adds temporal persistence to detections across video frames. It supports `ByteTrack` and `BoT-SORT`.

```python
# Track video with persistence
results = model.track(source="video.mp4", tracker="bytetrack.yaml", persist=True)
```

Sources: [ultralytics/engine/model.py:413-484](), [docs/en/usage/python.md:150-186](), [docs/en/index.md:95-103]()

### Export (`export()`)

The `export()` method converts the PyTorch model into various deployment formats (ONNX, TensorRT, OpenVINO, TFLite, etc.).

```python
# Export to ONNX
success = model.export(format="onnx", dynamic=True)
```

Sources: [ultralytics/engine/model.py:615-664](), [docs/en/usage/python.md:44-45](), [docs/en/index.md:115-123]()

## Results Objects

Inference returns a list of `Results` objects. Each object contains task-specific tensors wrapped in helper classes.

Title: Results Class and Component Tensors
```mermaid
graph TD
    subgraph "Results Entity"
        R["Results Object<br/>ultralytics/engine/results.py"]
    end
    
    subgraph "Data Components"
        B["Boxes (xyxy, conf, cls)"]
        M["Masks (data, xy)"]
        K["Keypoints (xy, conf)"]
        P["Probs (top1, top5)"]
        O["OBB (xywhr)"]
    end
    
    subgraph "Utilities"
        Plot["plot() -> ndarray"]
        Json["to_json() -> str"]
        Save["save() -> file"]
    end
    
    R --> B
    R --> M
    R --> K
    R --> P
    R --> O
    R --> Plot
    R --> Json
    R --> Save
```

Sources: [docs/en/usage/python.md:163-186](), [docs/en/guides/isolating-segmentation-objects.md:66-78]()

## Callbacks System

The API supports a callback system to hook into model lifecycle events.

```python
from ultralytics import YOLO

def on_predict_batch_end(predictor):
    """Callback triggered at the end of a prediction batch."""
    print(f"Processed batch with {len(predictor.results)} results")

model = YOLO("yolo26n.pt")
model.add_callback("on_predict_batch_end", on_predict_batch_end)
model.predict(source="bus.jpg")
```

Sources: [docs/en/usage/callbacks.md:7-52](), [ultralytics/utils/callbacks/base.py:121-151](), [docs/en/guides/triton-inference-server.md:88-92]()

## Complete Method Surface

| Method | Description | Key Parameters |
|--------|-------------|----------------|
| `train()` | Trains the model on a dataset. | `data`, `epochs`, `imgsz`, `batch`, `device`, `resume` |
| `val()` | Validates model performance. | `data`, `batch`, `imgsz`, `split` |
| `predict()` | Performs inference on sources. | `source`, `conf`, `iou`, `save`, `stream`, `show` |
| `track()` | Performs multi-object tracking. | `source`, `tracker`, `persist` |
| `export()` | Exports to deployment formats. | `format`, `imgsz`, `half`, `int8`, `dynamic` |
| `benchmark()` | Profiles speed and accuracy. | `model`, `imgsz`, `half`, `device` |
| `add_callback()` | Registers a lifecycle event hook. | `event`, `func` |

Sources: [ultralytics/engine/model.py:29-79](), [ultralytics/engine/model.py:486-772](), [docs/en/usage/python.md:49-149]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/fuzz.py](.github/scripts/fuzz.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [.github/workflows/mirror.yml](.github/workflows/mirror.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_integrations.py](tests/test_integrations.py)
- [tests/test_python.py](tests/test_python.py)

</details>



This document describes the development, testing, and release infrastructure for the Ultralytics YOLO repository. It covers the CI/CD pipeline implemented with GitHub Actions, the pytest-based testing framework, the MkDocs documentation system, and automated release workflows for PyPI and Docker Hub.

For details on the CI/CD workflows, see [CI/CD Pipeline](#11.1). For details on the test suite, see [Testing Framework](#11.2). For details on the documentation system, see [Documentation System](#11.3).

---

## CI/CD Pipeline Architecture

The repository uses GitHub Actions to automate testing, benchmarking, documentation builds, and releases. The primary workflow is defined in [.github/workflows/ci.yml:1-250]() and runs on multiple triggers: pushes to `main`, pull requests, scheduled daily runs, and manual workflow dispatches [.github/workflows/ci.yml:13-19]().

### Workflow Overview

```mermaid
graph TB
    subgraph "Triggers"
        Push["push: [main]"]
        PR["pull_request"]
        Schedule["schedule: daily 08:00 UTC"]
        Dispatch["workflow_dispatch"]
    end
    
    subgraph "CI Jobs"
        Benchmarks["Benchmarks Job<br/>ubuntu/macos/arm matrix"]
        Tests["Tests Job<br/>OS x Python x PyTorch matrix"]
        Publish["Publish Job<br/>PyPI trusted publishing"]
        Docker["Docker Job<br/>multi-platform builds"]
        Docs["Publish Docs Job<br/>MkDocs build & Vercel deploy"]
    end
    
    subgraph "Summary and Notifications"
        Summary["Benchmark Summary<br/>aggregate results"]
        Slack["Slack Notification<br/>on release/failure"]
    end
    
    Push --> Tests
    PR --> Tests
    Push --> Docs
    Push --> Publish
    
    Benchmarks --> Summary
    Tests --> Summary
    
    Publish --> Slack
```

**Sources:** [.github/workflows/ci.yml:13-45](), [.github/workflows/publish.yml:171-193](), [.github/workflows/docs.yml:18-28]()

### Job Matrix Configuration

The `Tests` and `Benchmarks` jobs use strategy matrices to validate compatibility across multiple environments:

| Job | OS Variants | Python Versions | PyTorch Versions |
|-----|-------------|-----------------|------------------|
| `Tests` | ubuntu-latest, macos-26, windows-latest, ubuntu-24.04-arm | 3.13, 3.8 | latest, 1.8.0 |
| `Benchmarks` | ubuntu-latest, macos-26, ubuntu-24.04-arm | 3.13 | latest |

The `Tests` job includes specific legacy support for Python 3.8 and PyTorch 1.8.0 [.github/workflows/ci.yml:150-153](). Benchmarks are executed for various model types including `yolo26n`, `yolov8s-worldv2`, and task-specific variants like `-seg`, `-pose`, and `-obb` [.github/workflows/ci.yml:92-115]().

**Sources:** [.github/workflows/ci.yml:56-62](), [.github/workflows/ci.yml:143-153](), [.github/workflows/ci.yml:92-115]()

---

## Testing Framework

The testing framework uses `pytest` with custom configuration and fixtures. Tests are organized into multiple files based on functionality and hardware requirements.

### Test Organization

```mermaid
graph TB
    subgraph "Test Components"
        test_python["test_python.py<br/>Core API & Dataloaders"]
        test_engine["test_engine.py<br/>Trainers & Validators"]
        test_cli["test_cli.py<br/>Subprocess CLI modes"]
        fuzz_py["fuzz.py<br/>Monte Carlo CLI Fuzzing"]
    end
    
    subgraph "Code Entities"
        YOLO_Class["ultralytics.YOLO"]
        BaseTrainer["ultralytics.engine.trainer.BaseTrainer"]
        build_dataloader["ultralytics.data.build.build_dataloader"]
        check_cfg["ultralytics.cfg.check_cfg"]
    end
    
    test_python -- "validates" --> build_dataloader
    test_python -- "instantiates" --> YOLO_Class
    test_engine -- "verifies" --> BaseTrainer
    test_cli -- "executes" --> YOLO_Class
    fuzz_py -- "stresses" --> check_cfg
```

**Sources:** [tests/test_python.py:21-45](), [tests/test_engine.py:13-21](), [.github/scripts/fuzz.py:116-130]()

### Core Testing Capabilities

- **Python API**: Validates `YOLO` model instantiation, device selection logic via `select_device`, and dataloader worker capping [tests/test_python.py:48-60]().
- **Engine Validation**: Tests training, validation, and prediction cycles for all tasks (detect, segment, classify, obb, pose, semantic, depth) [tests/test_engine.py:39-80]().
- **CLI Validation**: Executes shell commands for all YOLO modes using a `run` helper [tests/test_cli.py:17-30]().
- **Fuzzing**: Randomized Monte Carlo mutation of CLI arguments to identify edge-case crashes and validation gaps in the `cfg` layer [.github/scripts/fuzz.py:3-18]().

**Sources:** [tests/test_python.py:48-60](), [tests/test_engine.py:39-80](), [tests/test_cli.py:17-30](), [.github/scripts/fuzz.py:3-18]()

---

## Documentation System

The documentation system uses MkDocs with custom automation scripts to manage a multilingual site with automated reference generation.

### Documentation Build Pipeline

```mermaid
graph TB
    subgraph "Source"
        Markdown["docs/en/*.md"]
        Python["ultralytics/**/*.py docstrings"]
    end
    
    subgraph "Process"
        BuildRef["docs/build_reference.py"]
        BuildDocs["docs/build_docs.py"]
        Ruff["Ruff (F, I, D, UP, RUF, FA)"]
    end
    
    subgraph "Output"
        HTML["site/ directory"]
        Vercel["docs.ultralytics.com"]
    end
    
    Python --> BuildRef
    BuildRef --> Markdown
    Markdown --> BuildDocs
    BuildDocs --> Ruff
    Ruff --> HTML
    HTML --> Vercel
```

**Sources:** [.github/workflows/docs.yml:50-100](), [.github/workflows/docs.yml:103-125]()

The pipeline includes automated `ruff` fixes for docstring compliance [.github/workflows/docs.yml:55-64]() and a specialized reference builder `docs/build_reference.py` [.github/workflows/docs.yml:71](). The build process is validated via `docs/build_docs.py` [.github/workflows/docs.yml:89]().

---

## Release Automation

### PyPI and Package Distribution
The `Publish to PyPI` workflow [.github/workflows/publish.yml:5-195]() automates the distribution process:
- **Version Management**: Compares local version with the online version using `check_pypi_version` [.github/workflows/publish.yml:37-47]().
- **Headless Variants**: Dynamically modifies `pyproject.toml` to build and publish `ultralytics-opencv-headless` [.github/workflows/publish.yml:88-108]().
- **SBOM and Security**: Generates a Software Bill of Materials (SBOM) in SPDX format [.github/workflows/publish.yml:145-167]() and uses trusted publishing via OIDC [.github/workflows/publish.yml:122-129]().

### Docker Images
The `Publish Docker Images` workflow [.github/workflows/docker.yml:5-200]() builds multi-platform images:
- **Matrix Build**: Covers standard `Dockerfile`, `Dockerfile-python`, and `Dockerfile-arm64` [.github/workflows/docker.yml:64-80]().
- **Edge Platforms**: Provides specialized builds for NVIDIA Jetson (JetPack 4/5/6) [.github/workflows/docker.yml:85-99]().
- **Derivatives**: Automates the creation of `runner`, `export`, and `jupyter` variants from base images [.github/workflows/docker.yml:68-73]().

**Sources:** [.github/workflows/publish.yml:21-167](), [.github/workflows/docker.yml:54-105]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/fuzz.py](.github/scripts/fuzz.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/merge-main-into-prs.yml](.github/workflows/merge-main-into-prs.yml)
- [.github/workflows/mirror.yml](.github/workflows/mirror.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/en/help/CI.md](docs/en/help/CI.md)
- [docs/en/help/contributing.md](docs/en/help/contributing.md)
- [examples/YOLOv8-Segmentation-ONNXRuntime-Python/README.md](examples/YOLOv8-Segmentation-ONNXRuntime-Python/README.md)
- [ultralytics/cfg/models/README.md](ultralytics/cfg/models/README.md)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the Ultralytics YOLO repository. It covers the GitHub Actions workflows that automatically test, build, and deploy code changes across multiple platforms and hardware targets.

The pipeline ensures high-quality code by validating changes across multiple operating systems (Ubuntu, macOS, Windows, ARM64), diverse PyTorch versions, and specialized hardware including NVIDIA Jetson and Raspberry Pi.

---

## Overview

The CI/CD pipeline implements a multi-tiered testing and deployment strategy. It prioritizes fast feedback on pull requests while running comprehensive validation on scheduled builds and main branch pushes.

### System Architecture and Data Flow

The following diagram maps the high-level CI/CD logic to the specific GitHub Action workflow files and jobs.

Title: CI/CD Workflow Architecture
```mermaid
graph TB
    subgraph "Trigger_Events"
        Push["Push to main<br/>.github/workflows/ci.yml:14"]
        PR["Pull Request<br/>.github/workflows/ci.yml:16"]
        Schedule["Daily Schedule<br/>.github/workflows/ci.yml:17"]
        Dispatch["Manual Dispatch<br/>.github/workflows/ci.yml:19"]
    end
    
    subgraph "CI_Workflow_[.github/workflows/ci.yml]"
        Benchmarks["Benchmarks Job<br/>Line 47"]
        Tests["Tests Job<br/>Line 136"]
        SlowTests["SlowTests Job<br/>Line 197"]
        GPU["GPU Job<br/>Line 308"]
        RaspberryPi["RaspberryPi Job<br/>Line 341"]
        Jetson["NVIDIA_Jetson Job<br/>Line 398"]
    end
    
    subgraph "Deployment_Pipelines"
        PyPI["Publish to PyPI<br/>.github/workflows/publish.yml"]
        Docker["Docker Build<br/>.github/workflows/docker.yml"]
        Docs["Docs Deploy<br/>.github/workflows/docs.yml"]
        Links["Broken Links<br/>.github/workflows/links.yml"]
    end
    
    subgraph "Notifications_&_Monitoring"
        Summary["Summary Job<br/>Line 511"]
        Slack["Slack Notification<br/>Line 524"]
        CodeCov["CodeCov Upload<br/>Line 119"]
    end
    
    Push --> Benchmarks
    Push --> Tests
    Push --> PyPI
    Push --> Docker
    Push --> Docs
    
    PR --> Benchmarks
    PR --> Tests
    PR --> Docs
    
    Schedule --> SlowTests
    Schedule --> Links
    
    Dispatch --> GPU
    Dispatch --> RaspberryPi
    Dispatch --> Jetson
    
    Benchmarks --> CodeCov
    Tests --> CodeCov
    
    Benchmarks --> Summary
    Tests --> Summary
    SlowTests --> Summary
    Summary --> Slack
```

**Sources:** [.github/workflows/ci.yml:10-45](), [.github/workflows/publish.yml:7-15](), [.github/workflows/docker.yml:10-53](), [.github/workflows/docs.yml:18-28](), [.github/workflows/links.yml:17-21]()

---

## Main CI Workflow (`ci.yml`)

The primary CI workflow is defined in `.github/workflows/ci.yml`. It uses a strategy matrix to test across multiple environments and Python versions.

### Job Graph and Conditions

| Job Name | Trigger Condition | Primary Responsibility |
| :--- | :--- | :--- |
| `Benchmarks` | Not `workflow_dispatch` OR `inputs.benchmarks == 'true'` | Profiles model types (Detect, Cls, Seg, Pose, OBB, World, Sem, Depth) using `yolo26n` [.github/workflows/ci.yml:48-62](). |
| `Tests` | `pull_request` OR `push` | Fast unit testing (pytest) on Ubuntu, macOS, Windows, ARM64 [.github/workflows/ci.yml:136-146](). |
| `SlowTests` | `workflow_dispatch.tests == 'true'` OR `schedule` | Matrix testing across legacy PyTorch versions (1.8.0 to 2.x) [.github/workflows/ci.yml:197-213](). |
| `GPU` | `workflow_dispatch.gpu == 'true'` | CUDA-specific operations on self-hosted runners [.github/workflows/ci.yml:308](). |
| `RaspberryPi` | `workflow_dispatch.raspberrypi == 'true'` | ARM CPU inference validation [.github/workflows/ci.yml:341](). |

**Sources:** [.github/workflows/ci.yml:48-62](), [.github/workflows/ci.yml:136-146](), [.github/workflows/ci.yml:197-213]()

### Implementation Detail: Benchmarks Job
The `Benchmarks` job runs the `benchmark` mode of the YOLO engine to track performance regressions. It uses `uv` for high-speed dependency management and isolates the environment by setting `YOLO_AUTOINSTALL: "false"` [.github/workflows/ci.yml:53-72]().

Title: Benchmark Execution Flow
```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant UV as "ultralytics/actions/setup-uv"
    participant YOLO as "ultralytics.cfg.__init__"
    participant COV as "Coverage.py"

    GHA->>UV: "Install [export] dependencies [.github/workflows/ci.yml:85]"
    GHA->>YOLO: "yolo checks [.github/workflows/ci.yml:90]"
    loop "For each Task Variant"
        GHA->>COV: "coverage run benchmark [.github/workflows/ci.yml:94-115]"
        COV->>YOLO: "benchmark(model='yolo26n.pt', imgsz=160)"
    end
    GHA->>COV: "coverage xml -o coverage-benchmarks.xml [.github/workflows/ci.yml:118]"
    GHA->>GHA: "cat benchmarks.log >> $GITHUB_STEP_SUMMARY [.github/workflows/ci.yml:133]"
```

**Sources:** [.github/workflows/ci.yml:53-135]()

---

## Release Pipeline (`publish.yml`)

The `publish.yml` workflow manages the lifecycle of a PyPI release. It is triggered on pushes to the `main` branch.

### Automated Version Management
1. **Check Job**: Uses `ultralytics-actions` to compare the local version in `ultralytics/__init__.py` with the online version on PyPI via `check_pypi_version()` [.github/workflows/publish.yml:36-44]().
2. **Tag and Release**: If a new version is detected (`increment == 'True'`), it creates a git tag and generates an AI-powered release summary using `ultralytics-actions-summarize-release` [.github/workflows/publish.yml:52-69]().
3. **Build Job**: Generates the source distribution and wheel. It also builds a specialized `ultralytics-opencv-headless` package by dynamically modifying `pyproject.toml` to replace `opencv-python` with `opencv-python-headless` [.github/workflows/publish.yml:84-106]().
4. **Publish Job**: Uses Trusted Publishing via OIDC (`id-token: write`) to upload artifacts to PyPI via `pypa/gh-action-pypi-publish` [.github/workflows/publish.yml:114-128]().
5. **SBOM Job**: Generates a Software Bill of Materials (SPDX JSON) using `anchore/sbom-action` and uploads it to the GitHub Release [.github/workflows/publish.yml:144-166]().

**Sources:** [.github/workflows/publish.yml:21-169]()

---

## Docker Image Builds (`docker.yml`)

Ultralytics maintains a complex hierarchy of Docker images for various hardware architectures and software environments.

### Image Hierarchy and Derivatives
The `docker.yml` workflow uses a build strategy matrix to handle base images and their derivatives [.github/workflows/docker.yml:58-104]().

| Base Dockerfile | Platforms | Derivatives | Tags |
| :--- | :--- | :--- | :--- |
| `Dockerfile` | `linux/amd64` | `Dockerfile-runner`, `Dockerfile-export` | `latest` |
| `Dockerfile-python` | `linux/amd64` | `jupyter`, `cpu`, `runner-cpu`, `python-export` | `latest-python` |
| `Dockerfile-arm64` | `linux/arm64` | (None) | `latest-arm64` |
| `Dockerfile-jetson-*` | `linux/arm64` | (None) | `latest-jetson-jetpack[4,5,6]` |

**Implementation Detail**: The workflow checks if a version tag already exists on DockerHub via a `curl` to the DockerHub API before building to avoid redundant work [.github/workflows/docker.yml:170-182]().

**Sources:** [.github/workflows/docker.yml:62-104](), [.github/workflows/docker.yml:170-182]()

---

## Fuzzing and Stability (`fuzz.yml`)

Ultralytics employs Monte Carlo fuzzing to discover edge-case bugs that fall outside the standard test matrix.

### Fuzzing Strategy
The `fuzz.yml` workflow runs daily at 08:00 UTC (as per `ci.yml` schedule) or manually [.github/workflows/fuzz.yml:13](). It uses the `fuzz.py` script to generate randomized `yolo` CLI commands across four "personalities": `train`, `export`, `predict-val`, and `chaos` [.github/scripts/fuzz.py:48-53]().

- **Personalities**: Weighted selection of modes (e.g., the `train` personality favors `train` mode trials) [.github/scripts/fuzz.py:48-53]().
- **Mutation Kernel**: Randomly mutates CLI arguments using defined pools of valid and invalid values (e.g., `optimizer`, `cache`, `device`, `split`) [.github/scripts/fuzz.py:117-137]().
- **Reporting**: Confirmed crashes or hangs are deduplicated and automatically filed as GitHub issues using the `report` subcommand [.github/scripts/fuzz.py:10-13]().

**Sources:** [.github/scripts/fuzz.py:1-62]()

---

## Documentation and Link Checking

### Docs Pipeline (`docs.yml`)
The documentation pipeline performs several automated maintenance tasks:
- **Ruff Fixes**: Automatically applies linting fixes to the codebase and documentation strings using `ruff check --fix` [.github/workflows/docs.yml:55-64]().
- **Reference Generation**: Executes `docs/build_reference.py` to auto-generate API documentation from source code docstrings [.github/workflows/docs.yml:71]().
- **Validation**: Runs `docs/build_docs.py` to validate the documentation structure [.github/workflows/docs.yml:89]().
- **Deployment**: Triggers a Vercel deployment hook to update `docs.ultralytics.com` [.github/workflows/docs.yml:104-124]().

### Link Checker (`links.yml`)
Uses the `lychee` tool to scan Markdown, HTML, YAML, and Python files for broken URLs. It is configured to accept specific status codes like 401, 403, 429, 500, 502, and 999 to reduce false positives from platforms like LinkedIn or Instagram [.github/workflows/links.yml:3-10](), [.github/workflows/links.yml:46]().

**Sources:** [.github/workflows/docs.yml:50-124](), [.github/workflows/links.yml:3-10](), [.github/workflows/links.yml:39-62]()

---

## Contributing Guidelines and Issue Templates

The repository enforces standards through `CONTRIBUTING.md` and structured issue templates.

### Contributing Workflow
1. **PR Submission**: Contributors are encouraged to fork the repository and create descriptive branches [CONTRIBUTING.md:17-22]().
2. **CLA Signing**: Contributors must sign the Contributor License Agreement by commenting "I have read the CLA Document and I sign the CLA" in their PR [.github/workflows/cla.yml:23](), [CONTRIBUTING.md:44-52]().
3. **Docstring Standards**: New code must follow Google-style docstrings. Examples are provided for single and multiple return values [CONTRIBUTING.md:54-121]().
4. **Automated Formatting**: The `format.yml` workflow (Ultralytics Actions) automatically formats Python (Ruff), YAML, JSON, and Markdown in PRs [.github/workflows/format.yml:25-36]().

### Issue Templates
- **Bug Report**: Requires a "minimum reproducible example" and environment verification [.github/workflows/format.yml:41-42]().
- **Feature Request**: Requires a preceding GitHub issue that has been discussed and approved by maintainers [CONTRIBUTING.md:36-38]().

**Sources:** [CONTRIBUTING.md:13-121](), [.github/workflows/format.yml:21-40](), [.github/workflows/cla.yml:6-32]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cuda.py](tests/test_cuda.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_exports.py](tests/test_exports.py)
- [tests/test_integrations.py](tests/test_integrations.py)
- [tests/test_python.py](tests/test_python.py)
- [ultralytics/__init__.py](ultralytics/__init__.py)
- [ultralytics/engine/exporter.py](ultralytics/engine/exporter.py)
- [ultralytics/engine/model.py](ultralytics/engine/model.py)
- [ultralytics/engine/trainer.py](ultralytics/engine/trainer.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



This page describes the `pytest`-based test suite for the Ultralytics YOLO repository, covering how tests are organized across modules, how shared fixtures and constants are provided, how the slow-test gating mechanism works, and how the test environment is managed.

---

## Overview

All tests reside in the `tests/` directory. The suite is structured as a collection of standalone modules, each targeting a different surface area of the codebase. A shared `tests/__init__.py` (imported as `from tests import ...`) supplies constants and configuration that all test modules depend on.

The primary pytest configuration is managed via `conftest.py`, which handles custom CLI options, the `--slow` flag, per-session seed initialization, and post-test cleanup of exported assets.

---

## Test Suite File Map

**Diagram: Test Module to Subsystem Mapping**

```mermaid
graph TD
    subgraph "tests/"
        conftest["conftest.py"]
        init["__init__.py"]
        tp["test_python.py"]
        tc["test_cuda.py"]
        tcli["test_cli.py"]
        te["test_engine.py"]
        ti["test_integrations.py"]
        texp["test_exports.py"]
    end

    subgraph "ultralytics/"
        model["engine/model.py (YOLO/RTDETR)"]
        trainer["engine/trainer.py (BaseTrainer)"]
        exporter["engine/exporter.py (Exporter)"]
        autobackend["nn/autobackend.py (AutoBackend)"]
        benchmarks["utils/benchmarks.py (benchmark)"]
    end

    conftest --> tp & tc & tcli & te & ti & texp
    init --> tp & tc & tcli & te & ti & texp

    tp --> model
    tc --> trainer & exporter
    tcli --> model
    te --> trainer & exporter
    ti --> trainer
    texp --> exporter & autobackend & benchmarks
```

**Sources:** [tests/test_python.py:1-46](), [tests/test_cuda.py:1-17](), [tests/test_cli.py:1-14](), [tests/test_exports.py:1-44]()

---

## Shared Constants (`tests/__init__.py`)

All test modules import shared constants from `tests/__init__.py`. These constants establish the baseline fixtures used across the suite to ensure consistency.

| Constant | Description |
|---|---|
| `MODEL` | Path to default lightweight weights (e.g., `yolo26n.pt`). |
| `MODELS` | All task-specific model weight filenames including grayscale variants. |
| `CFG` | Default YAML config path for building models from scratch. |
| `SOURCE` | Default single-image source for inference tests (`bus.jpg`). |
| `SOURCES_LIST` | Multi-source list including files, directories, and glob patterns. |
| `TASK_MODEL_DATA` | List of `(task, model, data)` tuples for parametrized tests. |

**Sources:** [tests/test_python.py:20-21](), [tests/test_cuda.py:10-12](), [tests/test_cli.py:12-14]()

---

## `conftest.py` — Session Configuration

`conftest.py` implements pytest hooks to manage the testing lifecycle and prevent race conditions during parallel execution.

### `pytest_addoption`
Registers the `--slow` and `--export-env` command-line flags. The `--slow` flag is used to include computationally expensive tests.

### `pytest_collection_modifyitems`
Filters the collected test items. If `--slow` is not provided, any test marked with `@pytest.mark.slow` is removed from the execution list. It also filters export tests based on the `export-env` ID.

### `isolated_model` Fixture
To prevent race conditions under `pytest-xdist`, this fixture provides an isolated copy of the test model in a temporary directory. This ensures that concurrent export tests do not overwrite each other's output files [tests/test_exports.py:21-22]().

### `pytest_sessionfinish`
Performs cleanup after the test session. It unlinks exported model files (e.g., `.onnx`, `.torchscript`) and removes temporary directories like `*_openvino_model` from the `WEIGHTS_DIR`.

**Diagram: Slow Test Gating Flow**

```mermaid
flowchart TD
    A["pytest invoked"] --> B{"--slow flag present?"}
    B -- "No" --> C["pytest_collection_modifyitems:\nremove items with 'slow' keyword"]
    B -- "Yes" --> D["All collected items pass through"]
    C --> E["Execute standard tests"]
    D --> F["Execute standard + @pytest.mark.slow tests"]
    E --> G["pytest_sessionfinish: cleanup assets"]
    F --> G
```

**Sources:** [tests/test_exports.py:66-67](), [tests/test_cuda.py:48-50]()

---

## Test Modules

### `test_python.py` — Python API Tests

Tests the high-level `YOLO` and `RTDETR` model classes and their Python-facing methods.

* **Dataloader Validation:** Verifies that tiny datasets cap workers to batch counts to avoid overhead [tests/test_python.py:48-61]().
* **Config Validation:** Ensures that the `get_cfg` function correctly rejects invalid scalar overrides [tests/test_python.py:112-130]().
* **Device Selection:** Extensive testing of `torch_utils.select_device` to ensure idempotency and correct handling of `CUDA_VISIBLE_DEVICES` [tests/test_python.py:138-166]().

**Sources:** [tests/test_python.py:48-166]()

---

### `test_cuda.py` — CUDA-Specific Tests

This module verifies hardware-specific features and only executes if CUDA is available.

* **AMP Training:** Calls `check_amp(model)` to verify Automatic Mixed Precision functionality [tests/test_cuda.py:42-45]().
* **Export Matrix:** A `@pytest.mark.slow` test that parametrizes across tasks, dynamic shapes, and batch sizes to verify ONNX and TensorRT export integrity [tests/test_cuda.py:60-74]().
* **TensorRT Matrix:** Tests YOLO model export to TensorRT (`.engine`) format for various configurations, including INT8 and FP16 quantization [tests/test_cuda.py:88-118]().
* **DDP Training:** Verifies multi-GPU training workflows and ensures `CUDA_VISIBLE_DEVICES` is never mutated by the trainer [tests/test_cuda.py:140-154]().

**Sources:** [tests/test_cuda.py:42-154]()

---

### `test_cli.py` — CLI Tests

Validates the `yolo` command-line entrypoint using `subprocess.run` [tests/test_cli.py:17-19]().

* **Special Modes:** Tests `help`, `checks`, `version`, and `settings` commands [tests/test_cli.py:22-30]().
* **Core Modes:** Exercises `train`, `val`, `predict`, and `export` across different tasks [tests/test_cli.py:87-117]().
* **Knowledge Distillation:** Verifies the `distill` training workflow via CLI using `distill_model` arguments [tests/test_cli.py:119-130]().
* **Model-Specific CLI:** Validates `RTDETR` and `FastSAM` CLI interfaces [tests/test_cli.py:133-159]().

**Sources:** [tests/test_cli.py:17-159]()

---

### `test_exports.py` — Export Formats

Specifically targets the `Exporter` class and `AutoBackend` to ensure cross-platform compatibility.

* **Format Metadata:** Tests the `export_formats()` dictionary for consistency and valid arguments [ultralytics/engine/exporter.py:144-229]().
* **Quantization Logic:** Verifies that legacy `half`/`int8` flags are correctly canonicalized to the unified `quantize` argument [tests/test_exports.py:128-136]().
* **Benchmarking:** Ensures that `model.benchmark()` correctly forwards legacy precision flags to the underlying benchmark utility [tests/test_exports.py:138-145]().
* **INT8 Calibration:** Validates that static quantization correctly identifies weighted ops and handles dataset splits for calibration [tests/test_exports.py:76-97](), [tests/test_exports.py:162-170]().

**Sources:** [ultralytics/engine/exporter.py:144-229](), [tests/test_exports.py:76-170]()

---

### `test_engine.py` — Engine-Level Tests

Tests internal engine components directly by instantiating `Trainer`, `Validator`, and `Predictor` subclasses rather than using the `YOLO` wrapper.

* **NDJSON Converter:** Specifically tests `convert_ndjson_to_yolo_if_needed` to ensure dataset conversion from NDJSON to YOLO format works as expected during the training pipeline [ultralytics/engine/trainer.py:29]().
* **Trainer Lifecycle:** Exercises the `BaseTrainer` initialization, including DDP setup and directory creation [ultralytics/engine/trainer.py:72-176]().

**Sources:** [ultralytics/engine/trainer.py:29-176]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build_docs.py](docs/build_docs.py)
- [docs/build_reference.py](docs/build_reference.py)
- [docs/en/guides/index.md](docs/en/guides/index.md)
- [docs/en/guides/model-deployment-options.md](docs/en/guides/model-deployment-options.md)
- [docs/en/guides/model-deployment-practices.md](docs/en/guides/model-deployment-practices.md)
- [docs/en/guides/model-testing.md](docs/en/guides/model-testing.md)
- [docs/en/integrations/hailo.md](docs/en/integrations/hailo.md)
- [docs/en/integrations/index.md](docs/en/integrations/index.md)
- [docs/en/reference/data/converter.md](docs/en/reference/data/converter.md)
- [docs/mkdocs_github_authors.yaml](docs/mkdocs_github_authors.yaml)
- [mkdocs.yml](mkdocs.yml)
- [ultralytics/data/augment.py](ultralytics/data/augment.py)
- [ultralytics/data/base.py](ultralytics/data/base.py)
- [ultralytics/data/converter.py](ultralytics/data/converter.py)
- [ultralytics/data/dataset.py](ultralytics/data/dataset.py)
- [ultralytics/data/utils.py](ultralytics/data/utils.py)
- [ultralytics/nn/backends/hailo.py](ultralytics/nn/backends/hailo.py)
- [ultralytics/utils/instance.py](ultralytics/utils/instance.py)

</details>



This page covers the MkDocs-based documentation build pipeline used to produce the Ultralytics docs site at `docs.ultralytics.com`. It describes the automation script, MkDocs configuration, Jinja macro rendering, HTML post-processing, and the UI overrides (JavaScript, CSS, HTML templates) that customize the Material theme.

For the CI/CD workflows that trigger documentation builds, see [11.1](). For the test suite, see [11.2]().

---

## Build Pipeline Overview

The full build is orchestrated by `docs/build_docs.py`. The script streamlines generating localized documentation and updating HTML links for correct formatting.

**Build Pipeline — `docs/build_docs.py`**

```mermaid
flowchart TD
    A["prepare_docs_markdown()"] --> B["build_reference_docs()"]
    B --> C["render_jinja_macros()"]
    C --> D["zensical build -f mkdocs.yml"]
    D --> E["update_docs_html()"]
    E --> F["postprocess_site() (mkdocs-ultralytics-plugin)"]
    F --> G["minify_files()"]

    A --> A1["clone ultralytics/docs repo"]
    A --> A2["update_markdown_files() per .md"]
    C --> C1["minijinja Environment render_str()"]
    E --> E1["_process_html_file() per .html"]
    E1 --> E2["update_docs_soup()"]
    E1 --> E3["_rewrite_md_links()"]
```

Sources: `[docs/build_docs.py:24-25]()`, `[docs/build_docs.py:84-85]()`, `[docs/build_docs.py:228-230]()`

---

## Stage 1: Markdown Preparation

`prepare_docs_markdown()` performs cleanup and synchronization before the MkDocs build starts.

1.  **Cleanup**: Removes existing `site/` and `docs/repos/` directories [docs/build_docs.py:26-28]().
2.  **External Sync**: Clones the `ultralytics/docs` repository to fetch the latest comparison guides and copies them into `docs/en/compare/` [docs/build_docs.py:30-36]().
3.  **Frontmatter Injection**: Calls `update_markdown_files()` on every `.md` file to ensure standardized metadata [docs/build_docs.py:40-41]().

`update_markdown_files()` applies the following transformations:
*   **Normalization**: Replaces curly apostrophes with standard ones [docs/build_docs.py:49-50]().
*   **Frontmatter**: Adds a default YAML block (`comments`, `description`, `keywords`) if missing [docs/build_docs.py:53-58]().
*   **Formatting**: Ensures MkDocs content-tab lines (`=== `) are properly padded with newlines for correct rendering [docs/build_docs.py:61-74]().

Sources: `[docs/build_docs.py:24-82]()`

---

## Stage 2: Jinja Macro Rendering

`render_jinja_macros()` utilizes the `minijinja` library to resolve dynamic expressions in Markdown files before MkDocs processes them.

**Context Construction**:
*   The script loads `mkdocs.yml` and `ultralytics/cfg/default.yaml` into a single dictionary [docs/build_docs.py:86-114]().
*   A `minijinja.Environment` is initialized with this context, including a custom `indent` filter to maintain compatibility with legacy Jinja templates [docs/build_docs.py:116-142]().
*   Markdown files are read, their frontmatter is temporarily stripped, and the body is rendered via `env.render_str()` [docs/build_docs.py:155-173]().

This allows documentation to use variables from the global configuration, such as model names or default training arguments, ensuring consistency between code and docs.

Sources: `[docs/build_docs.py:84-180]()`

---

## Stage 3: MkDocs Build

The site is built using the `mkdocs.yml` configuration file, which utilizes the Material theme and various plugins.

### `mkdocs.yml` Key Settings

| Key | Value | Description |
| :--- | :--- | :--- |
| `docs_dir` | `docs/en/` | Source directory for English Markdown [mkdocs.yml:16]() |
| `site_dir` | `site/` | Destination for generated HTML [mkdocs.yml:17]() |
| `theme.name` | `material` | Uses the MkDocs Material theme [mkdocs.yml:22]() |
| `edit_uri` | `.../docs/en/` | Links back to source for contributions [mkdocs.yml:13]() |

### Navigation and Localization
The site supports 13 alternate languages, including Chinese, Korean, Japanese, Russian, and Arabic [mkdocs.yml:44-83](). The navigation (`nav`) is structured into sections like Home, Modes, Tasks, and Models [mkdocs.yml:133-198]().

Sources: `[mkdocs.yml:1-211]()`

---

## Stage 4: HTML Post-Processing

While the primary build is handled by MkDocs, the `build_docs.py` script includes logic to back up and restore documentation sources to ensure the repository remains clean after rendering macros [docs/build_docs.py:181-215]().

**Key Documentation Integrations**:
*   **Training Integrations**: The system documents integrations with platforms like Comet ML, ClearML, and W&B [docs/en/integrations/index.md:34-64]().
*   **Deployment Integrations**: Extensive documentation for edge hardware like Ambarella, Axelera, CoreML, Hailo, and NCNN [docs/en/integrations/index.md:70-90]().
*   **Hailo Export Flow**: Specific technical documentation describes the transformation of `.pt` models to `HEF` via ONNX and the Hailo Dataflow Compiler (DFC) [docs/en/integrations/hailo.md:33-50]().

Sources: `[docs/build_docs.py:181-226]()`, `[docs/en/integrations/index.md:24-90]()`, `[docs/en/integrations/hailo.md:33-50]()`

---

## UI Overrides and Overlays

The documentation system uses specialized UI features to improve user experience and provide technical insights.

### UI Logic and Components

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User browsing integrations"["User browsing integrations"]
        "Developer reading API"["Developer reading API"]
    end

    subgraph "Code Entity Space"
        "docs/build_reference.py"["docs/build_reference.py"]
        "docs/build_docs.py"["docs/build_docs.py"]
        "mkdocs.yml"["mkdocs.yml"]
    end

    "User browsing integrations" -- "Views Hailo guide" --> "mkdocs.yml"
    "Developer reading API" -- "Triggers build" --> "docs/build_reference.py"
    "docs/build_reference.py" -- "Generates stubs" --> "docs/build_docs.py"
    "docs/build_docs.py" -- "Renders macros" --> "mkdocs.yml"
```

Sources: `[docs/build_docs.py:13-14]()`, `[docs/build_reference.py:1-9]()`, `[mkdocs.yml:3-5]()`

### Specialized UI Features
*   **Frontmatter Management**: Automated addition of SEO descriptions and keywords to all pages [docs/build_docs.py:53-58]().
*   **Reference Badges**: The build system supports specific rendering for API components like classes and functions via `mkdocstrings` [docs/build_reference.py:177-179]().
*   **Comparison Guides**: Automated fetching of comparison documentation from a dedicated repository [docs/build_docs.py:30-36]().

Sources: `[docs/build_docs.py:30-58]()`, `[docs/build_reference.py:177-179]()`

---

## Reference Documentation System

The API Reference section is built by `docs/build_reference.py`. It recursively walks the `ultralytics/` directory to extract classes and functions.

**Reference Build Flow**:
1.  **Extraction**: Uses `ast` and regex to find top-level symbols in Python files [docs/build_reference.py:123-128]().
2.  **Stub Generation**: Creates Markdown "placeholders" that use the `mkdocstrings` syntax (e.g., `## ::: ultralytics.data.converter.convert_coco`) [docs/build_reference.py:156-184]().
3.  **Docstring Parsing**: Parses Google-style docstrings into structured objects containing parameters, returns, and examples [docs/build_reference.py:75-88]().
4.  **SEO Titles**: Automatically injects concise titles into reference frontmatter for better search visibility [docs/build_reference.py:131-141]().

Sources: `[docs/build_reference.py:1-186]()`

---

# Page: Object Tracking

# Object Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/trackers/track_tracker.md](docs/en/reference/trackers/track_tracker.md)
- [ultralytics/trackers/bot_sort.py](ultralytics/trackers/bot_sort.py)
- [ultralytics/trackers/byte_tracker.py](ultralytics/trackers/byte_tracker.py)
- [ultralytics/trackers/deep_oc_sort.py](ultralytics/trackers/deep_oc_sort.py)
- [ultralytics/trackers/fast_tracker.py](ultralytics/trackers/fast_tracker.py)
- [ultralytics/trackers/oc_sort.py](ultralytics/trackers/oc_sort.py)
- [ultralytics/trackers/track.py](ultralytics/trackers/track.py)
- [ultralytics/trackers/track_tracker.py](ultralytics/trackers/track_tracker.py)
- [ultralytics/trackers/utils/gmc.py](ultralytics/trackers/utils/gmc.py)
- [ultralytics/trackers/utils/kalman_filter.py](ultralytics/trackers/utils/kalman_filter.py)
- [ultralytics/trackers/utils/matching.py](ultralytics/trackers/utils/matching.py)
- [ultralytics/trackers/utils/stracks.py](ultralytics/trackers/utils/stracks.py)

</details>



Object tracking in the Ultralytics YOLO ecosystem extends standard object detection by maintaining unique identifiers (IDs) for objects across consecutive video frames. The system is designed for real-time performance and supports multiple state-of-the-art tracking algorithms that can be seamlessly integrated with detection, segmentation, and pose estimation models.

### System Architecture

The tracking system is built on a modular architecture where the `BasePredictor` in the engine layer interacts with specialized tracker classes. When `mode='track'` is invoked, the system registers specific callbacks to the prediction pipeline to handle tracker initialization and state updates. This is primarily managed by `register_tracker`, which attaches `on_predict_start` and `on_predict_postprocess_end` to the model's lifecycle [ultralytics/trackers/track.py:133-156]().

#### Tracking Workflow Diagram
This diagram illustrates the relationship between the prediction engine and the tracking components, including the association with specific code entities.

```mermaid
graph TD
    subgraph "engine_layer" ["ultralytics/engine/predictor.py"]
        [BasePredictor] -- "triggers" --> [on_predict_start]
        [BasePredictor] -- "triggers" --> [on_predict_postprocess_end]
    end

    subgraph "tracker_dispatch" ["ultralytics/trackers/track.py"]
        [on_predict_start] -- "reads" --> [TRACKER_MAP]
        [on_predict_start] -- "instantiates" --> [BYTETracker]
        [on_predict_start] -- "instantiates" --> [BOTSORT]
        [on_predict_start] -- "instantiates" --> [FASTTracker]
        [on_predict_start] -- "instantiates" --> [OCSORT]
        [on_predict_postprocess_end] -- "calls" --> [tracker.update]
    end

    subgraph "algorithm_implementations" ["ultralytics/trackers/"]
        [BYTETracker] -- "updates" --> [STrack]
        [BOTSORT] -- "updates" --> [BOTrack]
        [TRACKTRACK] -- "updates" --> [TTSTrack]
        [FASTTracker] -- "updates" --> [FastSTrack]
        [OCSORT] -- "updates" --> [OCSortTrack]
    end

    [tracker.update] -- "returns" --> [Results]
```
**Sources:** [ultralytics/trackers/track.py:20-27](), [ultralytics/trackers/track.py:30-90](), [ultralytics/trackers/track.py:92-132](), [ultralytics/trackers/track.py:133-156]()

---

### Tracker Algorithms

Ultralytics provides a diverse suite of tracking algorithms, ranging from motion-based to feature-heavy ReID-enabled systems.

*   **ByteTrack:** Associates nearly every detection box instead of only high-score ones. It uses a two-stage matching process via `matching.linear_assignment` to recover objects from low-confidence detections [ultralytics/trackers/byte_tracker.py:17-51]().
*   **BoT-SORT:** An evolution of ByteTrack that adds Global Motion Compensation (GMC) and optional Re-Identification (ReID) features. It uses `KalmanFilterXYWH` for state estimation [ultralytics/trackers/bot_sort.py:135-154]().
*   **FastTracker:** An occlusion-aware multi-object tracker that uses a bounded ring-buffer of Kalman states (`mean_history`) to roll back state when occlusions are detected [ultralytics/trackers/fast_tracker.py:104-135]().
*   **TrackTrack:** Captures raw pre-NMS predictions via `attach_raw_preds_hook` and uses `_track_aware_nms` to recover detections that tight NMS might have dropped [ultralytics/trackers/track_tracker.py:136-153]().
*   **OC-SORT & Deep OC-SORT:** Observation-Centric trackers that focus on state recovery during long-term occlusions using components like ORU (Observation-centric Re-Update) and OCM (Observation-Centric Momentum) [ultralytics/trackers/oc_sort.py:165-170](), [ultralytics/trackers/deep_oc_sort.py:17-28]().

#### Algorithm Hierarchy and Code Entities
The following diagram maps high-level tracking concepts to their implementation classes and utility components.

```mermaid
graph BT
    subgraph "Math_and_Motion" ["ultralytics/trackers/utils/"]
        [KalmanFilterXYAH] -- "motion_model" --> [STrack]
        [KalmanFilterXYWH] -- "motion_model" --> [BOTrack]
        [GMC] -- "camera_motion" --> [BOTSORT]
        [matching] -- "data_association" --> [BYTETracker]
    end

    subgraph "Track_Units" ["ultralytics/trackers/"]
        [STrack] -- "base_representation" --> [BYTETracker]
        [BOTrack] -- "reid_representation" --> [BOTSORT]
        [BOTrack] -- "inherits" --> [STrack]
        [DeepOCSortTrack] -- "inherits" --> [OCSortTrack]
        [OCSortTrack] -- "inherits" --> [STrack]
        [FastSTrack] -- "inherits" --> [STrack]
    end

    subgraph "Controller_Classes" ["ultralytics/trackers/"]
        [BYTETracker] -- "logic" --> [BOTSORT]
        [BYTETracker] -- "logic" --> [FASTTracker]
        [OCSORT] -- "logic" --> [DeepOCSORT]
    end
```
**Sources:** [ultralytics/trackers/byte_tracker.py:17-51](), [ultralytics/trackers/bot_sort.py:18-49](), [ultralytics/trackers/utils/kalman_filter.py:8-35](), [ultralytics/trackers/utils/gmc.py:13-41](), [ultralytics/trackers/utils/matching.py:18-59](), [ultralytics/trackers/fast_tracker.py:18-43](), [ultralytics/trackers/oc_sort.py:16-27]()

For deep technical details on Kalman filter state vectors, IoU matching, and GMC methods, see **[Tracker Algorithms](#12.1)**.

---

### Tracking Integration and Configuration

Tracking is integrated into the YOLO prediction pipeline via the `model.track()` method. It utilizes the `AutoBackend` for inference and manages tracker instances across video streams.

#### Key Integration Components
| Component | Description | File Reference |
| --- | --- | --- |
| `TRACKER_MAP` | Registry of supported trackers (bytetrack, botsort, fasttrack, deepocsort, etc.). | [ultralytics/trackers/track.py:20-27]() |
| `on_predict_start` | Initializes a tracker for each batch item and sets up ReID hooks or feature extraction. | [ultralytics/trackers/track.py:30-90]() |
| `persist` flag | Determines if tracker states should be reused or cleared between calls. | [ultralytics/trackers/track.py:35-47]() |
| `on_predict_postprocess_end` | Coordinates the `tracker.update` call and result synchronization. | [ultralytics/trackers/track.py:92-132]() |

#### Configuration Parameters
Trackers are governed by YAML configuration files (e.g., `bytetrack.yaml`, `botsort.yaml`) that define thresholds and behavior:
*   **Motion Compensation:** `method` (orb, sift, ecc, sparseOptFlow) in the `GMC` class [ultralytics/trackers/utils/gmc.py:43-84]().
*   **Feature Smoothing:** `alpha` factor for Exponential Moving Average (EMA) of appearance features in `BOTrack` [ultralytics/trackers/bot_sort.py:67-76]().
*   **Occlusion Handling:** Parameters like `occ_cover_thresh` and `mean_history` length for recovering lost targets in `FASTTracker` [ultralytics/trackers/fast_tracker.py:118-131]().

For details on integrating tracking into custom pipelines and modifying YAML settings, see **[Tracking Integration and Configuration](#12.2)**.

**Sources:** [ultralytics/trackers/track.py:30-132](), [ultralytics/trackers/bot_sort.py:67-76](), [ultralytics/trackers/utils/gmc.py:43-84](), [ultralytics/trackers/fast_tracker.py:118-131]()

---

# Page: Tracker Algorithms

# Tracker Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/depth/kitti.md](docs/en/datasets/depth/kitti.md)
- [docs/en/reference/trackers/track_tracker.md](docs/en/reference/trackers/track_tracker.md)
- [docs/en/tasks/depth.md](docs/en/tasks/depth.md)
- [docs/macros/yolo-depth-speed-comparison.md](docs/macros/yolo-depth-speed-comparison.md)
- [ultralytics/cfg/datasets/depth-kitti.yaml](ultralytics/cfg/datasets/depth-kitti.yaml)
- [ultralytics/models/yolo/depth/calibrate.py](ultralytics/models/yolo/depth/calibrate.py)
- [ultralytics/models/yolo/depth/train.py](ultralytics/models/yolo/depth/train.py)
- [ultralytics/models/yolo/depth/val.py](ultralytics/models/yolo/depth/val.py)
- [ultralytics/nn/backends/pytorch.py](ultralytics/nn/backends/pytorch.py)
- [ultralytics/trackers/bot_sort.py](ultralytics/trackers/bot_sort.py)
- [ultralytics/trackers/byte_tracker.py](ultralytics/trackers/byte_tracker.py)
- [ultralytics/trackers/deep_oc_sort.py](ultralytics/trackers/deep_oc_sort.py)
- [ultralytics/trackers/fast_tracker.py](ultralytics/trackers/fast_tracker.py)
- [ultralytics/trackers/oc_sort.py](ultralytics/trackers/oc_sort.py)
- [ultralytics/trackers/track.py](ultralytics/trackers/track.py)
- [ultralytics/trackers/track_tracker.py](ultralytics/trackers/track_tracker.py)
- [ultralytics/trackers/utils/gmc.py](ultralytics/trackers/utils/gmc.py)
- [ultralytics/trackers/utils/kalman_filter.py](ultralytics/trackers/utils/kalman_filter.py)
- [ultralytics/trackers/utils/matching.py](ultralytics/trackers/utils/matching.py)
- [ultralytics/trackers/utils/reid.py](ultralytics/trackers/utils/reid.py)
- [ultralytics/trackers/utils/stracks.py](ultralytics/trackers/utils/stracks.py)

</details>



The Ultralytics tracking system provides robust multi-object tracking (MOT) capabilities by integrating state-of-the-art algorithms like **ByteTrack**, **BoT-SORT**, **FastTracker**, **Deep OC-SORT**, and **TrackTrack** directly into the YOLO inference pipeline. These trackers handle object persistence across frames using Kalman filter state estimation, sophisticated data association, and Global Motion Compensation (GMC).

## Tracker Class Hierarchy

The tracking system is built on a modular class hierarchy. `BaseTrack` provides the fundamental state management, which is then extended by specialized tracklet classes.

### Core Tracking Classes
*   **`BaseTrack`**: The base class for all tracklets, managing unique IDs and lifecycle states (`Tracked`, `Lost`, `Removed`) [ultralytics/trackers/basetrack.py:11-11]().
*   **`STrack`**: Extends `BaseTrack` to include a Kalman filter (`KalmanFilterXYAH`) for state estimation and bounding box coordinate conversions [ultralytics/trackers/byte_tracker.py:17-51]().
*   **`BOTrack`**: Extends `STrack` for BoT-SORT, adding appearance features (ReID), feature smoothing via exponential moving average (EMA), and a specialized Kalman filter (`KalmanFilterXYWH`) [ultralytics/trackers/bot_sort.py:18-48]().
*   **`FastSTrack`**: Extends `STrack` with a bounded ring-buffer (`mean_history`) for occlusion rollback and specific occlusion bookkeeping [ultralytics/trackers/fast_tracker.py:18-43]().
*   **`OCSortTrack`**: Extends `STrack` to implement Observation-Centric logic, storing real detector observations to compute velocity direction [ultralytics/trackers/oc_sort.py:16-27]().
*   **`DeepOCSortTrack`**: Extends `OCSortTrack` with ReID embedding storage and confidence-adaptive embedding updates [ultralytics/trackers/deep_oc_sort.py:17-28]().
*   **`TTSTrack`**: A specialized tracklet for the `TrackTrack` algorithm, inheriting from `BOTrack` and implementing history-based box retrieval and velocity estimation [ultralytics/trackers/track_tracker.py:206-218]().

### Tracker Implementation Classes
*   **`BYTETracker`**: Implements the ByteTrack logic, prioritizing high-score detections and recovering low-score detections through secondary association [ultralytics/trackers/byte_tracker.py:177-185]().
*   **`BOTSORT`**: Extends `BYTETracker` to include Global Motion Compensation (GMC) and Re-Identification (ReID) features [ultralytics/trackers/bot_sort.py:134-160]().
*   **`FASTTracker`**: An occlusion-aware ByteTrack-style tracker that uses vectorized coverage matrices to roll back Kalman states during occlusions [ultralytics/trackers/fast_tracker.py:104-132]().
*   **`OCSORT`**: Implements the Observation-Centric SORT algorithm [ultralytics/trackers/oc_sort.py:168-170]().
*   **`DeepOCSORT`**: Enhances `OCSORT` with appearance features and GMC [ultralytics/trackers/deep_oc_sort.py:156-162]().
*   **`TRACKTRACK`**: A specialized tracker that utilizes track-aware NMS and iterative association [ultralytics/trackers/track_tracker.py:315-325]().

### Code Entity Relationship
The following diagram illustrates how the high-level tracker concepts map to specific classes and their inheritance structure.

"Tracker Class Hierarchy"
```mermaid
graph TD
    subgraph "Base_Infrastructure"
        BT["BaseTrack (basetrack.py)"]
        KF_AH["KalmanFilterXYAH (kalman_filter.py)"]
        KF_WH["KalmanFilterXYWH (kalman_filter.py)"]
    end

    subgraph "Tracklet_Entities"
        ST["STrack (byte_tracker.py)"]
        BOT["BOTrack (bot_sort.py)"]
        FST["FastSTrack (fast_tracker.py)"]
        OCT["OCSortTrack (oc_sort.py)"]
        DOCT["DeepOCSortTrack (deep_oc_sort.py)"]
        TTST["TTSTrack (track_tracker.py)"]
    end

    subgraph "Tracker_Logic"
        BYT["BYTETracker (byte_tracker.py)"]
        BS["BOTSORT (bot_sort.py)"]
        FT["FASTTracker (fast_tracker.py)"]
        OCS["OCSORT (oc_sort.py)"]
        DOCS["DeepOCSORT (deep_oc_sort.py)"]
        TT["TRACKTRACK (track_tracker.py)"]
    end

    BT --> ST
    ST --> BOT
    ST --> FST
    ST --> OCT
    OCT --> DOCT
    BOT --> TTST
    
    KF_AH -.-> ST
    KF_WH -.-> BOT
    
    BYT --> BS
    BYT --> FT
    OCS --> DOCS
    BS --> TT
    
    ST -.-> BYT
    BOT -.-> BS
    FST -.-> FT
    OCT -.-> OCS
    DOCT -.-> DOCS
    TTST -.-> TT
```
Sources: [ultralytics/trackers/basetrack.py:11-14](), [ultralytics/trackers/byte_tracker.py:17-51](), [ultralytics/trackers/bot_sort.py:18-52](), [ultralytics/trackers/fast_tracker.py:18-43](), [ultralytics/trackers/oc_sort.py:16-27](), [ultralytics/trackers/deep_oc_sort.py:17-28](), [ultralytics/trackers/track_tracker.py:206-218](), [ultralytics/trackers/track.py:19-27]()

---

## State Estimation and Kalman Filtering

State estimation projects object locations during occlusions. Ultralytics implements two primary variations of the Kalman Filter:

1.  **`KalmanFilterXYAH`**: Used by ByteTrack. The 8-dimensional state space is $(x, y, a, h, v_x, v_y, v_a, v_h)$, where $a$ is the aspect ratio and $h$ is the height [ultralytics/trackers/utils/kalman_filter.py:8-15]().
2.  **`KalmanFilterXYWH`**: Used by BoT-SORT and TrackTrack. This variation tracks $(x, y, w, h)$ directly to improve stability in ReID-heavy scenarios [ultralytics/trackers/bot_sort.py:51](), [ultralytics/trackers/track_tracker.py:18]().

### Key Operations
*   **`predict()`**: Projects the current state distribution into the next time step using a constant velocity model [ultralytics/trackers/utils/kalman_filter.py:92-127](). In `STrack`, velocity is zeroed out if the track is not in a `Tracked` state [ultralytics/trackers/byte_tracker.py:78-83]().
*   **`update()`**: Corrects the predicted state using new detection measurements [ultralytics/trackers/utils/kalman_filter.py:192-220]().
*   **`multi_predict()`**: A vectorized implementation to update multiple tracks simultaneously for performance [ultralytics/trackers/utils/kalman_filter.py:162-190]().

Sources: [ultralytics/trackers/utils/kalman_filter.py:8-15](), [ultralytics/trackers/utils/kalman_filter.py:92-127](), [ultralytics/trackers/utils/kalman_filter.py:162-190](), [ultralytics/trackers/byte_tracker.py:78-83](), [ultralytics/trackers/bot_sort.py:51]()

---

## Data Association and Matching

The `matching.py` utility provides the logic for associating existing tracks with new detections.

### Matching Strategies
*   **IoU Distance**: Calculates the cost matrix based on Intersection over Union (IoU). It supports standard boxes and Oriented Bounding Boxes (OBB) via `batch_probiou` [ultralytics/trackers/utils/matching.py:62-98]().
*   **Embedding Distance**: Calculates cosine distance between ReID feature vectors [ultralytics/trackers/utils/matching.py:101-142](). In `DeepOCSortTrack`, updates are confidence-adaptive: high-confidence detections blend more strongly into the smoothed feature [ultralytics/trackers/deep_oc_sort.py:60-80]().
*   **Linear Assignment**: Solves the assignment problem using the Jonker-Volgenant algorithm via `lap.lapjv` or a NumPy-based linear sum assignment [ultralytics/trackers/utils/matching.py:18-59]().

### Tracker-Specific Association Logic
*   **ByteTrack**: Performs association in two stages. First, high-confidence detections are matched. Second, low-confidence detections are matched with remaining tracks to recover occluded objects [ultralytics/trackers/byte_tracker.py:255-300]().
*   **OC-SORT**: Uses Observation-Centric Momentum (OCM) to add a velocity-direction cost to the association matrix [ultralytics/trackers/oc_sort.py:236-241]().
*   **TrackTrack**: Uses `_iterative_associate` for greedy mutually-nearest matching with a shrinking threshold [ultralytics/trackers/track_tracker.py:77-104](). It also employs `_track_aware_nms` to suppress detections overlapping existing tracks [ultralytics/trackers/track_tracker.py:107-133]().

"Tracking Data Flow"
```mermaid
sequenceDiagram
    participant P as "BasePredictor (predictor.py)"
    participant T as "BYTETracker/BOTSORT (trackers/)"
    participant KF as "KalmanFilter (kalman_filter.py)"
    participant M as "Matching Logic (matching.py)"

    P->>T: "update(det, img, feats)"
    T->>KF: "multi_predict(stracks)"
    Note over T: "Global Motion Compensation (GMC)"
    T->>M: "iou_distance(tracks, detections)"
    M-->>T: "cost_matrix"
    T->>M: "linear_assignment(cost_matrix, thresh)"
    M-->>T: "matches, unmatched_tracks, unmatched_dets"
    T->>KF: "update(mean, covariance, measurement)"
    T-->>P: "list[STrack/BOTrack]"
```
Sources: [ultralytics/trackers/utils/matching.py:18-100](), [ultralytics/trackers/byte_tracker.py:255-300](), [ultralytics/trackers/track.py:90-129](), [ultralytics/trackers/utils/kalman_filter.py:192-220]()

---

## Global Motion Compensation (GMC)

GMC compensates for camera movement in BoT-SORT, Deep OC-SORT, and TrackTrack. The `GMC` class supports several methods [ultralytics/trackers/utils/gmc.py:13-41]():

| Method | Implementation | Best Use Case |
| :--- | :--- | :--- |
| **`orb`** | `cv2.ORB` | Fast, low-resource motion estimation [ultralytics/trackers/utils/gmc.py:55-58]() |
| **`sift`** | `cv2.SIFT` | Robust but computationally expensive [ultralytics/trackers/utils/gmc.py:60-63]() |
| **`ecc`** | `cv2.findTransformECC` | Dense alignment, handles intensity changes [ultralytics/trackers/utils/gmc.py:65-69]() |
| **`sparseOptFlow`** | Lucas-Kanade | Balanced performance for general motion [ultralytics/trackers/utils/gmc.py:71-74]() |

Deep OC-SORT implements a specialized `multi_gmc` that rotates only position $(x, y)$ and velocity $(v_x, v_y)$ blocks, leaving aspect ratio and height untouched to maintain state consistency [ultralytics/trackers/deep_oc_sort.py:105-153]().

Sources: [ultralytics/trackers/utils/gmc.py:13-74](), [ultralytics/trackers/deep_oc_sort.py:105-153]()

---

## Re-Identification (ReID)

The `ReID` class manages embedding extraction for BoT-SORT, Deep OC-SORT, and TrackTrack. It supports native `.pt` models via embedding layer extraction and other formats (ONNX, Engine) via `AutoBackend` [ultralytics/trackers/utils/reid.py:23-59]().

*   **`build_encoder`**: Returns either a ReID model or a pass-through for native backbone features [ultralytics/trackers/utils/reid.py:127-149]().
*   **`smooth_feature`**: Blends new features into existing track embeddings via exponential moving average (EMA) [ultralytics/trackers/utils/reid.py:152-168]().

Sources: [ultralytics/trackers/utils/reid.py:23-168]()

---

## Configuration and Integration

Trackers are integrated into the prediction pipeline via callbacks registered in `register_tracker` [ultralytics/trackers/track.py:133-156]().

### Tracker Mapping
The `TRACKER_MAP` in `track.py` defines the available backends:
*   `bytetrack`: `BYTETracker` [ultralytics/trackers/track.py:21]()
*   `botsort`: `BOTSORT` [ultralytics/trackers/track.py:22]()
*   `tracktrack`: `TRACKTRACK` [ultralytics/trackers/track.py:23]()
*   `fasttrack`: `FASTTracker` [ultralytics/trackers/track.py:24]()
*   `ocsort`: `OCSORT` [ultralytics/trackers/track.py:25]()
*   `deepocsort`: `DeepOCSORT` [ultralytics/trackers/track.py:26]()

During `on_predict_start`, the system initializes a tracker instance for each stream in the batch [ultralytics/trackers/track.py:78-84](). If ReID is enabled with `model="auto"`, the system registers a forward pre-hook on the `Detect` layer to capture backbone features for tracking [ultralytics/trackers/track.py:62-76]().

Sources: [ultralytics/trackers/track.py:18-156]()

---

# Page: Tracking Integration and Configuration

# Tracking Integration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/track/index.md](docs/en/datasets/track/index.md)
- [docs/en/modes/track.md](docs/en/modes/track.md)
- [docs/en/reference/trackers/bot_sort.md](docs/en/reference/trackers/bot_sort.md)
- [docs/en/reference/trackers/track_tracker.md](docs/en/reference/trackers/track_tracker.md)
- [ultralytics/cfg/trackers/botsort.yaml](ultralytics/cfg/trackers/botsort.yaml)
- [ultralytics/cfg/trackers/bytetrack.yaml](ultralytics/cfg/trackers/bytetrack.yaml)
- [ultralytics/trackers/README.md](ultralytics/trackers/README.md)
- [ultralytics/trackers/bot_sort.py](ultralytics/trackers/bot_sort.py)
- [ultralytics/trackers/byte_tracker.py](ultralytics/trackers/byte_tracker.py)
- [ultralytics/trackers/deep_oc_sort.py](ultralytics/trackers/deep_oc_sort.py)
- [ultralytics/trackers/fast_tracker.py](ultralytics/trackers/fast_tracker.py)
- [ultralytics/trackers/oc_sort.py](ultralytics/trackers/oc_sort.py)
- [ultralytics/trackers/track.py](ultralytics/trackers/track.py)
- [ultralytics/trackers/track_tracker.py](ultralytics/trackers/track_tracker.py)
- [ultralytics/trackers/utils/gmc.py](ultralytics/trackers/utils/gmc.py)
- [ultralytics/trackers/utils/kalman_filter.py](ultralytics/trackers/utils/kalman_filter.py)
- [ultralytics/trackers/utils/matching.py](ultralytics/trackers/utils/matching.py)
- [ultralytics/trackers/utils/stracks.py](ultralytics/trackers/utils/stracks.py)

</details>



Object tracking in Ultralytics YOLO extends the standard prediction pipeline by maintaining persistent unique identifiers (IDs) for detected objects across sequential video frames. This integration is managed through a callback-driven system that injects tracking logic into the standard inference lifecycle, supporting algorithms like BoT-SORT, ByteTrack, and the newer OC-SORT, FastTracker, and TrackTrack variants.

## Tracking Pipeline Architecture

Tracking is integrated into the `BasePredictor` lifecycle using two primary entry points: the start of the prediction process and the end of the post-processing stage. The `register_tracker` function [ultralytics/trackers/track.py:133-156]() attaches these hooks to the model.

### Data Flow and Lifecycle Hooks

1.  **`on_predict_start`**: This function [ultralytics/trackers/track.py:30-90]() initializes the tracker instances. It reads the tracker configuration (e.g., `botsort.yaml`), validates the `tracker_type` against the `TRACKER_MAP` [ultralytics/trackers/track.py:20-27](), and creates a list of tracker objects. For video streams, it creates one tracker per stream; for non-stream sources, it reuses a single tracker [ultralytics/trackers/track.py:79-84]().
2.  **Inference & Post-processing**: The standard YOLO `predict` logic runs, producing raw detections. For advanced trackers like `TrackTrack`, a raw prediction hook is attached via `attach_raw_preds_hook` to capture pre-NMS data [ultralytics/trackers/track_tracker.py:136-154]().
3.  **`on_predict_postprocess_end`**: This function [ultralytics/trackers/track.py:92-131]() intercepts the post-processed results. It extracts the detections (boxes or OBB), passes them to the active tracker's `update()` method, and replaces the original `results` with tracked objects containing unique IDs.

### Code Entity Relationship Diagram

The following diagram illustrates how the tracking logic is woven into the standard prediction entities.

```mermaid
graph TD
    subgraph "Predictor Lifecycle [ultralytics/engine/predictor.py]"
        A["model.track()"] --> B["BasePredictor.predict()"]
        B -- "Callback: on_predict_start" --> C["on_predict_start"]
        C --> D["Inference Loop"]
        D --> E["Post-processing (NMS)"]
        E -- "Callback: on_predict_postprocess_end" --> F["on_predict_postprocess_end"]
    end

    subgraph "Tracking Registry [ultralytics/trackers/track.py]"
        C -- "Initializes" --> G["TRACKER_MAP"]
        G -- "Instantiates" --> H["BYTETracker / BOTSORT / OCSORT / FASTTracker"]
        F -- "Calls .update()" --> H
    end

    subgraph "Configuration [ultralytics/cfg/trackers/]"
        I["botsort.yaml / bytetrack.yaml / ocsort.yaml"] -- "Parsed by" --> C
    end

    F -- "Updates" --> J["Results Object (with IDs)"]
```
**Sources:** [ultralytics/trackers/track.py:19-131](), [docs/en/modes/track.md:45-73](), [ultralytics/trackers/track_tracker.py:136-154]()

## Tracker Configuration

Trackers are configured via YAML files located in `ultralytics/cfg/trackers/`. These files define the algorithm behavior and hyperparameters.

### Supported Tracker Types
*   **BoT-SORT**: The default tracker, which includes Global Motion Compensation (GMC) and optional Re-Identification (ReID). [ultralytics/trackers/bot_sort.py:135-155]()
*   **ByteTrack**: A high-performance baseline that tracks objects even with low confidence scores by leveraging motion consistency. [ultralytics/trackers/byte_tracker.py:17-53]()
*   **OC-SORT / Deep OC-SORT**: Observation-centric trackers that improve ID consistency during occlusions using ORU (Occlusion Recovery Unit), OCM (Observation-Centric Momentum), and OCR (Observation-Centric Recovery). [ultralytics/trackers/oc_sort.py:165-175](), [ultralytics/trackers/deep_oc_sort.py:17-28]()
*   **FastTracker**: An occlusion-aware ByteTrack variant with Kalman rollback and init-IoU suppression. [ultralytics/trackers/track.py:24]()
*   **TrackTrack**: A multi-cue association tracker using iterative matching and Track-Aware Initialization (TAI). [ultralytics/trackers/track_tracker.py:107-133]()

### Key Configuration Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tracker_type` | `str` | Backend selection: `botsort`, `bytetrack`, `ocsort`, `fasttrack`, `tracktrack`, etc. |
| `track_high_thresh`| `float`| Threshold for the first association stage (high confidence). |
| `track_low_thresh` | `float`| Threshold for the second association stage (low confidence). |
| `new_track_thresh` | `float`| Minimum score required to spawn a new tracklet. |
| `track_buffer` | `int` | Number of frames to retain a "lost" track before deletion. |
| `match_thresh` | `float`| IoU/Distance threshold for matching detections to tracks. |
| `gmc_method` | `str` | Motion compensation: `orb`, `sift`, `ecc`, `sparseOptFlow`. |

**Sources:** [ultralytics/trackers/track.py:19-27](), [docs/en/modes/track.md:110-122](), [ultralytics/cfg/trackers/botsort.yaml:6-21]()

## The `model.track()` Method and Persistence

The `track()` method is the primary interface for users. It supports all arguments of the `predict()` method, with the addition of tracking-specific flags.

### Stateful Tracking with `persist`
The `persist` flag is critical for multi-frame consistency:
*   **`persist=False` (Default)**: The tracker is reset whenever the source changes or a new `track()` call is made. [ultralytics/trackers/track.py:115-117]()
*   **`persist=True`**: The tracker maintains its internal state (Kalman filter means, covariances, and ID counters) across multiple calls. This is essential for processing video frames manually in a custom loop. [ultralytics/trackers/track.py:46-47]()

### Implementation Detail: Tracker Reset Logic
In `on_predict_postprocess_end`, if `persist` is false and the `vid_path` (source identifier) has changed, the tracker calls its `reset()` method to clear the history and restart ID numbering [ultralytics/trackers/track.py:115-118]().

**Sources:** [ultralytics/trackers/track.py:30-47](), [ultralytics/trackers/track.py:92-118](), [docs/en/modes/track.md:49-63]()

## Global Motion Compensation (GMC) Integration

For trackers like BoT-SORT, Deep OC-SORT, and TrackTrack, the `GMC` class [ultralytics/trackers/utils/gmc.py:13-41]() is used to compensate for camera movement. It estimates a transformation matrix between frames to adjust track predictions.

### GMC Data Flow
1.  The `GMC` object is initialized based on the `gmc_method` (e.g., `orb`, `sift`, `ecc`, `sparseOptFlow`) in the YAML config [ultralytics/trackers/utils/gmc.py:43-85]().
2.  During the `update` call, `gmc.apply()` is called with the raw frame to estimate a 2x3 warp matrix [ultralytics/trackers/utils/gmc.py:91-115]().
3.  The resulting homography is applied to the Kalman filter states (mean and covariance) to adjust the predicted positions of existing tracks [ultralytics/trackers/bot_sort.py:108-122](), [ultralytics/trackers/deep_oc_sort.py:105-140]().

```mermaid
sequenceDiagram
    participant P as "BasePredictor [ultralytics/engine/predictor.py]"
    participant B as "BOTSORT [ultralytics/trackers/bot_sort.py]"
    participant G as "GMC [ultralytics/trackers/utils/gmc.py]"
    participant S as "STrack [ultralytics/trackers/byte_tracker.py]"

    P->>B: update(detections, frame)
    B->>G: apply(frame)
    G-->>B: homography_matrix (H)
    B->>S: multi_predict(stracks)
    Note over S: Adjust Kalman mean & covariance<br/>based on camera motion
    B->>B: match_detections_to_tracks()
```
**Sources:** [ultralytics/trackers/bot_sort.py:108-122](), [ultralytics/trackers/byte_tracker.py:86-99](), [ultralytics/trackers/utils/gmc.py:91-115]()

## Feature Extraction for ReID

If `with_reid` is enabled, the tracker uses appearance embeddings to improve association via Re-Identification.
*   **Auto-ReID**: If the model is a standard Detection model, a `pre_hook` is registered to the `Detect` head [ultralytics/trackers/track.py:73-76]() to extract intermediate feature maps (`_feats`) during the forward pass.
*   **External ReID**: If the detector does not support feature extraction or `cfg.model` is not "auto", a separate classification/embedding model (e.g., `yolo26n-cls.pt`) is used to generate embeddings [ultralytics/trackers/track.py:62-71]().
*   **Smoothing**: Feature vectors are smoothed using an Exponential Moving Average (EMA) via `smooth_feature` to handle appearance noise across frames [ultralytics/trackers/bot_sort.py:71-75](), [ultralytics/trackers/deep_oc_sort.py:60-80]().

**Sources:** [ultralytics/trackers/track.py:56-76](), [ultralytics/trackers/bot_sort.py:71-75](), [ultralytics/trackers/deep_oc_sort.py:60-80]()

---

# Page: Dataset Explorer

# Dataset Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/detect/index.md](docs/en/datasets/detect/index.md)
- [docs/en/datasets/explorer/api.md](docs/en/datasets/explorer/api.md)
- [docs/en/datasets/explorer/dashboard.md](docs/en/datasets/explorer/dashboard.md)
- [docs/en/datasets/explorer/explorer.md](docs/en/datasets/explorer/explorer.md)
- [docs/en/datasets/explorer/index.md](docs/en/datasets/explorer/index.md)
- [docs/en/datasets/index.md](docs/en/datasets/index.md)
- [docs/en/datasets/obb/index.md](docs/en/datasets/obb/index.md)
- [docs/en/datasets/pose/index.md](docs/en/datasets/pose/index.md)
- [docs/en/datasets/segment/index.md](docs/en/datasets/segment/index.md)

</details>



The **Dataset Explorer** is a comprehensive toolset built on the Ultralytics YOLO infrastructure designed for large-scale computer vision dataset analysis. It enables users to perform semantic searches, execute SQL queries, and leverage AI-powered natural language insights to understand their data better.

!!! warning "Deprecation Note"
    As of **`ultralytics>=8.3.12`**, Ultralytics Explorer has been removed from the main package. To continue using these features locally, install `pip install ultralytics==8.3.11`. Similar and expanded dataset exploration features are now available on the [Ultralytics Platform](https://platform.ultralytics.com/) [docs/en/datasets/explorer/explorer.md:50-52](), [docs/en/datasets/explorer/api.md:9-11](), [docs/en/datasets/explorer/dashboard.md:10-12](), [docs/en/datasets/explorer/index.md:9-11]().

## System Overview

The Dataset Explorer bridges the gap between raw dataset files (YAML/Images) and advanced analytical queries. It utilizes **LanceDB**, a serverless vector database, to store and query image embeddings on-disk, allowing it to scale to massive datasets like COCO without exhausting system memory [docs/en/datasets/explorer/api.md:55-57](), [docs/en/datasets/explorer/index.md:40-42]().

### High-Level Architecture

The following diagram illustrates how the `Explorer` class interacts with the underlying YOLO ecosystem and external AI services.

**Dataset Explorer Logic Flow**
```mermaid
graph TD
    subgraph "User Interface"
        [CLI] --> "yolo explorer"
        [GUI] --> "Explorer GUI"
        [Notebook] --> "Jupyter Notebook"
    end

    subgraph "Core Logic"
        [ExplorerClass] --> "ultralytics.data.explorer.Explorer"
        [LDB] --> "LanceDB (Vector Store)"
    end

    subgraph "External Integrations"
        [Model] --> "YOLO Model (yolo11n.pt)"
        [OpenAI] --> "OpenAI API (Ask AI)"
    end

    [CLI] --> [ExplorerClass]
    [GUI] --> [ExplorerClass]
    [Notebook] --> [ExplorerClass]
    [ExplorerClass] -- "create_embeddings_table()" --> [Model]
    [ExplorerClass] -- "Stores/Queries" --> [LDB]
    [ExplorerClass] -- "Natural Language Translation" --> [OpenAI]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:46-48](), [docs/en/datasets/explorer/api.md:13-16](), [docs/en/datasets/explorer/api.md:42-43](), [docs/en/datasets/explorer/dashboard.md:14-15](), [docs/en/datasets/explorer/index.md:44-46]()

## Core Capabilities

### 1. Semantic and Similarity Search
The system allows users to find visually similar images based on vector distance in an embedding space. This is achieved by passing dataset images through a pre-trained YOLO model to generate feature vectors [docs/en/datasets/explorer/explorer.md:63-65](), [docs/en/datasets/explorer/api.md:63-65](), [docs/en/datasets/explorer/dashboard.md:42-44]().
- **Index Search**: Find images similar to a specific index in the dataset using `exp.get_similar(idx=1)` [docs/en/datasets/explorer/api.md:52-53]().
- **Image Search**: Provide an external image path or URL via `exp.get_similar(img="path/to/img.jpg")` to find matching samples within the dataset [docs/en/datasets/explorer/api.md:48-49]().

### 2. SQL Querying
Explorer supports standard SQL syntax to filter datasets based on metadata and labels. It can handle full `SELECT` statements or shorthand `WHERE` clauses (e.g., `WHERE labels LIKE '%person%'`) [docs/en/datasets/explorer/explorer.md:129-134](), [docs/en/datasets/explorer/api.md:169-171](), [docs/en/datasets/explorer/dashboard.md:70-74]().

### 3. Ask AI (Natural Language)
By integrating with Large Language Models (LLMs) like OpenAI, the Explorer can translate natural language prompts into executable SQL queries [docs/en/datasets/explorer/explorer.md:100-102](). Users can ask complex questions such as "show me 100 images with exactly one person and 2 dogs" [docs/en/datasets/explorer/api.md:145-148](), [docs/en/datasets/explorer/dashboard.md:58-60]().

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Prompt] --> "Show me 10 images with dogs"
    end

    subgraph "Code Entity Space"
        [AskAI] --> "Explorer.ask_ai()"
        [SQL] --> "Explorer.sql_query()"
        [Plot] --> "plot_query_result()"
    end

    [Prompt] --> [AskAI]
    [AskAI] -- "Generates SQL" --> [SQL]
    [SQL] -- "Returns pd.DataFrame" --> [Plot]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:106-111](), [docs/en/datasets/explorer/api.md:145-148](), [docs/en/datasets/explorer/api.md:153-167](), [docs/en/datasets/explorer/dashboard.md:58-60]()

## Sub-Pages and Detailed Documentation

### [Explorer API and GUI](#13.1)
Detailed documentation on the `Explorer` class, its methods for embedding generation (`create_embeddings_table`), and the interactive Dash-based dashboard [docs/en/datasets/explorer/api.md:42-46](), [docs/en/datasets/explorer/dashboard.md:8-14](). This section covers the Pythonic interface for data scientists and the web-based GUI for non-technical exploration.
- **Key Symbols**: `Explorer`, `get_similar()`, `ask_ai()`, `sql_query()`, `plot_similar()`, `create_embeddings_table()`, `plot_query_result()`.
- **For details, see [Explorer API and GUI](#13.1)**.

### [Supported Datasets Reference](#13.2)
A comprehensive guide to the dataset formats and YAML configurations supported by the Explorer and wider YOLO ecosystem. It explains how the system handles different computer vision tasks, including detection, segmentation, pose, and OBB.
- **Key Concepts**: Dataset YAML schema, auto-downloading, path resolution, and task-specific formats like YOLO polygon, keypoint, and OBB formats [docs/en/datasets/detect/index.md:13-15](), [docs/en/datasets/segment/index.md:14-16](), [docs/en/datasets/pose/index.md:12-14](), [docs/en/datasets/obb/index.md:14-16]().
- **For details, see [Supported Datasets Reference](#13.2)**.

## Installation
To use the Explorer features (in supported versions), the optional `explorer` dependencies must be installed:
```bash
pip install ultralytics[explorer]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:58-61](), [docs/en/datasets/explorer/api.md:29-35](), [docs/en/datasets/explorer/dashboard.md:33-35](), [docs/en/datasets/explorer/index.md:32-38]()

---

# Page: Explorer API and GUI

# Explorer API and GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/explorer/api.md](docs/en/datasets/explorer/api.md)
- [docs/en/datasets/explorer/dashboard.md](docs/en/datasets/explorer/dashboard.md)
- [docs/en/datasets/explorer/explorer.md](docs/en/datasets/explorer/explorer.md)
- [docs/en/datasets/explorer/index.md](docs/en/datasets/explorer/index.md)

</details>



The Ultralytics Explorer is a comprehensive toolset designed for interactive dataset analysis, semantic search, and SQL-based querying of computer vision datasets. It bridges the gap between raw data and actionable insights by leveraging vector embeddings and Large Language Models (LLMs) to allow users to "talk" to their data or find visual similarities without manual inspection.

> [!WARNING]
> As of **`ultralytics>=8.3.12`**, Ultralytics Explorer has been removed from the main package. To use these features, install `pip install ultralytics==8.3.11`. Similar and expanded features are now hosted on the [Ultralytics Platform](https://platform.ultralytics.com/). [docs/en/datasets/explorer/api.md:9-11](), [docs/en/datasets/explorer/explorer.md:50-52](), [docs/en/datasets/explorer/index.md:9-11]()

## 1. Explorer API Architecture

The core of the system is the `Explorer` class, which manages the lifecycle of dataset embeddings and provides the interface for searching and filtering. It utilizes **LanceDB**, a serverless vector database, to store and query embeddings on-disk, ensuring scalability for large datasets like COCO without exhausting system memory. [docs/en/datasets/explorer/api.md:55-57](), [docs/en/datasets/explorer/api.md:16-17](), [docs/en/datasets/explorer/index.md:40-42]()

### Key Components and Data Flow

The Explorer architecture facilitates a flow from raw dataset images to a searchable vector space:

1.  **Embedding Generation**: A YOLO model (e.g., `yolo11n.pt`) is used to extract feature vectors from the dataset images via the `create_embeddings_table` method. [docs/en/datasets/explorer/api.md:43-46](), [docs/en/datasets/explorer/explorer.md:67-69]()
2.  **Persistence**: These vectors are stored in a LanceDB table along with metadata such as labels and image paths. [docs/en/datasets/explorer/api.md:55-57]()
3.  **Querying**: Users interact with the table via three primary methods: Vector Similarity, SQL, and Natural Language (Ask AI). [docs/en/datasets/explorer/api.md:16-17](), [docs/en/datasets/explorer/index.md:19-20]()

### System Interaction Diagram
This diagram shows how the `Explorer` class coordinates between the model, the vector database, and the user interfaces.

**Explorer Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "User_Interface_Layer"
        CLI["'yolo explorer' CLI"]
        GUI["Dash_Explorer_GUI"]
        Notebook["Jupyter_Notebook"]
    end

    subgraph "Core_Logic_Explorer_Class"
        ExpObj["Explorer(data, model)"]
        EmbedMethod["create_embeddings_table(force=False)"]
        SimMethod["get_similar(img, idx, limit)"]
        SQLMethod["sql_query(query)"]
        AIMethod["ask_ai(prompt)"]
    end

    subgraph "Data_And_Model_Layer"
        YOLOModel["YOLO_Model"]
        LDB["LanceDB_Table"]
        OpenAI["OpenAI_API_LLM"]
    end

    CLI --> ExpObj
    GUI --> ExpObj
    Notebook --> ExpObj

    ExpObj --> EmbedMethod
    EmbedMethod --> YOLOModel
    YOLOModel --> LDB
    
    SimMethod --> LDB
    SQLMethod --> LDB
    AIMethod --> OpenAI
    OpenAI --> SQLMethod
```
**Sources:** [docs/en/datasets/explorer/api.md:42-53](), [docs/en/datasets/explorer/explorer.md:46-48](), [docs/en/datasets/explorer/api.md:169-171](), [docs/en/datasets/explorer/index.md:54-56]()

---

## 2. Core API Functionalities

### 2.1 Similarity Search
Similarity search identifies images that are visually close to a reference image or dataset index by calculating distances in the embedding space. [docs/en/datasets/explorer/api.md:63-65](), [docs/en/datasets/explorer/dashboard.md:42-44]()

*   **Inputs**: Can accept a single index (`idx`), a list of indices, a local image path (`img`), or a URL. [docs/en/datasets/explorer/api.md:67-68](), [docs/en/datasets/explorer/explorer.md:74-75]()
*   **Aggregation**: If multiple inputs are provided, the aggregate of their embeddings is used to find the central point for the search. [docs/en/datasets/explorer/api.md:70-71](), [docs/en/datasets/explorer/explorer.md:75]()
*   **Output**: Returns a `pandas.DataFrame` containing the most similar entries and their calculated distances. [docs/en/datasets/explorer/api.md:72-73](), [docs/en/datasets/explorer/explorer.md:77-78]()

### 2.2 SQL Querying
Explorer allows direct execution of SQL queries against the dataset metadata using the `sql_query` method. [docs/en/datasets/explorer/api.md:169-171](), [docs/en/datasets/explorer/dashboard.md:68-70]()

| Feature | Description | Example |
| :--- | :--- | :--- |
| **Shorthand SQL** | Queries starting with `WHERE` automatically select all columns. | `exp.sql_query("WHERE labels LIKE '%person%'")` |
| **Full SQL** | Allows specific column selection and complex joins/filters. | `SELECT im_path FROM table WHERE ...` |
| **Visualization** | Integrated plotting for query results via helper functions. | `plot_query_result(df)` |

**Sources:** [docs/en/datasets/explorer/api.md:173-184](), [docs/en/datasets/explorer/explorer.md:129-136](), [docs/en/datasets/explorer/dashboard.md:72-74]()

### 2.3 Ask AI (Natural Language)
The `ask_ai` method utilizes Large Language Models (LLMs) to translate natural language prompts into executable SQL queries. [docs/en/datasets/explorer/api.md:145-148](), [docs/en/datasets/explorer/explorer.md:100-102](), [docs/en/datasets/explorer/dashboard.md:58-60]()

*   **Process**: User prompt -> LLM -> SQL Query generation -> Execution via `sql_query` -> Resulting DataFrame. [docs/en/datasets/explorer/api.md:147-148](), [docs/en/datasets/explorer/dashboard.md:60]()
*   **Requirement**: Requires an OpenAI API key set via `yolo settings openai_api_key="..."`. [docs/en/datasets/explorer/explorer.md:58-60](), [docs/en/datasets/explorer/dashboard.md:39-40](), [docs/en/datasets/explorer/index.md:58-61]()

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    Prompt["'Show me 10 images with 2 dogs'"]
    subgraph "ultralytics_data_explorer"
        AskAI["Explorer.ask_ai()"]
        PlotQuery["plot_query_result()"]
    end
    subgraph "External_Entities"
        GPT["OpenAI_GPT_LLM"]
        DB["LanceDB_Vector_DB"]
    end

    Prompt --> AskAI
    AskAI -- "Prompt_Engineering" --> GPT
    GPT -- "SQL_String" --> AskAI
    AskAI -- "sql_query()" --> DB
    DB -- "Pandas_DataFrame" --> PlotQuery
```
**Sources:** [docs/en/datasets/explorer/api.md:150-167](), [docs/en/datasets/explorer/explorer.md:106-115](), [docs/en/datasets/explorer/dashboard.md:60-64]()

---

## 3. GUI Dashboard and Notebooks

### Dashboard
The Explorer GUI is a Dash-based interactive dashboard launched via the command `yolo explorer`. It provides a no-code interface for similarity search, SQL filtering, and AI-powered querying. [docs/en/datasets/explorer/explorer.md:46-48](), [docs/en/datasets/explorer/dashboard.md:8-14](), [docs/en/datasets/explorer/index.md:52-56]()

### Jupyter Notebook Interface
The Explorer API is fully compatible with Jupyter notebooks, allowing for interactive visualization of similarity search and query results directly in the cell output using `PIL.Image`. [docs/en/datasets/explorer/explorer.md:111-116](), [docs/en/datasets/explorer/api.md:15-16](), [docs/en/datasets/explorer/index.md:107-111]()

**Sources:** [docs/en/datasets/explorer/explorer.md:44-48](), [docs/en/datasets/explorer/api.md:113-116](), [docs/en/datasets/explorer/dashboard.md:80-81]()

---

## 4. Implementation Details

### Table Persistence
Embeddings tables for a given dataset and model pair are created only once and reused. The `create_embeddings_table` method supports a `force=True` argument to update existing tables. [docs/en/datasets/explorer/api.md:55-59](), [docs/en/datasets/explorer/explorer.md:69]()

### Visualization Utilities
Explorer provides specialized plotting functions to render search results:
*   `plot_similar()`: A method of the `Explorer` class that renders a grid of images found via similarity search. [docs/en/datasets/explorer/api.md:113-116](), [docs/en/datasets/explorer/explorer.md:87-96]()
*   `plot_query_result()`: A utility function that takes a DataFrame (from `ask_ai` or `sql_query`) and returns a plotted image array. [docs/en/datasets/explorer/explorer.md:111-115](), [docs/en/datasets/explorer/api.md:153]()

### Installation
Explorer depends on external libraries like `lancedb` and `openai`. These are included in the `explorer` extra:
```bash
pip install ultralytics[explorer]
```
**Sources:** [docs/en/datasets/explorer/api.md:29-35](), [docs/en/datasets/explorer/explorer.md:58-61](), [docs/en/datasets/explorer/dashboard.md:33-35](), [docs/en/datasets/explorer/index.md:32-38]()

---

# Page: Supported Datasets Reference

# Supported Datasets Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/classify/caltech101.md](docs/en/datasets/classify/caltech101.md)
- [docs/en/datasets/classify/caltech256.md](docs/en/datasets/classify/caltech256.md)
- [docs/en/datasets/classify/cifar10.md](docs/en/datasets/classify/cifar10.md)
- [docs/en/datasets/classify/cifar100.md](docs/en/datasets/classify/cifar100.md)
- [docs/en/datasets/classify/fashion-mnist.md](docs/en/datasets/classify/fashion-mnist.md)
- [docs/en/datasets/classify/imagenet.md](docs/en/datasets/classify/imagenet.md)
- [docs/en/datasets/classify/imagenet10.md](docs/en/datasets/classify/imagenet10.md)
- [docs/en/datasets/classify/imagenette.md](docs/en/datasets/classify/imagenette.md)
- [docs/en/datasets/classify/imagewoof.md](docs/en/datasets/classify/imagewoof.md)
- [docs/en/datasets/classify/mnist.md](docs/en/datasets/classify/mnist.md)
- [docs/en/datasets/depth/arkitscenes.md](docs/en/datasets/depth/arkitscenes.md)
- [docs/en/datasets/depth/depth8.md](docs/en/datasets/depth/depth8.md)
- [docs/en/datasets/depth/diode.md](docs/en/datasets/depth/diode.md)
- [docs/en/datasets/depth/hypersim.md](docs/en/datasets/depth/hypersim.md)
- [docs/en/datasets/depth/imagenet-pseudo.md](docs/en/datasets/depth/imagenet-pseudo.md)
- [docs/en/datasets/depth/index.md](docs/en/datasets/depth/index.md)
- [docs/en/datasets/depth/nyu-depth-v2.md](docs/en/datasets/depth/nyu-depth-v2.md)
- [docs/en/datasets/depth/sunrgbd.md](docs/en/datasets/depth/sunrgbd.md)
- [docs/en/datasets/depth/tartanair.md](docs/en/datasets/depth/tartanair.md)
- [docs/en/datasets/depth/vkitti2.md](docs/en/datasets/depth/vkitti2.md)
- [docs/en/datasets/detect/african-wildlife.md](docs/en/datasets/detect/african-wildlife.md)
- [docs/en/datasets/detect/coco.md](docs/en/datasets/detect/coco.md)
- [docs/en/datasets/detect/coco12-formats.md](docs/en/datasets/detect/coco12-formats.md)
- [docs/en/datasets/detect/coco128.md](docs/en/datasets/detect/coco128.md)
- [docs/en/datasets/detect/coco8-grayscale.md](docs/en/datasets/detect/coco8-grayscale.md)
- [docs/en/datasets/detect/coco8-multispectral.md](docs/en/datasets/detect/coco8-multispectral.md)
- [docs/en/datasets/detect/coco8.md](docs/en/datasets/detect/coco8.md)
- [docs/en/datasets/detect/index.md](docs/en/datasets/detect/index.md)
- [docs/en/datasets/detect/sku-110k.md](docs/en/datasets/detect/sku-110k.md)
- [docs/en/datasets/index.md](docs/en/datasets/index.md)
- [docs/en/datasets/obb/dota-v2.md](docs/en/datasets/obb/dota-v2.md)
- [docs/en/datasets/obb/dota128.md](docs/en/datasets/obb/dota128.md)
- [docs/en/datasets/obb/dota8.md](docs/en/datasets/obb/dota8.md)
- [docs/en/datasets/obb/index.md](docs/en/datasets/obb/index.md)
- [docs/en/datasets/pose/coco.md](docs/en/datasets/pose/coco.md)
- [docs/en/datasets/pose/coco8-pose.md](docs/en/datasets/pose/coco8-pose.md)
- [docs/en/datasets/pose/dog-pose.md](docs/en/datasets/pose/dog-pose.md)
- [docs/en/datasets/pose/index.md](docs/en/datasets/pose/index.md)
- [docs/en/datasets/pose/tiger-pose.md](docs/en/datasets/pose/tiger-pose.md)
- [docs/en/datasets/segment/coco.md](docs/en/datasets/segment/coco.md)
- [docs/en/datasets/segment/coco8-seg.md](docs/en/datasets/segment/coco8-seg.md)
- [docs/en/datasets/segment/index.md](docs/en/datasets/segment/index.md)
- [docs/en/datasets/semantic/ade20k.md](docs/en/datasets/semantic/ade20k.md)
- [docs/en/datasets/semantic/cityscapes.md](docs/en/datasets/semantic/cityscapes.md)
- [docs/en/datasets/semantic/cityscapes8.md](docs/en/datasets/semantic/cityscapes8.md)
- [docs/en/datasets/semantic/index.md](docs/en/datasets/semantic/index.md)
- [docs/en/tasks/semantic.md](docs/en/tasks/semantic.md)
- [docs/macros/yolo-semantic-ade20k-perf.md](docs/macros/yolo-semantic-ade20k-perf.md)
- [ultralytics/cfg/datasets/Argoverse.yaml](ultralytics/cfg/datasets/Argoverse.yaml)
- [ultralytics/cfg/datasets/GlobalWheat2020.yaml](ultralytics/cfg/datasets/GlobalWheat2020.yaml)
- [ultralytics/cfg/datasets/ImageNet.yaml](ultralytics/cfg/datasets/ImageNet.yaml)
- [ultralytics/cfg/datasets/Objects365.yaml](ultralytics/cfg/datasets/Objects365.yaml)
- [ultralytics/cfg/datasets/SKU-110K.yaml](ultralytics/cfg/datasets/SKU-110K.yaml)
- [ultralytics/cfg/datasets/VOC.yaml](ultralytics/cfg/datasets/VOC.yaml)
- [ultralytics/cfg/datasets/VisDrone.yaml](ultralytics/cfg/datasets/VisDrone.yaml)
- [ultralytics/cfg/datasets/coco-pose.yaml](ultralytics/cfg/datasets/coco-pose.yaml)
- [ultralytics/cfg/datasets/coco.yaml](ultralytics/cfg/datasets/coco.yaml)
- [ultralytics/cfg/datasets/coco8-grayscale.yaml](ultralytics/cfg/datasets/coco8-grayscale.yaml)
- [ultralytics/cfg/datasets/lvis.yaml](ultralytics/cfg/datasets/lvis.yaml)
- [ultralytics/cfg/datasets/open-images-v7.yaml](ultralytics/cfg/datasets/open-images-v7.yaml)
- [ultralytics/cfg/datasets/xView.yaml](ultralytics/cfg/datasets/xView.yaml)

</details>



The Ultralytics YOLO framework provides native support for a wide variety of computer vision datasets across multiple tasks, including object detection, instance segmentation, pose estimation, oriented object detection (OBB), classification, semantic segmentation, and depth estimation [docs/en/datasets/index.md:7-9](). These datasets are integrated via standardized YAML configuration files that define data paths, class names, and optional automated download/preprocessing scripts [docs/en/datasets/detect/index.md:13-15]().

## Dataset YAML Schema

All built-in datasets follow a common configuration schema located in `ultralytics/cfg/datasets/`. This schema allows the `BaseTrainer` and `BaseValidator` to resolve data locations and class metadata dynamically.

### Core Components
- **`path`**: The root directory of the dataset. This is often relative to the `datasets/` folder in the parent directory of the repository [ultralytics/cfg/datasets/VisDrone.yaml:12]().
- **`train`/`val`/`test`**: Paths to image directories or `*.txt` files containing image paths, relative to the `path` variable [ultralytics/cfg/datasets/SKU-110K.yaml:12-15]().
- **`names`**: A dictionary mapping integer class IDs to human-readable strings [ultralytics/cfg/datasets/VOC.yaml:24-44]().
- **`download`**: An optional field containing either a URL to a zip file or a Python script block for complex multi-step downloads and format conversions [ultralytics/cfg/datasets/VisDrone.yaml:31-87]().

### Task-Specific Fields
- **Pose Estimation**: Requires `kpt_shape` (number of keypoints and dimensions, e.g., `[17, 3]`) and `flip_idx` for horizontal augmentation [docs/en/datasets/pose/index.md:74-76]().
- **Classification**: Typically defined by a directory structure where folder names represent class names, though NDJSON is also supported [docs/en/datasets/index.md:85-90](), [docs/en/datasets/detect/index.md:176-184]().
- **Semantic Segmentation**: Uses class label assignments for every pixel, often supporting datasets like Cityscapes with 19 train classes [docs/en/datasets/index.md:62-66]().
- **Depth Estimation**: Predicts per-pixel depth maps, supporting benchmarks like NYU Depth V2 and KITTI [docs/en/datasets/index.md:68-73]().

### Alternative Formats
Beyond YAML-based file structures, Ultralytics supports the **NDJSON (Newline Delimited JSON)** format. This format stores dataset metadata and annotations in a single file where the first line is a "dataset" record and subsequent lines are "image" records containing dimensions, URLs, and annotations [docs/en/datasets/detect/index.md:82-90]().

**Data Flow: YAML to Model**

```mermaid
graph TD
    A["Dataset_YAML_(*.yaml)"] --> B["ultralytics.utils.get_cfg"]
    B --> C["BaseTrainer.train()"]
    C --> D["build_dataloader()"]
    D --> E["YOLODataset_/_BaseDataset"]
    E --> F["Neural_Network_Forward_Pass"]
    
    subgraph "Auto-Download_Logic"
    G["check_dataset()"] --> H["Executes_download_section"]
    H --> I["Download_via_ultralytics.utils.downloads"]
    I --> J["Format_Conversion_e.g._XML_to_TXT"]
    end
    
    A -.-> G
```
Sources: [ultralytics/cfg/datasets/VisDrone.yaml:31-87](), [docs/en/datasets/detect/index.md:13-15](), [docs/en/datasets/pose/index.md:42-50]()

---

## Supported Task Datasets

### 1. Object Detection
Detection datasets use the standard YOLO format: `class x_center y_center width height` (normalized 0-1) [docs/en/datasets/detect/index.md:45]().

| Dataset | Classes | Description | Configuration |
| :--- | :--- | :--- | :--- |
| **COCO** | 80 | Industry standard Common Objects in Context [docs/en/datasets/index.md:29]() | `coco.yaml` |
| **VOC** | 20 | Pascal Visual Object Classes (2007/2012) [ultralytics/cfg/datasets/VOC.yaml:24-44]() | `VOC.yaml` |
| **Objects365** | 365 | Large-scale (600K+ images) high-quality detection [ultralytics/cfg/datasets/Objects365.yaml:3-9]() | `Objects365.yaml` |
| **VisDrone** | 10 | Drone-captured imagery (pedestrians, cars, etc.) [ultralytics/cfg/datasets/VisDrone.yaml:3-15]() | `VisDrone.yaml` |
| **SKU-110K** | 1 | Dense retail item detection (1.7M boxes) [ultralytics/cfg/datasets/SKU-110K.yaml:3-20]() | `SKU-110K.yaml` |
| **African Wildlife** | 4 | Wildlife monitoring (buffalo, elephant, rhino, zebra) [docs/en/datasets/index.md:26]() | `african-wildlife.yaml` |
| **Argoverse** | - | 3D tracking and motion forecasting in urban environments [docs/en/datasets/index.md:27]() | `Argoverse.yaml` |
| **OpenImagesV7** | 600 | Google's 1.7M image dataset [docs/en/datasets/detect/open-images-v7.md:10-15]() | `open-images-v7.yaml` |
| **COCO8-Multispectral**| 80 | 10-channel multispectral variant of COCO8 [docs/en/datasets/detect/coco8-multispectral.md:18-22]() | `coco8-multispectral.yaml` |

Sources: [docs/en/datasets/index.md:22-47](), [docs/en/datasets/detect/open-images-v7.md:7-73](), [ultralytics/cfg/datasets/VOC.yaml:3-45](), [docs/en/datasets/detect/coco8-multispectral.md:14-49]()

### 2. Instance Segmentation
Segmentation datasets extend the detection format by replacing bounding boxes with polygon coordinates: `<class-index> <x1> <y1> <x2> <y2> ... <xn> <yn>` [docs/en/datasets/segment/index.md:27-30]().

- **COCO-Seg**: Full COCO dataset with pixel-level masks [docs/en/datasets/segment/coco.md:16-28]().
- **Carparts-seg**: Identification of vehicle components for manufacturing/repair [docs/en/datasets/segment/index.md:105]().
- **Crack-seg**: Infrastructure maintenance dataset for road/wall cracks [docs/en/datasets/segment/index.md:109]().
- **Package-seg**: Logistics-focused dataset for warehouse automation [docs/en/datasets/segment/index.md:110]().

Sources: [docs/en/datasets/segment/index.md:7-111](), [docs/en/datasets/segment/coco.md:14-53]()

### 3. Pose Estimation
Pose datasets include keypoint coordinates and optional visibility flags (0: unlabeled, 1: occluded, 2: visible) [docs/en/datasets/pose/index.md:32-38]().

- **COCO-Pose**: Human pose estimation with 17 keypoints [docs/en/datasets/pose/coco.md:16-29]().
- **Tiger-Pose**: Animal pose estimation with 12 keypoints [docs/en/datasets/pose/tiger-pose.md:18-29]().
- **Dog-Pose**: Canine anatomy with 24 keypoints [docs/en/datasets/pose/index.md:127-133]().
- **Hand-Keypoints**: Detailed hand gesture data with 21 keypoints [docs/en/datasets/pose/index.md:135-141]().

Sources: [docs/en/datasets/pose/index.md:7-142](), [docs/en/datasets/pose/coco.md:14-53](), [docs/en/datasets/pose/tiger-pose.md:14-50]()

### 4. Oriented Bounding Boxes (OBB)
OBB datasets capture objects at arbitrary rotations, represented by four corner points: `class_index x1 y1 x2 y2 x3 y3 x4 y4` [docs/en/datasets/obb/index.md:16-20]().

- **DOTA (v1.0, v1.5, v2.0)**: Large-scale aerial imagery benchmark. v2.0 contains ~1.79 million instances across 11,268 images [docs/en/datasets/obb/dota-v2.md:16-65]().
- **DOTA8/DOTA128**: Subsets used for rapid testing and CI [docs/en/datasets/obb/index.md:96-97]().

Sources: [docs/en/datasets/obb/index.md:8-98](), [docs/en/datasets/obb/dota-v2.md:14-91]()

### 5. Semantic Segmentation and Depth
- **Cityscapes**: Urban street-scene semantic segmentation with 19 train classes [docs/en/datasets/index.md:64]().
- **ADE20K**: Scene parsing dataset with 150 semantic classes [docs/en/datasets/index.md:66]().
- **NYU Depth V2**: Standard indoor depth benchmark captured with Microsoft Kinect v1 [docs/en/datasets/index.md:72]().

Sources: [docs/en/tasks/semantic.md:33-51](), [docs/en/datasets/index.md:60-73]()

---

## Auto-Download and Preprocessing

Ultralytics YOLO automates the acquisition of datasets through the `download` key in the YAML. This mechanism handles three primary scenarios:

1.  **Direct Download**: Downloading a `.zip` or `.tar.gz` and extracting it to the specified `path` [ultralytics/cfg/datasets/VisDrone.yaml:81]().
2.  **Format Conversion**: Converting external formats (like VOC XML or DOTA quadrilaterals) into the YOLO-native `.txt` format [ultralytics/cfg/datasets/VOC.yaml:54-77]().
3.  **Tiling/Splitting**: Slicing high-resolution imagery (e.g., DOTA) into smaller overlapping crops while maintaining annotation sync [docs/en/datasets/obb/dota-v2.md:92-117]().

**Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Dataset_Logic"
    NL1["'Auto-download the data'"] -- mapped to --> CE1["ultralytics.utils.downloads.safe_download()"]
    NL2["'Convert XML to YOLO'"] -- mapped to --> CE2["ultralytics/cfg/datasets/VOC.yaml:convert_label()"]
    NL3["'Convert COCO JSON'"] -- mapped to --> CE4["ultralytics.data.converter.convert_coco()"]
    NL4["'Auto-annotate images'"] -- mapped to --> CE5["ultralytics.data.annotator.auto_annotate()"]
    NL5["'Split DOTA images'"] -- mapped to --> CE6["ultralytics.data.split_dota.split_trainval()"]
    end
```
Sources: [ultralytics/cfg/datasets/VOC.yaml:54-77](), [ultralytics/cfg/datasets/VisDrone.yaml:31-87](), [docs/en/datasets/segment/index.md:136-138](), [docs/en/datasets/segment/index.md:127-130](), [docs/en/datasets/obb/dota-v2.md:98-117]()

### Example: VisDrone Download and Conversion
The `VisDrone.yaml` file includes a sophisticated `download` script that:
1.  Downloads three separate splits (train, val, test-dev) from the `ASSETS_URL` [ultralytics/cfg/datasets/VisDrone.yaml:75-81]().
2.  Invokes `visdrone2yolo()` to transform the original comma-separated annotations into normalized YOLO format, skipping ignored regions [ultralytics/cfg/datasets/VisDrone.yaml:40-70]().
3.  Organizes the files into the expected `images/` and `labels/` directory structure and cleans up original zips [ultralytics/cfg/datasets/VisDrone.yaml:45-53](), [ultralytics/cfg/datasets/VisDrone.yaml:87]().

Sources: [ultralytics/cfg/datasets/VisDrone.yaml:31-87]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/README.md](docs/README.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/models/index.md](docs/en/models/index.md)
- [docs/en/reference/models/__init__.md](docs/en/reference/models/__init__.md)
- [docs/en/reference/trackers/track_tracker.md](docs/en/reference/trackers/track_tracker.md)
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
- [ultralytics/models/sam/sam3/decoder.py](ultralytics/models/sam/sam3/decoder.py)
- [ultralytics/models/sam/sam3/encoder.py](ultralytics/models/sam/sam3/encoder.py)
- [ultralytics/models/sam/sam3/geometry_encoders.py](ultralytics/models/sam/sam3/geometry_encoders.py)
- [ultralytics/models/sam/sam3/model_misc.py](ultralytics/models/sam/sam3/model_misc.py)
- [ultralytics/models/sam/sam3/necks.py](ultralytics/models/sam/sam3/necks.py)
- [ultralytics/models/sam/sam3/vitdet.py](ultralytics/models/sam/sam3/vitdet.py)
- [ultralytics/models/sam/sam3/vl_combiner.py](ultralytics/models/sam/sam3/vl_combiner.py)
- [ultralytics/nn/autobackend.py](ultralytics/nn/autobackend.py)
- [ultralytics/nn/modules/__init__.py](ultralytics/nn/modules/__init__.py)
- [ultralytics/nn/modules/block.py](ultralytics/nn/modules/block.py)
- [ultralytics/nn/modules/conv.py](ultralytics/nn/modules/conv.py)
- [ultralytics/nn/modules/head.py](ultralytics/nn/modules/head.py)
- [ultralytics/nn/modules/transformer.py](ultralytics/nn/modules/transformer.py)
- [ultralytics/nn/modules/utils.py](ultralytics/nn/modules/utils.py)
- [ultralytics/nn/tasks.py](ultralytics/nn/tasks.py)
- [ultralytics/optim/muon.py](ultralytics/optim/muon.py)
- [ultralytics/trackers/bot_sort.py](ultralytics/trackers/bot_sort.py)
- [ultralytics/trackers/byte_tracker.py](ultralytics/trackers/byte_tracker.py)
- [ultralytics/trackers/deep_oc_sort.py](ultralytics/trackers/deep_oc_sort.py)
- [ultralytics/trackers/fast_tracker.py](ultralytics/trackers/fast_tracker.py)
- [ultralytics/trackers/oc_sort.py](ultralytics/trackers/oc_sort.py)
- [ultralytics/trackers/track.py](ultralytics/trackers/track.py)
- [ultralytics/trackers/track_tracker.py](ultralytics/trackers/track_tracker.py)
- [ultralytics/trackers/utils/gmc.py](ultralytics/trackers/utils/gmc.py)
- [ultralytics/trackers/utils/kalman_filter.py](ultralytics/trackers/utils/kalman_filter.py)
- [ultralytics/trackers/utils/matching.py](ultralytics/trackers/utils/matching.py)
- [ultralytics/trackers/utils/stracks.py](ultralytics/trackers/utils/stracks.py)
- [ultralytics/utils/__init__.py](ultralytics/utils/__init__.py)
- [ultralytics/utils/benchmarks.py](ultralytics/utils/benchmarks.py)
- [ultralytics/utils/checks.py](ultralytics/utils/checks.py)
- [ultralytics/utils/downloads.py](ultralytics/utils/downloads.py)
- [ultralytics/utils/loss.py](ultralytics/utils/loss.py)
- [ultralytics/utils/metrics.py](ultralytics/utils/metrics.py)
- [ultralytics/utils/torch_utils.py](ultralytics/utils/torch_utils.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Ultralytics YOLO repository. It serves as a technical reference for onboarding engineers to understand the mapping between natural language concepts and their programmatic implementations.

## Core System Terminology

### Task
The specific computer vision problem the model is configured to solve. Supported tasks include `detect` (Object Detection), `segment` (Instance Segmentation), `semantic` (Semantic Segmentation), `depth` (Depth Estimation), `classify` (Image Classification), `pose` (Keypoint Detection), and `obb` (Oriented Object Detection) [[ultralytics/cfg/__init__.py:60-60]]().

### Mode
The operational state of the model lifecycle. The system defines six primary modes: `train`, `val`, `predict`, `export`, `track`, and `benchmark` [[ultralytics/cfg/__init__.py:59-59]]().

### AutoBackend
A dynamic engine wrapper that abstracts away the underlying deployment format. It detects the model format (e.g., `.pt`, `.onnx`, `.engine`, `.tflite`, `.deepx`, `.litert`) from the file suffix and initializes the appropriate inference backend from `ultralytics/nn/backends/` [[ultralytics/nn/autobackend.py:92-145]](). It handles hardware-specific optimizations and supports 20+ formats [[ultralytics/nn/autobackend.py:147-171]]().

### HUBTrainingSession
The client-side integration for the Ultralytics HUB platform. It manages model creation, checkpoint uploads, and real-time metrics streaming via callbacks [[ultralytics/engine/model.py:109-120]]().

### MuSGD
A specialized version of the SGD optimizer utilized in specific model variants for improved convergence, particularly effective in high-performance architectures like YOLO12 [[ultralytics/engine/trainer.py:32-32]]().

### ul:// URI
A custom URI scheme used to resolve assets or models hosted on the Ultralytics Platform or HUB. These URIs are resolved to signed URLs by authenticating with the Ultralytics Platform API [[ultralytics/utils/checks.py:61-97]]().

### Sources: Code Entity Mapping
The following diagram maps high-level operations to the primary code entities responsible for their execution.

**System Operation to Code Entity Map**
```mermaid
graph TD
    subgraph "User_Interface"
        CLI["yolo CLI (ultralytics.cfg:entrypoint)"]
        PythonAPI["YOLO Class (ultralytics.engine.model:Model)"]
    end

    subgraph "Orchestration_Layer"
        Model["Model (ultralytics.engine.model:Model)"]
    end

    subgraph "Execution_Engines"
        Trainer["BaseTrainer (ultralytics.engine.trainer:BaseTrainer)"]
        Predictor["BasePredictor (ultralytics.engine.predictor:BasePredictor)"]
        Validator["BaseValidator (ultralytics.engine.validator:BaseValidator)"]
        Exporter["Exporter (ultralytics.engine.exporter:Exporter)"]
    end

    CLI --> Model
    PythonAPI --> Model
    Model --> Trainer
    Model --> Predictor
    Model --> Validator
    Model --> Exporter
```
Sources: [[ultralytics/cfg/__init__.py:139-179]](), [[ultralytics/engine/model.py:32-81]](), [[ultralytics/engine/trainer.py:72-121]](), [[ultralytics/engine/exporter.py:144-185]]().

---

## Architectural Terms

### Backbone, Neck, and Head
*   **Backbone**: The feature extraction component (e.g., `C2f`, `C3k2`). It processes raw pixels into hierarchical feature maps [[ultralytics/nn/tasks.py:16-41]]().
*   **Neck**: Intermediate layers (e.g., `Concat`, `SPPF`, `AIFI`) that combine and refine features from different backbone scales [[ultralytics/nn/tasks.py:17-45]]().
*   **Head**: The final task-specific modules. `Detect` for boxes, `Segment26` for masks, `Pose26` for keypoints, or `OBB26` for oriented boxes [[ultralytics/nn/tasks.py:50-79]]().

### C2f / C3k2 / PSA
*   **C2f**: "CSP Bottleneck with 2 convolutions", a primary building block in YOLOv8/YOLO11 architectures [[ultralytics/nn/tasks.py:35-35]]().
*   **C3k2**: A variation of the C3 block used in YOLO11 and YOLO26 for enhanced feature extraction [[ultralytics/nn/tasks.py:40-40]]().
*   **PSA**: "Position-wise Spatial Attention", used in newer architectures to focus on salient spatial regions [[ultralytics/nn/tasks.py:26-26]]().
*   **SPPF**: "Spatial Pyramid Pooling - Fast", a module that pools features at multiple scales to increase the receptive field [[ultralytics/nn/tasks.py:29-29]]().

### TAL (Task Aligned Assigner)
The mechanism used during training to assign anchor points to ground truth objects based on a combination of classification and localization scores [[ultralytics/nn/tasks.py:98-102]]().

### DFL (Distribution Focal Loss)
A loss function used in anchor-free YOLO models to refine bounding box boundaries by predicting a distribution around the box edges [[ultralytics/nn/tasks.py:98-99]]().

### Proto (Prototypes)
In instance segmentation (`Segment` head), "Proto" refers to the prototype mask branch that generates high-resolution mask coefficients used to assemble the final masks [[ultralytics/nn/modules/head.py:70-77]]().

### One2One vs One2Many
Training strategies where "One2Many" assigns multiple anchors to one ground truth (standard in YOLOv8), while "One2One" (used in YOLOv10, YOLO12, and RT-DETR) enables NMS-free end-to-end inference by ensuring unique assignments [[ultralytics/nn/tasks.py:78-79]]().

### Sources: Architectural Mapping
**Neural Network Component Map**
```mermaid
graph LR
    subgraph "BaseModel (ultralytics.nn.tasks:BaseModel)"
        Input["Input Image"] --> Backbone["Backbone (C2f/C3k2/PSA)"]
        Backbone --> Neck["Neck (SPPF/Concat)"]
        Neck --> Head["Head (Detect/Segment26/Pose26)"]
    end

    subgraph "Optimization (ultralytics.utils.loss)"
        Head --> TAL["TaskAlignedAssigner (ultralytics.utils.tal)"]
        TAL --> Loss["v8DetectionLoss/DFL (ultralytics.utils.loss)"]
    end

    subgraph "Deployment (ultralytics.engine.exporter:Exporter)"
        Head --> Format["ONNX/TensorRT/DeepX (ultralytics.engine.exporter)"]
    end
```
Sources: [[ultralytics/nn/tasks.py:117-140]](), [[ultralytics/nn/tasks.py:92-102]](), [[ultralytics/engine/exporter.py:144-185]]().

---

## Domain Concepts & Jargon

### Stride
The downsampling factor of the model. YOLO models typically use a stride of 32, meaning the input resolution is reduced by 32x at the final feature map scale [[ultralytics/nn/autobackend.py:132-132]]().

### AMP (Automatic Mixed Precision)
A training technique that uses `float16` for computation to save memory and increase speed, managed by `autocast` context managers [[ultralytics/utils/torch_utils.py:99-131]]().

### EMA (Exponential Moving Average)
A technique where a "shadow" copy of the model weights is maintained as a moving average of the training weights, often resulting in better validation performance and robustness [[ultralytics/engine/trainer.py:56-56]]().

### DDP (Distributed Data Parallel)
Multi-GPU training orchestration where the dataset is split across devices and gradients are synchronized [[ultralytics/engine/trainer.py:48-48]]().

### IoU Variants
*   **IoU**: Intersection over Union, the standard overlap metric [[ultralytics/utils/metrics.py:82-102]]().
*   **ProbIoU**: Probability IoU, used for Oriented Bounding Boxes (OBB) to handle rotation by treating boxes as 2D Gaussian distributions [[ultralytics/engine/exporter.py:129-129]]().
*   **CIoU/DIoU/GIoU**: Advanced IoU variants that include distance and aspect ratio penalties [[ultralytics/utils/metrics.py:105-171]]().

### Coordinate Formats
*   **xyxy**: `[x_min, y_min, x_max, y_max]`.
*   **xywh**: `[x_center, y_center, width, height]`.
*   **xywhn**: Normalized `xywh` (values from 0.0 to 1.0 relative to image dimensions) [[ultralytics/engine/results.py:15-15]]().

### Model Family Names
*   **YOLO11 / YOLO26 / YOLO12**: Latest iterations of the YOLO family featuring optimized building blocks like `C3k2`, `PSA`, and `MuSGD` [[ultralytics/cfg/__init__.py:79-87]]().
*   **RT-DETR**: Real-Time DEtection TRansformer, providing an NMS-free end-to-end detector architecture [[ultralytics/nn/tasks.py:68-68]]().
*   **SAM / SAM2 / SAM3**: Segment Anything Model series for promptable, high-quality image segmentation [[ultralytics/__init__.py:20-20]]().
*   **YOLOE**: An "Enhanced" YOLO variant optimized for industrial deployment and performance [[ultralytics/nn/tasks.py:75-77]]().

| Term | Implementation File | Key Class/Function |
| :--- | :--- | :--- |
| **NMS** | `ultralytics/utils/ops.py` | `non_max_suppression` |
| **Exporter** | `ultralytics/engine/exporter.py` | `Exporter` |
| **Device Selection** | `ultralytics/utils/torch_utils.py` | `select_device` |
| **Color Palette** | `ultralytics/utils/plotting.py` | `Colors` |
| **Annotator** | `ultralytics/utils/plotting.py` | `Annotator` |
| **DeepX** | `ultralytics/engine/exporter.py` | `format='deepx'` |
| **DeepX Backend** | `ultralytics/nn/autobackend.py` | `DeepXBackend` |

Sources: [[ultralytics/engine/exporter.py:144-185]](), [[ultralytics/utils/torch_utils.py:146-170]](), [[ultralytics/utils/plotting.py:42-106]](), [[ultralytics/cfg/__init__.py:59-60]](), [[ultralytics/nn/autobackend.py:19-19]]().