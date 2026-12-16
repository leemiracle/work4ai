<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 14 Glossary · fetched 2026-11-19 -->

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