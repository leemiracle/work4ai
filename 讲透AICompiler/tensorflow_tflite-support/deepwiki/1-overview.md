<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 1 Overview · fetched 2026-11-17 -->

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

