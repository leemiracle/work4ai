<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 5 Inference and Prediction · fetched 2026-11-19 -->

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

