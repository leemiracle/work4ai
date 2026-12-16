<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 10 User Interfaces · fetched 2026-11-19 -->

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

