# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/core/BUILD](tensorflow_lite_support/cc/task/core/BUILD)
- [tensorflow_lite_support/cc/task/core/external_file_handler.cc](tensorflow_lite_support/cc/task/core/external_file_handler.cc)
- [tensorflow_lite_support/cc/task/core/external_file_handler.h](tensorflow_lite_support/cc/task/core/external_file_handler.h)
- [tensorflow_lite_support/cc/task/core/proto/external_file.proto](tensorflow_lite_support/cc/task/core/proto/external_file.proto)
- [tensorflow_lite_support/cc/task/core/task_api_factory.h](tensorflow_lite_support/cc/task/core/task_api_factory.h)
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc](tensorflow_lite_support/cc/task/core/tflite_engine.cc)
- [tensorflow_lite_support/cc/task/core/tflite_engine.h](tensorflow_lite_support/cc/task/core/tflite_engine.h)
- [tensorflow_lite_support/cc/task/processor/proto/BUILD](tensorflow_lite_support/cc/task/processor/proto/BUILD)
- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/processor/proto/BUILD](tensorflow_lite_support/python/task/processor/proto/BUILD)
- [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/BUILD](tensorflow_lite_support/python/task/vision/BUILD)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_segmenter.py](tensorflow_lite_support/python/task/vision/image_segmenter.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/task/vision/pybinds/BUILD](tensorflow_lite_support/python/task/vision/pybinds/BUILD)
- [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc](tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/BUILD](tensorflow_lite_support/python/test/task/vision/BUILD)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py](tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



The TensorFlow Lite Support repository provides a comprehensive suite of libraries designed to simplify the integration of TensorFlow Lite models into applications across multiple platforms. It bridges the gap between raw TensorFlow Lite models and application-ready ML features by providing high-level, task-specific APIs for vision, text, and audio processing tasks.

For specific information about implementing particular ML tasks, see [Vision Tasks](#3), [Text Tasks](#4), or [Audio Tasks](#5). If you're interested in platform-specific integration details, refer to [Platform Support](#6).

## High-Level Architecture

The TensorFlow Lite Support library is organized in a layered architecture that separates core model handling from task-specific functionality and platform integrations.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Task Libraries"
        VisionTasks["Vision Tasks
        (ImageClassifier, ObjectDetector, etc.)"]
        TextTasks["Text Tasks
        (TextClassifier, TextEmbedder, etc.)"]
        AudioTasks["Audio Tasks
        (AudioClassifier, AudioEmbedder)"]
    end
    
    subgraph "Core Framework"
        BaseTaskAPI["tflite::task::core::BaseTaskAPI"]
        TfLiteEngine["tflite::task::core::TfLiteEngine"]
        ExternalFileHandler["tflite::task::core::ExternalFileHandler"]
        TaskAPIFactory["tflite::task::core::TaskAPIFactory"]
    end
    
    subgraph "TensorFlow Lite Runtime"
        TFLiteInterpreter["TFLite Interpreter"]
        TFLiteModel["TFLite Model"]
    end
    
    App --> VisionTasks
    App --> TextTasks
    App --> AudioTasks
    
    VisionTasks --> BaseTaskAPI
    TextTasks --> BaseTaskAPI
    AudioTasks --> BaseTaskAPI
    
    BaseTaskAPI --> TfLiteEngine
    TfLiteEngine --> TFLiteInterpreter
    TFLiteInterpreter --> TFLiteModel
    
    ExternalFileHandler --> TfLiteEngine
    TaskAPIFactory --> VisionTasks
    TaskAPIFactory --> TextTasks
    TaskAPIFactory --> AudioTasks
```

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h](), [tensorflow_lite_support/cc/task/core/task_api_factory.h](), [tensorflow_lite_support/cc/task/core/BUILD]()

## Core Components

### TFLite Engine

The `TfLiteEngine` class serves as the core component responsible for loading TensorFlow Lite models and facilitating inference. It provides a uniform interface for model loading from various sources:

```mermaid
graph TD
    TfLiteEngine["tflite::task::core::TfLiteEngine"]
    
    TfLiteEngine --> BuildModelFromFile["BuildModelFromFile()"]
    TfLiteEngine --> BuildModelFromFlatBuffer["BuildModelFromFlatBuffer()"]
    TfLiteEngine --> BuildModelFromFileDescriptor["BuildModelFromFileDescriptor()"]
    TfLiteEngine --> BuildModelFromExternalFileProto["BuildModelFromExternalFileProto()"]
    TfLiteEngine --> InitInterpreter["InitInterpreter()"]
    TfLiteEngine --> GetInputs["GetInputs()"]
    TfLiteEngine --> GetOutputs["GetOutputs()"]
```

The TFLite Engine handles all the complexity of model loading, initialization, and inference execution, providing a simple interface for the task-specific APIs.

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:57-225](), [tensorflow_lite_support/cc/task/core/tflite_engine.cc:75-311]()

### External File Handler

The `ExternalFileHandler` class manages the loading of external files (models, metadata, etc.) from various sources, including file paths, file content buffers, and file descriptors.

```mermaid
graph TD
    ExternalFileHandler["tflite::task::core::ExternalFileHandler"]
    
    ExternalFile["ExternalFile Proto"] --> FileContent["file_content field"]
    ExternalFile --> FileName["file_name field"]
    ExternalFile --> FileDescriptor["file_descriptor_meta field"]
    
    ExternalFileHandler --> CreateFromExternalFile["CreateFromExternalFile()"]
    ExternalFileHandler --> GetFileContent["GetFileContent()"]
    
    FileContent --> ExternalFileHandler
    FileName --> ExternalFileHandler
    FileDescriptor --> ExternalFileHandler
```

The `ExternalFileHandler` abstracts away platform-specific file handling, providing a consistent interface for accessing file content regardless of the source.

Sources: [tensorflow_lite_support/cc/task/core/external_file_handler.h:41-97](), [tensorflow_lite_support/cc/task/core/external_file_handler.cc:105-376]()

### Task API Factory

The `TaskAPIFactory` class serves as a factory for creating task-specific API instances. It manages the creation and initialization of task API objects, handling the loading of models and configuration of task-specific options.

```mermaid
graph TD
    TaskAPIFactory["tflite::task::core::TaskAPIFactory"]
    
    TaskAPIFactory --> CreateFromFile["CreateFromFile<T>()"]
    TaskAPIFactory --> CreateFromBuffer["CreateFromBuffer<T>()"]
    TaskAPIFactory --> CreateFromBaseOptions["CreateFromBaseOptions<T>()"]
    
    CreateFromFile --> CreateFromTfLiteEngine["CreateFromTfLiteEngine<T>()"]
    CreateFromBuffer --> CreateFromTfLiteEngine
    CreateFromBaseOptions --> CreateFromTfLiteEngine
    
    CreateFromTfLiteEngine --> TaskAPI["Task-specific API (e.g., ImageClassifier)"]
```

Sources: [tensorflow_lite_support/cc/task/core/task_api_factory.h:44-199]()

## Task Libraries

The TensorFlow Lite Support library provides task-specific APIs categorized by modality (vision, text, audio), each offering specialized functionality for common ML tasks.

```mermaid
graph TD
    BaseTaskAPI["BaseTaskAPI"]
    
    BaseTaskAPI --> VisionTasks["Vision Tasks"]
    BaseTaskAPI --> TextTasks["Text Tasks"]
    BaseTaskAPI --> AudioTasks["Audio Tasks"]
    
    VisionTasks --> ImageClassifier["ImageClassifier"]
    VisionTasks --> ObjectDetector["ObjectDetector"]
    VisionTasks --> ImageSegmenter["ImageSegmenter"]
    VisionTasks --> ImageEmbedder["ImageEmbedder"]
    VisionTasks --> ImageSearcher["ImageSearcher"]
    
    TextTasks --> TextClassifier["TextClassifier"]
    TextTasks --> TextEmbedder["TextEmbedder"]
    TextTasks --> TextSearcher["TextSearcher"]
    
    AudioTasks --> AudioClassifier["AudioClassifier"]
    AudioTasks --> AudioEmbedder["AudioEmbedder"]
```

Sources: [tensorflow_lite_support/python/task/vision/BUILD:1-86](), [tensorflow_lite_support/python/test/task/vision/BUILD:1-120]()

### Vision Tasks

The vision tasks provide high-level APIs for common computer vision tasks:

| Task | Description | API Class | Example Use Case |
|------|-------------|----------|-----------------|
| Image Classification | Categorizes images | `ImageClassifier` | Content categorization |
| Object Detection | Locates and identifies objects | `ObjectDetector` | Retail inventory, security |
| Image Segmentation | Pixel-level image classification | `ImageSegmenter` | Background removal, scene analysis |
| Image Embedding | Creates vector representations | `ImageEmbedder` | Visual search, similarity matching |
| Image Searching | Finds similar images | `ImageSearcher` | Content recommendation |

Each task API provides methods for creating instances from model files or options, and for processing input images to generate structured outputs.

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:48-128](), [tensorflow_lite_support/python/task/vision/image_segmenter.py:45-107](), [tensorflow_lite_support/python/task/vision/object_detector.py:45-111](), [tensorflow_lite_support/python/task/vision/image_embedder.py:47-173]()

#### Example: Image Segmentation

The `ImageSegmenter` class provides functionality for segmenting images, supporting both category masks (class assignments per pixel) and confidence masks (class probabilities per pixel).

```mermaid
graph LR
    Input["Input Image"] --> Segmenter["ImageSegmenter.segment()"]
    Segmenter --> Result["SegmentationResult"]
    Result --> CategoryMask["Category Mask"]
    Result --> ConfidenceMasks["Confidence Masks"]
    Result --> ColoredLabels["Colored Labels"]
```

Python example for image segmentation:

```python
from tensorflow_lite_support.python.task.vision import image_segmenter
from tensorflow_lite_support.python.task.vision.core import tensor_image

# Create segmenter from model file
segmenter = image_segmenter.ImageSegmenter.create_from_file("segmentation_model.tflite")

# Load image
image = tensor_image.TensorImage.create_from_file("image.jpg")

# Segment image
result = segmenter.segment(image)

# Access category mask (pixel-wise classification)
category_mask = result.segmentations[0].category_mask

# Access colored labels for visualization
colored_labels = result.segmentations[0].colored_labels
```

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:45-107](), [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:84-190](), [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py:129-219]()

### Text Tasks

Text tasks provide APIs for processing and analyzing text data:

| Task | Description | API Class | Example Use Case |
|------|-------------|----------|-----------------|
| Text Classification | Categorizes text | `TextClassifier` | Sentiment analysis, spam detection |
| Text Embedding | Creates vector representations | `TextEmbedder` | Semantic search, clustering |
| Text Searching | Finds similar text | `TextSearcher` | Content recommendation |

Sources: [tensorflow_lite_support/python/task/text/text_embedder.py:42-129](), [tensorflow_lite_support/python/test/task/text/text_embedder_test.py:36-146]()

#### Example: Text Embedding

The `TextEmbedder` class provides functionality for converting text into vector representations (embeddings), which can be used for semantic similarity comparison.

```mermaid
graph LR
    Input["Input Text"] --> Embedder["TextEmbedder.embed()"]
    Embedder --> Result["EmbeddingResult"]
    Result --> FeatureVector["Feature Vector"]
    
    Text1["Text 1"] --> Embedder
    Text2["Text 2"] --> Embedder
    CosineSimilarity["TextEmbedder.cosine_similarity()"] --> SimilarityScore["Similarity Score"]
```

Python example for text embedding:

```python
from tensorflow_lite_support.python.task.text import text_embedder

# Create embedder from model file
embedder = text_embedder.TextEmbedder.create_from_file("text_model.tflite")

# Extract embeddings
result1 = embedder.embed("What a great trip")
result2 = embedder.embed("It was a fantastic journey")

# Compute similarity
similarity = embedder.cosine_similarity(
    result1.embeddings[0].feature_vector,
    result2.embeddings[0].feature_vector)
```

Sources: [tensorflow_lite_support/python/task/text/text_embedder.py:42-129](), [tensorflow_lite_support/python/test/task/text/text_embedder_test.py:36-146]()

### Audio Tasks

Audio tasks provide APIs for processing and analyzing audio data:

| Task | Description | API Class | Example Use Case |
|------|-------------|----------|-----------------|
| Audio Classification | Categorizes audio | `AudioClassifier` | Sound event detection, speech command recognition |
| Audio Embedding | Creates vector representations | `AudioEmbedder` | Audio similarity, speaker identification |

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:48-151](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:47-168](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:43-178]()

#### Example: Audio Embedding

The `AudioEmbedder` class provides functionality for converting audio into vector representations, facilitating audio similarity comparison.

```mermaid
graph LR
    AudioRecord["AudioRecord"] --> TensorAudio["TensorAudio"]
    TensorAudio --> Embedder["AudioEmbedder.embed()"]
    Embedder --> Result["EmbeddingResult"]
    Result --> FeatureVector["Feature Vector"]
```

Python example for audio embedding:

```python
from tensorflow_lite_support.python.task.audio import audio_embedder
from tensorflow_lite_support.python.task.audio.core import tensor_audio

# Create embedder from model file
embedder = audio_embedder.AudioEmbedder.create_from_file("audio_model.tflite")

# Create input tensor
audio_tensor = embedder.create_input_tensor_audio()
audio_tensor.load_from_wav_file("audio.wav")

# Extract embedding
result = embedder.embed(audio_tensor)

# Access feature vector
embedding = result.embeddings[0].feature_vector
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:47-168](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:43-178]()

## Cross-Platform Support

The TensorFlow Lite Support library provides consistent APIs across multiple platforms through a layered architecture of language bindings:

```mermaid
graph TD
    subgraph "C++ Implementation"
        CPP_Core["C++ Task APIs"]
        TFLiteEngine["TFLite Engine"]
        ExternalFileHandler["External File Handler"]
        Processors["Processors"]
    end
    
    subgraph "C API Layer"
        C_API["C API Wrappers"]
    end
    
    subgraph "Python Bindings"
        PyBinds["Pybind11 Wrappers"]
        PythonAPI["Python Task Libraries"]
    end
    
    subgraph "JNI Layer"
        JNI["JNI Implementations"]
        JavaAPI["Java Task APIs"]
    end
    
    subgraph "iOS Layer"
        ObjC_MM["Objective-C++ Bridge"]
        ObjC["Objective-C APIs"]
        Swift["Swift APIs"]
    end
    
    CPP_Core --> C_API
    TFLiteEngine --> CPP_Core
    ExternalFileHandler --> TFLiteEngine
    Processors --> CPP_Core
    
    CPP_Core --> PyBinds
    PyBinds --> PythonAPI
    
    CPP_Core --> JNI
    JNI --> JavaAPI
    
    CPP_Core --> ObjC_MM
    ObjC_MM --> ObjC
    ObjC --> Swift
    
    C_API --> ObjC_MM
```

Sources: [tensorflow_lite_support/python/task/vision/pybinds/BUILD:10-93](), [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc:16-73]()

### Python API

The Python API provides high-level access to the task libraries through pybind11 wrappers that bridge between Python and C++.

```mermaid
graph TD
    PythonAPI["Python Task API 
    (e.g., ImageSegmenter)"]
    
    PythonAPI --> Pybind["Pybind11 Wrapper 
    (e.g., _pywrap_image_segmenter)"]
    Pybind --> CppAPI["C++ Task API 
    (e.g., tflite::task::vision::ImageSegmenter)"]
    
    PythonInput["Python Input
    (e.g., TensorImage)"] --> Conversion["Input Conversion"]
    Conversion --> CppInput["C++ Input
    (e.g., ImageData)"]
    
    CppOutput["C++ Output
    (e.g., SegmentationResult)"] --> ResultConversion["Output Conversion"]
    ResultConversion --> PythonOutput["Python Output
    (e.g., SegmentationResult)"]
    
    PythonAPI --> PythonInput
    CppInput --> Pybind
    CppAPI --> CppOutput
    PythonOutput --> PythonAPI
```

Sources: [tensorflow_lite_support/python/task/vision/pybinds/BUILD:46-60](), [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc:38-68]()

## Processing Pipeline

The TensorFlow Lite Support library implements a standard processing pipeline for ML tasks:

```mermaid
graph LR
    InputData["Input Data
    (Image/Text/Audio)"] --> Preprocessor["Preprocessor
    (Resize, Normalize, etc.)"]
    
    Preprocessor --> TFLiteModel["TFLite Model
    Inference"]
    
    TFLiteModel --> Postprocessor["Postprocessor
    (Parse Outputs)"]
    
    Postprocessor --> StructuredOutput["Structured Output
    (Classifications, Detections, etc.)"]
```

### Input Types

The library supports various input data types:

| Input Type | Description | Used By |
|------------|-------------|---------|
| `TensorImage` | Image data container | Vision Tasks |
| `String` | Text data | Text Tasks |
| `TensorAudio` | Audio data container | Audio Tasks |

### Output Types

The library provides structured output types that represent the results of ML tasks:

| Output Type | Description | Used By |
|-------------|-------------|---------|
| `ClassificationResult` | Categories with confidence scores | Image/Text/Audio Classification |
| `DetectionResult` | Objects with bounding boxes and classes | Object Detection |
| `SegmentationResult` | Pixel-level segmentation masks | Image Segmentation |
| `EmbeddingResult` | Feature vectors/embeddings | Image/Text/Audio Embedding |

Sources: [tensorflow_lite_support/python/task/processor/proto/BUILD:13-129](), [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py:26-44]()

## Common Options Pattern

The TensorFlow Lite Support library uses a consistent options pattern across task APIs, with two key components:

1. **BaseOptions**: Core configuration options shared by all tasks
   - Model specification (file path, content, or descriptor)
   - Compute settings (threads, acceleration)

2. **Task-Specific Options**: Options unique to each task type
   - `ClassificationOptions`: For classifier tasks (score threshold, result count, label allowlist/denylist)
   - `EmbeddingOptions`: For embedder tasks (L2 normalization, quantization)
   - `SegmentationOptions`: For segmentation tasks (output type, display names locale)

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:32-45](), [tensorflow_lite_support/python/task/vision/image_segmenter.py:30-44](), [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py:32-74]()

## Conclusion

The TensorFlow Lite Support library provides a comprehensive framework for deploying TensorFlow Lite models in applications across multiple platforms. Its layered architecture, task-specific APIs, and cross-platform support facilitate the integration of ML capabilities into applications with minimal effort. The library handles the complexity of model loading, preprocessing, inference, and postprocessing, allowing developers to focus on building applications rather than ML infrastructure.

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:57-225](), [tensorflow_lite_support/python/task/vision/BUILD:1-86](), [tensorflow_lite_support/python/task/processor/proto/BUILD:13-148]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/audio/proto/BUILD](tensorflow_lite_support/cc/task/audio/proto/BUILD)
- [tensorflow_lite_support/cc/task/core/BUILD](tensorflow_lite_support/cc/task/core/BUILD)
- [tensorflow_lite_support/cc/task/core/external_file_handler.cc](tensorflow_lite_support/cc/task/core/external_file_handler.cc)
- [tensorflow_lite_support/cc/task/core/external_file_handler.h](tensorflow_lite_support/cc/task/core/external_file_handler.h)
- [tensorflow_lite_support/cc/task/core/proto/BUILD](tensorflow_lite_support/cc/task/core/proto/BUILD)
- [tensorflow_lite_support/cc/task/core/proto/base_options.proto](tensorflow_lite_support/cc/task/core/proto/base_options.proto)
- [tensorflow_lite_support/cc/task/core/proto/base_options_proto_inc.h](tensorflow_lite_support/cc/task/core/proto/base_options_proto_inc.h)
- [tensorflow_lite_support/cc/task/core/proto/external_file.proto](tensorflow_lite_support/cc/task/core/proto/external_file.proto)
- [tensorflow_lite_support/cc/task/core/task_api_factory.h](tensorflow_lite_support/cc/task/core/task_api_factory.h)
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc](tensorflow_lite_support/cc/task/core/tflite_engine.cc)
- [tensorflow_lite_support/cc/task/core/tflite_engine.h](tensorflow_lite_support/cc/task/core/tflite_engine.h)
- [tensorflow_lite_support/cc/task/text/proto/BUILD](tensorflow_lite_support/cc/task/text/proto/BUILD)
- [tensorflow_lite_support/cc/task/vision/proto/BUILD](tensorflow_lite_support/cc/task/vision/proto/BUILD)
- [tensorflow_lite_support/python/task/core/proto/BUILD](tensorflow_lite_support/python/task/core/proto/BUILD)
- [tensorflow_lite_support/scann_ondevice/proto/BUILD](tensorflow_lite_support/scann_ondevice/proto/BUILD)

</details>



The Core Architecture of TensorFlow Lite Support provides the foundational components that power the task-specific libraries for vision, text, and audio processing. This document explains the key components of this architecture and how they interact to enable efficient on-device machine learning across multiple platforms.

For task-specific implementations built on this core, see [Vision Tasks](#3), [Text Tasks](#4), and [Audio Tasks](#5). For details on platform-specific adaptations, see [Platform Support](#6).

## Overview

The Core Architecture consists of several tightly integrated components that enable loading TensorFlow Lite models, executing inference, and processing results in a platform-agnostic way.

```mermaid
graph TD
    subgraph "Core Architecture Components"
        TFE["TfLiteEngine"]
        EFH["ExternalFileHandler"]
        BTAPI["BaseTaskAPI"]
        TAPIF["TaskAPIFactory"]
        OP["Options System"]
    end
    
    EFH --> TFE
    TFE --> BTAPI
    TAPIF --> TFE
    TAPIF --> BTAPI
    OP --> TAPIF
    OP --> BTAPI
    
    subgraph "Task APIs"
        BTAPI --> VisionTasks["Vision Tasks"]
        BTAPI --> TextTasks["Text Tasks"]
        BTAPI --> AudioTasks["Audio Tasks"]
    end
    
    subgraph "Platform APIs"
        VisionTasks --> CPP["C++ API"]
        TextTasks --> CPP
        AudioTasks --> CPP
        
        CPP --> Python["Python API"]
        CPP --> Java["Java/Android API"]
        CPP --> C["C API"]
        CPP --> iOS["iOS API"]
    end
```

*Diagram: Core Architecture Component Relationships*

Sources:
- [tensorflow_lite_support/cc/task/core/BUILD]()
- [tensorflow_lite_support/cc/task/core/tflite_engine.h]()
- [tensorflow_lite_support/cc/task/core/task_api_factory.h]()

## TFLite Engine

The `TfLiteEngine` is the foundation of the Core Architecture. It handles model loading, interpreter initialization, and TensorFlow Lite model execution.

### Key Responsibilities

1. **Model Loading**: Loads TensorFlow Lite models from various sources:
   - Raw FlatBuffer data
   - File path
   - File descriptor
   - External File proto

2. **Interpreter Management**: Initializes and manages the TFLite interpreter with appropriate settings.

3. **Metadata Extraction**: Provides access to the model metadata using the TFLite Metadata Extractor.

```mermaid
classDiagram
    class TfLiteEngine {
        -Model* model_
        -InterpreterWrapper interpreter_
        -ModelMetadataExtractor* model_metadata_extractor_
        -ExternalFileHandler* model_file_handler_
        +BuildModelFromFlatBuffer()
        +BuildModelFromFile()
        +BuildModelFromFileDescriptor()
        +BuildModelFromExternalFileProto()
        +InitInterpreter()
        +GetInputs()
        +GetOutputs()
    }
    
    class InterpreterWrapper {
        -Interpreter* interpreter_
        +Cancel()
        +InitializeWithFallback()
    }
    
    TfLiteEngine --> InterpreterWrapper: uses
    TfLiteEngine --> "ExternalFileHandler": uses
    TfLiteEngine --> "ModelMetadataExtractor": uses
```

*Diagram: TFLite Engine Class Structure*

Sources:
- [tensorflow_lite_support/cc/task/core/tflite_engine.h:55-225]()
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc:49-315]()

### Usage Example

When a Task API is created, the TFLite Engine handles loading the model and preparing it for inference:

```
// The TFLite Engine abstracts away the details of model loading and inference
auto engine = absl::make_unique<TfLiteEngine>(std::move(resolver));
RETURN_IF_ERROR(engine->BuildModelFromFile(file_name, compute_settings));
RETURN_IF_ERROR(engine->InitInterpreter(compute_settings));
```

Sources:
- [tensorflow_lite_support/cc/task/core/task_api_factory.h:84-87]()

## External File Handler

The `ExternalFileHandler` provides a uniform interface for accessing TensorFlow Lite model files, regardless of how they're specified. It's responsible for opening, memory-mapping (when appropriate), and managing the lifecycle of external files.

### Key Capabilities

1. **Multiple File Sources**: Supports accessing files from:
   - Direct file content (in-memory byte array)
   - File path
   - File descriptor
   - Platform-specific file handles (e.g., Windows HANDLE)

2. **Memory Mapping**: Efficiently maps files into memory for optimized access.

3. **Cross-Platform**: Works consistently across different operating systems.

```mermaid
classDiagram
    class ExternalFile {
        +string file_name
        +bytes file_content
        +FileDescriptorMeta file_descriptor_meta
    }
    
    class FileDescriptorMeta {
        +int32 fd
        +uint64 handle
        +int64 length
        +int64 offset
    }
    
    class ExternalFileHandler {
        -ExternalFile external_file_
        -void* buffer_
        -int64_t buffer_size_
        +static CreateFromExternalFile()
        +GetFileContent()
        -MapExternalFile()
    }
    
    ExternalFile --> FileDescriptorMeta: contains
    ExternalFileHandler --> ExternalFile: references
```

*Diagram: External File Handler and Related Classes*

Sources:
- [tensorflow_lite_support/cc/task/core/external_file_handler.h:34-97]()
- [tensorflow_lite_support/cc/task/core/external_file_handler.cc:105-135]()
- [tensorflow_lite_support/cc/task/core/proto/external_file.proto:32-45]()

## Base Task API

The `BaseTaskAPI` serves as the foundation for all task-specific APIs. It provides a common interface and functionality shared across different tasks, regardless of their domain (vision, text, audio, etc.).

### Features

1. **Unified Interface**: Provides a consistent API pattern across different tasks.

2. **TFLite Engine Integration**: Manages the underlying TFLite Engine for model execution.

3. **Error Handling**: Standardizes error handling and reporting across tasks.

Sources:
- [tensorflow_lite_support/cc/task/core/BUILD:47-65]()

## Task API Factory

The `TaskAPIFactory` is responsible for creating and initializing task-specific API instances. It abstracts away the complexity of setting up the TFLite Engine and other components needed for each task.

### Key Functions

1. **Task Creation**: Creates task-specific API instances from various model sources.

2. **Configuration Management**: Applies configuration options to the created tasks.

3. **Resource Management**: Ensures proper initialization and resource allocation.

```mermaid
sequenceDiagram
    participant User
    participant TaskAPIFactory
    participant TfLiteEngine
    participant ExternalFileHandler
    participant TaskInstance
    
    User->>TaskAPIFactory: CreateFromBaseOptions(options)
    TaskAPIFactory->>TfLiteEngine: Create new engine with resolver
    TaskAPIFactory->>TfLiteEngine: BuildModelFromExternalFileProto(model_file)
    TfLiteEngine->>ExternalFileHandler: CreateFromExternalFile(external_file)
    ExternalFileHandler-->>TfLiteEngine: Return file handler
    TfLiteEngine->>TfLiteEngine: Build model
    TaskAPIFactory->>TfLiteEngine: InitInterpreter(compute_settings)
    TaskAPIFactory->>TaskInstance: Create with initialized engine
    TaskInstance-->>User: Return task instance
```

*Diagram: Task API Factory Workflow*

Sources:
- [tensorflow_lite_support/cc/task/core/task_api_factory.h:137-171]()

## Options System

The Options System uses Protocol Buffers to provide a flexible configuration mechanism for task APIs. It allows users to specify model sources, computation settings, and task-specific parameters.

### Key Components

1. **BaseOptions**: Common options for all tasks, including model specification and compute settings.

2. **Task-Specific Options**: Options tailored to specific tasks (e.g., ClassifierOptions, DetectorOptions).

3. **ComputeSettings**: Controls how inference is accelerated (CPU, GPU, NNAPI, etc.).

```mermaid
classDiagram
    class BaseOptions {
        +ExternalFile model_file
        +ComputeSettings compute_settings
    }
    
    class ExternalFile {
        +string file_name
        +bytes file_content
        +FileDescriptorMeta file_descriptor_meta
    }
    
    class ComputeSettings {
        +TFLiteSettings tflite_settings
    }
    
    class TFLiteSettings {
        +CPUSettings cpu_settings
        +GPUSettings gpu_settings
        +NNAPISettings nnapi_settings
    }
    
    BaseOptions --> ExternalFile: contains
    BaseOptions --> ComputeSettings: contains
    ComputeSettings --> TFLiteSettings: contains
```

*Diagram: Options System Class Hierarchy*

Sources:
- [tensorflow_lite_support/cc/task/core/proto/base_options.proto:29-54]()
- [tensorflow_lite_support/cc/task/core/proto/external_file.proto:32-69]()

## Workflow Example

Below is an example of how these core components work together in a typical workflow:

```mermaid
flowchart TD
    A["Create BaseOptions\nwith model_file"] --> B["Call TaskAPIFactory.CreateFromBaseOptions()"]
    B --> C["TfLiteEngine loads model\nvia ExternalFileHandler"]
    C --> D["TfLiteEngine initializes\ninterpreter"]
    D --> E["Task-specific API instance\nis created and returned"]
    E --> F["User calls task methods\nfor inference"]
    F --> G["Results are returned\nto the user"]
```

*Diagram: Typical Workflow Using Core Architecture*

Sources:
- [tensorflow_lite_support/cc/task/core/task_api_factory.h:137-171]()
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc:217-241]()

## Cross-Platform Considerations

The Core Architecture is designed to work consistently across multiple platforms, with platform-specific adaptations handled in the platform layers. Key cross-platform features include:

1. **File Access Abstraction**: The ExternalFileHandler adapts to different OS file APIs.

2. **Memory Management**: Careful handling of memory allocation and mapping across platforms.

3. **Error Handling**: Consistent error reporting that translates to platform-specific patterns.

Sources:
- [tensorflow_lite_support/cc/task/core/external_file_handler.cc:131-347]()
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc:179-214]()

## Conclusion

The Core Architecture of TensorFlow Lite Support provides a solid foundation for building cross-platform ML task libraries. By abstracting away the complexities of model loading, interpreter management, and file handling, it allows task-specific implementations to focus on their domain-specific functionality.

For more details on how specific tasks build upon this core architecture, see the documentation for [Vision Tasks](#3), [Text Tasks](#4), and [Audio Tasks](#5).

---

# Page: TFLite Engine

# TFLite Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/core/BUILD](tensorflow_lite_support/cc/task/core/BUILD)
- [tensorflow_lite_support/cc/task/core/external_file_handler.cc](tensorflow_lite_support/cc/task/core/external_file_handler.cc)
- [tensorflow_lite_support/cc/task/core/external_file_handler.h](tensorflow_lite_support/cc/task/core/external_file_handler.h)
- [tensorflow_lite_support/cc/task/core/proto/external_file.proto](tensorflow_lite_support/cc/task/core/proto/external_file.proto)
- [tensorflow_lite_support/cc/task/core/task_api_factory.h](tensorflow_lite_support/cc/task/core/task_api_factory.h)
- [tensorflow_lite_support/cc/task/core/tflite_engine.cc](tensorflow_lite_support/cc/task/core/tflite_engine.cc)
- [tensorflow_lite_support/cc/task/core/tflite_engine.h](tensorflow_lite_support/cc/task/core/tflite_engine.h)

</details>



The TFLite Engine is the core component in the TensorFlow Lite Support library that handles model loading, initialization, and inference execution. It provides a unified interface for working with TensorFlow Lite models across different platforms and from various sources. This document covers the implementation and usage of the TFLite Engine component.

For information about the overall architecture, see [Core Architecture](#2). For details on task-specific implementations that use the TFLite Engine, see [Vision Tasks](#3), [Text Tasks](#4), and [Audio Tasks](#5).

## Overview

The TFLite Engine serves as the foundation for all task-specific APIs in the TensorFlow Lite Support library. It abstracts away the complexities of model loading from various sources and provides a consistent interface for model initialization and inference. It also handles error reporting and resource management.

```mermaid
graph TD
    subgraph "TFLite Engine"
        ModelLoading["Model Loading"]
        Interpreter["TFLite Interpreter Management"]
        ErrorReporting["Error Reporting"]
        MetadataExtraction["Metadata Extraction"]
    end
    
    subgraph "Input Sources"
        FlatBuffer["FlatBuffer Data"]
        FileSystem["File System"]
        FileDescriptor["File Descriptor"]
        ExternalFileProto["ExternalFile Proto"]
    end
    
    subgraph "Consumers"
        BaseTaskAPI["Base Task API"]
        TaskAPIFactory["Task API Factory"]
    end
    
    FlatBuffer --> ModelLoading
    FileSystem --> ModelLoading
    FileDescriptor --> ModelLoading
    ExternalFileProto --> ModelLoading
    
    ModelLoading --> Interpreter
    Interpreter --> BaseTaskAPI
    ErrorReporting --> BaseTaskAPI
    MetadataExtraction --> BaseTaskAPI
    
    BaseTaskAPI --> TaskAPIFactory
```

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:55-107](), [tensorflow_lite_support/cc/task/core/tflite_engine.cc:49-74]()

## Key Components

The TFLite Engine consists of several key components working together:

### TfLiteEngine Class

The main class that encapsulates all functionality for TFLite model handling. It manages the TensorFlow Lite model and interpreter lifecycle and provides methods for model loading and inference.

### ExternalFileHandler

A helper class that handles loading model files from various sources, including direct file content, file paths, or file descriptors. It takes care of memory mapping and resource management.

### ErrorReporter

A custom error reporting mechanism that captures and reports TensorFlow Lite errors in a standardized way.

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:57-225](), [tensorflow_lite_support/cc/task/core/external_file_handler.h:34-97]()

## Architecture

The TFLite Engine's architecture centers around the TfLiteEngine class that orchestrates model loading and inference execution:

