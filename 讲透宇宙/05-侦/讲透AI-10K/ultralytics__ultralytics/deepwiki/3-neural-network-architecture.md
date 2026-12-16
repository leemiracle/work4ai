<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 3 Neural Network Architecture · fetched 2026-11-19 -->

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

