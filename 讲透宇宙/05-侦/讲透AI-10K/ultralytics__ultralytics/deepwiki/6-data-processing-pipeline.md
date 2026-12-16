<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 6 Data Processing Pipeline · fetched 2026-11-19 -->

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