```mermaid
classDiagram
    class TfLiteEngine {
        -Model* model_
        -InterpreterWrapper interpreter_
        -ModelMetadataExtractor* model_metadata_extractor_
        -OpResolver* resolver_
        -ExternalFileHandler* model_file_handler_
        -ErrorReporter error_reporter_
        +BuildModelFromFlatBuffer()
        +BuildModelFromFile()
        +BuildModelFromFileDescriptor()
        +BuildModelFromExternalFileProto()
        +InitInterpreter()
        +GetInputs()
        +GetOutputs()
        +Cancel()
    }
    
    class ExternalFileHandler {
        -ExternalFile external_file_
        -int owned_fd_
        -void* buffer_
        -int64_t buffer_size_
        +CreateFromExternalFile()
        +GetFileContent()
    }
    
    class ExternalFile {
        +string file_name
        +bytes file_content
        +FileDescriptorMeta file_descriptor_meta
    }
    
    TfLiteEngine --> ExternalFileHandler : uses
    ExternalFileHandler --> ExternalFile : references
```

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:57-225](), [tensorflow_lite_support/cc/task/core/external_file_handler.h:34-97](), [tensorflow_lite_support/cc/task/core/proto/external_file.proto:32-69]()

## Model Loading

The TFLite Engine supports loading models from various sources:

| Source Type | Method | Description |
|-------------|--------|-------------|
| FlatBuffer | `BuildModelFromFlatBuffer` | Loads a model from raw FlatBuffer data in memory |
| File Path | `BuildModelFromFile` | Loads a model from a file specified by path |
| File Descriptor | `BuildModelFromFileDescriptor` | Loads a model from a file descriptor (POSIX) |
| File Handle | `BuildModelFromFileHandle` | Loads a model from a file handle (Windows) |
| ExternalFile Proto | `BuildModelFromExternalFileProto` | Loads a model from an ExternalFile proto |

The model loading process follows these general steps:

1. Create an ExternalFileHandler to handle the file access
2. Load the model content into memory (if not already there)
3. Verify the model using TFLite Verifier
4. Build the TFLite FlatBufferModel
5. Extract model metadata

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.cc:107-241](), [tensorflow_lite_support/cc/task/core/external_file_handler.cc:105-348]()

## TFLite Interpreter Management

Once a model is loaded, the TFLite Engine initializes and manages the TFLite Interpreter:

```mermaid
sequenceDiagram
    participant Client
    participant TfLiteEngine
    participant InterpreterBuilder
    participant Interpreter
    
    Client->>TfLiteEngine: InitInterpreter(compute_settings)
    TfLiteEngine->>TfLiteEngine: Check if model is loaded
    TfLiteEngine->>InterpreterBuilder: Create builder with model and resolver
    TfLiteEngine->>InterpreterBuilder: Apply compute settings
    InterpreterBuilder->>Interpreter: Build interpreter
    Interpreter-->>TfLiteEngine: Return interpreter instance
    TfLiteEngine-->>Client: Return status
```

The `InitInterpreter` method supports:
- Configuring the number of threads for CPU execution
- Applying compute settings for accelerated execution (GPU, NNAPI, etc.)
- Error handling for unsupported operations

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.cc:243-311]()

## Inference and Tensor Access

After initialization, the TFLite Engine provides access to input and output tensors and handles inference execution:

| Method | Description |
|--------|-------------|
| `GetInputs()` | Returns a vector of all input tensors |
| `GetOutputs()` | Returns a vector of all output tensors |
| `GetInput(index)` | Returns a specific input tensor by index |
| `GetOutput(index)` | Returns a specific output tensor by index |
| `InputCount()` | Returns the number of input tensors |
| `OutputCount()` | Returns the number of output tensors |
| `Cancel()` | Cancels an ongoing inference operation |

The actual inference execution is performed by the TFLite Interpreter, which is accessible through the `interpreter()` method.

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.cc:78-98](), [tensorflow_lite_support/cc/task/core/tflite_engine.h:74-107]()

## Integration with Task API Framework

The TFLite Engine is used by the Task API Factory to create task-specific APIs:

```mermaid
graph TD
    subgraph "Task API Creation Flow"
        BaseOptions["BaseOptions"]
        TaskAPIFactory["TaskAPIFactory::CreateFromBaseOptions()"]
        TfLiteEngine["TfLiteEngine"]
        TaskAPI["Task-specific API"]
    end
    
    BaseOptions --> TaskAPIFactory
    TaskAPIFactory --> TfLiteEngine
    TfLiteEngine --> TaskAPI
    
    subgraph "Internal Flow"
        BuildModel["BuildModelFromExternalFileProto()"]
        InitInterpreter["InitInterpreter()"]
        CreateTaskAPI["Create TaskAPI instance"]
    end
    
    TfLiteEngine --> BuildModel
    BuildModel --> InitInterpreter
    InitInterpreter --> CreateTaskAPI
```

The `TaskAPIFactory` class provides factory methods to create instances of task-specific APIs using the TFLite Engine. These methods handle the model loading and interpreter initialization needed for the specific task.

Sources: [tensorflow_lite_support/cc/task/core/task_api_factory.h:42-199]()

## Error Handling

The TFLite Engine implements comprehensive error handling:

1. Uses a custom `ErrorReporter` to capture low-level TFLite errors
2. Returns descriptive `absl::Status` objects with error codes and messages
3. Includes payload information with `TfLiteSupportStatus` error codes for more specific error information
4. Provides detailed error messages for common issues:
   - Invalid FlatBuffer format
   - Unsupported operations
   - File not found
   - Permission denied
   - Memory mapping errors

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.cc:112-136](), [tensorflow_lite_support/cc/task/core/tflite_engine.cc:293-310]()

## Platform Support

The TFLite Engine is designed to work across multiple platforms:

- **Cross-platform code**: Core functionality works on Linux, macOS, Android, and iOS
- **Platform-specific adaptations**:
  - Windows-specific file handling using `HANDLE` and Windows APIs
  - POSIX file descriptor handling for Linux, macOS, and Android
  - Memory mapping considerations for different platforms

Sources: [tensorflow_lite_support/cc/task/core/tflite_engine.h:124-138](), [tensorflow_lite_support/cc/task/core/external_file_handler.cc:54-82](), [tensorflow_lite_support/cc/task/core/external_file_handler.cc:132-346]()

## Usage Example

To use the TFLite Engine directly:

1. Create a TfLiteEngine instance
2. Load a model using one of the BuildModel methods
3. Initialize the interpreter
4. Access input and output tensors
5. Run inference

However, in most cases, you'll use the TaskAPIFactory to create task-specific APIs, which will handle the TFLite Engine setup internally.

For more information on using specific task APIs, see:
- [Vision Tasks](#3)
- [Text Tasks](#4)
- [Audio Tasks](#5)

Sources: [tensorflow_lite_support/cc/task/core/task_api_factory.h:138-171]()

---

# Page: Processor System

# Processor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/processor/audio_preprocessor.cc](tensorflow_lite_support/cc/task/processor/audio_preprocessor.cc)
- [tensorflow_lite_support/cc/task/processor/audio_preprocessor.h](tensorflow_lite_support/cc/task/processor/audio_preprocessor.h)
- [tensorflow_lite_support/cc/task/processor/classification_postprocessor.cc](tensorflow_lite_support/cc/task/processor/classification_postprocessor.cc)
- [tensorflow_lite_support/cc/task/processor/classification_postprocessor.h](tensorflow_lite_support/cc/task/processor/classification_postprocessor.h)
- [tensorflow_lite_support/cc/task/processor/embedding_postprocessor.cc](tensorflow_lite_support/cc/task/processor/embedding_postprocessor.cc)
- [tensorflow_lite_support/cc/task/processor/embedding_postprocessor.h](tensorflow_lite_support/cc/task/processor/embedding_postprocessor.h)
- [tensorflow_lite_support/cc/task/processor/image_preprocessor.cc](tensorflow_lite_support/cc/task/processor/image_preprocessor.cc)
- [tensorflow_lite_support/cc/task/processor/image_preprocessor.h](tensorflow_lite_support/cc/task/processor/image_preprocessor.h)
- [tensorflow_lite_support/cc/task/processor/processor.cc](tensorflow_lite_support/cc/task/processor/processor.cc)
- [tensorflow_lite_support/cc/task/processor/processor.h](tensorflow_lite_support/cc/task/processor/processor.h)
- [tensorflow_lite_support/cc/test/task/processor/BUILD](tensorflow_lite_support/cc/test/task/processor/BUILD)
- [tensorflow_lite_support/cc/test/task/processor/image_preprocessor_test.cc](tensorflow_lite_support/cc/test/task/processor/image_preprocessor_test.cc)
- [tensorflow_lite_support/cc/test/testdata/task/vision/dilated_conv.tflite](tensorflow_lite_support/cc/test/testdata/task/vision/dilated_conv.tflite)

</details>



The Processor System is a core architectural component in TensorFlow Lite Support that handles preprocessing and postprocessing operations for machine learning models. It provides a standardized pipeline for transforming raw input data (images, audio, text) into the tensor format required by TensorFlow Lite models, and for converting raw output tensors back into structured, meaningful results.

## System Overview

The Processor System sits between the application's raw data and the TensorFlow Lite Engine. It eliminates the need for developers to implement common data transformation operations themselves, ensuring consistent handling across different platforms and modalities.

```mermaid
graph TD
    subgraph "Input Data"
        I1["FrameBuffer (Images)"]
        I2["AudioBuffer (Audio)"]
        I3["Text Input (Text)"]
    end
    
    subgraph "Processor System"
        direction LR
        P1["Preprocessors"]
        P2["Postprocessors"]
    end
    
    subgraph "TFLite Engine"
        M1["TensorFlow Lite Model"]
    end
    
    subgraph "Results"
        R1["Classifications"]
        R2["Detections"]
        R3["Embeddings"]
        R4["Segmentations"]
    end
    
    I1 --> P1
    I2 --> P1
    I3 --> P1
    
    P1 --> M1
    M1 --> P2
    
    P2 --> R1
    P2 --> R2
    P2 --> R3
    P2 --> R4
```

Sources: [tensorflow_lite_support/cc/task/processor/processor.h:15-110](), [tensorflow_lite_support/cc/task/processor/image_preprocessor.h:16-39](), [tensorflow_lite_support/cc/task/processor/classification_postprocessor.h:16-48]()

## Base Processor Architecture

The Processor System is organized around a class hierarchy with the abstract `Processor` class at its root. The system specializes into two main categories: Preprocessors and Postprocessors.

```mermaid
classDiagram
    class Processor {
        <<abstract>>
        #engine_: TfLiteEngine*
        #tensor_indices_: vector~int~
        +SanityCheck(num_expected_tensors, requires_metadata)
        #GetTensor(i): TfLiteTensor*
        #GetTensorMetadata(i): const TensorMetadata*
    }
    
    class Preprocessor {
        <<abstract>>
        #GetTensor(i): TfLiteTensor*
        #GetTensorMetadata(i): const TensorMetadata*
    }
    
    class Postprocessor {
        <<abstract>>
        #GetTensor(i): TfLiteTensor*
        #GetTensorMetadata(i): const TensorMetadata*
    }
    
    Processor <|-- Preprocessor
    Processor <|-- Postprocessor
    
    Preprocessor <|-- ImagePreprocessor
    Preprocessor <|-- AudioPreprocessor
    
    Postprocessor <|-- ClassificationPostprocessor
    Postprocessor <|-- EmbeddingPostprocessor
```

Sources: [tensorflow_lite_support/cc/task/processor/processor.h:33-194]()

### Processor Base Class

The `Processor` base class provides common functionality for handling TensorFlow Lite tensors and model metadata:

```
Processor
├── Owns reference to TfLiteEngine
├── Manages tensor indices (which input/output tensors to process)
├── Provides SanityCheck() to validate tensors and metadata
└── Provides GetTensor() and GetTensorMetadata() for subclasses
```

Key aspects of the `Processor` class:

- It's an abstract base class that cannot be instantiated directly
- Provides factory methods for creating specialized processors
- Contains a reference to the `TfLiteEngine` that handles the actual model
- Maintains a list of tensor indices that the processor will work with
- Includes utility methods for accessing tensors and metadata

Sources: [tensorflow_lite_support/cc/task/processor/processor.h:35-110](), [tensorflow_lite_support/cc/task/processor/processor.cc:27-59]()

## Preprocessors

Preprocessors transform input data from its original format into the tensor format required by the TensorFlow Lite model. They handle operations such as resizing, normalization, and color space conversion.

### Image Preprocessor

The `ImagePreprocessor` is responsible for preparing image data for model inference:

```mermaid
graph TD
    Input["FrameBuffer Input"] --> Check["Check if preprocessing needed"]
    Check -->|"Yes"| Process["Apply Preprocessing:
    - Resize
    - Format Conversion
    - Orientation Adjustment"]
    Check -->|"No"| Skip["Skip Preprocessing"]
    Process --> Normalize["Normalize values (if required)"]
    Skip --> Populate["Populate Tensor"]
    Normalize --> Populate
    Populate --> Done["Ready for Inference"]

    subgraph "ImagePreprocessor::Preprocess Method"
        Check
        Process
        Skip
        Normalize
        Populate
    end
```

Key features:

- Supports various input formats (RGB, RGBA, NV12, NV21, YV12, YV21)
- Automatic resizing to match model input dimensions
- Automatic format conversion to RGB (currently the only supported output format)
- Handles image orientation correction
- Supports region-of-interest (ROI) cropping
- Automatic normalization for float tensors
- Support for dynamic input shapes

Sources: [tensorflow_lite_support/cc/task/processor/image_preprocessor.h:30-97](), [tensorflow_lite_support/cc/task/processor/image_preprocessor.cc:36-226]()

### Audio Preprocessor

The `AudioPreprocessor` prepares audio data for model inference:

- Validates that input audio format matches the model's expected format
- Ensures channel count and sample rate match the model requirements
- Verifies buffer size is compatible with the expected input dimensions
- Populates the input tensor with audio samples

Sources: [tensorflow_lite_support/cc/task/processor/audio_preprocessor.h:30-73](), [tensorflow_lite_support/cc/task/processor/audio_preprocessor.cc:73-162]()

## Postprocessors

Postprocessors convert model output tensors into structured, semantically meaningful data that applications can use. They handle operations such as mapping class indices to labels, applying thresholds, and formatting results.

### Classification Postprocessor

The `ClassificationPostprocessor` handles outputs from classification models:

```mermaid
graph TD
    Output["Raw Output Tensor"] --> ExtractScores["Extract Scores"]
    ExtractScores --> Calibrate["Apply Score Calibration (if enabled)"]
    Calibrate --> Filter["Filter Results:
    - Apply Score Threshold
    - Apply Top-K Filtering
    - Apply Class Allowlist/Denylist"]
    Filter --> MapLabels["Map Indices to Labels"]
    MapLabels --> Results["Classification Results"]

    subgraph "ClassificationPostprocessor::Postprocess Method"
        ExtractScores
        Calibrate
        Filter
        MapLabels
    end
```

Key features:

- Converts raw scores to class probabilities
- Maps class indices to human-readable labels using model metadata
- Handles both display names and class names
- Supports filtering by score threshold
- Supports top-K results filtering
- Supports class name allowlists/denylists
- Optional score calibration for better confidence values

Sources: [tensorflow_lite_support/cc/task/processor/classification_postprocessor.h:36-225](), [tensorflow_lite_support/cc/task/processor/classification_postprocessor.cc:42-216]()

### Embedding Postprocessor

The `EmbeddingPostprocessor` processes embedding vectors from models that generate semantic representations:

- Extracts embedding vectors from output tensors
- Supports both float32 and uint8 tensor types
- Optional L2 normalization for unit-length vectors
- Optional quantization for compact storage
- Provides utility for cosine similarity calculation between embeddings

Sources: [tensorflow_lite_support/cc/task/processor/embedding_postprocessor.h:34-211](), [tensorflow_lite_support/cc/task/processor/embedding_postprocessor.cc:23-86]()

## Processing Pipeline Integration

The Processor System integrates with the other components of TensorFlow Lite Support to provide a complete processing pipeline for machine learning tasks.

```mermaid
graph LR
    subgraph "Input Handling"
        FB["FrameBuffer"]
        AB["AudioBuffer"]
        TI["Text Input"]
    end
    
    subgraph "Processor System"
        IPrep["ImagePreprocessor"]
        APrep["AudioPreprocessor"]
        TPrep["Text Preprocessor"]
        
        CPost["ClassificationPostprocessor"]
        EPost["EmbeddingPostprocessor"]
    end
    
    subgraph "TFLite Engine"
        Engine["TfLiteEngine"]
    end
    
    subgraph "Task-Specific APIs"
        IC["ImageClassifier"]
        OD["ObjectDetector"]
        AC["AudioClassifier"]
        TE["TextEmbedder"]
    end
    
    FB --> IPrep
    AB --> APrep
    TI --> TPrep
    
    IPrep --> Engine
    APrep --> Engine
    TPrep --> Engine
    
    Engine --> CPost
    Engine --> EPost
    
    IPrep --> IC
    CPost --> IC
    
    IPrep --> OD
    CPost --> OD
    
    APrep --> AC
    CPost --> AC
    
    TPrep --> TE
    EPost --> TE
```

Sources: [tensorflow_lite_support/cc/task/processor/processor.h:112-194]()

## Usage Pattern

The typical usage pattern for processors in the TensorFlow Lite Support library follows these steps:

1. Create a processor using its static `Create()` method
2. For preprocessors, call the `Preprocess()` method with your input data
3. Run inference using the TFLite Engine
4. For postprocessors, call the `Postprocess()` method to transform the output

Example flow for image classification:

```
1. Create ImagePreprocessor
   └── Connects to input tensor[0] of the model
   
2. Create ClassificationPostprocessor
   └── Connects to output tensor[0] of the model
   
3. Call imagePreprocessor.Preprocess(frameBuffer)
   └── Populates input tensor with processed image data
   
4. Run model inference via TfLiteEngine
   └── Model processes the input and produces output tensors
   
5. Call classificationPostprocessor.Postprocess(results)
   └── Fills results with structured classification data
```

This modular design allows reusing preprocessing and postprocessing components across different tasks and platforms.

Sources: [tensorflow_lite_support/cc/task/processor/image_preprocessor.h:60-72](), [tensorflow_lite_support/cc/task/processor/classification_postprocessor.h:58-59](), [tensorflow_lite_support/cc/test/task/processor/image_preprocessor_test.cc:55-69]()

## Memory Management and Performance Considerations

The Processor System is designed to minimize unnecessary memory operations:

- Preprocessors will skip processing when possible (e.g., when the input already matches the required format)
- Image preprocessing supports in-place operations to avoid unnecessary copies
- Support for dynamic input shapes can adapt to input dimensions without resizing

Sources: [tensorflow_lite_support/cc/task/processor/image_preprocessor.cc:51-69](), [tensorflow_lite_support/cc/task/processor/image_preprocessor.cc:97-148]()

## Related Pages

- For details on how models are loaded and executed, see [TFLite Engine](#2.1)
- For information about configuring task behavior, see [Options & Configuration](#2.3)
- For task-specific implementations, see [Vision Tasks](#3), [Text Tasks](#4), and [Audio Tasks](#5)

---

# Page: Options & Configuration

# Options & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/audio/proto/BUILD](tensorflow_lite_support/cc/task/audio/proto/BUILD)
- [tensorflow_lite_support/cc/task/core/proto/BUILD](tensorflow_lite_support/cc/task/core/proto/BUILD)
- [tensorflow_lite_support/cc/task/core/proto/base_options.proto](tensorflow_lite_support/cc/task/core/proto/base_options.proto)
- [tensorflow_lite_support/cc/task/core/proto/base_options_proto_inc.h](tensorflow_lite_support/cc/task/core/proto/base_options_proto_inc.h)
- [tensorflow_lite_support/cc/task/text/proto/BUILD](tensorflow_lite_support/cc/task/text/proto/BUILD)
- [tensorflow_lite_support/cc/task/vision/proto/BUILD](tensorflow_lite_support/cc/task/vision/proto/BUILD)
- [tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m)
- [tensorflow_lite_support/python/task/core/proto/BUILD](tensorflow_lite_support/python/task/core/proto/BUILD)
- [tensorflow_lite_support/scann_ondevice/proto/BUILD](tensorflow_lite_support/scann_ondevice/proto/BUILD)

</details>



This page documents the options and configuration system used across TensorFlow Lite Support task libraries. It explains how task behavior is configured consistently across all supported platforms (C++, Python, Java/Android, iOS), what common options are available, and how to properly configure task-specific settings.

For information about platform-specific implementation details, see [Platform Support](#6).

## Options System Overview

TensorFlow Lite Support uses a hierarchical options system where all tasks share common base options while adding task-specific parameters. This design enables a consistent configuration API across all platforms while accommodating specialized needs of different ML tasks.

```mermaid
graph TD
    BaseOptions["BaseOptions"] --> VisionOptions["Vision Task Options"]
    BaseOptions --> TextOptions["Text Task Options"]
    BaseOptions --> AudioOptions["Audio Task Options"]
    
    VisionOptions --> ImageClassifierOptions["ImageClassifierOptions"]
    VisionOptions --> ObjectDetectorOptions["ObjectDetectorOptions"]
    VisionOptions --> ImageSegmenterOptions["ImageSegmenterOptions"]
    VisionOptions --> ImageEmbedderOptions["ImageEmbedderOptions"]
    
    TextOptions --> NLClassifierOptions["NLClassifierOptions"]
    TextOptions --> BertNLClassifierOptions["BertNLClassifierOptions"]
    TextOptions --> TextEmbedderOptions["TextEmbedderOptions"]
    
    AudioOptions --> AudioClassifierOptions["AudioClassifierOptions"]
    AudioOptions --> AudioEmbedderOptions["AudioEmbedderOptions"]
    
    classDef baseStyle fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef taskStyle fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class BaseOptions baseStyle;
    class VisionOptions,TextOptions,AudioOptions,ImageClassifierOptions,ObjectDetectorOptions,ImageSegmenterOptions,ImageEmbedderOptions,NLClassifierOptions,BertNLClassifierOptions,TextEmbedderOptions,AudioClassifierOptions,AudioEmbedderOptions taskStyle;
```

Sources:
- [tensorflow_lite_support/cc/task/core/proto/BUILD:15-74]()
- [tensorflow_lite_support/cc/task/vision/proto/BUILD:65-201]()
- [tensorflow_lite_support/cc/task/text/proto/BUILD:10-56]()
- [tensorflow_lite_support/cc/task/audio/proto/BUILD:12-55]()

## BaseOptions

BaseOptions are the foundation of the configuration system and are shared across all tasks regardless of modality (vision, text, audio). They're defined in Protocol Buffers to ensure consistent serialization across languages and platforms.

```mermaid
classDiagram
    class BaseOptions {
        +ExternalFile model_file
        +ComputeSettings compute_settings
    }
    
    class ExternalFile {
        +string file_content
        +string file_name
        +string file_descriptor_meta
    }
    
    class ComputeSettings {
        +PreferenceSettings preference
        +TFLiteSettings tflite_settings
    }
    
    BaseOptions *-- ExternalFile: contains
    BaseOptions *-- ComputeSettings: contains
```

The BaseOptions provides two fundamental configuration points:

1. **Model File** - Specifies how to load the TensorFlow Lite model:
   - File path
   - In-memory file content
   - File descriptor
   
2. **Compute Settings** - Controls model execution acceleration:
   - Delegate selection (NONE, NNAPI, GPU, HEXAGON, XNNPACK, etc.)
   - Delegate-specific parameters
   - Execution preference (latency vs accuracy)

Here's an example of BaseOptions in protobuf format:

```
message BaseOptions {
  optional ExternalFile model_file = 1;
  optional ComputeSettings compute_settings = 2;
}
```

Sources:
- [tensorflow_lite_support/cc/task/core/proto/base_options.proto:29-54]()
- [tensorflow_lite_support/cc/task/core/proto/BUILD:40-74]()

## Task-Specific Options

Each ML task type offers specialized configuration through task-specific options that build on the BaseOptions.

### Vision Task Options

Vision tasks share common configuration needs for handling image input and classification results:

| Task | Key Configuration Options |
|------|---------------------------|
| **ImageClassifier** | Display name locales, score threshold, max results, classification target (e.g., WHOLE_IMAGE) |
| **ObjectDetector** | Score threshold, max results, category allowlist/denylist |
| **ImageSegmenter** | Output type (category mask vs confidence masks), display names |
| **ImageEmbedder** | Quantization parameters, L2 normalization |

Example of ObjectDetectorOptions structure:
```
message ObjectDetectorOptions {
  optional BaseOptions base_options = 1;
  optional float score_threshold = 2;
  optional int32 max_results = 3;
  repeated string category_allowlist = 4;
  repeated string category_denylist = 5;
}
```

Sources:
- [tensorflow_lite_support/cc/task/vision/proto/BUILD:65-105]()
- [tensorflow_lite_support/cc/task/vision/proto/BUILD:143-180]()
- [tensorflow_lite_support/cc/task/vision/proto/BUILD:216-241]()
- [tensorflow_lite_support/cc/task/vision/proto/BUILD:270-304]()

### Text Task Options

Text tasks provide options tailored to natural language processing:

| Task | Key Configuration Options |
|------|---------------------------|
| **NLClassifier** | Category allowlist/denylist, score threshold, max results |
| **BertNLClassifier** | Category allowlist/denylist, additional BERT-specific settings |
| **TextEmbedder** | Quantization parameters, L2 normalization |

Sources:
- [tensorflow_lite_support/cc/task/text/proto/BUILD:10-31]()
- [tensorflow_lite_support/cc/task/text/proto/BUILD:34-55]()
- [tensorflow_lite_support/cc/task/text/proto/BUILD:108-130]()

### Audio Task Options

Audio tasks have specialized configuration for handling audio input:

| Task | Key Configuration Options |
|------|---------------------------|
| **AudioClassifier** | Score threshold, max results, category allowlist/denylist |
| **AudioEmbedder** | Quantization parameters, L2 normalization |

Sources:
- [tensorflow_lite_support/cc/task/audio/proto/BUILD:12-25]()
- [tensorflow_lite_support/cc/task/audio/proto/BUILD:44-55]()

## Cross-Platform Implementation

The options system is implemented across platforms using a Protocol Buffer foundation with language-specific adaptations.

```mermaid
graph TD
    Proto["Protocol Buffer Definitions"]
    CPP["C++ Options Classes"]
    CAPI["C API Options Structs"]
    Python["Python Options Classes"]
    Java["Java Options Classes"]
    Swift["Swift/Objective-C Options Classes"]
    
    Proto --> CPP
    CPP --> CAPI
    Proto --> Python
    Proto --> Java
    CAPI --> Swift
    
    subgraph "Data Flow Example"
        User["User Code"] --> |"1. Creates options"| Options["Platform Options"]
        Options --> |"2. Converted to C++ options"| CPPInternal["Internal C++ Options"]
        CPPInternal --> |"3. Configure task"| Task["ML Task"]
    end
```

### C++ Implementation

In C++, options are defined as Protocol Buffer messages with corresponding .proto files. The BaseOptions and task-specific options are composed together to form the complete configuration.

### iOS Implementation 

On iOS, options are represented as Objective-C classes with Swift-friendly annotations. Helper categories (like `TFLClassificationOptions+Helpers`) provide conversion between Objective-C options and the C API structs.

For example, `TFLClassificationOptions+Helpers` provides:
- `copyToCOptions:error:` - Converts Objective-C options to C struct
- `deleteAllocatedMemoryOfClassificationOptions:` - Proper memory cleanup

Sources:
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.h:20-26]()

## Common Configuration Patterns

Across all platforms, tasks follow consistent configuration patterns:

1. **Creation-time Configuration**: Most options are set when creating the task instance
2. **Immutable Options**: Options generally cannot be changed after task creation
3. **Builder Pattern**: Many platforms use a builder pattern for constructing options

Example configuration flow:

```
1. Create platform-specific options
2. Set model file and compute settings in BaseOptions
3. Set task-specific options (score threshold, etc.)
4. Create task with options
5. Use task for inference
```

## Result Configuration

Beyond task creation options, the configuration system also controls how results are structured. For example:

- **ClassificationOptions** - Control how many classification results are returned and their score threshold
- **SegmentationOptions** - Determine whether to output category masks or confidence masks

Result classes like `TFLSegmentationResult` reflect the output configuration options:

```objc
@interface TFLSegmentation : NSObject
// Mutually exclusive properties based on configuration
@property(nonatomic, nullable, readonly) NSArray<TFLConfidenceMask *> *confidenceMasks;
@property(nonatomic, nullable, readonly) TFLCategoryMask *categoryMask;
@property(nonatomic, readonly) NSArray<TFLColoredLabel *> *coloredLabels;
@end
```

Sources:
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h:142-200]()
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m:96-121]()

## Best Practices

When working with the options system:

1. **Set BaseOptions First**: Always configure the model file and compute settings
2. **Use Platform-Idiomatic Patterns**: Each platform has specific patterns (e.g., builders in Java)
3. **Consider Defaults**: Many task-specific options have reasonable defaults
4. **Understand Immutability**: Most tasks don't allow changing options after creation
5. **Match Options to Models**: Ensure options are compatible with your specific model metadata

Different tasks have different required and optional configuration parameters. Refer to the task-specific documentation for details on necessary options.

---

# Page: Vision Tasks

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

# Page: Image Classification

# Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/c/task/processor/BUILD](tensorflow_lite_support/c/task/processor/BUILD)
- [tensorflow_lite_support/c/task/processor/bounding_box.h](tensorflow_lite_support/c/task/processor/bounding_box.h)
- [tensorflow_lite_support/c/task/processor/classification_options.h](tensorflow_lite_support/c/task/processor/classification_options.h)
- [tensorflow_lite_support/c/task/processor/classification_result.cc](tensorflow_lite_support/c/task/processor/classification_result.cc)
- [tensorflow_lite_support/c/task/processor/classification_result.h](tensorflow_lite_support/c/task/processor/classification_result.h)
- [tensorflow_lite_support/c/task/vision/BUILD](tensorflow_lite_support/c/task/vision/BUILD)
- [tensorflow_lite_support/c/task/vision/core/BUILD](tensorflow_lite_support/c/task/vision/core/BUILD)
- [tensorflow_lite_support/c/task/vision/core/frame_buffer.h](tensorflow_lite_support/c/task/vision/core/frame_buffer.h)
- [tensorflow_lite_support/c/task/vision/image_classifier.cc](tensorflow_lite_support/c/task/vision/image_classifier.cc)
- [tensorflow_lite_support/c/task/vision/image_classifier.h](tensorflow_lite_support/c/task/vision/image_classifier.h)
- [tensorflow_lite_support/c/task/vision/utils/BUILD](tensorflow_lite_support/c/task/vision/utils/BUILD)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h)
- [tensorflow_lite_support/c/test/task/vision/BUILD](tensorflow_lite_support/c/test/task/vision/BUILD)
- [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc](tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc)
- [tensorflow_lite_support/ios/sources/TFLCommonUtils.h](tensorflow_lite_support/ios/sources/TFLCommonUtils.h)
- [tensorflow_lite_support/ios/sources/TFLCommonUtils.m](tensorflow_lite_support/ios/sources/TFLCommonUtils.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m)
- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



This page documents the Image Classification system in the TensorFlow Lite Support repository. Image Classification is a vision task that categorizes what appears in an image, providing class labels and confidence scores. This task is implemented across multiple platforms (C++, C, Python, iOS, Android) with a common architecture.

For related vision tasks, see [Object Detection](#3.2) for detecting and localizing objects with bounding boxes, or [Image Segmentation](#3.3) for pixel-level classification.

## Architecture

The Image Classification task follows a layered architecture that prioritizes performance, cross-platform capability, and ABI stability:

```mermaid
graph TD
    subgraph "Core C++ Implementation"
        CPP_IC["ImageClassifier (C++)"]
        FB["FrameBuffer"]
        PP["Preprocessor"]
        Model["TFLite Model"]
        PO["Postprocessor"]
    end
    
    subgraph "C API Layer (ABI Stability)"
        C_IC["TfLiteImageClassifier"]
        C_OPT["TfLiteImageClassifierOptions"]
        C_RESULT["TfLiteClassificationResult"]
    end
    
    subgraph "Platform APIs"
        PY_IC["Python ImageClassifier"]
        iOS_IC["iOS TFLImageClassifier"]
        JNI_IC["Java/Android ImageClassifier"]
    end
    
    CPP_IC --> C_IC
    FB --> CPP_IC
    PP --> CPP_IC
    Model --> CPP_IC
    PO --> CPP_IC
    
    C_IC --> PY_IC
    C_IC --> iOS_IC
    C_IC --> JNI_IC
    
    C_OPT --> C_IC
    C_IC --> C_RESULT
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h](), [tensorflow_lite_support/python/task/vision/image_classifier.py]()

The core C++ implementation handles model loading, inference, and result processing. The C API layer provides a stable ABI for platform-specific wrappers. Each platform (Python, iOS, Java/Android) implements a native API for its respective environment.

## Classification Process Flow

The image classification process follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant IC as "ImageClassifier"
    participant FB as "FrameBuffer"
    participant Model as "TFLite Model"
    
    App->>IC: Create with model and options
    App->>FB: Load image into FrameBuffer
    App->>IC: classify(frameBuffer)
    IC->>IC: Preprocess image
    IC->>Model: Run inference
    Model-->>IC: Raw output tensors
    IC->>IC: Postprocess results
    IC-->>App: ClassificationResult
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:177-218](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:107-161](), [tensorflow_lite_support/python/task/vision/image_classifier.py:95-123]()

## Key Components

### Image Classifier Options

The Image Classifier is configured through options objects that control model loading and classification behavior:

#### Base Options
- Model file path or content
- Compute settings (threads, accelerators)

#### Classification Options
- Label allowlist/denylist for filtering categories
- Score threshold for confidence filtering
- Maximum number of results to return
- Display names locale for internationalization

```mermaid
graph TD
    subgraph "ImageClassifierOptions"
        BO["BaseOptions"]
        CO["ClassificationOptions"]
    end
    
    subgraph "BaseOptions"
        MF["ModelFile"]
        CS["ComputeSettings"]
    end
    
    subgraph "ClassificationOptions"
        LA["LabelAllowlist"]
        LD["LabelDenylist"]
        ST["ScoreThreshold"]
        MR["MaxResults"]
        DN["DisplayNamesLocale"]
    end
    
    BO --> MF
    BO --> CS
    CO --> LA
    CO --> LD
    CO --> ST
    CO --> MR
    CO --> DN
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h:98-101](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:30-41](), [tensorflow_lite_support/python/task/vision/image_classifier.py:32-45]()

### Classification Results Structure

The results from classification are organized in a hierarchical structure:

```mermaid
graph TD
    subgraph "Classification Result Structure"
        CR["ClassificationResult"]
        CL["Classifications[]"]
        CAT["Categories[]"]
    end
    
    CR --> CL
    CL --> CAT
    
    subgraph "Category Details"
        IDX["Index"]
        LBL["Label"]
        SCR["Score"]
        DISP["DisplayName"]
    end
    
    CAT --> IDX
    CAT --> LBL
    CAT --> SCR
    CAT --> DISP
```

- **ClassificationResult**: Contains results for all model heads
- **Classifications**: Results for a single model head
- **Categories**: Individual class predictions with scores

Sources: [tensorflow_lite_support/c/task/processor/classification_result.h:48-59](), [tensorflow_lite_support/c/task/vision/image_classifier.cc:134-174]()

## Platform-Specific Implementations

### C API

The C API provides a stable ABI boundary:

- `TfLiteImageClassifierOptionsCreate()`: Creates default options
- `TfLiteImageClassifierFromOptions()`: Creates a classifier instance
- `TfLiteImageClassifierClassify()`: Performs classification on an image
- `TfLiteImageClassifierClassifyWithRoi()`: Classifies a region of interest

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:101-229](), [tensorflow_lite_support/c/task/vision/image_classifier.h:97-205]()

### Python API

The Python implementation provides a Pythonic interface:

- `ImageClassifier.create_from_file()`: Creates a classifier from a model file
- `ImageClassifier.create_from_options()`: Creates a classifier with custom options
- `classify()`: Performs classification on a TensorImage

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:48-127]()

### iOS API

The iOS API provides Objective-C/Swift interfaces:

- `TFLImageClassifierOptions`: Configuration options for the classifier
- `TFLImageClassifier.imageClassifierWithOptions()`: Creates a classifier
- `classifyWithGMLImage:`: Classifies an entire image
- `classifyWithGMLImage:regionOfInterest:`: Classifies a specific region

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:27-129](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:30-161]()

