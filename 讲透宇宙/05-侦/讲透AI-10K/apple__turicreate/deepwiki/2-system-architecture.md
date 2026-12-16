<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [configure](configure)
- [src/.clang-tidy](src/.clang-tidy)
- [src/external/.clang-tidy](src/external/.clang-tidy)
- [src/external/coremltools_wrap/CMakeLists.txt](src/external/coremltools_wrap/CMakeLists.txt)
- [src/ml/neural_net/compute_context.cpp](src/ml/neural_net/compute_context.cpp)
- [src/ml/neural_net/compute_context.hpp](src/ml/neural_net/compute_context.hpp)
- [src/ml/neural_net/mps_compute_context.hpp](src/ml/neural_net/mps_compute_context.hpp)
- [src/ml/neural_net/mps_compute_context.mm](src/ml/neural_net/mps_compute_context.mm)
- [src/ml/neural_net/tf_compute_context.cpp](src/ml/neural_net/tf_compute_context.cpp)
- [src/ml/neural_net/tf_compute_context.hpp](src/ml/neural_net/tf_compute_context.hpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/unity/toolkits/neural_net/neural_net_mocks.hpp](test/unity/toolkits/neural_net/neural_net_mocks.hpp)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This document describes the architecture of Turi Create, providing a detailed explanation of the core systems, their interactions, and design principles. The architecture enables Turi Create to provide simple APIs for complex machine learning tasks while leveraging different hardware accelerators across platforms.

