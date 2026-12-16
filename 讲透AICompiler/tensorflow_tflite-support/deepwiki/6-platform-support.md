<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 6 Platform Support · fetched 2026-11-17 -->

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