## Creating an Image Classifier

The process for creating an image classifier is similar across platforms:

1. Create options for the classifier
2. Set the model path or model content
3. Configure classification options (thresholds, filters, etc.)
4. Initialize the classifier with these options

```mermaid
graph TD
    subgraph "Create ImageClassifier Process"
        OPT["Create Options"]
        MDL["Set Model Path"]
        CFG["Configure Settings"]
        CRT["Create Classifier"]
    end
    
    OPT --> MDL
    MDL --> CFG
    CFG --> CRT
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier_test.cc:95-105](), [tensorflow_lite_support/python/task/vision/image_classifier_test.py:88-91](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:66-104]()

## Performing Classification

The classification process is straightforward across all platforms:

1. Load an image into the appropriate format (TensorImage, GMLImage, FrameBuffer)
2. Call the classify method, optionally with a region of interest
3. Process the returned classification results

For region-based classification, you can specify a bounding box to focus on a specific area:

```mermaid
graph TD
    subgraph "Full Image"
        IMG["Input Image"]
        BB["Bounding Box Region"]
    end
    
    subgraph "Classification"
        CLS["Classifier"]
        RES["Results"]
    end
    
    IMG --> CLS
    BB --> CLS
    CLS --> RES
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:177-217](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:107-161](), [tensorflow_lite_support/python/task/vision/image_classifier_test.py:147-162]()

## Working with Classification Results

Classification results contain hierarchical data:

| Level | Description | Key Properties |
|-------|-------------|----------------|
| ClassificationResult | Top-level container | Contains multiple Classifications (one per model head) |
| Classifications | Results for one model head | head_index, head_name, categories |
| Category | Individual classification | index, label, score, display_name |

Results are typically sorted by decreasing confidence score. You can use options to:

- Limit the number of results with `max_results`
- Filter by confidence with `score_threshold`
- Include only certain classes with `label_allowlist`
- Exclude certain classes with `label_denylist`

Sources: [tensorflow_lite_support/c/task/processor/classification_result.h:26-59](), [tensorflow_lite_support/python/task/vision/image_classifier_test.py:204-226](), [tensorflow_lite_support/python/task/vision/image_classifier_test.py:246-263]()

## Cross-Platform Consistency

The Image Classification API maintains consistent behavior across platforms, with platform-specific adaptations for idiomatic usage. All implementations share:

1. Same configuration options structure
2. Same classification result structure
3. Similar creation and classification methods
4. Consistent error handling patterns

A TensorFlow Lite model trained for image classification will work identically across all platforms using this API.

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m](), [tensorflow_lite_support/python/task/vision/image_classifier.py]()

## Advanced Features

### Multi-Head Models

For models with multiple classification heads, the API supports accessing results from each head separately:

```mermaid
graph TD
    subgraph "Multi-Head Model"
        IMG["Input Image"] --> MDL["Model"]
        MDL --> H1["Head 1"]
        MDL --> H2["Head 2"]
        H1 --> C1["Classifications[0]"]
        H2 --> C2["Classifications[1]"]
    end
```

Sources: [tensorflow_lite_support/c/task/processor/classification_result.h:48-59]()

### Region of Interest Classification

For classifying specific regions within an image, you can use the ROI-specific methods:

- C API: `TfLiteImageClassifierClassifyWithRoi()`
- iOS: `classifyWithGMLImage:regionOfInterest:`
- Python: `classify(image, bounding_box)`

This is useful for focusing classification on specific objects within a larger scene.

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:177-217](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:114-125](), [tensorflow_lite_support/python/task/vision/image_classifier.py:95-123]()

### Label Filtering

You can filter classification results using allowlists (include only these labels) or denylists (exclude these labels):

```mermaid
graph LR
    RES["All Results"] --> FILT["Filter"]
    AL["Allowlist"] --> FILT
    DL["Denylist"] --> FILT
    FILT --> OUT["Filtered Results"]
```

Note that allowlists and denylists are mutually exclusive options and cannot be used together.

Sources: [tensorflow_lite_support/c/task/vision/image_classifier_test.cc:127-157](), [tensorflow_lite_support/python/task/vision/image_classifier_test.py:227-277]()

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/core/base_task_api.h](tensorflow_lite_support/cc/task/core/base_task_api.h)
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
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java)
- [tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc](tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/BUILD](tensorflow_lite_support/java/src/native/task/vision/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD](tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc](tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/detector/BUILD](tensorflow_lite_support/java/src/native/task/vision/detector/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc](tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.h](tensorflow_lite_support/java/src/native/task/vision/jni_utils.h)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD](tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc](tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc)
- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



This page documents the Object Detection task API within the TensorFlow Lite Support library. The API allows developers to easily integrate object detection capabilities into their applications across multiple platforms (C++, Java/Android, Python, and iOS). Object detection identifies and locates objects within an image by providing bounding boxes, class labels, and confidence scores.

For related visual understanding tasks, see:
- Image Classification [Image Classification](#3.1)
- Image Segmentation [Image Segmentation](#3.3)
- Image Embedding & Searching [Image Embedding & Searching](#3.4)

## Overview

Object detection in the TFLite Support library follows a consistent architecture across different platforms, with a common C++ implementation and platform-specific wrappers. The API handles the complexity of loading and running TensorFlow Lite models, pre-processing images, and post-processing the model outputs to return developer-friendly results.

```mermaid
graph TD
    subgraph "Object Detection Flow"
        Input["Input Image"]
        Preprocessing["Preprocessing
        • Image formatting
        • Normalization"]
        TFLite["TFLite Model
        • Object detection model
        • Returns raw outputs"]
        Postprocessing["Postprocessing
        • Box conversion
        • Score thresholding
        • Label mapping"]
        Output["Detection Results
        • Bounding boxes
        • Classes
        • Confidence scores"]
        
        Input --> Preprocessing
        Preprocessing --> TFLite
        TFLite --> Postprocessing
        Postprocessing --> Output
    end
```

Sources: 
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/cc/task/vision/object_detector.cc](tensorflow_lite_support/cc/task/vision/object_detector.cc)

## Model Requirements

The Object Detector has specific requirements for the TensorFlow Lite model structure:

1. **Input**: A single image input tensor with format:
   - Shape: `[1, height, width, 3]` (batch size of 1, RGB channels)
   - Type: `uint8` or `float32` (with metadata for normalization if float)

2. **Outputs**: Four tensors representing:
   - Locations tensor (float32): Shape `[1, num_results, 4]`, with each inner array representing bounding boxes in the form `[top, left, right, bottom]`
   - Classes tensor (float32): Shape `[1, num_results]`, with each value representing a class index
   - Scores tensor (float32): Shape `[1, num_results]`, containing confidence scores
   - Number of detections tensor (float32): Single value of shape `[1]` indicating actual number of detected objects

3. **Metadata**: The model should include TFLite Model Metadata with:
   - Appropriate bounding box properties in the metadata, specifying `BOUNDARIES` type and `RATIO` coordinate type
   - Optional label maps for converting class indices to human-readable labels

```mermaid
graph LR
    subgraph "Object Detection Model Architecture"
        Input["Input Tensor
        [1, height, width, 3]"]
        Model["Object Detection Model"]
        Loc["Locations Tensor
        [1, num_results, 4]"]
        Class["Classes Tensor
        [1, num_results]"]
        Score["Scores Tensor
        [1, num_results]"]
        Count["Detection Count Tensor
        [1]"]
        
        Input --> Model
        Model --> Loc
        Model --> Class
        Model --> Score
        Model --> Count
    end
```

Sources:
- [tensorflow_lite_support/cc/task/vision/object_detector.cc:68-73](tensorflow_lite_support/cc/task/vision/object_detector.cc:68-73)
- [tensorflow_lite_support/cc/task/vision/object_detector.cc:96-140](tensorflow_lite_support/cc/task/vision/object_detector.cc:96-140)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:44-82](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:44-82)

## API Structure

The Object Detector follows a unified architecture across platforms:

```mermaid
classDiagram
    class ObjectDetectorOptions {
        +BaseOptions baseOptions
        +String displayNamesLocale
        +int maxResults
        +float scoreThreshold
        +List~String~ labelAllowList
        +List~String~ labelDenyList
        +Builder build()
    }

    class ObjectDetector {
        +create_from_file(String filePath)
        +create_from_options(ObjectDetectorOptions options)
        +detect(Image image) DetectionResult
    }

    class DetectionResult {
        +List~Detection~ detections
    }

    class Detection {
        +BoundingBox boundingBox
        +List~Category~ categories
    }

    class BoundingBox {
        +int originX
        +int originY
        +int width
        +int height
    }

    class Category {
        +int index
        +String label
        +String displayName
        +float score
    }

    ObjectDetectorOptions <-- ObjectDetector : uses
    ObjectDetector --> DetectionResult : produces
    DetectionResult *-- Detection : contains
    Detection *-- BoundingBox : contains
    Detection *-- Category : contains
```

Sources:
- [tensorflow_lite_support/python/task/vision/object_detector.py:30-45](tensorflow_lite_support/python/task/vision/object_detector.py:30-45)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:242-373](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:242-373)
- [tensorflow_lite_support/cc/task/vision/object_detector.cc](tensorflow_lite_support/cc/task/vision/object_detector.cc)

## Platform APIs

### Python API

The Python API provides a simple and intuitive interface for object detection:

```python
# Create detector from file
detector = ObjectDetector.create_from_file(model_path)

# Or with options
base_options = BaseOptions(file_name=model_path)
options = ObjectDetectorOptions(
    base_options=base_options,
    detection_options=DetectionOptions(
        max_results=3,
        score_threshold=0.5,
        category_name_allowlist=['cat', 'dog']
    )
)
detector = ObjectDetector.create_from_options(options)

# Perform detection
image = TensorImage.create_from_file(image_path)
detection_result = detector.detect(image)
```

Sources:
- [tensorflow_lite_support/python/task/vision/object_detector.py:45-110](tensorflow_lite_support/python/task/vision/object_detector.py:45-110)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:156-186](tensorflow_lite_support/python/test/task/vision/object_detector_test.py:156-186)

### Java/Android API

The Java API allows integration with Android applications:

```java
// Create detector from file
ObjectDetector detector = ObjectDetector.createFromFile(context, modelPath);

// Or with options
ObjectDetectorOptions options = ObjectDetectorOptions.builder()
    .setMaxResults(3)
    .setScoreThreshold(0.5f)
    .setLabelAllowList(Arrays.asList("cat", "dog"))
    .build();
detector = ObjectDetector.createFromFileAndOptions(context, modelPath, options);

// Perform detection
TensorImage image = TensorImage.fromBitmap(bitmap);
List<Detection> results = detector.detect(image);
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:103-213](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:103-213)

### C++ API

The C++ API provides the core implementation used by other platform APIs:

```cpp
// Create detector from options
ObjectDetectorOptions options;
options.set_max_results(3);
options.set_score_threshold(0.5f);
options.add_class_name_whitelist("cat");
options.add_class_name_whitelist("dog");
options.mutable_base_options()->mutable_model_file()->set_file_name(model_path);

auto detector_or = ObjectDetector::CreateFromOptions(options);
if (!detector_or.ok()) {
  // Handle error
}
auto detector = std::move(detector_or.value());

// Perform detection
auto detection_result_or = detector->Detect(frame_buffer);
if (detection_result_or.ok()) {
  DetectionResult result = detection_result_or.value();
  // Process result
}
```

Sources:
- [tensorflow_lite_support/cc/task/vision/object_detector.cc](tensorflow_lite_support/cc/task/vision/object_detector.cc)

## Configuration Options

The Object Detector API provides several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `maxResults` | Maximum number of detection results to return | -1 (all) |
| `scoreThreshold` | Minimum confidence score for results | Model metadata value or no filtering |
| `labelAllowList` | Whitelist of class names to include | Empty (all) |
| `labelDenyList` | Blacklist of class names to exclude | Empty (none) |
| `displayNamesLocale` | Locale for display names | "en" (English) |

Note: `labelAllowList` and `labelDenyList` are mutually exclusive and cannot be used together.

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:269-353](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:269-353)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:251-320](tensorflow_lite_support/python/test/task/vision/object_detector_test.py:251-320)
- [tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto](tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto)

## Detection Results Structure

The result of object detection is a structured output:

```mermaid
graph TD
    subgraph "DetectionResult"
        DR["DetectionResult"]
        D1["Detection 1"]
        D2["Detection 2"]
        D3["Detection N"]
        
        DR --> D1
        DR --> D2
        DR --> D3
        
        subgraph "Detection"
            D1 --> BB1["BoundingBox
            • originX, originY
            • width, height"]
            
            D1 --> C1["Categories"]
            C1 --> Cat1["Category
            • index
            • score
            • class_name
            • display_name"]
        end
    end
```

Sources:
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:40-98](tensorflow_lite_support/python/test/task/vision/object_detector_test.py:40-98)

## Implementation Details

### Processing Pipeline

The object detection processing pipeline consists of several stages:

1. **Input Handling**:
   - Process the input image (TensorImage, MLImage, FrameBuffer)
   - Convert to the format required by the model

2. **Inference**:
   - Run the model using TFLite Interpreter
   - Pass preprocessed image to the model
   - Get raw outputs (locations, classes, scores, counts)

3. **Postprocessing**:
   - Convert raw location values to normalized bounding boxes
   - Apply score thresholding
   - Limit results based on max_results
   - Apply label filtering (allowlist/denylist)
   - Convert class indices to labels and display names using metadata

4. **Result Construction**:
   - Build the structured detection result with bounding boxes, classes, and scores

Sources:
- [tensorflow_lite_support/cc/task/vision/object_detector.cc:372-487](tensorflow_lite_support/cc/task/vision/object_detector.cc:372-487)

### Cross-Platform Architecture

The Object Detector follows the general cross-platform architecture of TFLite Support:

```mermaid
graph TD
    subgraph "C++ Core Implementation"
        CPP["C++ ObjectDetector"]
        TfLiteEngine["TfLite Engine"]
        BaseVisionTaskAPI["BaseVisionTaskAPI"]
    end
    
    subgraph "Platform-Specific Wrappers"
        CAPI["C API"]
        PyAPI["Python API"]
        JNI["JNI Layer"]
    end
    
    subgraph "Client-Facing APIs"
        Python["Python ObjectDetector"]
        Java["Java ObjectDetector"]
        CPPClient["C++ Client"]
    end
    
    CPP --> CAPI
    CPP --> PyAPI
    CPP --> JNI
    CPP --> CPPClient
    
    CAPI --> JNI
    PyAPI --> Python
    JNI --> Java
    
    TfLiteEngine --> CPP
    BaseVisionTaskAPI --> CPP
```

The architecture uses C++ as the core implementation language with platform-specific wrappers for Python, Java/Android, and C. This approach ensures consistency across platforms while allowing platform-specific optimizations.

Sources:
- [tensorflow_lite_support/cc/task/vision/BUILD:16-53](tensorflow_lite_support/cc/task/vision/BUILD:16-53)
- [tensorflow_lite_support/java/src/native/task/vision/detector/BUILD](tensorflow_lite_support/java/src/native/task/vision/detector/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc)

## Hardware Acceleration

Object Detector supports hardware acceleration through TFLite delegates, configurable through the `base_options` parameter:

```python
# Python example with GPU acceleration
base_options = BaseOptions(file_name=model_path)
base_options.compute_settings.tflite_settings.gpu_settings.set_enabled(True)

options = ObjectDetectorOptions(base_options=base_options)
detector = ObjectDetector.create_from_options(options)
```

```java
// Java example with NNAPI acceleration
BaseOptions baseOptions = BaseOptions.builder()
    .setComputeSettings(
        ComputeSettings.builder()
            .setTfLiteSettings(TfLiteSettings.builder()
                .setNnApiSettings(NnApiSettings.builder()
                    .setExecutionPreference(ExecutionPreference.NNAPI_LOW_LATENCY)
                    .build())
                .build())
            .build())
    .build();

ObjectDetectorOptions options = ObjectDetectorOptions.builder()
    .setBaseOptions(baseOptions)
    .build();
```

Sources:
- [tensorflow_lite_support/cc/task/vision/BUILD:13-15](tensorflow_lite_support/cc/task/vision/BUILD:13-15)
- [tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto:79-89](tensorflow_lite_support/cc/task/vision/proto/object_detector_options.proto:79-89)

## Usage Examples

### Basic Object Detection

```python
# Python
from tensorflow_lite_support.python.task.vision import object_detector
from tensorflow_lite_support.python.task.vision.core import tensor_image

# Create detector from model file
detector = object_detector.ObjectDetector.create_from_file("model.tflite")

# Load image
image = tensor_image.TensorImage.create_from_file("image.jpg")

# Perform detection
result = detector.detect(image)

# Process results
for detection in result.detections:
    bbox = detection.bounding_box
    print(f"Bounding box: ({bbox.origin_x}, {bbox.origin_y}), {bbox.width}x{bbox.height}")
    
    for category in detection.categories:
        print(f"  Label: {category.category_name}, Score: {category.score}")
```

### Filtered Object Detection

```python
# Python with filtering options
from tensorflow_lite_support.python.task.core import base_options
from tensorflow_lite_support.python.task.processor.proto import detection_options_pb2
from tensorflow_lite_support.python.task.vision import object_detector

# Configure options
base_opts = base_options.BaseOptions(file_name="model.tflite")
detection_opts = detection_options_pb2.DetectionOptions(
    max_results=5,
    score_threshold=0.7,
    category_name_allowlist=["person", "car"]
)
options = object_detector.ObjectDetectorOptions(
    base_options=base_opts,
    detection_options=detection_opts
)

# Create detector with options
detector = object_detector.ObjectDetector.create_from_options(options)

# Use detector as before
image = tensor_image.TensorImage.create_from_file("image.jpg")
result = detector.detect(image)
```

Sources:
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:156-186](tensorflow_lite_support/python/test/task/vision/object_detector_test.py:156-186)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:251-320](tensorflow_lite_support/python/test/task/vision/object_detector_test.py:251-320)

## Comparison with Other Vision Tasks

| Feature | Object Detection | Image Classification | Image Segmentation |
|---------|-----------------|---------------------|-------------------|
| **Purpose** | Locate and classify multiple objects in an image | Classify the entire image | Classify each pixel in an image |
| **Outputs** | Bounding boxes, class labels, and confidence scores | Class labels and confidence scores | Per-pixel masks |
| **Use Cases** | Identifying and tracking objects | Categorizing images | Precise object boundaries, scene understanding |
| **Model Type** | SSD, YOLO, EfficientDet, etc. | MobileNet, EfficientNet, etc. | DeepLab, U-Net, etc. |
| **API Pattern** | Similar to other vision tasks with create/detect methods | Similar API pattern | Similar API pattern |

Sources:
- [tensorflow_lite_support/cc/task/vision/BUILD](tensorflow_lite_support/cc/task/vision/BUILD)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java)

---

# Page: Image Segmentation

# Image Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/processor/proto/BUILD](tensorflow_lite_support/cc/task/processor/proto/BUILD)
- [tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLCategory+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLDetectionResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult+Helpers.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m](tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m)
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



This page describes the Image Segmentation task API provided by the TensorFlow Lite Support library. Image segmentation is a computer vision task that assigns a semantic label to every pixel in an image, enabling applications to understand the content at a pixel level. For information about other vision tasks, see [Vision Tasks](#3) or specific tasks like [Image Classification](#3.1) and [Object Detection](#3.2).

## Overview

The Image Segmenter API allows for easy integration of semantic segmentation models into applications across multiple platforms. The API handles:

1. Input image processing
2. Model inference
3. Output mask processing and classification

The segmentation output can be in two forms: category masks (where each pixel is assigned a single class) or confidence masks (containing probability distributions for each pixel across all classes).

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:43-107](), [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py:13-264]()

## Architecture

The Image Segmenter is built on the same architecture as other vision tasks in TensorFlow Lite Support, with implementations across multiple platforms.

```mermaid
graph TD
    subgraph "ImageSegmenter Task API"
        PythonImgSegmenter["Python ImageSegmenter"]
        CppImgSegmenter["C++ ImageSegmenter"]
        iOSImgSegmenter["iOS TFLImageSegmenter"]
        JavaImgSegmenter["Java ImageSegmenter"]
    end

    subgraph "Core Components"
        BaseTaskAPI["BaseTaskAPI"]
        TFLiteEngine["TFLite Engine"]
        SegmentationOptions["SegmentationOptions"]
        OutputOptions["OutputType (Category/Confidence)"]
    end

    subgraph "Results"
        SegResultPy["SegmentationResult (Python)"]
        SegResultCpp["SegmentationResult (C++)"]
        SegResultiOS["TFLSegmentationResult (iOS)"]
        CategoryMask["CategoryMask"]
        ConfidenceMasks["ConfidenceMasks"]
        ColoredLabels["ColoredLabels"]
    end

    TFLiteEngine --> CppImgSegmenter
    BaseTaskAPI --> CppImgSegmenter
    SegmentationOptions --> CppImgSegmenter
    
    CppImgSegmenter --> PythonImgSegmenter
    CppImgSegmenter --> iOSImgSegmenter
    CppImgSegmenter --> JavaImgSegmenter
    
    PythonImgSegmenter --> SegResultPy
    CppImgSegmenter --> SegResultCpp
    iOSImgSegmenter --> SegResultiOS
    
    SegResultPy --> CategoryMask
    SegResultPy --> ConfidenceMasks
    SegResultPy --> ColoredLabels
    
    OutputOptions --> SegmentationOptions
```

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:45-107](), [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc:14-73]()

## Processing Pipeline

Image segmentation follows a standard processing pipeline from input image to segmentation masks:

```mermaid
graph LR
    subgraph "Input"
        InputImage["Input Image"]
        TensorImage["TensorImage (Python)"]
        MlImage["MlImage (Java)"]
        UIImage["UIImage (iOS)"]
    end
    
    subgraph "ImageSegmenter"
        PreprocessImage["1. Preprocess Image"]
        RunInference["2. Run Model Inference"]
        PostprocessOutput["3. Postprocess Output"]
    end
    
    subgraph "Output Types"
        CategoryMaskOutput["CategoryMask"]
        ConfidenceMasksOutput["ConfidenceMasks"]
        ColoredLabelsOutput["ColoredLabels"]
    end
    
    InputImage --> TensorImage
    InputImage --> MlImage
    InputImage --> UIImage
    
    TensorImage --> PreprocessImage
    MlImage --> PreprocessImage
    UIImage --> PreprocessImage
    
    PreprocessImage --> RunInference
    RunInference --> PostprocessOutput
    
    PostprocessOutput --> CategoryMaskOutput
    PostprocessOutput --> ConfidenceMasksOutput
    PostprocessOutput --> ColoredLabelsOutput
```

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:90-107](), [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:142-146]()

## API Structure

### Python API

The Python API provides a simple interface for image segmentation:

```mermaid
classDiagram
    class ImageSegmenter {
        +create_from_file(file_path) ImageSegmenter
        +create_from_options(options) ImageSegmenter
        +segment(image) SegmentationResult
    }
    
    class ImageSegmenterOptions {
        +base_options: BaseOptions
        +segmentation_options: SegmentationOptions
    }
    
    class SegmentationOptions {
        +display_names_locale: str
        +output_type: OutputType
    }
    
    class OutputType {
        CATEGORY_MASK
        CONFIDENCE_MASK
    }
    
    class SegmentationResult {
        +segmentations: List[Segmentation]
    }
    
    class Segmentation {
        +height: int
        +width: int
        +colored_labels: List[ColoredLabel]
        +category_mask: np.ndarray
        +confidence_masks: List[ConfidenceMask]
    }
    
    class ColoredLabel {
        +color: Tuple[int, int, int]
        +category_name: str
        +display_name: str
    }
    
    class ConfidenceMask {
        +value: np.ndarray
    }
    
    ImageSegmenter -- ImageSegmenterOptions
    ImageSegmenterOptions -- SegmentationOptions
    SegmentationOptions -- OutputType
    ImageSegmenter -- SegmentationResult
    SegmentationResult -- Segmentation
    Segmentation -- ColoredLabel
    Segmentation -- ConfidenceMask
```

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:30-107](), [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py:37-264](), [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py:26-74]()

### iOS API

The iOS API offers equivalent functionality:

```mermaid
classDiagram
    class TFLImageSegmenter {
        +initWithModelPath(NSString) TFLImageSegmenter
        +initWithOptions(TFLImageSegmenterOptions) TFLImageSegmenter
        +segmentWithImage(UIImage) TFLSegmentationResult
    }
    
    class TFLSegmentationResult {
        +segmentations: NSArray<TFLSegmentation*>
    }
    
    class TFLSegmentation {
        +confidenceMasks: NSArray<TFLConfidenceMask*>
        +categoryMask: TFLCategoryMask
        +coloredLabels: NSArray<TFLColoredLabel*>
    }
    
    class TFLConfidenceMask {
        +mask: float*
        +width: NSInteger
        +height: NSInteger
    }
    
    class TFLCategoryMask {
        +mask: UInt8*
        +width: NSInteger
        +height: NSInteger
    }
    
    class TFLColoredLabel {
        +r: NSUInteger
        +g: NSUInteger
        +b: NSUInteger
        +label: NSString
        +displayName: NSString
    }
    
    TFLImageSegmenter -- TFLSegmentationResult
    TFLSegmentationResult -- TFLSegmentation
    TFLSegmentation -- TFLConfidenceMask
    TFLSegmentation -- TFLCategoryMask
    TFLSegmentation -- TFLColoredLabel
```

Sources: [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.h:19-229](), [tensorflow_lite_support/ios/task/processor/sources/TFLSegmentationResult.m:18-134]()

## Configuration Options

The Image Segmenter can be configured using `SegmentationOptions`:

| Option | Description | Values |
|--------|-------------|--------|
| `display_names_locale` | The locale to use for display names from model metadata | e.g., "en" (English), "fr" (French) |
| `output_type` | Type of output mask to generate | `CATEGORY_MASK`, `CONFIDENCE_MASK` |

### Output Types

1. **CATEGORY_MASK**: A single 2D array where each pixel contains the class index with the highest confidence. This is more memory-efficient but gives only the top prediction for each pixel.

2. **CONFIDENCE_MASK**: A list of 2D arrays, one per class, where each pixel contains the confidence score for that class. This provides the full probability distribution but requires more memory.

Sources: [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py:26-74](), [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:150-234]()

## Result Structure

The segmentation results are organized as follows:

| Result Component | Description |
|------------------|-------------|
| `SegmentationResult` | Top-level container for segmentation results |
| `Segmentation` | Contains either `category_mask` or `confidence_masks` along with class metadata |
| `CategoryMask` | 2D array of class indices, one per pixel |
| `ConfidenceMask` | 2D array of confidence values for a specific class |
| `ColoredLabel` | Associates a color (RGB) with a class label for visualization |

### Colored Labels

Each segmentation result includes a list of `ColoredLabel` objects that associate RGB colors with class names. These can be used to create visualization masks for displaying the segmentation results. For example, in a DeepLabv3 model, classes like "person", "car", and "background" each have distinct colors.

Sources: [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py:77-126](), [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:38-65]()

## Usage Example

### Python Usage

Here's how to use the Image Segmenter in Python:

1. Import required modules
2. Create the segmenter with a model file
3. Load an image
4. Get segmentation results

```python
# Step 1: Create the segmenter from a model file
segmenter = ImageSegmenter.create_from_file("path/to/segmentation_model.tflite")

# Step 2: Load the image
image = TensorImage.create_from_file("path/to/image.jpg")

# Step 3: Perform segmentation
result = segmenter.segment(image)

# Step 4: Access segmentation masks
segmentation = result.segmentations[0]

# Access category mask
if segmentation.category_mask is not None:
    category_mask = segmentation.category_mask
    # Each pixel value corresponds to a class index

# Access confidence masks
if segmentation.confidence_masks is not None:
    confidence_masks = segmentation.confidence_masks
    # Access confidence values for each class

# Access class labels and colors
for colored_label in segmentation.colored_labels:
    class_name = colored_label.category_name
    color = colored_label.color
    # Use for visualization
```

### Using Specific Output Types

To specify the output type:

```python
from tensorflow_lite_support.python.task.processor.proto.segmentation_options_pb2 import OutputType
from tensorflow_lite_support.python.task.core import base_options as base_options_module
from tensorflow_lite_support.python.task.processor.proto import segmentation_options_pb2
from tensorflow_lite_support.python.task.vision import image_segmenter

# Configure options
base_options = base_options_module.BaseOptions(file_name="path/to/model.tflite")
segmentation_options = segmentation_options_pb2.SegmentationOptions(
    output_type=OutputType.CONFIDENCE_MASK.value
)
options = image_segmenter.ImageSegmenterOptions(
    base_options=base_options,
    segmentation_options=segmentation_options
)

# Create segmenter with options
segmenter = image_segmenter.ImageSegmenter.create_from_options(options)
```

Sources: [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:92-237]()

## Model Compatibility

The Image Segmenter is designed to work with TensorFlow Lite semantic segmentation models like DeepLabv3. Compatible models should:

1. Accept image input (RGB)
2. Output either:
   - A single tensor with shape `[height, width]` containing class indices (for category mask)
   - Multiple tensors with shape `[height, width]`, one per class, containing confidence scores (for confidence masks)

Models can include optional metadata with class labels and display names, which the API will use when available.

Sources: [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:35-65]()

## Implementation Details

The Python API is a thin wrapper around the C++ implementation, using pybind11 for binding. The workflow is:

1. Python API calls are converted to C++ calls
2. C++ implementation performs the actual segmentation
3. Results are converted back to Python objects

This ensures consistent behavior across languages while allowing for language-specific APIs.

Sources: [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc:14-73](), [tensorflow_lite_support/python/task/vision/image_segmenter.py:45-107]()

---

# Page: Image Embedding & Searching

# Image Embedding & Searching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/processor/proto/search_result_proto_inc.h](tensorflow_lite_support/cc/task/processor/proto/search_result_proto_inc.h)
- [tensorflow_lite_support/ios/sources/TFLCommonCppUtils.mm](tensorflow_lite_support/ios/sources/TFLCommonCppUtils.mm)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult+Helpers.h](tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult+Helpers.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult+Helpers.mm](tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult+Helpers.mm)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult.h](tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult.h)
- [tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult.m](tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult.m)
- [tensorflow_lite_support/ios/task/vision/BUILD](tensorflow_lite_support/ios/task/vision/BUILD)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.mm](tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.mm)
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/BUILD](tensorflow_lite_support/ios/test/task/vision/image_searcher/BUILD)
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m](tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m)
- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py)
- [tensorflow_lite_support/python/task/text/BUILD](tensorflow_lite_support/python/task/text/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/BUILD](tensorflow_lite_support/python/task/text/pybinds/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc](tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc)
- [tensorflow_lite_support/python/task/text/text_searcher.py](tensorflow_lite_support/python/task/text/text_searcher.py)
- [tensorflow_lite_support/python/task/vision/image_searcher.py](tensorflow_lite_support/python/task/vision/image_searcher.py)
- [tensorflow_lite_support/python/test/task/text/BUILD](tensorflow_lite_support/python/test/task/text/BUILD)
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py](tensorflow_lite_support/python/test/task/text/text_searcher_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py](tensorflow_lite_support/python/test/task/vision/image_searcher_test.py)

</details>



## Purpose and Scope

This page documents the Image Embedding & Searching functionality in TensorFlow Lite Support. These APIs enable applications to extract semantic embeddings from images and perform similarity searches to find visually related content. For similar functionality with text data, see [Text Embedding & Searching](#4.2).

## Overview

Image embedding and searching work by:
1. Extracting feature vectors (embeddings) from images using a TensorFlow Lite model
2. Performing nearest-neighbor search against an index of pre-computed embeddings
3. Returning the most similar images based on semantic similarity

```mermaid
graph LR
    subgraph "Embedding Extraction"
        InputImage["Input Image"] --> EmbeddingModel["TFLite Embedding Model"]
        EmbeddingModel --> Embedding["Image Embedding Vector"]
    end
    
    subgraph "Nearest Neighbor Search"
        Embedding --> ScaNNSearch["ScaNN Index Search"]
        IndexFile["Index File (.ldb)"] --> ScaNNSearch
        ScaNNSearch --> TopK["Top-K Nearest Neighbors"]
    end
    
    TopK --> SearchResult["SearchResult with Metadata"]
```

Sources:
- [tensorflow_lite_support/python/task/vision/image_searcher.py:53-155]()
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:15-109]()

## Architecture

The Image Embedding & Searching system consists of the following components:

```mermaid
graph TD
    subgraph "API Interfaces"
        PY_ImageSearcher["ImageSearcher (Python)"]
        TFLImageSearcher["TFLImageSearcher (iOS)"]
    end
    
    subgraph "Core Implementation"
        CPP_ImageSearcher["tflite::task::vision::ImageSearcher (C++)"]
    end
    
    subgraph "Configuration"
        ImageSearcherOptions["ImageSearcherOptions"]
        BaseOptions["BaseOptions"]
        EmbeddingOptions["EmbeddingOptions"]
        SearchOptions["SearchOptions"]
    end
    
    subgraph "Input Processing"
        TensorImage["TensorImage (Python)"]
        BoundingBox["BoundingBox (Optional)"]
        GMLImage["GMLImage (iOS)"]
    end
    
    subgraph "Results"
        SearchResult["SearchResult"]
        NearestNeighbor["NearestNeighbor"]
    end
    
    BaseOptions --> ImageSearcherOptions
    EmbeddingOptions --> ImageSearcherOptions
    SearchOptions --> ImageSearcherOptions
    
    ImageSearcherOptions --> PY_ImageSearcher
    TFLImageSearcherOptions --> TFLImageSearcher
    
    PY_ImageSearcher --> CPP_ImageSearcher
    TFLImageSearcher --> CPP_ImageSearcher
    
    TensorImage --> PY_ImageSearcher
    BoundingBox -.-> PY_ImageSearcher
    GMLImage --> TFLImageSearcher
    
    CPP_ImageSearcher --> SearchResult
    SearchResult --> NearestNeighbor
```

Sources:
- [tensorflow_lite_support/python/task/vision/image_searcher.py:34-52]()
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.h:28-70]()

## API Components

### 1. ImageSearcher Class

The main class for performing image similarity searches. Available in:
- Python: `ImageSearcher`
- iOS: `TFLImageSearcher`

Both implementations use the same C++ core and provide similar functionality with platform-specific APIs.

#### Core Methods

| Method | Description |
|--------|-------------|
| `create_from_file` | Creates a searcher from a model file path and optional index file path |
| `create_from_options` | Creates a searcher with detailed configuration options |
| `search` | Performs embedding extraction and search on an input image |
| `get_user_info` | Retrieves any user information stored in the index file |

Sources:
- [tensorflow_lite_support/python/task/vision/image_searcher.py:67-155]()
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.h:82-132]()

### 2. Configuration Options

#### ImageSearcherOptions

Contains all options for configuring the image searcher:

```mermaid
graph TD
    ImageSearcherOptions["ImageSearcherOptions"] --> BaseOptions["BaseOptions"]
    ImageSearcherOptions --> EmbeddingOptions["EmbeddingOptions"]
    ImageSearcherOptions --> SearchOptions["SearchOptions"]
    
    BaseOptions --> file_name["file_name: Model path"]
    BaseOptions --> file_content["file_content: Model bytes"]
    
    EmbeddingOptions --> l2_normalize["l2_normalize: Whether to normalize embeddings"]
    EmbeddingOptions --> quantize["quantize: Whether to quantize (not allowed in searchers)"]
    
    SearchOptions --> index_file_name["index_file_name: Path to index"]
    SearchOptions --> index_file_content["index_file_content: Index bytes"]
    SearchOptions --> max_results["max_results: Maximum results to return"]
```

Sources:
- [tensorflow_lite_support/python/task/vision/image_searcher.py:34-50]()
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSearcher.h:28-64]()
- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py:28-50]()

### 3. Search Results

The search operation returns a `SearchResult` containing an array of `NearestNeighbor` objects, each with:

- **metadata**: Custom metadata about the result (e.g., label, ID, or serialized data)
- **distance**: A distance score where lower values indicate higher similarity

Sources:
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:27-52]()
- [tensorflow_lite_support/ios/task/processor/sources/TFLSearchResult.h:20-52]()

## Model Types

The Image Searcher can operate with two types of TFLite models:

1. **Embedding Model + Separate Index**:
   - A model that extracts image embeddings
   - A separate ScaNN index file (.ldb) containing pre-computed embeddings

2. **Searcher Model with Attached Index**:
   - A model with the ScaNN index attached as an associated file in the model's metadata
   - The index is attached with type `SCANN_INDEX_FILE`

Sources:
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:76-85]()
- [tensorflow_lite_support/python/task/vision/image_searcher.py:75-78]()

## Usage Examples

### Python Example

```python
# Create an image searcher
searcher = ImageSearcher.create_from_file(
    model_file_path="mobilenet_v3_embedder.tflite",
    index_file_path="image_index.ldb"
)

# Load an image
image = TensorImage.create_from_file("my_image.jpg")

# Optional: Define a region of interest
bounding_box = BoundingBox(origin_x=0, origin_y=0, width=300, height=300)

# Search for similar images
results = searcher.search(image, bounding_box)

# Process results
for neighbor in results.nearest_neighbors:
    print(f"Metadata: {neighbor.metadata}, Distance: {neighbor.distance}")
```

Sources:
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:173-186]()
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:235-252]()

### iOS Example

```swift
// Create searcher options
let options = TFLImageSearcherOptions(modelPath: "mobilenet_v3_embedder.tflite")
options.searchOptions.indexFile.filePath = "image_index.ldb"

// Create an image searcher
let searcher = TFLImageSearcher.searcher(options: options)

// Load an image
let image = GMLImage(UIImage: myUIImage)

// Optional: Define a region of interest
let roi = CGRect(x: 0, y: 0, width: 300, height: 300)

// Search for similar images
let results = searcher.search(mlImage: image, regionOfInterest: roi)

// Process results
for neighbor in results.nearestNeighbors {
    print("Metadata: \(neighbor.metadata), Distance: \(neighbor.distance)")
}
```

Sources:
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m:169-177]()
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m:226-242]()

## Advanced Configuration

### Controlling the Number of Results

Set the maximum number of search results to return:

```python
# Python
options = ImageSearcherOptions(
    base_options=BaseOptions(file_name="model.tflite"),
    search_options=SearchOptions(
        index_file_name="index.ldb",
        max_results=10
    )
)
```

```swift
// iOS
let options = TFLImageSearcherOptions(modelPath: "model.tflite")
options.searchOptions.maxResults = 10
```

Sources:
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:289-306]()
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m:206-224]()

### Vector Normalization

Control whether embeddings are L2-normalized to improve search quality:

```python
# Python
options = ImageSearcherOptions(
    base_options=BaseOptions(file_name="model.tflite"),
    embedding_options=EmbeddingOptions(l2_normalize=True),
    search_options=SearchOptions(index_file_name="index.ldb")
)
```

```swift
// iOS
let options = TFLImageSearcherOptions(modelPath: "model.tflite")
options.embeddingOptions.l2Normalize = true
```

Sources:
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:230-233]()
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m:190-203]()

## Common Errors and Troubleshooting

| Error | Description | Solution |
|-------|-------------|----------|
| Invalid index path | The index file is not found | Provide a valid path to the index file or use a model with an attached index |
| Invalid model path | The model file is not found | Provide a valid path to the TFLite model |
| Invalid quantization | Attempting to use quantization with searchers | Set `quantize` to `false` in `EmbeddingOptions` |
| Invalid max results | `max_results` must be greater than 0 | Provide a positive value for `max_results` |

Sources:
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py:129-171]()
- [tensorflow_lite_support/ios/test/task/vision/image_searcher/TFLImageSearcherTests.m:244-292]()

---

# Page: Text Tasks

# Text Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD](tensorflow_lite_support/cc/task/text/nlclassifier/BUILD)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h](tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m](tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java)
- [tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc)
- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py)
- [tensorflow_lite_support/python/task/text/BUILD](tensorflow_lite_support/python/task/text/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/BUILD](tensorflow_lite_support/python/task/text/pybinds/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc](tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc)
- [tensorflow_lite_support/python/task/text/text_searcher.py](tensorflow_lite_support/python/task/text/text_searcher.py)
- [tensorflow_lite_support/python/task/vision/image_searcher.py](tensorflow_lite_support/python/task/vision/image_searcher.py)
- [tensorflow_lite_support/python/test/task/text/BUILD](tensorflow_lite_support/python/test/task/text/BUILD)
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py](tensorflow_lite_support/python/test/task/text/text_searcher_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py](tensorflow_lite_support/python/test/task/vision/image_searcher_test.py)

</details>



This document provides an overview of the text-related task libraries in the TensorFlow Lite Support framework. These libraries enable natural language processing (NLP) capabilities in mobile and edge devices using TensorFlow Lite models.

## Overview

Text Tasks are specialized APIs for processing and analyzing text data. They provide high-level interfaces that handle the complexities of text preprocessing, model inference, and result postprocessing. The Text Tasks build upon the core architecture of the TensorFlow Lite Support library and provide consistent APIs across multiple platforms (C++, Python, Java/Android, iOS).

```mermaid
graph TD
    subgraph "Text Tasks Library"
        NLC["NLClassifier"] --> BaseText["Base Text Task API"]
        BNLC["BertNLClassifier"] --> BaseText
        TE["TextEmbedder"] --> BaseText
        TS["TextSearcher"] --> BaseText
        BQA["BertQuestionAnswerer"] --> BaseText
        BCLU["BertCLUAnnotator"] --> BaseText
        
        BaseText --> CoreAPI["Base Task API"]
    end
    
    subgraph "Core Components"
        CoreAPI --> TFLite["TFLite Engine"]
        TFLite --> ModelInference["Model Inference"]
        
        Preprocessors["Text Preprocessors"] --> BaseText
        Postprocessors["Text Postprocessors"] --> BaseText
    end
    
    subgraph "Platform Bindings"
        BaseText --> CPP["C++ API"]
        CPP --> Python["Python API"]
        CPP --> Java["Java/Android API"]
        CPP --> iOS["iOS API"]
    end
    
    Input["Text Input"] --> Preprocessors
    Postprocessors --> Results["Classification/Embedding/Search Results"]
```

Sources: [tensorflow_lite_support/python/task/text/BUILD:1-89](), [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD:1-44]()

## Supported Text Tasks

The following text processing tasks are currently supported:

| Task | Description | Primary Classes | Use Cases |
|------|-------------|-----------------|-----------|
| Text Classification | Categorizes text into predefined classes | NLClassifier, BertNLClassifier | Sentiment analysis, content categorization, language detection |
| Text Embedding | Generates vector representations of text | TextEmbedder | Semantic similarity, feature extraction |
| Text Search | Finds semantically similar text using embeddings | TextSearcher | Semantic search, recommendation systems |
| Question Answering | Extracts answers from text given a question | BertQuestionAnswerer | Information extraction, conversational AI |
| Language Understanding | Identifies intents and entities in text | BertCLUAnnotator | Voice assistants, chatbots |

Sources: [tensorflow_lite_support/python/task/text/BUILD:8-88]()

## Architecture and Implementation

Text Tasks are implemented with a layered architecture that ensures consistency across platforms while allowing for platform-specific optimizations.

```mermaid
graph TD
    subgraph "Text Processing Pipeline"
        Input["Text Input"] --> Tokenization["Tokenization"]
        Tokenization --> ModelInputs["Model Input Tensors"]
        ModelInputs --> InferenceEngine["TFLite Inference Engine"]
        InferenceEngine --> RawOutputs["Raw Model Outputs"]
        RawOutputs --> Postprocessing["Postprocessing"]
        Postprocessing --> TaskResults["Task Results (Categories/Embeddings/Answers)"]
    end
    
    subgraph "Implementation Layers"
        CPP["C++ Core Implementation"] --> PB["Python Bindings (Pybind11)"]
        CPP --> JNI["Java Native Interface"]
        CPP --> OBJC["Objective-C++ Bridge"]
        
        PB --> PyAPI["Python APIs"]
        JNI --> JavaAPI["Java/Android APIs"]
        OBJC --> iOSAPI["iOS APIs"]
    end
    
    Tokenization -.- Regex["RegexTokenizer"]
    Tokenization -.- BertTokenizer["BertTokenizer"]
    Postprocessing -.- ClassPostProcessor["Classification Postprocessor"]
    Postprocessing -.- EmbeddingPostProcessor["Embedding Postprocessor"]
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:128-146](), [tensorflow_lite_support/python/task/text/pybinds/BUILD:10-102]()

### Core Components

#### 1. NLClassifier

The NLClassifier API enables text classification tasks. It supports various model architectures that take text input and output class probabilities.

```mermaid
graph LR
    subgraph "NLClassifier Workflow"
        Text["Text Input"] --> Preprocess["RegexPreprocessor"]
        Preprocess --> ModelInference["TFLite Model Inference"]
        ModelInference --> Scores["Output Scores Tensor"]
        Scores --> BuildResults["Build Results"]
        Labels["Output Labels/Metadata"] --> BuildResults
        BuildResults --> Categories["Categories with Scores"]
    end
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:116-188](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:86-188]()

Key features:
- Supports various input types (string or tokenized integers)
- Handles models with different output types (float, int, bool)
- Can extract labels from model metadata or from a separate output tensor
- Compatible with quantized models

#### 2. Text Embedding and Search

TextEmbedder generates vector representations of text, while TextSearcher combines embedding extraction with nearest-neighbor search for semantic text search.

```mermaid
graph TD
    subgraph "Text Search System"
        Query["Query Text"] --> TextEmbedder["TextEmbedder"]
        TextEmbedder --> Embedding["Query Embedding"]
        
        Embedding --> NearestNeighborSearch["Nearest Neighbor Search"]
        IndexDB["Scann Index (LDB)"] --> NearestNeighborSearch
        NearestNeighborSearch --> SearchResults["Search Results: NearestNeighbors[]"]
        
        subgraph "SearchResult Structure"
            SR["SearchResult"] --> NN["NearestNeighbor[]"]
            NN --> Metadata["metadata: bytearray"]
            NN --> Distance["distance: float"]
        end
    end
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:50-138](), [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:27-107]()