For information about specific machine learning toolkits, see [Machine Learning Toolkits](#4).

## High-Level Architecture Overview

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
    end
    
    subgraph "Core Framework"
        DataStructures["Data Structures (SFrame/SArray)"]
        UnityLayer["Unity Layer"]
        MLToolkits["ML Toolkits"]
    end
    
    subgraph "Neural Network System"
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
    end
    
    subgraph "Compute Backends"
        TF["TensorFlow"]
        MPS["Metal Performance Shaders"]
        MLC["ML Compute"]
    end
    
    subgraph "Deployment"
        CoreMLExport["CoreML Export"]
    end
    
    PythonAPI --> UnityLayer
    UnityLayer --> DataStructures
    UnityLayer --> MLToolkits
    MLToolkits --> ComputeContext
    ComputeContext --> ModelBackend
    ModelBackend --> TF
    ModelBackend --> MPS
    ModelBackend --> MLC
    MLToolkits --> CoreMLExport
```

Turi Create is organized as a multi-layered architecture where each layer provides abstractions for the layers below:

1. **User Interface Layer**: Python API that provides intuitive access to machine learning functionality
2. **Core Framework Layer**: 
   - Unity Layer: C++ implementation core with Python bindings
   - Data Structures: SFrame and SArray for efficient data manipulation
   - ML Toolkits: Domain-specific toolkits for different ML tasks
3. **Neural Network System**: 
   - Compute Context: Abstraction layer for different hardware backends
   - Model Backend: Interface for model training and inference
4. **Compute Backends**: Different implementations for neural network computation
   - TensorFlow: Primary backend, works on all platforms
   - Metal Performance Shaders: Apple-specific hardware acceleration
   - ML Compute: Newer Apple hardware acceleration framework
5. **Deployment Layer**: Core ML export for deployment on Apple platforms

Sources:
- [README.md:1-156]()
- [CMakeLists.txt:1-547]()
- [userguide/README.md:1-92]()

## Data Structures

```mermaid
graph TD
    subgraph "Core Data Structures"
        SFrame["SFrame"]
        SArray["SArray"]
        FlexibleType["flexible_type"]
    end
    
    subgraph "Data Types"
        NumericalTypes["Numerical Types"]
        StringType["String Type"]
        ImageType["Image Type"]
        ListType["List Type"]
        DictionaryType["Dictionary Type"]
    end
    
    SFrame --> SArray
    SArray --> FlexibleType
    FlexibleType --> NumericalTypes
    FlexibleType --> StringType
    FlexibleType --> ImageType
    FlexibleType --> ListType
    FlexibleType --> DictionaryType
```

The core data structures in Turi Create provide efficient processing of large-scale data:

### SFrame

SFrame is a columnar, disk-based data structure similar to pandas DataFrame but designed to handle datasets larger than available RAM. Key features:

- Column-oriented storage for efficient queries
- Disk-backed to handle out-of-memory data
- Scalable to billions of rows
- Column-mutable (columns can be added/removed) but size-immutable

### SArray

SArray is a single-column, disk-backed array that serves as the building block for SFrame:

- Supports various data types through the `flexible_type` system
- Designed for out-of-core computation
- Provides vectorized operations

### Flexible Type

The `flexible_type` system allows SArray to store various data types including:

- Numerical types (integer, float, etc.)
- Strings
- Lists
- Dictionaries
- Images
- Specialized data (e.g., for recommendation or graph analytics)

Sources:
- [README.md:23-44]()
- [userguide/README.md:23-44]()
- [userguide/SUMMARY.md:6-12]()

## Neural Network Compute Architecture

```mermaid
graph TD
    subgraph "Compute Context Interface"
        ComputeContext["compute_context"]
        Registration["registration"]
        ModelCreation["Model Creation Methods"]
    end
    
    subgraph "Backend Implementations"
        TFContext["tf_compute_context"]
        MPSContext["mps_compute_context"]
        MLCContext["mlc_compute_context"]
    end
    
    subgraph "Model Backend Interface"
        ModelBackend["model_backend"]
        Train["train()"]
        Predict["predict()"]
        ExportWeights["export_weights()"]
    end
    
    subgraph "Backend Implementations"
        TFBackend["tf_model_backend"]
        MPSBackend["mps_od_backend"]
        MPSCNNModule["mps_cnn_module"]
    end
    
    ComputeContext --> Registration
    Registration -- "registers" --> TFContext
    Registration -- "registers" --> MPSContext
    Registration -- "registers" --> MLCContext
    
    ComputeContext -- "defines" --> ModelCreation
    ModelCreation -- "creates" --> ModelBackend
    
    ModelBackend -- "defines" --> Train
    ModelBackend -- "defines" --> Predict
    ModelBackend -- "defines" --> ExportWeights
    
    TFContext -- "creates" --> TFBackend
    MPSContext -- "creates" --> MPSBackend
    MPSContext -- "creates" --> MPSCNNModule
    
    TFBackend -- "implements" --> ModelBackend
    MPSBackend -- "implements" --> ModelBackend
    MPSCNNModule -- "implements" --> ModelBackend
```

The neural network compute architecture provides an abstraction over different hardware backends, allowing models to run efficiently on various platforms and hardware configurations.

### Compute Context

The `compute_context` class ([src/ml/neural_net/compute_context.hpp:1-202]()) serves as the central abstraction for hardware backends:

- Provides a common interface for creating model backends
- Uses a registration system to support different backends with priority levels
- Exposes methods to create specialized models (object detection, activity classification, etc.)

Key implementations include:
- `tf_compute_context`: TensorFlow backend ([src/ml/neural_net/tf_compute_context.hpp:1-60](), [src/ml/neural_net/tf_compute_context.cpp:1-411]())
- `mps_compute_context`: Metal Performance Shaders backend for Apple platforms ([src/ml/neural_net/mps_compute_context.hpp:1-74](), [src/ml/neural_net/mps_compute_context.mm:1-202]())

The registration system allows backends to register themselves with priority levels:

```
compute_context::registration(
    /* priority */ 2,
    &create_tf_compute_context,
    &create_tf_compute_context,
    &create_tf_compute_context);
```

When `compute_context::create()` is called, it returns the first available backend in ascending order of priority.

### Model Backend

The `model_backend` interface provides a common API for model training and inference:

- `train()`: Trains the model with the provided inputs
- `predict()`: Makes predictions using the trained model
- `export_weights()`: Exports the model weights for serialization
- `set_learning_rate()`: Sets the learning rate for optimization

Backend implementations include:
- `tf_model_backend`: TensorFlow-based implementation
- `mps_od_backend`: Metal Performance Shaders-based object detection
- `mps_cnn_module`: General MPS neural network implementation

This architecture allows toolkits to be implemented once and run on different hardware backends without changes.

Sources:
- [src/ml/neural_net/compute_context.hpp:50-197]()
- [src/ml/neural_net/compute_context.cpp:1-87]()
- [src/ml/neural_net/tf_compute_context.cpp:94-196]()
- [src/ml/neural_net/mps_compute_context.mm:134-198]()
- [test/unity/toolkits/neural_net/neural_net_mocks.hpp:60-105]()

## Machine Learning Toolkits

```mermaid
graph TD
    subgraph "Toolkit Base"
        ModelBase["Model Base"]
        CustomModel["Custom Model"]
    end
    
    subgraph "Computer Vision"
        ImgClassifier["Image Classifier"]
        ObjDetector["Object Detector"]
        StyleTransfer["Style Transfer"]
        DrawingClassifier["Drawing Classifier"]
        ImgSimilarity["Image Similarity"]
        OneShotOD["One-Shot Object Detector"]
    end
    
    subgraph "Time Series"
        ActivityClassifier["Activity Classifier"]
    end
    
    subgraph "Audio Analysis"
        SoundClassifier["Sound Classifier"]
    end
    
    subgraph "Neural Net System"
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
    end
    
    ModelBase --> CustomModel
    CustomModel --> ImgClassifier
    CustomModel --> ObjDetector
    CustomModel --> StyleTransfer
    CustomModel --> DrawingClassifier
    CustomModel --> ImgSimilarity
    CustomModel --> OneShotOD
    ModelBase --> ActivityClassifier
    ModelBase --> SoundClassifier
    
    ImgClassifier --> ComputeContext
    ObjDetector --> ComputeContext
    StyleTransfer --> ComputeContext
    DrawingClassifier --> ComputeContext
    ActivityClassifier --> ComputeContext
    SoundClassifier --> ComputeContext
    ComputeContext --> ModelBackend
```

Turi Create provides specialized toolkits for different machine learning tasks:

### Computer Vision Toolkits
- **Image Classifier**: Classifies images into predefined categories
- **Object Detector**: Identifies and locates objects within images
- **Style Transfer**: Applies artistic styles to images
- **Drawing Classifier**: Classifies hand drawings
- **Image Similarity**: Finds similar images
- **One-Shot Object Detection**: Detects objects using a single example

### Time Series Toolkit
- **Activity Classifier**: Classifies activities from sensor data

### Audio Analysis Toolkit
- **Sound Classifier**: Classifies audio samples

Each toolkit follows a consistent interface pattern while implementing domain-specific algorithms and leveraging the compute context framework for hardware acceleration.

| Toolkit | Primary Use Case | GPU Support |
|---------|-----------------|------------|
| Image Classifier | Classify images into categories | Linux, macOS 10.13+ |
| Object Detector | Locate objects in images | Linux, macOS 10.14+ |
| Style Transfer | Apply artistic styles to images | Linux, macOS 10.14+ |
| Drawing Classifier | Classify hand drawings | Linux |
| Activity Classifier | Classify activities from sensor data | Linux, macOS 10.14+ |
| Sound Classifier | Classify sounds | Linux, macOS 10.13+ |

Sources:
- [README.md:21-39]()
- [userguide/SUMMARY.md:15-49]()
- [userguide/README.md:48-69]()
- [userguide/style_transfer/README.md:1-159]()
- [README.md:125-141]()

## Build System

```mermaid
graph TD
    subgraph "Build Configuration"
        Configure["./configure"]
        CMake["CMakeLists.txt"]
        CompilerFlags["Compiler Flags"]
    end
    
    subgraph "Build Targets"
        ObjectLibs["_TC_COMMON_OBJECTS"]
        PyBindings["Python Bindings"]
        CAPI["C API"]
    end
    
    subgraph "Dependencies"
        ExternalDeps["External Dependencies"]
        Boost["Boost"]
        TensorFlow["TensorFlow"]
        CoreMLTools["CoreMLTools"]
    end
    
    subgraph "Build Outputs"
        DebugBuild["Debug Build"]
        ReleaseBuild["Release Build"]
        PyWheel["Python Wheel"]
    end
    
    Configure --> CMake
    Configure --> CompilerFlags
    CMake --> ObjectLibs
    CMake --> PyBindings
    CMake --> CAPI
    ObjectLibs --> ExternalDeps
    PyBindings --> ExternalDeps
    ExternalDeps --> Boost
    ExternalDeps --> TensorFlow
    ExternalDeps --> CoreMLTools
    ObjectLibs --> DebugBuild
    ObjectLibs --> ReleaseBuild
    PyBindings --> PyWheel
```

The build system in Turi Create is based on CMake and provides extensive configuration options:

### Configuration System
- `./configure`: Script for setting up the build environment
- Command-line options for different features and platforms
- Support for different hardware targets

### Build Components
- Object libraries: C++ components compiled as object files
- Python bindings: Interface between Python and C++
- C API: C interface for the library

### CMake Configuration
The main `CMakeLists.txt` defines:
- Compiler flags and settings
- External dependencies
- Common object targets
- Platform-specific configurations

### Platform Support
- macOS: Support for MPS and ML Compute acceleration
- Linux: Support for TensorFlow and GPU acceleration
- iOS cross-compilation support

The build system is designed to handle complex dependencies while providing a seamless experience for building both the C++ core and Python bindings.

Sources:
- [CMakeLists.txt:1-547]()
- [configure:1-475]()
- [src/external/coremltools_wrap/CMakeLists.txt:1-23]()
- [test/CMakeLists.txt:1-45]()

## Model Deployment

```mermaid
graph TD
    subgraph "Turi Create Models"
        ImgClassifier["Image Classifier"]
        ObjDetector["Object Detector"]
        StyleTransfer["Style Transfer"]
        ActivityClassifier["Activity Classifier"]
    end
    
    subgraph "Export Process"
        ExportCoreML["export_coreml()"]
        Serialization["Model Serialization"]
    end
    
    subgraph "Core ML Models"
        MLModel[".mlmodel File"]
        NeuralNetwork["Neural Network"]
        FeaturePrint["Feature Print"]
    end
    
    subgraph "Apple Platform Integration"
        XcodeIntegration["Xcode Integration"]
        VisionFramework["Vision Framework"]
        CoreMLFramework["Core ML Framework"]
    end
    
    ImgClassifier --> ExportCoreML
    ObjDetector --> ExportCoreML
    StyleTransfer --> ExportCoreML
    ActivityClassifier --> ExportCoreML
    
    ExportCoreML --> Serialization
    Serialization --> MLModel
    
    MLModel --> NeuralNetwork
    MLModel --> FeaturePrint
    
    MLModel --> XcodeIntegration
    XcodeIntegration --> VisionFramework
    XcodeIntegration --> CoreMLFramework
```

Turi Create provides a streamlined path for deploying models to Apple platforms through Core ML:

### Export Process
- Each model toolkit includes an `export_coreml()` method
- Models are converted to the Core ML format (`.mlmodel` files)
- Specialized converters handle different model architectures

### Core ML Integration
- Models can be directly added to Xcode projects
- Vision framework integration for computer vision models
- Core ML framework for model inference

### Deployment Options
- iOS apps
- macOS apps
- watchOS apps
- tvOS apps

This seamless export process allows models trained with Turi Create to be easily deployed on Apple platforms with minimal additional coding.

Sources:
- [userguide/style_transfer/how-it-works.md:1-29]()
- [userguide/image_classifier/export-coreml.md:1-33]()
- [userguide/image_similarity/export-coreml.md:1-54]()
- [src/external/coremltools_wrap/CMakeLists.txt:1-23]()

## GPU Acceleration System

```mermaid
graph TD
    subgraph "GPU Support Configuration"
        TFContext["tf_compute_context"]
        MPSContext["mps_compute_context"]
        MLCContext["mlc_compute_context"]
    end
    
    subgraph "Platform Detection"
        LinuxGPU["Linux GPU Detection"]
        MacOSGPU["macOS GPU Detection"]
    end
    
    subgraph "Hardware Backends"
        CUDA["CUDA (Linux)"]
        MPS["Metal Performance Shaders"]
        MLCompute["ML Compute"]
    end
    
    TFContext -- "uses" --> LinuxGPU
    MPSContext -- "uses" --> MacOSGPU
    MLCContext -- "uses" --> MacOSGPU
    
    LinuxGPU -- "requires" --> CUDA
    LinuxGPU -- "requires" --> TensorFlowGPU["tensorflow-gpu"]
    
    MacOSGPU -- "requires" --> MPS
    MacOSGPU -- "may use" --> MLCompute
```

Turi Create supports GPU acceleration across different platforms:

### Linux GPU Support
- Requires CUDA and cuDNN installation
- Requires TensorFlow GPU package
- Manual setup through environment variables
- Supports all neural network models

### macOS GPU Support
- Automatic detection of compatible GPUs
- Metal Performance Shaders for macOS 10.13+
- Limited model support on older macOS versions
- Broader model support on macOS 10.14+ with discrete GPUs

### GPU Selection
- Automatic selection based on availability and priority
- Can be configured using `turicreate.config.set_num_gpus()`
- Fallback to CPU when GPU is unavailable

The GPU acceleration system can provide significant performance improvements (9-13x speedup) for supported models.

Sources:
- [README.md:125-141]()
- [LinuxGPU.md:1-27]()
- [userguide/image_classifier/advanced-usage.md:46-86]()
- [userguide/style_transfer/README.md:75-80]()

## Key Architectural Principles

Turi Create's architecture embodies several key design principles:

1. **Abstraction Layers**: The system uses multiple abstraction layers to separate concerns:
   - Data abstraction via SFrame/SArray
   - Compute abstraction via the compute_context framework
   - Model abstraction via standardized toolkit interfaces

2. **Plugin System**: The compute context registration system allows different backends to be plugged in dynamically, enabling flexible deployment across platforms.

3. **Unified API**: Despite the complexity of the underlying system, Turi Create provides a simple, unified Python API that hides implementation details.

4. **Cross-Platform Compatibility**: The architecture supports multiple platforms (macOS, Linux) and hardware configurations (CPU, GPU).

5. **Deployment Pipeline**: Built-in Core ML export capability provides a seamless path from model training to deployment on Apple platforms.

These principles enable Turi Create to provide a user-friendly experience while leveraging complex machine learning algorithms and hardware acceleration.

Sources:
- [README.md:9-20]()
- [src/ml/neural_net/compute_context.cpp:15-82]()
- [userguide/README.md:1-22]()

---

