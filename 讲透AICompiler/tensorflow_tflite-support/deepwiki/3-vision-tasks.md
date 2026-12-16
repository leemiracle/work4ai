<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 3 Vision Tasks · fetched 2026-11-17 -->

# Vision Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/core/base_task_api.h](tensorflow_lite_support/cc/task/core/base_task_api.h)
- [tensorflow_lite_support/cc/task/processor/proto/BUILD](tensorflow_lite_support/cc/task/processor/proto/BUILD)
- [tensorflow_lite_support/cc/task/vision/BUILD](tensorflow_lite_support/cc/task/vision/BUILD)
- [tensorflow_lite_support/cc/task/vision/core/BUILD](tensorflow_lite_support/cc/task/vision/core/BUILD)
- [tensorflow_lite_support/cc/task/vision/image_classifier.cc](tensorflow_lite_support/cc/task/vision/image_classifier.cc)
- [tensorflow_lite_support/cc/task/vision/image_segmenter.cc](tensorflow_lite_support/cc/task/vision/image_segmenter.cc)
- [tensorflow_lite_support/cc/task/vision/object_detector.cc](tensorflow_lite_support/cc/task/vision/object_detector.cc)
- [tensorflow_lite_support/cc/task/vision/proto/image_classifier_options.proto](tensorflow_lite_support/cc/task/vision/proto/image_classifier_options.proto)
- [tensorflow_lite_support/cc/task/vision/proto/image_embedder_options.proto](tensorflow_lite_support/cc/task/vision/proto/image_embedder_options.proto)
- [tensorflow_lite_support/cc/task/vision/proto/image_segmenter_options.proto](tensorflow_lite_support/cc/task/vision/proto/image_segmenter_options.proto)
- [tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto](tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto)
- [tensorflow_lite_support/cc/task/vision/utils/BUILD](tensorflow_lite_support/cc/task/vision/utils/BUILD)
- [tensorflow_lite_support/cc/task/vision/utils/image_tensor_specs.h](tensorflow_lite_support/cc/task/vision/utils/image_tensor_specs.h)
- [tensorflow_lite_support/python/task/processor/proto/BUILD](tensorflow_lite_support/python/task/processor/proto/BUILD)
- [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py)
- [tensorflow_lite_support/python/task/vision/BUILD](tensorflow_lite_support/python/task/vision/BUILD)
- [tensorflow_lite_support/python/task/vision/image_segmenter.py](tensorflow_lite_support/python/task/vision/image_segmenter.py)
- [tensorflow_lite_support/python/task/vision/pybinds/BUILD](tensorflow_lite_support/python/task/vision/pybinds/BUILD)
- [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc](tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc)
- [tensorflow_lite_support/python/test/task/vision/BUILD](tensorflow_lite_support/python/test/task/vision/BUILD)
- [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py](tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py)

</details>