Key features:
- Support for embedding models with different architectures (BERT, Universal Sentence Encoder, etc.)
- L2 normalization and quantization options for embeddings
- Integration with ScaNN for efficient nearest-neighbor search
- Support for external index files or embedded index in model metadata
- Configurable number of search results

## Platform Support

Text Tasks are available across multiple platforms with a consistent API:

### Python API

The Python API provides an easy-to-use interface for text processing tasks:

```python
# Text Classification Example
from tensorflow_lite_support.python.task.text import nl_classifier
classifier = nl_classifier.NLClassifier.create_from_file("model.tflite")
results = classifier.classify("Sample text to classify")

# Text Search Example
from tensorflow_lite_support.python.task.text import text_searcher
searcher = text_searcher.TextSearcher.create_from_file("model.tflite", "index.ldb")
results = searcher.search("Query text")
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:64-125]()

### Java/Android API

The Java API provides similar functionality for Android applications:

```java
// Text Classification Example
NLClassifier classifier = NLClassifier.createFromFile(context, "model.tflite");
List<Category> results = classifier.classify("Sample text to classify");
```

Sources: [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java:62-360]()

### C++ and iOS APIs

Core functionality is implemented in C++ and exposed to iOS through Objective-C++ bridges.

Sources: [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h:62-85]()

## Text Search Deep Dive

The text search functionality demonstrates the complete pipeline of the Text Tasks system, as it combines embedding extraction with nearest-neighbor search.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TS as "TextSearcher"
    participant TE as "TextEmbedder"
    participant TF as "TFLite Engine"
    participant Index as "ScaNN Index"

    App->>TS: create_from_file(model, index)
    TS->>TE: Initialize embedder
    TS->>Index: Load index data

    App->>TS: search("query text")
    TS->>TE: embed("query text")
    TE->>TF: Preprocess text
    TF->>TE: Generate embedding vector
    TE->>TS: Return embedding
    TS->>Index: Find nearest neighbors
    Index->>TS: Matching entries
    TS->>App: Return SearchResult with NearestNeighbors
```

Sources: [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:114-142](), [tensorflow_lite_support/python/task/text/text_searcher.py:108-125]()

### TextSearcher Options

When creating a TextSearcher, you can configure various aspects of the search behavior:

```python
from tensorflow_lite_support.python.task.core import base_options
from tensorflow_lite_support.python.task.processor.proto import embedding_options_pb2
from tensorflow_lite_support.python.task.processor.proto import search_options_pb2
from tensorflow_lite_support.python.task.text import text_searcher

# Configure options
options = text_searcher.TextSearcherOptions(
    base_options=base_options.BaseOptions(file_name="model.tflite"),
    embedding_options=embedding_options_pb2.EmbeddingOptions(
        l2_normalize=True,
        quantize=False
    ),
    search_options=search_options_pb2.SearchOptions(
        index_file_name="index.ldb",
        max_results=5
    )
)

# Create searcher with options
searcher = text_searcher.TextSearcher.create_from_options(options)
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:31-47](), [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py:28-85]()

## Text Classification Implementation

The NLClassifier provides a flexible architecture for text classification tasks:

```mermaid
graph TD
    subgraph "NLClassifier Components"
        Options["NLClassifierOptions"] --> Initialize["Initialize()"]
        Initialize --> Preprocessor["RegexPreprocessor"]
        Initialize --> InputConfig["Configure Input Tensor"]
        Initialize --> OutputConfig["Configure Score/Label Tensors"]
        
        ClassifyText["ClassifyText()"] --> Preprocess["Preprocess()"]
        Preprocess --> Inference["TFLite Inference"]
        Inference --> Postprocess["Postprocess()"]
        Postprocess --> BuildResults["BuildResults()"]
        BuildResults --> Categories["Categories"]
    end
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:73-206]()

## Conclusion

The Text Tasks in TensorFlow Lite Support provide a comprehensive set of APIs for implementing common NLP tasks on various platforms. These APIs handle the complexities of text preprocessing and postprocessing, allowing developers to focus on integrating machine learning capabilities into their applications.

For specific implementations, refer to the following pages:
- [Text Classification](4.1) for details on text classification capabilities
- [Text Embedding & Searching](4.2) for detailed information on embedding and search functionality

By using these text tasks, developers can easily incorporate advanced text understanding capabilities into their applications with minimal expertise in machine learning or natural language processing.

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD](tensorflow_lite_support/cc/task/text/nlclassifier/BUILD)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h](tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m](tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java)
- [tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc)

</details>



This document describes the Text Classification capabilities in the TensorFlow Lite Support library. The text classification system enables developers to categorize text input into predefined classes using TensorFlow Lite models. This functionality is implemented in the `NLClassifier` (Natural Language Classifier) class and is available across C++, Java/Android, and iOS platforms.

For text embedding and semantic search functionality, see [Text Embedding & Searching](#4.2).

## Overview

Text classification is the task of assigning predefined categories to text documents. In the TensorFlow Lite Support library, the `NLClassifier` provides a high-level API for text classification, handling the preprocessing of text input, inference through a TFLite model, and post-processing of model output to generate human-readable classification results.

```mermaid
graph LR
    subgraph "Input"
        Text["Text Input"]
    end

    subgraph "NLClassifier Processing Pipeline"
        Preproc["Preprocessor
        (RegexPreprocessor)"]
        Inference["TFLite Model Inference"]
        Postproc["Postprocessor"]
    end

    subgraph "Output"
        Categories["Classification Results
        (Categories with Scores)"]
    end

    Text --> Preproc
    Preproc --> Inference
    Inference --> Postproc
    Postproc --> Categories
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:59-85](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:115-127]()

## TFLite Model Requirements

The `NLClassifier` expects a TensorFlow Lite model with specific input and output tensor specifications:

### Input Tensor Requirements:
- **Type**: `kTfLiteString` for direct string input, or `kTfLiteInt32` for tokenized indices
- If using tokenized indices, a RegexTokenizer must be set up in the input tensor's metadata

### Output Tensors Requirements:
- **Score Tensor**: Contains classification scores for each class
  - **Types**: `kTfLiteUInt8`, `kTfLiteInt8`, `kTfLiteInt16`, `kTfLiteFloat32`, `kTfLiteFloat64`, or `kTfLiteBool`
  - Integer types are automatically dequantized
  - Boolean values are converted to 0.0 and 1.0

- **Label Tensor** (optional):
  - **Types**: `kTfLiteString` or `kTfLiteInt32`
  - Contains class names corresponding to scores
  - If not present, score indices are used as class names
  - Ignored if output score tensor already has an associated label file

### Label Sources (in order of precedence):
1. Label file associated with output score tensor in model metadata
2. Output label tensor in the model
3. Index numbers as fallback

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:63-90](), [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java:35-63]()

## Architecture

The text classification system is built on the TensorFlow Lite Support task framework. The `NLClassifier` inherits from `BaseTaskApi` and implements a pipeline that processes text input through preprocessing, inference, and postprocessing stages.

```mermaid
classDiagram
    class BaseTaskApi {
        +Preprocess()
        +Infer()
        +Postprocess()
    }
    
    class NLClassifier {
        -RegexPreprocessor preprocessor_
        -std::vector<std::string>* labels_vector_
        -NLClassifierOptions options_
        +ClassifyText(text: string)
        +Preprocess(input_tensors, input)
        +Postprocess(output_tensors, input)
        +BuildResults(scores, labels)
        +Initialize(options)
    }
    
    class NLClassifierOptions {
        +input_tensor_index
        +output_score_tensor_index
        +output_label_tensor_index
        +input_tensor_name
        +output_score_tensor_name
        +output_label_tensor_name
    }
    
    class Category {
        +label: string
        +score: float
    }
    
    BaseTaskApi <|-- NLClassifier
    NLClassifier -- NLClassifierOptions
    NLClassifier --> Category : returns
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:90-234](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:40-59]()

## C++ API

The C++ implementation of `NLClassifier` serves as the core functionality that is wrapped by the platform-specific APIs.

### Creating an NLClassifier

There are multiple factory methods to create an `NLClassifier` instance:

```cpp
// Create from options
StatusOr<std::unique_ptr<NLClassifier>> CreateFromOptions(
    const NLClassifierOptions& options,
    std::unique_ptr<tflite::OpResolver> resolver);

// Create from buffer
StatusOr<std::unique_ptr<NLClassifier>> CreateFromBufferAndOptions(
    const char* model_buffer_data, size_t model_buffer_size,
    const NLClassifierOptions& options,
    std::unique_ptr<tflite::OpResolver> resolver);

// Create from file
StatusOr<std::unique_ptr<NLClassifier>> CreateFromFileAndOptions(
    const std::string& path_to_model, const NLClassifierOptions& options,
    std::unique_ptr<tflite::OpResolver> resolver);

// Create from file descriptor
StatusOr<std::unique_ptr<NLClassifier>> CreateFromFdAndOptions(
    int fd, const NLClassifierOptions& options,
    std::unique_ptr<tflite::OpResolver> resolver);
```

### Performing Classification

Once an `NLClassifier` is created, text can be classified using:

```cpp
// Recommended method
StatusOr<std::vector<Category>> ClassifyText(const std::string& text);

// Legacy method (does not return error status)
std::vector<Category> Classify(const std::string& text);
```

### Configuration Options

The `NLClassifierOptions` struct allows configuration of the classifier:

```cpp
struct NLClassifierOptions {
  int input_tensor_index = 0;
  int output_score_tensor_index = 0;
  int output_label_tensor_index = -1;
  std::string input_tensor_name = "INPUT";
  std::string output_score_tensor_name = "OUTPUT_SCORE";
  std::string output_label_tensor_name = "OUTPUT_LABEL";
};
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:99-134](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:295-346]()

## Java/Android API

The Java implementation of `NLClassifier` provides an Android-friendly interface to the C++ core via JNI.

### Creating an NLClassifier (Java)

```java
// Create with default options
NLClassifier classifier = NLClassifier.createFromFile(context, "model.tflite");

// Create with custom options
NLClassifierOptions options = NLClassifierOptions.builder()
    .setInputTensorName("input_text")
    .setOutputScoreTensorName("probability")
    .build();
NLClassifier classifier = NLClassifier.createFromFileAndOptions(
    context, "model.tflite", options);
    
// Create from ByteBuffer
NLClassifier classifier = NLClassifier.createFromBufferAndOptions(
    modelBuffer, options);
```

### Performing Classification (Java)

```java
List<Category> results = classifier.classify("This is a sample text to classify.");
for (Category category : results) {
    String label = category.getLabel();
    float score = category.getScore();
    // Process classification result
}
```

### Configuration Options (Java)

The `NLClassifierOptions` class provides a builder pattern for configuration:

```java
NLClassifierOptions options = NLClassifierOptions.builder()
    .setInputTensorIndex(0)
    .setOutputScoreTensorIndex(0)
    .setOutputLabelTensorIndex(-1)
    .setInputTensorName("INPUT")
    .setOutputScoreTensorName("OUTPUT_SCORE")
    .setOutputLabelTensorName("OUTPUT_LABEL")
    .setBaseOptions(baseOptions)
    .build();
```

Sources: [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java:219-330](), [tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc:94-156]()

## iOS API

The iOS implementation provides Objective-C and Swift interfaces to the C++ core.

### Creating an NLClassifier (iOS)

```objc
// Objective-C
TFLNLClassifierOptions *options = [[TFLNLClassifierOptions alloc] init];
[options setInputTensorName:@"input_text"];
[options setOutputScoreTensorName:@"probability"];

TFLNLClassifier *classifier = [TFLNLClassifier nlClassifierWithModelPath:modelPath
                                                                 options:options];
```

```swift
// Swift
let options = TFLNLClassifierOptions()
options.inputTensorName = "input_text"
options.outputScoreTensorName = "probability"

let classifier = TFLNLClassifier.nlClassifier(modelPath: modelPath, options: options)
```

### Performing Classification (iOS)

```objc
// Objective-C
NSDictionary<NSString *, NSNumber *> *results = [classifier classifyWithText:@"Sample text"];
```

```swift
// Swift
let results = classifier.classify(text: "Sample text")
for (label, score) in results {
    // Process classification result
}
```

Sources: [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h:21-85](), [tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m:39-63]()

## Tensor Identification and Selection

When a model has multiple input or output tensors, the `NLClassifier` uses a specific process to identify the appropriate tensors for classification:

```mermaid
flowchart TD
    Start["Tensor Selection Start"] --> CheckName["Check for Tensor by Name"]
    CheckName -- "Found" --> UseTensor["Use Found Tensor"]
    CheckName -- "Not Found" --> CheckIndex["Check for Tensor by Index"]
    CheckIndex -- "Valid Index" --> UseTensor
    CheckIndex -- "Invalid Index" --> Error["Error: Tensor Not Found"]
    
    subgraph "Tensor Search Priority"
        A["1. Metadata Tensor Name
        (if metadata present)"]
        B["2. Model Tensor Name"]
        C["3. Tensor Index (fallback)"]
    end
```

The search order is:
1. First by name in metadata (if metadata is present)
2. Then by name in the model tensors
3. Finally by index (if name not found)

This allows flexibility in model design while maintaining a consistent API.

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:182-219](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:211-256]()

## Internal Processing Pipeline

The `NLClassifier` implements a three-stage processing pipeline:

### 1. Preprocessing
The text input is processed using a `RegexPreprocessor`, which can:
- Handle direct string input
- Process tokenized indices if a RegexTokenizer is configured in the model metadata

### 2. Inference
The preprocessed input is passed to the TensorFlow Lite model for inference.

### 3. Postprocessing
The model output is processed to generate user-friendly results:
- Scores are extracted from the output score tensor
- Labels are obtained from (in order of priority):
  - Label file in metadata
  - Output label tensor
  - Indices (as fallback)
- Scores are dequantized if needed (for integer types)
- Boolean scores are converted to 0.0 or 1.0
- Results are packaged as `Category` objects with labels and scores

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:129-188]()

## Usage Example

Here's a complete example of using the `NLClassifier` in C++:

```cpp
// Create NLClassifier from a model file
auto classifier_or = NLClassifier::CreateFromFileAndOptions(
    "path/to/model.tflite", 
    NLClassifierOptions{
        .input_tensor_name = "input_text",
        .output_score_tensor_name = "probability"
    });

if (!classifier_or.ok()) {
    std::cerr << "Error creating classifier: " << classifier_or.status().message() << std::endl;
    return;
}

auto classifier = std::move(classifier_or.value());

// Classify text
auto results_or = classifier->ClassifyText("This is a sample text to classify.");
if (!results_or.ok()) {
    std::cerr << "Error classifying text: " << results_or.status().message() << std::endl;
    return;
}

// Process results
for (const auto& category : results_or.value()) {
    std::cout << "Label: " << category.label << ", Score: " << category.score << std::endl;
}
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:136-142](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:116-127]()

## Integration with TFLite Support Architecture

The text classification functionality integrates with the broader TensorFlow Lite Support architecture:

```mermaid
graph TD
    subgraph "Core Framework"
        BaseTaskAPI["BaseTaskAPI"] --> NLClassifier["NLClassifier (C++)"]
    end
    
    subgraph "Platform Adapters"
        NLClassifier --> Cpp["C++ API"]
        NLClassifier --> JNI["JNI Layer"]
        NLClassifier --> C_Bridge["C/Objective-C Bridge"]
        JNI --> Java["Java/Android API"]
        C_Bridge --> iOS["iOS API"]
    end
    
    subgraph "Application Layer"
        Cpp --> CppApp["C++ Application"]
        Java --> AndroidApp["Android Application"]
        iOS --> iOSApp["iOS Application"] 
    end
```

The `NLClassifier` follows the common pattern in the TFLite Support library:
1. Core implementation in C++
2. Platform adapters for different environments
3. Consistent API design across platforms

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD:11-43](), [tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc:94-156]()

## Performance Considerations

When using the `NLClassifier`, consider the following performance aspects:

| Consideration | Description |
|---------------|-------------|
| **Model Size** | Smaller models load faster but may be less accurate. |
| **Tensor Types** | Quantized models (INT8/UINT8) are more efficient but may have slightly lower accuracy. |
| **Label Handling** | Metadata-embedded labels are more efficient than separate label tensors. |
| **Input Preprocessing** | Using a model with built-in tokenization is more efficient than separate tokenization. |

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:174-184]()

## Conclusion

The Text Classification system in TensorFlow Lite Support provides a versatile, cross-platform solution for categorizing text. The `NLClassifier` handles the full pipeline from text input to classification results, supporting various model configurations and platform-specific adaptations.

By following the model requirements and using the provided APIs, developers can easily integrate text classification capabilities into their applications across C++, Java/Android, and iOS platforms.

---

# Page: Text Embedding & Searching

# Text Embedding & Searching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py)
- [tensorflow_lite_support/python/task/text/BUILD](tensorflow_lite_support/python/task/text/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/BUILD](tensorflow_lite_support/python/task/text/pybinds/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc](tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc)
- [tensorflow_lite_support/python/task/text/text_searcher.py](tensorflow_lite_support/python/task/text/text_searcher.py)
- [tensorflow_lite_support/python/task/vision/image_searcher.py](tensorflow_lite_support/python/task/vision/image_searcher.py)
- [tensorflow_lite_support/python/test/task/text/BUILD](tensorflow_lite_support/python/test/task/text/BUILD)
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py](tensorflow_lite_support/python/test/task/text/text_searcher_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py](tensorflow_lite_support/python/test/task/vision/image_searcher_test.py)

</details>



## Purpose and Scope

This document describes the Text Embedding & Searching system within the TensorFlow Lite Support repository. The system enables developers to perform semantic text search by extracting embeddings from text inputs and finding similar text using nearest-neighbor search. This functionality is useful for applications like semantic search, document retrieval, and recommendation systems.

For text classification tasks, see [Text Classification](#4.1).

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:51-55]()

## System Architecture

The Text Embedding & Searching system consists of two main components:

1. **Text Embedder** - Extracts embedding vectors from text
2. **Text Searcher** - Performs nearest-neighbor search using the embedding vectors

```mermaid
graph TD
    subgraph "Text Embedding & Search System"
        TextInput["Text Input"] --> TextEmbedder["TextEmbedder"]
        TextEmbedder --> EmbeddingVector["Embedding Vector"]
        EmbeddingVector --> TextSearcher["TextSearcher"]
        IndexFile["ScaNN Index File"] --> TextSearcher
        TextSearcher --> SearchResults["Search Results<br/>(Nearest Neighbors)"]
    end

    subgraph "Configuration"
        BaseOptions["BaseOptions"]
        EmbeddingOptions["EmbeddingOptions<br/>- l2_normalize<br/>- quantize"]
        SearchOptions["SearchOptions<br/>- index_file<br/>- max_results"]
    end

    BaseOptions --> TextEmbedder
    BaseOptions --> TextSearcher
    EmbeddingOptions --> TextEmbedder
    EmbeddingOptions --> TextSearcher
    SearchOptions --> TextSearcher

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TextEmbedder,TextSearcher,IndexFile component;
```

**Diagram: Text Embedding & Searching Architecture**

Sources:
- [tensorflow_lite_support/python/task/text/text_searcher.py:31-47]()
- [tensorflow_lite_support/python/task/text/text_searcher.py:51-55]()

## TextSearcher Component

The `TextSearcher` class is the main component for performing text search operations. It works by extracting embedding vectors from input text and then searching for similar embeddings in a pre-built index.

```mermaid
classDiagram
    class TextSearcher {
        -_options: TextSearcherOptions
        -_searcher: _CppTextSearcher
        +create_from_file(model_file_path, index_file_path): TextSearcher
        +create_from_options(options): TextSearcher
        +search(text): SearchResult
        +get_user_info(): string
    }

    class TextSearcherOptions {
        +base_options: BaseOptions
        +embedding_options: EmbeddingOptions
        +search_options: SearchOptions
    }

    class SearchResult {
        +nearest_neighbors: List[NearestNeighbor]
    }

    class NearestNeighbor {
        +metadata: bytearray
        +distance: float
    }

    TextSearcher --> TextSearcherOptions: uses
    TextSearcher --> SearchResult: returns
    SearchResult --> NearestNeighbor: contains
```

**Diagram: TextSearcher Class Structure**

Sources:
- [tensorflow_lite_support/python/task/text/text_searcher.py:31-47]()
- [tensorflow_lite_support/python/task/text/text_searcher.py:50-138]()
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:26-67]()
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:68-107]()

### Configuration Options

The `TextSearcher` can be configured using the following options:

#### Base Options
These specify how to load the model:
- `file_name`: Path to the model file
- `file_content`: Raw content of the model file

#### Embedding Options
These control how embeddings are processed:
- `l2_normalize`: Whether to L2-normalize the embedding vectors
- `quantize`: Whether to quantize the embedding vectors (not allowed in searchers)

#### Search Options
These control how search is performed:
- `index_file_name`: Path to the index file
- `index_file_content`: Raw content of the index file
- `max_results`: Maximum number of nearest neighbors to return (default: 5)

Sources:
- [tensorflow_lite_support/python/task/text/text_searcher.py:31-47]()
- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py:28-51]()

