<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



Turi Create is an open-source machine learning framework designed to simplify the development of custom machine learning models. It enables developers to add sophisticated machine learning capabilities to applications without requiring deep expertise in machine learning algorithms or techniques.

For specific information about deployment options, see [Model Deployment](#5), and for details about the build system, see [Build System](#3).

## Core Capabilities

Turi Create provides a high-level, task-focused API with the following key features:

- **Easy-to-use**: Focuses on tasks rather than algorithms, allowing developers to create models with minimal code
- **Visual**: Includes built-in, streaming visualizations for data exploration
- **Flexible**: Supports text, images, audio, video, and sensor data
- **Scalable**: Designed to work with large datasets on a single machine
- **Deployment-ready**: Directly exports models to Core ML format for use in iOS, macOS, watchOS, and tvOS apps

The framework supports a wide range of machine learning tasks:

| ML Task | Description |
|:------------------------:|:--------------------------------:|
| Recommender | Personalize choices for users |
| Image Classification | Label images |
| Drawing Classification | Recognize Pencil/Touch Drawings and Gestures |
| Sound Classification | Classify sounds |
| Object Detection | Recognize objects within images |
| One Shot Object Detection | Recognize 2D objects within images using a single example |
| Style Transfer | Stylize images |
| Activity Classification | Detect activities using sensors |
| Image Similarity | Find similar images |
| Classifiers | Predict labels |
| Regression | Predict numeric values |
| Clustering | Group similar datapoints together |
| Text Classifier | Analyze sentiment of messages |

Sources: [README.md:10-38](), [userguide/README.md:3-12](), [userguide/SUMMARY.md:15-69]()

## System Architecture

The diagram below illustrates the high-level architecture of Turi Create, showing the major components and their relationships.

```mermaid
graph TD
    subgraph "User Interface Layer"
        PythonAPI["Python API"]
    end

    subgraph "Core Infrastructure"
        DataStructures["Data Structures (SFrame/SArray)"]
        Storage["Storage and I/O"]
    end

    subgraph "ML Toolkits"
        CVTools["Computer Vision Tools"]
        AudioTools["Audio Analysis"]
        TimeSeries["Time Series"]
        ClassReg["Classification & Regression"]
        OtherTools["Other Analysis Tools"]
    end

    subgraph "Neural Network System"
        NeuralNetBackend["Model Backend"]
        ComputeContexts["Compute Contexts"]
    end

    subgraph "Deployment"
        CoreMLExport["Core ML Export"]
    end

    PythonAPI --> DataStructures
    PythonAPI --> MLToolkits
    
    DataStructures --> MLToolkits
    Storage --> DataStructures
    
    MLToolkits --> CVTools
    MLToolkits --> AudioTools
    MLToolkits --> TimeSeries
    MLToolkits --> ClassReg
    MLToolkits --> OtherTools
    
    CVTools --> NeuralNetBackend
    AudioTools --> NeuralNetBackend
    TimeSeries --> NeuralNetBackend
    
    NeuralNetBackend --> CoreMLExport
    ComputeContexts --> NeuralNetBackend
```

Sources: [README.md:10-38](), Architecture diagrams from prompt

## Data Processing and Model Development Flow

The diagram below shows the typical workflow when using Turi Create, from data ingestion through model deployment.

```mermaid
flowchart LR
    subgraph "Data Ingestion"
        RawData["Raw Data (images, text, etc.)"]
        SFrameCreation["SFrame/SArray Creation"]
    end

    subgraph "Model Creation"
        ModelCreation["Model Creation API"]
        Training["Model Training"]
        Evaluation["Model Evaluation"]
    end

    subgraph "Deployment"
        CoreMLExport["Core ML Export"]
        iOSApp["iOS/macOS Application"]
    end

    RawData --> SFrameCreation
    SFrameCreation --> ModelCreation
    ModelCreation --> Training
    Training --> Evaluation
    Evaluation --> |"Iterate if needed"| ModelCreation
    Evaluation --> CoreMLExport
    CoreMLExport --> iOSApp
```

Sources: Architecture diagrams from prompt, [README.md:41-64]()

## Core Components

### Data Structures

At the foundation of Turi Create are its core data structures:

- **SFrame**: A scalable, tabular, column-mutable dataframe object designed to handle large datasets. SFrame data is stored on disk to avoid memory constraints, with operations executed lazily for efficiency.
- **SArray**: A size-immutable column in an SFrame, providing a vector-like interface for large-scale data.

These structures support loading data from various formats, including CSV files, SFrame directory archives, text files, Python dictionaries, pandas DataFrames, and JSON. They can also access data from local file systems, network file systems, HDFS, Amazon S3, or HTTP(S).

Sources: [userguide/README.md:23-44]()

### Machine Learning Toolkits

Turi Create offers application-oriented toolkits that provide ready-to-use models for common tasks:

1. **Computer Vision**
   - Image Classification
   - Object Detection
   - One-Shot Object Detection
   - Image Similarity
   - Style Transfer
   - Drawing Classification

2. **Audio Analysis**
   - Sound Classification

3. **Time Series**
   - Activity Classification

4. **General ML**
   - Classifiers
   - Regression
   - Clustering
   - Recommenders
   - Text Analysis

Each toolkit handles automatic feature engineering and model selection to simplify the development process.

Sources: [userguide/README.md:46-70](), [userguide/SUMMARY.md:15-69]()

### Neural Network System

The neural network system in Turi Create powers many of the machine learning models, particularly those related to computer vision, audio analysis, and time series data. It features:

- **Compute Context Management**: Abstracts hardware details to provide optimal performance across different platforms
- **Model Backend**: Unified interface for different neural network architectures
- **Transfer Learning**: Many models utilize transfer learning to leverage pre-trained networks

The system can utilize GPUs for accelerated training on supported platforms, though a GPU is not required.

Sources: [userguide/image_classifier/advanced-usage.md:46-86](), [LinuxGPU.md:1-26](), [userguide/style_transfer/how-it-works.md:1-25]()

### Core ML Export

A key feature of Turi Create is the ability to export trained models to Core ML format for deployment to Apple platforms. This enables:

- Integration of models into iOS, macOS, watchOS, and tvOS applications
- On-device inference without requiring cloud connectivity
- Utilizing Apple's Vision framework for image analysis tasks

Export is typically performed with a single line of code:

```python
model.export_coreml('MyModel.mlmodel')
```

The exported models can be dragged into Xcode projects and used with the Core ML and Vision frameworks in Swift or Objective-C.

Sources: [userguide/README.md:87-93](), [userguide/image_classifier/export-coreml.md:1-32](), [userguide/image_similarity/export-coreml.md:1-54]()

## API Usage Pattern

Turi Create follows a consistent and simple API pattern across all its ML toolkits:

```mermaid
graph TD
    LoadData["Load Data (SFrame)"] --> CreateModel["Create Model (toolkit.create)"]
    CreateModel --> Predict["Make Predictions (model.predict)"]
    Predict --> Export["Export Model (model.export_coreml)"]
```

This pattern is illustrated in the following typical workflow:

1. **Load data** into an SFrame
2. **Create a model** using the appropriate toolkit's `create` function
3. **Make predictions** using the model's `predict` method
4. **Export the model** to Core ML format using `export_coreml`

Sources: [README.md:41-60]()

## System Requirements and Platform Support

Turi Create supports:

- macOS 10.12+
- Linux (with glibc 2.10+)
- Windows 10 (via WSL)

Requirements:
- Python 2.7, 3.5, 3.6, 3.7, 3.8
- x86_64 architecture
- At least 4 GB of RAM

While not required, certain models can benefit from GPU acceleration:

- On macOS, GPU support is automatically enabled for supported models and hardware
- On Linux, GPU support requires additional configuration with CUDA and cuDNN

Sources: [README.md:66-141]()

## Community and Development

Turi Create is an open-source project from Apple that welcomes contributions from the community. The project maintains:

- A code of conduct to ensure a welcoming and inclusive community
- Contribution guidelines for those interested in enhancing the framework
- Detailed documentation for users and developers

Sources: [README.md:149-155](), [CODE_OF_CONDUCT.md:1-71]()

---