This wiki page provides an overview of the vision-related task libraries in the TensorFlow Lite Support repository. Vision Tasks offers a collection of high-level APIs for common computer vision operations such as image classification, object detection, segmentation, embedding, and semantic search. For information about text processing capabilities, see [Text Tasks](#4), and for audio processing capabilities, see [Audio Tasks](#5).

## Overview

Vision Tasks provides ready-to-use APIs for common computer vision operations that can run efficiently on-device across multiple platforms (Android, iOS, C++, Python). Each task is optimized for on-device inference using TensorFlow Lite models and provides a consistent API across platforms.

```mermaid
graph TD
    subgraph "Base Architecture"
        BaseTaskAPI["Base Task API"]
        BaseVisionTaskAPI["Base Vision Task API"]
        BaseTaskAPI --> BaseVisionTaskAPI
    end
    
    subgraph "Vision Tasks"
        IC["Image Classifier"]
        OD["Object Detector"]
        IS["Image Segmenter"]
        IE["Image Embedder"]
        ISR["Image Searcher"]
        
        BaseVisionTaskAPI --> IC
        BaseVisionTaskAPI --> OD
        BaseVisionTaskAPI --> IS
        BaseVisionTaskAPI --> IE
        BaseVisionTaskAPI --> ISR
    end
    
    subgraph "Common Components"
        PP["Image Preprocessing"]
        TI["TensorImage"]
        PoP["Post Processing"]
        
        PP -.-> BaseVisionTaskAPI
        TI -.-> BaseVisionTaskAPI
        BaseVisionTaskAPI -.-> PoP
    end
```

Sources:
- [tensorflow_lite_support/python/task/vision/BUILD]()
- [tensorflow_lite_support/cc/task/vision/BUILD]()
- [tensorflow_lite_support/cc/task/vision/core/BUILD]()

## Architecture

Vision Tasks follows a consistent architecture pattern across all vision operations. Each task:

1. Inherits from the common `BaseVisionTaskAPI`
2. Takes a model file and task-specific options as input
3. Handles preprocessing of input images
4. Runs inference through the TensorFlow Lite model
5. Processes raw outputs into structured, task-specific results

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Task as "Vision Task<br>(e.g. ImageClassifier)"
    participant Base as "BaseVisionTaskAPI"
    participant Engine as "TFLite Engine"
    
    App->>Task: Create(model, options)
    Task->>Base: Initialize
    Base->>Engine: Load model
    App->>Task: Process(image)
    Task->>Task: Preprocess(image)
    Task->>Engine: Run inference
    Engine->>Task: Raw outputs
    Task->>Task: Postprocess(outputs)
    Task->>App: Return structured results
```

Sources:
- [tensorflow_lite_support/cc/task/vision/image_classifier.cc]()
- [tensorflow_lite_support/cc/task/vision/image_segmenter.cc]()
- [tensorflow_lite_support/cc/task/core/base_task_api.h]()

## Input and Output Data Types

### Common Inputs

All vision tasks accept images in a consistent format, though the exact implementation varies by platform:

- **C++**: Uses `FrameBuffer` class that can handle various pixel formats
- **Python**: Uses `TensorImage` class
- **Java/Android**: Uses `MlImage` or platform-specific image objects
- **iOS**: Uses `GMLImage` or platform-specific image objects

### Task-Specific Outputs

Each vision task provides structured outputs designed for that particular task:

| Task | Output Type | Description |
|------|-------------|-------------|
| Image Classifier | `ClassificationResult` | Contains list of classes with confidence scores |
| Object Detector | `DetectionResult` | Contains detected objects with bounding boxes, classes, and scores |
| Image Segmenter | `SegmentationResult` | Contains category masks and/or confidence masks |
| Image Embedder | `EmbeddingResult` | Contains feature vectors (embeddings) |
| Image Searcher | `SearchResult` | Contains nearest neighbor matches with distances |

Sources:
- [tensorflow_lite_support/python/task/processor/proto/BUILD]()
- [tensorflow_lite_support/cc/task/processor/proto/BUILD]()

## Available Vision Tasks

### Image Classification

Image classification assigns labels to an entire image. The `ImageClassifier` can identify multiple categories in an image, with configurable score thresholds, label filters, and top-k results.

```mermaid
graph LR
    subgraph "Image Classification"
        Input["Input Image"] --> Preprocessor["Image Preprocessor"]
        Preprocessor --> Model["TFLite Model"]
        Model --> Logits["Raw Logits"]
        Logits --> Postprocessor["Classification Postprocessor"]
        Postprocessor --> Results["ClassificationResult"]
    end
```

Example configurations include:
- Setting score thresholds
- Limiting maximum results
- Filtering by label whitelists/blacklists
- Score calibration for consistent outputs

Sources:
- [tensorflow_lite_support/python/task/vision/image_classifier.py]()
- [tensorflow_lite_support/cc/task/vision/image_classifier.cc]()
- [tensorflow_lite_support/cc/task/vision/proto/image_classifier_options.proto]()

### Object Detection

Object detection locates and classifies objects within an image. The `ObjectDetector` provides bounding boxes, confidence scores, and class labels for each detected object.

```mermaid
graph LR
    subgraph "Object Detection"
        Input["Input Image"] --> Preprocessor["Image Preprocessor"]
        Preprocessor --> Model["TFLite Model"]
        Model --> RawOutputs["Raw Detector Outputs"]
        RawOutputs --> Postprocessor["Detection Postprocessor"]
        Postprocessor --> Results["DetectionResult"]
    end
```

Key features include:
- Configurable score thresholds
- Maximum results limiting
- Category filtering
- Support for various box formats

Sources:
- [tensorflow_lite_support/python/task/vision/object_detector.py]()
- [tensorflow_lite_support/cc/task/vision/object_detector.cc]()
- [tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto]()

### Image Segmentation

Image segmentation classifies each pixel in an image. The `ImageSegmenter` generates masks showing the category or confidence for each pixel.

```mermaid
graph LR
    subgraph "Image Segmentation"
        Input["Input Image"] --> Preprocessor["Image Preprocessor"]
        Preprocessor --> Model["TFLite Model"]
        Model --> RawMasks["Raw Mask Tensors"]
        RawMasks --> Postprocessor["Segmentation Postprocessor"]
        Postprocessor --> Results["SegmentationResult"]
    end
```

The `ImageSegmenter` supports two main output types:
- **Category Mask**: A single mask where each pixel value represents a class index
- **Confidence Masks**: Multiple masks where each mask shows confidence values for one class

Sources:
- [tensorflow_lite_support/python/task/vision/image_segmenter.py:30-107]()
- [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:66-189]()
- [tensorflow_lite_support/cc/task/vision/image_segmenter.cc:135-322]()
- [tensorflow_lite_support/cc/task/vision/proto/image_segmenter_options.proto]()

### Image Embedding & Search

Image embedding converts images into feature vectors, while image search uses these embeddings to find similar images.

```mermaid
graph TD
    subgraph "Image Embedding & Search"
        direction TB
        
        Input["Input Image"] --> Embedder["Image Embedder"]
        Embedder --> Embedding["Feature Vector"]
        
        QueryImage["Query Image"] --> QueryEmbedder["Image Embedder"]
        QueryEmbedder --> QueryVector["Query Vector"]
        
        IndexedEmbeddings["Indexed Embeddings"] 
        
        QueryVector --> Searcher["Image Searcher"]
        IndexedEmbeddings --> Searcher
        Searcher --> SearchResults["Search Results<br>(Nearest Neighbors)"]
    end
```

Key features:
- L2 normalization options
- Quantization support for efficient storage
- Nearest neighbor search with various distance metrics
- Support for pre-built indices

Sources:
- [tensorflow_lite_support/python/task/vision/image_embedder.py]()
- [tensorflow_lite_support/python/task/vision/image_searcher.py]()
- [tensorflow_lite_support/cc/task/vision/proto/image_embedder_options.proto]()

## Common Configuration Options

All vision tasks share a consistent pattern for configuration and instantiation:

```mermaid
graph TD
    subgraph "Configuration Pattern"
        ModelFile["Model File"] --> BaseOptions["BaseOptions"]
        BaseOptions --> TaskOptions["Task-Specific Options"]
        TaskOptions --> TaskAPI["Vision Task API"]
    end
```

Common configuration options include:

| Option | Description |
|--------|-------------|
| `base_options` | Core options for model file, compute settings |
| `display_names_locale` | Locale for display names (e.g., "en" for English) |
| `score_threshold` | Minimum confidence threshold for results |
| `max_results` | Maximum number of results to return |
| `compute_settings` | Acceleration options (GPU, NNAPI, etc.) |

Each task also has specific options relevant to its function:
- `output_type` for Image Segmenter
- `l2_normalize` and `quantize` for Image Embedder
- `class_name_whitelist`/`class_name_blacklist` for classification tasks

Sources:
- [tensorflow_lite_support/cc/task/vision/proto/image_classifier_options.proto:26-99]()
- [tensorflow_lite_support/cc/task/vision/proto/image_segmenter_options.proto:26-93]()
- [tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto:26-94]()
- [tensorflow_lite_support/cc/task/vision/proto/image_embedder_options.proto:26-66]()

## Cross-Platform Support

Vision Tasks is designed to work across platforms with a consistent API pattern. The implementation follows this architecture:

```mermaid
graph TD
    subgraph "Cross-Platform Architecture"
        CPP["C++ Implementation"] 
        
        CPP --> PythonBindings["Python Bindings<br>(pybind11)"]
        CPP --> CAPI["C API Wrappers"]
        CPP --> JNI["JNI Implementation"]
        CPP --> ObjC["Objective-C++ Bridge"]
        
        PythonBindings --> PythonAPI["Python API"]
        CAPI --> iOSAPI["iOS API"]
        JNI --> JavaAPI["Java/Android API"]
        ObjC --> SwiftAPI["Swift API"]
    end
```

The C++ implementation provides the core functionality, with language-specific bindings to expose consistent APIs across platforms:

1. **C++ API**: Direct use of the native implementation
2. **Python API**: Pybind11 wrappers around C++ code
3. **Java/Android API**: JNI bridge to C++ implementation
4. **iOS API**: Objective-C++ bridge to C++ code

Sources:
- [tensorflow_lite_support/python/task/vision/pybinds/BUILD:10-93]()
- [tensorflow_lite_support/python/task/vision/BUILD:8-85]()
- [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc:16-73]()

## Processing Pipeline Architecture

Each vision task follows a consistent processing pipeline with platform-specific adaptations for input/output handling.

```mermaid
graph LR
    subgraph "Processing Pipeline"
        Input["Input Image"] --> Conversion["Image Conversion"]
        Conversion --> Preprocessing["Image Preprocessing<br>(resize, normalize)"]
        Preprocessing --> ModelInference["TensorFlow Lite Model"]
        ModelInference --> TaskPostprocessing["Task-Specific Postprocessing"]
        TaskPostprocessing --> Results["Structured Results"]
    end
```

The pipeline handles:
1. **Input conversion**: Platform-specific image formats to internal representation
2. **Preprocessing**: Resizing, normalization, and other transformations
3. **Inference**: Running the TensorFlow Lite model
4. **Postprocessing**: Converting raw outputs to structured, easy-to-use results

Sources:
- [tensorflow_lite_support/cc/task/vision/utils/image_tensor_specs.h:32-87]()
- [tensorflow_lite_support/cc/task/vision/utils/BUILD:10-142]()

## Memory Management and Resource Handling

Vision Tasks is designed to efficiently handle resources across platforms:

- **C++**: Uses RAII pattern with smart pointers
- **Python**: Automatic memory management with Python GC
- **Java/Android**: Combination of Java GC and native resource cleanup
- **iOS**: Automatic Reference Counting (ARC)

## Conclusion

Vision Tasks provides a comprehensive set of tools for on-device computer vision using TensorFlow Lite models. With a consistent API across platforms and support for common vision operations, it enables easy integration of ML-powered vision features into applications.

For detailed examples and API references for individual tasks, see the child pages:
- [Image Classification](#3.1)
- [Object Detection](#3.2)
- [Image Segmentation](#3.3)
- [Image Embedding & Searching](#3.4)

---