## Search Process

The search process involves the following steps:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TS as "TextSearcher"
    participant TLE as "TFLite Engine"
    participant EMB as "Embedding Extractor"
    participant IDX as "ScaNN Index"

    App->>TS: create_from_file(model_path, index_path)
    TS->>TLE: Load model
    TS->>IDX: Load index
    App->>TS: search("The weather was excellent.")
    TS->>EMB: Extract embedding
    EMB->>TS: Return embedding vector
    TS->>IDX: Find nearest neighbors
    IDX->>TS: Return nearest neighbors
    TS->>App: Return SearchResult
```

**Diagram: Text Search Process Flow**

Sources:
- [tensorflow_lite_support/python/task/text/text_searcher.py:108-125]()
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:235-242]()

### Search Result

The search operation returns a `SearchResult` object containing a list of `NearestNeighbor` objects. Each `NearestNeighbor` contains:

- `metadata`: User-defined metadata about the result (e.g., text string, ID)
- `distance`: Distance score indicating similarity (lower is better)

| Field | Type | Description |
|-------|------|-------------|
| metadata | bytearray | User-defined metadata (e.g., text, ID) |
| distance | float | Similarity score (lower values indicate higher similarity) |

Sources:
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:26-67]()
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:68-107]()

## Supported Models and Indices

The system supports various text embedding models, including:

1. **Regex-based Embeddings** - Simple pattern-based text embeddings
2. **MobileBERT Embeddings** - Light-weight BERT embeddings for mobile applications
3. **Universal Sentence Encoder** - General-purpose sentence embeddings

Each model requires a corresponding index file built using ScaNN (Scalable Nearest Neighbors), which is used to efficiently search through the embedding space.

Sources:
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:36-39]()
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:73-76]()
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:92-95]()

## Usage Examples

### Basic Usage

```python
# Create a TextSearcher from a model file and index file
searcher = TextSearcher.create_from_file(
    model_file_path="/path/to/embedding_model.tflite",
    index_file_path="/path/to/index.ldb"
)

# Search for similar text
search_result = searcher.search("The weather was excellent.")

# Process the results
for neighbor in search_result.nearest_neighbors:
    print(f"Result: {neighbor.metadata.decode()}, Distance: {neighbor.distance}")
```

### Using Advanced Options

```python
from tensorflow_lite_support.python.task.core import base_options as base_options_module
from tensorflow_lite_support.python.task.processor.proto import embedding_options_pb2
from tensorflow_lite_support.python.task.processor.proto import search_options_pb2
from tensorflow_lite_support.python.task.text import text_searcher

# Create options
base_options = base_options_module.BaseOptions(file_name="/path/to/model.tflite")
embedding_options = embedding_options_pb2.EmbeddingOptions(l2_normalize=True)
search_options = search_options_pb2.SearchOptions(
    index_file_name="/path/to/index.ldb", 
    max_results=10
)

# Create searcher options
options = text_searcher.TextSearcherOptions(
    base_options=base_options,
    embedding_options=embedding_options,
    search_options=search_options
)

# Create searcher
searcher = text_searcher.TextSearcher.create_from_options(options)

# Perform search
result = searcher.search("Your query text")
```

Sources:
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:136-141]()
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:312-318]()

## Integration with TFLite Support System

The Text Embedding & Searching system integrates with the broader TensorFlow Lite Support architecture as follows:

```mermaid
graph TD
    subgraph "TensorFlow Lite Support"
        subgraph "Task Libraries"
            TextTasks["Text Tasks"]
            TextSearcher["TextSearcher"]
            TextEmbedder["TextEmbedder"]
            NLClassifier["NLClassifier"]
        end

        subgraph "Core Framework"
            TFLiteEngine["TFLite Engine"]
            BaseTaskAPI["Base Task API"]
            ProcessorSystem["Processor System"]
        end

        subgraph "Platform Adapters"
            CppAPI["C++ APIs"]
            PythonAPI["Python APIs"]
            JavaAPI["Java/Android APIs"]
        end
    end

    TextTasks --> TextSearcher
    TextTasks --> TextEmbedder
    TextTasks --> NLClassifier

    TextSearcher --> BaseTaskAPI
    TextEmbedder --> BaseTaskAPI
    BaseTaskAPI --> TFLiteEngine
    BaseTaskAPI --> ProcessorSystem

    TextSearcher --> CppAPI
    TextSearcher --> PythonAPI
    TextSearcher --> JavaAPI
    
    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class TextSearcher,TextEmbedder current;
```

**Diagram: Text Embedding & Searching in TFLite Support Architecture**

Sources:
- [tensorflow_lite_support/python/task/text/pybinds/BUILD:26-39]()
- [tensorflow_lite_support/python/task/text/BUILD:21-34]()

## Implementation Details

### C++ to Python Binding

The Python `TextSearcher` class is a wrapper around a C++ implementation, using pybind11 for binding:

```mermaid
graph LR
    subgraph "Python Layer"
        PyTextSearcher["TextSearcher (Python)"]
        PyOptions["TextSearcherOptions"]
        PySearchResult["SearchResult"]
    end

    subgraph "C++ Implementation"
        CppTextSearcher["TextSearcher (C++)"]
        CppBaseOptions["BaseOptions"]
        CppEmbeddingOptions["EmbeddingOptions"]
        CppSearchOptions["SearchOptions"]
    end

    PyTextSearcher -->|"create_from_options()"| CppTextSearcher
    PyOptions -->|"to_pb2()"| CppBaseOptions
    PyOptions -->|"to_pb2()"| CppEmbeddingOptions
    PyOptions -->|"to_pb2()"| CppSearchOptions
    
    CppTextSearcher -->|"Search()"| PySearchResult
```

**Diagram: Python to C++ Interface**

Sources:
- [tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc:39-73]()
- [tensorflow_lite_support/python/task/text/text_searcher.py:56-62]()

## Performance Considerations

When using the Text Embedding & Searching system, consider the following performance aspects:

1. **Model Size** - Choose an appropriate model size based on your needs:
   - Regex models are smallest but least powerful
   - MobileBERT models are balanced for mobile devices
   - Universal Sentence Encoder models provide highest quality embeddings but are larger

2. **Index Size** - The size of your ScaNN index will grow with the number of embeddings it contains

3. **Max Results** - Setting a lower `max_results` value can improve search speed

4. **Quantization** - Note that quantization (`embedding_options.quantize=True`) is not allowed in searchers

Sources:
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:212-220]()
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:327-342]()

## Conclusion

The Text Embedding & Searching system in TensorFlow Lite Support provides efficient and easy-to-use APIs for semantic text search in edge applications. By extracting text embeddings and using nearest-neighbor search with ScaNN indices, it enables powerful semantic search capabilities that can run on-device.

---

# Page: Audio Tasks

# Audio Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



This page provides an overview of the audio-related task libraries in the TensorFlow Lite Support repository. The audio tasks are specialized implementations that allow developers to easily integrate audio processing machine learning models into their applications across multiple platforms.

## Overview of Audio Tasks

The TensorFlow Lite Support repository provides two main audio task implementations:
1. **Audio Classifier** - For classifying audio samples into predefined categories
2. **Audio Embedder** - For extracting feature vectors (embeddings) from audio samples

These tasks follow the same architecture pattern as other modality-specific tasks in the repository (Vision Tasks and Text Tasks) by building on a common Base Task API.

```mermaid
graph TD
    subgraph "TFLite Support Architecture"
        BaseTaskAPI["Base Task API"]
        TFLiteEngine["TFLite Engine"]
        ProcessorSystem["Processor System"]
        
        TFLiteEngine --> BaseTaskAPI
        ProcessorSystem --> BaseTaskAPI
        
        BaseTaskAPI --> AudioTasks["Audio Tasks"]
        
        AudioTasks --> AudioClassifier["AudioClassifier"]
        AudioTasks --> AudioEmbedder["AudioEmbedder"]
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

## Audio Task Components

Both audio tasks share common components and patterns for processing audio data. The following diagram shows the key components involved in audio tasks:

```mermaid
graph TD
    subgraph "Audio Task Components"
        AudioModel["TFLite Audio Model"]
        
        subgraph "Input Processing"
            TensorAudio["TensorAudio"]
            AudioRecord["AudioRecord"]
            AudioBuffer["AudioBuffer"]
        end
        
        subgraph "Task Classes"
            AudioClassifier["AudioClassifier"]
            AudioEmbedder["AudioEmbedder"]
        end
        
        subgraph "Options"
            BaseOptions["BaseOptions"]
            ClassificationOptions["ClassificationOptions"]
            EmbeddingOptions["EmbeddingOptions"]
        end
        
        subgraph "Results"
            ClassificationResult["ClassificationResult"]
            EmbeddingResult["EmbeddingResult"]
        end
        
        AudioRecord -->|"Provides data to"| TensorAudio
        TensorAudio -->|"Input for"| AudioClassifier
        TensorAudio -->|"Input for"| AudioEmbedder
        AudioBuffer -->|"C++ representation"| TensorAudio
        
        BaseOptions -->|"Configures"| AudioClassifier
        BaseOptions -->|"Configures"| AudioEmbedder
        ClassificationOptions -->|"Configures"| AudioClassifier
        EmbeddingOptions -->|"Configures"| AudioEmbedder
        
        AudioModel -->|"Loaded by"| AudioClassifier
        AudioModel -->|"Loaded by"| AudioEmbedder
        
        AudioClassifier -->|"Produces"| ClassificationResult
        AudioEmbedder -->|"Produces"| EmbeddingResult
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py]()

## Audio Classifier

The AudioClassifier performs audio classification using a TensorFlow Lite model. It processes audio input and returns classification results, typically containing a list of categories with confidence scores.

### Key Components

| Component | Description |
|-----------|-------------|
| `AudioClassifier` | Main class that performs classification on audio |
| `AudioClassifierOptions` | Configuration options for the classifier |
| `ClassificationResult` | Output containing classification categories and scores |
| `TensorAudio` | Container for audio data compatible with TFLite models |
| `AudioRecord` | Utility for recording audio from device microphone |

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py]()

### Creating and Using an AudioClassifier

The AudioClassifier can be created either from a model file path or from options:

```python
# Method 1: Create from file
classifier = AudioClassifier.create_from_file(model_path)

# Method 2: Create from options
base_options = BaseOptions(file_name=model_path)
options = AudioClassifierOptions(base_options=base_options)
classifier = AudioClassifier.create_from_options(options)
```

To classify audio, you first need to create a TensorAudio object using the classifier's specifications, then load audio data into it, and finally call the classify method:

```python
# Create a TensorAudio instance with the required specifications
tensor_audio = classifier.create_input_tensor_audio()

# Load audio data into tensor_audio (e.g., from a file or recording)
# ...

# Classify the audio
result = classifier.classify(tensor_audio)

# Process the classification results
for classification in result.classifications:
    for category in classification.categories:
        print(f"Label: {category.category_name}, Score: {category.score}")
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:58-150]()

### Recording Audio for Classification

AudioClassifier provides convenient methods to create an AudioRecord instance configured with the correct parameters for the model:

```python
# Create an AudioRecord instance for recording audio
record = classifier.create_audio_record()

# Start recording
record.start_recording()

# Wait for sufficient data
# ...

# Stop recording
record.stop_recording()

# Get the recorded audio
tensor_audio = classifier.create_input_tensor_audio()
record.load_audio_data(tensor_audio)

# Classify
result = classifier.classify(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-115]()

## Audio Embedder

The AudioEmbedder extracts feature vectors (embeddings) from audio input using a TensorFlow Lite model. These embeddings capture semantic information from the audio and can be used for various downstream tasks such as similarity matching, clustering, or search.

### Key Components

| Component | Description |
|-----------|-------------|
| `AudioEmbedder` | Main class that performs embedding extraction from audio |
| `AudioEmbedderOptions` | Configuration options for the embedder |
| `EmbeddingResult` | Output containing embedding vectors |
| `FeatureVector` | Representation of the embedding feature vector |
| `TensorAudio` | Container for audio data compatible with TFLite models |
| `AudioRecord` | Utility for recording audio from device microphone |

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

### Creating and Using an AudioEmbedder

The AudioEmbedder can be created either from a model file path or from options:

```python
# Method 1: Create from file
embedder = AudioEmbedder.create_from_file(model_path)

# Method 2: Create from options
base_options = BaseOptions(file_name=model_path)
embedding_options = EmbeddingOptions(l2_normalize=True, quantize=False)
options = AudioEmbedderOptions(
    base_options=base_options,
    embedding_options=embedding_options
)
embedder = AudioEmbedder.create_from_options(options)
```

To extract embeddings from audio:

```python
# Create a TensorAudio instance with the required specifications
tensor_audio = embedder.create_input_tensor_audio()

# Load audio data into tensor_audio (e.g., from a file or recording)
# ...

# Extract embedding
result = embedder.embed(tensor_audio)

# Access the embedding vectors
embedding = result.embeddings[0]
feature_vector = embedding.feature_vector
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:57-132](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:101-146]()

### Computing Similarity Between Audio Samples

A common use case for audio embeddings is to compute the similarity between different audio samples:

```python
# Extract embeddings from two audio samples
result1 = embedder.embed(tensor_audio1)
result2 = embedder.embed(tensor_audio2)

# Compute cosine similarity between the embeddings
similarity = embedder.cosine_similarity(
    result1.embeddings[0].feature_vector,
    result2.embeddings[0].feature_vector
)

# Similarity score between -1 (completely different) and 1 (identical)
print(f"Similarity: {similarity}")
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:133-136](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:147-162]()

### Embedding Options

The AudioEmbedder supports additional configuration options that affect how embeddings are generated:

| Option | Description | Default |
|--------|-------------|---------|
| `l2_normalize` | Normalize embedding vectors to unit length (L2 norm = 1) | `False` |
| `quantize` | Quantize embedding values from float to uint8 for more efficient storage and comparison | `False` |

Sources: [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:101-129]()

## Audio Data Handling

Both audio tasks rely on common classes for handling audio data. The following diagram illustrates the audio data processing pipeline:

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        AudioSource["Audio Source"]
        AudioRecord["AudioRecord"]
        TensorAudio["TensorAudio"]
        AudioBuffer["AudioBuffer"]
        Task["AudioClassifier/AudioEmbedder"]
        TFLiteModel["TFLite Model"]
        Result["ClassificationResult/EmbeddingResult"]
        
        AudioSource -->|"Recording"| AudioRecord
        AudioRecord -->|"Fills"| TensorAudio
        TensorAudio -->|"Contains"| AudioBuffer
        AudioBuffer -->|"Input to"| Task
        Task -->|"Uses"| TFLiteModel
        TFLiteModel -->|"Produces"| Result
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-115](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:95-113]()

### TensorAudio

TensorAudio is a container class for audio data that is compatible with TensorFlow Lite models. It stores the audio data in a format that can be directly used by the model.

```python
# Create a TensorAudio instance with specific format and buffer size
audio_format = AudioFormat(channels=1, sample_rate=16000)
tensor_audio = TensorAudio(audio_format, buffer_size=16000)  # 1 second of audio at 16kHz

# Load audio data from a file
tensor_audio.load_from_file("audio.wav")

# Or load from an AudioRecord
record = AudioRecord(channels=1, sampling_rate=16000, buffer_size=16000)
record.start_recording()
# ... wait for recording ...
record.stop_recording()
record.load_audio_data(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:97-106](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:95-104]()

### AudioRecord

AudioRecord provides a convenient way to record audio from the device microphone with the specific configuration required by the model:

```python
# Create an AudioRecord instance
record = AudioRecord(channels=1, sampling_rate=16000, buffer_size=16000)

# Start recording
record.start_recording()

# Wait for sufficient data
# ...

# Stop recording
record.stop_recording()

# Load the recorded audio into a TensorAudio instance
tensor_audio = TensorAudio(audio_format, buffer_size=16000)
record.load_audio_data(tensor_audio)
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:107-115](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:105-113]()

## Integration with Other TFLite Support Components

Audio Tasks are designed to integrate seamlessly with other components in the TensorFlow Lite Support repository:

```mermaid
graph TD
    subgraph "Cross-Platform Integration"
        CppCore["C++ Core Implementation"]
        AudioClassifierCpp["C++ AudioClassifier"]
        AudioEmbedderCpp["C++ AudioEmbedder"]
        
        PyBindings["Python Bindings"]
        AudioClassifierPy["Python AudioClassifier"]
        AudioEmbedderPy["Python AudioEmbedder"]
        
        JNILayer["JNI Layer"]
        AudioClassifierJava["Java/Android AudioClassifier"]
        AudioEmbedderJava["Java/Android AudioEmbedder"]
        
        iOSLayer["iOS Layer"]
        AudioClassifieriOS["iOS AudioClassifier"]
        AudioEmbedderiOS["iOS AudioEmbedder"]
        
        CppCore --> AudioClassifierCpp
        CppCore --> AudioEmbedderCpp
        
        AudioClassifierCpp --> PyBindings
        AudioEmbedderCpp --> PyBindings
        
        PyBindings --> AudioClassifierPy
        PyBindings --> AudioEmbedderPy
        
        AudioClassifierCpp --> JNILayer
        AudioEmbedderCpp --> JNILayer
        
        JNILayer --> AudioClassifierJava
        JNILayer --> AudioEmbedderJava
        
        AudioClassifierCpp --> iOSLayer
        AudioEmbedderCpp --> iOSLayer
        
        iOSLayer --> AudioClassifieriOS
        iOSLayer --> AudioEmbedderiOS
    end
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py](), [tensorflow_lite_support/python/task/audio/audio_embedder.py]()

The Audio Tasks are implemented as part of the cross-platform architecture of TensorFlow Lite Support:

1. The core implementation is in C++
2. Python bindings provide the Python API (shown in this document)
3. JNI implementations provide the Java/Android API
4. Objective-C++ bridges provide the iOS API

This allows the same underlying implementation to be used across different platforms while providing idiomatic APIs for each platform.

## Key Considerations for Using Audio Tasks

When working with Audio Tasks, consider the following:

1. **Model Requirements**: Audio models have specific input requirements (channels, sample rate, buffer size). The `required_audio_format` and `required_input_buffer_size` properties help you determine these requirements.

2. **Audio Format Compatibility**: Make sure your audio data matches the format required by the model. The `create_input_tensor_audio()` method creates a TensorAudio instance with the correct format.

3. **Memory Management**: Audio data can be large. Be mindful of memory usage, especially on mobile devices.

4. **Real-time Processing**: For real-time applications, consider using smaller models or processing in chunks to reduce latency.

5. **Post-processing**: Results may need additional processing to be useful in your application (e.g., filtering based on confidence scores).

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:139-150](), [tensorflow_lite_support/python/task/audio/audio_embedder.py:155-167]()

## Summary

Audio Tasks in TensorFlow Lite Support provide ready-to-use, cross-platform implementations for common audio processing tasks. The AudioClassifier allows you to classify audio into categories, while the AudioEmbedder extracts feature vectors that capture semantic information from audio. Both tasks share common components for handling audio data and follow the same pattern for creation and usage.

By using these task libraries, you can easily integrate audio processing capabilities into your applications without having to implement the complex pre/post-processing typically required for audio ML models.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/c/task/processor/BUILD](tensorflow_lite_support/c/task/processor/BUILD)
- [tensorflow_lite_support/c/task/processor/bounding_box.h](tensorflow_lite_support/c/task/processor/bounding_box.h)
- [tensorflow_lite_support/c/task/processor/classification_options.h](tensorflow_lite_support/c/task/processor/classification_options.h)
- [tensorflow_lite_support/c/task/processor/classification_result.cc](tensorflow_lite_support/c/task/processor/classification_result.cc)
- [tensorflow_lite_support/c/task/processor/classification_result.h](tensorflow_lite_support/c/task/processor/classification_result.h)
- [tensorflow_lite_support/c/task/vision/BUILD](tensorflow_lite_support/c/task/vision/BUILD)
- [tensorflow_lite_support/c/task/vision/core/BUILD](tensorflow_lite_support/c/task/vision/core/BUILD)
- [tensorflow_lite_support/c/task/vision/core/frame_buffer.h](tensorflow_lite_support/c/task/vision/core/frame_buffer.h)
- [tensorflow_lite_support/c/task/vision/image_classifier.cc](tensorflow_lite_support/c/task/vision/image_classifier.cc)
- [tensorflow_lite_support/c/task/vision/image_classifier.h](tensorflow_lite_support/c/task/vision/image_classifier.h)
- [tensorflow_lite_support/c/task/vision/utils/BUILD](tensorflow_lite_support/c/task/vision/utils/BUILD)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h)
- [tensorflow_lite_support/c/test/task/vision/BUILD](tensorflow_lite_support/c/test/task/vision/BUILD)
- [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc](tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc)
- [tensorflow_lite_support/ios/sources/TFLCommonUtils.h](tensorflow_lite_support/ios/sources/TFLCommonUtils.h)
- [tensorflow_lite_support/ios/sources/TFLCommonUtils.m](tensorflow_lite_support/ios/sources/TFLCommonUtils.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java)
- [tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc](tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/BUILD](tensorflow_lite_support/java/src/native/task/vision/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD](tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc](tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/detector/BUILD](tensorflow_lite_support/java/src/native/task/vision/detector/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc](tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.h](tensorflow_lite_support/java/src/native/task/vision/jni_utils.h)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD](tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc](tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc)

</details>



This page explains how the TensorFlow Lite Support library provides cross-platform compatibility across multiple programming environments. The library uses a layered architecture to maintain a single core C++ implementation while exposing platform-specific APIs for C/C++, Python, Java/Android, and iOS platforms.

## Architecture Overview

The TFLite Support platform architecture follows a layered design that enables code reuse while providing idiomatic APIs for each supported platform.

```mermaid
flowchart TD
    subgraph "Core Implementation Layer"
        Core["C++ Implementation
        tensorflow_lite_support/cc/task/*"]
    end
    
    subgraph "ABI Stability Layer"
        CAPI["C API
        tensorflow_lite_support/c/task/*"]
    end
    
    subgraph "Platform-Specific API Layers"
        Java["Java/Android API
        tensorflow_lite_support/java/src/java/*"]
        iOS["iOS API
        tensorflow_lite_support/ios/task/*"]
        Python["Python API
        tensorflow_lite_support/python/*"]
        CPP["C++ API
        Direct usage of Core"]
    end
    
    Core --> CAPI
    CAPI --> Java
    CAPI --> iOS
    CAPI --> Python
    Core --> CPP
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc](tensorflow_lite_support/c/task/vision/image_classifier.cc), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m), [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java)

## Cross-Platform Implementation Strategy

The TFLite Support library uses a common C++ core implementation with various platform-specific bindings:

```mermaid
flowchart TD
    subgraph "Common C++ Core"
        CoreClasses["Core Task Classes
        (ImageClassifier, ObjectDetector, etc.)"]
    end
    
    subgraph "C API Layer"
        CStructs["C Structures 
        (TfLiteImageClassifier, TfLiteObjectDetector)"]
        CFunctions["C Functions
        (TfLiteImageClassifierFromOptions, etc.)"]
    end
    
    subgraph "Platform Bindings"
        JNI["JNI Bindings
        (image_classifier_jni.cc)"]
        ObjC["Objective-C++ Bridge
        (TFLImageClassifier.m)"]
        PyBinds["Python Bindings"]
    end
    
    subgraph "Platform APIs"
        JavaAPI["Java Classes
        (ImageClassifier.java)"]
        iOSAPI["iOS Classes
        (TFLImageClassifier.h)"]
        PythonAPI["Python Classes"]
    end
    
    CoreClasses --> CStructs
    CoreClasses --> CFunctions
    CStructs --> JNI
    CFunctions --> JNI
    CStructs --> ObjC
    CFunctions --> ObjC
    CStructs --> PyBinds
    CFunctions --> PyBinds
    
    JNI --> JavaAPI
    ObjC --> iOSAPI
    PyBinds --> PythonAPI
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h](tensorflow_lite_support/c/task/vision/image_classifier.h), [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc)

## C and C++ APIs

At the core of the platform support is the direct C++ implementation and a C API layer that provides ABI stability.

### Core C++ Implementation

The core implementation in C++ provides the foundation for all platform-specific APIs. It is organized into task-specific classes that handle model loading, inference, and result processing.

```mermaid
classDiagram
    class ImageClassifier {
        -unique_ptr~Interpreter~ interpreter
        +static CreateFromOptions()
        +Classify(FrameBuffer)
    }
    
    class ObjectDetector {
        -unique_ptr~Interpreter~ interpreter
        +static CreateFromOptions()
        +Detect(FrameBuffer)
    }
    
    class ImageSegmenter {
        -unique_ptr~Interpreter~ interpreter
        +static CreateFromOptions()
        +Segment(FrameBuffer)
    }
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc](tensorflow_lite_support/c/task/vision/image_classifier.cc)

### C API Layer

The C API serves as a stable ABI boundary, ensuring binary compatibility across different versions and compilers. It wraps the C++ implementation in C functions and structures.

Key components of the C API include:

- C structs representing objects (e.g., `TfLiteImageClassifier`, `TfLiteObjectDetector`)
- C functions for creation and operations (e.g., `TfLiteImageClassifierFromOptions`)
- Type-safe error handling through the `TfLiteSupportError` structure

Example from `image_classifier.h`:

```mermaid
classDiagram
    class TfLiteImageClassifier {
        +TfLiteImageClassifierOptions options
    }
    
    class TfLiteImageClassifierOptions {
        +TfLiteClassificationOptions classification_options
        +TfLiteBaseOptions base_options
    }
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h:96-101](tensorflow_lite_support/c/task/vision/image_classifier.h:96-101), [tensorflow_lite_support/c/task/vision/BUILD](tensorflow_lite_support/c/task/vision/BUILD)

## Java and Android API

The Java/Android API provides an idiomatic Java interface for Android developers.

### Java API Design

The Java API follows standard Java conventions and provides a builder pattern for configuration:

```mermaid
classDiagram
    class ImageClassifier {
        +static createFromFile(Context, String)
        +static createFromFileAndOptions(Context, String, Options)
        +List~Classifications~ classify(TensorImage)
    }
    
    class ImageClassifierOptions {
        -BaseOptions baseOptions
        -String displayNamesLocale
        -int maxResults
        +static Builder builder()
    }
    
    class Builder {
        +setBaseOptions(BaseOptions)
        +setDisplayNamesLocale(String)
        +setMaxResults(int)
        +build()
    }
    
    ImageClassifier -- ImageClassifierOptions
    ImageClassifierOptions -- Builder
```

Sources: [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-229](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-229)

### JNI Bridge

The Java API calls into native code using JNI. This is implemented in C++ files that handle the conversion between Java and C++ types:

```mermaid
sequenceDiagram
    participant Java as "Java ImageClassifier"
    participant JNI as "JNI Layer"
    participant C as "C++ ImageClassifier"
    
    Java->>JNI: createFromFileAndOptions()
    JNI->>JNI: ConvertToProtoOptions()
    JNI->>C: ImageClassifier::CreateFromOptions()
    C-->>JNI: Return native handle
    JNI-->>Java: Return Java ImageClassifier
    
    Java->>JNI: classify(TensorImage)
    JNI->>C: Classify(FrameBuffer)
    C-->>JNI: Return ClassificationResult
    JNI->>JNI: ConvertToClassificationResults()
    JNI-->>Java: Return Java Classifications
```

Sources: [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:175-248](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:175-248), [tensorflow_lite_support/java/src/native/task/vision/BUILD](tensorflow_lite_support/java/src/native/task/vision/BUILD)

## iOS API

The iOS API provides Objective-C and Swift interfaces for iOS developers.

### Objective-C and Swift API Design

The iOS API follows standard Cocoa design patterns:

```mermaid
classDiagram
    class TFLImageClassifier {
        -TfLiteImageClassifier* imageClassifier
        +imageClassifierWithOptions:error:
        +classifyWithGMLImage:error:
    }
    
    class TFLImageClassifierOptions {
        +TFLBaseOptions* baseOptions
        +TFLClassificationOptions* classificationOptions
        +initWithModelPath:
    }
    
    TFLImageClassifier -- TFLImageClassifierOptions
```

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:62-125](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:62-125), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:53-161](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:53-161)

### C API Bridge for iOS

The iOS implementation calls into the C API instead of directly using JNI:

```mermaid
sequenceDiagram
    participant Swift as "Swift/Objective-C"
    participant ObjC as "Objective-C Implementation"
    participant C as "C API"
    participant CPP as "C++ Core"
    
    Swift->>ObjC: imageClassifierWithOptions:error:
    ObjC->>ObjC: Convert options to C options
    ObjC->>C: TfLiteImageClassifierFromOptions()
    C->>CPP: ImageClassifier::CreateFromOptions()
    CPP-->>C: Return pointer to C++ ImageClassifier
    C-->>ObjC: Return TfLiteImageClassifier*
    ObjC-->>Swift: Return TFLImageClassifier
    
    Swift->>ObjC: classifyWithGMLImage:error:
    ObjC->>ObjC: Convert GMLImage to TfLiteFrameBuffer
    ObjC->>C: TfLiteImageClassifierClassify()
    C->>CPP: classifier->Classify()
    CPP-->>C: Return ClassificationResult
    C-->>ObjC: Return TfLiteClassificationResult*
    ObjC->>ObjC: Convert to TFLClassificationResult
    ObjC-->>Swift: Return TFLClassificationResult
```

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:76-105](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:76-105), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:107-161](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:107-161)

## Cross-Platform Data Types

One of the key challenges in supporting multiple platforms is handling different data types. The library includes utilities for converting between platform-specific types and the core C++ types.

### Image Types

Each platform has its own image representation:

| Platform | Image Type | Conversion Mechanism |
|----------|------------|----------------------|
| C | `TfLiteFrameBuffer` | Direct access to pixel data |
| C++ | `FrameBuffer` | Core implementation |
| Java/Android | `TensorImage` or `MlImage` | JNI conversion to `FrameBuffer` |
| iOS | `GMLImage` | Conversion to `TfLiteFrameBuffer` |

Sources: [tensorflow_lite_support/c/task/vision/core/frame_buffer.h:65-77](tensorflow_lite_support/c/task/vision/core/frame_buffer.h:65-77), [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h:30-31](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h:30-31)

### Result Types

Similarly, inference results need to be converted between platforms:

| Platform | Example Result Type | Conversion Mechanism |
|----------|---------------------|----------------------|
| C | `TfLiteClassificationResult` | C struct wrapping C++ result |
| C++ | `ClassificationResult` | Core result type |
| Java/Android | `List<Classifications>` | JNI conversion |
| iOS | `TFLClassificationResult` | Conversion from C struct |

Sources: [tensorflow_lite_support/c/task/processor/classification_result.h:48-59](tensorflow_lite_support/c/task/processor/classification_result.h:48-59), [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:114-154](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:114-154)

## Platform-Specific Features and Limitations

While the core functionality is consistent across platforms, there are some platform-specific features and limitations:

### Java/Android

- Integrates with Android camera API and bitmap handling
- Provides additional Android-specific utilities
- Supports hardware acceleration via Android Neural Networks API (NNAPI)

### iOS

- Integrates with iOS image handling
- Uses Swift-friendly API design
- Supports Core ML acceleration

### C/C++

- Provides the most direct and potentially most efficient interface
- Requires manual memory management
- Enables custom integration into any C/C++ application

Sources: [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:53-57](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:53-57)

## Common Usage Patterns

Despite platform differences, the libraries maintain similar usage patterns across platforms:

1. Create options (with builder pattern in Java, initialization methods in iOS)
2. Initialize the task-specific class with options
3. Prepare input (image or other data type)
4. Run inference
5. Process results

This consistency helps developers work across multiple platforms with minimal cognitive overhead.

## Error Handling

Each platform follows idiomatic error handling approaches:

- C API: Uses explicit error pointers (`TfLiteSupportError**`)
- C++: Uses `StatusOr<T>` return values
- Java: Throws exceptions
- iOS: Uses NSError pattern

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h:160-161](tensorflow_lite_support/c/task/vision/image_classifier.h:160-161), [tensorflow_lite_support/ios/sources/TFLCommonUtils.m:43-51](tensorflow_lite_support/ios/sources/TFLCommonUtils.m:43-51)

## Example: Cross-Platform Image Classification

The following example demonstrates how the same functionality (image classification) is implemented across different platforms:

