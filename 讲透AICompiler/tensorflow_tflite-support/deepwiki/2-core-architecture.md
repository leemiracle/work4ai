<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 2 Core Architecture · fetched 2026-11-17 -->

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