```mermaid
flowchart LR
    subgraph "C++ Implementation"
        direction TB
        CPPCreate["ImageClassifier::CreateFromOptions()"]
        CPPClassify["classifier->Classify()"]
    end
    
    subgraph "C API"
        direction TB
        CCreate["TfLiteImageClassifierFromOptions()"]
        CClassify["TfLiteImageClassifierClassify()"]
    end
    
    subgraph "Java API"
        direction TB
        JavaCreate["ImageClassifier.createFromFileAndOptions()"]
        JavaClassify["classifier.classify()"]
    end
    
    subgraph "iOS API"
        direction TB
        iOSCreate["TFLImageClassifier imageClassifierWithOptions:error:"]
        iOSClassify["[classifier classifyWithGMLImage:error:]"]
    end
    
    CPPCreate --> CCreate
    CPPClassify --> CClassify
    
    CCreate --> JavaCreate
    CClassify --> JavaClassify
    
    CCreate --> iOSCreate
    CClassify --> iOSClassify
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:110-132](tensorflow_lite_support/c/task/vision/image_classifier.cc:110-132), [tensorflow_lite_support/c/task/vision/image_classifier.cc:187-225](tensorflow_lite_support/c/task/vision/image_classifier.cc:187-225), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:66-105](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:66-105), [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:130-154](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:130-154)

## Related Pages

- For more details on the Core Architecture that powers these platform APIs, see [Core Architecture](#2)
- For specifics on C and C++ APIs, see [C and C++ APIs](#6.1)
- For details on the Python API, see [Python API](#6.2)
- For details on the Java and Android API, see [Java and Android API](#6.3)
- For details on the iOS API, see [iOS API](#6.4)

---

# Page: C and C++ APIs

# C and C++ APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/c/task/processor/BUILD](tensorflow_lite_support/c/task/processor/BUILD)
- [tensorflow_lite_support/c/task/processor/bounding_box.h](tensorflow_lite_support/c/task/processor/bounding_box.h)
- [tensorflow_lite_support/c/task/processor/classification_options.h](tensorflow_lite_support/c/task/processor/classification_options.h)
- [tensorflow_lite_support/c/task/processor/classification_result.cc](tensorflow_lite_support/c/task/processor/classification_result.cc)
- [tensorflow_lite_support/c/task/processor/classification_result.h](tensorflow_lite_support/c/task/processor/classification_result.h)
- [tensorflow_lite_support/c/task/vision/BUILD](tensorflow_lite_support/c/task/vision/BUILD)
- [tensorflow_lite_support/c/task/vision/core/BUILD](tensorflow_lite_support/c/task/vision/core/BUILD)
- [tensorflow_lite_support/c/task/vision/core/frame_buffer.h](tensorflow_lite_support/c/task/vision/core/frame_buffer.h)
- [tensorflow_lite_support/c/task/vision/image_classifier.cc](tensorflow_lite_support/c/task/vision/image_classifier.cc)
- [tensorflow_lite_support/c/task/vision/image_classifier.h](tensorflow_lite_support/c/task/vision/image_classifier.h)
- [tensorflow_lite_support/c/task/vision/utils/BUILD](tensorflow_lite_support/c/task/vision/utils/BUILD)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc)
- [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h](tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.h)
- [tensorflow_lite_support/c/test/task/vision/BUILD](tensorflow_lite_support/c/test/task/vision/BUILD)
- [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc](tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc)
- [tensorflow_lite_support/cc/task/core/base_task_api.h](tensorflow_lite_support/cc/task/core/base_task_api.h)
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

</details>



The TensorFlow Lite Support library provides C and C++ APIs that offer direct, low-level access to TensorFlow Lite models with a stable Application Binary Interface (ABI). These APIs serve as the foundation for the entire cross-platform support ecosystem while also providing native access for C and C++ applications.

For information about language-specific wrappers built on top of these APIs, see [Python API](#6.2), [Java and Android API](#6.3), and [iOS API](#6.4).

## Architecture Overview

The APIs are organized in a layered architecture where the C++ implementation provides the core functionality, and the C API acts as a wrapper with stable ABI guarantees.

### C/C++ API Architecture

```mermaid
graph TD
    subgraph "C++ Implementation"
        CPP_Core["C++ Task APIs"]
        TFLiteEngine["TFLite Engine"]
        ExternalFileHandler["External File Handler"]
        Processors["Preprocessors/Postprocessors"]
    end
    
    subgraph "C API Layer"
        C_API["C API Wrappers"]
        TFLiteFrameBuffer["TfLiteFrameBuffer"]
        ClassificationResult["TfLiteClassificationResult"]
        DetectionResult["TfLiteDetectionResult"]
        SegmentationResult["TfLiteSegmentationResult"]
    end
    
    CPP_Core --> C_API
    TFLiteEngine --> CPP_Core
    ExternalFileHandler --> TFLiteEngine
    Processors --> CPP_Core
```

The C API is implemented as a thin wrapper around the C++ implementation, with opaque struct pointers hiding the implementation details.

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.cc:97-99](), [tensorflow_lite_support/c/task/vision/utils/frame_buffer_cpp_c_utils.cc:31-55]()

## C API

The C API provides a stable ABI for TensorFlow Lite Support functionality. It leans towards simplicity and uniformity rather than convenience, as it's primarily intended to be used by language-specific wrappers or in contexts where ABI stability is critical.

### Design Principles

The C API follows these key design principles:

1. **Opaque Pointers**: Implementation details are hidden behind opaque struct pointers
2. **Error Handling**: Errors are returned through optional out parameters
3. **Explicit Memory Management**: Resources must be explicitly created and destroyed
4. **Options Pattern**: Configuration is done through options structs

### Common Usage Pattern

Using a task via the C API typically follows this sequence:

```mermaid
graph LR
    CreateOptions["Create Options"] --> SetModelPath["Set Model Path"]
    SetModelPath --> SetTaskOptions["Set Task Options"]
    SetTaskOptions --> CreateTask["Create Task Instance"]
    CreateTask --> PrepareInput["Prepare Input Data"]
    PrepareInput --> RunInference["Run Inference"]
    RunInference --> ProcessResults["Process Results"]
    ProcessResults --> CleanupResources["Cleanup Resources"]
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h:36-91](), [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc:95-125]()

### Available Task APIs

The C API provides task-specific modules for common ML tasks:

| Domain | Task | Header File | Description |
|--------|------|-------------|-------------|
| Vision | Image Classification | `task/vision/image_classifier.h` | Categorize images |
| Vision | Object Detection | `task/vision/object_detector.h` | Detect objects in images |
| Vision | Image Segmentation | `task/vision/image_segmenter.h` | Segment images into regions |
| Common | FrameBuffer | `task/vision/core/frame_buffer.h` | Handle image data |
| Common | Classification Results | `task/processor/classification_result.h` | Process classification outputs |

Sources: [tensorflow_lite_support/c/task/vision/BUILD:10-86](), [tensorflow_lite_support/c/task/processor/BUILD:1-51]()

### Example: Image Classification

Here's an example of using the Image Classifier C API:

1. Create and initialize options:

```c
// Create options with default values
TfLiteImageClassifierOptions options = TfLiteImageClassifierOptionsCreate();

// Set the model path and configure options
options.base_options.model_file.file_path = "/path/to/model.tflite";
options.classification_options.max_results = 3;
options.base_options.compute_settings.cpu_settings.num_threads = 2;

// Create the classifier (with error handling)
TfLiteSupportError* error = NULL;
TfLiteImageClassifier* classifier = 
    TfLiteImageClassifierFromOptions(&options, &error);

if (!classifier) {
    // Handle error
    printf("Error: %s\n", error->message);
    TfLiteSupportErrorDelete(error);
    return;
}
```

2. Prepare input, run inference, and process results:

```c
// Prepare input data
TfLiteFrameBuffer frame_buffer = {
    .format = kRGB,
    .orientation = kTopLeft,
    .dimension = {.width = image_width, .height = image_height},
    .buffer = image_data
};

// Run inference
TfLiteClassificationResult* result = 
    TfLiteImageClassifierClassify(classifier, &frame_buffer, &error);

if (!result) {
    // Handle error
    TfLiteSupportErrorDelete(error);
    TfLiteImageClassifierDelete(classifier);
    return;
}

// Process results
for (int i = 0; i < result->size; i++) {
    TfLiteClassifications classifications = result->classifications[i];
    for (int j = 0; j < classifications.size; j++) {
        TfLiteCategory category = classifications.categories[j];
        printf("Label: %s, Score: %f\n", category.label, category.score);
    }
}

// Clean up resources
TfLiteClassificationResultDelete(result);
TfLiteImageClassifierDelete(classifier);
```

Sources: [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc:198-223](), [tensorflow_lite_support/c/task/vision/image_classifier.cc:176-225]()

## C++ API

The C++ API provides the core implementation that powers the entire TensorFlow Lite Support library. It offers a more feature-rich and object-oriented interface with strong type safety and modern C++ idioms.

### Core Components

The C++ API is built around these core components:

1. **BaseTaskApi**: Template base class for all task APIs
2. **TfLiteEngine**: Handles model loading and inference
3. **FrameBuffer**: Represents input image data
4. **Task-specific APIs**: Implement specific vision, text, or audio tasks

### Class Hierarchy

The C++ API follows an inheritance hierarchy that enables code reuse across different ML tasks:

```mermaid
graph TD
    BaseUntypedTaskApi["BaseUntypedTaskApi"] --> BaseTaskApi["BaseTaskApi<OutputType, InputTypes...>"]
    BaseTaskApi --> BaseVisionTaskApi["BaseVisionTaskApi"]
    BaseVisionTaskApi --> ImageClassifier["ImageClassifier"]
    BaseVisionTaskApi --> ObjectDetector["ObjectDetector"]
    BaseVisionTaskApi --> ImageSegmenter["ImageSegmenter"]
    BaseVisionTaskApi --> ImageEmbedder["ImageEmbedder"]
    BaseVisionTaskApi --> ImageSearcher["ImageSearcher"]
    BaseTaskApi --> TextClassifier["TextClassifier"]
    BaseTaskApi --> AudioClassifier["AudioClassifier"]
```

The `BaseTaskApi` class is a template that defines the common interface for all task APIs, with specialized preprocessing and postprocessing for different input and output types.

Sources: [tensorflow_lite_support/cc/task/core/base_task_api.h:57-164](), [tensorflow_lite_support/cc/task/vision/core/BUILD:12-36]()

### Available Task APIs

The C++ API provides implementation for various ML tasks:

| Domain | Task | Class | Build Target |
|--------|------|-------|-------------|
| Vision | Image Classification | `ImageClassifier` | `//tensorflow_lite_support/cc/task/vision:image_classifier` |
| Vision | Object Detection | `ObjectDetector` | `//tensorflow_lite_support/cc/task/vision:object_detector` |
| Vision | Image Segmentation | `ImageSegmenter` | `//tensorflow_lite_support/cc/task/vision:image_segmenter` |
| Vision | Image Embedding | `ImageEmbedder` | `//tensorflow_lite_support/cc/task/vision:image_embedder` |
| Vision | Image Search | `ImageSearcher` | `//tensorflow_lite_support/cc/task/vision:image_searcher` |

Sources: [tensorflow_lite_support/cc/task/vision/BUILD:16-391]()

### Example: Image Classification

Here's an example of using the Image Classifier C++ API:

```cpp
// Create options
ImageClassifierOptions options;
options.mutable_base_options()->mutable_model_file()->set_file_name("/path/to/model.tflite");
options.set_max_results(3);

// Create classifier
StatusOr<std::unique_ptr<ImageClassifier>> classifier_or = 
    ImageClassifier::CreateFromOptions(options);
if (!classifier_or.ok()) {
    // Handle error
    std::cerr << "Error: " << classifier_or.status().message() << std::endl;
    return;
}
std::unique_ptr<ImageClassifier> classifier = std::move(classifier_or.value());

// Prepare input
StatusOr<FrameBuffer> frame_buffer_or = CreateFromRawBuffer(
    image_data, {width, height}, FrameBuffer::Format::kRGB);
if (!frame_buffer_or.ok()) {
    // Handle error
    return;
}
FrameBuffer frame_buffer = std::move(frame_buffer_or.value());

// Run inference
StatusOr<ClassificationResult> result_or = classifier->Classify(frame_buffer);
if (!result_or.ok()) {
    // Handle error
    return;
}
ClassificationResult result = result_or.value();

// Process results
for (const auto& classifications : result.classifications()) {
    for (const auto& cls : classifications.classes()) {
        std::cout << "Label: " << cls.class_name() 
                  << ", Score: " << cls.score() << std::endl;
    }
}
```

Sources: [tensorflow_lite_support/cc/task/vision/image_classifier.cc:50-82](), [tensorflow_lite_support/cc/task/vision/image_classifier.cc:373-385]()

## Input and Output Types

### Input Types

The primary input type for vision tasks is `FrameBuffer`, which represents image data:

| API | Input Type | Description |
|-----|------------|-------------|
| C | `TfLiteFrameBuffer` | C struct holding image data with format, dimensions, and orientation |
| C++ | `FrameBuffer` | C++ class with methods for image manipulation and conversion |

Sources: [tensorflow_lite_support/c/task/vision/core/frame_buffer.h:26-77]()

### Output Types

Each task has specialized output types:

| Task | C Output Type | C++ Output Type |
|------|---------------|----------------|
| Image Classification | `TfLiteClassificationResult` | `ClassificationResult` |
| Object Detection | `TfLiteDetectionResult` | `DetectionResult` |
| Image Segmentation | `TfLiteSegmentationResult` | `SegmentationResult` |

Sources: [tensorflow_lite_support/c/task/processor/classification_result.h:48-59]()

## Building and Linking

### Build System

The TensorFlow Lite Support library uses Bazel as its build system. C and C++ APIs are defined in BUILD files with appropriate dependencies.

### Hardware Acceleration

To use hardware acceleration delegates, you must link against the appropriate delegate plugin targets:

```
# Important note from the BUILD files:
# To use hardware acceleration delegates, you must additionally link to the 
# appropriate delegate plugin target (e.g. `gpu_plugin` for GPU) from:
# tensorflow/tensorflow/lite/acceleration/configuration/BUILD
```

Sources: [tensorflow_lite_support/cc/task/vision/BUILD:10-14](), [tensorflow_lite_support/cc/task/vision/BUILD:94-98]()

## Best Practices

### Memory Management

- Always initialize options with the provided Create functions
- Always check for errors when creating objects or running inference
- Always clean up resources with the appropriate Delete functions
- Reuse task instances for multiple inferences when possible

### Error Handling

The C API provides two error handling patterns:

1. **Simple**: Pass NULL for the error parameter and check if the returned object is NULL
2. **Detailed**: Pass a pointer to a `TfLiteSupportError*` to get detailed error information

Example:
```c
TfLiteSupportError* error = NULL;
TfLiteImageClassifier* classifier = TfLiteImageClassifierFromOptions(&options, &error);
if (!classifier) {
    // Handle error with details from error->message
    TfLiteSupportErrorDelete(error);
    return;
}
```

The C++ API uses `StatusOr<T>` for functions that can fail and return a value:

```cpp
StatusOr<ClassificationResult> result = classifier->Classify(frame_buffer);
if (!result.ok()) {
    // Handle error using result.status()
}
```

Sources: [tensorflow_lite_support/c/task/vision/image_classifier.h:137-158](), [tensorflow_lite_support/c/test/task/vision/image_classifier_test.cc:53-67]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/processor/proto/BUILD](tensorflow_lite_support/cc/task/processor/proto/BUILD)
- [tensorflow_lite_support/python/task/audio/audio_classifier.py](tensorflow_lite_support/python/task/audio/audio_classifier.py)
- [tensorflow_lite_support/python/task/audio/audio_embedder.py](tensorflow_lite_support/python/task/audio/audio_embedder.py)
- [tensorflow_lite_support/python/task/processor/proto/BUILD](tensorflow_lite_support/python/task/processor/proto/BUILD)
- [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py](tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py)
- [tensorflow_lite_support/python/task/text/text_embedder.py](tensorflow_lite_support/python/task/text/text_embedder.py)
- [tensorflow_lite_support/python/task/vision/BUILD](tensorflow_lite_support/python/task/vision/BUILD)
- [tensorflow_lite_support/python/task/vision/image_classifier.py](tensorflow_lite_support/python/task/vision/image_classifier.py)
- [tensorflow_lite_support/python/task/vision/image_embedder.py](tensorflow_lite_support/python/task/vision/image_embedder.py)
- [tensorflow_lite_support/python/task/vision/image_segmenter.py](tensorflow_lite_support/python/task/vision/image_segmenter.py)
- [tensorflow_lite_support/python/task/vision/object_detector.py](tensorflow_lite_support/python/task/vision/object_detector.py)
- [tensorflow_lite_support/python/task/vision/pybinds/BUILD](tensorflow_lite_support/python/task/vision/pybinds/BUILD)
- [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc](tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc)
- [tensorflow_lite_support/python/test/task/audio/BUILD](tensorflow_lite_support/python/test/task/audio/BUILD)
- [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py](tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py)
- [tensorflow_lite_support/python/test/task/text/text_embedder_test.py](tensorflow_lite_support/python/test/task/text/text_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/BUILD](tensorflow_lite_support/python/test/task/vision/BUILD)
- [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py](tensorflow_lite_support/python/test/task/vision/image_classifier_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py](tensorflow_lite_support/python/test/task/vision/image_embedder_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py](tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py)
- [tensorflow_lite_support/python/test/task/vision/object_detector_test.py](tensorflow_lite_support/python/test/task/vision/object_detector_test.py)

</details>



The Python API for TensorFlow Lite Support provides a user-friendly interface to access the TensorFlow Lite task libraries from Python. It enables machine learning tasks such as image classification, object detection, segmentation, and embedding generation for vision, text, and audio inputs.

This API layer is built as a wrapper around the C++ implementation using pybind11, providing Pythonic interfaces while leveraging the performance benefits of the native C++ code.

## Architecture Overview

### Python-C++ Bridge

The Python API is structured as a bridge between Python applications and the underlying C++ implementation:

```mermaid
graph TD
    subgraph "Python Application Layer"
        PyApp["Python Application"]
    end
    
    subgraph "TFLite Support Python API"
        PyTaskAPIs["Python Task APIs"]
        PyOptions["Task Options"]
        PyDataClasses["Data Classes (TensorImage, etc.)"]
        PyProtos["Protocol Buffer Wrappers"]
    end
    
    subgraph "Python-C++ Bridge"
        Pybind11["Pybind11 Bindings"]
        ProtoConversion["Protocol Buffer Conversion"]
    end
    
    subgraph "C++ Implementation"
        CppTaskAPIs["C++ Task APIs"]
        TFLiteRuntime["TFLite Runtime"]
    end
    
    PyApp --> PyTaskAPIs
    PyApp --> PyOptions
    PyApp --> PyDataClasses
    
    PyTaskAPIs --> Pybind11
    PyOptions --> ProtoConversion
    PyDataClasses --> Pybind11
    
    Pybind11 --> CppTaskAPIs
    ProtoConversion --> CppTaskAPIs
    
    CppTaskAPIs --> TFLiteRuntime
    
    ProtoConversion -.-> PyProtos
    PyProtos -.-> PyApp
```

Sources: [tensorflow_lite_support/python/task/vision/pybinds/BUILD](), [tensorflow_lite_support/python/task/vision/pybinds/_pywrap_image_segmenter.cc]()

### Component Structure

The Python API consists of these key components:

1. **Task API Classes**: High-level interfaces that provide ML functionality (e.g., `ImageClassifier`, `ObjectDetector`)
2. **Options Classes**: Configuration classes that control task behavior
3. **Data Classes**: Classes for handling input/output data (e.g., `TensorImage`) 
4. **Protocol Buffer Wrappers**: Classes that wrap C++ protocol buffers with Python-friendly interfaces

```mermaid
graph TD
    subgraph "Task APIs"
        VisionTasks["Vision Tasks<br>(ImageClassifier, ObjectDetector, etc.)"]
        TextTasks["Text Tasks<br>(TextEmbedder, etc.)"]
        AudioTasks["Audio Tasks<br>(AudioClassifier, AudioEmbedder)"]
    end
    
    subgraph "Options"
        BaseOptions["BaseOptions"]
        TaskOptions["Task-Specific Options<br>(ClassificationOptions, etc.)"]
    end
    
    subgraph "Input Types"
        TensorImage["TensorImage"]
        TextInput["Text String"]
        TensorAudio["TensorAudio"]
    end
    
    subgraph "Output Types"
        ClassificationResult["ClassificationResult"]
        DetectionResult["DetectionResult"]
        SegmentationResult["SegmentationResult"]
        EmbeddingResult["EmbeddingResult"]
    end
    
    VisionTasks --> BaseOptions
    TextTasks --> BaseOptions
    AudioTasks --> BaseOptions
    
    VisionTasks --> TaskOptions
    TextTasks --> TaskOptions
    AudioTasks --> TaskOptions
    
    VisionTasks --> TensorImage
    TextTasks --> TextInput
    AudioTasks --> TensorAudio
    
    VisionTasks --> ClassificationResult
    VisionTasks --> DetectionResult
    VisionTasks --> SegmentationResult
    VisionTasks --> EmbeddingResult
    TextTasks --> EmbeddingResult
    AudioTasks --> ClassificationResult
    AudioTasks --> EmbeddingResult
```

Sources: [tensorflow_lite_support/python/task/vision/BUILD](), [tensorflow_lite_support/python/task/processor/proto/BUILD]()

## Common Usage Pattern

All task APIs follow a consistent pattern for creation and usage:

```mermaid
sequenceDiagram
    participant App as Python Application
    participant TaskAPI as Task API
    participant CppImpl as C++ Implementation
    participant TFLite as TFLite Engine
    
    App->>TaskAPI: create_from_file() or create_from_options()
    TaskAPI->>CppImpl: Convert options to protobuf
    CppImpl->>TFLite: Load model
    TFLite-->>CppImpl: Model loaded
    CppImpl-->>TaskAPI: C++ task instance
    TaskAPI-->>App: Python task instance
    
    App->>TaskAPI: Process input (classify/detect/embed)
    TaskAPI->>CppImpl: Convert input & call method
    CppImpl->>TFLite: Run inference
    TFLite-->>CppImpl: Raw outputs
    CppImpl->>CppImpl: Post-process outputs
    CppImpl-->>TaskAPI: Return as protobuf
    TaskAPI->>TaskAPI: Convert to Python objects
    TaskAPI-->>App: Return results
```

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py](), [tensorflow_lite_support/python/task/vision/object_detector.py]()

### Creating Task Instances

Each task API provides two ways to create instances:

1. From a model file path:
```python
# Simple creation from a model file
classifier = ImageClassifier.create_from_file("model.tflite")
```

2. From options (for more configuration):
```python
# Creation with custom options
base_options = BaseOptions(file_name="model.tflite")
classification_options = ClassificationOptions(max_results=3, score_threshold=0.5)
options = ImageClassifierOptions(
    base_options=base_options,
    classification_options=classification_options
)
classifier = ImageClassifier.create_from_options(options)
```

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:58-93](), [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py:88-98]()

## Vision Task APIs

The Python API provides several vision-related task classes:

### ImageClassifier

Performs image classification on input images:

```python
from tensorflow_lite_support.python.task.vision import image_classifier
from tensorflow_lite_support.python.task.vision.core import tensor_image

# Create classifier from model file
classifier = image_classifier.ImageClassifier.create_from_file("model.tflite")

# Load and process image
image = tensor_image.TensorImage.create_from_file("image.jpg")
result = classifier.classify(image)

# Process results
for classification in result.classifications:
    for category in classification.categories:
        print(f"Label: {category.category_name}, Score: {category.score}")
```

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:48-127](), [tensorflow_lite_support/python/test/task/vision/image_classifier_test.py:134-145]()

### ObjectDetector

Detects objects in images with bounding boxes and classifications:

```python
detector = ObjectDetector.create_from_file("model.tflite")
image = TensorImage.create_from_file("image.jpg")
result = detector.detect(image)

for detection in result.detections:
    bbox = detection.bounding_box
    print(f"Box: ({bbox.origin_x}, {bbox.origin_y}), {bbox.width}x{bbox.height}")
    for category in detection.categories:
        print(f"  Label: {category.category_name}, Score: {category.score}")
```

Sources: [tensorflow_lite_support/python/task/vision/object_detector.py:45-110](), [tensorflow_lite_support/python/test/task/vision/object_detector_test.py:156-209]()

### ImageSegmenter

Performs semantic image segmentation, creating masks for different categories:

```python
segmenter = ImageSegmenter.create_from_file("model.tflite")
image = TensorImage.create_from_file("image.jpg")
result = segmenter.segment(image)

# Access the segmentation masks
segmentation = result.segmentations[0]
if segmentation.category_mask is not None:
    # Process category mask
    category_mask = segmentation.category_mask
elif segmentation.confidence_masks is not None:
    # Process confidence masks
    confidence_masks = segmentation.confidence_masks
```

Sources: [tensorflow_lite_support/python/task/vision/image_segmenter.py:45-107](), [tensorflow_lite_support/python/test/task/vision/image_segmenter_test.py:150-189]()

### ImageEmbedder

Extracts feature vectors (embeddings) from images:

```python
embedder = ImageEmbedder.create_from_file("model.tflite")
image1 = TensorImage.create_from_file("image1.jpg")
image2 = TensorImage.create_from_file("image2.jpg")

# Extract embeddings
result1 = embedder.embed(image1)
result2 = embedder.embed(image2)

# Compare embeddings with cosine similarity
similarity = embedder.cosine_similarity(
    result1.embeddings[0].feature_vector, 
    result2.embeddings[0].feature_vector
)
print(f"Similarity: {similarity}")
```

Sources: [tensorflow_lite_support/python/task/vision/image_embedder.py:47-172](), [tensorflow_lite_support/python/test/task/vision/image_embedder_test.py:78-140]()

## Text Task APIs

### TextEmbedder

Extracts feature vectors (embeddings) from text:

```python
from tensorflow_lite_support.python.task.text import text_embedder

embedder = text_embedder.TextEmbedder.create_from_file("text_model.tflite")

# Extract embeddings
result1 = embedder.embed("This is the first text")
result2 = embedder.embed("This is the second text")

# Compare embeddings
similarity = embedder.cosine_similarity(
    result1.embeddings[0].feature_vector,
    result2.embeddings[0].feature_vector
)
print(f"Similarity: {similarity}")
```

Sources: [tensorflow_lite_support/python/task/text/text_embedder.py:42-128](), [tensorflow_lite_support/python/test/task/text/text_embedder_test.py:104-130]()

## Audio Task APIs

### AudioClassifier

Performs audio classification on audio inputs:

```python
from tensorflow_lite_support.python.task.audio import audio_classifier

classifier = audio_classifier.AudioClassifier.create_from_file("audio_model.tflite")

# Create audio input container
audio = classifier.create_input_tensor_audio()
# Fill audio with data (e.g., from file or recording)
# ...

# Classify audio
result = classifier.classify(audio)

# Process results
for classification in result.classifications:
    for category in classification.categories:
        print(f"Label: {category.category_name}, Score: {category.score}")
```

Sources: [tensorflow_lite_support/python/task/audio/audio_classifier.py:48-150]()

### AudioEmbedder

Extracts feature vectors (embeddings) from audio:

```python
from tensorflow_lite_support.python.task.audio import audio_embedder

embedder = audio_embedder.AudioEmbedder.create_from_file("audio_model.tflite")

# Create audio input container
audio = embedder.create_input_tensor_audio()
# Fill audio with data
# ...

# Extract embedding
result = embedder.embed(audio)

# Access the feature vector
feature_vector = result.embeddings[0].feature_vector
```

Sources: [tensorflow_lite_support/python/task/audio/audio_embedder.py:47-167](), [tensorflow_lite_support/python/test/task/audio/audio_embedder_test.py:115-162]()

## Data Types

The Python API uses several data types for inputs and outputs:

### Input Types

- **TensorImage**: Container for image data used with vision tasks
- **TensorAudio**: Container for audio data used with audio tasks
- **String**: Plain text strings used with text tasks

### Output Types

The API uses Python wrapper classes around protocol buffers for outputs:

- **ClassificationResult**: Contains classification labels and scores
- **DetectionResult**: Contains detected objects with bounding boxes and classifications
- **SegmentationResult**: Contains segmentation masks and category information
- **EmbeddingResult**: Contains feature vectors/embeddings

These wrapper classes provide convenient Python interfaces while handling the conversion to and from the C++ protocol buffer objects.

Sources: [tensorflow_lite_support/python/task/processor/proto/segmentations_pb2.py:36-264](), [tensorflow_lite_support/python/task/processor/proto/BUILD:8-147]()

## Configuration Options

All task APIs use a consistent options pattern:

1. **BaseOptions**: Specifies model file location and basic settings
2. **Task-specific options**: Configure behavior for specific task types:
   - **ClassificationOptions**: Controls classification parameters like score threshold
   - **DetectionOptions**: Controls detection parameters
   - **SegmentationOptions**: Controls segmentation output format
   - **EmbeddingOptions**: Controls embedding extraction settings

```python
# Example of using options
from tensorflow_lite_support.python.task.core import base_options
from tensorflow_lite_support.python.task.processor.proto import classification_options_pb2
from tensorflow_lite_support.python.task.vision import image_classifier

# Create options
base_opts = base_options.BaseOptions(file_name="model.tflite")
classification_opts = classification_options_pb2.ClassificationOptions(
    max_results=5,
    score_threshold=0.3,
    category_name_allowlist=["cat", "dog"]
)

# Create classifier with options
options = image_classifier.ImageClassifierOptions(
    base_options=base_opts,
    classification_options=classification_opts
)
classifier = image_classifier.ImageClassifier.create_from_options(options)
```

Sources: [tensorflow_lite_support/python/task/vision/image_classifier.py:32-46](), [tensorflow_lite_support/python/task/processor/proto/segmentation_options_pb2.py:26-74]()

This Python API provides a consistent, easy-to-use interface to the powerful capabilities of TensorFlow Lite models, enabling quick integration of ML features into Python applications.

---

# Page: Java and Android API

# Java and Android API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/support/image/ImageProperties.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ColoredLabel.java)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java)
- [tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc](tensorflow_lite_support/java/src/native/task/core/task_jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/BUILD](tensorflow_lite_support/java/src/native/task/vision/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD](tensorflow_lite_support/java/src/native/task/vision/classifier/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc](tensorflow_lite_support/java/src/native/task/vision/core/base_vision_task_api_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/detector/BUILD](tensorflow_lite_support/java/src/native/task/vision/detector/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc](tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.h](tensorflow_lite_support/java/src/native/task/vision/jni_utils.h)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD](tensorflow_lite_support/java/src/native/task/vision/segmenter/BUILD)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc](tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc)

</details>



This page details the Java and Android APIs in the TensorFlow Lite Support library, which provide high-level interfaces for performing ML tasks on Android devices. These APIs allow developers to integrate vision, text, and audio tasks into their Android applications with minimal code, abstracting away much of the complexity of ML model execution.

## Architecture Overview

The Java/Android API is structured as a layered architecture that bridges the gap between Android applications and the underlying C++ implementation of TFLite Support.

```mermaid
graph TD
    subgraph "Android Application"
        AppCode["App Code"]
    end
    
    subgraph "Java API Layer"
        BaseTaskAPI["BaseTaskApi"]
        BaseVisionTaskAPI["BaseVisionTaskApi"]
        TaskAPIClasses["Task API Classes<br>(ImageClassifier, ObjectDetector, etc.)"]
        TaskOptions["Task Options Classes"]
        ResultClasses["Result Classes<br>(Classifications, Detection, etc.)"]
    end
    
    subgraph "JNI Bridge"
        JNI["JNI Implementation<br>(task_vision_jni.so)"]
        TaskJniUtils["TaskJniUtils"]
    end
    
    subgraph "C++ Implementation"
        CppTaskAPI["C++ Task APIs"]
        TFLiteEngine["TFLite Engine"]
    end
    
    AppCode -->|"Uses"| TaskAPIClasses
    AppCode -->|"Configures"| TaskOptions
    AppCode -->|"Receives"| ResultClasses
    
    TaskAPIClasses -->|"Extends"| BaseVisionTaskAPI
    BaseVisionTaskAPI -->|"Extends"| BaseTaskAPI
    TaskAPIClasses -->|"Uses"| TaskOptions
    TaskAPIClasses -->|"Creates"| ResultClasses
    
    TaskAPIClasses -->|"Calls"| JNI
    BaseTaskAPI -->|"Manages native handle"| JNI
    TaskOptions -->|"Passed to"| JNI
    JNI -->|"Uses"| TaskJniUtils
    
    JNI -->|"Calls"| CppTaskAPI
    CppTaskAPI -->|"Uses"| TFLiteEngine
```

Sources: 
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:33-233](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:33-233)
- [tensorflow_lite_support/java/src/native/task/vision/BUILD:1-74](tensorflow_lite_support/java/src/native/task/vision/BUILD:1-74)

## Core Components

### BaseTaskApi and BaseVisionTaskApi

All task API classes inherit from either `BaseTaskApi` or the more specialized `BaseVisionTaskApi`. The latter adds vision-specific functionality like image processing.

```mermaid
classDiagram
    BaseTaskApi <|-- BaseVisionTaskApi
    BaseVisionTaskApi <|-- ImageClassifier
    BaseVisionTaskApi <|-- ObjectDetector
    BaseVisionTaskApi <|-- ImageSegmenter
    
    class BaseTaskApi {
        -long nativeHandle
        +close()
        #checkNotClosed()
    }
    
    class BaseVisionTaskApi {
        +T run(InferenceProvider, TensorImage, ImageProcessingOptions)
        -createFrameBuffer()
        -deleteFrameBuffer()
    }
    
    class ImageClassifier {
        +static createFromFile(Context, String)
        +static createFromFile(File)
        +static createFromBuffer(ByteBuffer)
        +List~Classifications~ classify(TensorImage)
    }
    
    class ObjectDetector {
        +static createFromFile(Context, String)
        +static createFromFile(File)
        +static createFromBuffer(ByteBuffer)
        +List~Detection~ detect(TensorImage)
    }
    
    class ImageSegmenter {
        +static createFromFile(Context, String)
        +static createFromFile(File)
        +static createFromBuffer(ByteBuffer)
        +List~Segmentation~ segment(TensorImage)
    }
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:33-233](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:33-233)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:88-554](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:88-554)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:77-468](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:77-468)

### Task Options

Each task API has a corresponding options class that allows customization of task behavior:

```mermaid
graph TD
    subgraph "Common Options"
        BaseOptions["BaseOptions"]
        ComputeSettings["ComputeSettings"]
    end
    
    subgraph "Task-Specific Options"
        ClassifierOptions["ImageClassifierOptions"]
        DetectorOptions["ObjectDetectorOptions"]
        SegmenterOptions["ImageSegmenterOptions"]
    end
    
    ClassifierOptions -->|"Contains"| BaseOptions
    DetectorOptions -->|"Contains"| BaseOptions
    SegmenterOptions -->|"Contains"| BaseOptions
    
    BaseOptions -->|"Contains"| ComputeSettings
    ComputeSettings -->|"Specifies"| Delegate[("Delegate<br>(NONE, GPU, NNAPI)")]
    BaseOptions -->|"Specifies"| Threads["Number of Threads"]
    
    ClassifierOptions -->|"Configures"| ScoreThreshold["Score Threshold"]
    ClassifierOptions -->|"Configures"| MaxResults["Max Results"]
    ClassifierOptions -->|"Configures"| LabelAllowList["Label Allow List"]
    ClassifierOptions -->|"Configures"| LabelDenyList["Label Deny List"]
    
    DetectorOptions -->|"Similar to"| ClassifierOptions
    SegmenterOptions -->|"Configures"| OutputType["Output Type<br>(CATEGORY_MASK, CONFIDENCE_MASK)"]
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:22-84](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:22-84)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java:21-57](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java:21-57)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:229-406](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:229-406)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:243-424](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:243-424)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:212-268](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:212-268)

## JNI Integration

Task APIs use JNI to interact with the C++ implementation. Here's how data flows through the system:

```mermaid
sequenceDiagram
    participant App as Android App
    participant TaskAPI as Java Task API
    participant JNI as JNI Layer
    participant CppAPI as C++ Task API
    
    App->>TaskAPI: createFromFile(model)
    TaskAPI->>TaskJniUtils: createHandleFromFdAndOptions()
    TaskJniUtils->>JNI: initJniWithModelFdAndOptions()
    JNI->>CppAPI: CreateFromOptions()
    CppAPI-->>JNI: Return native handle
    JNI-->>TaskAPI: Return native handle
    TaskAPI-->>App: Return task instance
    
    App->>TaskAPI: classify/detect/segment(image)
    TaskAPI->>TaskAPI: createFrameBuffer()
    TaskAPI->>JNI: classifyNative/detectNative/segmentNative()
    JNI->>CppAPI: Classify/Detect/Segment()
    CppAPI-->>JNI: Return results
    JNI-->>TaskAPI: Convert & return results
    TaskAPI-->>App: Return Java results
    
    App->>TaskAPI: close()
    TaskAPI->>JNI: deinitJni()
    JNI->>CppAPI: Delete native object
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java:28-181](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java:28-181)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:16-248](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:16-248)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc:16-242](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc:16-242)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc:16-255](tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc:16-255)

## Task API Classes

### Common Structure and Usage Pattern

All Task API classes in the Java/Android API follow a similar pattern:

| Component | Description |
|-----------|-------------|
| Factory Methods | Static methods to create task instances from model files or buffers |
| Options Class | Class to configure task-specific behavior |
| Run Methods | Methods to perform inference on input data |
| Result Classes | Classes to represent task outputs |

The typical usage flow looks like:

1. Create task instance with factory method
2. Run inference with input data
3. Process results
4. Close task instance when done

### Vision Tasks

#### ImageClassifier

The `ImageClassifier` class performs image classification:

```java
// Create classifier with default options
ImageClassifier classifier = ImageClassifier.createFromFile(context, "model.tflite");

// Or with custom options
ImageClassifierOptions options = ImageClassifierOptions.builder()
    .setMaxResults(3)
    .setScoreThreshold(0.7f)
    .build();
ImageClassifier classifier = ImageClassifier.createFromFileAndOptions(context, "model.tflite", options);

// Run inference
TensorImage image = TensorImage.fromBitmap(bitmap);
List<Classifications> results = classifier.classify(image);

// Clean up
classifier.close();
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:73-546)

#### ObjectDetector

The `ObjectDetector` class performs object detection:

```java
// Create detector with default options
ObjectDetector detector = ObjectDetector.createFromFile(context, "model.tflite");

// Or with custom options
ObjectDetectorOptions options = ObjectDetectorOptions.builder()
    .setMaxResults(5)
    .setScoreThreshold(0.5f)
    .build();
ObjectDetector detector = ObjectDetector.createFromFileAndOptions(context, "model.tflite", options);

// Run inference
TensorImage image = TensorImage.fromBitmap(bitmap);
List<Detection> results = detector.detect(image);

// Clean up
detector.close();
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:88-554](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:88-554)

#### ImageSegmenter

The `ImageSegmenter` class performs image segmentation:

```java
// Create segmenter with default options
ImageSegmenter segmenter = ImageSegmenter.createFromFile(context, "model.tflite");

// Or with custom options
ImageSegmenterOptions options = ImageSegmenterOptions.builder()
    .setOutputType(OutputType.CATEGORY_MASK)
    .build();
ImageSegmenter segmenter = ImageSegmenter.createFromFileAndOptions(context, "model.tflite", options);

// Run inference
TensorImage image = TensorImage.fromBitmap(bitmap);
List<Segmentation> results = segmenter.segment(image);

// Clean up
segmenter.close();
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:77-468](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:77-468)

## Input Handling

### TensorImage

`TensorImage` is a wrapper around image data that can be created from various sources:

```mermaid
graph TD
    TensorImage["TensorImage"]
    
    Bitmap["Android Bitmap"] -->|"fromBitmap()"| TensorImage
    ByteBuffer["ByteBuffer"] -->|"fromByteBuffer()"| TensorImage
    File["Image File"] -->|"fromFile()"| TensorImage
    
    TensorImage -->|"Used by"| VisionTaskAPIs["Vision Task APIs"]
    
    TensorImage -->|"Has"| ColorSpaceTypes["Color Space Types<br>RGB, NV12, NV21, YV12, YV21, etc."]
```

### MlImage Support

Task APIs also support `MlImage` from the ODM-L library, which provides efficient processing of camera input:

```java
// Using MlImage
MlImage mlImage = ...; // Created from camera frame
List<Classifications> results = classifier.classify(mlImage);
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:468-502](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:468-502)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:489-523](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/detector/ObjectDetector.java:489-523)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:351-384](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/segmenter/ImageSegmenter.java:351-384)

## Image Processing Options

Vision tasks support image processing options to configure preprocessing:

```java
// Create processing options
ImageProcessingOptions options = ImageProcessingOptions.builder()
    .setOrientation(ImageProcessingOptions.Orientation.RIGHT_TOP)
    .setRoi(new Rect(0, 0, width/2, height/2)) // Region of interest
    .build();

// Use with task
List<Classifications> results = classifier.classify(image, options);
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:425-466](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:425-466)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:44-56](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/core/BaseVisionTaskApi.java:44-56)

## Acceleration Options

The Java API supports hardware acceleration through `BaseOptions`:

```java
// Using GPU
BaseOptions baseOptions = BaseOptions.builder()
    .useGpu()
    .build();

// Using NNAPI
BaseOptions baseOptions = BaseOptions.builder()
    .useNnapi()
    .build();

// Configure number of threads for CPU
BaseOptions baseOptions = BaseOptions.builder()
    .setNumThreads(4)
    .build();

// Apply to task options
ImageClassifierOptions options = ImageClassifierOptions.builder()
    .setBaseOptions(baseOptions)
    .build();
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:22-84](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/BaseOptions.java:22-84)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java:21-57](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/ComputeSettings.java:21-57)

## Memory Management

The Java Task APIs use native resources that must be explicitly released to prevent memory leaks:

```java
// Create task
ImageClassifier classifier = ImageClassifier.createFromFile(context, "model.tflite");

try {
    // Use task
    List<Classifications> results = classifier.classify(image);
    // Process results...
} finally {
    // Always close to release native resources
    classifier.close();
}
```

The native handles are managed through JNI and freed when `close()` is called on the task instance.

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:536-545](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/vision/classifier/ImageClassifier.java:536-545)
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:176-180](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:176-180)

## Implementation Details

### JNI Bridge

The JNI bridge converts between Java and C++ data structures:

| Java Type | C++ Type |
|-----------|----------|
| `TensorImage` | `FrameBuffer` |
| `ImageClassifierOptions` | `ImageClassifierOptions` (C++ proto) |
| `Classifications` | `ClassificationResult` |
| `Detection` | `DetectionResult` |
| `Segmentation` | `SegmentationResult` |

The conversion is handled in JNI implementation files like `image_classifier_jni.cc`.

Sources:
- [tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:16-248](tensorflow_lite_support/java/src/native/task/vision/classifier/image_classifier_jni.cc:16-248)
- [tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc:16-242](tensorflow_lite_support/java/src/native/task/vision/detector/object_detector_jni.cc:16-242)
- [tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc:16-255](tensorflow_lite_support/java/src/native/task/vision/segmenter/image_segmenter_jni.cc:16-255)
- [tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc:16-193](tensorflow_lite_support/java/src/native/task/vision/jni_utils.cc:16-193)

### Native Library Loading

The JNI code is packaged into a shared library (`libtask_vision_jni.so`) that's loaded at runtime:

```java
// In TaskJniUtils.java
static void tryLoadLibrary(String libName) {
    try {
        System.loadLibrary(libName);
    } catch (UnsatisfiedLinkError e) {
        // Handle error...
    }
}
```

Sources:
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java:154-162](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/core/TaskJniUtils.java:154-162)
- [tensorflow_lite_support/java/src/native/task/vision/BUILD:37-74](tensorflow_lite_support/java/src/native/task/vision/BUILD:37-74)

---

# Page: iOS API

# iOS API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/ios/sources/TFLCommonUtils.h](tensorflow_lite_support/ios/sources/TFLCommonUtils.h)
- [tensorflow_lite_support/ios/sources/TFLCommonUtils.m](tensorflow_lite_support/ios/sources/TFLCommonUtils.m)
- [tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m](tensorflow_lite_support/ios/task/processor/sources/TFLClassificationOptions+Helpers.m)
- [tensorflow_lite_support/ios/task/text/nlclassifier/BUILD](tensorflow_lite_support/ios/task/text/nlclassifier/BUILD)
- [tensorflow_lite_support/ios/task/text/qa/BUILD](tensorflow_lite_support/ios/task/text/qa/BUILD)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m](tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h)
- [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m](tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m)
- [tensorflow_lite_support/ios/task/vision/utils/BUILD](tensorflow_lite_support/ios/task/vision/utils/BUILD)
- [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+CppUtils.h](tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+CppUtils.h)
- [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+CppUtils.mm](tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+CppUtils.mm)
- [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.h](tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.h)
- [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.m](tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.m)
- [tensorflow_lite_support/ios/test/task/audio/audio_classifier/BUILD](tensorflow_lite_support/ios/test/task/audio/audio_classifier/BUILD)
- [tensorflow_lite_support/ios/test/task/vision/image_classifier/BUILD](tensorflow_lite_support/ios/test/task/vision/image_classifier/BUILD)
- [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.m](tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.m)
- [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.swift](tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.swift)
- [tensorflow_lite_support/ios/test/task/vision/image_segmenter/BUILD](tensorflow_lite_support/ios/test/task/vision/image_segmenter/BUILD)
- [tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.m](tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.m)
- [tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.swift](tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.swift)
- [tensorflow_lite_support/ios/text/tokenizers/BUILD](tensorflow_lite_support/ios/text/tokenizers/BUILD)

</details>



This page documents the iOS API for TensorFlow Lite Support, which provides Objective-C and Swift interfaces for using TensorFlow Lite models in iOS applications. It bridges the C/C++ implementation with native iOS APIs, enabling developers to perform on-device ML tasks like image classification, object detection, and image segmentation.

For information about other platform APIs, see [C and C++ APIs](#6.1), [Python API](#6.2), and [Java and Android API](#6.3).

## Architecture Overview

The iOS API is implemented as a layer on top of the C API, which itself wraps the C++ implementation. This architecture provides ABI stability and native iOS integration.

```mermaid
graph TD
    subgraph "Core Implementation"
        CPP["C++ Task APIs"]
        TFLiteEngine["TFLite Engine"]
    end
    
    subgraph "C API Layer"
        CAPI["C API Wrappers"]
    end
    
    subgraph "iOS Layer"
        ObjCBridge["Objective-C++ Bridge"]
        ObjCAPI["Objective-C APIs"]
        SwiftAPI["Swift APIs"]
    end
    
    CPP --> CAPI
    TFLiteEngine --> CPP
    CAPI --> ObjCBridge
    ObjCBridge --> ObjCAPI
    ObjCAPI --> SwiftAPI
```

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:1-162](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m:1-149](), [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m:1-151]()

## Common Components

### GMLImage

The `GMLImage` class provides a unified interface for handling various iOS image formats in vision tasks.

```mermaid
graph TD
    subgraph "Image Sources"
        UIImage["UIImage"]
        CVPixelBuffer["CVPixelBuffer"]
        CMSampleBuffer["CMSampleBuffer"]
    end
    
    subgraph "GMLImage System"
        GMLImageClass["GMLImage"]
        Utils["GMLImage+Utils"]
        CppUtils["GMLImage+CppUtils"]
    end
    
    subgraph "TFLite Buffers"
        CFrameBuffer["TfLiteFrameBuffer"]
        CppFrameBuffer["FrameBuffer (C++)"]
    end
    
    UIImage --> GMLImageClass
    CVPixelBuffer --> GMLImageClass
    CMSampleBuffer --> GMLImageClass
    
    GMLImageClass --> Utils
    GMLImageClass --> CppUtils
    Utils --> CFrameBuffer
    CppUtils --> CppFrameBuffer
```

The `GMLImage+Utils` extension provides methods to convert between `GMLImage` and frame buffer formats used by TensorFlow Lite:

- `bufferWithError:` - Returns the underlying pixel buffer
- `cFrameBufferWithError:` - Creates a C API frame buffer for passing to TFLite
- `bitmapSize` - Returns the image dimensions

Sources: [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.m:1-380](), [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.h:1-86](), [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+CppUtils.mm:1-53]()

### Error Handling

The iOS API uses NSError for error handling with a consistent pattern:

```mermaid
graph TD
    subgraph "Error Propagation"
        TfLiteSupportError["TfLiteSupportError (C)"]
        NSError["NSError (iOS)"]
        TFLCommonUtils["TFLCommonUtils.checkCError"]
    end
    
    TfLiteSupportError --> TFLCommonUtils
    TFLCommonUtils --> NSError
```

Methods typically include an NSError parameter that's populated when errors occur. The `TFLCommonUtils` class provides utilities for error handling, including converting C-style errors to NSError objects.

Sources: [tensorflow_lite_support/ios/sources/TFLCommonUtils.h:1-79](), [tensorflow_lite_support/ios/sources/TFLCommonUtils.m:1-70]()

## Task API Structure

All task APIs follow a consistent pattern:

1. An Options class to configure the task
2. A factory method to create task instances
3. Methods to perform inference

### Common Options Pattern

```mermaid
graph TD
    subgraph "Task Options"
        TaskOptions["TFLTaskOptions"]
        BaseOptions["TFLBaseOptions"]
        SpecificOptions["Task-Specific Options"]
    end
    
    TaskOptions --> BaseOptions
    TaskOptions --> SpecificOptions
    
    subgraph "Factory Method"
        Factory["taskWithOptions:error:"]
    end
    
    TaskOptions --> Factory
    Factory --> Task["TFLTask Instance"]
```

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:18-59](), [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h:26-56](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h:48-86]()

## Vision Tasks

### Image Classification

The `TFLImageClassifier` class provides image classification functionality:

```mermaid
graph TD
    subgraph "Configuration"
        Options["TFLImageClassifierOptions"]
        BaseOptions["TFLBaseOptions"]
        ClassificationOptions["TFLClassificationOptions"]
    end
    
    subgraph "Image Classifier"
        Classifier["TFLImageClassifier"]
        Factory["imageClassifierWithOptions:error:"]
        Classify["classifyWithGMLImage:error:"]
        ClassifyROI["classifyWithGMLImage:regionOfInterest:error:"]
    end
    
    subgraph "Results"
        ClassificationResult["TFLClassificationResult"]
        Classifications["TFLClassifications[]"]
        Categories["TFLCategory[]"]
    end
    
    Options --> BaseOptions
    Options --> ClassificationOptions
    Options --> Factory
    Factory --> Classifier
    Classifier --> Classify
    Classifier --> ClassifyROI
    Classify --> ClassificationResult
    ClassifyROI --> ClassificationResult
    ClassificationResult --> Classifications
    Classifications --> Categories
```

Key methods:
- `+imageClassifierWithOptions:error:` - Factory method to create classifier
- `-classifyWithGMLImage:error:` - Classify entire image
- `-classifyWithGMLImage:regionOfInterest:error:` - Classify specific region

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:1-162](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.h:1-132](), [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.m:1-139](), [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.swift:1-141]()

### Object Detection

The `TFLObjectDetector` class provides object detection functionality:

```mermaid
graph TD
    subgraph "Configuration"
        Options["TFLObjectDetectorOptions"]
        BaseOptions["TFLBaseOptions"]
        ClassificationOptions["TFLClassificationOptions"]
    end
    
    subgraph "Object Detector"
        Detector["TFLObjectDetector"]
        Factory["objectDetectorWithOptions:error:"]
        Detect["detectWithGMLImage:error:"]
    end
    
    subgraph "Results"
        DetectionResult["TFLDetectionResult"]
        Detections["TFLDetection[]"]
        Categories["TFLCategory[]"]
        BoundingBox["CGRect boundingBox"]
    end
    
    Options --> BaseOptions
    Options --> ClassificationOptions
    Options --> Factory
    Factory --> Detector
    Detector --> Detect
    Detect --> DetectionResult
    DetectionResult --> Detections
    Detections --> Categories
    Detections --> BoundingBox
```

Key methods:
- `+objectDetectorWithOptions:error:` - Factory method to create detector
- `-detectWithGMLImage:error:` - Detect objects in image

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m:1-151](), [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.h:1-103]()

### Image Segmentation

The `TFLImageSegmenter` class provides image segmentation functionality:

```mermaid
graph TD
    subgraph "Configuration"
        Options["TFLImageSegmenterOptions"]
        BaseOptions["TFLBaseOptions"]
        OutputType["TFLOutputType"]
    end
    
    subgraph "Image Segmenter"
        Segmenter["TFLImageSegmenter"]
        Factory["imageSegmenterWithOptions:error:"]
        Segment["segmentWithGMLImage:error:"]
    end
    
    subgraph "Results"
        SegmentationResult["TFLSegmentationResult"]
        Segmentations["TFLSegmentation[]"]
        CategoryMask["TFLCategoryMask"]
        ColoredLabels["TFLColoredLabel[]"]
    end
    
    Options --> BaseOptions
    Options --> OutputType
    Options --> Factory
    Factory --> Segmenter
    Segmenter --> Segment
    Segment --> SegmentationResult
    SegmentationResult --> Segmentations
    Segmentations --> CategoryMask
    Segmentations --> ColoredLabels
```

Key methods:
- `+imageSegmenterWithOptions:error:` - Factory method to create segmenter
- `-segmentWithGMLImage:error:` - Segment image

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m:1-149](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.h:1-132](), [tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.m:1-262](), [tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.swift:1-269]()

## Implementation Details

The iOS API interfaces with the C API using an Objective-C++ bridge. Each task class maintains a C API handle and forwards calls to it, then converts the results back to Objective-C objects.

Example of the implementation pattern:

```mermaid
graph LR
    subgraph "Objective-C API"
        ObjCMethod["classifier.classifyWithGMLImage:error:"]
    end
    
    subgraph "Conversion Layer"
        GMLImage["GMLImage"]
        FrameBuffer["TfLiteFrameBuffer"]
        ObjCResult["TFLClassificationResult"]
        CResult["TfLiteClassificationResult"]
    end
    
    subgraph "C API Call"
        CMethod["TfLiteImageClassifierClassify()"]
    end
    
    ObjCMethod --> GMLImage
    GMLImage --> FrameBuffer
    FrameBuffer --> CMethod
    CMethod --> CResult
    CResult --> ObjCResult
    ObjCResult --> ObjCMethod
```

For example, in `TFLImageClassifier`, the implementation:
1. Converts the `GMLImage` to a C API frame buffer
2. Calls the C API function `TfLiteImageClassifierClassify`
3. Converts the C result to an Objective-C object
4. Cleans up C resources 

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:107-161](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageSegmenter.m:105-146](), [tensorflow_lite_support/ios/task/vision/sources/TFLObjectDetector.m:107-148]()

## Swift Support

All Objective-C APIs are accessible from Swift with Swift-friendly naming conventions. The Swift wrappers are automatically generated through Objective-C bridging.

In Swift, the same APIs are used with more idiomatic naming:

| Objective-C | Swift |
|-------------|-------|
| `[TFLImageClassifier imageClassifierWithOptions:error:]` | `ImageClassifier.classifier(options:)` |
| `[classifier classifyWithGMLImage:error:]` | `classifier.classify(mlImage:)` |
| `[segmenter segmentWithGMLImage:error:]` | `segmenter.segment(mlImage:)` |

Sources: [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.swift:1-141](), [tensorflow_lite_support/ios/test/task/vision/image_segmenter/TFLImageSegmenterTests.swift:1-269]()

## Memory Management

The iOS API follows standard Objective-C memory management patterns:

- Objects are managed with ARC (Automatic Reference Counting)
- Each task class properly releases C resources in its `dealloc` method
- Image frame buffers are allocated and freed appropriately

Key areas to be aware of:
- The `cFrameBufferWithError:` method allocates memory for the frame buffer
- Tasks free this memory after processing
- Large images may require substantial memory

Sources: [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:54-56](), [tensorflow_lite_support/ios/task/vision/sources/TFLImageClassifier.m:139-143](), [tensorflow_lite_support/ios/task/vision/utils/sources/GMLImage+Utils.m:346-367]()

## Other Tasks

While this document focuses on Vision tasks, the iOS API also supports:

- Text tasks (NL Classifier, BERT NL Classifier, etc.)
- Tokenizers (BERT Tokenizer, Sentencepiece Tokenizer) 
- Question answering (BERT Question Answerer)
- Audio tasks (Audio Classifier)

These tasks follow the same design patterns as the Vision tasks.

Sources: [tensorflow_lite_support/ios/text/tokenizers/BUILD:1-101](), [tensorflow_lite_support/ios/task/text/nlclassifier/BUILD:1-121](), [tensorflow_lite_support/ios/task/text/qa/BUILD:1-69](), [tensorflow_lite_support/ios/test/task/audio/audio_classifier/BUILD:1-62]()

## Usage Examples

### Objective-C Example

```objc
// Create options with model path
TFLImageClassifierOptions *options = [[TFLImageClassifierOptions alloc] initWithModelPath:modelPath];

// Configure options if needed
options.classificationOptions.maxResults = 3;

// Create classifier
NSError *error = nil;
TFLImageClassifier *classifier = [TFLImageClassifier imageClassifierWithOptions:options error:&error];
if (error) {
  // Handle error
  return;
}

// Create GMLImage from UIImage
GMLImage *image = [[GMLImage alloc] initWithImage:uiImage];

// Perform classification
TFLClassificationResult *result = [classifier classifyWithGMLImage:image error:&error];
if (error) {
  // Handle error
  return;
}

// Process results
for (TFLClassification *classification in result.classifications) {
  for (TFLCategory *category in classification.categories) {
    NSLog(@"Label: %@, Score: %f", category.label, category.score);
  }
}
```

### Swift Example

```swift
// Create options with model path
let options = ImageClassifierOptions(modelPath: modelPath)

// Configure options if needed
options.classificationOptions.maxResults = 3

do {
  // Create classifier
  let classifier = try ImageClassifier.classifier(options: options)
  
  // Create MLImage from UIImage
  let mlImage = MLImage(image: uiImage)
  
  // Perform classification
  let result = try classifier.classify(mlImage: mlImage)
  
  // Process results
  for classification in result.classifications {
    for category in classification.categories {
      print("Label: \(category.label), Score: \(category.score)")
    }
  }
} catch {
  // Handle error
  print("Error: \(error)")
}
```

Sources: [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.m:37-58](), [tensorflow_lite_support/ios/test/task/vision/image_classifier/TFLImageClassifierTests.swift:27-52]()

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [WORKSPACE](WORKSPACE)
- [tensorflow_lite_support/codegen/BUILD](tensorflow_lite_support/codegen/BUILD)
- [tensorflow_lite_support/codegen/python/BUILD](tensorflow_lite_support/codegen/python/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/BUILD](tensorflow_lite_support/custom_ops/kernel/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD](tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD)
- [tensorflow_lite_support/custom_ops/python/BUILD](tensorflow_lite_support/custom_ops/python/BUILD)
- [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc](tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc)
- [tensorflow_lite_support/metadata/python/BUILD](tensorflow_lite_support/metadata/python/BUILD)
- [tensorflow_lite_support/metadata/python/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/metadata_writers/BUILD)
- [tensorflow_lite_support/metadata/python/tests/BUILD](tensorflow_lite_support/metadata/python/tests/BUILD)
- [tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD)
- [tensorflow_lite_support/opensource/opensource_only.files](tensorflow_lite_support/opensource/opensource_only.files)
- [tensorflow_lite_support/python/test/BUILD](tensorflow_lite_support/python/test/BUILD)
- [tensorflow_lite_support/tools/BUILD](tensorflow_lite_support/tools/BUILD)
- [tensorflow_lite_support/tools/ci_build/update_version.py](tensorflow_lite_support/tools/ci_build/update_version.py)
- [tensorflow_lite_support/tools/docs/BUILD](tensorflow_lite_support/tools/docs/BUILD)
- [tensorflow_lite_support/tools/docs/build_py_api_docs.py](tensorflow_lite_support/tools/docs/build_py_api_docs.py)
- [tensorflow_lite_support/tools/pip_package/setup.py](tensorflow_lite_support/tools/pip_package/setup.py)
- [third_party/flatbuffers/BUILD.bazel](third_party/flatbuffers/BUILD.bazel)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/flatbuffers/workspace.bzl](third_party/flatbuffers/workspace.bzl)
- [third_party/tensorflow_lite_ios_build.patch](third_party/tensorflow_lite_ios_build.patch)

</details>



This document provides an overview of the build system, metadata schema tools, and code generation utilities used in the TensorFlow Lite Support repository. These components provide the foundation for building cross-platform ML components, managing model metadata, and generating platform-specific wrapper code.

## Overview

The TensorFlow Lite Support repository uses Bazel as its primary build system, with specialized tools for generating metadata-enabled TFLite models and platform-specific code wrappers. This document covers:

- Bazel build configuration and workspace management
- Cross-platform build support
- Python package build pipeline
- Metadata schema tools
- Code generation utilities

For information about the metadata schema itself, see [Metadata System](#7.2).

```mermaid
graph TD
    subgraph "Build System Components"
        Bazel["Bazel Build System"]
        WorkspaceFiles["WORKSPACE Files"]
        BazelRC[".bazelrc Configuration"]
        BuildTargets["BUILD Target Files"]
    end
    
    subgraph "Package Generation"
        PipPackage["Python Pip Package"]
        JavaPackage["Java/Android Package"]
        iOSPackage["iOS Package"]
    end
    
    subgraph "Supporting Tools"
        FlatBuffers["FlatBuffers Rules"]
        MetadataTools["Metadata Tools"]
        CodegenTools["Codegen Tools"]
    end
    
    Bazel --> WorkspaceFiles
    Bazel --> BazelRC
    Bazel --> BuildTargets
    
    BuildTargets --> PipPackage
    BuildTargets --> JavaPackage
    BuildTargets --> iOSPackage
    
    FlatBuffers --> BuildTargets
    MetadataTools --> BuildTargets
    CodegenTools --> BuildTargets
```

Sources: [WORKSPACE:1-36](), [.bazelrc:1-162]()

## Bazel Build System

The TensorFlow Lite Support repository uses Bazel as its primary build tool. Bazel provides a unified build system that works across multiple platforms and languages, which is essential for a cross-platform library.

### Workspace Structure

The workspace organization uses a split approach to manage dependencies:

```mermaid
graph LR
    subgraph "Workspace Organization"
        MainWorkspace["WORKSPACE"]
        Workspace0["workspace0.bzl"]
        Workspace1["workspace1.bzl"]
        Workspace2["workspace2.bzl"]
        Workspace9["workspace9.bzl"]
    end
    
    MainWorkspace --> Workspace9
    Workspace9 --> Workspace8
    Workspace8 --> Workspace7
    Workspace7 --> Workspace6
    Workspace6 --> Workspace5
    Workspace5 --> Workspace4
    Workspace4 --> Workspace3
    Workspace3 --> Workspace2
    Workspace2 --> Workspace1
    Workspace1 --> Workspace0
```

The main `WORKSPACE` file is organized to split dependencies across multiple `.bzl` files. This works around Bazel's limitation that only `load()` statements can appear at the top of a `.bzl` file.

Sources: [WORKSPACE:1-36]()

### Cross-Platform Build Configuration

The `.bazelrc` file contains platform-specific build configurations for:

- Android (armeabi-v7a, arm64-v8a, x86, x86_64)
- iOS (armv7, arm64, x86_64, fat binary)
- Linux
- macOS
- Windows
- Embedded Linux

Each platform has specific compiler flags, such as C++ version standards (C++17 is the default) and optimization levels.

```mermaid
graph TD
    subgraph "Platform Config"
        BazelRC[".bazelrc Configuration"]
    end
    
    subgraph "Platforms"
        AndroidConfig["Android Configuration\n--config=android_arm64"]
        iOSConfig["iOS Configuration\n--config=ios_arm64"]
        LinuxConfig["Linux Configuration"]
        MacOSConfig["macOS Configuration"]
        WindowsConfig["Windows Configuration"]
    end
    
    BazelRC --> AndroidConfig
    BazelRC --> iOSConfig
    BazelRC --> LinuxConfig
    BazelRC --> MacOSConfig
    BazelRC --> WindowsConfig
```

Sources: [.bazelrc:1-162]()

### FlatBuffers Build Rules

FlatBuffers is a key technology used throughout the TFLite Support repository, particularly for the metadata system. The repository includes specialized build rules for working with FlatBuffers:

```mermaid
graph TD
    subgraph "FlatBuffers Build Rules"
        FBLibrary["flatbuffer_library_public"]
        CCLibrary["flatbuffer_cc_library"]
        PyLibrary["flatbuffer_py_library"]
        JavaLibrary["flatbuffer_java_library"]
        AndroidLibrary["flatbuffer_android_library"]
    end
    
    subgraph "Input"
        Schema[".fbs Schema Files"]
    end
    
    subgraph "Output"
        CC["C++ Headers/Sources"]
        Python["Python Classes"]
        Java["Java Classes"]
        Android["Android Classes"]
    end
    
    Schema --> FBLibrary
    FBLibrary --> CCLibrary
    FBLibrary --> PyLibrary
    FBLibrary --> JavaLibrary
    FBLibrary --> AndroidLibrary
    
    CCLibrary --> CC
    PyLibrary --> Python
    JavaLibrary --> Java
    AndroidLibrary --> Android
```

The `flatbuffers_library_public` rule generates code files for various programming languages from FlatBuffer schema (`.fbs`) files. Language-specific wrappers (`flatbuffer_cc_library`, `flatbuffer_py_library`, etc.) build upon this to create idiomatic libraries in each language.

Sources: [third_party/flatbuffers/build_defs.bzl:1-643](), [third_party/flatbuffers/BUILD.bazel:1-195]()

## Python Package

The TFLite Support Python package is built using a standard Python `setuptools` configuration, enhanced with custom build steps to handle C++ extensions and platform-specific requirements.

### Package Structure

The Python package includes:

- Task Library APIs for Vision, Text, and Audio tasks
- Metadata schemas and tools
- Android Codegen utilities

```mermaid
graph TD
    subgraph "Python Package Structure"
        PackageRoot["tflite-support Package"]
        TaskLib["Task Libraries"]
        MetadataLib["Metadata Libraries"]
        CodegenLib["Codegen Utilities"]
    end
    
    subgraph "Task Libraries"
        VisionTask["Vision Tasks"]
        TextTask["Text Tasks"]
        AudioTask["Audio Tasks"]
    end
    
    subgraph "Metadata Components"
        MetadataSchema["Metadata Schema"]
        MetadataWriter["Metadata Writer"]
        MetadataDisplayer["Metadata Displayer"]
    end
    
    PackageRoot --> TaskLib
    PackageRoot --> MetadataLib
    PackageRoot --> CodegenLib
    
    TaskLib --> VisionTask
    TaskLib --> TextTask
    TaskLib --> AudioTask
    
    MetadataLib --> MetadataSchema
    MetadataLib --> MetadataWriter
    MetadataLib --> MetadataDisplayer
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:1-166]()

### Build Process

The Python package build process:

1. Compiles C++ extensions using pybind11
2. Packages pre-built binaries along with Python sources
3. Handles version management and dependencies

The package uses a custom version management system, defined in [tensorflow_lite_support/tools/ci_build/update_version.py:1-120]().

Required dependencies include:
- absl-py
- numpy
- flatbuffers
- protobuf
- sounddevice

The package includes console scripts for the codegen tool: `tflite_codegen`.

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:15-166](), [tensorflow_lite_support/tools/ci_build/update_version.py:1-120]()

## Metadata Tools

The metadata system is a core component of TFLite Support, providing a standardized way to describe TensorFlow Lite models.

### Metadata Architecture

```mermaid
graph TD
    subgraph "Metadata Components"
        MetadataSchema["Metadata Schema (FlatBuffers)"]
        MetadataParser["Metadata Parser"]
        MetadataWriter["Metadata Writer"]
        MetadataInfo["Metadata Info Classes"]
        WriterUtils["Writer Utilities"]
    end
    
    subgraph "Task-Specific Writers"
        ImageClassifier["Image Classifier Writer"]
        ObjectDetector["Object Detector Writer"]
        ImageSegmenter["Image Segmenter Writer"]
        NLClassifier["NL Classifier Writer"]
        AudioClassifier["Audio Classifier Writer"]
        BERTClassifier["BERT NL Classifier Writer"]
    end
    
    subgraph "Tools"
        MetadataDisplayer["Metadata Displayer"]
        PythonAPI["Python API"]
    end
    
    MetadataSchema --> MetadataParser
    MetadataSchema --> MetadataWriter
    
    MetadataWriter --> WriterUtils
    MetadataWriter --> MetadataInfo
    
    WriterUtils --> ImageClassifier
    WriterUtils --> ObjectDetector
    WriterUtils --> ImageSegmenter
    WriterUtils --> NLClassifier
    WriterUtils --> AudioClassifier
    WriterUtils --> BERTClassifier
    
    MetadataInfo --> ImageClassifier
    MetadataInfo --> ObjectDetector
    MetadataInfo --> ImageSegmenter
    MetadataInfo --> NLClassifier
    MetadataInfo --> AudioClassifier
    MetadataInfo --> BERTClassifier
    
    MetadataParser --> MetadataDisplayer
    MetadataParser --> PythonAPI
```

The metadata tools provide classes and utilities for:
- Creating model metadata
- Reading and validating model metadata
- Displaying model metadata in human-readable format

Sources: [tensorflow_lite_support/metadata/python/BUILD:1-60](), [tensorflow_lite_support/metadata/python/metadata_writers/BUILD:1-134](), [tensorflow_lite_support/metadata/python/tests/BUILD:1-50]()

### FlatBuffers Integration

The metadata system relies heavily on FlatBuffers for schema definition and serialization. Custom C++ bindings are provided to expose FlatBuffers functionality to Python:

```mermaid
graph LR
    subgraph "FlatBuffers Integration"
        FlatBuffersLib["FlatBuffers Library"]
        PyWrapFlatbuffers["_pywrap_flatbuffers Module"]
        PythonAPI["Python API"]
    end
    
    FlatBuffersLib --> PyWrapFlatbuffers
    PyWrapFlatbuffers --> PythonAPI
```

The `_pywrap_flatbuffers` module exposes key FlatBuffers classes like `Parser`, `IDLOptions`, and `FlatBufferBuilder` to Python, enabling direct manipulation of FlatBuffer data.

Sources: [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc:1-60]()

## Code Generation Tools

The code generation tools convert TFLite models with metadata into language-specific wrappers that provide type-safe access to model inputs and outputs.

### Android Java Code Generator

```mermaid
graph TD
    subgraph "Codegen Tools"
        CodegenLib["Codegen Library"]
        MetadataHelper["Metadata Helper"]
        CodeGenerator["Code Generator"]
        AndroidJavaGenerator["Android Java Generator"]
    end
    
    subgraph "Python Bindings"
        PyWrapCodegen["_pywrap_codegen Module"]
        CodegenScript["codegen.py CLI Tool"]
    end
    
    subgraph "Input/Output"
        TFLiteModel["TFLite Model (.tflite)"]
        JavaClasses["Generated Java Classes"]
    end
    
    MetadataHelper --> CodeGenerator
    CodeGenerator --> AndroidJavaGenerator
    
    TFLiteModel --> MetadataHelper
    AndroidJavaGenerator --> JavaClasses
    
    CodegenLib --> PyWrapCodegen
    PyWrapCodegen --> CodegenScript
```

The codegen system consists of:

1. A C++ library that parses TFLite models and their metadata
2. Code generators that output language-specific code
3. Python bindings that make these tools available via a Python API
4. A command-line interface (`tflite_codegen`) for integration into build processes

Currently, the primary focus is on generating Android Java wrappers for TFLite models, but the architecture is extensible to other languages and platforms.

Sources: [tensorflow_lite_support/codegen/BUILD:1-87](), [tensorflow_lite_support/codegen/python/BUILD:1-42]()

### Command-line Interface

The code generation tools are exposed through a Python command-line interface:

```
tflite_codegen --model=model.tflite --package_name=org.example.model --destination=output_dir
```

This CLI tool uses the Python bindings (`_pywrap_codegen`) to access the underlying C++ code generation libraries.

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:79-81](), [tensorflow_lite_support/codegen/python/BUILD:30-41]()

## Documentation Tools

The TFLite Support repository includes tools for generating Python API documentation:

```mermaid
graph TD
    subgraph "Documentation Tools"
        DocScript["build_py_api_docs.py"]
        TensorflowDocs["TensorFlow Docs Library"]
    end
    
    subgraph "Input"
        PythonPackage["tflite_support Package"]
    end
    
    subgraph "Output"
        APIReference["API Reference Documentation"]
        TOC["Table of Contents"]
    end
    
    PythonPackage --> DocScript
    DocScript --> APIReference
    DocScript --> TOC
    TensorflowDocs --> DocScript
```

The documentation generator uses the TensorFlow docs library to create API references for the Python package. It handles both the `tflite_support` and `tensorflow_lite_support` packages, which have different but related APIs.

Sources: [tensorflow_lite_support/tools/docs/build_py_api_docs.py:1-105](), [tensorflow_lite_support/tools/docs/BUILD:1-16]()

## Custom Operations Support

The TFLite Support repository includes infrastructure for building and registering custom TensorFlow Lite operations:

- Whitespace tokenizer for text processing
- N-grams operation for text processing
- Ragged tensor operations

These custom operations are built using the core TensorFlow Lite registration mechanisms and exposed to Python via pybind11 wrappers.

Sources: [tensorflow_lite_support/custom_ops/kernel/BUILD:1-151](), [tensorflow_lite_support/custom_ops/python/BUILD:1-32](), [tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD:1-31]()

---

# Page: Bazel Build System

# Bazel Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [tensorflow_lite_support/codegen/BUILD](tensorflow_lite_support/codegen/BUILD)
- [tensorflow_lite_support/ios/BUILD](tensorflow_lite_support/ios/BUILD)
- [tensorflow_lite_support/ios/TensorFlowLiteTaskText.podspec.template](tensorflow_lite_support/ios/TensorFlowLiteTaskText.podspec.template)
- [tensorflow_lite_support/ios/TensorFlowLiteTaskVision.podspec.template](tensorflow_lite_support/ios/TensorFlowLiteTaskVision.podspec.template)
- [tensorflow_lite_support/ios/ios.bzl](tensorflow_lite_support/ios/ios.bzl)
- [tensorflow_lite_support/ios/task/text/apis/TFLTaskText.h](tensorflow_lite_support/ios/task/text/apis/TFLTaskText.h)
- [tensorflow_lite_support/ios/task/text/apis/framework.modulemap](tensorflow_lite_support/ios/task/text/apis/framework.modulemap)
- [tensorflow_lite_support/odml/ios/image/BUILD](tensorflow_lite_support/odml/ios/image/BUILD)
- [tensorflow_lite_support/opensource/opensource_only.files](tensorflow_lite_support/opensource/opensource_only.files)
- [tensorflow_lite_support/tools/ci_build/builds/build_ios_framework.sh](tensorflow_lite_support/tools/ci_build/builds/build_ios_framework.sh)
- [third_party/tensorflow_lite_ios_build.patch](third_party/tensorflow_lite_ios_build.patch)

</details>



## Purpose

This document describes how the TensorFlow Lite Support repository uses Bazel as its build system. It covers the workspace structure, build targets configuration, cross-platform compilation, and the integration with continuous integration (CI) pipelines. For information about the metadata system that integrates with the build system, see [Metadata System](#7.2). For details on code generation tools, see [Code Generation](#7.3).

## Workspace Configuration

The TensorFlow Lite Support repository uses a modular approach to manage its Bazel workspace configuration:

```mermaid
graph TD
    WORKSPACE["WORKSPACE\n(org_tensorflow_lite_support)"] -->|loads| W0["workspace0.bzl"]
    WORKSPACE -->|loads| W1["workspace1.bzl"]
    WORKSPACE -->|loads| W2["workspace2.bzl"]
    WORKSPACE -->|loads| W9["workspace9.bzl"]
    
    W0 -->|calls| DEP0["tflite_support_workspace0()"]
    W1 -->|calls| DEP1["tflite_support_workspace1()"]
    W2 -->|calls| DEP2["tflite_support_workspace2()"]
    W9 -->|calls| DEP9["tflite_support_workspace9()"]
```

Sources: [WORKSPACE:1-36]()

This modular approach splits dependencies across multiple `.bzl` files to overcome Bazel's limitation that only `load()` statements can appear at the top of a `.bzl` file. Each workspaceN.bzl file defines a function (`tflite_support_workspaceN()`) that registers a subset of external dependencies.

## Cross-Platform Build Architecture

The build system compiles platform-specific libraries from a common C++ core implementation:

```mermaid
graph TD
    CPP["C++ Core Implementation"] -->|wrapped by| CAPI["C API\n(tflite_support/c/)"]
    CPP -->|wrapped by| PYBIND["Pybind11 Wrappers"]
    CPP -->|wrapped by| JNI["JNI Implementation"]
    CPP -->|wrapped by| OBJC["Objective-C++ Bridge"]
    
    CAPI -->|used by| C_CLIENTS["C Clients"]
    CAPI -->|can be used by| OBJC
    PYBIND -->|used by| PY_API["Python API"]
    JNI -->|used by| JAVA["Java/Android API"]
    OBJC -->|used by| IOS["iOS API"]
    
    TASK_API["Task-Specific APIs\n(Vision, Text, Audio)"] -->|implemented in| CPP
    TASK_API -->|exposed through| CAPI
    TASK_API -->|exposed through| PYBIND
    TASK_API -->|exposed through| JNI
    TASK_API -->|exposed through| OBJC
```

Sources: [tensorflow_lite_support/ios/BUILD:1-243]()

This architecture ensures that all platform-specific APIs use the same core implementation, providing consistent behavior across platforms while allowing for platform-specific optimizations and idioms.

## Build Targets Structure

### iOS Build Configuration

iOS builds are configured in the iOS BUILD file using custom Bazel rules:

```mermaid
graph TD
    IOS_BZL["ios.bzl"] -->|defines| STRIP["strip_api_include_path_prefix"]
    IOS_BZL -->|defines| TFL_MIN_OS["TFL_TASK_MINIMUM_OS_VERSION"]
    
    IOS_BUILD["ios/BUILD"] -->|uses| STRIP
    IOS_BUILD -->|uses| TFL_MIN_OS
    IOS_BUILD -->|imports| APPLE_RULES["build_bazel_rules_apple"]
    APPLE_RULES -->|provides| IOS_STATIC_FW["ios_static_framework"]
    
    IOS_BUILD -->|imports| TF_RULES["tensorflow/lite/ios:ios.bzl"]
    TF_RULES -->|provides| TFLITE_IOS_FW["tflite_ios_framework"]
    
    IOS_BUILD -->|defines| VISION_FW["TensorFlowLiteTaskVision_framework"]
    IOS_BUILD -->|defines| TEXT_FW["TensorFlowLiteTaskText_framework"]
    IOS_BUILD -->|defines| AUDIO_FW["TensorFlowLiteTaskAudio_framework"]
```

Sources: [tensorflow_lite_support/ios/BUILD:1-243](), [tensorflow_lite_support/ios/ios.bzl:1-40]()

The iOS build configuration includes:

1. **Custom Helper Rules**: The `strip_api_include_path_prefix` rule modifies header includes to work correctly in the packaged framework.

2. **iOS Framework Targets**:
   - `TensorFlowLiteTaskVisionC_framework`: C API for vision tasks
   - `TensorFlowLiteTaskVision_framework`: Objective-C/Swift API for vision tasks
   - `TensorFlowLiteTaskText_framework`: API for text tasks
   - `TensorFlowLiteTaskAudio_framework`: API for audio tasks

3. **Minimum OS Version**: Defined by the `TFL_TASK_MINIMUM_OS_VERSION` constant (iOS 12.0)

### Build Commands

Key build commands for iOS frameworks:

```
bazel build -c opt --config=ios_fat //tensorflow_lite_support/ios:TensorFlowLiteTaskVision_framework
bazel build -c opt --config=ios_arm64 //tensorflow_lite_support/ios:TensorFlowLiteTaskVisionC_framework
bazel build -c opt --config=ios_fat //tensorflow_lite_support/ios:TensorFlowLiteTaskTextC_framework
```

Sources: [tensorflow_lite_support/ios/BUILD:72-77](), [tensorflow_lite_support/ios/BUILD:97-98](), [tensorflow_lite_support/ios/BUILD:176-177]()

## CI/CD Integration

The repository includes scripts for building frameworks in CI/CD environments:

```mermaid
graph TD
    BUILD_IOS["build_ios_framework.sh"] -->|accepts| ENV_VARS["Environment Variables"]
    ENV_VARS -->|includes| FRAMEWORK_NAME["FRAMEWORK_NAME"]
    ENV_VARS -->|includes| DEST_DIR["DEST_DIR"]
    ENV_VARS -->|includes| TFLS_VERSION["TFLS_BUILD_VERSION"]
    
    BUILD_IOS -->|calls| BUILD_FW["build_ios_api_framework()"]
    BUILD_FW -->|runs| BAZEL["bazel build --config=ios_fat"]
    BAZEL -->|builds| TARGET["//tensorflow_lite_support/ios:FRAMEWORK_NAME_framework"]
    
    BUILD_IOS -->|calls| CREATE_ARCHIVE["create_framework_archive()"]
    CREATE_ARCHIVE -->|packages| FRAMEWORK["Built Framework"]
    CREATE_ARCHIVE -->|moves to| DEST["Destination Directory"]
```

Sources: [tensorflow_lite_support/tools/ci_build/builds/build_ios_framework.sh:17-144]()

The `build_ios_framework.sh` script handles:

1. Building iOS frameworks with the correct configuration
2. Creating an archive of the framework with appropriate version information
3. Moving the built framework to a specified destination directory
4. Optional SHA256 checksum generation for release builds

## Distribution Packaging

Built artifacts are packaged for distribution through platform-specific channels. For iOS, podspec templates define metadata for CocoaPods packages:

```mermaid
graph TD
    IOS_FW["Built iOS Framework"] -->|referenced by| PODSPEC_TPL["Podspec Templates"]
    PODSPEC_TPL -->|includes| VISION_PODSPEC["TensorFlowLiteTaskVision.podspec.template"]
    PODSPEC_TPL -->|includes| TEXT_PODSPEC["TensorFlowLiteTaskText.podspec.template"]
    
    PODSPEC_TPL -->|defines| POD_OPTIONS["CocoaPod Options"]
    POD_OPTIONS -->|sets| MIN_IOS["ios.deployment_target = '10.0'"]
    POD_OPTIONS -->|lists| FRAMEWORKS["Required Frameworks"]
    POD_OPTIONS -->|sets| STATIC["static_framework = true"]
    
    PODSPEC_TPL -->|creates| COCOAPODS["CocoaPods Package"]
```

Sources: [tensorflow_lite_support/ios/TensorFlowLiteTaskVision.podspec.template:1-21](), [tensorflow_lite_support/ios/TensorFlowLiteTaskText.podspec.template:1-20]()

Each podspec template includes:

1. Package metadata (name, version, license)
2. Framework dependencies
3. Platform requirements
4. Static framework configuration

## Open-Source Build Support

The repository includes special handling for open-source builds, with a dedicated list of files maintained for open-source releases:

```
tensorflow_lite_support/opensource/opensource_only.files
```

This file lists all the build configuration files that should be included in the open-source release.

Sources: [tensorflow_lite_support/opensource/opensource_only.files:1-53]()

## Key BUILD Files

Major BUILD files in the repository include:

1. **Root BUILD file**: Defines the main library targets
2. **Platform-specific BUILD files**:
   - `tensorflow_lite_support/ios/BUILD`: iOS-specific targets
   - `tensorflow_lite_support/odml/ios/image/BUILD`: iOS image library
3. **Task-specific BUILD files**:
   - Vision tasks (image classification, object detection, etc.)
   - Text tasks (NL classification, text embedding, etc.)
   - Audio tasks (audio classification, embedding)

These BUILD files collectively define the build targets for all components of the TensorFlow Lite Support library across all supported platforms.

---

# Page: Metadata System

# Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [tensorflow_lite_support/codegen/python/BUILD](tensorflow_lite_support/codegen/python/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/BUILD](tensorflow_lite_support/custom_ops/kernel/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD](tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD)
- [tensorflow_lite_support/custom_ops/python/BUILD](tensorflow_lite_support/custom_ops/python/BUILD)
- [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc](tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc)
- [tensorflow_lite_support/metadata/python/BUILD](tensorflow_lite_support/metadata/python/BUILD)
- [tensorflow_lite_support/metadata/python/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/metadata_writers/BUILD)
- [tensorflow_lite_support/metadata/python/tests/BUILD](tensorflow_lite_support/metadata/python/tests/BUILD)
- [tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD)
- [tensorflow_lite_support/python/test/BUILD](tensorflow_lite_support/python/test/BUILD)
- [tensorflow_lite_support/tools/BUILD](tensorflow_lite_support/tools/BUILD)
- [tensorflow_lite_support/tools/ci_build/update_version.py](tensorflow_lite_support/tools/ci_build/update_version.py)
- [tensorflow_lite_support/tools/docs/BUILD](tensorflow_lite_support/tools/docs/BUILD)
- [tensorflow_lite_support/tools/docs/build_py_api_docs.py](tensorflow_lite_support/tools/docs/build_py_api_docs.py)
- [tensorflow_lite_support/tools/pip_package/setup.py](tensorflow_lite_support/tools/pip_package/setup.py)
- [third_party/flatbuffers/BUILD.bazel](third_party/flatbuffers/BUILD.bazel)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/flatbuffers/workspace.bzl](third_party/flatbuffers/workspace.bzl)

</details>



## Purpose and Scope

The TensorFlow Lite Metadata System provides a framework for describing TensorFlow Lite models, including their inputs, outputs, and associated information. This standardized approach to model metadata enables automatic code generation, consistent API interfaces, and better model documentation. This document covers the structure and usage of the metadata system, including Python tools for creating, reading, and manipulating model metadata.

The metadata system is a supporting component that works with various task libraries ([Vision Tasks](#3), [Text Tasks](#4), [Audio Tasks](#5)) to provide additional information about models.

## Metadata System Overview

The TensorFlow Lite Metadata System uses FlatBuffers to define a schema that describes model information in a portable, language-agnostic format. This metadata gets packaged with the model file, allowing runtime systems to understand the model's requirements without hardcoded information.

```mermaid
graph TD
    subgraph "Metadata System Components"
        MetadataSchema["Metadata Schema Definition"]
        MetadataAPI["Metadata Python API"]
        MetadataWriters["Task-specific Metadata Writers"]
        MetadataDisplayer["Metadata Displayer"]
    end

    subgraph "Model Development Flow"
        TrainedModel["Trained TFLite Model (.tflite)"]
        MetadataWriters --> |"Add metadata"| ModelWithMetadata["Model with Metadata"]
        TrainedModel --> ModelWithMetadata
        ModelWithMetadata --> |"Display"| HumanReadableMetadata["Human Readable Metadata"]
        MetadataDisplayer --> HumanReadableMetadata
    end

    subgraph "Runtime Usage"
        ModelWithMetadata --> |"Used by"| TaskLibrary["Task Library"]
        ModelWithMetadata --> |"Used by"| CodegenTools["Code Generation Tools"]
    end

    MetadataSchema --> MetadataAPI
    MetadataSchema --> MetadataWriters
    MetadataAPI --> MetadataWriters
    MetadataAPI --> MetadataDisplayer
```

Sources: [tensorflow_lite_support/metadata/python/BUILD:1-60](). [tensorflow_lite_support/tools/pip_package/setup.py:14-33]().

## Metadata Schema

The metadata schema defines a structured format for storing model information, including:

1. Model description and version
2. Input and output tensors information
3. Input processing requirements
4. Output postprocessing requirements
5. Associated files (e.g., label files)

The schema is defined using FlatBuffers, which provides efficient serialization/deserialization and cross-platform compatibility.

```mermaid
graph LR
    subgraph "TFLite Model File with Metadata"
        TFLiteModel["TFLite Model"]
        MetadataBuffer["Metadata Buffer"]
        AssociatedFiles["Associated Files (labels, etc.)"]
    end
    
    MetadataBuffer --> |"contains"| ModelInfo["Model Information"]
    MetadataBuffer --> |"contains"| SubgraphMetadata["Subgraph Metadata"]
    
    SubgraphMetadata --> |"contains"| InputTensorMetadata["Input Tensor Metadata"]
    SubgraphMetadata --> |"contains"| OutputTensorMetadata["Output Tensor Metadata"]
    
    InputTensorMetadata --> |"describes"| ProcessingUnits["Processing Units"]
    OutputTensorMetadata --> |"describes"| ContentProperties["Content Properties"]
    
    ProcessingUnits --> |"e.g."| Normalization["Normalization"]
    ProcessingUnits --> |"e.g."| Quantization["Quantization"]
    
    ContentProperties --> |"e.g."| BoundingBox["Bounding Box"]
    ContentProperties --> |"e.g."| Classification["Classification"]
    ContentProperties --> |"e.g."| Embedding["Embedding"]
```

Sources: [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc:1-60](). [third_party/flatbuffers/build_defs.bzl:1-643]().

## Python Metadata Tools

The TensorFlow Lite Support package provides Python tools for working with metadata:

### 1. Metadata Writer API

The Metadata Writer API allows developers to populate metadata into TensorFlow Lite models. The library includes both general-purpose writers and task-specific writers that simplify adding metadata for common model types.

```mermaid
classDiagram
    class MetadataWriter {
        +create_metadata_buffer()
        +populate_metadata()
    }
    
    class GeneralMetadataWriter {
        +process_model_metadata()
        +add_associated_files()
    }
    
    class TaskMetadataWriter {
        +create_metadata_for_task()
    }
    
    MetadataWriter <|-- GeneralMetadataWriter
    MetadataWriter <|-- TaskMetadataWriter
    
    TaskMetadataWriter <|-- ImageClassifierWriter
    TaskMetadataWriter <|-- ObjectDetectorWriter
    TaskMetadataWriter <|-- ImageSegmenterWriter
    TaskMetadataWriter <|-- NLClassifierWriter
    TaskMetadataWriter <|-- AudioClassifierWriter
    TaskMetadataWriter <|-- BertNLClassifierWriter
```

Sources: [tensorflow_lite_support/metadata/python/metadata_writers/BUILD:1-134](). [tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD:1-163]().

### 2. Metadata Displayer

The Metadata Displayer tool extracts and displays model metadata in a human-readable format, enabling developers to inspect what information is stored within a model.

```mermaid
graph LR
    TFLiteModel["TFLite Model (.tflite)"] --> |"Input to"| MetadataDisplayer["Metadata Displayer"]
    MetadataDisplayer --> |"Extracts"| MetadataJson["Metadata (JSON)"]
    MetadataDisplayer --> |"Extracts"| AssociatedFiles["Associated Files"]
```

Sources: [tensorflow_lite_support/metadata/python/BUILD:33-45]().

### 3. Task-Specific Metadata Writers

The framework provides specialized writers for different types of ML tasks:

| Task Type | Metadata Writer | Key Metadata Added |
|-----------|----------------|-------------------|
| Image Classification | `ImageClassifierWriter` | Input image format, label file |
| Object Detection | `ObjectDetectorWriter` | Bounding box output format, label file |
| Image Segmentation | `ImageSegmenterWriter` | Segmentation mask format |
| Text Classification | `NLClassifierWriter` | Text input/output format, label file |
| BERT Text Classification | `BertNLClassifierWriter` | Specialized BERT input format |
| Audio Classification | `AudioClassifierWriter` | Audio format, sample rate, label file |

Sources: [tensorflow_lite_support/metadata/python/metadata_writers/BUILD:51-133](), [tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD:75-162]().

## Using the Metadata System

### Adding Metadata to Models

The following example demonstrates how to add metadata to a model using the Python API:

```python
# Example of using a task-specific writer for an image classifier
from tflite_support import metadata_writers
from tflite_support.metadata_writers import image_classifier

# Create a writer for image classifier
writer = image_classifier.MetadataWriter.create_for_inference(
    model_buffer,                   # TFLite model buffer
    input_norm_mean=[127.5],        # Normalization parameters
    input_norm_std=[127.5],
    labels=["label1", "label2"]     # Optional labels
)

# Populate the model with metadata
model_with_metadata = writer.populate()

# Write the model with metadata to file
with open("model_with_metadata.tflite", "wb") as f:
    f.write(model_with_metadata)
```

### Reading Metadata from Models

To extract and examine metadata from a TensorFlow Lite model:

```python
# Example of reading metadata from a model
from tflite_support import metadata

# Load the model with metadata
displayer = metadata.MetadataDisplayer.with_model_file("model_with_metadata.tflite")

# Get metadata as JSON
metadata_json = displayer.get_metadata_json()
print(metadata_json)

# Extract associated files if any
associated_files = displayer.get_packed_associated_file_list()
for file_name in associated_files:
    file_content = displayer.get_associated_file_buffer(file_name)
    # Process the file content
```

Sources: [tensorflow_lite_support/metadata/python/tests/BUILD:10-49](), [tensorflow_lite_support/metadata/python/BUILD:16-60]().

## System Architecture 

The following diagram shows how the Metadata System is integrated with the TensorFlow Lite Support framework:

```mermaid
graph TB
    subgraph "TFLite Model Development"
        ModelDevelopment["Model Development"] --> TFLiteModel["TFLite Model"]
        TFLiteModel --> |"Add Metadata"| ModelWithMetadata["Model with Metadata"]
        MetadataWriters["MetadataWriter Classes"] --> ModelWithMetadata
    end
    
    subgraph "TFLite Support Framework"
        ModelWithMetadata --> |"Used by"| TaskLibrary["Task Library"]
        ModelWithMetadata --> |"Used by"| Codegen["Code Generation"]
        
        TaskLibrary --> |"Creates"| TaskAPI["Task-specific APIs"]
        Codegen --> |"Generates"| PlatformCode["Platform-specific code"]
    end
    
    subgraph "Runtime Usage"
        TaskAPI --> |"Used by"| Applications["Mobile Applications"]
        PlatformCode --> |"Used by"| Applications
    end
    
    MetadataSchema["MetadataSchema"] --> |"Defines structure for"| MetadataWriters
    MetadataParser["MetadataParser"] --> |"Reads"| ModelWithMetadata
    TaskAPI --> |"Uses"| MetadataParser
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:14-33](), [tensorflow_lite_support/metadata/python/BUILD:1-60]().

## Metadata and Code Generation

One of the primary benefits of the Metadata System is facilitating automatic code generation. The metadata provides the necessary information for generating model interface code.

```mermaid
graph TD
    ModelWithMetadata["TFLite Model with Metadata"] --> |"Input to"| CodegenTool["Codegen Tool"]
    CodegenTool --> |"Generates"| AndroidCode["Android Java Code"]
    
    subgraph "Metadata Information Used"
        InputTensorInfo["Input Tensor Information"]
        OutputTensorInfo["Output Tensor Information"]
        ProcessingInfo["Pre/Post Processing Information"]
    end
    
    ModelWithMetadata --> |"Contains"| InputTensorInfo
    ModelWithMetadata --> |"Contains"| OutputTensorInfo
    ModelWithMetadata --> |"Contains"| ProcessingInfo
    
    InputTensorInfo --> CodegenTool
    OutputTensorInfo --> CodegenTool
    ProcessingInfo --> CodegenTool
```

Sources: [tensorflow_lite_support/codegen/python/BUILD:1-42](), [tensorflow_lite_support/tools/pip_package/setup.py:29-32]().

## Flatbuffers Integration

The Metadata System relies heavily on FlatBuffers for its implementation:

1. The metadata schema is defined using FlatBuffer schemas
2. Metadata is serialized and stored in FlatBuffer format
3. Reading and writing metadata utilizes FlatBuffer tools

The Python API provides wrappers around FlatBuffers functionality to simplify metadata manipulation.

```mermaid
graph LR
    subgraph "FlatBuffers Toolchain"
        FlatBufferSchema["FlatBuffer Schema (.fbs)"] --> |"Compiled by"| FlatC["flatc compiler"]
        FlatC --> |"Generates"| SchemaClasses["Generated Schema Classes"]
    end
    
    subgraph "Metadata System Usage"
        MetadataSchema["Metadata Schema"] --> |"Defined using"| FlatBufferSchema
        SchemaClasses --> |"Used by"| MetadataAPI["Metadata Python API"]
        MetadataAPI --> |"Creates"| SerializedMetadata["Serialized Metadata"]
        SerializedMetadata --> |"Added to"| TFLiteModel["TFLite Model"]
    end
```

Sources: [third_party/flatbuffers/BUILD.bazel:1-195](), [third_party/flatbuffers/workspace.bzl:1-27]().

## Integration with Task Library

The Task Library leverages model metadata to dynamically configure pre and post-processing operations and to properly interpret model inputs and outputs.

```mermaid
graph TD
    subgraph "Task Library Initialization"
        LoadModel["Load TFLite Model"] --> ExtractMetadata["Extract Metadata"]
        ExtractMetadata --> ConfigurePreprocessing["Configure Preprocessing"]
        ExtractMetadata --> ConfigurePostprocessing["Configure Postprocessing"]
        ConfigurePreprocessing --> ConstructTaskAPI["Construct Task API"]
        ConfigurePostprocessing --> ConstructTaskAPI
    end
    
    subgraph "Task Execution"
        Input["User Input (image, text, audio)"] --> Preprocessor["Preprocessor"]
        Preprocessor --> TFLiteInterpreter["TFLite Interpreter"]
        TFLiteInterpreter --> Postprocessor["Postprocessor"]
        Postprocessor --> Output["Structured Output"]
    end
    
    ExtractMetadata --> |"Informs"| Preprocessor
    ExtractMetadata --> |"Informs"| Postprocessor
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:19-28]().

## Conclusion

The TensorFlow Lite Metadata System provides a standardized way to describe TensorFlow Lite models, enabling enhanced interoperability, automatic code generation, and better model documentation. By attaching metadata to models, developers can create more consistent and self-describing model interfaces across different platforms and applications.

The system includes Python tools for creating, reading, and analyzing metadata, as well as specialized writers for common ML tasks. The metadata is stored using FlatBuffers, making it efficient and cross-platform compatible.

For code generation tools that use metadata, see [Code Generation](#7.3).

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [WORKSPACE](WORKSPACE)
- [tensorflow_lite_support/codegen/BUILD](tensorflow_lite_support/codegen/BUILD)
- [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc](tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc)
- [tensorflow_lite_support/opensource/opensource_only.files](tensorflow_lite_support/opensource/opensource_only.files)
- [tensorflow_lite_support/tools/ci_build/update_version.py](tensorflow_lite_support/tools/ci_build/update_version.py)
- [tensorflow_lite_support/tools/docs/build_py_api_docs.py](tensorflow_lite_support/tools/docs/build_py_api_docs.py)
- [tensorflow_lite_support/tools/pip_package/setup.py](tensorflow_lite_support/tools/pip_package/setup.py)
- [third_party/flatbuffers/BUILD.bazel](third_party/flatbuffers/BUILD.bazel)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/flatbuffers/workspace.bzl](third_party/flatbuffers/workspace.bzl)
- [third_party/tensorflow_lite_ios_build.patch](third_party/tensorflow_lite_ios_build.patch)

</details>



## Purpose and Scope

The Code Generation system in TensorFlow Lite Support is responsible for automatically generating platform-specific wrapper code for TensorFlow Lite models with metadata. Its primary focus is generating Java wrapper classes for Android applications, enabling developers to easily integrate TFLite models into their Android apps without writing boilerplate code. This document covers the architecture, components, and usage of the Code Generation system.

For information about model metadata itself, see [Metadata System](#7.2).

## Architecture Overview

The Code Generation system automatically analyzes TFLite models with metadata and generates appropriate wrapper code that handles model initialization, input preprocessing, inference execution, and output postprocessing.

```mermaid
graph TD
    subgraph "Code Generation Components"
        CodeGen["CodeGenerator"]
        MetadataHelper["MetadataHelper"]
        Utils["Utils"]
        AndroidJavaGen["AndroidJavaGenerator"]
    end
    
    subgraph "Input"
        TFLiteModel["TFLite Model with Metadata"]
    end
    
    subgraph "Output"
        JavaModelWrapper["Java Model Wrapper Classes"]
    end
    
    TFLiteModel --> MetadataHelper
    MetadataHelper --> CodeGen
    Utils --> CodeGen
    Utils --> MetadataHelper
    Utils --> AndroidJavaGen
    CodeGen --> AndroidJavaGen
    AndroidJavaGen --> JavaModelWrapper
```

Sources: [tensorflow_lite_support/codegen/BUILD](), [tensorflow_lite_support/tools/pip_package/setup.py:29-32]()

### Core Components

The Code Generation system consists of several key components:

1. **Utils**: Provides utility functions for string manipulation, code formatting, and other helper functions
2. **CodeGenerator**: Base class for code generators that handles template management and code generation
3. **MetadataHelper**: Parses and extracts information from TFLite model metadata
4. **AndroidJavaGenerator**: Specialized generator that produces Java code for Android applications

Sources: [tensorflow_lite_support/codegen/BUILD:10-66]()

## Workflow

The following diagram illustrates the typical workflow of the Code Generation system:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "tflite_codegen CLI"
    participant Parser as "MetadataHelper"
    participant Generator as "AndroidJavaGenerator"
    participant FileSystem
    
    User->>CLI: Invoke with model path and options
    CLI->>Parser: Parse model and metadata
    Parser-->>Generator: Provide model structure and metadata
    Generator->>Generator: Generate wrapper class code
    Generator->>FileSystem: Write Java files
    FileSystem-->>User: Java wrapper classes
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:79-81](), [tensorflow_lite_support/codegen/BUILD]()

## Generated Code Structure

The Android Java Generator creates wrapper classes that follow the Task API architecture of TFLite Support. The generated code typically has the following structure:

```mermaid
classDiagram
    class ModelClass {
        +create(Context, ModelOptions)
        +createFromFile(Context, String)
        +createFromFileAndOptions(Context, String, Options)
        +process(InputType)
        +close()
    }
    
    class InputType {
        +inputFields
        +createFromNative()
    }
    
    class OutputType {
        +outputFields
        +accessorMethods()
    }
    
    class Options {
        +optionFields
        +Builder innerClass
    }
    
    Options <-- ModelClass: uses
    InputType <-- ModelClass: processes
    ModelClass --> OutputType: produces
```

Sources: [tensorflow_lite_support/codegen/android_java_generator.h](), [tensorflow_lite_support/codegen/android_java_generator.cc]()

## Command-Line Interface

The Code Generation system is exposed as a command-line tool called `tflite_codegen`, which is installed as part of the TensorFlow Lite Support package.

### Basic Usage

```
tflite_codegen \
  --model=path/to/model.tflite \
  --package_name=com.example.myapp \
  --output_dir=path/to/output
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:79-81]()

## Integration with Flatbuffers

The Code Generation system leverages Flatbuffers for parsing TFLite model schemas and metadata. It depends on the Flatbuffers library to read and interpret the binary model format.

| Component | Role in Code Generation |
|-----------|-------------------------|
| Flatbuffers Schema Parser | Parses TFLite model schema |
| Metadata Schema | Defines the structure of model metadata |
| TFLite Schema | Defines the structure of TFLite models |

Sources: [third_party/flatbuffers/build_defs.bzl](), [third_party/flatbuffers/BUILD.bazel](), [tensorflow_lite_support/codegen/BUILD:32-48]()

## Example Usage in Android Development

The following table illustrates the typical workflow for using the code generator with an Android project:

| Step | Description |
|------|-------------|
| 1. Create TFLite model | Develop and export a TensorFlow Lite model with metadata |
| 2. Generate wrapper code | Run `tflite_codegen` to generate Java classes |
| 3. Integrate code | Copy generated code into Android project |
| 4. Use the model | Instantiate and use the model through the generated wrapper |

Example code for using a generated image classifier wrapper:

```java
// Initialize the model
MyClassifier classifier = MyClassifier.createFromFileAndOptions(
    context,
    "my_classifier.tflite",
    new MyClassifier.Options.Builder().build());

// Process an input image
MyClassifier.Results results = classifier.process(inputImage);

// Use the classification results
List<Category> categories = results.getCategories();
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:29-32]()

## Implementation Details

The code generator uses a template-based approach to generate code. The implementation details include:

1. **Template Management**: The code generator uses templates for different components of the generated code
2. **Metadata Extraction**: Extracts input/output tensor information, associated files, and processing requirements
3. **Type Conversion**: Maps TFLite types to appropriate Java types
4. **Naming Conventions**: Generates appropriate class and method names based on model information

Sources: [tensorflow_lite_support/codegen/code_generator.h](), [tensorflow_lite_support/codegen/metadata_helper.h]()

## Python Package Integration

The Code Generation tool is integrated into the TensorFlow Lite Support Python package, making it easily accessible through pip installation:

```
pip install tflite-support
```

This provides the `tflite_codegen` command-line tool that can be used to generate wrapper code for TFLite models.

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:79-81](), [tensorflow_lite_support/tools/pip_package/setup.py:29-32]()